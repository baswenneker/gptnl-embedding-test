"""Assemble the business benchmark in the corpus/queries/qrels layout of BEIR and MTEB.

Output in data/bedrijf/benchmark/:
  corpus.jsonl              {"_id", "title", "text"}
  corpus_meta.jsonl         document, type, organisation and topic per passage
  queries/<set>.jsonl       {"_id", "text"}
  qrels/<set>.tsv           query-id, corpus-id, score (1 = relevant)
  meta/<set>.jsonl          per query: register, document type, answer span

Query sets:
  bedrijf_nl   LLM-written questions, five per document
  bedrijf_en   the same questions in English

Passages that a judge accepted as a second correct answer (data/bedrijf/pooling/judged/)
are added to the qrels.

With --corpus-only the script writes the passages and leaves the published questions and
qrels alone. Use it to rebuild the texts that the repository does not hold.

Standard library only.
Run with: python3 -I scripts/18_build_business_benchmark.py [--corpus-only]
"""

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "bedrijf"
BENCH = DATA / "benchmark"

PER_DOC = 5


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
                "organisation": p["organisation"],
                "topic": p["topic"],
                "words": p["words"],
            }
            for p in corpus
        ],
    )
    print(f"corpus: {len(corpus)} passages")
    if "--corpus-only" in sys.argv[1:]:
        return

    kinds = {passage["doc"]: passage["kind"] for passage in corpus}
    outputs = sorted((DATA / "generated" / "out").glob("batch_*.jsonl"))
    written = [row for path in outputs for row in load(path)]
    also_correct: dict[str, list[str]] = {}
    for path in sorted((DATA / "pooling" / "judged").glob("batch_*.jsonl")):
        for row in load(path):
            if row.get("answers") is True and row["candidate"] in known:
                also_correct.setdefault(row["qid"], []).append(row["candidate"])

    chosen = []
    taken: Counter[str] = Counter()
    skipped = 0
    for row in written:
        doc = row["passage_id"].rsplit("-p", 1)[0]
        if doc not in kinds:
            continue
        if row.get("skip"):
            skipped += 1
            continue
        if taken[doc] >= PER_DOC:
            continue
        taken[doc] += 1
        assert row["passage_id"] in known
        query_id = f"g-{row['passage_id']}"
        chosen.append(
            {
                "id": query_id,
                "relevant": [row["passage_id"], *also_correct.get(query_id, [])],
                "soort": kinds[doc],
                "register": row["register"],
                "doc": doc,
                "answer_span": row["answer_span"],
                "nl": row["question_nl"].strip(),
                "en": row["question_en"].strip(),
            }
        )
    print(f"generated: {len(chosen)} questions, {skipped} passages skipped")
    print(f"  {dict(Counter(q['soort'] for q in chosen))}")
    print(f"  {dict(Counter(q['register'] for q in chosen))}")
    print(
        f"  second correct passages added: {sum(len(q['relevant']) - 1 for q in chosen)} "
        f"for {sum(len(q['relevant']) > 1 for q in chosen)} questions"
    )
    for doc in kinds:
        if taken[doc] < PER_DOC:
            print(f"WARNING: {doc} has {taken[doc]} questions, {PER_DOC} wanted")
    for language in ("nl", "en"):
        write_set(
            f"bedrijf_{language}",
            [
                {
                    **{k: v for k, v in q.items() if k not in ("nl", "en")},
                    "text": q[language],
                }
                for q in chosen
            ],
        )


if __name__ == "__main__":
    main()
