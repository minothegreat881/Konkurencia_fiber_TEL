"""Extract text + tables from downloaded PDFs to scrapes/pdf_text/{nr}_{name}.txt"""
import json
import re
from pathlib import Path
import pdfplumber

BASE = Path(__file__).parent
PDF_DIR = BASE / "scrapes" / "pdfs"
TEXT_DIR = BASE / "scrapes" / "pdf_text"
TEXT_DIR.mkdir(parents=True, exist_ok=True)


def extract_pdf(path: Path) -> dict:
    """Return {text, tables, pages, error?} dict for one PDF."""
    out = {"text_pages": [], "tables": [], "page_count": 0, "error": None}
    try:
        with pdfplumber.open(path) as pdf:
            out["page_count"] = len(pdf.pages)
            for i, page in enumerate(pdf.pages, 1):
                try:
                    text = page.extract_text() or ""
                    out["text_pages"].append({"page": i, "text": text})
                except Exception as e:
                    out["text_pages"].append({"page": i, "text": "", "err": str(e)[:100]})
                try:
                    tables = page.extract_tables() or []
                    for j, t in enumerate(tables, 1):
                        out["tables"].append({
                            "page": i,
                            "table_idx": j,
                            "rows": [[(c or "").strip() for c in row] for row in t]
                        })
                except Exception as e:
                    pass
    except Exception as e:
        out["error"] = str(e)[:200]
    return out


def main():
    # Load download log to map files back to operators
    log = json.loads((BASE / "scrapes" / "pdf_download_log.json").read_text(encoding='utf-8'))
    downloaded = [e for e in log if e.get("ok")]

    summary = []
    for entry in downloaded:
        nr = entry["nr"]
        op = entry["operator"]
        fname = entry["file"]
        src = PDF_DIR / fname
        if not src.exists():
            continue
        print(f"  Parsing #{nr:>3} {op[:30]:30}  {fname}")
        result = extract_pdf(src)

        # Write concatenated text for LLM parsing
        out_text = TEXT_DIR / f"{fname.replace('.pdf', '.txt')}"
        parts = [f"=== PDF: {entry['url']} ===\n"]
        parts.append(f"Operator nr: {nr}\nOperator: {op}\nPages: {result['page_count']}\n\n")
        for p in result["text_pages"]:
            parts.append(f"--- Page {p['page']} ---\n")
            parts.append(p["text"] + "\n\n")
        if result["tables"]:
            parts.append("\n=== EXTRACTED TABLES ===\n")
            for t in result["tables"]:
                parts.append(f"\nTable p.{t['page']} #{t['table_idx']}:\n")
                for row in t["rows"]:
                    parts.append(" | ".join(row) + "\n")
        out_text.write_text("".join(parts), encoding='utf-8')

        chars = sum(len(p["text"]) for p in result["text_pages"])
        summary.append({
            "nr": nr, "operator": op, "file": fname, "url": entry["url"],
            "text_file": out_text.name,
            "pages": result["page_count"],
            "chars": chars,
            "tables": len(result["tables"]),
            "error": result["error"],
        })

    # Write summary
    (BASE / "scrapes" / "pdf_text_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8'
    )
    print()
    print(f"Extracted text from {len(summary)} PDFs")
    print(f"Total chars: {sum(s['chars'] for s in summary):,}")
    print(f"Total tables: {sum(s['tables'] for s in summary)}")
    print(f"With errors: {sum(1 for s in summary if s['error'])}")
    print(f"Output: {TEXT_DIR}")


if __name__ == "__main__":
    main()
