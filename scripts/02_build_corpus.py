"""Turn the downloaded Word files into retrieval passages.

Input:   data/raw/index.jsonl and the .docx files it points to
Output:  data/corpus.jsonl                 all passages (letters and answers)
         data/kamervragen/pairs_raw.jsonl  human-written question -> answer passages

Letters ("brief") are cut into passages of about 200 words on paragraph
boundaries. Answers to parliamentary questions ("kamervragen") are split into
question/answer pairs: the answer text becomes one or more passages, the
question text is kept out of the corpus and becomes a test query.

Standard library only. Run with: python3 -I scripts/02_build_corpus.py
"""

import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_INDEX = ROOT / "data" / "raw" / "index.jsonl"
CORPUS = ROOT / "data" / "corpus.jsonl"
PAIRS = ROOT / "data" / "kamervragen" / "pairs_raw.jsonl"

TARGET_WORDS = 200  # preferred passage size
MAX_WORDS = 240  # hard limit, so a passage fits in 512 tokens
MIN_TAIL_WORDS = 60  # a shorter last passage is merged into the previous one

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
# Elements whose text is not part of the running text: text boxes (letterhead),
# drawings and tracked deletions.
SKIP_TAGS = {
    f"{W}drawing",
    f"{W}pict",
    f"{W}object",
    f"{W}del",
    f"{W}moveFrom",
    f"{MC}AlternateContent",
}

HEADING_STYLE = re.compile(r"kop|heading|titel|title", re.IGNORECASE)
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý0-9“\"'(])")


def words(text: str) -> int:
    return len(text.split())


def clean(text: str) -> str:
    """Collapse whitespace per line and drop empty lines."""
    lines = [re.sub(r"[ \t\u00a0]+", " ", line).strip() for line in text.split("\n")]
    return "\n".join(line for line in lines if line)


def element_text(element: ET.Element) -> str:
    parts: list[str] = []

    def walk(node: ET.Element) -> None:
        for child in node:
            tag = child.tag
            if tag in SKIP_TAGS:
                continue
            if tag == f"{W}t":
                parts.append(child.text or "")
            elif tag == f"{W}tab":
                parts.append(" ")
            elif tag in (f"{W}br", f"{W}cr"):
                parts.append("\n")
            elif tag == f"{W}noBreakHyphen":
                parts.append("-")
            else:
                walk(child)

    walk(element)
    return clean("".join(parts))


def paragraph_block(paragraph: ET.Element) -> dict | None:
    text = element_text(paragraph)
    if not text:
        return None
    properties = paragraph.find(f"{W}pPr")
    style = ""
    is_list = False
    if properties is not None:
        style_element = properties.find(f"{W}pStyle")
        if style_element is not None:
            style = style_element.get(f"{W}val", "")
        is_list = properties.find(f"{W}numPr") is not None
    return {"text": text, "style": style, "list": is_list, "table": False}


def table_blocks(table: ET.Element) -> list[dict]:
    rows = []
    max_cells = 0
    for row in table.iter(f"{W}tr"):
        cells = [element_text(cell) for cell in row.findall(f"{W}tc")]
        cells = [cell.replace("\n", " ") for cell in cells]
        if any(cells):
            rows.append(cells)
            max_cells = max(max_cells, len(cells))
    if not rows:
        return []
    if max_cells <= 1:
        # A one-column table is a layout device: treat its cells as paragraphs.
        return [
            {"text": row[0], "style": "", "list": False, "table": False}
            for row in rows
            if row and row[0]
        ]
    text = "\n".join(" | ".join(cell for cell in row) for row in rows)
    return [{"text": text, "style": "", "list": False, "table": True}]


def body_blocks(path: Path) -> list[dict]:
    """Return the top-level paragraphs and tables of a Word document, in order."""
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    body = root.find(f"{W}body")
    blocks: list[dict] = []

    def visit(container: ET.Element) -> None:
        for child in container:
            if child.tag == f"{W}p":
                block = paragraph_block(child)
                if block:
                    blocks.append(block)
            elif child.tag == f"{W}tbl":
                blocks.extend(table_blocks(child))
            elif child.tag == f"{W}sdt":
                content = child.find(f"{W}sdtContent")
                if content is not None:
                    visit(content)

    if body is not None:
        visit(body)
    return blocks


