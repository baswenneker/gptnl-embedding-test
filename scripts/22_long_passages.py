"""Does a model that can read long text win when the passages are long?

RobBERT-2026 has room for 8,192 tokens, e5-small for 512. The main test uses passages of
about 200 words, so it never needs that room. This script joins every GROUP consecutive
passages of a document into one long passage and asks the same questions again. A long
passage is correct when it holds a passage that was correct before.

GPT-NL published several training runs per model; this test uses seed 42 only.

Output: results/long.json, hit@5 per model and token limit, for both benchmarks.

Run with: uv run python -I scripts/22_long_passages.py
"""

import importlib.util
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
GROUP = 4
BENCHES = {
    "generated_nl": ROOT / "data/benchmark",
    "bedrijf_nl": ROOT / "data/bedrijf/benchmark",
}
# Model key -> token limits to try. Seed 42 only for the GPT-NL models.
LIMITS = {
    "gptnl-e5-small": [512],
    "gptnl-robbert-2026": [512, 2048],
    "bge-m3": [2048],
}
SAMPLES = 5000

spec = importlib.util.spec_from_file_location(
    "runner", ROOT / "scripts/06_run_models.py"
)
assert spec and spec.loader
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def joined(bench: Path) -> tuple[list[dict], dict[str, str]]:
    """The long passages, and for every short passage the long one that holds it."""
    by_doc = defaultdict(list)
    for row in load(bench / "corpus.jsonl"):
        by_doc[row["_id"].rsplit("-", 1)[0]].append(row)
    rows, home = [], {}
    for doc, passages in by_doc.items():
        for start in range(0, len(passages), GROUP):
            part = passages[start : start + GROUP]
            key = f"{doc}-long{start // GROUP}"
            text = "\n".join(p["text"] for p in part)
            rows.append({"_id": key, "title": part[0]["title"], "text": text})
            home.update({p["_id"]: key for p in part})
    return rows, home


def interval(values: np.ndarray) -> dict:
    rng = np.random.default_rng(42)
    draws = rng.choice(values, size=(SAMPLES, len(values))).mean(axis=1)
    low, high = np.quantile(draws, [0.025, 0.975])
    return {"mean": float(values.mean()), "lo": float(low), "hi": float(high)}


def main() -> None:
    data = {}
    for name, bench in BENCHES.items():
        rows, home = joined(bench)
        correct = defaultdict(set)
        for line in (bench / "qrels" / f"{name}.tsv").read_text().splitlines()[1:]:
            query, passage, _ = line.split("\t")
            correct[query].add(home[passage])
        data[name] = (rows, load(bench / "queries" / f"{name}.jsonl"), correct)
        words = sorted(len(r["text"].split()) for r in rows)
        print(
            f"{name}: {len(rows)} long passages, median {words[len(words) // 2]} words"
        )

    hits: dict = defaultdict(dict)
    result: dict = {"group": GROUP, "sets": {}}
    for model_spec in runner.MODELS:
        key = model_spec["key"]
        if key not in LIMITS:
            continue
        sub = model_spec.get("seeds", {"": ""}).get("42", "")
        prompts = model_spec.get("prompts")
        model, *_ = runner.load_model(
            runner.MODELS_DIR / model_spec["dir"] / sub,
            model_spec.get("remote_code", False),
            prompts,
        )
        for limit in LIMITS[key]:
            model.max_seq_length = limit
            for name, (rows, queries, correct) in data.items():
                texts = [runner.passage_text(row) for row in rows]
                documents = runner.embed(model, texts, "document", prompts, 8)
                vectors = runner.embed(
                    model, [q["text"] for q in queries], "query", prompts, 32
                )
                top = np.argsort(-(vectors @ documents.T), axis=1)[:, :5]
                hits[name][f"{key}@{limit}"] = np.array(
                    [
                        any(rows[i]["_id"] in correct[q["_id"]] for i in row)
                        for q, row in zip(queries, top, strict=True)
                    ],
                    dtype=float,
                )
                print(
                    name, key, limit, f"{100 * hits[name][f'{key}@{limit}'].mean():.1f}"
                )

    for name, table in hits.items():
        small = table["gptnl-e5-small@512"]
        result["sets"][name] = {
            "passages": len(data[name][0]),
            "questions": len(data[name][1]),
            "hit@5": {key: interval(values) for key, values in table.items()},
            "versus_e5_small": {
                key: interval(values - small)
                for key, values in table.items()
                if key != "gptnl-e5-small@512"
            },
        }
    (ROOT / "results/long.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result["sets"], indent=1))


if __name__ == "__main__":
    main()
