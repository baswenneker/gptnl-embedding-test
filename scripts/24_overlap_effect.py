"""Compare the business scores with and without documents found in the Public Corpus.

scripts/23_training_overlap.py measures how much of each test document is in the corpus that
the training data of GPT-NL builds on. This script leaves out every document of which at
least THRESHOLD of the text was found, and scores the remaining questions again.

Output: results/bedrijf/overlap_effect.json, shares and differences as fractions.
Standard library only. Run with: python3 -I scripts/24_overlap_effect.py
"""

import importlib.util
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results" / "bedrijf"
THRESHOLD = 0.05
SEED = 42
SAMPLES = 5000

_spec = importlib.util.spec_from_file_location(
    "document_bootstrap", ROOT / "scripts" / "21_document_bootstrap.py"
)
assert _spec and _spec.loader
shared = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(shared)


def interval(gaps: list[float]) -> dict[str, float]:
    rng = random.Random(SEED)
    means = sorted(
        sum(rng.choices(gaps, k=len(gaps))) / len(gaps) for _ in range(SAMPLES)
    )
    return {
        "mean": sum(gaps) / len(gaps),
        "lo": means[int(0.025 * SAMPLES)],
        "hi": means[int(0.975 * SAMPLES) - 1],
    }


def main() -> None:
    overlap = json.loads(
        (ROOT / "results" / "training_overlap.json").read_text("utf-8")
    )
    share = {doc: row["share"] for doc, row in overlap["documents"].items()}
    out: dict = {"threshold": THRESHOLD, "sets": {}}
    for name in ("bedrijf_nl", "bedrijf_en"):
        score = shared.hits(shared.load(RESULTS / "per_query" / f"{name}.jsonl"))
        meta = shared.load(shared.META / f"{name}.jsonl")
        groups = {
            "all": meta,
            "not_found": [q for q in meta if share[q["doc"]] < THRESHOLD],
            "found": [q for q in meta if share[q["doc"]] >= THRESHOLD],
            "cao_not_found": [
                q for q in meta if q["soort"] == "cao" and share[q["doc"]] < THRESHOLD
            ],
            "cao_found": [
                q for q in meta if q["soort"] == "cao" and share[q["doc"]] >= THRESHOLD
            ],
        }
        out["sets"][name] = {
            group: {
                "documents": len({q["doc"] for q in rows}),
                "questions": len(rows),
                "hit@5": {
                    model: sum(values[q["id"]] for q in rows) / len(rows)
                    for model, values in sorted(score.items())
                },
                "pairs": [
                    {"model": model, "versus": versus}
                    | interval(
                        [score[model][q["id"]] - score[versus][q["id"]] for q in rows]
                    )
                    for model, versus in shared.PAIRS
                ],
            }
            for group, rows in groups.items()
            if rows
        }
        for group, row in out["sets"][name].items():
            print(
                f"\n{name} {group}: {row['documents']} documents, {row['questions']} questions"
            )
            for p in row["pairs"]:
                low, high = 100 * p["lo"], 100 * p["hi"]
                print(
                    f"  {p['model']} {100 * row['hit@5'][p['model']]:.1f} - {p['versus']}"
                    f" {100 * row['hit@5'][p['versus']]:.1f}: {100 * p['mean']:+.1f}"
                    f" ({low:+.1f} to {high:+.1f})"
                )
    path = RESULTS / "overlap_effect.json"
    path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
