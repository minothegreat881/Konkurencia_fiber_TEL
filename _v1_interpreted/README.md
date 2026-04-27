# Konkurenčná analýza fixného internetu SR — sumár

**Dátum:** 2026-04-23
**Výstup:** `competitor_profiles.csv` (213 riadkov: 208 operátorov z MSI zoznamu + 5 synth riadkov pre providerov z cenníka, ktorí nie sú v MSI)

## Pokrytie dát

| Vrstva | Počet | Status |
|---|---|---|
| Plne výskumovaný (web + JSON) | 35 | TIER 1–3 kompletný |
| TIER 4 s cenníkom + heuristic skóre | 58 | skóre odvodené z tech/MSI/trendu |
| Synth (O2, AIR-OPTIC, CityLAN, bluenet, gbelynet) | 5 | v cenníku, mimo MSI zoznamu |
| TIER 4 bez cenníka aj bez výskumu | 115 | `not_researched` — mikro-ISP |

## STRATEGICKÉ SIGNÁLY 2025–2026

### 1) DIGI Slovakia NIE JE konkurent

DIGI Slovakia (#2, MSI 693 914) je **100% dcérka Slovak Telekomu od 6.8.2013**. Pôvodný predpoklad o M7/Canal+/Vodafone akvizícii sa týka DIGI v Maďarsku a ČR, nie SR. DIGI je interná fighter-brand Telekomu v cenovo-citlivom segmente. **Nezarátavať do konkurenčných hrozieb.**

### 2) Konsolidácia alt-fix trhu: 2 mega-dealy v 2025-2026

- **O2 + UPC** (dec/2025): Liberty Global predal UPC Broadband Slovakia spoločnosti O2 Slovakia (e&/PPF) za 95 mil. €. Uzatvorenie H1/2026. Vznikne silný mobilno-fixný hráč (~600 000 HH v mestách).
- **4ka + Slovanet** (mar/2026): SWAN/4ka ohlásila akvizíciu Slovanetu; čaká na PMÚ. ~100 000 fixných zákazníkov Slovanetu prejde pod 4ka/SWAN.
- **Dôsledok:** alt-fix trh sa konsoliduje na 2 silných 4P konkurentov: **O2+UPC** a **SWAN/4ka+Slovanet**.

### 3) Konvergenčné hrozby (zoradené)

| Operátor | Tier | Hrozba | Cenový vzor |
|---|---|---|---|
| SWAN/4ka | 1 | **5/5** | vlastná sieť Internet S 7.28 € (vs Štart 13.21) |
| Orange | 1 | **5/5** | Orange Love 10% konvergenčná zľava |
| O2 + UPC (po fúzii) | 1 | 4→5/5 | nový UPC portfólio: 1 Gbit 19.90 € |
| Kinet (SSE Holding/EPH) | 3 | 4/5 | energetické zázemie, SSE klientska báza |
| DSI DATA (flexi.sk) | 2 | 2/5 | Gold bundle 29.50 € |
| ANTIK Telekom | 2 | 0/5 | **nemá mobil** — nemôže konvergovať |
| SATRO | 2 | 1/5 | kábelový, bez mobilu |

### 4) Najagresívnejšie ceny vs Telekom

**Entry tier (vs Štart 13.21 €):**
- PROGRES-T: 6.05 € (24M viazanosť, 20 Mbit)
- KOREX FIBER 15: 6.60 €
- Axalnet OPTI 20: 7.18 €
- **SWAN/4ka Internet S (vlastná sieť): 7.28 €** ← reálna systémová hrozba
- Detronics FiberLine Start: 7.90 €
- SATRO Basic: 8.90 € (−33% pod Štart)

**1 Gbit tier (vs Max 29.62 €):**
- Obecné siete: 16.00 €/1000 Mbit (!!) flat
- **ANTIK Standard 1 Gbit: 18.40 €** (−38%)
- Tlapnet SK Premium: 18.90 €/1G symetrické (−36%)
- CondorNet NUO 1000: 18.99 € (−36%)
- Powernet Optik 1000: 19.00 €
- Metronet DOMA1000: 22.00 €
- NEVERNET **2.5 Gbit Ultra: 49 €** (retail 2.5G pre Telekom ešte neexistuje)

### 5) Top regionálni hráči na cielenú obranu

| Región | Dominantný konkurent | MSI | Poznámka |
|---|---|---|---|
| Východ SR (KE, PO) | ANTIK Telekom | 102 k | XGS-PON 10 Gbit; bez mobilu |
| Severozápad (Orava, Kysuce) | DSI DATA + GIGAnet + OravaNet | 60-100 k | viac hráčov, zdieľané brandy Flexi |
| Turiec (Martin) | GAYA (NUO brand) | 35 k | dominantný v 15 obciach |
| Juhozápad (145 obcí) | KONFER net | 34 k | najširšie 4+3 portfólio cez Fiber Plus/Turbo |
| Banská Bystrica | Metronet | 28 k | symetrické 1 Gbit za 22 € |
| Zlaté Moravce/Nitra | NEVERNET | 28 k | 2.5G tech leadership |
| Bratislava (káblovka) | UPC/SATRO | 122+130 k | po O2+UPC fúzii mega-hrozba |
| BA + mestá | Orange FTTH | 182 k | rastie, 500k+ HH |

## Odporúčané reakcie pre Telekom

1. **Pripraviť scenár pre H2/2026 O2+UPC ofenzívu** — retenčná vlna v UPC mestách (BA, KE, NR, ZA, BB, PO, TN, TT) cez Magenta 1 konvergenciu ešte pred dokončením fúzie.
2. **Magenta 1 voči alt-fix bez mobilu** — ANTIK, SATRO, Slovanet (pre-fúzia), Kinet, Tlapnet, CondorNet nemajú mobilnú službu → konvergenčná zľava s mobilom je nereprodukovateľný benefit.
3. **Cenová parita vs Orange** — M1 Ideál 16.50 € vs Orange Stredný 16.40 € je takmer paritná; diferencia iba 0.10 €. Nedvíhať ďalej, diferencovať kvalitou Magio TV.
4. **Technologická obrana v Košiciach a Prešove** — ANTIK 10 Gbit za 18.40 € nemá ekvivalent v Magente. Pripraviť XGS-PON pilot s retenčnou cenou. Alternatívne: necenovo vyhrávať cez obsah Magio TV + exkluzívny šport.
5. **NEVERNET signál: 2.5G retail** — Telekom retail nemá 2.5G produkt. Pozrieť H2/2026 roadmapu.
6. **B2B vs B2C oddelenie** — BENESTRA je čisto B2B arm SWAN; pre retail sledovať iba 4ka.
7. **Cenové obranné body (1 Gbit)** — konkurenti majú 1 Gbit v pásme 16–22 €. Magio Max 29.62 € / Max M1 26.66 € je nad týmto pásmom. Zvážiť M1 Max diskontnú ramp alebo zavedenie nižšej 1G tarify.

## Limitácie

- **115 TIER 4 operátorov bez cenníka ani webu** v datasetoch → údaje prázdne. Väčšinou mikro-ISP (<20 000 MSI). Individuálny prieskum by vyžadoval telefonický kontakt.
- **O2 cenník** je v zdrojovom cenníku (Základný 17.43 / Pohodový 22.55 / Bezstarostný 27.68), ale O2 Slovakia nie je v 208-MSI zozname. O2 má vlastnú FTTH a partnerské siete — preveriť priamo, keďže po akvizícii UPC sa stáva najväčším alt-fix hráčom.
- **Potenciálne duplicitné mapovanie:** Flexi cenník sa mapuje na Flexicomm #18 aj DSI DATA #9 (zdieľaná značka flexi.sk). Obe pozície v CSV ukazujú rovnaké ceny.

## Súbory v tejto zložke

- `competitor_profiles.csv` — **hlavný výstup** (UTF-8 BOM, čiarka-oddelené, 213 riadkov × 35 stĺpcov)
- `operators.tsv` — zdrojový MSI zoznam 208 operátorov
- `pricing.tsv` — zdrojový cenník (~330 tarifných záznamov)
- `research_*.json` — research outputy od subagentov (14 súborov)
- `build_skeleton.py` — generátor CSV (rerun kedykoľvek po úprave research súborov)
- `analyze.py` — diagnostický stat skript
