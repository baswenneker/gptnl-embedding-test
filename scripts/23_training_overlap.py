"""Measure how much of the test documents appears in the GPT-NL Public Corpus.

The fine-tuning set of GPT-NL is not public. Its model card does name the sources, and part
of them are subsets of the GPT-NL Public Corpus, which is. This script cuts every test
passage into windows of 12 words and looks for those exact windows in the subsets below.

A match means that the text was available to GPT-NL, not that a model was trained on it: the
card says that only a small fraction of the data was used. No match means that the text is
not in these subsets; the other sources are not covered.

Downloads about 18 GB, one file at a time per worker, and deletes each file after the scan.

Output: results/training_overlap.json
Run with: uv run --with pyarrow --with ahocorasick-rs python -I scripts/23_training_overlap.py <cache dir>
"""

import json
import re
import sys
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import pyarrow.parquet as pq  # pyright: ignore[reportMissingImports]
from ahocorasick_rs import AhoCorasick  # pyright: ignore[reportMissingImports]

ROOT = Path(__file__).resolve().parent.parent
REPO = "https://huggingface.co/{kind}datasets/GPT-NL/GPT-NL_Public_Corpus/{path}"
# Subsets on the model card, plus the filtered web crawl, which is in the corpus only.
SUBSETS = [
    "common-crawl",
    "dansknaw",
    "wikiwijs",
    "dpc",
    "officiele-bekendmakingen",
    "woogle",
    "rechtspraak",
]
WINDOW = 12
WORKERS = 12
WORD = re.compile(r"[^\W_]+")

_matcher: AhoCorasick


def normalise(text: str) -> str:
    return " ".join(WORD.findall(text.lower()))


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def windows() -> tuple[list[str], list[list[str]]]:
    """Every distinct window, and the documents that contain it."""
    owners: dict[str, set[str]] = defaultdict(set)
    for folder in ("data/benchmark", "data/bedrijf/benchmark"):
        meta = {
            row["_id"]: row["doc"] for row in load(ROOT / folder / "corpus_meta.jsonl")
        }
        for row in load(ROOT / folder / "corpus.jsonl"):
            words = normalise(row["text"]).split()
            for start in range(0, len(words) - WINDOW + 1, WINDOW):
                owners[" ".join(words[start : start + WINDOW])].add(meta[row["_id"]])
    return list(owners), [sorted(docs) for docs in owners.values()]


def start_worker(patterns: list[str]) -> None:
    global _matcher
    _matcher = AhoCorasick(patterns)


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "curl"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def scan(path: str, cache: str) -> tuple[str, int, list[tuple[str, list[int]]]]:
    """All rows of one file that hold at least one window."""
    local = Path(cache) / path.replace("/", "__")
    local.write_bytes(fetch(REPO.format(kind="", path=f"resolve/main/{path}")))
    found, rows = [], 0
    try:
        for batch in pq.ParquetFile(local).iter_batches(
            batch_size=2000, columns=["id", "title", "text"]
        ):
            for row in batch.to_pylist():
                rows += 1
                hits = _matcher.find_matches_as_indexes(
                    normalise(row["text"] or ""), overlapping=True
                )
                if hits:
                    name = f"{row['id']} | {(row['title'] or '')[:120]}"
                    found.append((name, sorted({hit[0] for hit in hits})))
    finally:
        local.unlink()
    return path, rows, found


def main(cache: str) -> None:
    patterns, owners = windows()
    total = Counter(doc for docs in owners for doc in docs)
    print(f"{len(patterns)} windows from {len(total)} documents", flush=True)
    files = []
    for subset in SUBSETS:
        listing = json.loads(
            fetch(REPO.format(kind="api/", path=f"tree/main/{subset}?limit=1000"))
        )
        files += [f["path"] for f in listing if f["path"].endswith(".parquet")]

    seen: dict[str, set[int]] = defaultdict(set)
    best: dict[str, tuple[int, str]] = {}
    rows = Counter()
    with ProcessPoolExecutor(
        WORKERS, initializer=start_worker, initargs=(patterns,)
    ) as pool:
        jobs = [pool.submit(scan, path, cache) for path in files]
        for number, job in enumerate(as_completed(jobs), 1):
            path, count, found = job.result()
            subset = path.split("/")[0]
            rows[subset] += count
            for name, ids in found:
                seen[subset].update(ids)
                for doc, n in Counter(d for i in ids for d in owners[i]).items():
                    best[doc] = max(best.get(doc, (0, "")), (n, f"{subset}: {name}"))
            print(
                f"{number}/{len(files)} {path} {count} rows, {len(found)} hits",
                flush=True,
            )

    per_subset = {
        subset: Counter(doc for i in ids for doc in owners[i])
        for subset, ids in seen.items()
    }
    anywhere = Counter(doc for i in set().union(*seen.values()) for doc in owners[i])
    result = {
        "window_words": WINDOW,
        "rows_scanned": dict(rows),
        "documents": {
            doc: {
                "windows": n,
                "found": anywhere[doc],
                "share": round(anywhere[doc] / n, 4),
                "by_subset": {s: c[doc] for s, c in per_subset.items() if c[doc]},
                "best_row": {"found": best[doc][0], "row": best[doc][1]}
                if doc in best
                else None,
            }
            for doc, n in sorted(total.items())
        },
    }
    out = ROOT / "results" / "training_overlap.json"
    out.write_text(
        json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main(sys.argv[1])
