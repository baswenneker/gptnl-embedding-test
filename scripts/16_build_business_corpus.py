"""Turn the downloaded business PDFs into retrieval passages.

Input:   data/bedrijf/raw/index.jsonl and the PDF files it points to
Output:  data/bedrijf/corpus.jsonl      passages of the documents that are in the benchmark
         data/bedrijf/documents.jsonl   every document, with its passage count and whether
                                        it is in the benchmark

The text comes from pdftotext (poppler). Lines that repeat on many pages (headers,
footers, navigation), contents lines and pages without running Dutch text are dropped.
The rest is cut into passages of about 200 words, with the same rules as
scripts/02_build_corpus.py.

Documents with fewer than MIN_PASSAGES or more than MAX_PASSAGES passages are left out.

Needs pdftotext. Standard library only.
Run with:       python3 -I scripts/16_build_business_corpus.py
Check one file: python3 -I scripts/16_build_business_corpus.py --probe path/to/doc.pdf
"""

import json
import math
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "bedrijf"

TARGET_WORDS = 200
MAX_WORDS = 240
MIN_TAIL_WORDS = 60

# A longer document is left out: seven long cao's would hold a fifth of all text.
MAX_PASSAGES = 200
# A document with fewer passages is left out: its text extraction failed.
MIN_PASSAGES = 10

REPEAT_SHARE = 0.3  # a line on this share of the pages is a header, footer or menu
REPEAT_MIN_PAGES = 4
MIN_PAGE_WORDS = 60  # pages below this are never judged on their language
MIN_DUTCH_SHARE = 0.05  # pages below this hold a table or another language
RUN_OF_SHORT_BLOCKS = 4  # this many short blocks in a row are the cells of a table

# Frequent words that Dutch does not share with German, Danish, French or English.
DUTCH = frozenset(
    [
        "het",
        "een",
        "van",
        "niet",
        "voor",
        "zijn",
        "bij",
        "aan",
        "als",
        "dat",
        "met",
        "deze",
        "wordt",
        "ook",
        "naar",
        "door",
        "uw",
        "wij",
    ]
)
CONTENTS_LINE = re.compile(r"(\.\s?){4,}|\.{2,}\s*\d{1,3}\s*$")
CONTENTS_PAGE_SHARE = 0.3  # a page with this share of contents lines is dropped whole
# Glyphs without a Unicode value (check boxes, arrows from symbol fonts) act as bullets.
UNKNOWN_GLYPH = re.compile("[\ufffd\ue000-\uf8ff]")
BULLET = re.compile(r"^[•·▪■●○◦‣➢➤►▶✓✔–—-](\s+|$)")
HAS_WORD = re.compile(r"[A-Za-zÀ-ÿ]{2,}")
ENDS_OPEN = re.compile(r"[.;:,?!]$")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý0-9“\"'(])")


def words(text: str) -> int:
    return len(text.split())


def clean(text: str) -> str:
    """Collapse whitespace per line and drop empty lines."""
    lines = [re.sub(r"[ \t\u00a0]+", " ", line).strip() for line in text.split("\n")]
    return "\n".join(line for line in lines if line)


def pdf_pages(path: Path) -> list[list[str]]:
    """The lines of each page, in reading order."""
    result = subprocess.run(
        ["pdftotext", "-enc", "UTF-8", str(path), "-"],
        capture_output=True,
        check=True,
        timeout=180,
    )
    text = result.stdout.decode("utf-8", errors="replace")
    text = UNKNOWN_GLYPH.sub("•", text)
    return [
        [re.sub(r"[ \t\u00a0]+", " ", line).strip() for line in page.split("\n")]
        for page in text.split("\f")
    ]


def line_key(line: str) -> str:
    return re.sub(r"\d+", "#", line.lower())


def repeated_lines(pages: list[list[str]]) -> set[str]:
    """Lines that return on many pages: headers, footers and navigation menus."""
    counts: Counter[str] = Counter()
    for page in pages:
        counts.update({line_key(line) for line in page if line})
    limit = max(REPEAT_MIN_PAGES, math.ceil(len(pages) * REPEAT_SHARE))
    return {key for key, count in counts.items() if count >= limit}


