"""
Build skeleton competitor_profiles.csv from operators.tsv + pricing.tsv.
Maps pricing provider names to operator numbers, parses speeds,
computes vs-Telekom diffs, outputs CSV (comma-separated).

Research fields (web_url, region, owner_group, has_tv, has_mobile,
has_convergence, bundle prices, scores, response, advantage) remain
empty and are filled later from research JSON files.
"""

import csv
import re
import json
from pathlib import Path

BASE = Path(__file__).parent

# Telekom reference prices (FEE_NEW, with VAT)
TELEKOM_START = 13.21
TELEKOM_IDEAL = 18.34
TELEKOM_EXTRA = 24.49
TELEKOM_MAX = 29.62

# Map pricing provider name -> operator number (from operators.tsv).
# A single provider can map to multiple operators (SATRO branches, Teatro chain, etc.).
# Unmapped providers (O2, AIR-OPTIC, CityLAN, bluenet, gbelynet, TKRnet) are written
# as separate synthetic rows at the end so no pricing data is lost.
PROVIDER_TO_OPERATOR = {
    "3omedia": [111],
    "4ka": [3],                 # SWAN Mobile (brand 4ka)
    "Airnet": [25],
    "AnTech": [79],
    "Antik": [8],
    "apocomp": [163],
    "axalnet": [196],
    "Belasanet": [109],
    "BST.Net": [102],
    "BW net": [57],
    "CadcaNet": [119],
    "Condornet": [26],
    "DaKra Zvolen": [65],
    "DataNetworks": [13],
    "Detronics": [42],
    "DIGI": [2],
    "dobrynet": [41],
    "EHS": [32],
    "ELKVANT": [180],
    "EMAX": [44],
    "e-net": [87],
    "esmiti": [49],
    "Fibris": [91],
    "Flexi": [18],
    "Gaya/NUO": [22],
    "GECOM": [37],
    "Gemernet": [97],
    "GigaNet": [15],
    "Gutanet": [125],
    "Charinet": [89],
    "Imafex": [84],
    "isper": [11],
    "itcity": [194],
    "Kates": [136],
    "Kinet": [14],
    "Konfernet": [23],
    "KOREX": [152, 162],        # KOREX networks + KOREX Cloud
    "LEKOS": [55],
    "LEVONET": [92],
    "Martico": [116],
    "MAXnetwork": [33],
    "METRONET": [29],
    "MINET": [24],
    "MM Networks": [174],
    "MS Profi": [93, 98],       # M.S.Profi OPTINET + FiberNet
    "netcon": [40],
    "Netspace": [50],
    "Obecne siete": [16],
    "OKNET": [175],
    "O-NET": [83],
    "Oranet": [10],
    "Orange": [4],
    "OravaNet": [60],
    "PEERS": [68],
    "Pegonet": [135],
    "Pnetcom": [77],
    "Powernet": [106],
    "PRESNET": [19],
    "PrimaTEL": [67],
    "Rainside": [73],
    "Rebit": [142],
    "Regiotel": [81, 82],       # Regiotel s.r.o + Regiotel Fiľakovo
    "REJK-NET": [134],
    "RUPKKI": [34],
    "SATRO": [5],
    "SATRO_Myjava": [5],
    "SATRO_Nitra": [5],
    "SATRO_Surany": [5],
    "SEVENET": [124],
    "SihotNET": [96],
    "Skylan": [108],
    "SkyNet Telecom": [90],
    "Slovanet": [1],
    "SURANY.NET": [48],
    "Teatro": [61, 145],        # DTNET Teatro + ZHNET Teatro
    "TKRnet": [99],
    "tlapnet": [17],
    "UnitelNet": [128],
    "UPC": [7],
    "UPC_od 02.2025": [7],
    "vnet": [199],
    "vychod.net": [191],
    "WaTel": [64],
    "Wisper": [30],
}

# Providers in pricing.tsv with no clear match in 208-operator list.
# Written as synthetic rows at the end of the CSV so pricing data is preserved.
UNMAPPED_PROVIDERS = {
    "O2": "O2 Slovakia, a.s.",
    "AIR-OPTIC": "AIR-OPTIC (brand)",
    "CityLAN": "CityLAN",
    "bluenet": "bluenet",
    "gbelynet": "gbelynet (Gbely)",
}


