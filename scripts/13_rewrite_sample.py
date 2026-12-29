"""Select the questions for the follow-up test: same passage, three wordings.

Takes every colloquial ("spreektaal") question of the generated_nl set and writes them,
with their passage and answer span, to batches for prompts/rewrite_questions.md. Each
question then gets two more wordings: one with a single term from the passage, and a
formal one.

Output: data/rewrites/batches/batch_NN.jsonl

Standard library only. Run with: python3 -I scripts/13_rewrite_sample.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "data" / "benchmark"
OUT = ROOT / "data" / "rewrites" / "batches"
BATCH_SIZE = 50


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def main() -> None:
    corpus = {row["_id"]: row for row in load(BENCH / "corpus.jsonl")}
    queries = {
        row["_id"]: row["text"]
        for row in load(BENCH / "queries" / "generated_nl.jsonl")
    }
    rows = []
    for meta in load(BENCH / "meta" / "generated_nl.jsonl"):
        if meta["register"] != "spreektaal":
            continue
        passage_id = meta["id"].removeprefix("g-")
        passage = corpus[passage_id]
        rows.append(
            {
                "passage_id": passage_id,
                "title": passage["title"],
                "text": passage["text"],
                "question": queries[meta["id"]],
                "answer_span": meta["answer_span"],
            }
        )
    OUT.mkdir(parents=True, exist_ok=True)
    for number, start in enumerate(range(0, len(rows), BATCH_SIZE), start=1):
        path = OUT / f"batch_{number:02d}.jsonl"
        with path.open("w", encoding="utf-8") as handle:
            for row in rows[start : start + BATCH_SIZE]:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        print(
            f"{path.relative_to(ROOT)}: {len(rows[start : start + BATCH_SIZE])} questions"
        )


if __name__ == "__main__":
    main()
