# Gemstone Prospectivity of Gilgit-Baltistan, Pakistan
## Satellite-, geology- and model-based assessment for aquamarine, tourmaline, topaz, morganite, ruby, spinel and emerald

**Report date:** 5 December 2026
**Version:** 1.0
**Coverage:** all of Gilgit-Baltistan, 69,040 km², 10 districts (geoBoundaries 2019)
**Coordinate systems:** delivery in WGS84 (EPSG:4326); analysis in WGS84 / UTM zone 43N (EPSG:32643)
**Status:** desk study. Every analysis described here was executed on real public data. **Nothing has been verified in the field.**

> **Important notice.** This report identifies *geologically favourable ground*. It does not identify mineral resources or reserves. No statement here should be read as evidence that any target contains economic gemstone mineralisation. Commercial extraction should not be considered until the occurrence, quality, grade, continuity, recoverability and economics of mineralisation, and the legal rights to it, have been independently established. Administrative boundaries shown imply no position on territorial disputes.

---

## 1. Executive summary

**What was done.**
- **Imagery and terrain:**
  - 54 Sentinel-2 L2A scenes (2020–2025, snow-minimum season) were processed into a GB-wide surface-reflectance composite with mineral indices.
  - 23 ASTER L1T scenes (2000–2006; the last years in which the SWIR detector worked) gave Al-OH, Mg-OH/carbonate and thermal-infrared quartz/carbonate/mafic indices.
  - The Copernicus 30 m DEM supplied terrain and lineaments.
- **Geology:** a 71-record gemstone occurrence database was compiled from Geological Survey of Pakistan (GSP) and peer-reviewed literature. Each record has a positional-accuracy grade.
- **Models:** three deposit-specific prospectivity models were built:
  - LCT/miarolitic pegmatite (aquamarine, tourmaline, topaz, morganite)
  - marble-hosted ruby/spinel
  - Khaltaro-type emerald
- **Targets:** all of GB was scored in 4.8 km blocks to produce 23 exploration zones, 94 ranked targets and 30 greenfield targets, each with a transparent score.

**What the evidence shows.**
- **Geology is the strongest predictor; spectral data are weak.** No Sentinel-2 index separates known gem sites from their surroundings (AUC 0.38–0.61). Of the ASTER indices, only the thermal mafic index shows a strong association, at the Hunza ruby sites (AUC 0.94 from 6 clustered sites; suggestive only). The models therefore rely mainly on geological setting.
- **Gem pegmatites cannot be "seen" from free satellite data.** Their pockets are metre-scale; the pixels are 20–90 m. Satellite data narrow the search to favourable belts and exposures. High-resolution SWIR imagery (WorldView-3) and field work are needed to reach individual dykes.
- **Supervised machine learning was tested and rejected.** Under honest spatial cross-validation (whole clusters held out), Random Forest scored AUC 0.60 and XGBoost 0.57. The untrained geological model scored 0.72. Random cross-validation would have reported 0.80, a spatial-autocorrelation artefact.
- **Fit to known sites (descriptive).** The ruby/spinel model places 77% of the known Hunza sites in its top 10%. The pegmatite model places 38% of known pegmatite sites in its top 10%. Its misses (Stak Nala, Rondu) are caused by an error in the global geological domain map, which needs replacing with digitised Pakistani mapping. Neither figure is independent validation.

**Top targets.** All top-20 targets are areas of documented historical mineralisation. That is the honest result of a dataset in which documented occurrences are the strongest evidence.

| # | Target | Gems | District | Score |
|---|---|---|---|---|
| 1 | Ahmadabad | spinel, ruby | Hunza | 83.6 |
| 2 | Gafinis | ruby, spinel | Hunza | 82.8 |
| 3 | Khaltaro / Sassi | aquamarine, tourmaline, topaz; emerald co-located | Gilgit | 81.4 |
| 4 | Shengus | aquamarine, tourmaline, topaz, morganite | Astore | 80.5 |
| 5 | Chumar Bakhoor | aquamarine, morganite | Nagar | 78.1 |

**Greenfield targets.** These lie away from known sites:
- an untested south-eastward extension of the ruby/spinel marble belt into Shigar and Ghanche, which depends on uncertain fault geometry
- a set of road-side emerald hypothesis targets along the Main Mantle Thrust (Diamer, Astore, Gilgit)

**Commercial reality.**
- Gemstone leases in GB are reserved for Pakistani nationals. A foreign investor needs a joint venture with a GB partner or the local community.
- Most top targets carry traditional local workings. Under the 2024 rules these can be formalised as community-linked Gemstone Mining Permits that pay 3% of sales to the community.
- Central Karakoram National Park covers much of the high Karakoram, but its boundary is not available in open data. 13 of the top-20 must be checked against it before any field work.

**Recommendation.**
1. **Phase 1, desk (about 3 months):**
   - digitise the published Pakistani geological maps and re-run the models
   - buy WorldView-3 SWIR imagery over about 6 priority blocks
   - check title status and the park boundary
2. **Phase 2, one field season:** reconnaissance of the 20 Priority-1 targets plus 9 low-cost road-side hypothesis tests.
3. **Gate:** spend on trenching and bulk sampling (Phase 3) only where Phase 2 confirms gem-quality material and secure rights can be obtained.

---

## 2. Regional geological overview

Gilgit-Baltistan sits where the Indian and Eurasian plates collided, with the Kohistan–Ladakh island arc caught between them. The framework is summarised from Hasterok et al. (2022) and GSP literature, with full detail in Stage 2:

