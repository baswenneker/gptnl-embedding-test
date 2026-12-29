"""Download the business documents of the second benchmark.

Input:   data/bedrijf/sources/<type>.json   public PDF URLs, each one downloaded and checked
Output:  data/bedrijf/raw/<doc id>/doc.pdf    one directory per file; the files are untrusted
         data/bedrijf/raw/index.jsonl         doc id, source fields, size and sha256

Five types: insurance policy conditions, collective labour agreements, product manuals,
contract terms, and documents that organisations write for their staff and suppliers.

Needs curl. Standard library only. Run with: python3 -I scripts/15_fetch_business.py
"""

import hashlib
import json
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "bedrijf" / "sources"
RAW = ROOT / "data" / "bedrijf" / "raw"

# File name of the source list -> prefix of the document ids.
TYPES = {
    "polis": "polis",
    "cao": "cao",
    "handleiding": "handl",
    "voorwaarden": "voorw",
    "personeel": "pers",
}
USER_AGENT = "Mozilla/5.0 (compatible; research-client)"
PAUSE_SECONDS = 1.0


def download(url: str, target: Path) -> None:
    if not url.startswith(("https://", "http://")):
        raise SystemExit(f"not a web address: {url}")
    command = ["curl", "-sL", "--max-time", "120", "-A", USER_AGENT]
    subprocess.run([*command, "-o", str(target), url], check=True, timeout=150)


def recorded_hashes() -> dict[str, str]:
    """The sha256 of each file the published benchmark was built from."""
    path = ROOT / "data" / "bedrijf" / "documents.jsonl"
    if not path.exists():
        return {}
    lines = path.read_text(encoding="utf-8").splitlines()
    return {row["doc"]: row["sha256"] for row in map(json.loads, filter(None, lines))}


def main() -> None:
    recorded = recorded_hashes()
    rows = []
    failed = []
    for name, prefix in TYPES.items():
        sources = json.loads((SOURCES / f"{name}.json").read_text(encoding="utf-8"))
        for number, source in enumerate(sources, start=1):
            doc = f"{prefix}-{number:02d}"
            target = RAW / doc / "doc.pdf"
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                try:
                    download(source["url"], target)
                except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                    target.unlink(missing_ok=True)
                time.sleep(PAUSE_SECONDS)
            content = target.read_bytes() if target.exists() else b""
            if not content.startswith(b"%PDF"):
                target.unlink(missing_ok=True)
                failed.append(f"{doc} {source['url']}")
                continue
            rows.append(
                {
                    "doc": doc,
                    **source,
                    "file": str(target.relative_to(ROOT)),
                    "bytes": len(content),
                    "sha256": hashlib.sha256(content).hexdigest(),
                }
            )
    with (RAW / "index.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    per_type = {name: sum(row["type"] == name for row in rows) for name in TYPES}
    print(f"{len(rows)} documents on disk: {per_type}")
    for row in rows:
        if recorded.get(row["doc"], row["sha256"]) != row["sha256"]:
            print(f"CHANGED since the benchmark was built: {row['doc']} {row['url']}")
    for line in failed:
        print(f"FAILED (no PDF came back): {line}")


if __name__ == "__main__":
    main()
