"""Generate competitive intelligence summary from competitor_profiles.csv."""
import csv

with open("competitor_profiles.csv", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))


def num(x):
    try:
        return float(x)
    except (ValueError, TypeError):
        return None


def fmt(x, w=6):
    if x is None:
        return " " * (w - 1) + "?"
    if isinstance(x, float):
        return f"{x:>{w}.2f}"
    return f"{x:>{w}}"


print("=== NAJVAČŠIE HROZBY (konvergencia=yes, zoradené podľa skóre) ===")
threats = [r for r in rows if r["has_convergence"] == "yes"]
def sc(r, k):
    try: return int(r[k] or 0)
    except: return 0
threats.sort(key=lambda r: (sc(r, "score_convergence_threat"), sc(r, "score_price_aggression")), reverse=True)
for r in threats[:12]:
    p = num(r["mid_price_eur"])
    diff = num(r["vs_telekom_ideal_diff_eur"])
    print(f"  {r['operator_name'][:38]:38}  {r['tier'][:6]:6}  mid={fmt(p)}  vsIDL={fmt(diff,7)}  agr={r['score_price_aggression']} thr={r['score_convergence_threat']}")

print()
print("=== NAJAGRESÍVNEJŠIE ENTRY CENY (vs Telekom Štart 13.21€) ===")
cheap = [(r, num(r["cheapest_price_eur"]), num(r["vs_telekom_start_diff_eur"])) for r in rows]
cheap = [x for x in cheap if x[1] is not None]
cheap.sort(key=lambda x: x[2] if x[2] is not None else 0)
for r, p, d in cheap[:15]:
    print(f"  {r['operator_name'][:38]:38}  {r['tier'][:6]:6}  entry={fmt(p)}  vsSTART={fmt(d,7)}")

print()
print("=== NAJLACNEJŠÍ 1G+ (vs Telekom Max 29.62€) ===")
top = [(r, num(r["top_price_eur"]), num(r["top_speed_mbps"]), num(r["vs_telekom_max_diff_eur"])) for r in rows]
top = [x for x in top if x[1] is not None and x[2] is not None and x[2] >= 1000]
top.sort(key=lambda x: x[1])
for r, p, s, d in top[:15]:
    print(f"  {r['operator_name'][:38]:38}  {r['tier'][:6]:6}  top={fmt(p)}/{int(s):>5}Mbps  vsMAX={fmt(d,7)}")

print()
print("=== KONVERGENCIA PREHĽAD ===")
conv_yes = sum(1 for r in rows if r["has_convergence"] == "yes")
conv_no = sum(1 for r in rows if r["has_convergence"] == "no")
conv_unk = len(rows) - conv_yes - conv_no
print(f"  má konvergenciu (yes):  {conv_yes}")
print(f"  bez konvergencie (no):  {conv_no}")
print(f"  neznáme / heuristic:    {conv_unk}")

print()
print("=== RESEARCH STATUS BREAKDOWN ===")
from collections import Counter
c = Counter(r["research_status"] for r in rows)
for k, v in c.most_common():
    print(f"  {k}: {v}")

print()
print("=== KRITICKÉ M&A / KONSOLIDÁCIA (z notes) ===")
for r in rows:
    note = r.get("notes", "")
    if note and any(k in note.lower() for k in ["akvizi", "fúzia", "fuz", "konsoli", "predan", "swan", "o2", "dcér", "ppf", "liberty"]):
        print(f"  {r['operator_name'][:40]:40} [{r['tier'][:6]:6}]: {note[:120]}")