| Unit | Location | Gem relevance |
|---|---|---|
| **Indian plate, Nanga Parbat–Haramosh Massif (NPHM)** | South-centre (Astore, Haramosh, Stak) | Gneiss exhumed very rapidly since about 10 Ma and intruded by young leucogranites and pegmatites. **Main source of gem aquamarine, tourmaline and topaz** (Shengus, Haramosh, Stak Nala, Dassu) |
| **Main Mantle Thrust (MMT)** | Western and northern margin of the NPHM, against the Kohistan arc | Pegmatites and quartz veins cutting Cr-bearing mafic and ultramafic rocks give **Khaltaro-type emerald** |
| **Kohistan–Ladakh arc** | Most of Ghizer, Diamer, Skardu and Kharmang | Cretaceous–Palaeogene volcanic-plutonic arc. Generally poor for gems, except where young pegmatites cut it (Shigar) |
| **Main Karakoram Thrust (MKT) / Shyok Suture** | North of the arc | Boundary between the arc and the Karakoram |
| **Karakoram metamorphic complex** | Immediately north of the MKT | Amphibolite-facies dolomitic-calcitic **marbles host Hunza ruby and spinel** (Gafinis, Ahmadabad, Dorkhan); ages about 10–5 Ma (Garnier et al. 2006) |
| **Karakoram batholith and Hindu Kush–Pamir terranes** | Far north | Lower known gem potential in the open literature |

**Critical limitation.** No open, vector geological map of GB at 1:250,000 or better exists. The study uses the global province map of Hasterok et al. (2022), whose boundaries are uncertain by about 5–20 km in GB:
- At Hunza the derived MKT is about 2–5 km too far north.
- At Shigar–Dassu the derived Shyok Suture is about 15–20 km off.
- Around Stak Nala the global map assigns NPHM gneiss to the Ladakh arc.

This is the largest single source of model error. Remedy: Searle & Khan (1996), GSP 1:250k/1:50k sheets and the GSP 2006 mineral map of GB.

![Framework and occurrences](../stage2/fig_stage2_framework_occurrences.png)
*Figure 2.1. Lithotectonic domains, derived sutures (±5–20 km) and documented gem occurrences by positional grade (Stage 2).*

**Occurrence database** (`stage2/gb_known_occurrences.csv`): 71 records with gem flags, deposit model, host rock, status and sources.

| Positional grade | Meaning | Records |
|---|---|---|
| A | Published mine coordinates | 3 |
| B | Published locality, about ±1 km | 7 |
| C | Settlement-level, about ±1–5 km | 43 |
| D | Valley-level | 8 |
| U | Unlocatable | 10 |

Notes:
- After removing duplicates, 24 pegmatite, 13 ruby/spinel and 1 emerald location are usable as model evidence.
- At 10 m resolution no individual mine working is visible at any coordinate. Two coordinates (Aliabad, Dooikar) fall in villages, consistent with settlement-level geocoding.

---

## 3. Satellite imagery acquisition and processing methodology

All of the following was executed in this study (`stage3/scripts`). The Google Earth Engine script `stage3/gee/gb_gem_stage3.js` reproduces the chain for clients but was **not executed** (no GEE credentials were available).

| Dataset | Scenes / tiles | Dates | Resolution | Access | Processing |
|---|---|---|---|---|---|
| Sentinel-2 L2A (ESA) | 54 scenes, 18 MGRS tiles | 11 Oct 2020 – 28 Sep 2025, Aug–Oct only | 10/20 m → 60 m grid | Element 84 Earth Search STAC | SCL mask (classes 4–5 only), see note 1 |
| ASTER L1T (NASA/METI) | 25 scenes considered, 23 used | 9 Jul 2000 – 26 Jul 2006 | 15/30/90 m → 60 m | Microsoft Planetary Computer | See note 2 |
| Copernicus DEM GLO-30 | 17 tiles | product 2021 | 30 m → 60 m | Planetary Computer | Slope; solar illumination cos(i); 4-azimuth hillshade |
| Landsat 8/9 C2 L2, Sentinel-1 RTC | 190 and 89 scenes catalogued | 2021–25 | 30 m, 10 m | Planetary Computer | Catalogued in Stage 1. Not used in models: Landsat duplicates S2 bands; S1 radar lineaments are dominated by topography |
| WorldView-3 SWIR, EnMAP/PRISMA hyperspectral | — | — | 3.7 m / 30 m | Commercial or tasking | **Not acquired.** Recommended for Phase 1 |

Notes:
1. **Sentinel-2 processing:** median of the 3 best distinct dates per tile; robust z-scores of the ferric (B4/B2), OH/CO₃ (B11/B12), ferrous and gossan ratios; Crosta directed PCA; k-means spectral units (k = 12).
2. **ASTER processing:** DN → radiance → top-of-atmosphere reflectance, using gain-specific coefficients. Indices: Al-OH (RBD6), Mg-OH/CO₃ (RBD8), calcite index (CLI); thermal quartz, carbonate and mafic indices. Per-scene robust z-scores, 1.2 km edge erosion, and automatic rejection of the 2003-09-11 pass, which had striping (index z p99 > 10).
3. **Lineaments:** Canny edge detection plus Hough transform on the hillshades gave 23,991 segments (49,216 km). These are *topographic* lineaments, mainly drainage, and are not mapped faults.

**Coverage after masking:**
- Valid snow-, cloud- and shadow-free bare rock: **60.2%** of GB.
- ASTER SWIR: **43.6%** of GB. There is no usable ASTER over the Hunza ruby belt or Dassu–Braldu, which limits the spectral contribution in exactly those districts.

![S2 true colour](../stage3/fig3_1_s2_truecolour.png)
*Figure 3.1. Sentinel-2 L2A snow-minimum composite, true colour (B4-B3-B2), 2020–2025.*

