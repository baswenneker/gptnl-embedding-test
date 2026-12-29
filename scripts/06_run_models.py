"""Rank the corpus for every query with every model.

Output per model run in results/runs/<key>/:
  info.json     parameters, dimension, device, prompts, share of truncated passages
  <set>.jsonl   {"qid", "top": [100 passage ids, best first]}

Scoring happens in scripts/07_score.py, so a change in the qrels needs no new model run.
Corpus embeddings are cached in results/cache/, keyed on the corpus content.

Run with: uv run python -I scripts/06_run_models.py [--bench bedrijf] [--only KEY ...] [--force]
With --bench bedrijf the script reads data/bedrijf/benchmark and writes results/bedrijf/runs.
"""

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

# Everything is local: no call to the Hugging Face Hub during a run.
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"

import numpy as np

ROOT = Path(__file__).resolve().parent.parent


def bench_name() -> str:
    """The benchmark to work on: "" for the Kamerstukken, "bedrijf" with --bench bedrijf."""
    if "--bench" not in sys.argv:
        return ""
    index = sys.argv.index("--bench")
    name = sys.argv[index + 1]
    del sys.argv[index : index + 2]
    if name != "bedrijf":
        raise SystemExit(f"unknown benchmark: {name}")
    return name


NAME = bench_name()
BENCH = ROOT / "data" / NAME / "benchmark"
MODELS_DIR = ROOT / "models"
RUNS = ROOT / "results" / NAME / "runs"
CACHE = ROOT / "results" / "cache"

TOP_K = 100
# Every model runs with the input length its own configuration sets (128 tokens for
# MiniLM, 512 for the E5 and RobBERT models). Models built for long input are capped at
# LONG_TOKENS, which holds every passage of this corpus in full.
DEFAULT_TOKENS = 512
LONG_TOKENS = 1024

E5_PROMPTS = {"query": "query: ", "document": "passage: "}

# prompts: None means "use what the model's own configuration prescribes".
# remote_code: the model ships its own architecture code (model.py), reviewed before use.
MODELS = [
    {
        "key": "gptnl-e5-small",
        "dir": "GPT-NL__GPT-NL-fine-tuned-multilingual-e5-small-beta-release",
        "seeds": {"42": "", "43": "seed-43", "44": "seed-44"},
    },
    {
        "key": "gptnl-robbert-2026",
        "dir": "GPT-NL__GPT-NL-fine-tuned-RobBERT-2026-beta-release",
        "seeds": {
            "42": "",
            "43": "seed-43",
            "44": "seed-44",
            "45": "seed-45",
            "46": "seed-46",
            "47": "seed-47",
        },
        "remote_code": True,
    },
    {
        "key": "multilingual-e5-small",
        "dir": "intfloat__multilingual-e5-small",
        "prompts": E5_PROMPTS,
    },
    {"key": "e5-nl-small", "dir": "clips__e5-small-trm-nl"},
    {
        "key": "minilm-l12-multilingual",
        "dir": "sentence-transformers__paraphrase-multilingual-MiniLM-L12-v2",
    },
    {
        "key": "robbert-2026-retrieval",
        "dir": "pdelobelle__robbert-2026-retrieval",
        "remote_code": True,
    },
    {
        "key": "gte-multilingual-base",
        "dir": "Alibaba-NLP__gte-multilingual-base",
    },
    {"key": "bge-m3", "dir": "BAAI__bge-m3"},
    {
        "key": "multilingual-e5-large",
        "dir": "intfloat__multilingual-e5-large",
        "prompts": E5_PROMPTS,
    },
    {
        "key": "snowflake-arctic-l-v2",
        "dir": "Snowflake__snowflake-arctic-embed-l-v2.0",
    },
    {
        "key": "qwen3-embedding-0.6b",
        "dir": "Qwen__Qwen3-Embedding-0.6B",
    },
]


def load_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def passage_text(row: dict) -> str:
    """Title and text together, the convention of BEIR and MTEB."""
    return f"{row['title']} {row['text']}".strip()


