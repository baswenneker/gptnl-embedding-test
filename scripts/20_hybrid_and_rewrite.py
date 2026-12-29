"""Two follow-up measurements for people who build a search system.

hybrid   Reciprocal rank fusion of BM25 with each embedding model, on the runs that
         already exist. Nothing is tuned: k = 60, equal weights. Passages that share no
         word with the question (BM25 score 0) are left out of the keyword list, as a
         search engine does. "weights" shows other weights for the keyword list, for the
         small GPT-NL model only and on the same questions, so read it as exploration.
rewrite  The colloquial questions, rewritten by a small LLM that never saw a passage
         (scripts/19_blind_rewrite.py), searched again with every model. The LLM did
         every question three times (rewritten.jsonl, rewritten_2.jsonl and
         rewritten_3.jsonl). One pass is too noisy, so the scores are averages.

Output: results/extra.json, results/extra.md and the rewritten runs in results/rewrite/.

Run with: uv run python -I scripts/20_hybrid_and_rewrite.py [folder with rewritten*.jsonl]
Without the folder the script reads data/rewrite/rewritten.jsonl.
"""

import hashlib
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path
from types import ModuleType

import bm25s
import numpy as np
import Stemmer

ROOT = Path(__file__).resolve().parent.parent
RRF_K = 60
BOOTSTRAP = 5000
METRICS = ("hit@1", "hit@5", "hit@10", "mrr@10")

# name: (benchmark folder, runs folder, query set)
SETS = {
    "generated_nl": ("data/benchmark", "results/runs"),
    "generated_en": ("data/benchmark", "results/runs"),
    "kamervragen_nl": ("data/benchmark", "results/runs"),
    "bedrijf_nl": ("data/bedrijf/benchmark", "results/bedrijf/runs"),
    "bedrijf_en": ("data/bedrijf/benchmark", "results/bedrijf/runs"),
}
REWRITE = {
    "ovh": ("data/benchmark", "results/runs", "variant_spreektaal_nl"),
    "bed": ("data/bedrijf/benchmark", "results/bedrijf/runs", "bedrijf_nl"),
}


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    if spec is None or spec.loader is None:
        raise SystemExit(f"cannot load scripts/{name}.py")
    module = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, sys.argv[:1]
    spec.loader.exec_module(module)
    sys.argv = argv
    return module


score = load("07_score")
runner = load("06_run_models")
WEIGHTS = (0.1, 0.25, 0.5, 1.0)


def tops(folder: Path, name: str) -> dict[str, list[str]]:
    return {
        row["qid"]: row["top"] for row in score.load_jsonl(folder / f"{name}.jsonl")
    }


def keyword_tops(corpus: list[dict], queries: list[dict]) -> dict[str, list[str]]:
    """BM25 with the settings of scripts/06_run_models.py, without zero-score passages."""
    stemmer = Stemmer.Stemmer("dutch")

    def tokens(texts: list[str]):
        return bm25s.tokenize(
            texts, stopwords="nl", stemmer=stemmer, show_progress=False
        )

    retriever = bm25s.BM25()
    retriever.index(
        tokens([runner.passage_text(row) for row in corpus]), show_progress=False
    )
    top, scores = retriever.retrieve(
        tokens([query["text"] for query in queries]),
        k=runner.TOP_K,
        show_progress=False,
    )
    return {
        query["_id"]: [
            corpus[int(index)]["_id"]
            for index, value in zip(top[row], scores[row], strict=True)
            if value > 0
        ]
        for row, query in enumerate(queries)
    }


def fuse(words: list[str], dense: list[str], weight: float = 1.0) -> list[str]:
    points: dict[str, float] = defaultdict(float)
    for ranking, share in ((words, weight), (dense, 1.0)):
        for rank, passage in enumerate(ranking, 1):
            points[passage] += share / (RRF_K + rank)
    return sorted(points, key=lambda passage: (-points[passage], passage))


def measure(ranking: dict, qrels: dict, queries: list[str]) -> dict[str, np.ndarray]:
    values = [score.query_metrics(ranking[q], qrels[q]) for q in queries]
    return {metric: np.array([v[metric] for v in values]) for metric in METRICS}


def average(parts: list[dict[str, np.ndarray]]) -> dict[str, np.ndarray]:
    return {metric: np.mean([p[metric] for p in parts], axis=0) for metric in METRICS}


def change(new: np.ndarray, old: np.ndarray) -> dict[str, float]:
    """Paired bootstrap over the questions of the difference new minus old."""
    rng = np.random.default_rng(score.SEED)
    delta = new - old
    means = delta[rng.integers(0, len(delta), (BOOTSTRAP, len(delta)))].mean(axis=1)
    low, high = np.percentile(means, [2.5, 97.5])
    return {
        "mean": round(float(delta.mean()), 6),
        "lo": round(float(low), 6),
        "hi": round(float(high), 6),
    }