![S2 SWIR](../stage3/fig3_2_s2_swir_falsecolour.png)
*Figure 3.2. Sentinel-2 SWIR false colour (B12-B8A-B3).*

![Alteration proxies](../stage3/fig3_3_s2_alteration_proxies.png)
*Figure 3.3. Sentinel-2 alteration proxies (ferric, OH/CO₃, ferrous, gossan; robust z-scores).*

![ASTER](../stage3/fig3_4_aster_mineral_groups.png)
*Figure 3.4. ASTER SWIR/TIR mineral-group indices (2000–2006 scenes, QC-filtered).*

![Lineaments](../stage3/fig3_5_lineaments.png)
*Figure 3.5. DEM-derived lineaments and density.*

**Evidence testing.** Each layer was tested against known sites, comparing them with a local background 5–25 km away (Mann-Whitney AUC; `stage3/evidence_univariate_test.csv`):
- Sentinel-2 indices: no significant discrimination (AUC 0.38–0.61, p > 0.1).
- ASTER thermal mafic at ruby sites: AUC 0.94 (n = 6, one cluster).
- ASTER thermal quartz and mafic at pegmatite sites: AUC 0.66 and 0.69 (p = 0.04 and 0.013).
- Lineament density: no association.
- Elevation: strongly *anti*-associated (sites at about 2,600–2,900 m against a 4,240 m background). This is access bias, so elevation was excluded.

---

## 4. AI modelling methodology

**The data problem.**
- Positive sites are very few and clustered: 24, 13 and 1 for the three models.
- They are biased towards roads (median 0.67 km from a road, against 6 km for GB as a whole).
- Most positions are accurate only to ±1–5 km.

The brief anticipated this. Knowledge-driven models are therefore the primary product, and machine learning was tested against them (Stage 4).

**Knowledge-driven fuzzy weighted overlay.** Each evidence layer is a 0–1 fuzzy membership (definitions in `stage4/evidence_layers.json`; weights in `stage4/model_weights.json`):

| Model | Evidence (weight) |
|---|---|
| Pegmatite gems | Domain favourability, softened over 20 km for boundary uncertainty (0.40); suture proximity (0.35); ASTER felsic signal (0.20); lineament density (0.05) |
| Ruby/spinel | Karakoram domain (0.35); MKT proximity (0.35); carbonate/marble evidence (0.25); lineaments (0.05) |
| Emerald | Mafic × pegmatite contact proxy (0.40); domain (0.25); MMT proximity (0.25); lineaments (0.10) |

**Uncertainty.**
- *Weight sensitivity:* 150 Monte Carlo draws of the weights. The median percentile-rank standard deviation is about 5, so the high-ranking belts survive reasonable re-weighting.
- *Data confidence:* `confidence_index` combines S2 bare-rock exposure, ASTER coverage, domain ambiguity and rank SD. 50% of GB is high confidence, 33% medium and 17% low.

**Supervised test (pegmatite).**
- *Setup:* Random Forest, XGBoost, and XGBoost with ASTER features. Background points were matched to the positives' distance-to-road distribution.
- *Validation:* leave-one-cluster-out spatial cross-validation, compared with random 5-fold.

| Validation | Random Forest | XGBoost | XGBoost + ASTER | Knowledge model |
|---|---|---|---|---|
| Random 5-fold (optimistic) | 0.80 | 0.75 | 0.79 | 0.68 |
| **Spatial CV (honest)** | 0.60 | 0.57 | 0.64 | **0.72** |

Machine learning was rejected for ranking. `pros_pegmatite_RF_experimental.tif` is kept only for transparency.

**Target scoring (Stage 5).**
- **Units:** all of GB is divided into 3,067 blocks of 4.8 km, the scale of a licence block.
- **Target score:** 100 × (0.20 Geology + 0.20 Model + 0.25 Occurrence + 0.10 Satellite + 0.10 District/literature + 0.10 Confidence + 0.05 Structure).
- **Greenfield score:** the same formula without the occurrence and literature terms. Used only away from documented sites.
- **Targets:** up to 4 adjacent top blocks each.

All definitions are in `stage5/scoring_scheme.json`. All block values are in `stage5/gb_blocks_scored.gpkg`, so any reader can re-weight.

---

## 5. Individual gemstone prospectivity assessments

![Pegmatite](../stage4/fig4_1_pegmatite_prospectivity.png)
*Figure 5.1. Pegmatite-gem prospectivity (percentile within GB), with known pegmatite occurrences.*

**Aquamarine (beryl)**
- *Documented:* 34 records, the most widespread GB gem.
- *Prospective belts:* Haramosh–Shengus–Stak (NPHM margin), Hunza–Nagar (Chumar Bakhoor, Muchara Nala, Hispar) and Shigar–Dassu–Braldu.
- *Top targets:* Khaltaro/Sassi, Shengus, Chumar Bakhoor, SW Haramosh, E of Iskere.
- *Satellite contribution:* modest. ASTER thermal quartz is weakly associated; S2 shows nothing.
- *Confidence:* medium to high where occurrences cluster. Low in the Ladakh-arc-mapped parts of Shigar until the geology map is replaced.

**Tourmaline**
- *Documented:* 24 records. Same pegmatite model as aquamarine.
- *Top targets:* Shengus, Khaltaro/Sassi, Chumar Bakhoor, Dassu, Muchara Nala.
- *Literature:* Stak Nala is the best-documented gem-tourmaline pocket field (Laurs et al. 1998), but the model scores it low (domain error, §2). It is carried by occurrence evidence.

**Topaz**
- *Documented:* 28 records.
- *Top targets:* Shengus, Khaltaro/Sassi, SW Haramosh, Iskere, Chumar Bakhoor.
- *Notable:* Hushe (Ghanche) and Haiderabad (Braldu, Shigar) appear in the top-20 on the strength of their topaz records.