def parse_speed(rateplan: str) -> int | None:
    """Extract download speed in Mbps from rateplan name. Return None if unclear."""
    rp = rateplan.lower()

    # Explicit Gbit/1G/2G/10G/Gbit patterns
    if re.search(r"\b10\s*gbit\b|\b10g\b", rp):
        return 10000
    if re.search(r"\b2\s*gbit\b|\b2\.5\s*g\b|\b2g\b", rp):
        return 2000 if "2g" in rp else 2500 if "2.5" in rp else 2000
    if re.search(r"\b1\s*gbit\b|\b1\s*g\b|\bgiga\b|\bgigabit\b|gpon giga", rp):
        if "mini" in rp or "lite" in rp:
            return None
        return 1000

    # Speed in /X/YM or 1000/400 format (take download = first number)
    m = re.search(r"(\d{2,4})\s*/\s*\d+", rateplan)
    if m:
        return int(m.group(1))

    # Plain number in rateplan (e.g. "Optik 300", "FIBER 120", "DOMA600")
    # Extract all 2-4 digit numbers, take the one most likely to be speed (usually the last / largest)
    nums = re.findall(r"(\d{2,4})", rateplan)
    if nums:
        # Filter out TV channel counts, years; prefer numbers 10-2500
        candidates = [int(n) for n in nums if 10 <= int(n) <= 2500]
        if candidates:
            return max(candidates)

    return None


def classify_tariff_tier(rateplan: str, speed: int | None) -> str:
    """Classify tariff as 'cheap' (entry), 'mid', or 'top' based on name and speed hints."""
    rp = rateplan.lower()
    # Name hints
    if any(w in rp for w in ["mini", "start", "zakladn", "základn", "základ", "lite", "s ", " s", "senior", "junior", "basic", "ztp", "dochodca"]):
        return "cheap"
    if any(w in rp for w in ["xxl", "maxi+", "premium+", "giga", "gigabit", "1g", "2g", "10g", "exkl", "plus premium", "gamer", "profesional", "game", "power", "naplno", "extra", "4xl"]):
        return "top"
    # Speed-based fallback
    if speed is not None:
        if speed <= 100:
            return "cheap"
        if speed >= 600:
            return "top"
    return "mid"


