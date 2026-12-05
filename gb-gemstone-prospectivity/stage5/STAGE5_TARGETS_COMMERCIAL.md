# Stage 5: Exploration zones, ranked targets and commercial assessment

**Status: EXECUTED.** Scoring, targets, zones, rankings, constraints and exports were all computed by the scripts in `stage5/scripts/`, run on 2026-12-05. Nothing has been field-verified. The licensing section summarises published rules and news reports with sources; it is **not legal advice**.

## 5.1 Method (transparent scoring)

### Units

- **Block grid.** All of Gilgit-Baltistan (68,849 km²) is divided into 3,067 blocks of 4.8 × 4.8 km (`gb_blocks_scored.gpkg`). 4.8 km is the scale of a GB exploration licence (10–60 km²).
- **Scores.** Each block gets a score for each of the seven gems.
- **Targets.** Neighbouring top blocks are merged into targets of up to 4 blocks (23–92 km²).
- **Exploration zones.** The 23 zones (district × lithotectonic domain) cover the whole territory.

### Target score

Target score (0–100) = 100 × Σ (weight × component). Each component runs from 0 to 1. Exact definitions are in `scoring_scheme.json`.

| Component | Weight | Source |
|---|---|---|
| G: Geology | 0.20 | Domain favourability plus suture (MKT/Shyok or MMT) proximity (Stage 4 evidence) |
| M: Model | 0.20 | 90th percentile of the Stage 4 prospectivity percentile in the block |
| O: Occurrence | 0.25 | Documented occurrence of **that gem**, by grade (A 1, B 0.9, C 0.7, D 0.35); decays as exp(−d/3 km) |
| S: Satellite | 0.10 | ASTER felsic (pegmatite), carbonate (ruby) or mafic (emerald) evidence; 0.5 (neutral) where there is no ASTER |
| L: Literature/district | 0.10 | Number of same-gem documented occurrences within 15 km ÷ 4 |
| C: Confidence | 0.10 | Stage 4 data-confidence index |
| T: Structure | 0.05 | Lineament density |

### Separate scores

- **Greenfield score:** the same formula without O and L, renormalised (÷ 0.65). Used only for blocks with **no** documented occurrence of the gem group within 15 km.
- **Access score:** 0.6 × road term + 0.4 × elevation term (`scoring_scheme.json`). Reported alongside the target score and **not added into it**.

### Design choices and their caveats

- **Weight on occurrences.** Occurrences carry 35% of the weight (O + L). This is deliberate. Stage 4 showed that the satellite layers alone do not reliably separate mineralised ground, so documented mineralisation is the strongest evidence available. As a result, the top-20 is dominated by **known districts (brownfield)**. A separate greenfield list (§5.4) shows what the models suggest away from known sites.
- **Double counting.** G and M overlap, because M already contains geology. Geology is therefore deliberately up-weighted relative to spectral evidence.
- **Pegmatite gems share inputs.** Aquamarine, tourmaline, topaz and morganite share G, S, T and M, so their rankings differ only through gem-specific occurrences (O, L).

## 5.2 Exploration zones (all of GB)

`gb_exploration_zones.csv` and the GPKG layer `exploration_zones` hold all 23 zones. Each row has:

- name, district, lat/lon, CRS and polygon
- leading gem model
- share of the zone in the model top decile
- number of occurrences and ranked targets
- rationale, satellite evidence, geological evidence, access, confidence and next stage

| Tier | Zones |
|---|---|
| **Tier 1, priority (8)** | Z01 Astore–Indian plate (NPHM); Z02 Astore–Ladakh arc; Z10 Gilgit–Indian plate (Haramosh/Khaltaro); Z12 Hunza–Karakoram; Z13 Hunza–Kohistan sliver; Z16 Nagar–Indian plate; Z18 Nagar–Kohistan; Z21 Shigar–Ladakh arc (Dassu/Stak) |
| **Tier 2, follow-up** | Diamer, Ghanche, Ghizer–Karakoram, Gilgit–Kohistan, Nagar–Karakoram, Shigar–Karakoram, Skardu (Indian plate and Ladakh arc) |
| **Tier 3, regional only** | Ghanche and Hunza Hindu Kush–Pamir margin, Ghizer–Kohistan, Kharmang–Ladakh arc |