**Morganite**
- *Documented:* only 7 records, and some literature "morganite" is pink apatite.
- *Top targets:* Shengus, Chumar Bakhoor, Khaltaro/Sassi.
- *Confidence:* low.

**Ruby and spinel**
- *Documented:* 20 ruby and 12 spinel records.
- *Fit:* the Hunza marble belt north of the MKT is captured well (77% of known sites in the top 10%). Note that the model weights were set with knowledge of these sites.
- *Top targets:* Gafinis, Ahmadabad, N of Attabad, N of Karimabad, Dorkhan.
- *Untested extension:* high scores continue south-east along the MKT/Shyok belt into Shigar and Ghanche (greenfield G01, G02, G07). This is extrapolation along an uncertainly located suture. It needs verification on published maps before any spending.
- *Experimental variant:* adding the ASTER thermal mafic index sharpens the Hunza belt (median site percentile 98.8). It is not used, because it rests on 6 clustered sites.

![Ruby](../stage4/fig4_2_ruby_spinel_prospectivity.png)
*Figure 5.2. Ruby & spinel prospectivity.*

**Emerald**
- *Documented:* one deposit, Khaltaro (Laurs, Dilles & Snee 1996). The map is a hypothesis surface.
- *Targets:* Khaltaro itself (78.8). Hypothesis targets lie along the MMT in Diamer (Diamroi, Telichi), Astore (Daro, Jugot, Bunji) and Gilgit (Bagrote).
- *Confidence:* low. Emerald is the highest-value but least-constrained commodity in the study.

![Emerald](../stage4/fig4_3_emerald_favourability.png)
*Figure 5.3. Emerald favourability (qualitative).*

Per-gem maps showing each gem's own documented occurrences: `stage4/fig4_gem_aquamarine.png`, `fig4_gem_tourmaline.png`, `fig4_gem_topaz.png`, `fig4_gem_morganite.png`. The top-10 targets for each gem are in the database (`Per_gem_top10`).

---

## 6. Ranked exploration targets

![Targets](../stage5/fig5_2_targets_regional.png)
*Figure 6.1. Ranked targets (filled), greenfield targets (dashed) and the top-20 (yellow numbers), with protected areas.*

![Detail](../stage5/fig5_3_targets_central_detail.png)
*Figure 6.2. Detail of the central cluster, which contains 17 of the top-20.*

### Top-20 (all evidence)

| # | ID | Locality | Gem(s) | District | Lat | Lon | Score | Status | Conf. | Recommendation |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GB-T001 | Ahmadabad | spinel, ruby | Hunza | 36.2955 | 74.7385 | 83.6 | Historical | High | P1, after CKNP/licence check |
| 2 | GB-T002 | Gafinis | ruby, spinel | Hunza | 36.3385 | 74.6314 | 82.8 | Historical | Med | P1, after CKNP/licence check |
| 3 | GB-T003 | Khaltaro / Sassi | aquamarine, tourmaline, topaz (+ emerald) | Gilgit | 35.8628 | 74.7399 | 81.4 | Historical | High | P1, after licence check |
| 4 | GB-T004 | Shengus | aquamarine, tourmaline, topaz, morganite | Astore | 35.7331 | 74.7934 | 80.5 | Historical | High | P1, after licence check |
| 5 | GB-T006 | Chumar Bakhoor | aquamarine, morganite | Nagar | 36.2089 | 74.6854 | 78.1 | Historical | Med | P1, after CKNP/licence check |
| 6 | GB-T007 | N of Attabad | spinel | Hunza | 36.3389 | 74.7918 | 75.5 | Historical | High | P1, after CKNP/licence check |
| 7 | GB-T008 | SW Haramosh | aquamarine, topaz (+ emerald) | Astore | 35.8194 | 74.6869 | 75.4 | Historical | High | P1, after licence check |
| 8 | GB-T009 | E of Iskere | aquamarine, topaz | Gilgit | 35.9062 | 74.8462 | 74.8 | Historical | Med | P1, after licence check |
| 9 | GB-T011 | SW of Hamdar | aquamarine | Nagar | 36.1658 | 74.7923 | 70.2 | Historical | Med | P1, after CKNP/licence check |
| 10 | GB-T012 | N of Karimabad | ruby, spinel | Hunza | 36.3818 | 74.6312 | 69.7 | Historical | Med | P1, after CKNP/licence check |
| 11 | GB-T013 | Dassu | aquamarine, tourmaline, morganite | Shigar | 35.7323 | 75.4835 | 69.4 | Historical | High | P1, after CKNP/licence check |
| 12 | GB-T014 | Dorkhan | ruby | Hunza | 36.2953 | 74.6316 | 69.2 | Historical | Med | P1, after CKNP/licence check |
| 13 | GB-T015 | Hushe | topaz | Ghanche | 35.4657 | 76.3812 | 69.1 | Historical | High | P1, after CKNP/licence check |
| 14 | GB-T016 | Hispar | aquamarine | Nagar | 36.1660 | 74.9524 | 68.1 | Historical | High | P1, after CKNP/licence check |
| 15 | GB-T017 | NE of Burumdey | aquamarine | Gilgit | 35.7763 | 74.7933 | 67.7 | Historical | Med | P1, after licence check |
| 16 | GB-T018 | Haiderabad (Braldu) | topaz | Shigar | 35.7312 | 75.6958 | 67.0 | Historical | High | P1, after CKNP/licence check |
| 17 | GB-T019 | E of Hosi | aquamarine | Astore | 35.6897 | 74.7405 | 66.8 | New, adjacent | Med | P1, after licence check |
| 18 | GB-T021 | E of Khaltaro | aquamarine | Gilgit | 35.9061 | 74.7398 | 66.6 | New, adjacent | High | P1, after licence check |
| 19 | GB-T022 | NW of Chamachoo | aquamarine, morganite | Astore | 35.6899 | 74.8997 | 66.5 | Historical | High | P1, after licence check |
| 20 | GB-T024 | Doko | aquamarine | Shigar | 35.8190 | 75.4309 | 66.2 | Historical | Med | P1, after CKNP/licence check |