def dutch_share(lines: list[str]) -> float:
    tokens = re.findall(r"[a-zà-ÿ]+", " ".join(lines).lower())
    return sum(token in DUTCH for token in tokens) / len(tokens) if tokens else 0.0


def join_lines(lines: list[str]) -> str:
    """Join the lines of a paragraph and undo hyphenation at line ends."""
    text = ""
    for line in lines:
        hyphenated = len(text) > 1 and text.endswith("-") and text[-2].islower()
        if hyphenated and line[:1].islower():
            text = text[:-1] + line
        elif text:
            text += " " + line
        else:
            text = line
    return text


def raw_blocks(pages: list[list[str]]) -> list[dict]:
    """Paragraphs and list items of the document, without the page furniture."""
    repeated = repeated_lines(pages)
    blocks: list[dict] = []
    for page in pages:
        filled = [line for line in page if line]
        contents = sum(bool(CONTENTS_LINE.search(line)) for line in filled)
        if filled and contents / len(filled) >= CONTENTS_PAGE_SHARE:
            continue
        kept = [
            line
            for line in page
            if not line
            or (line_key(line) not in repeated and not CONTENTS_LINE.search(line))
        ]
        text_lines = [line for line in kept if line]
        page_words = sum(words(line) for line in text_lines)
        if page_words >= MIN_PAGE_WORDS and dutch_share(text_lines) < MIN_DUTCH_SHARE:
            continue
        paragraph: list[tuple[bool, list[str]]] = []
        for line in [*kept, ""]:
            if not line:
                for is_list, part in paragraph:
                    text = join_lines(part)
                    if HAS_WORD.search(text):
                        blocks.append({"text": text, "list": is_list, "table": False})
                paragraph = []
                continue
            bullet = BULLET.match(line)
            if bullet:
                rest = line[bullet.end() :]
                paragraph.append((True, [rest] if rest else []))
            elif paragraph:
                paragraph[-1][1].append(line)
            else:
                paragraph.append((False, [line]))
    return blocks


def short_block(block: dict) -> bool:
    text = block["text"]
    return not block["list"] and words(text) <= 12 and not ENDS_OPEN.search(text)


def structured(blocks: list[dict]) -> list[dict]:
    """Mark headings, fold table cells into one block, and rejoin paragraphs that a page
    break cut in two."""
    result: list[dict] = []
    index = 0
    while index < len(blocks):
        end = index
        while end < len(blocks) and short_block(blocks[end]):
            end += 1
        run = blocks[index:end]
        if len(run) >= RUN_OF_SHORT_BLOCKS:
            text = "\n".join(block["text"] for block in run)
            result.append(
                {"text": text, "list": False, "table": True, "heading": False}
            )
            index = end
            continue
        if run:
            result.extend({**block, "heading": True} for block in run)
            index = end
            continue
        block = {**blocks[index], "heading": False}
        previous = result[-1] if result else None
        continues = (
            previous is not None
            and not previous["heading"]
            and not previous["table"]
            and not previous["list"]
            and not block["list"]
            and not ENDS_OPEN.search(previous["text"])
            and block["text"][:1].islower()
        )
        if continues and previous is not None:
            previous["text"] += " " + block["text"]
        else:
            result.append(block)
        index += 1
    return result


def split_long(text: str) -> list[str]:
    """Split a block that exceeds MAX_WORDS on sentence boundaries."""
    if words(text) <= MAX_WORDS:
        return [text]
    sentences = SENTENCE_END.split(text.replace("\n", " \n "))
    pieces: list[str] = []
    current: list[str] = []
    count = 0
    for sentence in sentences:
        size = words(sentence)
        if current and count + size > TARGET_WORDS:
            pieces.append(" ".join(current))
            current, count = [], 0
        if size > MAX_WORDS:
            # A single run-on sentence (often a table): cut on word count.
            tokens = sentence.split()
            for offset in range(0, len(tokens), TARGET_WORDS):
                pieces.append(" ".join(tokens[offset : offset + TARGET_WORDS]))
            continue
        current.append(sentence)
        count += size
    if current:
        pieces.append(" ".join(current))
    return [clean(piece.replace(" \n ", "\n")) for piece in pieces if piece.strip()]


