"""Retry failed PDF downloads with stronger headers / streaming."""
import json
import re
from pathlib import Path
import requests

BASE = Path(__file__).parent
PDF_DIR = BASE / "scrapes" / "pdfs"


def slugify(s: str, max_len: int = 40) -> str:
    s = re.sub(r'[^\w\-]+', '_', s.strip())
    return s[:max_len].strip('_').lower()


def main():
    log = json.loads((BASE / "scrapes" / "pdf_download_log.json").read_text(encoding='utf-8'))
    failed = [e for e in log if not e.get("ok")]
    print(f"Retrying {len(failed)} failed downloads...")

    # Beef-up headers
    common = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Accept": "application/pdf,application/octet-stream,*/*",
        "Accept-Language": "sk-SK,sk;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Referer": "https://www.google.com/",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }

    recovered = []
    session = requests.Session()
    for i, entry in enumerate(failed, 1):
        nr = entry["nr"]
        name = entry["operator"]
        url = entry["url"]
        # Domain-specific Referer helps for some sites
        from urllib.parse import urlparse
        parsed = urlparse(url)
        referer = f"{parsed.scheme}://{parsed.netloc}/"
        headers = {**common, "Referer": referer}

        slug = slugify(name)
        existing = list(PDF_DIR.glob(f"{nr:03d}_{slug}*.pdf"))
        suffix = f"_{len(existing)+1}" if existing else ""
        fname = f"{nr:03d}_{slug}{suffix}.pdf"
        target = PDF_DIR / fname

        try:
            r = session.get(url, headers=headers, timeout=30, allow_redirects=True, stream=True)
            content = r.content
            if r.ok and content[:4] == b"%PDF":
                target.write_bytes(content)
                print(f"  [{i:>2}/{len(failed)}] RECOVERED #{nr:>3} {name[:30]:30} {len(content):>8} B")
                recovered.append({
                    "nr": nr, "operator": name, "url": url, "file": fname,
                    "status_code": r.status_code, "bytes": len(content), "ok": True
                })
            else:
                print(f"  [{i:>2}/{len(failed)}] still FAIL #{nr:>3} {name[:30]:30} status={r.status_code} bytes={len(content)} first={content[:20]!r}")
        except Exception as e:
            print(f"  [{i:>2}/{len(failed)}] ERR #{nr:>3} {name[:30]:30} {str(e)[:80]}")

    # Update log
    if recovered:
        # Overwrite old failed entries with recovered
        by_key = {(e["nr"], e["url"]): e for e in log}
        for r in recovered:
            by_key[(r["nr"], r["url"])] = r
        new_log = list(by_key.values())
        (BASE / "scrapes" / "pdf_download_log.json").write_text(
            json.dumps(new_log, ensure_ascii=False, indent=2), encoding='utf-8'
        )
    print()
    print(f"Recovered: {len(recovered)} / {len(failed)}")


if __name__ == "__main__":
    main()
