"""Local review page: judge sampled question/passage pairs and write own questions.

Serves review/index.html on http://127.0.0.1:8765 and stores every change in
data/review/review.json. The sample is drawn once and kept in data/review/sample.json,
so a restart shows the same 50 pairs.

With --bench bedrijf the page shows 36 pairs of the business benchmark, 12 per document
type, on port 8766, and stores the answers in data/bedrijf/review/review.json.

Standard library only. Run with: python3 -I scripts/08_review_server.py [--bench bedrijf]
"""

import json
import random
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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
REVIEW = ROOT / "data" / NAME / "review"
SAMPLE = REVIEW / "sample.json"
STATE = REVIEW / "review.json"
PAGE = ROOT / "review" / "index.html"

HOST = "127.0.0.1"
PORT = 8766 if NAME else 8765
SEED = 7
GENERATED_DEFENCE = 9
GENERATED_OTHER = 26
PARLIAMENT = 15
BUSINESS_PER_TYPE = 12
MAX_BODY = 5_000_000


def load(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def spread(rows: list[dict], count: int, rng: random.Random) -> list[dict]:
    """Draw `count` rows, spread evenly over the registers."""
    by_register = {}
    for row in rows:
        by_register.setdefault(row["register"], []).append(row)
    for group in by_register.values():
        rng.shuffle(group)
    picked = []
    while len(picked) < count and any(by_register.values()):
        for register in sorted(by_register):
            if by_register[register] and len(picked) < count:
                picked.append(by_register[register].pop())
    return picked


def generated_pairs(names: tuple[str, ...]) -> list[dict]:
    """The LLM-written questions of the named sets, each with its answer and passages."""
    generated = {}
    for name in names:
        dutch = {
            q["_id"]: q["text"] for q in load(BENCH / "queries" / f"{name}_nl.jsonl")
        }
        english = {
            q["_id"]: q["text"] for q in load(BENCH / "queries" / f"{name}_en.jsonl")
        }
        relevant = {}
        with (BENCH / "qrels" / f"{name}_nl.tsv").open(encoding="utf-8") as handle:
            next(handle)
            for line in handle:
                query_id, passage_id, _ = line.rstrip("\n").split("\t")
                relevant.setdefault(query_id, []).append(passage_id)
        for meta in load(BENCH / "meta" / f"{name}_nl.jsonl"):
            generated[meta["id"]] = {
                "id": meta["id"],
                "source": "gegenereerd",
                "register": meta["register"],
                "defensie": meta.get("defensie", False),
                "soort": meta.get("soort", ""),
                "question": dutch[meta["id"]],
                "question_en": english[meta["id"]],
                "answer_span": meta["answer_span"],
                "passage_ids": relevant[meta["id"]],
            }
    return sorted(generated.values(), key=lambda row: row["id"])


def with_passages(pairs: list[dict], corpus: dict[str, dict]) -> list[dict]:
    for pair in pairs:
        pair["passages"] = [
            {"id": pid, "title": corpus[pid]["title"], "text": corpus[pid]["text"]}
            for pid in pair.pop("passage_ids")
        ]
    return pairs


def build_business_sample(corpus: dict[str, dict]) -> list[dict]:
    rng = random.Random(SEED)
    rows = generated_pairs(("bedrijf",))
    pairs = []
    for kind in sorted({row["soort"] for row in rows}):
        of_kind = [row for row in rows if row["soort"] == kind]
        pairs += spread(of_kind, BUSINESS_PER_TYPE, rng)
    rng.shuffle(pairs)
    return with_passages(pairs, corpus)


def build_sample(corpus: dict[str, dict]) -> list[dict]:
    rng = random.Random(SEED)
    rows = generated_pairs(("generated", "defensie"))
    pairs = spread([row for row in rows if row["defensie"]], GENERATED_DEFENCE, rng)
    pairs += spread([row for row in rows if not row["defensie"]], GENERATED_OTHER, rng)

    questions = {
        q["_id"]: q["text"] for q in load(BENCH / "queries" / "kamervragen_nl.jsonl")
    }
    relevant = {}
    with (BENCH / "qrels" / "kamervragen_nl.tsv").open(encoding="utf-8") as handle:
        next(handle)
        for line in handle:
            query_id, passage_id, _ = line.rstrip("\n").split("\t")
            relevant.setdefault(query_id, []).append(passage_id)
    meta = load(BENCH / "meta" / "kamervragen_nl.jsonl")
    for row in rng.sample(meta, PARLIAMENT):
        pairs.append(
            {
                "id": row["id"],
                "source": "Kamervraag",
                "register": "",
                "defensie": row["defensie"],
                "question": questions[row["id"]],
                "question_en": "",
                "answer_span": "",
                "passage_ids": relevant[row["id"]],
            }
        )
    rng.shuffle(pairs)
    return with_passages(pairs, corpus)


class Handler(BaseHTTPRequestHandler):
    payload = b""

    def send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self.send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif self.path == "/data":
            state = (
                json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
            )
            body = (
                self.payload[:-1]
                + b', "state": '
                + json.dumps(state, ensure_ascii=False).encode()
                + b"}"
            )
            self.send(200, body, "application/json; charset=utf-8")
        else:
            self.send(404, b"not found", "text/plain")

    def do_POST(self) -> None:
        origin = self.headers.get("Origin")
        allowed = {f"http://{HOST}:{PORT}", f"http://localhost:{PORT}"}
        length = int(self.headers.get("Content-Length") or 0)
        if (
            self.path != "/save"
            or (origin and origin not in allowed)
            or not 0 < length <= MAX_BODY
        ):
            self.send(400, b"rejected", "text/plain")
            return
        try:
            state = json.loads(self.rfile.read(length))
        except ValueError:
            state = None
        if (
            not isinstance(state, dict)
            or not isinstance(state.get("verdicts"), dict)
            or not isinstance(state.get("own"), list)
        ):
            self.send(400, b"invalid", "text/plain")
            return
        temporary = STATE.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8"
        )
        temporary.replace(STATE)
        self.send(200, b"ok", "text/plain")

    def log_message(self, format: str, *args) -> None:
        del format, args