def ministries(record: dict) -> list[str]:
    names = []
    for signer in record["ondertekenaars"]:
        function = signer.get("functie") or ""
        if function.lower().startswith("minister-president"):
            name = "Algemene Zaken"
        else:
            match = re.match(
                r"^(?:minister|staatssecretaris)\s+(?:van|voor)\s+(.*)$",
                function,
                re.IGNORECASE,
            )
            name = match.group(1).strip() if match else ""
        if name and name not in names:
            names.append(name)
    return names


# --------------------------------------------------------------------------
# Letters
# --------------------------------------------------------------------------

CLOSING = re.compile(r"^(Hoogachtend|Met vriendelijke groet)", re.IGNORECASE)
SIGNATURE = re.compile(
    r"^(de\s+)?(minister|staatssecretaris)\b[^.]{0,140},?$", re.IGNORECASE
)


def letter_body(blocks: list[dict]) -> list[dict]:
    """Cut the letterhead before the salutation and everything from the closing."""
    start = None
    for index, block in enumerate(blocks[:80]):
        if re.match(r"^Geachte\b", block["text"]):
            start = index + 1
            break
    if start is None:
        start = next(
            (i for i, block in enumerate(blocks) if words(block["text"]) >= 30), 0
        )
    body = blocks[start:]

    end = len(body)
    for index, block in enumerate(body):
        if CLOSING.match(block["text"]):
            end = index
            break
    else:
        for index, block in enumerate(body):
            late = index >= len(body) // 2
            if late and words(block["text"]) <= 14 and SIGNATURE.match(block["text"]):
                end = index
                break
    return body[:end]


def is_heading(block: dict) -> bool:
    if block["table"] or block["list"]:
        return False
    if HEADING_STYLE.search(block["style"]):
        return True
    text = block["text"]
    return "\n" not in text and words(text) <= 12 and not re.search(r"[.;:,?!]$", text)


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
        if is_heading(block):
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


# --------------------------------------------------------------------------
# Answers to parliamentary questions
# --------------------------------------------------------------------------

QUESTION_MARK = re.compile(r"^Vraag\s+(\d+)\s*[:.]?\s*(.*)$", re.DOTALL)
NUMBER_LIST = r"\d+(?:\s*(?:,|en|&|t/m|tot en met|-|–)\s*(?:vraag\s+)?\d+)*"
ANSWER_MARK = re.compile(
    rf"^Antwoord(?:en)?\b(?:\s+op)?(?:\s+(?:de\s+)?vra(?:ag|gen))?\s*({NUMBER_LIST})?\s*[:.]?\s*(.*)$",
    re.DOTALL | re.IGNORECASE,
)
FOOTNOTE_LINE = re.compile(r"^(\d{1,2}\)|\[\d{1,2}\])\s")
FOOTNOTE_MARK = re.compile(r"\s*(\d{1,2}\)|\[\d{1,2}\])\s*$")
NUMBERED = re.compile(r"^(\d{1,2})\.\s+(.*)$", re.DOTALL)
QUESTION_END = re.compile(r"\?\s*(\d{1,2}\)|\[\d{1,2}\])?\s*$")
MIN_ANSWER_WORDS = 25  # shorter answers ("Ja.") hold nothing to retrieve


def answer_numbers(spec: str | None) -> list[int]:
    if not spec:
        return []
    numbers = [int(number) for number in re.findall(r"\d+", spec)]
    if (
        re.search(r"t/m|tot en met|-|–", spec)
        and len(numbers) == 2
        and numbers[0] < numbers[1]
    ):
        return list(range(numbers[0], numbers[1] + 1))
    return numbers


def strip_header(blocks: list[dict]) -> list[dict]:
    """Drop the lines up to 'Antwoord van ... (ontvangen ...)' and reference lines."""
    start = 0
    for index, block in enumerate(blocks[:10]):
        if "(ontvangen" in block["text"]:
            start = index + 1
            break
    body = blocks[start:]
    while body and re.match(r"^(Zie ook|Mede namens)", body[0]["text"]):
        body = body[1:]
    while body and FOOTNOTE_LINE.match(body[-1]["text"]):
        body = body[:-1]
    return body