def models(runs: Path) -> dict[str, list[Path]]:
    """Runs per model; the seeds of one model are averaged, as in scripts/07_score.py."""
    grouped: dict[str, list[Path]] = defaultdict(list)
    for info in sorted(runs.glob("*/info.json")):
        grouped[json.loads(info.read_text())["base"]].append(info.parent)
    return grouped


def summary(values: dict[str, np.ndarray]) -> dict[str, float]:
    return {metric: round(float(v.mean()), 6) for metric, v in values.items()}


def hybrid() -> dict:
    result: dict = {}
    for name, (bench, runs) in SETS.items():
        qrels = score.load_qrels(ROOT / bench / "qrels" / f"{name}.tsv")
        words = keyword_tops(
            score.load_jsonl(ROOT / bench / "corpus.jsonl"),
            score.load_jsonl(ROOT / bench / "queries" / f"{name}.jsonl"),
        )
        short = sum(len(top) < runner.TOP_K for top in words.values())
        print(f"{name}: {short} of {len(words)} keyword lists held zero-score passages")
        meta = score.load_jsonl(ROOT / bench / "meta" / f"{name}.jsonl")
        groups: dict[str, list[str]] = {"all": list(words)}
        for row in meta:
            if row.get("register"):
                groups.setdefault(f"register:{row['register']}", []).append(row["id"])
        result[name] = {}
        for group, queries in groups.items():
            rows = {}
            for model, folders in models(ROOT / runs).items():
                if model == "bm25":
                    continue
                alone, fused = [], []
                for folder in folders:
                    dense = tops(folder, name)
                    alone.append(measure(dense, qrels, queries))
                    both = {q: fuse(words[q], dense[q]) for q in queries}
                    fused.append(measure(both, qrels, queries))
                old, new = average(alone), average(fused)
                rows[model] = {
                    "alone": summary(old),
                    "hybrid": summary(new),
                    "change": {m: change(new[m], old[m]) for m in METRICS},
                }
            weights = {}
            for weight in WEIGHTS:
                parts = []
                for folder in models(ROOT / runs)["gptnl-e5-small"]:
                    dense = tops(folder, name)
                    both = {q: fuse(words[q], dense[q], weight) for q in queries}
                    parts.append(measure(both, qrels, queries))
                weights[str(weight)] = summary(average(parts))
            result[name][group] = {
                "n": len(queries),
                "models": rows,
                "weights": weights,
            }
    return result


def rewritten_rows(folder: Path | None) -> dict[str, str]:
    kept = ROOT / "data/rewrite/rewritten.jsonl"
    if folder:
        rows = [
            row
            for path in sorted(folder.glob("rewritten*.jsonl"))
            for row in score.load_jsonl(path)
        ]
        found = {str(row["id"]): row["rewritten"] for row in score.load_jsonl(kept)}
        found |= {str(row["id"]): row["rewritten"].strip() for row in rows}
        kept.write_text(
            "".join(
                json.dumps({"id": int(i), "rewritten": found[i]}, ensure_ascii=False)
                + "\n"
                for i in sorted(found, key=int)
            ),
            encoding="utf-8",
        )
    return {str(row["id"]): row["rewritten"] for row in score.load_jsonl(kept)}


