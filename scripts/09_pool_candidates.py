"""Find passages that may answer a generated question besides the passage it was written for.

Letters repeat facts. When a second passage holds the answer too, a model that ranks it
first is right, and counting it as a miss would be unfair. This script collects the
candidates; a judge then decides per candidate (prompts/judge_duplicates.md) and
scripts/05_build_benchmark.py adds the accepted ones to the qrels.

A passage becomes a candidate for a question when either holds:
  span   it contains the literal answer span and some run ranks it in its top 10
  miss   at least MISS_MODELS different models rank it in their top 5 while the
         original passage is missing from their top 5

With the default of two models, the second rule covers nearly every case that can change
hit@5, the headline number. A second correct passage that no model prefers over the
original cannot change that number.

For the business documents the pool is narrower, to keep the judging affordable:
  - Only passages from the same document count. A question names its policy, cao or
    device, so prompts/judge_duplicates.md rejects every other document anyway.
  - The second rule needs three models. In the Kamerstukken pool, two-model candidates
    without the literal answer were accepted in 1 of 558 cases.
  - Two models still suffice for a near copy of the original passage (repeated clauses).

Output: data/pooling/candidates.jsonl and data/pooling/batches/batch_XX.jsonl

Standard library only. Run with: python3 -I scripts/09_pool_candidates.py [--bench bedrijf]
"""

import json
import re
import sys
from collections import defaultdict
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
BENCH = ROOT / "data" / NAME / "benchmark"
RUNS = ROOT / "results" / NAME / "runs"
POOL = ROOT / "data" / NAME / "pooling"

SETS = (
    ["bedrijf_nl", "bedrijf_en"]
    if NAME
    else ["generated_nl", "generated_en", "defensie_nl", "defensie_en"]
)
SPAN_DEPTH = 10
MISS_DEPTH = 5
MISS_MODELS = 3 if NAME else 2
COPY_MODELS = 2
COPY_OVERLAP = 0.3  # share of the original's word trigrams that the candidate repeats
BATCH_SIZE = 120


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().casefold()


def trigrams(text: str) -> set[tuple[str, ...]]:
    words = re.findall(r"\w+", text)
    return set(zip(words, words[1:], words[2:]))


def document(pid: str) -> str:
    return pid.rsplit("-p", 1)[0]


def main() -> None:
    corpus = {row["_id"]: row for row in load(BENCH / "corpus.jsonl")}
    normalised = {pid: normalise(row["text"]) for pid, row in corpus.items()}
    questions = {}
    for name in SETS:
        texts = {q["_id"]: q["text"] for q in load(BENCH / "queries" / f"{name}.jsonl")}
        for meta in load(BENCH / "meta" / f"{name}.jsonl"):
            entry = questions.setdefault(
                meta["id"],
                {
                    "id": meta["id"],
                    "answer_span": meta["answer_span"],
                    "gold": meta["id"][2:],
                },
            )
            entry["question_en" if name.endswith("_en") else "question_nl"] = texts[
                meta["id"]
            ]

    in_top10 = defaultdict(set)  # qid -> passages some run ranks in its top 10
    # qid -> passage -> models that rank it in their top 5 and miss the original there
    preferred_by = defaultdict(lambda: defaultdict(set))
    runs = 0
    for info_path in sorted(RUNS.glob("*/info.json")):
        base = json.loads(info_path.read_text())["base"]
        for name in SETS:
            path = info_path.parent / f"{name}.jsonl"
            if not path.exists():
                continue
            runs += 1
            for row in load(path):
                in_top10[row["qid"]].update(row["top"][:SPAN_DEPTH])
                top = row["top"][:MISS_DEPTH]
                if questions[row["qid"]]["gold"] not in top:
                    for pid in top:
                        preferred_by[row["qid"]][pid].add(base)
    if not runs:
        raise SystemExit(
            "no runs found for the generated sets; run scripts/06_run_models.py first"
        )

    # Judged before: the verdict stands, so only new candidates go to a judge.
    judged = {
        (row["qid"], row["candidate"])
        for path in (POOL / "judged").glob("batch_*.jsonl")
        for row in load(path)
    }
    candidates = []
    for qid, question in sorted(questions.items()):
        span = normalise(question["answer_span"])
        for pid in sorted(in_top10[qid] | set(preferred_by[qid])):
            if pid == question["gold"] or (qid, pid) in judged:
                continue
            same_document = document(pid) == document(question["gold"])
            if NAME and not same_document:
                continue
            reasons = []
            if span and pid in in_top10[qid] and span in normalised[pid]:
                reasons.append("span")
            preferring = len(preferred_by[qid][pid])
            if preferring >= MISS_MODELS:
                reasons.append("miss")
            elif preferring >= COPY_MODELS:
                original = trigrams(normalised[question["gold"]])
                shared = original & trigrams(normalised[pid])
                if len(shared) >= COPY_OVERLAP * len(original):
                    reasons.append("copy")
            if reasons:
                candidates.append(
                    {
                        "qid": qid,
                        "candidate": pid,
                        "reasons": reasons,
                        "models_preferring": preferring,
                        "same_letter": same_document,
                        "question": question["question_nl"],
                        "answer_span": question["answer_span"],
                        "title": corpus[pid]["title"],
                        "text": corpus[pid]["text"],
                    }
                )

    POOL.mkdir(parents=True, exist_ok=True)
    with (POOL / "candidates.jsonl").open("w", encoding="utf-8") as handle:
        for row in candidates:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    batches = POOL / "batches"
    batches.mkdir(exist_ok=True)
    first = len(list((POOL / "judged").glob("batch_*.jsonl"))) + 1
    for start in range(0, len(candidates), BATCH_SIZE):
        number = first + start // BATCH_SIZE
        with (batches / f"batch_{number:02d}.jsonl").open(
            "w", encoding="utf-8"
        ) as handle:
            for row in candidates[start : start + BATCH_SIZE]:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    with_candidate = len({row["qid"] for row in candidates})
    print(f"questions: {len(questions)}; runs read: {runs}")
    print(f"candidates: {len(candidates)} for {with_candidate} questions")
    print(
        f"  by reason: span {sum('span' in r['reasons'] for r in candidates)}, miss {sum('miss' in r['reasons'] for r in candidates)}, copy {sum('copy' in r['reasons'] for r in candidates)}"
    )
    print(f"  from the same letter: {sum(r['same_letter'] for r in candidates)}")
    print(
        f"batches: {-(-len(candidates) // BATCH_SIZE)} new files from {first:02d}, up to {BATCH_SIZE} rows"
    )


if __name__ == "__main__":
    main()