def load_operators() -> list[dict]:
    ops = []
    with open(BASE / "operators.tsv", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            ops.append({
                "nr": int(row["nr"]),
                "operator": row["operator"],
                "msi_coverage": int(row["msi_coverage"]),
                "technologie": row["technologie"],
                "tier": row["tier"],
            })
    return ops


def load_pricing() -> list[dict]:
    prices = []
    with open(BASE / "pricing.tsv", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            fee_new = row["fee_new"].strip()
            if not fee_new:
                continue  # skip canceled plans without new price
            try:
                fee = float(fee_new)
            except ValueError:
                continue
            prices.append({
                "provider": row["provider"],
                "rateplan": row["rateplan"],
                "fee_new": fee,
                "status": row["status"],
            })
    return prices


def extract_operator_pricing(operator_nr: int, pricing: list[dict]) -> dict:
    """Gather pricing for all providers mapped to this operator. Return entry/mid/top picks."""
    matching = []
    for prov, ops in PROVIDER_TO_OPERATOR.items():
        if operator_nr in ops:
            for p in pricing:
                if p["provider"] == prov:
                    speed = parse_speed(p["rateplan"])
                    matching.append({**p, "speed_mbps": speed})

    if not matching:
        return {
            "cheapest_speed": "", "cheapest_price": "",
            "mid_speed": "", "mid_price": "",
            "top_speed": "", "top_price": "",
            "tariff_count": 0,
            "avg_price": "",
            "price_trend": "",
            "price_trend_pct": "",
        }

    # Classify and pick
    cheap, mid, top = [], [], []
    for m in matching:
        tier = classify_tariff_tier(m["rateplan"], m["speed_mbps"])
        if tier == "cheap":
            cheap.append(m)
        elif tier == "top":
            top.append(m)
        else:
            mid.append(m)

    # Fallback if any bucket empty: use sort by price
    sorted_by_price = sorted(matching, key=lambda x: x["fee_new"])
    if not cheap:
        cheap = [sorted_by_price[0]]
    if not top:
        top = [sorted_by_price[-1]]
    if not mid:
        mid_idx = len(sorted_by_price) // 2
        mid = [sorted_by_price[mid_idx]]

    # Pick cheapest from cheap, most expensive from top, median from mid
    cheapest = min(cheap, key=lambda x: x["fee_new"])
    topmost = max(top, key=lambda x: x["fee_new"])
    midmost = sorted(mid, key=lambda x: x["fee_new"])[len(mid) // 2]

    # Price trend: majority status
    statuses = [m["status"] for m in matching]
    trend = "BEZ ZMENY"
    if any("ZLACNENIE" in s for s in statuses):
        trend = "ZLACNENIE"
    elif any("ZDRAZENIE" in s for s in statuses):
        trend = "ZDRAZENIE"
    elif any("NOVY" in s for s in statuses):
        trend = "NOVY PORTFOL"
    elif any("DPH" in s for s in statuses):
        trend = "LEN DPH"

    avg_price = round(sum(m["fee_new"] for m in matching) / len(matching), 2)

    return {
        "cheapest_speed": cheapest["speed_mbps"] if cheapest["speed_mbps"] else "",
        "cheapest_price": cheapest["fee_new"],
        "mid_speed": midmost["speed_mbps"] if midmost["speed_mbps"] else "",
        "mid_price": midmost["fee_new"],
        "top_speed": topmost["speed_mbps"] if topmost["speed_mbps"] else "",
        "top_price": topmost["fee_new"],
        "tariff_count": len(matching),
        "avg_price": avg_price,
        "price_trend": trend,
        "price_trend_pct": "",  # computed per-row below
    }


def compute_vs_telekom(price: float | str, ref: float) -> str:
    if price == "" or price is None:
        return ""
    try:
        return round(float(price) - ref, 2)
    except (ValueError, TypeError):
        return ""


def _apply_tier4_heuristic(row: dict, op: dict, p: dict) -> None:
    """Apply heuristic default scores for TIER 4 operators with pricing but no research."""
    try:
        cheap = float(row["cheapest_price_eur"]) if row["cheapest_price_eur"] != "" else None
        top = float(row["top_price_eur"]) if row["top_price_eur"] != "" else None
    except (ValueError, TypeError):
        cheap = top = None

    # Price aggression: cheaper than Telekom Štart at entry => more aggressive
    if cheap is not None:
        diff = cheap - TELEKOM_START
        if diff <= -4:
            aggr = 5
        elif diff <= -2:
            aggr = 4
        elif diff <= 0:
            aggr = 3
        elif diff <= 2:
            aggr = 2
        else:
            aggr = 1
    else:
        aggr = 3

    # Product quality: OPTIC + gig speed => high; METALIC only => low
    tech = op["technologie"]
    if "OPTIC" not in tech:
        quality = 2
    else:
        try:
            top_speed = int(row["top_speed_mbps"]) if row["top_speed_mbps"] != "" else 0
        except (ValueError, TypeError):
            top_speed = 0
        if top_speed >= 1000:
            quality = 4
        elif top_speed >= 300:
            quality = 3
        else:
            quality = 3

    # Convergence threat: TIER 4 almost never has mobile
    convergence = 1

    # Regional strength: MSI coverage bucket
    try:
        msi = int(op["msi_coverage"]) if op["msi_coverage"] != "" else 0
    except (ValueError, TypeError):
        msi = 0
    if msi >= 20000:
        regional = 3
    elif msi >= 5000:
        regional = 2
    elif msi >= 1:
        regional = 1
    else:
        regional = 2  # synth / unknown MSI — neutral

    # Price stability: majority BEZ ZMENY => high, ZDRAZENIE => low
    trend = p["price_trend"]
    if trend == "BEZ ZMENY":
        stability = 5
    elif trend == "LEN DPH":
        stability = 4
    elif trend == "ZLACNENIE":
        stability = 4
    elif trend == "ZDRAZENIE":
        stability = 2
    elif trend == "NOVY PORTFOL":
        stability = 3
    else:
        stability = 3

    row["score_price_aggression"] = aggr
    row["score_product_quality"] = quality
    row["score_convergence_threat"] = convergence
    row["score_regional_strength"] = regional
    row["score_price_stability"] = stability
    row["research_status"] = "pricing_only_heuristic_scored"
    if not row["notes"]:
        row["notes"] = "TIER 4: skóre odvodené heuristicky z cenníka (technológia/MSI/trend)"


# ---- Research data merge ----
def load_research() -> dict[int, dict]:
    """Load any research_*.json files and merge them keyed by operator nr."""
    merged: dict[int, dict] = {}
    for f in BASE.glob("research_*.json"):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"  [warn] failed to parse {f.name}: {e}")
            continue
        if not isinstance(data, list):
            continue
        for item in data:
            nr = item.get("nr")
            if nr is None:
                continue
            merged[int(nr)] = item
    return merged


# ---- Build CSV ----
def build():
    operators = load_operators()
    pricing = load_pricing()
    research = load_research()

    columns = [
        "operator_name", "tier", "msi_coverage", "technologie",
        "web_url", "region", "owner_group",
        "has_fiber", "has_tv", "has_mobile", "has_convergence",
        "cheapest_speed_mbps", "cheapest_price_eur",
        "mid_speed_mbps", "mid_price_eur",
        "top_speed_mbps", "top_price_eur",
        "bundle_internet_tv_price", "bundle_all_price",
        "convergence_discount_eur",
        "vs_telekom_start_diff_eur", "vs_telekom_ideal_diff_eur", "vs_telekom_max_diff_eur",
        "price_trend", "price_trend_pct",
        "score_price_aggression", "score_product_quality",
        "score_convergence_threat", "score_regional_strength", "score_price_stability",
        "recommended_telekom_response", "competitive_advantage", "notes",
        "tariff_count", "avg_price_eur", "research_status",
    ]

    rows = []
    for op in operators:
        p = extract_operator_pricing(op["nr"], pricing)
        r = research.get(op["nr"], {})

        has_fiber = "yes" if "OPTIC" in op["technologie"] else "no"
        if "has_fiber" in r and r["has_fiber"]:
            has_fiber = r["has_fiber"]

        # Research-provided prices OVERRIDE skeleton prices if present (handles
        # operators not in pricing.tsv that the agent found on the web).
        def pick(price_key, speed_key, skel_price, skel_speed):
            rp = r.get(price_key)
            rs = r.get(speed_key)
            if rp not in (None, ""):
                return rp, (rs if rs not in (None, "") else "")
            return skel_price, skel_speed

        cheap_p, cheap_s = pick("cheapest_price_eur", "cheapest_speed_mbps",
                                 p["cheapest_price"], p["cheapest_speed"])
        mid_p, mid_s = pick("mid_price_eur", "mid_speed_mbps",
                             p["mid_price"], p["mid_speed"])
        top_p, top_s = pick("top_price_eur", "top_speed_mbps",
                             p["top_price"], p["top_speed"])

        row = {
            "operator_name": op["operator"],
            "tier": op["tier"],
            "msi_coverage": op["msi_coverage"],
            "technologie": op["technologie"],
            "web_url": r.get("web_url", ""),
            "region": r.get("region", ""),
            "owner_group": r.get("owner_group", ""),
            "has_fiber": has_fiber,
            "has_tv": r.get("has_tv", ""),
            "has_mobile": r.get("has_mobile", ""),
            "has_convergence": r.get("has_convergence", ""),
            "cheapest_speed_mbps": cheap_s,
            "cheapest_price_eur": cheap_p,
            "mid_speed_mbps": mid_s,
            "mid_price_eur": mid_p,
            "top_speed_mbps": top_s,
            "top_price_eur": top_p,
            "bundle_internet_tv_price": r.get("bundle_internet_tv_price", ""),
            "bundle_all_price": r.get("bundle_all_price", ""),
            "convergence_discount_eur": r.get("convergence_discount_eur", ""),
            "vs_telekom_start_diff_eur": compute_vs_telekom(cheap_p, TELEKOM_START),
            "vs_telekom_ideal_diff_eur": compute_vs_telekom(mid_p, TELEKOM_IDEAL),
            "vs_telekom_max_diff_eur": compute_vs_telekom(top_p, TELEKOM_MAX),
            "price_trend": p["price_trend"],
            "price_trend_pct": "",
            "score_price_aggression": r.get("score_price_aggression", ""),
            "score_product_quality": r.get("score_product_quality", ""),
            "score_convergence_threat": r.get("score_convergence_threat", ""),
            "score_regional_strength": r.get("score_regional_strength", ""),
            "score_price_stability": r.get("score_price_stability", ""),
            "recommended_telekom_response": r.get("recommended_telekom_response", ""),
            "competitive_advantage": r.get("competitive_advantage", ""),
            "notes": r.get("notes", ""),
            "tariff_count": p["tariff_count"],
            "avg_price_eur": p["avg_price"],
            "research_status": r.get("research_status", "pricing_only" if p["tariff_count"] else "not_researched"),
        }
        # TIER 4 heuristic fill: no explicit research, but pricing data exists.
        # Auto-assign defaults so the column is useful at a glance.
        if op["tier"] == "TIER 4" and row["score_price_aggression"] == "" and p["tariff_count"]:
            _apply_tier4_heuristic(row, op, p)
        rows.append(row)

    # Apply heuristic to synth rows too (op dict passed in later loop)

    # Synthetic rows for unmapped providers that have pricing data
    next_nr = 209
    for prov, display in UNMAPPED_PROVIDERS.items():
        p_rows = [pr for pr in pricing if pr["provider"] == prov]
        if not p_rows:
            continue
        # Synthesize a fake operator number to reuse the pricing extractor
        PROVIDER_TO_OPERATOR[prov] = [next_nr]
        synth = {
            "nr": next_nr,
            "operator": display,
            "msi_coverage": "",
            "technologie": "OPTIC",
            "tier": "N/A (no MSI)",
        }
        p = extract_operator_pricing(next_nr, pricing)
        r = research.get(next_nr, {})
        row = {
            "operator_name": synth["operator"],
            "tier": synth["tier"],
            "msi_coverage": synth["msi_coverage"],
            "technologie": synth["technologie"],
            "web_url": r.get("web_url", ""),
            "region": r.get("region", ""),
            "owner_group": r.get("owner_group", ""),
            "has_fiber": "yes",
            "has_tv": r.get("has_tv", ""),
            "has_mobile": r.get("has_mobile", ""),
            "has_convergence": r.get("has_convergence", ""),
            "cheapest_speed_mbps": p["cheapest_speed"],
            "cheapest_price_eur": p["cheapest_price"],
            "mid_speed_mbps": p["mid_speed"],
            "mid_price_eur": p["mid_price"],
            "top_speed_mbps": p["top_speed"],
            "top_price_eur": p["top_price"],
            "bundle_internet_tv_price": r.get("bundle_internet_tv_price", ""),
            "bundle_all_price": r.get("bundle_all_price", ""),
            "convergence_discount_eur": r.get("convergence_discount_eur", ""),
            "vs_telekom_start_diff_eur": compute_vs_telekom(p["cheapest_price"], TELEKOM_START),
            "vs_telekom_ideal_diff_eur": compute_vs_telekom(p["mid_price"], TELEKOM_IDEAL),
            "vs_telekom_max_diff_eur": compute_vs_telekom(p["top_price"], TELEKOM_MAX),
            "price_trend": p["price_trend"],
            "price_trend_pct": "",
            "score_price_aggression": r.get("score_price_aggression", ""),
            "score_product_quality": r.get("score_product_quality", ""),
            "score_convergence_threat": r.get("score_convergence_threat", ""),
            "score_regional_strength": r.get("score_regional_strength", ""),
            "score_price_stability": r.get("score_price_stability", ""),
            "recommended_telekom_response": r.get("recommended_telekom_response", ""),
            "competitive_advantage": r.get("competitive_advantage", ""),
            "notes": r.get("notes", "NOT IN 208-LIST: synth row to preserve pricing"),
            "tariff_count": p["tariff_count"],
            "avg_price_eur": p["avg_price"],
            "research_status": r.get("research_status", "pricing_only"),
        }
        if row["score_price_aggression"] == "" and p["tariff_count"]:
            _apply_tier4_heuristic(row, synth, p)
            row["research_status"] = "pricing_only_heuristic_scored (synth)"
        rows.append(row)
        next_nr += 1

    # Write CSV
    out_path = BASE / "competitor_profiles.csv"
    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    # Coverage report
    with_pricing = sum(1 for r in rows if r["tariff_count"])
    with_research = sum(1 for r in rows if r["research_status"] not in ("pricing_only", "not_researched"))
    print(f"Total rows:          {len(rows)}")
    print(f"With pricing:        {with_pricing} / {len(operators)} operators ({100*with_pricing/len(operators):.1f}%)")
    print(f"With research data:  {with_research}")
    print(f"Synth rows added:    {len(rows) - len(operators)}")
    print(f"Output:              {out_path}")


if __name__ == "__main__":
    build()
