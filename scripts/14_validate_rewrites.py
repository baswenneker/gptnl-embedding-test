"""Check the rewritten questions of one batch against prompts/rewrite_questions.md.

Usage: python3 -I scripts/14_validate_rewrites.py 01
Reads  data/rewrites/batches/batch_01.jsonl (passages with the colloquial question)
       data/rewrites/out/batch_01.jsonl     (the two new wordings)
Exit code 1 when a rule is broken.

Standard library only.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BATCHES = ROOT / "data" / "rewrites" / "batches"
OUT = ROOT / "data" / "rewrites" / "out"

FORBIDDEN = re.compile(
    r"\b(deze brief|de brief|deze passage|de passage|de tekst|bovenstaande|het genoemde|de genoemde|volgens de schrijver)\b",
    re.IGNORECASE,
)
MAX_COPIED_WORDS = 4
MIN_KEPT = (
    0.5  # share of the words of the original question that the middle wording keeps
)


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold()


def tokens(text: str) -> list[str]:
    return re.findall(r"[0-9a-zà-ÿ]+", text.casefold())


def longest_copied_run(question: str, passage: str) -> int:
    """Length of the longest run of consecutive words shared with the passage."""
    q, p = tokens(question), tokens(passage)
    for size in range(1, len(q) + 1):
        grams = {tuple(p[i : i + size]) for i in range(len(p) - size + 1)}
        if not any(tuple(q[i : i + size]) in grams for i in range(len(q) - size + 1)):
            return size - 1
    return len(q)


def question_problems(label: str, question: str, passage: dict) -> list[str]:
    problems = []
    if not 5 <= len(question.split()) <= 45:
        problems.append(f"{label} has {len(question.split())} words (5-45 allowed)")
    if not question.endswith("?"):
        problems.append(f"{label} does not end with a question mark")
    if normalise(passage["answer_span"]) in normalise(question):
        problems.append(f"{label} contains the answer")
    forbidden = FORBIDDEN.search(question)
    if forbidden:
        problems.append(f"{label} refers to the document: {forbidden.group(0)!r}")
    copied = longest_copied_run(question, passage["text"])
    if copied > MAX_COPIED_WORDS:
        problems.append(
            f"{label} copies {copied} consecutive words from the passage (max {MAX_COPIED_WORDS})"
        )
    return problems


def row_problems(row: dict, passage: dict) -> list[str]:
    term = (row.get("term") or "").strip()
    middle = (row.get("question_tussen") or "").strip()
    formal = (row.get("question_formeel") or "").strip()
    original = passage["question"]
    span = normalise(passage["answer_span"])
    problems = []
    if not 1 <= len(term.split()) <= 3:
        problems.append(f"term has {len(term.split())} words (1-3 allowed)")
    elif normalise(term) not in normalise(passage["text"]):
        problems.append(f"term is not a literal quote from the passage: {term!r}")
    elif normalise(term) in normalise(original):
        problems.append(f"term already appears in the original question: {term!r}")
    elif normalise(term) in span or span in normalise(term):
        problems.append(f"term overlaps the answer: {term!r}")
    elif normalise(term) not in normalise(middle):
        problems.append(f"question_tussen does not contain the term {term!r}")
    problems += question_problems("question_tussen", middle, passage)
    problems += question_problems("question_formeel", formal, passage)
    if normalise(middle) == normalise(original):
        problems.append("question_tussen equals the original question")
    if normalise(formal) in (normalise(middle), normalise(original)):
        problems.append("question_formeel equals another wording")
    if formal and not formal[0].isupper():
        problems.append("question_formeel does not start with a capital letter")
    kept = set(tokens(original)) & set(tokens(middle))
    share = len(kept) / max(len(set(tokens(original))), 1)
    if share < MIN_KEPT:
        problems.append(
            f"question_tussen keeps {share:.0%} of the words of the original (min {MIN_KEPT:.0%})"
        )
    return problems


def check(batch: str) -> int:
    with (BATCHES / f"batch_{batch}.jsonl").open(encoding="utf-8") as handle:
        passages = [json.loads(line) for line in handle if line.strip()]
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

    skipped = 0
    for passage in passages:
        pid = passage["passage_id"]
        row = by_id.get(pid)
        if row is None:
            print(f"ERROR {pid}: no output row")
            errors += 1
        elif row.get("skip"):
            skipped += 1
            if not row.get("skip_reason"):
                print(f"ERROR {pid}: skipped without a reason")
                errors += 1
        else:
            problems = row_problems(row, passage)
            for problem in problems:
                print(f"ERROR {pid}: {problem}")
            errors += len(problems)

    extra = set(by_id) - {passage["passage_id"] for passage in passages}
    for pid in sorted(str(item) for item in extra):
        print(f"ERROR {pid}: not in the input batch")
        errors += 1

    print(
        f"batch {batch}: {len(passages)} questions, {len(rows)} rows, {skipped} skipped, {errors} errors"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) != 2 or not re.fullmatch(r"\d{2}", sys.argv[1]):
        print("usage: python3 -I scripts/14_validate_rewrites.py NN")
        sys.exit(2)
    sys.exit(check(sys.argv[1]))