def write_run(
    key: str, name: str, queries: list[dict], top: np.ndarray, ids: list[str]
) -> None:
    path = RUNS / key / f"{name}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for query, row in zip(queries, top):
            handle.write(
                json.dumps({"qid": query["_id"], "top": [ids[i] for i in row]}) + "\n"
            )


def run_bm25(corpus: list[dict], sets: dict[str, list[dict]]) -> None:
    import bm25s
    import Stemmer

    started = time.time()
    stemmer = Stemmer.Stemmer("dutch")
    ids = [row["_id"] for row in corpus]
    tokens = bm25s.tokenize(
        [passage_text(row) for row in corpus],
        stopwords="nl",
        stemmer=stemmer,
        show_progress=False,
    )
    retriever = bm25s.BM25()
    retriever.index(tokens, show_progress=False)
    for name, queries in sets.items():
        query_tokens = bm25s.tokenize(
            [q["text"] for q in queries],
            stopwords="nl",
            stemmer=stemmer,
            show_progress=False,
        )
        top, _ = retriever.retrieve(query_tokens, k=TOP_K, show_progress=False)
        write_run("bm25", name, queries, np.asarray(top), ids)
    info = {
        "key": "bm25",
        "base": "bm25",
        "kind": "lexical",
        "settings": "bm25s defaults, Dutch stopwords, Dutch Snowball stemmer",
        "seconds": round(time.time() - started, 1),
    }
    (RUNS / "bm25" / "info.json").write_text(json.dumps(info, indent=2))
    print(f"bm25: done in {info['seconds']}s")


def embed(
    model, texts: list[str], kind: str, prompts: dict | None, batch_size: int
) -> np.ndarray:
    options = {
        "batch_size": batch_size,
        "normalize_embeddings": True,
        "convert_to_numpy": True,
        "show_progress_bar": False,
    }
    if prompts is not None:
        return model.encode(texts, prompt=prompts[kind], **options)
    if kind == "query":
        return model.encode_query(texts, **options)
    return model.encode_document(texts, **options)


def load_model(path: Path, remote_code: bool, prompts: dict | None):
    """Load on the GPU of the Mac; fall back to the CPU when the architecture fails there."""
    import torch
    from sentence_transformers import SentenceTransformer

    devices = ["mps", "cpu"] if torch.backends.mps.is_available() else ["cpu"]
    error = None
    for device in devices:
        try:
            model = SentenceTransformer(
                str(path),
                device=device,
                trust_remote_code=remote_code,
                local_files_only=True,
            )
            own_limit = model.max_seq_length
            max_tokens = min(own_limit or DEFAULT_TOKENS, LONG_TOKENS)
            model.max_seq_length = max_tokens
            probe = embed(
                model,
                ["Wie deed het onderzoek naar het vastgoed van Defensie?"],
                "query",
                prompts,
                1,
            )
            if not np.isfinite(probe).all():
                raise RuntimeError("embedding holds NaN or infinity")
            return model, device, max_tokens, own_limit
        except Exception as caught:  # noqa: BLE001 - any failure on one device means: try the next
            error = caught
            print(
                f"  {path.name or path.parent.name} failed on {device}: {type(caught).__name__}: {str(caught)[:200]}"
            )
    raise RuntimeError(f"model could not be loaded on any device: {error}")


def truncated_share(model, texts: list[str], max_tokens: int) -> float | None:
    try:
        encoded = model.tokenizer(
            texts, add_special_tokens=True, truncation=False, verbose=False
        )
        lengths = [len(item) for item in encoded["input_ids"]]
        return round(sum(length > max_tokens for length in lengths) / len(lengths), 4)
    except Exception:  # noqa: BLE001 - a statistic only; never fail the run on it
        return None


