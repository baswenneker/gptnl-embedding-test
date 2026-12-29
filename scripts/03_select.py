"""Select what goes into the two query sets.

1. Human-written set: filter the raw question/answer pairs from parliamentary
   questions with fixed rules, so the selection is reproducible.
   -> data/kamervragen/queries.jsonl
2. Generated set: draw the letter passages for which a question will be written,
   and split them into batches for the question writer.
   -> data/generated/sample.jsonl, data/generated/batches/batch_XX.jsonl

Standard library only. Run with: python3 -I scripts/03_select.py
"""

import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "data" / "corpus.jsonl"
PAIRS_RAW = ROOT / "data" / "kamervragen" / "pairs_raw.jsonl"
QUERIES = ROOT / "data" / "kamervragen" / "queries.jsonl"
SAMPLE = ROOT / "data" / "generated" / "sample.jsonl"
BATCHES = ROOT / "data" / "generated" / "batches"

SEED = 42
MAIN_SAMPLE = (
    330  # 300 questions wanted, plus a margin for passages without a usable fact
)
MAX_PER_LETTER = 4  # keeps one long letter from dominating the main sample
MAX_PER_DEFENCE_LETTER = 10
MIN_PASSAGE_WORDS = 80
BATCH_SIZE = 60
REGISTERS = ["formeel", "spreektaal", "jargon"]

# A question that leans on the surrounding document cannot be understood alone.
DEPENDENT = re.compile(
    r"\b(dit|deze|dat|die)\s+(bericht|berichten|artikel|artikelen|uitspraak|uitspraken|uitzending|onderzoek|"
    r"rapport|signaal|signalen|cijfers|situatie|conclusie|conclusies|constatering|analyse|gevallen|geval|"
    r"voorbeeld|voorbeelden|brief|casus|zaak|incident|incidenten|ontwikkeling|ontwikkelingen|vragen|keuze|"
    r"werkwijze|praktijk|praktijken|maatregel|maatregelen|bevindingen|berichtgeving|oproep)\b"
    r"|\b(bovenstaande|bovengenoemde|voornoemde|eerdergenoemde|genoemde|betreffende|desbetreffende)\b"
    r"|\bhierboven\b|\bvoorgaande\b",
    re.IGNORECASE,
)
STARTS_DEPENDENT = re.compile(
    r"^(Zo ja|Zo nee|Zo niet|Indien|En zo|Waarom (wel|niet)\b|Hoe dan\b)", re.IGNORECASE
)
AWARE = re.compile(
    r"^(Bent|Is|Zijn)\s+(u|de minister|de ministers|de staatssecretaris|het kabinet)\b.{0,60}\b(bekend|op de hoogte)\b"
    r"|^(Kent|Heeft|Hebt)\s+u\b.{0,40}\b(kennis\s?genomen|gelezen|gezien|vernomen)\b"
    r"|^Herinnert u zich\b"
    r"|^Kent u\b",
    re.IGNORECASE,
)
PROCEDURAL = re.compile(
    r"afzonderlijk\b.{0,20}\bbeantwoord|vóór het\b.{0,30}\bdebat|voor het\b.{0,30}\bdebat\b.{0,20}\bbeantwoord",
    re.IGNORECASE,
)
REFERS_ELSEWHERE = re.compile(
    r"^(Zie|Ik verwijs|Hiervoor verwijs|Voor het antwoord)\b", re.IGNORECASE
)
ACRONYM = re.compile(r"\b[A-Z]{2,6}\b")


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle]


