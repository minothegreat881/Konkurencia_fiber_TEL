# Konkurencia fixného internetu SR — competitive intelligence

Štruktúrovaný dataset cien a portfólia 208 fixných internetových operátorov na Slovensku, zozbieraný priamo z operátorských webov a oficiálnych PDF cenníkov. Postavené ako konkurenčná analýza pre Slovak Telekom (Magenta) — referenčné Telekom ceny v `operators.tsv` poznámke.

## Hlavné výstupy

| Súbor | Obsah | Riadkov | Veľkosť |
|---|---|---|---|
| **`tariffs.csv`** | 1 riadok = 1 tarifa, 32 stĺpcov, každá so `source_url` | **920** | 376 KB |
| `bundles.csv` | 1 riadok = 1 bundle (internet+TV, 4P) | **139** | 41 KB |
| `operators_overview.csv` | 208 operátorov + aggregáty + list source URLs | 208 | 83 KB |

## Pokrytie

| | Operátorov | % |
|---|---|---|
| Celkom v MSI zozname | 208 | 100 % |
| S nájdeným oficiálnym webom | 198 | 95 % |
| **S extrahovanou aspoň jednou tarifou** | **144** | **69 %** |

**Po Tier:**
- TIER 1: 5/5 (100 %)
- TIER 2: 3/4 (75 %) — BENESTRA fúziou už neexistuje samostatne
- TIER 3: 23/26 (88 %)
- TIER 4: 113/173 (65 %)

**vs. pôvodný interný cenník** (`pricing.tsv`, ~330 riadkov, 84 operátorov): `+60 operátorov`, `+590 taríf`.

## Princíp

Tariff-level dáta s **provenance** — každý riadok má:
- `source_url` (clickable URL stránky / PDF)
- `source_type` (`official_pricelist`, `official_pdf_pricelist`, `secondary`, …)
- `raw_excerpt` (doslovný citát 100–300 znakov)
- `scraped_at` (ISO timestamp)
- `price_raw` / `speed_raw` / `data_limit_raw` (text presne ako uvádza operátor) **+ parsed polia**

**Bez interpretačných buckety** (cheap/mid/top) — to je view nad raw dátami, robí sa ad-hoc.

## Pipeline

```
operators.tsv (208 ops)        pricing.tsv (interný cenník)
        |                              |
        v                              |
  scrapes/_batches.json                |
        |                              |
        v (9 paralelných agentov)      |
  scrapes/batch_*.json                 |
        |                              |
   find_pdfs.py                        |
        |                              |
   download_pdfs.py  -->  scrapes/pdfs/*.pdf
        |
   extract_pdf_text.py  -->  scrapes/pdf_text/*.txt
        |
   3 paralelní PDF parser agenti
        |
        v
  scrapes/pdf_batch_*.json
        |
        +------- merge_scrapes.py
                       |
                       v
              tariffs.csv  +  bundles.csv  +  operators_overview.csv
```

## Štruktúra repa

```
.
├── README.md                  # tento súbor
├── README_V2.md               # technické detaily V2 prístupu
├── SCHEMA.md                  # JSON schéma pre scrape agentov

├── operators.tsv              # zdroj: 208 MSI operátorov + tier
├── pricing.tsv                # zdroj: pôvodný interný cenník (84 operátorov)

├── tariffs.csv                # HLAVNÝ VÝSTUP: 920 taríf
├── bundles.csv                # 139 bundlov
├── operators_overview.csv     # 208 operátorov, aggregáty

├── build_skeleton.py          # V1 builder (interpreted CSV)
├── merge_scrapes.py           # V2 merge (web + PDF → tariffs.csv)
├── find_pdfs.py               # nájde PDF URL v scrape JSONoch
├── download_pdfs.py           # stiahne PDFs (requests + retry)
├── retry_failed_pdfs.py       # retry s lepšími headers
├── extract_pdf_text.py        # pdfplumber → text + tabuľky

├── scrapes/
│   ├── _batches.json          # rozdelenie 208 ops do 9 web-scrape batchov
│   ├── batch_1.json … batch_9.json    # web scrape výstupy
│   ├── pdfs/                  # stiahnuté PDF cenníky (26 súborov, ~10 MB)
│   ├── pdf_text/              # pdfplumber-extracted text (26 .txt súborov)
│   ├── pdf_download_log.json  # download metadata
│   ├── pdf_text_summary.json  # extraction stats
│   └── pdf_batch_A.json … _C.json     # PDF parser výstupy

└── _v1_interpreted/           # archív pôvodného interpreted CSV (V1)
    ├── competitor_profiles.csv
    ├── README.md
    └── research_*.json
```

