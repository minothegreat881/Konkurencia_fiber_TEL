# Scrape schema V2 — tariff-level raw data

## Princíp
- **Jeden riadok = jedna tarifa** (nie jeden operátor)
- **Zachovaj raw text** (`price_raw`, `speed_raw`, `data_limit_raw`, `raw_excerpt`)
- **Parsované polia** sú derivácia, raw má prednosť pri rozhodovaní
- **Každá tarifa má `source_url`** — clickable odkaz na stránku s cenníkom

## Per-operátor JSON objekt

```json
{
  "nr": 1,
  "operator_name": "Slovanet, a. s.",
  "scraped_at": "2026-04-23T23:30:00Z",
  "fetch_status": "ok",
  "website_url": "https://www.slovanet.sk",
  "urls_tried": [
    {"url": "https://www.slovanet.sk", "purpose": "homepage", "status": "ok"},
    {"url": "https://www.slovanet.sk/cennik", "purpose": "pricelist", "status": "ok"}
  ],
  "region": "Celoslovensky, silnejší v menších mestách",
  "owner_group": "SNET GROUP, a.s.",
  "has_tv_service": true,
  "has_mobile_service": false,
  "notes": "Slovanet ohlásil akvizíciu 4ka (03/2026), čaká na PMÚ",
  "tariffs": [ ... ],
  "bundles": [ ... ]
}
```

### fetch_status hodnoty
- `ok` — stránka nájdená, tarify extrahované
- `partial` — stránka nájdená, ale nie všetky tarify sú jasné
- `no_pricing_page` — web existuje, ale nemá verejný cenník
- `no_website` — oficiálny web nenájdený
- `error` — timeout alebo server error

## Tarif object

```json
{
  "tariff_name": "Optik 400",
  "tariff_category": "internet",

  "price_raw": "19,48 € / mes.",
  "monthly_price_eur": 19.48,
  "price_notes": "s DPH, aktivačný poplatok 0 €",
  "vat_included": true,

  "speed_raw": "400 / 200 Mbps",
  "speed_down_mbps": 400,
  "speed_up_mbps": 200,

  "data_limit_raw": "neobmedzený",
  "data_limit_gb": null,
  "is_unlimited_data": true,

  "includes_tv": false,
  "includes_mobile": false,
  "includes_calls": false,
  "included_services": ["Router v cene", "neobmedzený objem dát"],

  "binding_months": 24,
  "promo_eur": 13.00,
  "promo_months": 12,
  "promo_notes": "Prvých 12 mesiacov 13 €, potom 19.48 €",

  "technology": "FTTH",

  "source_url": "https://www.slovanet.sk/cennik-internet",
  "source_type": "official_pricelist",
  "raw_excerpt": "Optik 400 / 400 Mbps download, 200 Mbps upload / 19,48 € / mes. / s 24M viazanosťou / neobmedzený objem dát"
}
```

### tariff_category hodnoty
- `internet` — iba internet
- `bundle` — internet + TV (alebo kombinácia služieb)
- `internet_tv_mobile` — 4P bundle
- `mobile` — mobilný paušál (ak operátor ponúka)
- `tv_only` — iba TV bez internetu

### Ak údaj chýba na webe
- `null` pre numerické polia
- `""` (empty string) alebo `"N/A"` pre textové polia
- `raw_excerpt` musí byť vždy vyplnené (ak je stránka vôbec dostupná)

## Bundle object (rovnaká štruktúra ako tariff, s pridanou `components` listou)

```json
{
  "bundle_name": "Internet + TV Štandard",
  "monthly_price_eur": 22.00,
  "components": ["Optik 400", "TV Štandard"],
  "includes_tv": true,
  "includes_mobile": false,
  "source_url": "...",
  "raw_excerpt": "..."
}
```

## Výstupný súbor

Každý agent zapíše jeden súbor: `scrapes/batch_{N}.json` — JSON pole objektov (jeden na operátora, vrátane tých bez webu).