**Key to the table:**
- **Historical:** a documented occurrence lies in or next to the target.
- **New, adjacent:** a new target within 15 km of documented occurrences.
- **P1:** Priority 1, preliminary reconnaissance.
- **Coordinates:** the highest-scoring block centre. The polygons are in the GPKG and KMZ files.

**How to read the scores:** scores within about 3 points are not meaningfully different. The score measures favourability and evidence. It is not a measure of size or value.

### New (greenfield) targets: highest greenfield scores

| ID | Locality | Model | District | Lat | Lon | GF score | Recommendation |
|---|---|---|---|---|---|---|---|
| GB-G01-RS | 20 km N of Broq | ruby/spinel | Shigar | 35.599 | 76.066 | 92.5 | Defer: verify suture on published maps |
| GB-G02-RS | 10 km E of Tastay | ruby/spinel | Shigar | 35.686 | 75.961 | 88.3 | Defer: same reason |
| GB-G04-EM | Diamroi | emerald | Diamer | 35.342 | 74.319 | 87.9 | Defer: desk verification (medium confidence) |
| GB-G05-EM | SE of Hamaran (Bagrote) | emerald | Gilgit | 35.905 | 74.527 | 87.9 | Low-cost road-side test |
| GB-G06-EM | Telichi | emerald | Diamer | 35.560 | 74.635 | 87.6 | Low-cost road-side test |
| GB-G10-EM | SW of Daro | emerald | Astore | 35.646 | 74.582 | 85.6 | Low-cost road-side test |
| GB-G24-PG | NW of Ramghat Pul | pegmatite | Astore | 35.603 | 74.635 | 80.5 | Low-cost road-side test |
| GB-G25-PG | S of Lichar | pegmatite | Diamer | 35.473 | 74.635 | 80.0 | Low-cost road-side test |

The full lists are in the database: 94 ranked, 30 greenfield and 23 zones.

### Exploration zones (all of GB)

![Zones](../stage5/fig5_1_exploration_zones.png)
*Figure 6.3. The 23 exploration zones (district × lithotectonic domain) by priority tier.*

---

## 7. GPS coordinate database

`final/GB_gem_targets_database.xlsx` (and `.csv`). Every target row carries the fields required by the brief:
- Target ID, gemstone, district, locality
- latitude, longitude, CRS
- target description, geological setting, satellite observations, supporting references
- prospectivity score, confidence level, recommended verification work

**Additional columns:**
- top-20 rank, UTM coordinates, area, component scores, access score, elevation, road distance, constraints
- historical vs new classification
- the full commercial assessment (§9)

**Spatial versions:**
- `final/GB_gem_targets.gpkg`: layers `targets`, `exploration_zones`, `known_occurrences`, `protected_areas`
- `final/GB_gem_targets.kmz`: Google Earth layers for the top-20, other ranked targets, greenfield targets and known (historical) occurrences

**Reduced rasters** (`final/rasters`, cloud-optimised GeoTIFF, 240 m, uint8, 255 = nodata):
- prospectivity percentiles for the three models
- data confidence
- weight-sensitivity rank SD

The full 60 m rasters (about 2 GB) can be rebuilt with the scripts in `stage3–4/scripts`.

---

## 8. Satellite and geological maps

Every map is produced from data processed in this study. Each has a UTM grid with a lat/lon graticule, scale bar, north arrow, legend, sources and dates. The left column lists the map types required by the brief.

| Brief map type | File(s) |
|---|---|
| 1. Regional prospectivity | `stage4/fig4_1_*`, `fig4_2_*`, `fig4_3_*` |
| 2. Gem-specific (aquamarine, ruby, emerald, tourmaline, spinel, topaz) | `stage4/fig4_gem_{aquamarine,tourmaline,topaz,morganite}.png`; ruby & spinel `fig4_2`; emerald `fig4_3` |
| 3. RGB composites | `stage3/fig3_1_s2_truecolour.png`; occurrence chips `stage3/fig_stage3_occurrence_chips.png` |
| 4. SWIR / spectral composites | `stage3/fig3_2_s2_swir_falsecolour.png`; `stage3/fig3_4_aster_mineral_groups.png`; `stage3/fig3_6_spectral_units.png` |
| 5. Geological and structural | `stage2/fig_stage2_framework_occurrences.png`; `stage3/fig3_5_lineaments.png` |
| 6. Alteration / spectral anomalies | `stage3/fig3_3_s2_alteration_proxies.png`; `fig3_4` |
| 7. Ranked targets | `stage5/fig5_2_targets_regional.png`; `fig5_3_targets_central_detail.png`; zones `fig5_1` |
| 8. Known occurrences | `stage2/fig_stage2_framework_occurrences.png` (+ `stage2/gb_known_occurrences.kml`) |
| Confidence | `stage4/fig4_5_confidence.png` |
| Data coverage | `stage1/fig_stage1_data_coverage.png` |

![Confidence](../stage4/fig4_5_confidence.png)
*Figure 8.1. Data confidence of the prospectivity scores.*

---

## 9. Commercial exploration recommendations

### 9.1 Target-by-target assessment

