"""Download all PDF URLs mentioned in scrape JSONs to scrapes/pdfs/{nr}_{slug}.pdf."""
import json
import glob
import re
from pathlib import Path
from urllib.parse import urlparse
import requests

BASE = Path(__file__).parent
PDF_DIR = BASE / "scrapes" / "pdfs"
PDF_DIR.mkdir(parents=True, exist_ok=True)

pdf_re = re.compile(r'(https?://[^\s"\\]+\.pdf)', re.IGNORECASE)


def slugify(s: str, max_len: int = 40) -> str:
    s = re.sub(r'[^\w\-]+', '_', s.strip())
    return s[:max_len].strip('_').lower()


def find_pdfs():
    """Return list of (nr, operator_name, url) for all PDFs found in scrape JSONs."""
    seen = set()
    results = []
    for f in sorted((BASE / "scrapes").glob("batch_*.json")):
        data = json.loads(f.read_text(encoding='utf-8'))
        for op in data:
            nr = op.get('nr')
            name = op.get('operator_name', '')
            blob = json.dumps(op, ensure_ascii=False)
            for pdf in pdf_re.findall(blob):
                key = (nr, pdf)
                if key in seen:
                    continue
                seen.add(key)
                results.append((nr, name, pdf))
    return results


def download(pdfs: list[tuple]) -> list[dict]:
    """Download each PDF; return metadata list."""
    log = []
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    })
    for i, (nr, name, url) in enumerate(pdfs, 1):
        slug = slugify(name or "op")
        # Disambiguate when same op has multiple PDFs
        existing = list(PDF_DIR.glob(f"{nr:03d}_{slug}*.pdf"))
        suffix = f"_{len(existing)+1}" if existing else ""
        fname = f"{nr:03d}_{slug}{suffix}.pdf"
        target = PDF_DIR / fname

        entry = {"nr": nr, "operator": name, "url": url, "file": fname}
        try:
            r = session.get(url, timeout=30, allow_redirects=True)
            entry["status_code"] = r.status_code
            entry["bytes"] = len(r.content) if r.ok else 0
            if r.ok and r.content[:4] == b"%PDF":
                target.write_bytes(r.content)
                entry["ok"] = True
            else:
                entry["ok"] = False
                entry["error"] = f"status={r.status_code}, first_bytes={r.content[:8]!r}"
        except Exception as e:
            entry["ok"] = False
            entry["error"] = str(e)[:150]
        log.append(entry)
        status = "OK" if entry.get("ok") else "FAIL"
        print(f"  [{i:>2}/{len(pdfs)}] {status:>4}  #{nr:>3}  {name[:30]:30}  {entry.get('bytes', 0):>8} B  <-  {url[-60:]}")
    return log


def main():
    pdfs = find_pdfs()
    print(f"Found {len(pdfs)} PDF URLs to download")
    print()
    log = download(pdfs)
    # Save log
    (BASE / "scrapes" / "pdf_download_log.json").write_text(
        json.dumps(log, ensure_ascii=False, indent=2), encoding='utf-8'
    )
    ok = sum(1 for e in log if e.get("ok"))
    print()
    print(f"Downloaded: {ok} / {len(log)}")
    print(f"Failed:     {len(log) - ok}")
    print(f"Target:     {PDF_DIR}")


if __name__ == "__main__":
    main()