def chunk(blocks: list[dict]) -> list[dict]:
    """Group blocks into passages of about TARGET_WORDS words."""
    units: list[dict] = []  # text units that must stay together
    pending_heading = ""
    for block in blocks:
        if block["heading"]:
            pending_heading = (pending_heading + "\n" + block["text"]).strip()
            continue
        text = block["text"]
        if block["list"]:
            text = "- " + text
        for piece_index, piece in enumerate(split_long(text)):
            if pending_heading and piece_index == 0:
                piece = pending_heading + "\n" + piece
                pending_heading = ""
            units.append({"text": piece, "table": block["table"]})
    if pending_heading and units:
        units[-1]["text"] += "\n" + pending_heading

    passages: list[list[dict]] = []
    current: list[dict] = []
    count = 0
    for unit in units:
        size = words(unit["text"])
        if current and count + size > MAX_WORDS:
            passages.append(current)
            current, count = [], 0
        current.append(unit)
        count += size
        if count >= TARGET_WORDS:
            passages.append(current)
            current, count = [], 0
    if current:
        tail_words = sum(words(unit["text"]) for unit in current)
        previous_words = (
            sum(words(unit["text"]) for unit in passages[-1]) if passages else 0
        )
        if (
            passages
            and tail_words < MIN_TAIL_WORDS
            and previous_words + tail_words <= MAX_WORDS + 20
        ):
            passages[-1].extend(current)
        else:
            passages.append(current)

    return [
        {
            "text": "\n".join(unit["text"] for unit in group),
            "table": any(unit["table"] for unit in group),
        }
        for group in passages
    ]


def passages_of(path: Path) -> list[dict]:
    return chunk(structured(raw_blocks(pdf_pages(path))))


def passage_title(source: dict) -> str:
    """The document title; a policy also names its insurer, as its conditions never do."""
    title = source["title"].strip()
    organisation = source["organisation"].split("/")[0].strip()
    if source["type"] == "polis" and organisation.lower() not in title.lower():
        return f"{title} {organisation}"
    return title


def probe(path: Path) -> None:
    passages = passages_of(path)
    sizes = [words(passage["text"]) for passage in passages]
    tables = sum(passage["table"] for passage in passages)
    print(f"{len(passages)} passages, {sum(sizes)} words, {tables} with a table")
    for number in sorted({0, len(passages) // 3, 2 * len(passages) // 3}):
        if number < len(passages):
            print(f"\n--- passage {number + 1} ({sizes[number]} words)")
            print(passages[number]["text"])


def main() -> None:
    with (DATA / "raw" / "index.jsonl").open(encoding="utf-8") as handle:
        sources = [json.loads(line) for line in handle if line.strip()]

    corpus: list[dict] = []
    documents: list[dict] = []
    filled: Counter[str] = Counter()
    for source in sources:
        kind = source["type"]
        passages = passages_of(ROOT / source["file"])
        included = MIN_PASSAGES <= len(passages) <= MAX_PASSAGES
        documents.append(
            {
                "doc": source["doc"],
                "type": kind,
                "organisation": source["organisation"],
                "topic": source["topic"],
                "title": passage_title(source),
                "url": source["url"],
                "sha256": source["sha256"],
                "passages": len(passages),
                "in_benchmark": included,
            }
        )
        if not included:
            continue
        filled[kind] += len(passages)
        for number, passage in enumerate(passages, start=1):
            corpus.append(
                {
                    "id": f"{source['doc']}-p{number:03d}",
                    "doc": source["doc"],
                    "kind": kind,
                    "organisation": source["organisation"],
                    "topic": source["topic"],
                    "title": passage_title(source),
                    "table": passage["table"],
                    "words": words(passage["text"]),
                    "text": passage["text"],
                }
            )

    for name, rows in (("corpus", corpus), ("documents", documents)):
        with (DATA / f"{name}.jsonl").open("w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(
        f"corpus: {len(corpus)} passages from {len({p['doc'] for p in corpus})} documents"
    )
    for kind in sorted(filled):
        chosen = [d for d in documents if d["type"] == kind and d["in_benchmark"]]
        left = [
            d["doc"] for d in documents if d["type"] == kind and not d["in_benchmark"]
        ]
        print(
            f"  {kind}: {filled[kind]} passages in {len(chosen)} documents; left out: {left}"
        )


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--probe":
        probe(Path(sys.argv[2]))
    else:
        main()
