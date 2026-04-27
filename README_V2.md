# Konkurenčná analýza fixného internetu SR — V2 (scrape-first)

**Princíp:** zber surových dát z operátorských webov, **zachovanie zdroja (URL + timestamp)**, žiadna interpretácia na úrovni datasetu. Rozhodnutia (cheap/mid/top, skórovanie) sa robia až nad dátami.

## Výstupné súbory

| Súbor | Obsah | Riadkov |
|---|---|---|
| `operators_overview.csv` | 1 riadok = 1 operátor, aggregáty + list source URLs | 208 |
| `tariffs.csv` | **1 riadok = 1 tarifa** so source_url | 685 |
| `bundles.csv` | 1 riadok = 1 bundle (internet+TV, 4P) | 65 |

## Pokrytie

| Vrstva | Počet | Status |
|---|---|---|
| Operátori scrapnutí | 208/208 | 100 % |
| Nájdený oficiálny web | 198/208 | 95 % |
| Extrahované tarify | 137/208 | 66 % |

**Breakdown podľa `fetch_status`:**

| Status | Počet | Význam |
|---|---|---|
| `ok` | 90 | Web + kompletný cenník extrahovaný |
| `partial` | 56 | Web nájdený, ale cenník neúplný (SSL chyba, PDF binary, akvizícia) |
| `no_pricing_page` | 48 | Web existuje, ale verejný cenník chýba (často B2B alebo "kontaktujte nás") |
| `no_website` | 11 | Oficiálny web nenájdený (zaniknutí alebo absorbovaní operátori) |
| `error` | 3 | Technická chyba pri fetch |

**Pokrytie po Tier:**

| Tier | Total | Web | S tarifami | Taríf spolu |
|---|---|---|---|---|
| TIER 1 | 5 | 100 % | 100 % | 23 |
| TIER 2 | 4 | 100 % | 75 % | 19 |
| TIER 3 | 26 | 100 % | 81 % | 168 |
| TIER 4 | 173 | 94 % | 62 % | 475 |

## Schéma tariffs.csv (32 stĺpcov)

Key stĺpce:
- **Identifikácia:** `operator_nr`, `operator_name`, `tariff_name`, `tariff_category`
- **Cena (raw + parsed):** `price_raw` (text z webu), `monthly_price_eur`, `price_notes`, `vat_included`
- **Rýchlosť (raw + parsed):** `speed_raw`, `speed_down_mbps`, `speed_up_mbps`
- **Objem dát:** `data_limit_raw` (text), `data_limit_gb`, `is_unlimited_data`
- **Features:** `includes_tv`, `includes_mobile`, `includes_calls`, `included_services`
- **Zmluva:** `binding_months`, `promo_eur`, `promo_months`, `promo_notes`
- **Technológia:** `technology` (FTTH/FTTB/xDSL/káblovka/FWA)
- **Provenance:** **`source_url`** (clickable URL na stránku odkiaľ pochádza), `source_type`, `raw_excerpt`, `scraped_at`
- **Operátor metadáta:** `operator_website`, `operator_region`, `operator_owner`, `operator_fetch_status`

## Čo bolo zachytené navyše oproti V1

- **Promo ceny oddelene od základnej ceny** — napr. NetPRO (NUO) 1 Gbit za 1.90 €/mes. prvých 6 mesiacov (promo_eur=1.90, promo_months=6), plná cena neuvedená
- **Rôzne viazanosti pre tú istú tarifu** — flexi.sk má 0/12/24 mesiacov ako samostatné tarify (každá s vlastnou cenou)
- **Regionálne varianty** — SATRO Šurany 6.90 € Basic vs main SATRO 8.90 € (oddelené tarify)
- **Data limit ako samostatné pole** — doteraz chýbalo
- **Mesto vs obec pricing** — Wisper, OSTV majú oddelené tarify
- **Raw excerpt** — každá tarifa má priamy citát z webu (~100-300 znakov)

## Kľúčové zistenia (anomálie a patterns)

### Konsolidácia / akvizície (zachytené v real-time)
- **Slovanet → 4ka/SWAN** (03/2026, čaká PMÚ)
- **UPC → O2** (dec/2025, close H1/2026, 95 mil. €)
- **BENESTRA → SWAN** (01/2019, neexistuje samostatne)
- **Carisma tv → Slovanet** (12/2020)
- **Flexicomm → Slovanet** (02/2021)
- **Alternet skupina** = Šacanet + Malaidanet + Moldavanet (zdieľaný cenník)
- **GAYA dual-brand** (business GAYA / konzumer NUO)
- **Nelson Services = XpresNet**, **Obecné siete = OSTV** (sesterské)

### Technologické výnimky
- **NEVERNET**: 2.5 Gbit retail (v SR unikátne, Telekom nemá ekvivalent)
- **ANTIK**: XGS-PON 10 Gbit za 18.40 € (najlacnejší 10G v SR)
- **GIGAnet**: 60 GHz wireless PRO varianty
- **ACS**: stále ADSL (8/1, 15/1, 20/1 Mbps) — technologický relikt
- **CityCom**: 60 GHz rádiový internet (new wave pre mikro-ISP)

### PDF vs HTML prekážky
- DIGI, Orange, 4ka majú cenníky v PDF (binary FlateDecode — nescrapovateľné priamo)
- V týchto prípadoch agent doplnil z 3rd-party článkov (TechArena, SmartArena) s explicitnou poznámkou

## Workflow pre ďalšie použitie

1. **Otvor `tariffs.csv` v Exceli** — filtruj podľa `operator_nr`, `tier`, `speed_down_mbps >= 1000`, `binding_months = 0`, atď.
2. **Source_url je clickable** — Ctrl+click v Exceli otvorí presne tú stránku, odkiaľ cena pochádza
3. **Pre ad-hoc analýzu** použi `merge_scrapes.py` (regeneruje všetky CSV zo `scrapes/batch_*.json`)
4. **Pre re-scrape** (povedzme o 3 mesiace): znovu spusti agenty so SCHEMA.md ako referenciou; porovnaj `monthly_price_eur` vs `promo_eur` v stabilnom tariff_name

## Súbory v projekte

```
competitor_analysis/
├── operators.tsv              # zdrojový MSI zoznam (autorita pre tier + MSI)
├── pricing.tsv                # zdrojový cenník z prompt (V1)
├── SCHEMA.md                  # schéma tariff-level JSON (contract pre agentov)
├── scrapes/
│   ├── _batches.json          # rozdelenie 208 operátorov do 9 batchov
│   └── batch_1.json .. batch_9.json   # surové scrape dáta
├── tariffs.csv                # HLAVNÝ VÝSTUP: 685 taríf
├── bundles.csv                # 65 bundlov
├── operators_overview.csv     # 208 operátorov + aggregáty
├── merge_scrapes.py           # rebuild CSVs from batch JSONs
├── _v1_interpreted/           # archív V1 (interpreted analysis)
│   └── competitor_profiles.csv, README.md, research_*.json
└── README_V2.md               # tento súbor
```

## Limitácie

- **11 operátorov bez webu** (mikro-ISP alebo absorbovaní): Carisma tv, niektoré dedinské siete
- **48 operátorov má web ale bez verejného cenníka** (B2B, call-to-quote model)
- **56 partial fetches** majú cenník ale agent nevedel extrahovať všetko (PDF binary, JS-rendered SPA, SSL expired)
- **Dáta platné k dátumu scrapu** — každá tarifa má `scraped_at` timestamp
- **3 rd-party zdroje** pre operátorov s PDF-only cenníkmi: fony.sk, smartarena.sk, techbyte.sk — označené v `source_url`
