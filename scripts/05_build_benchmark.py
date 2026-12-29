"""Assemble the benchmark in the corpus/queries/qrels layout used by BEIR and MTEB.

Output in data/benchmark/:
  corpus.jsonl              {"_id", "title", "text"}
  corpus_meta.jsonl         document number, date, ministries per passage
  queries/<set>.jsonl       {"_id", "text"}
  qrels/<set>.tsv           query-id, corpus-id, score (1 = relevant)
  meta/<set>.jsonl          per query: register, ministry, Defensie flag, answer span

Query sets:
  kamervragen_nl   questions written by members of parliament (human-written)
  generated_nl     300 LLM-written questions over letters of all ministries
  generated_en     the same 300 questions in English
  defensie_nl      all LLM-written questions over letters of the Ministry of Defence
  defensie_en      the same in English
  eigen_nl         questions written by hand in the review page (when present)
  variant_*_nl     follow-up test: the colloquial questions of generated_nl in three
                   wordings (spreektaal, tussen, formeel) over the same passages

The generated sets are built only when every batch in data/generated/out/ exists.
Passages that a judge accepted as a second correct answer (data/pooling/judged/)
are added to the qrels of the generated sets.

Standard library only. Run with: python3 -I scripts/05_build_benchmark.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BENCH = DATA / "benchmark"
MAIN_SIZE = 300


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_set(name: str, queries: list[dict]) -> None:
    """queries: [{"id", "text", "relevant": [passage ids], ...metadata}]"""
    write_jsonl(
        BENCH / "queries" / f"{name}.jsonl",
        [{"_id": q["id"], "text": q["text"]} for q in queries],
    )
    qrels = BENCH / "qrels" / f"{name}.tsv"
    qrels.parent.mkdir(parents=True, exist_ok=True)
    with qrels.open("w", encoding="utf-8") as handle:
        handle.write("query-id\tcorpus-id\tscore\n")
        for query in queries:
            for passage_id in query["relevant"]:
                handle.write(f"{query['id']}\t{passage_id}\t1\n")
    meta = [
        {key: value for key, value in q.items() if key not in ("text", "relevant")}
        for q in queries
    ]
    write_jsonl(BENCH / "meta" / f"{name}.jsonl", meta)
    print(f"  {name}: {len(queries)} queries")


def write_variants(main_set: list[dict]) -> None:
    """Follow-up test: the colloquial questions in three wordings, same passages.

    A passage is used only when both new wordings exist, so the three sets hold the same
    passages in the same order and can be compared per question.
    """
    batches = sorted((DATA / "rewrites" / "batches").glob("batch_*.jsonl"))
    outputs = [DATA / "rewrites" / "out" / batch.name for batch in batches]
    if not batches or not all(path.exists() for path in outputs):
        return
    original = {q["id"]: q for q in main_set}
    rewritten = {row["passage_id"]: row for path in outputs for row in load(path)}
    variants = {"spreektaal": [], "tussen": [], "formeel": []}
    for row in (row for batch in batches for row in load(batch)):
        result = rewritten.get(row["passage_id"])
        base = original.get(f"g-{row['passage_id']}")
        if result is None or result.get("skip") or base is None:
            continue
        texts = {
            "spreektaal": base["nl"],
            "tussen": result["question_tussen"].strip(),
            "formeel": result["question_formeel"].strip(),
        }
        for variant, text in texts.items():
            variants[variant].append(
                {
                    "id": f"v-{variant}-{row['passage_id']}",
                    "text": text,
                    "relevant": base["relevant"],
                    "variant": variant,
                    "term": result["term"].strip(),
                    "defensie": base["defensie"],
                    "doc": base["doc"],
                    "answer_span": base["answer_span"],
                }
            )
    for variant, rows in variants.items():
        write_set(f"variant_{variant}_nl", rows)


def main() -> None:
    corpus = load(DATA / "corpus.jsonl")
    known = {passage["id"] for passage in corpus}
    write_jsonl(
        BENCH / "corpus.jsonl",
        [{"_id": p["id"], "title": p["title"], "text": p["text"]} for p in corpus],
    )
    write_jsonl(
        BENCH / "corpus_meta.jsonl",
        [
            {
                "_id": p["id"],
                "doc": p["doc"],
                "kind": p["kind"],
                "datum": p["datum"],
                "ministeries": p["ministeries"],
                "defensie": p["defensie"],
                "words": p["words"],
            }
            for p in corpus
        ],
    )
    print(f"corpus: {len(corpus)} passages")

    human = [
        {
            "id": q["id"],
            "text": q["text"],
            "relevant": q["passage_ids"],
            "doc": q["doc"],
            "defensie": q["defensie"],
            "ministeries": q["ministeries"],
        }
        for q in load(DATA / "kamervragen" / "queries.jsonl")
    ]
    assert all(pid in known for q in human for pid in q["relevant"])
    write_set("kamervragen_nl", human)

    batches = sorted((DATA / "generated" / "batches").glob("batch_*.jsonl"))
    outputs = [DATA / "generated" / "out" / batch.name for batch in batches]
    if not batches or not all(path.exists() for path in outputs):
        missing = [path.name for path in outputs if not path.exists()]
        print(
            f"generated sets not built yet: waiting for {len(missing)} batch output(s)"
        )
        return

    sample = [row for batch in batches for row in load(batch)]
    written = {row["passage_id"]: row for path in outputs for row in load(path)}
    also_correct = {}
    for path in sorted((DATA / "pooling" / "judged").glob("batch_*.jsonl")):
        for row in load(path):
            if row.get("answers") is True and row["candidate"] in known:
                also_correct.setdefault(row["qid"], []).append(row["candidate"])
    usable = []
    skipped = 0
    for row in sample:
        result = written.get(row["passage_id"])
        if result is None or result.get("skip"):
            skipped += 1
            continue
        assert row["passage_id"] in known
        usable.append(
            {
                "id": f"g-{row['passage_id']}",
                "relevant": [
                    row["passage_id"],
                    *also_correct.get(f"g-{row['passage_id']}", []),
                ],
                "stratum": row["stratum"],
                "register": row["register"],
                "defensie": row["defensie"],
                "doc": row["passage_id"].split("-")[0],
                "answer_span": result["answer_span"],
                "nl": result["question_nl"].strip(),
                "en": result["question_en"].strip(),
            }
        )
    print(f"generated: {len(usable)} usable questions, {skipped} passages skipped")
    print(
        f"  second correct passages added: {sum(len(q['relevant']) - 1 for q in usable)} for {sum(len(q['relevant']) > 1 for q in usable)} questions"
    )

    main_set = [q for q in usable if q["stratum"] == "main"][:MAIN_SIZE]
    defence = [q for q in usable if q["defensie"]]
    for name, rows in (("generated", main_set), ("defensie", defence)):
        for language in ("nl", "en"):
            write_set(
                f"{name}_{language}",
                [
                    {
                        **{k: v for k, v in q.items() if k not in ("nl", "en")},
                        "text": q[language],
                    }
                    for q in rows
                ],
            )
    if len(main_set) < MAIN_SIZE:
        print(f"WARNING: main set has {len(main_set)} questions, {MAIN_SIZE} wanted")
    write_variants(main_set)

    review = DATA / "review" / "review.json"
    own = (
        json.loads(review.read_text(encoding="utf-8")).get("own", [])
        if review.exists()
        else []
    )
    own = [
        row
        for row in own
        if row.get("passage_id") in known and row.get("question", "").strip()
    ]
    if own:
        meta = {row["_id"]: row for row in load(BENCH / "corpus_meta.jsonl")}
        write_set(
            "eigen_nl",
            [
                {
                    "id": f"e-{number:02d}",
                    "text": row["question"].strip(),
                    "relevant": [row["passage_id"]],
                    "defensie": meta[row["passage_id"]]["defensie"],
                    "doc": meta[row["passage_id"]]["doc"],
                }
                for number, row in enumerate(own, start=1)
            ],
        )


if __name__ == "__main__":
    main()