def parse_unmarked(blocks: list[dict]) -> tuple[str, list[dict]]:
    """Parse documents without 'Vraag'/'Antwoord' markers.

    Layout D: questions carry a typed number ("1. Bent u ...?").
    Layout E: questions are auto-numbered list items that end in a question mark.
    In both, the paragraphs after a question are its answer.
    """
    numbered = {i: NUMBERED.match(block["text"]) for i, block in enumerate(blocks)}
    sequence = [int(match.group(1)) for match in numbered.values() if match]
    items: list[dict] = []

    if len(sequence) >= 2 and sequence == list(range(1, len(sequence) + 1)):
        current: dict | None = None
        in_question = False
        for index, block in enumerate(blocks):
            match = numbered[index]
            if match:
                current = {
                    "number": int(match.group(1)),
                    "question": [match.group(2).strip()],
                    "answer": [],
                    "answer_for": [],
                }
                items.append(current)
                in_question = not QUESTION_END.search(block["text"])
            elif current is not None:
                # A question can be hard-wrapped over several paragraphs.
                if in_question and len(current["question"]) < 8:
                    current["question"].append(block["text"])
                    in_question = not QUESTION_END.search(block["text"])
                else:
                    in_question = False
                    current["answer"].append(block)
        return "D", items

    group: list[dict] = []  # questions that share the answer that follows them
    answer: list[dict] = []
    for block in blocks:
        if block["list"] and QUESTION_END.search(block["text"]):
            if answer:
                group, answer = [], []
            item = {
                "number": len(items) + 1,
                "question": [block["text"]],
                "answer": answer,
                "answer_for": [],
            }
            if group:
                item["shared_with"] = group[0]["number"]
            group.append(item)
            items.append(item)
        elif group:
            answer.append(block)
    if len(items) >= 2:
        return "E", items
    return "none", []


def parse_questions(blocks: list[dict]) -> tuple[str, list[dict]]:
    """Return (layout type, [{numbers, question, answer_blocks}])."""
    texts = [block["text"] for block in blocks]
    question_at = {i: QUESTION_MARK.match(t) for i, t in enumerate(texts)}
    answer_at = {i: ANSWER_MARK.match(t) for i, t in enumerate(texts)}
    has_questions = any(question_at.values())
    has_answers = any(answer_at.values())

    items: list[dict] = []
    if has_questions:
        layout = "A" if has_answers else "B"
        current: dict | None = None
        mode = None
        for index, block in enumerate(blocks):
            question = question_at[index]
            answer = answer_at[index] if has_answers else None
            if question:
                current = {
                    "number": int(question.group(1)),
                    "question": [],
                    "answer": [],
                    "answer_for": [],
                }
                items.append(current)
                remainder = question.group(2).strip()
                if remainder:
                    current["question"].append(remainder)
                # Layout B has no answer marker: the question is one paragraph.
                mode = "question" if (has_answers or not remainder) else "answer"
            elif answer and current is not None:
                current["answer_for"] = answer_numbers(answer.group(1))
                remainder = answer.group(2).strip()
                if remainder:
                    current["answer"].append({**block, "text": remainder})
                mode = "answer"
            elif current is not None:
                if mode == "question":
                    current["question"].append(block["text"])
                    if not has_answers:
                        mode = "answer"
                else:
                    current["answer"].append(block)
    elif has_answers:
        layout = "C"
        marks = [i for i, match in answer_at.items() if match]
        for position, index in enumerate(marks):
            if index == 0:
                continue
            stop = marks[position + 1] - 1 if position + 1 < len(marks) else len(blocks)
            answer_blocks = []
            match = answer_at[index]
            remainder = match.group(2).strip() if match else ""
            if remainder:
                answer_blocks.append({**blocks[index], "text": remainder})
            answer_blocks.extend(blocks[index + 1 : stop])
            items.append(
                {
                    "number": position + 1,
                    "question": [texts[index - 1]],
                    "answer": answer_blocks,
                    "answer_for": [],
                }
            )
    else:
        layout, items = parse_unmarked(blocks)
    return layout, items