Notes on the zoning:
- Zones Z13 (Hunza–Kohistan) and Z18 (Nagar–Kohistan) exist only because the global domain boundary places the MKT too far north. Geologically they belong with the Karakoram ruby belt and the Nanga Parbat–Haramosh pegmatite field.
- Tier 3 does **not** mean "no potential". It means low model scores and no documented occurrences in a dataset with known coverage gaps.

Map: `fig5_1_exploration_zones.png`.

## 5.3 Top-20 ranked targets

Targets of different gem models that share blocks are merged; the full list is in `gb_top20_targets.csv`, column `co_located`. Every target also carries its polygon, UTM centre, component scores, satellite and geological evidence, documented occurrences, access, constraints, confidence and next stage (CSV, XLSX, GPKG, KML/KMZ).

Coordinates are block-seed centres in WGS84 (EPSG:4326). Polygons are stored in EPSG:32643.

| # | ID | Gem (co-located) | Target | District | Lat | Lon | Score | Status | Conf. |
|---|---|---|---|---|---|---|---|---|---|
| 1 | GB-T001 | spinel, ruby (+ aquamarine) | Ahmadabad ruby deposit | Hunza | 36.2955 | 74.7385 | 83.6 | Brownfield | High |
| 2 | GB-T002 | ruby, spinel (+ aquamarine, Muchara Nala) | Gafinis | Hunza | 36.3385 | 74.6314 | 82.8 | Brownfield | Medium |
| 3 | GB-T003 | aquamarine, tourmaline, topaz (+ **emerald** GB-T005, 78.8) | Khaltaro / Sassi | Gilgit | 35.8628 | 74.7399 | 81.4 | Brownfield | High |
| 4 | GB-T004 | aquamarine, tourmaline, topaz, morganite | Shengus pegmatites | Astore | 35.7331 | 74.7934 | 80.5 | Brownfield | High |
| 5 | GB-T006 | aquamarine, morganite | Chumar Bakhoor mines | Nagar | 36.2089 | 74.6854 | 78.1 | Brownfield | Medium |
| 6 | GB-T007 | spinel, ruby | 3 km N of Attabad | Hunza | 36.3389 | 74.7918 | 75.5 | Brownfield | High |
| 7 | GB-T008 | aquamarine, topaz (+ emerald) | SW of Haramosh village | Astore | 35.8194 | 74.6869 | 75.4 | Brownfield | High |
| 8 | GB-T009 | aquamarine, topaz | E of Iskere (Haramosh) | Gilgit | 35.9062 | 74.8462 | 74.8 | Brownfield | Medium |
| 9 | GB-T011 | aquamarine | SW of Hamdar (Nagar) | Nagar | 36.1658 | 74.7923 | 70.2 | Brownfield | Medium |
| 10 | GB-T012 | ruby, spinel | 7 km N of Karimabad | Hunza | 36.3818 | 74.6312 | 69.7 | Brownfield | Medium |
| 11 | GB-T013 | aquamarine, tourmaline, morganite | Dassu pegmatites | Shigar | 35.7323 | 75.4835 | 69.4 | Brownfield | High |
| 12 | GB-T014 | ruby | Dorkhan (Askurdas) | Hunza | 36.2953 | 74.6316 | 69.2 | Brownfield | Medium |
| 13 | GB-T015 | topaz (+ ruby, 53.9) | Hushe | Ghanche | 35.4657 | 76.3812 | 69.1 | Brownfield | High |
| 14 | GB-T016 | aquamarine | Hispar | Nagar | 36.1660 | 74.9524 | 68.1 | Brownfield | High |
| 15 | GB-T017 | aquamarine (+ emerald) | NE of Burumdey | Gilgit | 35.7763 | 74.7933 | 67.7 | Brownfield | Medium |
| 16 | GB-T018 | topaz | Haiderabad (Braldu/Shigar) | Shigar | 35.7312 | 75.6958 | 67.0 | Brownfield | High |
| 17 | GB-T019 | aquamarine (+ emerald) | 7 km E of Hosi | Astore | 35.6897 | 74.7405 | 66.8 | Near-field | Medium |
| 18 | GB-T021 | aquamarine (+ emerald) | 2 km E of Khaltaro | Gilgit | 35.9061 | 74.7398 | 66.6 | Near-field | High |
| 19 | GB-T022 | aquamarine, morganite | NW of Chamachoo | Astore | 35.6899 | 74.8997 | 66.5 | Brownfield | High |
| 20 | GB-T024 | aquamarine | Doko | Shigar | 35.8190 | 75.4309 | 66.2 | Brownfield | Medium |