## Strategické zistenia (vybrané)

### Konsolidácia 2025–2026
- **O2 + UPC** — Liberty Global predal UPC Slovakia → O2 (e&/PPF Telecom Group), 12/2025, 95 mil. €. Close H1/2026.
- **4ka/SWAN + Slovanet** — akvizícia ohlásená 03/2026, čaká PMÚ.
- **Po fúziach:** alt-fix trh = 2 silní 4P konkurenti (O2+UPC, SWAN+Slovanet) + Telekom.

### DIGI Slovakia ≠ konkurent
DIGI je 100% dcéra Slovak Telekomu od 2013 (interná fighter-brand). MSI 693 914 v zozname nepočítať ako hrozbu.

### Konvergencia (mobil + fix)
| Operátor | Tier | Konvergencia | Vstupná cena |
|---|---|---|---|
| **SWAN/4ka** | 1 | ÁNO | Internet S vlastná sieť 7.28 € |
| **Orange** | 1 | ÁNO | Orange Love −10 % bundle |
| O2 + UPC (po fúzii) | 1 | po fúzii | UPC 1 Gbit 19.90 € |
| ANTIK | 2 | nie (chýba mobil) | 10 Gbit za 18.40 € |
| SATRO | 2 | nie | Basic 8.90 € (−33 % pod Telekom Štart) |

### Cenové výkriky
- **Obecné siete**: 16.00 €/1 Gbit flat
- **ANTIK**: 18.40 €/10 Gbit XGS-PON (najlacnejší 10G v SR)
- **NEVERNET**: 2.5 Gbit retail (Telekom nemá ekvivalent)
- **DIGI**: FUP 300 GB (raritné na SK), aktivačný poplatok 96 €
- **CondorNet**: pri 24M viazanosti −60 % cena (NUO 30: 8.99 € vs 19.99 €)

### Zdieľané brandy / dual-brand operátori
- Alternet skupina = Šacanet + Malaidanet + Moldavanet (zdieľaný cenník)
- DSI DATA + Flexicomm = brand `flexi.sk`
- GAYA (business) = NUO (konzumer)
- Nelson Services = XpresNet
- Obecné siete = OSTV (sesterské)

## Reprodukcia / refresh dát

```bash
# 1. Web scrape (9 paralelných agentov, vyžaduje LLM s WebFetch/WebSearch)
#    Výstup: scrapes/batch_*.json

# 2. PDF extraction
python find_pdfs.py             # nájde PDF URL v scrape JSONoch
python download_pdfs.py         # stiahne PDFs do scrapes/pdfs/
python extract_pdf_text.py      # pdfplumber → scrapes/pdf_text/*.txt

# 3. PDF parsing (3 paralelní agenti, čítajú pdf_text/, vracajú scrapes/pdf_batch_*.json)

# 4. Merge všetkého
python merge_scrapes.py         # → tariffs.csv, bundles.csv, operators_overview.csv
```

## Limitácie

- **64 operátorov bez taríf:** ~30 má cenník iba "na dopyt" (B2B), ~8 lokalitné konfigurátory, ~5 cenník v PNG/WebP, ~4 TeatrO skupina blokuje WAF (403), 11 bez webu.
- **Cenníky rôzneho veku:** niektoré PDFs sú z 2018–2022, väčšina z 2024–2025. Stĺpec `scraped_at` zachytáva čas extrakcie, nie čas vydania cenníka.
- **PDF parsing kvalita:** pdfplumber funguje dobre na textových PDFs s tabuľkami. Pri obrázkových PDF (scan) by bola potrebná OCR (pytesseract).
- **MAXNETWORK PDF** mal iba prázdnu hlavičku tabuľky → 0 taríf z PDF, web scrape doplnil.

## Odporúčané ďalšie kroky

1. **OCR round** pre 5 operátorov s cenníkom v obrázku (LEKOS atď.)
2. **Konfigurátor scrape** pre 8 operátorov s ceny per obec (Wisper, Turbonet …) so zoznamom strategických PSČ
3. **Mesačný refresh** — `merge_scrapes.py` je idempotentný, dá sa cron-ovať
4. **Comparison runs** — uložiť `tariffs.csv` so suffixom `_YYYY-MM-DD` a porovnávať delta (čo zlacnelo, pribudlo, zaniklo)

## Licencia / použitie dát

Verejne dostupné cenníky operátorov, citované cez `source_url`. Dataset je interpretačná konkurenčná analýza — nie autorizovaná publikácia operátorov. Pre citáciu použiť `source_url` z `tariffs.csv`.