The database holds, for **every** target:
- geological suitability
- documented mineralisation
- primary vs secondary deposit potential
- whether further mapping is justified
- ground-truthing methods
- sampling and laboratory verification
- terrain and access
- environmental and social factors
- land, rights and licensing
- a recommendation (reconnaissance or defer)

**By deposit type:**

| | Pegmatite gems | Ruby/spinel | Emerald |
|---|---|---|---|
| **Geology suitable?** | Yes in the NPHM-margin, Hunza–Nagar and Shigar belts | Yes where Karakoram marble is present (Hunza belt confirmed; SE extension unconfirmed) | Only Khaltaro is proven; elsewhere permissive |
| **Primary deposits** | Miarolitic pockets | Marble layers | Vein/contact zones |
| **Secondary deposits** | Eluvial/colluvial pocket debris and minor alluvial fans are a realistic, low-cost first sampling medium | Limited (talus) | Low |
| **Ground-truthing** | Locate workings on ≤1 m imagery; traverse dykes; map internal zoning and pocket zones; record fractionation indicators (lepidolite, cleavelandite, tourmaline colour); interview local miners | Trace marble horizons; map phlogopite-bearing layers; UV fluorescence for ruby | Locate pegmatite/vein contacts with amphibolite/ultramafic rock; handheld XRF for Cr-bearing hosts |
| **Laboratory work** | Gemmological identification at an accredited lab; Li-Cs-Rb-Ta (ICP-MS) on K-feldspar/muscovite to rank pegmatite fractionation | LA-ICP-MS trace elements (Cr, V, Fe, Ga); bulk-sample yield (carats per tonne) before any economic statement | Gemmological identification; LA-ICP-MS |

**Recommendations across all 124 targets:**

| Recommendation | Targets |
|---|---|
| Priority-1 preliminary reconnaissance (top-20) | 20 |
| Low-cost road-side hypothesis tests (greenfield emerald/pegmatite) | 9 |
| Priority-2 reconnaissance (only if Priority-1 results are positive) | 17 |
| Deferred | 78 |

Deferral reasons: desk work needed first; high or glaciated ground or low confidence; dependence on uncertain suture geometry (ruby greenfield); or a national park (GB-T048, inside Qurumber NP).

### 9.2 Terrain and access

- Every top-20 target lies within 2.7 km of a road or track (OpenStreetMap, December 2026).
- The ground itself sits at a median elevation of 2,200–4,200 m with median slopes of 24–43°, worked on foot during a season of about May–October.
- Elevation and slope, not road distance, drive cost and safety.
- Natural hazards: glacial-lake outburst floods, rockfall, and the 2010 Attabad landslide zone next to target #6.

### 9.3 Land, mineral rights and licensing (summary; not legal advice)

**Governing rules.**
- GB Mining Concession Rules 2016, amended 2019 and by S.R.O. 1232(I)/2024 (Gazette, 15 August 2024). Text: minesandmineralsgb.gog.pk/pages/downloads.
- Title processing was frozen from March 2021. It reopened through an online portal on 6 January 2025 (Daily Times, 28 December 2024).

**Title types.**
- Exploration licence for precious/semi-precious metallic minerals (2024): small up to 10 km²; medium up to 20 km² (Rs 30m plan); large up to 60 km² (Rs 90m plan).
- **Gemstone mining lease:** 5 + 2 years; 50, 100 or 200 acres by scale; fixed granting fee and annual royalty. A direct lease without a prior exploration licence is allowed.
- **Gemstone Mining Permit (2024)** for traditional "own mines": Rs 50,000; 5 + 3 years; at most 2 mines per person or group; **3% of the sale price paid to the community**.
- The 2024 figures were read by OCR from the Gazette scan and must be checked against a certified copy.

**Who may hold titles.**
- Gemstone leases are for Pakistani nationals only (rules 185–186).
- Outside firms need a GB joint-venture partner or director.
- Foreign companies must incorporate locally and obtain security clearance (rule 203).

**Community and environment.**
- *Community:* community certificate, royalty account and social-project obligations (2024); community payment of twice the royalty under the 2016 rules.
- *Environment:* GB-EPA IEE/EIA approval is mandatory (GB Environmental Protection Act 2014, s.16). Forest, Wildlife and EPA NOCs are due within 30 days of approval.
- *Explosives:* banned for gemstone mining.

**Federal layer.**
- The Mines & Minerals Act 2025 / National Minerals Harmonisation Framework: **adoption by GB is unconfirmed**. In October 2026 the GB Chief Minister described minerals as a provincial subject.
- National Gemstone Policy 2026–30 (ECC approval, May 2026): a planned National Gemstone Authority and a warranty and export-certification office.

**Protected areas.**
- The NA Wildlife Preservation Act 1975, s.7, prohibits removing stone or other natural objects in national parks. Mining there is assumed prohibited; this is an inference, as no express ban was found.
- Mapped parks: Khunjerab, Deosai, Qurumber, Shandur-Handrap and others (WDPA/OSM, `gb_constraints.gpkg`).
- **The Central Karakoram NP boundary is not available**: WDPA maps 843 of its reported 10,558 km².

**Practical route for an investor.**
1. Licence-status search over the shortlist.
2. Partner with local title holders or communities, through Gemstone Mining Permits or leases held by GB nationals.
3. Provide technical services, offtake and provenance documentation.

The 2022 Karakoram Highway blockade over a lease awarded to an outside company (Nasirabad, Hunza) shows the social-licence risk.

### 9.4 Environmental and social considerations

- **Land:** customary and communal land and pasture.
- **Water:** irrigation channels downstream of workings.
- **Wildlife:** snow leopard, markhor and ibex habitat; community trophy-hunting conservancies, which are a revenue source.
- **Safety:** artisanal mine safety; no explosives permitted.
- **Trade:** more than 95% of trade is informal, so provenance and traceability matter for ESG-screened buyers.
- **Political status:** GB's constitutional status is unsettled (Supreme Court of Pakistan, 2019), with border and Line of Control security belts.