**How to read the list:**
- Ranks within about 3 points of each other are not meaningfully different. Stage 4 found weight sensitivity of about ±5 percentile ranks.
- The Shigar–Dassu–Braldu targets (#11, #16, #20) rank **despite** low pegmatite-model scores (Stage 4 §4.3), because their occurrence evidence is strong.
- "Brownfield" means artisanal workings are reported in the literature. It says nothing about the remaining potential or the current tenure.

Maps: `fig5_2_targets_regional.png` (all of GB) and `fig5_3_targets_central_detail.png` (the central cluster, where 17 of the top-20 lie).

## 5.4 Per-gem rankings and greenfield targets

`gb_per_gem_rankings.csv` (sheet `Per_gem_top10`) gives the top 10 for each gem. The top three:

| Gem | 1 | 2 | 3 |
|---|---|---|---|
| Aquamarine | Khaltaro/Sassi (81.4) | Shengus (80.5) | Chumar Bakhoor (78.1) |
| Tourmaline | Shengus (80.5) | Khaltaro/Sassi (79.9) | Chumar Bakhoor (73.1) |
| Topaz | Shengus (80.5) | Khaltaro/Sassi (76.5) | SW Haramosh (72.9) |
| Morganite* | Shengus (72.5) | Chumar Bakhoor (70.6) | Khaltaro/Sassi (66.4) |
| Ruby | Gafinis (82.8) | Ahmadabad (82.4) | N of Karimabad (69.7) |
| Spinel | Ahmadabad (83.6) | Gafinis (82.8) | N of Attabad (75.5) |
| Emerald** | Khaltaro (78.8) | SE of Dasso (66.5) | SW Haramosh (66.1) |

\* Some literature "morganite" from GB is pink apatite (Stage 2). The morganite ranking rests on only 7 records.
\** One known deposit only. Every emerald target beyond Khaltaro is a geological hypothesis.

**Greenfield targets:** 30 targets (`GB-G01`–`G30`) in blocks with no documented occurrence of that gem group within 15 km, ranked by greenfield score.

| ID | Model | Location | District | Lat, lon | GF score | Comment |
|---|---|---|---|---|---|---|
| G01-RS | ruby/spinel | 20 km N of Broq (Thalle–Braldu divide) | Shigar | 35.599, 76.066 | 92.5 | See ruby/spinel note below; 4,300 m; CKNP check |
| G02-RS | ruby/spinel | 10 km E of Tastay | Shigar | 35.686, 75.961 | 88.3 | Same belt; road at 0 km; 3,700 m |
| G04-EM | emerald | Diamroi | Diamer | 35.342, 74.319 | 87.9 | MMT mafic contact proxy; low elevation (2,150 m), road-side |
| G05-EM | emerald | SE of Hamaran (Bagrote) | Gilgit | 35.905, 74.527 | 87.9 | MMT/Kohistan margin; Danyore community hunting area |
| G06-EM | emerald | Telichi | Diamer | 35.560, 74.635 | 87.6 | Indus gorge, MMT zone |
| G07-RS | ruby/spinel | 14 km NW of Hushe | Ghanche | 35.511, 76.223 | 87.5 | 4,600 m, glaciated; CKNP check |
| G11-PG | pegmatite | 16 km N of Broq | Shigar | 35.555, 76.118 | 85.2 | 4,800 m |
| G19-PG | pegmatite | Kasurat | Diamer | 35.386, 74.424 | 84.0 | NPHM margin |

Notes on the greenfield targets:
- **Ruby/spinel greenfield targets** (G01, G02, G07 and others) extend the MKT marble belt to the south-east. The derived suture there is up to about 20 km off (Stage 2), so they **depend on geometry that is known to be uncertain**. They should be checked against Searle & Khan (1996) or GSP mapping before any spending.
- **Emerald greenfield targets** (G04–G06, G08, G10 and others) mark the Main Mantle Thrust mafic/ultramafic margin, where Khaltaro-type veining is geologically possible. This is a hypothesis from one deposit.

## 5.5 Commercial assessment

### Access

- **Roads.** Every top-20 target has an OpenStreetMap road or track within 2.7 km, and the access score is 92–100 for all of them.
- **Where the gems are.** Road access reaches the valley floor. The pegmatite pockets and marble horizons in these targets sit at **median block elevations of 2,200–4,200 m** on steep slopes (median slope 24–43°). Historical working has been by foot and porter, seasonally (roughly May–October).
- **Greenfield blocks** are often at 4,300–5,000 m and glaciated.
- **Conclusion.** Access does not differentiate the top-20. Elevation and slope set the logistics cost.

### Licensing framework (summary; full sources in the research notes)

| Item | Finding | Source |
|---|---|---|
| Governing rules | GB Mining Concession Rules 2016, amended 2019 and by S.R.O. 1232(I)/2024 (Gazette 15 Aug 2024) | minesandmineralsgb.gog.pk (downloads); Gazette of Pakistan |
| Moratorium | Mineral-title processing was frozen from 4 Mar 2021 and reopened through the online portal from 6 Jan 2025 | Daily Times, 28 Dec 2024 |
| Exploration licence (2024 amendment) | Precious/semi-precious metallic minerals: small up to 10 km²; medium up to 20 km² (Rs 30m plan); large up to 60 km² (Rs 90m plan); 3 years plus renewals | S.R.O. 1232(I)/2024 (OCR reading; verify against a certified copy) |
| Gemstone mining lease | 5 years, renewable for 2. Small up to 50 acres, medium up to 100 acres, large up to 200 acres. Fixed granting fee and annual royalty (e.g. Rs 50,000/50,000 for small semi-precious). A direct lease without a prior licence is allowed for gemstones | 2016 rules r.45(4); 2024 amendment |
| Gemstone Mining Permit (2024) | Formalises traditional "own mines": Rs 50,000; 5 + 3 years; at most 2 mines per person or group; **3% of the gemstone sale price paid to the local community** | 2024 amendment; portal.minesandmineralsgb.gog.pk/gemstone |
| Ownership | Gemstone leases go only to Pakistani nationals, and this cannot be relaxed. Outside firms need a joint venture with a GB firm or a GB director. Foreign firms must incorporate locally and obtain security clearance | 2016 rules r.185–186, r.203 |
| Community | 2016: community payment of twice the royalty. 2024: community certificate verified by the Deputy Commissioner, community royalty account, social-project funding, district dispute committees | 2016 r.201; 2024 amendment |
| Environment | IEE/EIA approval by GB-EPA required before operation. NOCs from GB-EPA, Forest and Wildlife within 30 days of approval, or the approval lapses | GB Environmental Protection Act 2014 s.16; 2024 amendment |
| Federal layer | National Minerals Harmonisation Framework / Mines & Minerals Act 2025 (SIFC). **Adoption by GB is unconfirmed**, and the GB Chief Minister called minerals a provincial subject (Oct 2026). National Gemstone Policy 2026–30 (ECC, May 2026) plans a National Gemstone Authority and a warranty and export-certification office | Express Tribune, 6 Feb 2025 and 25 Oct 2026; Profit, 20 Jul 2026 |

**Implications for an investor:**
1. A foreign investor cannot hold a gemstone lease directly. The realistic routes are:
   - a joint venture with a GB-resident title holder or community, or
   - an exploration-services or offtake role.
2. Most top-20 targets are **brownfield with traditional local miners**. Under the 2024 rules those "own mines" can be formalised as Gemstone Mining Permits held by locals. Community partnership is therefore a precondition, not an option. The July 2022 Karakoram Highway blockade over a lease awarded to an outside company (Nasirabad, Hunza, Dawn) shows the risk of ignoring this.
3. A licence-status check (portal and Directorate) is the **first** next step for every target. Overlap with existing titles is likely in the Hunza, Haramosh and Shigar districts. The officially reported granted area (Feb 2026) is 1,840.58 km² of exploration licences and 898.37 km² of mining leases.
4. Explosives are banned for gemstone mining, and licensing requires a security-agency report (Express Tribune, 31 May 2024).

### Protected areas (`gb_constraints.gpkg`)

**Source data.**
- Main source: WDPA, queried 2026-12-05.
- Added from OSM: Deosai, Qurumber and Lulusar-Dudipatsar national parks, which were not in the WDPA query.

**Legal effect.**
- The Northern Areas Wildlife Preservation Act 1975, s.7, prohibits removing "any stone or other natural object" inside national parks, with exceptions only in exceptional circumstances. Section 9 extends this to sanctuaries and reserves.
- I treat national parks as effectively closed to mining. That is an inference: no explicit mining ban was found.

**Coverage gap: Central Karakoram National Park (CKNP).**
- WDPA maps only 843 of its reported 10,558 km², so its true boundary is not available in open data.
- Targets in Hunza, Nagar, Shigar, Ghanche and Skardu are flagged **"VERIFY CKNP"**. This applies to top-20 ranks 1, 2, 5, 6, 9–14, 16 and 20 and to most Shigar/Ghanche greenfield targets.
- The upper Hushe, Braldu and Hispar targets are the most likely to fall inside the park.

**Other mapped areas.**
- No top-20 target overlaps a mapped protected area.
- Several Haramosh–Astore targets are near the Askore Nullah game reserve.
- Some emerald greenfield targets fall in the Danyore community-controlled hunting area (class C: community consent needed).

### Environmental and social factors

- **Natural hazards.** Glacial-lake outburst floods and rockfall in Hunza, Shimshal and Shigar; the 2010 Attabad landslide area lies next to target #6.
- **Water and land.** Downstream irrigation channels (kuhls). Communal pasture and customary ownership of mountain land.
- **Ecology.** Snow leopard and markhor habitat; trophy-hunting conservancies supply community income.
- **Safety.** Artisanal mine safety, with no explosives permitted.
- **Supply chain.** Formal gemstone exports are about USD 5–7m a year against an estimated informal trade of more than 95% (Profit, 2026; PID, 2025). Provenance documentation and the planned National Warranty Office are relevant to any ESG-screened offtake.
- **Political status.** GB's constitutional status is unsettled (Supreme Court, 2019), and there are border and Line of Control security belts. This affects title security and foreigners' access.

## 5.6 Deliverables

| File | Content |
|---|---|
| `gb_target_database.xlsx` | Sheets: README, Top20, Per_gem_top10, All_targets (94 ranked + 30 greenfield), Exploration_zones, Known_occurrences, Scoring_scheme |
| `gb_targets.csv`, `gb_top20_targets.csv`, `gb_per_gem_rankings.csv`, `gb_exploration_zones.csv` | Flat tables |
| `gb_targets.gpkg` | Layers `targets`, `top20`, `exploration_zones` (EPSG:32643) |
| `gb_targets.kml` / `.kmz` | Layers Top20, All ranked, Greenfield, Exploration zones (for Google Earth) |
| `gb_blocks_scored.gpkg` | All 3,067 scored blocks with every component, for re-weighting |
| `gb_constraints.gpkg` | Protected areas with constraint class |
| `scoring_scheme.json` | Exact scoring definitions |
| `fig5_1`–`fig5_3` | Zone map, regional target map, central detail map |

**Re-weighting.** An investor who disagrees with the weights can recompute every score from `gb_blocks_scored.gpkg` and `scoring_scheme.json` without re-running the remote sensing.

## 5.7 Limitations

1. **Not validated as predictions.** Scores mix documented occurrences with geology-based model scores that were themselves built with knowledge of the deposits.
2. **Resolution.** 4.8 km blocks with ±1–5 km occurrence positions mean a target polygon localises a valley or ridge, not a pegmatite or marble lens.
3. **Licensing and constraints.** Licence data come from rule texts (the 2024 amendment was read by OCR) and news. Current tenure over each target is unknown. The CKNP boundary is unknown.
4. **No tonnage, grade or value.** No resource or valuation is implied. Gem deposits of this type are nuggety, and their value is established only by bulk sampling and trial mining.