def write(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def filter_questions(pairs: list[dict], corpus: dict[str, dict]) -> list[dict]:
    reasons = Counter()
    kept = []
    for pair in pairs:
        question = pair["question"]
        first_answer = corpus[pair["passage_ids"][0]]["text"]
        word_count = len(question.split())
        if word_count < 8:
            reason = "too short"
        elif word_count > 90:
            reason = "too long"
        elif "?" not in question:
            reason = "not a question"
        elif STARTS_DEPENDENT.search(question):
            reason = "starts as a follow-up"
        elif AWARE.search(question):
            reason = "asks only whether the minister knows a report"
        elif PROCEDURAL.search(question):
            reason = "procedural"
        elif DEPENDENT.search(question):
            reason = "refers to the surrounding document"
        elif REFERS_ELSEWHERE.search(first_answer) and pair["answer_words"] < 60:
            reason = "answer refers to another answer"
        else:
            reason = ""
        if reason:
            reasons[reason] += 1
            continue
        kept.append(
            {
                "id": pair["id"],
                "text": question,
                "passage_ids": pair["passage_ids"],
                "doc": pair["doc"],
                "defensie": pair["defensie"],
                "ministeries": pair["ministeries"],
            }
        )
    print(f"parliamentary questions: {len(pairs)} raw -> {len(kept)} kept")
    for reason, count in reasons.most_common():
        print(f"  dropped {count:3d}: {reason}")
    print(
        f"  kept from {len({q['doc'] for q in kept})} documents, Defensie: {sum(q['defensie'] for q in kept)}"
    )
    return kept


def has_fact(text: str) -> bool:
    """A passage qualifies when it holds something concrete to ask about."""
    return bool(re.search(r"\d", text) or ACRONYM.search(text))


def draw_sample(corpus: list[dict]) -> list[dict]:
    rng = random.Random(SEED)
    eligible = [
        passage
        for passage in corpus
        if passage["kind"] == "brief"
        and not passage["table"]
        and passage["words"] >= MIN_PASSAGE_WORDS
        and has_fact(passage["text"])
    ]
    by_doc = defaultdict(list)
    for passage in eligible:
        by_doc[passage["doc"]].append(passage)

    pool = []
    for doc in sorted(by_doc):
        passages = by_doc[doc]
        pool.extend(rng.sample(passages, min(MAX_PER_LETTER, len(passages))))
    main = rng.sample(pool, min(MAIN_SAMPLE, len(pool)))
    main_ids = {passage["id"] for passage in main}

    defence_extra = []
    for doc in sorted(by_doc):
        passages = [p for p in by_doc[doc] if p["defensie"]]
        if not passages:
            continue
        already = sum(p["id"] in main_ids for p in passages)
        rest = [p for p in passages if p["id"] not in main_ids]
        room = max(0, MAX_PER_DEFENCE_LETTER - already)
        defence_extra.extend(rng.sample(rest, min(room, len(rest))))

    rows = []
    for stratum, passages in (("main", main), ("defensie_extra", defence_extra)):
        for passage in passages:
            rows.append(
                {
                    "passage_id": passage["id"],
                    "stratum": stratum,
                    "register": REGISTERS[len(rows) % len(REGISTERS)],
                    "defensie": passage["defensie"],
                    "title": passage["title"],
                    "text": passage["text"],
                }
            )
    ministries = Counter((p["ministeries"] or ["(onbekend)"])[0] for p in main)
    print(
        f"letter passages eligible: {len(eligible)} in {len(by_doc)} letters; pool after per-letter cap: {len(pool)}"
    )
    print(
        f"main sample: {len(main)} passages from {len({p['doc'] for p in main})} letters, Defensie in main: {sum(p['defensie'] for p in main)}"
    )
    print(f"extra Defensie passages: {len(defence_extra)}")
    print("main sample per ministry:", dict(ministries.most_common()))
    return rows


def main() -> None:
    corpus = load(CORPUS)
    by_id = {passage["id"]: passage for passage in corpus}

    write(QUERIES, filter_questions(load(PAIRS_RAW), by_id))

    rows = draw_sample(corpus)
    write(SAMPLE, rows)
    BATCHES.mkdir(parents=True, exist_ok=True)
    for old in BATCHES.glob("batch_*.jsonl"):
        old.unlink()
    for start in range(0, len(rows), BATCH_SIZE):
        write(
            BATCHES / f"batch_{start // BATCH_SIZE + 1:02d}.jsonl",
            rows[start : start + BATCH_SIZE],
        )
    print(
        f"batches: {len(list(BATCHES.glob('batch_*.jsonl')))} files of up to {BATCH_SIZE} passages"
    )


if __name__ == "__main__":
    main()
