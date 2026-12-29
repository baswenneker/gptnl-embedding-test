"""Fetch government letters and answers to parliamentary questions from the
Tweede Kamer open data API (OData v4).

Output:
  data/raw/<kind>/<DocumentNummer>.docx   the original Word files
  data/raw/index.jsonl                    one metadata record per document

Only documents dated on or after DATE_FROM are fetched: the GPT-NL model weights
were published on Hugging Face on 2026-12-09, so no evaluated model can have
seen these texts during training. DATE_TO pins the set for reproducibility.

Standard library only. Run with: python3 -I scripts/01_fetch_documents.py
"""

import json
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "https://gegevensmagazijn.tweedekamer.nl/OData/v4/2.0"
DATE_FROM = "2026-12-10T00:00:00Z"
DATE_TO = "2026-12-24T23:59:59Z"
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

KINDS = {
    "brief": "Brief regering",
    "kamervragen": "Antwoord schriftelijke vragen",
}

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"


def get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=60) as response:
        return json.load(response)


def list_documents(soort: str) -> list[dict]:
    """Return all documents of one kind in the date window, following paging."""
    query = {
        "$filter": (
            f"Verwijderd eq false and Soort eq '{soort}' "
            f"and Datum ge {DATE_FROM} and Datum le {DATE_TO}"
        ),
        "$expand": "DocumentActor",
        "$orderby": "Datum asc,DocumentNummer asc",
    }
    # No $top: the server pages by 250 and returns @odata.nextLink for the rest.
    url = (
        f"{BASE}/Document?{urllib.parse.urlencode(query, quote_via=urllib.parse.quote)}"
    )
    documents = []
    while url:
        page = get_json(url)
        documents.extend(page.get("value", []))
        url = page.get("@odata.nextLink")
    return documents


def download(job: tuple[str, Path]) -> bool:
    doc_id, target = job
    if target.exists() and target.stat().st_size > 0:
        return True
    url = f"{BASE}/Document({doc_id})/resource"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=120) as response:
                data = response.read()
            target.write_bytes(data)
            return True
        except Exception as error:  # noqa: BLE001 - report and retry any failure
            print(f"  retry {attempt + 1} for {target.name}: {error}", file=sys.stderr)
            time.sleep(2 * (attempt + 1))
    return False


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    records = []
    jobs = []
    for kind, soort in KINDS.items():
        (RAW / kind).mkdir(exist_ok=True)
        documents = list_documents(soort)
        skipped = 0
        for doc in documents:
            if doc.get("ContentType") != DOCX:
                skipped += 1
                continue
            number = doc["DocumentNummer"]
            signers = [
                {
                    "naam": actor.get("ActorNaam"),
                    "functie": actor.get("Functie"),
                    "relatie": actor.get("Relatie"),
                }
                for actor in doc.get("DocumentActor", [])
                if not actor.get("Verwijderd")
            ]
            records.append(
                {
                    "kind": kind,
                    "id": doc["Id"],
                    "nummer": number,
                    "onderwerp": doc.get("Onderwerp"),
                    "datum": (doc.get("Datum") or "")[:10],
                    "ondertekenaars": signers,
                    "file": f"data/raw/{kind}/{number}.docx",
                }
            )
            jobs.append((doc["Id"], RAW / kind / f"{number}.docx"))
        print(f"{soort}: {len(documents)} found, {skipped} skipped (not a Word file)")

    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(download, jobs))
    failed = [job[1].name for job, ok in zip(jobs, results) if not ok]

    with (RAW / "index.jsonl").open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"downloaded {len(jobs) - len(failed)} of {len(jobs)} files")
    if failed:
        print("FAILED:", ", ".join(failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