def run_model(
    spec: dict,
    seed: str,
    sub: str,
    corpus: list[dict],
    corpus_hash: str,
    sets: dict[str, list[dict]],
    force: bool,
) -> None:
    key = f"{spec['key']}@{seed}" if len(spec.get("seeds", {})) > 1 else spec["key"]
    done = RUNS / key / "info.json"
    if done.exists() and not force:
        info = json.loads(done.read_text())
        files_present = all((RUNS / key / f"{name}.jsonl").exists() for name in sets)
        same_queries = info.get("query_hashes") == {
            name: queries_hash(rows) for name, rows in sets.items()
        }
        same_corpus = info.get("corpus_hash") == corpus_hash
        if same_corpus and files_present and same_queries:
            print(f"{key}: up to date, skipped")
            return

    started = time.time()
    path = MODELS_DIR / spec["dir"] / sub
    prompts = spec.get("prompts")
    model, device, max_tokens, own_limit = load_model(
        path, spec.get("remote_code", False), prompts
    )
    parameters = sum(p.numel() for p in model.parameters())
    batch_size = 64 if parameters < 200e6 else 32 if parameters < 400e6 else 16
    ids = [row["_id"] for row in corpus]
    texts = [passage_text(row) for row in corpus]

    cache = CACHE / key / f"corpus-{corpus_hash}-t{max_tokens}.npy"
    if cache.exists() and not force:
        documents = np.load(cache)
    else:
        documents = embed(model, texts, "document", prompts, batch_size)
        cache.parent.mkdir(parents=True, exist_ok=True)
        np.save(cache, documents)
    if not np.isfinite(documents).all():
        raise RuntimeError(f"{key}: corpus embeddings hold NaN or infinity")

    for name, queries in sets.items():
        vectors = embed(
            model, [q["text"] for q in queries], "query", prompts, batch_size
        )
        scores = vectors @ documents.T
        top = np.argsort(-scores, axis=1)[:, :TOP_K]
        write_run(key, name, queries, top, ids)

    info = {
        "key": key,
        "base": spec["key"],
        "seed": seed,
        "kind": "dense",
        "path": str(path.relative_to(ROOT)),
        "parameters": parameters,
        "dimension": int(documents.shape[1]),
        "device": device,
        "max_tokens": max_tokens,
        "max_tokens_model": own_limit,
        "prompts": prompts
        if prompts is not None
        else dict(getattr(model, "prompts", {}) or {}),
        "prompts_source": "model card"
        if prompts is not None
        else "model configuration",
        "truncated_passages": truncated_share(model, texts, max_tokens),
        "corpus_hash": corpus_hash,
        "query_hashes": {name: queries_hash(rows) for name, rows in sets.items()},
        "seconds": round(time.time() - started, 1),
    }
    done.parent.mkdir(parents=True, exist_ok=True)
    done.write_text(json.dumps(info, indent=2, ensure_ascii=False))
    print(
        f"{key}: {parameters / 1e6:.0f}M parameters, dim {info['dimension']}, {device}, "
        f"truncated {info['truncated_passages']}, {info['seconds']}s"
    )
    del model


def queries_hash(rows: list[dict]) -> str:
    digest = hashlib.sha256()
    for row in rows:
        digest.update(row["_id"].encode())
        digest.update(row["text"].encode())
    return digest.hexdigest()[:12]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--only", nargs="*", help="model keys to run, e.g. gptnl-e5-small bm25"
    )
    parser.add_argument(
        "--force", action="store_true", help="ignore earlier runs and cached embeddings"
    )
    args = parser.parse_args()

    corpus = load_jsonl(BENCH / "corpus.jsonl")
    digest = hashlib.sha256()
    for row in corpus:
        digest.update(row["_id"].encode())
        digest.update(passage_text(row).encode())
    corpus_hash = digest.hexdigest()[:12]
    sets = {
        path.stem: load_jsonl(path)
        for path in sorted((BENCH / "queries").glob("*.jsonl"))
    }
    print(
        f"corpus: {len(corpus)} passages ({corpus_hash}); query sets: "
        + ", ".join(f"{k} ({len(v)})" for k, v in sets.items())
    )

    wanted = set(args.only) if args.only else None
    if wanted is None or "bm25" in wanted:
        run_bm25(corpus, sets)
    for spec in MODELS:
        if wanted is not None and spec["key"] not in wanted:
            continue
        for seed, sub in spec.get("seeds", {"": ""}).items():
            run_model(spec, seed, sub, corpus, corpus_hash, sets, args.force)


if __name__ == "__main__":
    main()
