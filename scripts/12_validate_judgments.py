"""Check the judgments of one batch against prompts/judge_duplicates.md.

Usage: python3 -I scripts/12_validate_judgments.py 03 [--bench bedrijf]
Reads  data/pooling/batches/batch_03.jsonl (candidates)
       data/pooling/judged/batch_03.jsonl  (judgments)
Exit code 1 when a row is missing, extra, out of order or malformed.

Standard library only.
"""

import json
import re
import sys
from pathlib import Path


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
POOL = Path(__file__).resolve().parent.parent / "data" / NAME / "pooling"


def check(batch: str) -> int:
    candidates = [
        json.loads(line)
        for line in (POOL / "batches" / f"batch_{batch}.jsonl").open(encoding="utf-8")
    ]
    path = POOL / "judged" / f"batch_{batch}.jsonl"
    if not path.exists():
        print(f"missing output file: {path}")
        return 1
    errors = 0
    rows = []
    for number, line in enumerate(path.open(encoding="utf-8"), start=1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as error:
            print(f"ERROR line {number}: not valid JSON ({error})")
            errors += 1
    if len(rows) != len(candidates):
        print(f"ERROR: {len(rows)} rows for {len(candidates)} candidates")
        errors += 1
    for number, (row, candidate) in enumerate(zip(rows, candidates), start=1):
        if (row.get("qid"), row.get("candidate")) != (
            candidate["qid"],
            candidate["candidate"],
        ):
            print(
                f"ERROR row {number}: expected {candidate['qid']} / {candidate['candidate']}"
            )
            errors += 1
        if not isinstance(row.get("answers"), bool):
            print(f"ERROR row {number}: answers must be true or false")
            errors += 1
        if not str(row.get("why", "")).strip():
            print(f"ERROR row {number}: why is empty")
            errors += 1
    accepted = sum(row.get("answers") is True for row in rows)
    print(
        f"batch {batch}: {len(candidates)} candidates, {len(rows)} rows, {accepted} accepted, {errors} errors"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) != 2 or not re.fullmatch(r"\d{2}", sys.argv[1]):
        print("usage: python3 -I scripts/12_validate_judgments.py NN")
        sys.exit(2)
    sys.exit(check(sys.argv[1]))
