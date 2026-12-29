"""Check whether the business results depend on the choice of documents.

scripts/07_score.py resamples questions. Questions about one document share its layout and
wording, so this script resamples whole documents instead and compares hit@5 again.

Output: results/bedrijf/by_document.json, one row per pair of models with the mean
difference and its 95% interval, as fractions.

Standard library only. Run with: python3 -I scripts/21_document_bootstrap.py
"""

import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results" / "bedrijf"
META = ROOT / "data" / "bedrijf" / "benchmark" / "meta"

SEED = 42
SAMPLES = 5000
SMALL, ROBBERT = "gptnl-e5-small", "gptnl-robbert-2026"
PAIRS = [
    (SMALL, "multilingual-e5-small"),
    (SMALL, "bge-m3"),
    (SMALL, "snowflake-arctic-l-v2"),
    (SMALL, "e5-nl-small"),
    (SMALL, "bm25"),
    (ROBBERT, "bm25"),
]


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def hits(rows: list[dict]) -> dict[str, dict[str, float]]:
    """Model -> question -> hit@5, as the mean over the seeds of the model."""
    seeds: dict = defaultdict(lambda: defaultdict(list))
    for row in rows:
        for run, rank in row["first_rank"].items():
            seeds[run.split("@")[0]][row["qid"]].append(rank is not None and rank <= 5)
    return {
        model: {qid: sum(values) / len(values) for qid, values in questions.items()}
        for model, questions in seeds.items()
    }


def mean(gaps: dict[str, list[float]], sample: list[str]) -> float:
    values = [gap for doc in sample for gap in gaps[doc]]
    return sum(values) / len(values)


def main() -> None:
    out = []
    for name in ("bedrijf_nl", "bedrijf_en"):
        score = hits(load(RESULTS / "per_query" / f"{name}.jsonl"))
        documents = defaultdict(list)
        for row in load(META / f"{name}.jsonl"):
            documents[row["doc"]].append(row["id"])
        names = sorted(documents)
        rng = random.Random(SEED)
        for model, versus in PAIRS:
            gaps = {
                doc: [score[model][q] - score[versus][q] for q in documents[doc]]
                for doc in names
            }

            means = sorted(
                mean(gaps, rng.choices(names, k=len(names))) for _ in range(SAMPLES)
            )
            row = {
                "set": name,
                "model": model,
                "versus": versus,
                "documents": len(names),
                "mean": mean(gaps, names),
                "lo": means[int(0.025 * SAMPLES)],
                "hi": means[int(0.975 * SAMPLES) - 1],
            }
            out.append(row)
            print(
                f"{name}  {model} - {versus}: {100 * row['mean']:+.1f} "
                f"({100 * row['lo']:+.1f} to {100 * row['hi']:+.1f})"
            )
    path = RESULTS / "by_document.json"
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
