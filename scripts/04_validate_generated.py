"""Check the generated questions of one batch against the rules in
prompts/generate_questions.md.

Usage: python3 -I scripts/04_validate_generated.py 03 [--bench bedrijf]
Reads  data/generated/batches/batch_03.jsonl (input passages)
       data/generated/out/batch_03.jsonl     (written questions)
Exit code 1 when a hard rule is broken; warnings do not fail the run.

Standard library only.
"""

import json
import re
import sys
from pathlib import Path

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
BATCHES = ROOT / "data" / NAME / "generated" / "batches"
OUT = ROOT / "data" / NAME / "generated" / "out"

FORBIDDEN = re.compile(
    r"\b(deze brief|de brief|deze passage|de passage|de tekst|bovenstaande|het genoemde|de genoemde|volgens de schrijver)\b",
    re.IGNORECASE,
)
MAX_COPIED_WORDS = 4
REGISTERS = {"formeel", "spreektaal", "jargon"}


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold()


def tokens(text: str) -> list[str]:
    return re.findall(r"[0-9a-zà-ÿ]+", text.casefold())


def longest_copied_run(question: str, passage: str) -> int:
    """Length of the longest run of consecutive words shared with the passage."""
    q, p = tokens(question), tokens(passage)
    grams = set()
    for size in range(1, len(q) + 1):
        found = False
        grams = {tuple(p[i : i + size]) for i in range(len(p) - size + 1)}
        for i in range(len(q) - size + 1):
            if tuple(q[i : i + size]) in grams:
                found = True
                break
        if not found:
            return size - 1
    return len(q)


def check(batch: str) -> int:
    passages = [
        json.loads(line)
        for line in (BATCHES / f"batch_{batch}.jsonl").open(encoding="utf-8")
    ]
    out_path = OUT / f"batch_{batch}.jsonl"
    if not out_path.exists():
        print(f"missing output file: {out_path}")
        return 1
    rows = []
    errors = 0
    for number, line in enumerate(out_path.open(encoding="utf-8"), start=1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as error:
            print(f"ERROR line {number}: not valid JSON ({error})")
            errors += 1
    by_id = {}
    for row in rows:
        if row.get("passage_id") in by_id:
            print(f"ERROR {row.get('passage_id')}: appears twice")
            errors += 1
        by_id[row.get("passage_id")] = row

    warnings = 0
    skipped = 0
    for passage in passages:
        pid = passage["passage_id"]
        row = by_id.get(pid)
        if row is None:
            print(f"ERROR {pid}: no output row")
            errors += 1
            continue
        if row.get("skip"):
            skipped += 1
            if not row.get("skip_reason"):
                print(f"ERROR {pid}: skipped without a reason")
                errors += 1
            continue
        problems = []
        question = (row.get("question_nl") or "").strip()
        english = (row.get("question_en") or "").strip()
        span = (row.get("answer_span") or "").strip()
        if row.get("register") != passage["register"]:
            problems.append(
                f"register is {row.get('register')!r}, expected {passage['register']!r}"
            )
        if not 5 <= len(question.split()) <= 45:
            problems.append(
                f"question_nl has {len(question.split())} words (5-45 allowed)"
            )
        if not question.endswith("?"):
            problems.append("question_nl does not end with a question mark")
        if not english.endswith("?") or len(english.split()) < 5:
            problems.append("question_en is missing or not a question")
        if not span:
            problems.append("answer_span is empty")
        elif normalise(span) not in normalise(passage["text"]):
            problems.append(
                f"answer_span is not a literal quote from the passage: {span!r}"
            )
        elif len(span.split()) > 12:
            problems.append(f"answer_span has {len(span.split())} words (max 12)")
        if span and normalise(span) in normalise(question):
            problems.append("question_nl contains the answer")
        forbidden = FORBIDDEN.search(question)
        if forbidden:
            problems.append(
                f"question_nl refers to the document: {forbidden.group(0)!r}"
            )
        copied = longest_copied_run(question, passage["text"])
        if copied > MAX_COPIED_WORDS:
            problems.append(
                f"question_nl copies {copied} consecutive words from the passage (max {MAX_COPIED_WORDS})"
            )
        for problem in problems:
            print(f"ERROR {pid}: {problem}")
        errors += len(problems)

    extra = set(by_id) - {passage["passage_id"] for passage in passages}
    for pid in sorted(str(item) for item in extra):
        print(f"ERROR {pid}: not in the input batch")
        errors += 1

    print(
        f"batch {batch}: {len(passages)} passages, {len(rows)} rows, {skipped} skipped, {errors} errors, {warnings} warnings"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) != 2 or not re.fullmatch(r"\d{2}", sys.argv[1]):
        print("usage: python3 -I scripts/04_validate_generated.py NN")
        sys.exit(2)
    sys.exit(check(sys.argv[1]))