def main() -> None:
    first_set = "bedrijf_nl" if NAME else "generated_nl"
    if not (BENCH / "queries" / f"{first_set}.jsonl").exists():
        sys.exit(
            f"The query set {first_set} does not exist yet. Build the benchmark first."
        )
    passages = load(BENCH / "corpus.jsonl")
    meta = {row["_id"]: row for row in load(BENCH / "corpus_meta.jsonl")}
    corpus = {row["_id"]: row for row in passages}
    REVIEW.mkdir(parents=True, exist_ok=True)
    if SAMPLE.exists():
        pairs = json.loads(SAMPLE.read_text(encoding="utf-8"))
    else:
        pairs = build_business_sample(corpus) if NAME else build_sample(corpus)
        SAMPLE.write_text(
            json.dumps(pairs, ensure_ascii=False, indent=1), encoding="utf-8"
        )
    listing = [
        {
            "id": row["_id"],
            "title": row["title"],
            "text": row["text"],
            "defensie": meta[row["_id"]].get("defensie", False),
            "kind": meta[row["_id"]]["kind"],
        }
        for row in passages
    ]
    Handler.payload = json.dumps(
        {"pairs": pairs, "corpus": listing}, ensure_ascii=False
    ).encode()
    url = f"http://{HOST}:{PORT}"
    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError:
        sys.exit(
            f"Port {PORT} is in use. The review page probably runs already: open {url}"
        )
    print(
        f"Review page: {url}  (stop with Ctrl-C)\nAnswers are saved in {STATE.relative_to(ROOT)}"
    )
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