---

## 10. Limitations and confidence assessment

**Executed (real data, this study):**
- data inventory
- S2 and ASTER processing
- DEM and lineaments
- occurrence compilation and geocoding QA
- domain and suture derivation
- evidence testing
- knowledge models
- Monte Carlo sensitivity
- supervised machine learning with spatial CV
- road network
- protected-area overlay
- block scoring and targets
- licensing research
- all maps

**Proposed only, not executed:**
- GEE script (provided)
- WorldView-3 / hyperspectral analysis
- digitisation of Searle & Khan and GSP maps
- field verification
- laboratory work

**Limitations:**
1. **Geological base map.** Global domain and suture geometry carries ±5–20 km errors. It is the dominant error source and causes pegmatite-model misses at Stak and Rondu.
2. **Resolution.** Pixels of 20–90 m and blocks of 4.8 km against metre-scale gem pockets. Targets localise valleys and ridges, not deposits.
3. **No independent validation.** Model weights were set with knowledge of the deposits, and capture statistics are descriptive. Spatial CV shows that no data-driven model beats the geological model.
4. **Occurrence data.** Accurate to ±1–5 km and biased towards roads. Morganite (7 records) and emerald (1 deposit) are weakly constrained.
5. **Spectral coverage.** No ASTER over the Hunza ruby belt or Dassu–Braldu; 40% of GB is snow, ice, shadow or vegetation in the S2 composite.
6. **Shared model.** Aquamarine, tourmaline, topaz and morganite share one model. Distinguishing them needs pegmatite geochemistry.
7. **Legal information.** Drawn from rule texts (OCR for 2024) and news. Current tenure over targets is unknown. The CKNP boundary is unknown.

**Confidence by product:**

| Product | Confidence |
|---|---|
| Ruby/spinel model in Hunza | High |
| Ruby/spinel SE extension | Low |
| Pegmatite model, NPHM margin and Hunza–Nagar | Medium–high |
| Pegmatite model, Shigar/Stak | Low (domain error) |
| Emerald beyond Khaltaro | Low |
| Target coordinates | Block-level, about ±2.4 km |

---

## 11. References and data download links

### Satellite, terrain and base data
- Sentinel-2 L2A, ESA Copernicus, via Element 84 Earth Search STAC: https://earth-search.aws.element84.com/v1 (collection `sentinel-2-l2a`)
- ASTER L1T, Copernicus DEM GLO-30, Landsat C2 L2, Sentinel-1 RTC: Microsoft Planetary Computer STAC, https://planetarycomputer.microsoft.com/api/stac/v1
- geoBoundaries PAK ADM2 (2019): https://www.geoboundaries.org
- OpenStreetMap roads, places and protected areas (Overpass API; © OpenStreetMap contributors, ODbL), retrieved 5 December 2026
- World Database on Protected Areas (UNEP-WCMC/IUCN): https://www.protectedplanet.net (queried via data-gis.unep-wcmc.org, 5 December 2026)
- USGS MRDS: https://mrdata.usgs.gov/mrds/

### Geology and gemstones
- Hasterok, D. et al. (2022) New maps of global geological provinces and tectonic plates. *Earth-Science Reviews* 231:104069. Data: https://doi.org/10.5281/zenodo.6586972
- Styron, R. & Pagani, M. (2020) The GEM Global Active Faults Database. *Earthquake Spectra* 36(S1).
- Khan, M.A. & Kausar, A.B. (2010) *Gems and Gemmology in Pakistan*. GSP Special Publication. https://gsp.gov.pk/wp-content/uploads/2026/02/Gems-and-Gemmology-in-Pakistan-2010.pdf
- GSP maps of Gilgit-Baltistan (mineral map 2006; ruby potential map): https://gsp.gov.pk/gb-map/
- Alam, M. & Cheema, M.A. (1974) Hunza spinel/ruby deposits. GSP: https://gsp.gov.pk/wp-content/uploads/2026/02/Hunza-Spinal-Ruby-Spinal-deposits-Hunza-state-Gilgit-Agency-Pakistan.pdf
- GSP report: Geology and pegmatites of the Gilgit–Jaglot–Hanuchal area: https://gsp.gov.pk/report/geology-and-pegmatites-of-the-gilgit-jaglot-hanuchal-area-gilgit-district-northern-areas-pakistan/
- Gübelin, E.J. (1982) Gemstones of Pakistan: emerald, ruby and spinel. *Gems & Gemology* 18(3). https://www.gia.edu/doc/Fall-1982-Gems-Gemology-Pakistan-Emerald-Ruby-Spinel.pdf
- Laurs, B.M., Dilles, J.H. & Snee, L.W. (1996) Emerald mineralization and metasomatism of amphibolite, Khaltaro. *Canadian Mineralogist* 34. https://www.usgs.gov/publications/emerald-mineralization-and-metasomatism-amphibolite-khaltaro-granitic-pegmatite
- Laurs, B.M. et al. (1998) Pegmatite genesis and gem-tourmaline pockets, Stak Nala. *Canadian Mineralogist* 36.
- Garnier, V. et al. (2006) *Canadian Journal of Earth Sciences*; (2008) *Ore Geology Reviews*. Marble-hosted ruby genesis and ages.
- Agheem, M.H. et al. (2011) Shigar pegmatites. *Sindh University Research Journal*: https://sujo.usindh.edu.pk/index.php/SURJ/article/download/5991/4074
- GIA, Aquamarine from Pakistan (2018): https://www.gia.edu/gems-gemology/spring-2018-gemnews-aquamarine-from-pakistan
- GIA, Gem localities of the 1980s: https://gia.edu/doc/Gem-Localities-of-the-1980s.pdf
- Additional per-occurrence sources: `stage2/gb_known_occurrences.csv` (column `sources`) and `stage2/scripts/occurrences_notes.md`

