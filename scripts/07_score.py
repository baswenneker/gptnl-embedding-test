"""Score the rankings of scripts/06_run_models.py against the qrels.

Per model, query set and subset: hit@1, hit@5, hit@10, MRR@10 and nDCG@10, each with a
95% bootstrap interval over the queries. A model with several published seeds gets the
mean over its seeds per query; the lowest and highest seed are reported next to it.

hit@5 is the headline number: the share of queries with a relevant passage in the top 5.

Output:
  results/summary.json            all numbers
  results/summary.md              one table per query set
  results/per_query/<set>.jsonl   rank of the first relevant passage per query and run

Run with: uv run python -I scripts/07_score.py [--bench bedrijf]
With --bench bedrijf the script scores results/bedrijf/runs and writes to results/bedrijf/.
"""

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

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
OUT = ROOT / "results" / NAME

BOOTSTRAP = 5000
SEED = 42
METRICS = ["hit@1", "hit@5", "hit@10", "mrr@10", "ndcg@10"]

# Size classes for the chart: a 118M model is not compared head-on with a 568M model.
GROUPS = [("small", 0, 150e6), ("medium", 150e6, 400e6), ("large", 400e6, float("inf"))]

# The first three pairs are the comparisons on the GPT-NL model cards. The others set the
# GPT-NL models against the strongest larger models, to test "as good as a bigger model".
PAIRS = [
    ("gptnl-e5-small", "multilingual-e5-small"),
    ("gptnl-e5-small", "e5-nl-small"),
    ("gptnl-robbert-2026", "robbert-2026-retrieval"),
    ("gptnl-e5-small", "bge-m3"),
    ("gptnl-e5-small", "snowflake-arctic-l-v2"),
    ("gptnl-robbert-2026", "gte-multilingual-base"),
    ("gptnl-robbert-2026", "bge-m3"),
    ("gptnl-e5-small", "bm25"),
    ("gptnl-robbert-2026", "bm25"),
]

# Wordings of the follow-up test, from far from the passage's words to close to them.
VARIANTS = ["spreektaal", "tussen", "formeel"]


