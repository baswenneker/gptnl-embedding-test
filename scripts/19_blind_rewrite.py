"""Prepare the blind rewrite test: colloquial questions without any link to their passage.

The rewriter sees an opaque number and the question, nothing else. The key that maps the
number back to the question stays in data/rewrite/key.json.

One pass of a rewriter is noisy, so scripts/20_hybrid_and_rewrite.py averages the passes in
data/rewrite/rewritten.jsonl, rewritten_2.jsonl and rewritten_3.jsonl.

Run with: python3 -I scripts/19_blind_rewrite.py <output file for the rewriter>
"""

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COLLECTIONS = {
    "ovh": "brieven van ministers aan de Tweede Kamer",
    "bed": "polisvoorwaarden, cao's, handleidingen van apparaten, contractvoorwaarden "
    "en personeelsdocumenten van bedrijven",
}


def rows(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def main() -> None:
    key_path = ROOT / "data/rewrite/key.json"
    text_path = ROOT / "data/rewrite/rewritten.jsonl"
    old_key = json.loads(key_path.read_text()) if key_path.exists() else {}
    old_text = {str(row["id"]): row for row in rows(text_path)} if old_key else {}

    questions = [
        ("ovh", row["_id"], row["text"])
        for row in rows(ROOT / "data/benchmark/queries/variant_spreektaal_nl.jsonl")
    ]
    meta = rows(ROOT / "data/bedrijf/benchmark/meta/bedrijf_nl.jsonl")
    colloquial = {row["id"] for row in meta if row["register"] == "spreektaal"}
    questions += [
        ("bed", row["_id"], row["text"])
        for row in rows(ROOT / "data/bedrijf/benchmark/queries/bedrijf_nl.jsonl")
        if row["_id"] in colloquial
    ]
    # A question that was rewritten before keeps its number and its rewrite.
    key = {
        number: entry
        for number, entry in old_key.items()
        if (entry["set"], entry["qid"], entry["text"]) in set(questions)
        and number in old_text
    }
    done = {(entry["set"], entry["qid"]) for entry in key.values()}
    new = [question for question in questions if question[:2] not in done]
    random.Random(2026).shuffle(new)
    first = max(map(int, old_key), default=0) + 1
    lines = []
    for number, (kind, query, text) in enumerate(new, first):
        key[str(number)] = {"set": kind, "qid": query, "text": text}
        lines.append(
            json.dumps(
                {"id": number, "collection": COLLECTIONS[kind], "question": text},
                ensure_ascii=False,
            )
        )
    Path(sys.argv[1]).write_text("\n".join(lines) + "\n", encoding="utf-8")
    key_path.write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    text_path.write_text(
        "".join(
            json.dumps(old_text[number], ensure_ascii=False) + "\n"
            for number in key
            if number in old_text
        ),
        encoding="utf-8",
    )
    print(f"{len(lines)} questions to rewrite, {len(done)} kept")


if __name__ == "__main__":
    main()