### Licensing, policy and context
- GB Mining Concession Rules 2016 and Amendment 2024: https://minesandmineralsgb.gog.pk/pages/downloads ; portal: https://portal.minesandmineralsgb.gog.pk/gemstone
- Daily Times (28 December 2024), GB lifts ban on mineral titles: https://dailytimes.com.pk/1251367/gb-govt-lifts-ban-on-mineral-titles-launches-online-processing-system/
- INP-WealthPk (4 February 2026), GB mining potential (official figures): https://www.inp.net.pk/news-detail/inp-wealthpk/gilgit-baltistan-offers-vast-mining-gemstone-potential-official
- Express Tribune (6 February 2025), Minerals framework: https://tribune.com.pk/story/2526796/minerals-framework-being-finalised
- Express Tribune (25 October 2026), Minerals a provincial subject, says GB CM: https://tribune.com.pk/story/2636772/mines-minerals-provincial-subjects-says-g-b-cm
- Express Tribune (31 May 2024), Licensing hurdles hurt gems industry: https://tribune.com.pk/story/2469076/licensing-hurdles-hurt-gems-industry
- Profit (20 July 2026), National gemstone policy: https://profit.pakistantoday.com.pk/2026/07/20/govt-approves-national-gemstone-policy-to-boost-exports-to-dollar500-million-by-2030
- Norton Rose Fulbright, Pakistan harmonised minerals framework: https://www.nortonrosefulbright.com/en/knowledge/publications/2a6c8284/one-stop-shop-pakistan-unveils-harmonised-national-minerals-framework
- Dawn (2022), Nasirabad lease protest: https://www.dawn.com/news/1698597 ; follow-up: https://www.dawn.com/news/1716619
- Northern Areas Wildlife Preservation Act 1975: https://fwegb.gov.pk/wp-content/uploads/2022/01/NA-Wildliffe-Act-1975.pdf
- GB Environmental Protection Act 2014: https://fwegb.gov.pk/wp-content/uploads/2022/01/Environmental_Act_Final_2014-1.pdf ; GB-EPA: https://gbepa.gog.pk/eia
- Dawn (17 January 2019), Supreme Court on GB status: https://www.dawn.com/news/1458109
- GIA (2021), Namak Mandi gemstone market: https://www.gia.edu/doc/summer-2021-namak-mandi-poineering-gemstone-market.pdf

---

## 12. Recommended next-stage exploration programme

The costs below are **indicative order-of-magnitude ranges, not quotes**. They assume a local technical partner, Pakistani field rates and a single season. Obtain vendor and contractor quotes before budgeting.

| Phase | Work | Duration | Indicative cost (USD) | Decision gate |
|---|---|---|---|---|
| **1a. Geology base** | Digitise Searle & Khan (1996) 1:650k and available GSP 1:250k/1:50k sheets and the GSP 2006 GB mineral map; replace the global domains; re-run the Stage 4–5 models (scripts provided) | 6–8 weeks | 15,000–40,000 | Do Stak, Rondu and Shigar now score correctly? Does the ruby SE extension survive? |
| **1b. High-resolution spectral** | WorldView-3 SWIR + VNIR (archive or tasking) over about 6 priority blocks (about 500–700 km²: Haramosh–Shengus, Khaltaro, Chumar Bakhoor–Hispar, Hunza ruby belt, Dassu–Braldu, Bagrote–Daro emerald corridor). Map muscovite, lepidolite, carbonate, Mg-OH and individual dykes | 8–12 weeks | 40,000–120,000 (vendor-dependent) | Mapped dykes or marble horizons within targets |
| **1c. Legal and social** | Title search on the GB portal for the shortlist; CKNP boundary from GB Parks & Wildlife; legal opinion on joint-venture structure and Gemstone Mining Permit partnerships; first community contacts | 6–10 weeks | 15,000–40,000 | Is ground available, and can a lawful partnership be formed? |
| **2. Field reconnaissance** | One season (June–September): 2 geologists, local guides and porters. Visit the 20 Priority-1 targets and 9 road-side tests. Map at 1:10,000–1:5,000; sample float and eluvium; make a GPS inventory of workings; interview miners; collect rough samples | 8–10 weeks field | 120,000–300,000 incl. logistics and insurance | Gem-quality material confirmed in situ, with rights obtainable |
| **2b. Laboratory** | Gemmological ID (accredited lab); LA-ICP-MS on rough; Li-Cs-Rb-Ta fractionation geochemistry on pegmatite minerals | Parallel | 20,000–60,000 | Quality and origin characteristics competitive in the market |
| **3. Target testing (conditional)** | On 2–4 confirmed targets: detailed mapping, hand trenching or pitting of pocket zones and marble horizons, small bulk samples for yield (carats per tonne), EIA/IEE scoping | 1–2 seasons | 250,000–1,000,000+ | Only after Phase 2 success. Still not a basis for extraction |

**Programme rules:**
1. Do not skip Phase 1a. It removes the main known model error, and the models are re-runnable with new geology.
2. Every field step requires a prior licence and park check, and community consent.
3. No economic statement is to be made until bulk sampling, independent gem valuation and a legal-rights opinion are complete.

---

*Prepared from analyses executed in this study. Scripts, intermediate data and stage reports are in `gb-gemstone-prospectivity/stage1`–`stage5`. Every number in this report can be traced to a script output in those folders.*