def load_jsonl(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def load_qrels(path: Path) -> dict[str, set[str]]:
    relevant = defaultdict(set)
    with path.open(encoding="utf-8") as handle:
        next(handle)
        for line in handle:
            query_id, passage_id, score = line.rstrip("\n").split("\t")
            if int(score) > 0:
                relevant[query_id].add(passage_id)
    return relevant


def query_metrics(top: list[str], relevant: set[str]) -> dict[str, float]:
    hits = [passage_id in relevant for passage_id in top[:10]]
    first = next((rank for rank, hit in enumerate(hits, start=1) if hit), None)
    gain = sum(1 / math.log2(rank + 1) for rank, hit in enumerate(hits, start=1) if hit)
    ideal = sum(
        1 / math.log2(rank + 1) for rank in range(1, min(len(relevant), 10) + 1)
    )
    return {
        "hit@1": float(hits[0]),
        "hit@5": float(any(hits[:5])),
        "hit@10": float(any(hits)),
        "mrr@10": 1 / first if first else 0.0,
        "ndcg@10": gain / ideal if ideal else 0.0,
    }


def interval(values: np.ndarray, rng: np.random.Generator) -> dict[str, float]:
    """Mean with a 95% percentile bootstrap interval over the queries."""
    samples = rng.integers(0, len(values), size=(BOOTSTRAP, len(values)))
    means = values[samples].mean(axis=1)
    low, high = np.percentile(means, [2.5, 97.5])
    return {
        "mean": round(float(values.mean()), 6),
        "lo": round(float(low), 6),
        "hi": round(float(high), 6),
    }


def subsets(meta: list[dict]) -> dict[str, list[int]]:
    result = {"all": list(range(len(meta)))}
    defence = [i for i, row in enumerate(meta) if row.get("defensie")]
    if 0 < len(defence) < len(meta):
        result["defensie"] = defence
    for field in ("register", "soort"):
        for value in sorted({row[field] for row in meta if row.get(field)}):
            result[f"{field}:{value}"] = [
                i for i, row in enumerate(meta) if row.get(field) == value
            ]
    return result


def main() -> None:
    infos = {
        path.parent.name: json.loads(path.read_text())
        for path in sorted(RUNS.glob("*/info.json"))
    }
    by_base = defaultdict(list)
    for key, info in infos.items():
        by_base[info["base"]].append(key)

    models = {}
    for base, keys in by_base.items():
        info = infos[keys[0]]
        parameters = info.get("parameters")
        group = next(
            (
                name
                for name, low, high in GROUPS
                if parameters and low <= parameters < high
            ),
            "baseline",
        )
        models[base] = {
            "kind": info["kind"],
            "parameters": parameters,
            "dimension": info.get("dimension"),
            "group": group,
            "seeds": sorted(infos[key].get("seed", "") for key in keys),
            "prompts": info.get("prompts"),
            "truncated_passages": info.get("truncated_passages"),
            "scores": {},
        }

    summary = {"bootstrap": BOOTSTRAP, "sets": {}, "models": models, "pairs": []}
    per_query_values = {}  # (base, set) -> {metric: array over queries, mean over seeds}
    lines = []

    for query_path in sorted((BENCH / "queries").glob("*.jsonl")):
        name = query_path.stem
        queries = load_jsonl(query_path)
        meta = load_jsonl(BENCH / "meta" / f"{name}.jsonl")
        relevant = load_qrels(BENCH / "qrels" / f"{name}.tsv")
        groups = subsets(meta)
        summary["sets"][name] = {
            "queries": len(queries),
            "subsets": {key: len(value) for key, value in groups.items()},
        }
        ranks = [
            {"qid": q["_id"], "text": q["text"], "first_rank": {}} for q in queries
        ]

        for base, keys in by_base.items():
            per_seed = []
            for key in sorted(keys):
                path = RUNS / key / f"{name}.jsonl"
                if not path.exists():
                    continue
                run = {row["qid"]: row["top"] for row in load_jsonl(path)}
                if any(q["_id"] not in run for q in queries):
                    print(
                        f"WARNING {key}/{name}: run does not cover the current queries, skipped"
                    )
                    continue
                rows = [
                    query_metrics(run[q["_id"]], relevant[q["_id"]]) for q in queries
                ]
                per_seed.append(
                    {
                        metric: np.array([row[metric] for row in rows])
                        for metric in METRICS
                    }
                )
                for entry, q in zip(ranks, queries):
                    top = run[q["_id"]]
                    entry["first_rank"][key] = next(
                        (
                            i
                            for i, pid in enumerate(top, start=1)
                            if pid in relevant[q["_id"]]
                        ),
                        None,
                    )
            if not per_seed:
                continue
            mean_over_seeds = {
                metric: np.mean([seed[metric] for seed in per_seed], axis=0)
                for metric in METRICS
            }
            per_query_values[(base, name)] = mean_over_seeds
            scores = {}
            for subset, index in groups.items():
                rng = np.random.default_rng(SEED)
                scores[subset] = {
                    metric: interval(mean_over_seeds[metric][index], rng)
                    for metric in METRICS
                }
                seed_means = [float(seed["hit@5"][index].mean()) for seed in per_seed]
                scores[subset]["hit@5"]["seed_min"] = round(min(seed_means), 6)
                scores[subset]["hit@5"]["seed_max"] = round(max(seed_means), 6)
                scores[subset]["n"] = len(index)
            models[base]["scores"][name] = scores

        for tuned, reference in PAIRS:
            if (tuned, name) not in per_query_values or (
                reference,
                name,
            ) not in per_query_values:
                continue
            difference = (
                per_query_values[(tuned, name)]["hit@5"]
                - per_query_values[(reference, name)]["hit@5"]
            )
            for subset, index in groups.items():
                summary["pairs"].append(
                    {
                        "set": name,
                        "subset": subset,
                        "model": tuned,
                        "versus": reference,
                        **interval(difference[index], np.random.default_rng(SEED)),
                    }
                )

        out = OUT / "per_query" / f"{name}.jsonl"
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w", encoding="utf-8") as handle:
            for entry in ranks:
                handle.write(json.dumps(entry, ensure_ascii=False) + "\n")

        lines.append(f"\n## {name} ({len(queries)} queries)\n")
        lines.append(
            "| model | class | params | hit@5 (95% interval) | seeds | hit@1 | nDCG@10 |"
            + "".join(f" {s} |" for s in groups if s != "all")
        )
        lines.append("|---|---|---|---|---|---|---|" + "---|" * (len(groups) - 1))
        order = {"small": 0, "medium": 1, "large": 2, "baseline": 3}
        for base in sorted(
            models,
            key=lambda b: (
                order[models[b]["group"]],
                -(
                    models[b]["scores"]
                    .get(name, {})
                    .get("all", {})
                    .get("hit@5", {})
                    .get("mean", 0)
                ),
            ),
        ):
            scores = models[base]["scores"].get(name)
            if not scores:
                continue
            hit = scores["all"]["hit@5"]
            seeds = (
                f"{hit['seed_min'] * 100:.1f}–{hit['seed_max'] * 100:.1f}"
                if len(models[base]["seeds"]) > 1
                else ""
            )
            parameters = (
                f"{models[base]['parameters'] / 1e6:.0f}M"
                if models[base]["parameters"]
                else ""
            )
            extra = "".join(
                f" {scores[s]['hit@5']['mean'] * 100:.1f} |"
                for s in groups
                if s != "all"
            )
            lines.append(
                f"| {base} | {models[base]['group']} | {parameters} | {hit['mean'] * 100:.1f} ({hit['lo'] * 100:.1f}–{hit['hi'] * 100:.1f}) | {seeds} "
                f"| {scores['all']['hit@1']['mean'] * 100:.1f} | {scores['all']['ndcg@10']['mean'] * 100:.1f} |{extra}"
            )

    # Follow-up test: the same passages asked in three wordings. The difference per
    # question between a wording and the colloquial one shows what the wording costs.
    summary["shifts"] = []
    for base in models:
        values = {
            variant: per_query_values[(base, f"variant_{variant}_nl")]
            for variant in VARIANTS
            if (base, f"variant_{variant}_nl") in per_query_values
        }
        if len(values) < len(VARIANTS):
            continue
        for variant in VARIANTS[1:]:
            difference = values[variant]["hit@5"] - values[VARIANTS[0]]["hit@5"]
            summary["shifts"].append(
                {
                    "model": base,
                    "from": VARIANTS[0],
                    "to": variant,
                    **interval(difference, np.random.default_rng(SEED)),
                }
            )
    if summary["shifts"]:
        lines.append(
            "\n## Same passages, other wording: change in hit@5 against the colloquial question (percentage points, 95% interval)\n"
        )
        lines.append("| model | wording | change |")
        lines.append("|---|---|---|")
        for shift in summary["shifts"]:
            lines.append(
                f"| {shift['model']} | {shift['to']} | {shift['mean'] * 100:+.1f} ({shift['lo'] * 100:+.1f} to {shift['hi'] * 100:+.1f}) |"
            )

    if summary["pairs"]:
        lines.append(
            "\n## Paired difference in hit@5 (percentage points, 95% interval)\n"
        )
        lines.append("| set | subset | model | versus | difference |")
        lines.append("|---|---|---|---|---|")
        for pair in summary["pairs"]:
            lines.append(
                f"| {pair['set']} | {pair['subset']} | {pair['model']} | {pair['versus']} | {pair['mean'] * 100:+.1f} ({pair['lo'] * 100:+.1f} to {pair['hi'] * 100:+.1f}) |"
            )

    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    (OUT / "summary.md").write_text("\n".join(lines).strip() + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