def rewrite(folder: Path | None) -> dict:
    key = json.loads((ROOT / "data/rewrite/key.json").read_text(encoding="utf-8"))
    texts = {"rewritten": rewritten_rows(folder)}
    for path in sorted((ROOT / "data/rewrite").glob("rewritten_*.jsonl")):
        texts[path.stem] = {
            str(row["id"]): row["rewritten"] for row in score.load_jsonl(path)
        }
    for label, text in texts.items():
        if set(text) != set(key) or not all(text.values()):
            raise SystemExit(f"{label}.jsonl does not match data/rewrite/key.json")
    result = {}
    for kind, (bench, runs, name) in REWRITE.items():
        sets = {
            label: [
                {"_id": entry["qid"], "text": text[number]}
                for number, entry in key.items()
                if entry["set"] == kind
            ]
            for label, text in texts.items()
        }
        corpus = score.load_jsonl(ROOT / bench / "corpus.jsonl")
        digest = hashlib.sha256()
        for row in corpus:
            digest.update(row["_id"].encode())
            digest.update(runner.passage_text(row).encode())
        target = ROOT / "results/rewrite" / kind
        # The runner writes to its module-level folder; the module is loaded by path.
        vars(runner)["RUNS"] = target
        runner.run_bm25(corpus, sets)
        for spec in runner.MODELS:
            for seed, sub in spec.get("seeds", {"": ""}).items():
                runner.run_model(
                    spec, seed, sub, corpus, digest.hexdigest()[:12], sets, False
                )
        qrels = score.load_qrels(ROOT / bench / "qrels" / f"{name}.tsv")
        queries = [row["_id"] for row in sets["rewritten"]]
        old_rows = [
            {"_id": entry["qid"], "text": entry["text"]}
            for entry in key.values()
            if entry["set"] == kind
        ]
        words_old = keyword_tops(corpus, old_rows)
        words_new = {label: keyword_tops(corpus, rows) for label, rows in sets.items()}
        table = {}
        for model, folders in models(target).items():
            parts: dict[str, list] = defaultdict(list)
            passes: dict[str, list] = defaultdict(list)
            for path in folders:
                old = tops(ROOT / runs / path.name, name)
                parts["original"].append(measure(old, qrels, queries))
                for label in sets:
                    new = tops(path, label)
                    measured = measure(new, qrels, queries)
                    parts["rewritten"].append(measured)
                    passes[label].append(measured)
                    # Original and rewritten fused: a safety net for a bad rewrite.
                    both = {q: fuse(old[q], new[q]) for q in queries}
                    parts["both"].append(measure(both, qrels, queries))
                    if model != "bm25":
                        mixed = {q: fuse(words_new[label][q], new[q]) for q in queries}
                        parts["rewritten_hybrid"].append(measure(mixed, qrels, queries))
                if model != "bm25":
                    plain = {q: fuse(words_old[q], old[q]) for q in queries}
                    parts["hybrid"].append(measure(plain, qrels, queries))
            means = {label: average(values) for label, values in parts.items()}
            table[model] = {label: summary(values) for label, values in means.items()}
            table[model]["passes"] = [
                summary(average(values))["hit@5"] for values in passes.values()
            ]
            table[model]["change"] = {
                label: change(values["hit@5"], means["original"]["hit@5"])
                for label, values in means.items()
                if label != "original"
            }
        result[kind] = {"n": len(queries), "models": table}
    return result


def cell(value: dict) -> str:
    return f"{value['mean'] * 100:+.1f} ({value['lo'] * 100:+.1f} to {value['hi'] * 100:+.1f})"


def report(extra: dict) -> str:
    lines = [f"# Hybrid search (reciprocal rank fusion with BM25, k = {RRF_K})", ""]
    for name, groups in extra["hybrid"].items():
        for group, data in groups.items():
            lines += [f"## {name}, {group} (n = {data['n']})", ""]
            lines += [
                "| Model | hit@5 | hybrid | change | hit@1 change |",
                "|---|---|---|---|---|",
            ]
            for model, row in data["models"].items():
                lines.append(
                    f"| {model} | {row['alone']['hit@5'] * 100:.1f} | "
                    f"{row['hybrid']['hit@5'] * 100:.1f} | {cell(row['change']['hit@5'])} | "
                    f"{cell(row['change']['hit@1'])} |"
                )
            lines += [
                "",
                "gptnl-e5-small, weight of the keyword list: "
                + ", ".join(
                    f"{w} -> {v['hit@5'] * 100:.1f}" for w, v in data["weights"].items()
                ),
                "",
            ]
    for kind, data in extra.get("rewrite", {}).items():
        lines += [f"# Blind rewrite, {kind} (n = {data['n']}), hit@5", ""]
        lines += [
            "| Model | original | rewritten | change | both | hybrid | rewritten + hybrid | change |"
        ]
        lines += ["|---|---|---|---|---|---|---|---|"]
        for model, row in data["models"].items():
            mixed, plain = row.get("rewritten_hybrid"), row.get("hybrid")
            lines.append(
                f"| {model} | {row['original']['hit@5'] * 100:.1f} | "
                f"{row['rewritten']['hit@5'] * 100:.1f} | {cell(row['change']['rewritten'])} | "
                f"{row['both']['hit@5'] * 100:.1f} | "
                + (
                    f"{plain['hit@5'] * 100:.1f} | {mixed['hit@5'] * 100:.1f} | "
                    f"{cell(row['change']['rewritten_hybrid'])} |"
                    if mixed and plain
                    else "| | |"
                )
            )
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    extra = {"rrf_k": RRF_K, "hybrid": hybrid()}
    if folder or (ROOT / "data/rewrite/rewritten.jsonl").exists():
        extra["rewrite"] = rewrite(folder)
    (ROOT / "results/extra.json").write_text(json.dumps(extra, indent=1))
    (ROOT / "results/extra.md").write_text(report(extra), encoding="utf-8")
    print(report(extra))


if __name__ == "__main__":
    main()