def main() -> None:
    records = [json.loads(line) for line in RAW_INDEX.open(encoding="utf-8")]
    corpus: list[dict] = []
    pairs: list[dict] = []
    layouts = Counter()
    problems: list[str] = []

    for record in records:
        path = ROOT / record["file"]
        try:
            blocks = body_blocks(path)
        except Exception as error:  # noqa: BLE001 - a broken file must not stop the run
            problems.append(f"{record['nummer']}: {error}")
            continue
        names = ministries(record)
        base = {
            "doc": record["nummer"],
            "kind": record["kind"],
            "title": record["onderwerp"] or "",
            "datum": record["datum"],
            "ministeries": names,
            "defensie": "Defensie" in names,
        }

        if record["kind"] == "brief":
            passages = chunk(letter_body(blocks))
            for number, passage in enumerate(passages, start=1):
                corpus.append(
                    {
                        "id": f"{record['nummer']}-p{number:02d}",
                        **base,
                        "text": passage["text"],
                        "words": words(passage["text"]),
                        "table": passage["table"],
                    }
                )
            if not passages:
                problems.append(f"{record['nummer']}: no body text found")
            continue

        layout, items = parse_questions(strip_header(blocks))
        layouts[layout] += 1
        # A combined answer ("Antwoord op vraag 2 en 3") sits under the last of its
        # questions: copy it to the earlier questions it names.
        by_number = {item["number"]: item for item in items}
        for item in items:
            for number in item["answer_for"]:
                other = by_number.get(number)
                if other is not None and other is not item and not other["answer"]:
                    other["answer"] = item["answer"]
                    other["shared_with"] = item["number"]
        for item in items:
            question = FOOTNOTE_MARK.sub(
                "", clean(" ".join(item["question"])).replace("\n", " ")
            )
            # Some documents repeat the question number inside the text ("3. Wat ...").
            question = re.sub(r"^\d{1,2}[.)]?\s+(?=[A-ZÀ-Ý])", "", question)
            answer_words = sum(words(block["text"]) for block in item["answer"])
            if not question or answer_words < MIN_ANSWER_WORDS:
                continue
            owner = item.get("shared_with", item["number"])
            passage_ids = []
            passages = chunk(item["answer"])
            for number, passage in enumerate(passages, start=1):
                passage_id = f"{record['nummer']}-a{owner:02d}-{number:02d}"
                passage_ids.append(passage_id)
                if "shared_with" in item:
                    continue  # already added for the question that owns the answer
                corpus.append(
                    {
                        "id": passage_id,
                        **base,
                        "text": passage["text"],
                        "words": words(passage["text"]),
                        "table": passage["table"],
                    }
                )
            pairs.append(
                {
                    "id": f"{record['nummer']}-q{item['number']:02d}",
                    "doc": record["nummer"],
                    "title": base["title"],
                    "ministeries": names,
                    "defensie": base["defensie"],
                    "vraag_nr": item["number"],
                    "question": question,
                    "passage_ids": passage_ids,
                    "answer_words": sum(words(p["text"]) for p in passages),
                    "layout": layout,
                }
            )

    # Passage ids must be unique; shared answers were added once on purpose.
    seen = Counter(passage["id"] for passage in corpus)
    duplicates = [key for key, count in seen.items() if count > 1]
    if duplicates:
        problems.append(f"duplicate passage ids: {duplicates[:5]}")
    known = set(seen)
    for pair in pairs:
        missing = [pid for pid in pair["passage_ids"] if pid not in known]
        if missing:
            problems.append(
                f"{pair['id']}: answer passages missing from corpus {missing}"
            )

    CORPUS.parent.mkdir(parents=True, exist_ok=True)
    PAIRS.parent.mkdir(parents=True, exist_ok=True)
    with CORPUS.open("w", encoding="utf-8") as handle:
        for passage in corpus:
            handle.write(json.dumps(passage, ensure_ascii=False) + "\n")
    with PAIRS.open("w", encoding="utf-8") as handle:
        for pair in pairs:
            handle.write(json.dumps(pair, ensure_ascii=False) + "\n")

    letters = [p for p in corpus if p["kind"] == "brief"]
    answers = [p for p in corpus if p["kind"] == "kamervragen"]
    sizes = sorted(p["words"] for p in corpus)
    print(f"documents: {len(records)}")
    print(f"passages: {len(corpus)} (letters {len(letters)}, answers {len(answers)})")
    print(
        f"  of which Defensie: {sum(p['defensie'] for p in corpus)}, with a table: {sum(p['table'] for p in corpus)}"
    )
    print(
        f"  words per passage: median {sizes[len(sizes) // 2]}, max {sizes[-1]}, over {MAX_WORDS}: {sum(s > MAX_WORDS for s in sizes)}"
    )
    print(f"question/answer pairs: {len(pairs)}; layouts per document: {dict(layouts)}")
    if problems:
        print(f"PROBLEMS ({len(problems)}):")
        for problem in problems[:20]:
            print("  ", problem)
        sys.exit(1)


if __name__ == "__main__":
    main()
