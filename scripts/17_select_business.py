"""Draw the passages for which a question will be written, for the business benchmark.

Input:   data/bedrijf/corpus.jsonl, data/bedrijf/generated/out/ (questions that exist)
Output:  data/bedrijf/generated/batches/batch_XX.jsonl, for new documents only

Every document gets PER_DOC questions, so every document counts equally. DRAWN_PER_DOC
leaves room for passages without a fact. The register rotates over the documents and within
each document, so each document gets formal, colloquial and jargon questions.

Documents that already have written questions are skipped: adding documents never changes an
existing question. The first 35 documents were drawn with an earlier version of this script,
more than five passages each; scripts/18_build_business_benchmark.py uses the first five.

Standard library only. Run with: python3 -I scripts/17_select_business.py
"""

import json
import random
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "bedrijf"
BATCHES = DATA / "generated" / "batches"
WRITTEN = DATA / "generated" / "out"

SEED = 42
DRAWN_PER_DOC = 6
MIN_PASSAGE_WORDS = 80
BATCH_SIZE = 84  # whole documents: 14 of 6 passages
REGISTERS = ["formeel", "spreektaal", "jargon"]
ACRONYM = re.compile(r"\b[A-Z]{2,6}\b")


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def has_fact(text: str) -> bool:
    """A passage qualifies when it holds something concrete to ask about."""
    return bool(re.search(r"\d", text) or ACRONYM.search(text))


def main() -> None:
    written = sorted(WRITTEN.glob("batch_*.jsonl"))
    known = {
        row["passage_id"].rsplit("-p", 1)[0] for path in written for row in load(path)
    }
    by_doc = defaultdict(list)
    documents = set()
    for passage in load(DATA / "corpus.jsonl"):
        if passage["doc"] in known:
            continue
        documents.add(passage["doc"])
        if not passage["table"] and passage["words"] >= MIN_PASSAGE_WORDS:
            by_doc[passage["doc"]].append(passage)

    rng = random.Random(SEED)
    order = sorted(by_doc)
    rng.shuffle(order)  # mixes the types within a batch
    rows = []
    for index, doc in enumerate(order):
        rng.shuffle(by_doc[doc])
        # Passages with a number or an acronym come first; the rest only fills gaps.
        by_doc[doc].sort(key=lambda passage: not has_fact(passage["text"]))
        drawn = by_doc[doc][:DRAWN_PER_DOC]
        if len(drawn) < DRAWN_PER_DOC:
            print(f"WARNING: {doc} has only {len(drawn)} usable passages")
        for number, passage in enumerate(drawn):
            rows.append(
                {
                    "passage_id": passage["id"],
                    "soort": passage["kind"],
                    "register": REGISTERS[(index + number) % len(REGISTERS)],
                    "title": passage["title"],
                    "text": passage["text"],
                }
            )
    first = len(written) + 1
    for start in range(0, len(rows), BATCH_SIZE):
        number = first + start // BATCH_SIZE
        write(BATCHES / f"batch_{number:02d}.jsonl", rows[start : start + BATCH_SIZE])
    print(
        f"{len(known)} documents have questions; {len(documents)} new ones, "
        f"{len(rows)} passages in {-(-len(rows) // BATCH_SIZE)} batches from {first:02d}"
    )
    for doc in sorted(documents - set(by_doc)):
        print(f"WARNING: {doc} has no usable passage")


if __name__ == "__main__":
    main()
