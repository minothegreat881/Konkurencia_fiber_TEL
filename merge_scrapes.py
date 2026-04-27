"""
Merge scrapes/batch_*.json into:
- tariffs.csv  (1 row per tariff, with source_url)
- bundles.csv  (1 row per bundle)
- operators_overview.csv  (1 row per operator, rollup)
- unmapped_pricing_providers.csv  (pricing.tsv entries not matched to any scraped operator)

No bucketing (cheapest/mid/top) — keep raw tariff-level data.
"""

import csv
import json
import glob
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).parent
SCRAPES = BASE / "scrapes"


def load_operators_ref() -> dict[int, dict]:
    """Load tier + MSI + tech from operators.tsv keyed by nr."""
    ref = {}
    with open(BASE / "operators.tsv", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            ref[int(row["nr"])] = {
                "tier": row["tier"],
                "msi_coverage": int(row["msi_coverage"]),
                "technologie": row["technologie"],
                "name_ref": row["operator"],
            }
    return ref


def load_all_scrapes() -> list[dict]:
    """Load and flatten all batch_*.json + pdf_batch_*.json into operator records.

    Multiple records may have the same nr (web scrape + PDF parse). We keep them
    separate in the raw list; downstream code dedupes by nr for overview metadata
    but preserves all tariffs.
    """
    all_ops = []
    patterns = ["batch_*.json", "pdf_batch_*.json"]
    for pat in patterns:
        for f in sorted(SCRAPES.glob(pat)):
            # Skip helper/log files
            if f.name in ("_batches.json", "pdf_download_log.json", "pdf_text_summary.json"):
                continue
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
            except Exception as e:
                print(f"  [warn] {f.name}: {e}")
                continue
            if isinstance(data, list):
                # Tag each op with its source batch for debugging
                for op in data:
                    op.setdefault("_source_batch", f.name)
                all_ops.extend(data)
            elif isinstance(data, dict) and "operators" in data:
                all_ops.extend(data["operators"])
    return all_ops


def build_tariffs_csv(operators: list[dict]) -> list[dict]:
    """Flatten: one row per tariff. Include operator metadata for join convenience."""
    rows = []
    for op in operators:
        op_nr = op.get("nr")
        op_name = op.get("operator_name", "")
        scraped_at = op.get("scraped_at", "")
        website = op.get("website_url", "")
        fetch_status = op.get("fetch_status", "")
        region = op.get("region", "")
        owner = op.get("owner_group", "")

        for t in op.get("tariffs", []) or []:
            rows.append({
                "operator_nr": op_nr,
                "operator_name": op_name,
                "tariff_name": t.get("tariff_name", ""),
                "tariff_category": t.get("tariff_category", "internet"),
                "price_raw": t.get("price_raw", ""),
                "monthly_price_eur": t.get("monthly_price_eur"),
                "price_notes": t.get("price_notes", ""),
                "vat_included": t.get("vat_included", ""),
                "speed_raw": t.get("speed_raw", ""),
                "speed_down_mbps": t.get("speed_down_mbps"),
                "speed_up_mbps": t.get("speed_up_mbps"),
                "data_limit_raw": t.get("data_limit_raw", ""),
                "data_limit_gb": t.get("data_limit_gb"),
                "is_unlimited_data": t.get("is_unlimited_data", ""),
                "includes_tv": t.get("includes_tv", ""),
                "includes_mobile": t.get("includes_mobile", ""),
                "includes_calls": t.get("includes_calls", ""),
                "included_services": "; ".join(t.get("included_services", []) or []),
                "binding_months": t.get("binding_months"),
                "promo_eur": t.get("promo_eur"),
                "promo_months": t.get("promo_months"),
                "promo_notes": t.get("promo_notes", ""),
                "technology": t.get("technology", ""),
                "source_url": t.get("source_url", ""),
                "source_type": t.get("source_type", ""),
                "raw_excerpt": t.get("raw_excerpt", ""),
                "scraped_at": scraped_at,
                "operator_website": website,
                "operator_region": region,
                "operator_owner": owner,
                "operator_fetch_status": fetch_status,
            })
    return rows


def build_bundles_csv(operators: list[dict]) -> list[dict]:
    """One row per bundle."""
    rows = []
    for op in operators:
        for b in op.get("bundles", []) or []:
            rows.append({
                "operator_nr": op.get("nr"),
                "operator_name": op.get("operator_name", ""),
                "bundle_name": b.get("bundle_name", ""),
                "components": "; ".join(b.get("components", []) or []),
                "price_raw": b.get("price_raw", ""),
                "monthly_price_eur": b.get("monthly_price_eur"),
                "includes_tv": b.get("includes_tv", ""),
                "includes_mobile": b.get("includes_mobile", ""),
                "includes_calls": b.get("includes_calls", ""),
                "binding_months": b.get("binding_months"),
                "promo_eur": b.get("promo_eur"),
                "promo_months": b.get("promo_months"),
                "technology": b.get("technology", ""),
                "source_url": b.get("source_url", ""),
                "raw_excerpt": b.get("raw_excerpt", ""),
                "scraped_at": op.get("scraped_at", ""),
            })
    return rows


def build_overview(operators: list[dict], tariffs: list[dict], ref: dict[int, dict]) -> list[dict]:
    """One row per operator with aggregate stats + collected source URLs.
    Tier/MSI/tech from operators.tsv reference (authoritative).

    Multiple scraped records for same nr (web + PDF) are merged: prefer the
    record with most tariffs, but union source URLs from all.
    """
    tariffs_by_nr: dict[int, list[dict]] = {}
    for t in tariffs:
        tariffs_by_nr.setdefault(t["operator_nr"], []).append(t)

    # Group input scrape records by nr; pick canonical per nr
    by_nr: dict[int, list[dict]] = {}
    for op in operators:
        nr = op.get("nr")
        if nr is None:
            continue
        by_nr.setdefault(nr, []).append(op)

    canonical = []
    for nr, records in by_nr.items():
        # Prefer record whose nr has the most tariffs in tariffs_by_nr,
        # or with the best fetch_status.
        records.sort(key=lambda o: (
            0 if o.get("fetch_status") == "ok" else
            1 if o.get("fetch_status") == "pdf_extracted" else
            2 if o.get("fetch_status") == "partial" else 3,
            -len(o.get("tariffs", []) or []),
        ))
        canonical.append(records[0])

    rows = []
    for op in canonical:
        nr = op.get("nr")
        ts = tariffs_by_nr.get(nr, [])
        r = ref.get(int(nr)) if nr else None
        # price stats (ignore None)
        prices = [t["monthly_price_eur"] for t in ts
                  if isinstance(t["monthly_price_eur"], (int, float))]
        speeds = [t["speed_down_mbps"] for t in ts
                  if isinstance(t["speed_down_mbps"], (int, float))]
        urls = sorted({t["source_url"] for t in ts if t["source_url"]})

        rows.append({
            "nr": nr,
            "operator_name": op.get("operator_name", r["name_ref"] if r else ""),
            "tier": r["tier"] if r else op.get("tier", ""),
            "msi_coverage": r["msi_coverage"] if r else op.get("msi_coverage", ""),
            "technologie": r["technologie"] if r else "",
            "website_url": op.get("website_url", ""),
            "region": op.get("region", ""),
            "owner_group": op.get("owner_group", ""),
            "has_tv_service": op.get("has_tv_service", ""),
            "has_mobile_service": op.get("has_mobile_service", ""),
            "fetch_status": op.get("fetch_status", ""),
            "tariff_count": len(ts),
            "bundle_count": len(op.get("bundles", []) or []),
            "min_price_eur": min(prices) if prices else "",
            "max_price_eur": max(prices) if prices else "",
            "median_price_eur": (sorted(prices)[len(prices)//2] if prices else ""),
            "min_speed_mbps": min(speeds) if speeds else "",
            "max_speed_mbps": max(speeds) if speeds else "",
            "source_urls": " | ".join(urls),
            "scraped_at": op.get("scraped_at", ""),
            "notes": op.get("notes", ""),
        })
    return rows


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        print(f"  [warn] no rows for {path.name}")
        return
    fields = list(rows[0].keys())
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {len(rows):>5} rows -> {path.name}")


def main():
    operators = load_all_scrapes()
    print(f"Loaded {len(operators)} operator records from {len(list(SCRAPES.glob('batch_*.json')))} batch files")
    print()

    ref = load_operators_ref()
    tariffs = build_tariffs_csv(operators)
    bundles = build_bundles_csv(operators)
    overview = build_overview(operators, tariffs, ref)

    write_csv(BASE / "tariffs.csv", tariffs)
    write_csv(BASE / "bundles.csv", bundles)
    write_csv(BASE / "operators_overview.csv", overview)

    print()
    print("=== Coverage ===")
    with_web = sum(1 for o in operators if o.get("website_url"))
    with_tariffs = sum(1 for o in operators if o.get("tariffs"))
    no_website = sum(1 for o in operators if o.get("fetch_status") == "no_website")
    print(f"  Operators scraped:  {len(operators)}")
    print(f"  Found website:      {with_web}")
    print(f"  Extracted tariffs:  {with_tariffs}")
    print(f"  No website found:   {no_website}")
    print(f"  Total tariffs:      {len(tariffs)}")
    print(f"  Total bundles:      {len(bundles)}")


if __name__ == "__main__":
    main()
