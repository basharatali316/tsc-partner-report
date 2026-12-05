# Gilgit-Baltistan Gemstone Prospectivity — Stage 2: Geological Framework and Known Occurrences

**Date:** 2026-12-05 **Status:** Stage 2 complete (of 6) **CRS:** WGS84 (EPSG:4326)

---

## 1. Summary

- **71 documented gem occurrences** were compiled from published sources, led by the GSP's *Gems and Gemmology in Pakistan* (Khan & Kausar 2010), GSP Information Release 77 (1974), Gübelin (1982) and Laurs et al. (1996, 1998).
- **61 are located** and **10 are unlocated**: their names could not be placed without guessing.
- Each record carries a **positional-accuracy grade**: 4 × A, 7 × B, 42 × C, 8 × D.
- **Only 4 records are mine-level coordinates from a primary source.** Most positions are the nearest settlement, accurate to about 1–5 km.
- **Usable training points** (graded A–C, verified, one per unique position): **24 pegmatite**, **13 marble ruby/spinel**, **1 emerald**.
  - Emerald therefore cannot have a data-driven model.
  - Ruby/spinel occurrences sit in a single ~15 km cluster (Hunza), so a supervised model would learn "be near Karimabad". It will be knowledge-driven.
  - Pegmatite gems are the only group where a supervised test is defensible, and even then only with spatial block cross-validation.
- **Structural framework:**
  - five lithotectonic domains
  - five suture/terrane-boundary segments (~1,115 km)
  - nine active-fault segments
  - all from open sources. A QA check against the occurrence data shows the open suture positions are **off by up to ~20 km** in places. This is quantified in §4.

## 2. What was executed in this stage

| Step | Method | Output |
|---|---|---|
| Literature compilation | Systematic web/literature search. Primary texts read in full: GSP 2010, GSP IR 77, Gübelin 1982, Agheem et al. 2011. Others from abstracts. | `scripts/occurrences_literature.csv` (raw, 71 rows), `scripts/occurrences_notes.md` |
| Coordinate parsing | DMS → decimal degrees; precision inferred from the number of components | `gb_known_occurrences.csv` |
| Geocoding | OSM Nominatim, bounded to GB, 1 request/s, cached (`scripts/geocode_cache.json`) | `loc_method` column records the exact query and match |
| Analyst QA | Rejected 2 wrong automatic matches (homonym villages); corrected a published latitude misprint (39°→36°); downgraded valley- and belt-level statements to D; flagged positions that stack on a shared settlement point | `qa_note` column |
| Training-set filter | Grade A–C, not compilation-only or "reported only", one point per unique position per deposit model | `training_eligible`, `train_unique` columns |
| Structural layers | Province polygons from Hasterok et al. (2022); sutures = shared polygon boundaries; GEM Global Active Faults | `gb_structure.gpkg` |
| Map | Figure 2 | `fig_stage2_framework_occurrences.png` |
| Google Earth export | KML with grade, source and QA note in each placemark | `gb_known_occurrences.kml` |

Scripts: `scripts/structure.py`, `scripts/build_occ.py`, `scripts/map_stage2.py`.

## 3. Known-occurrence database

### 3.1 Positional grades (applied consistently, recorded per row)

| Grade | Meaning | n | Training use |
|---|---|---|---|
| **A** | Mine-level coordinate (to the second) published by GSP. Gafinis, Saitkutsbul and Aliabad ruby/spinel mines; Kaska tourmaline mine, Stak Nala. | 4 | Yes |
| **B** | Published coordinate that is minute-level, ambiguous (mine or village), or conflicts between sources. Dongat, Dooikar, Bajoring, Murang/Dagan Das, Muhammadabad, Shengus, Dassu. | 7 | Yes |
| **C** | Settlement-level: gazetteer or OSM position of the village named as nearest the occurrence. Typical error 1–5 km. | 42 | Yes, at ≥ 1 km analysis resolution only |
| **D** | Valley, district or belt statement only (e.g. "Ishkoman ruby belt", "Haramosh valley field", "300 mines in Ghizer") | 8 | No (context only) |
| **U** | Not locatable without guessing (e.g. Fodandar, Chhappu, Yuno, Kashmol, Hashupa, Kuardo) | 10 | No |

**Important:** no point in this database is a verified mine collar or deposit outline. Even grade-A coordinates are unverified by field GPS or imagery. They are scheduled for imagery cross-checks (mine dumps and access tracks) in Stage 3.

### 3.2 Counts by gem (located, training-eligible, unique positions)

| Gem | Points | Main clusters |
|---|---|---|
| Aquamarine / beryl | 19 | Shigar–Braldu–Basha; Haramosh–Shengus; Nagar (Chumar Bakhoor, Hispar, Hopar) |
| Tourmaline | 15 | Stak Nala; Haramosh–Shengus–Bulochi; Shigar–Braldu; Astore |
| Topaz | 15 | Shigar–Braldu (Dassu, Mungo, Baha); Shengus; Hushe; Tormiq |
| Ruby | 11 | Hunza (Aliabad–Hasanabad–Karimabad–Altit–Ganesh–Ahmadabad) |
| Spinel | 9 | Same Hunza marble belt |
| Morganite | 5 | Co-reported in pegmatite records. **Caution:** Agheem et al. (2011) showed by XRD that Shigar "morganite" sold by miners was pink apatite. |
| Emerald | 1 | Khaltaro (NW Nanga Parbat–Haramosh Massif). Haramosh "emerald" rests on miners' claims only. |

### 3.3 Known data-quality problems (documented, not hidden)
- **Published-coordinate conflicts:**
  - Shengus is given in two places in GSP 2010, about 11 km apart.
  - Saitkutsbul differs by about 2.5 km between GSP 2010 and IR 77.
  - Khaltaro is "32 km N of Sassi" in GSP 2010 text but 6 km in its own gazetteer.
- **Corrupt published values:**
  - Alam et al. (2022) print impossible coordinates for Chumar Bakhoor and Dassu (minutes or seconds > 59), so they were not used.
  - IR 77 prints Muhammadabad at 39°19'N; corrected to 36°19'N and flagged.
- **Stacking:** nine Braldu localities (Teston, Gone, Gyaiungu, Apaligun, Foljo, Nyet, Baha and others) could only be placed at Dassu village. They count as one training point, not nine.
- **Access bias:** almost every located point is within about 10 km of the Karakoram Highway, the Skardu road or the Shigar/Braldu jeep track. Absence of records elsewhere is **not** evidence of absence. Stage 4 will sample background points with the same distance-to-road distribution.

## 4. Structural and lithotectonic framework

| Layer | Source | Notes |
|---|---|---|
| Lithotectonic domains (5) | Hasterok et al. 2022, *Earth-Sci. Rev.*, Zenodo 10.5281/zenodo.6586972 (CC-BY) | Karakoram terrane 21,285 km² (incl. 2,001 km² reassigned from a generalisation artefact); Kohistan arc 17,367; Ladakh arc 18,298; Indian Plate incl. Nanga Parbat–Haramosh Massif (NPHM) 8,680; Hindu Kush–S. Pamir 3,410 |
| Sutures (derived) | Shared boundaries of the domains above | MKT/Shyok Suture (190 + 231 km); MMT/Indus Suture (251 + 233 km, incl. the NPHM margins); Karakoram–Hindu Kush boundary (210 km) |
| Active faults | GEM Global Active Faults DB (EMME + HimaTibetMap) | 9 segments, incl. the Raikot–Sassi fault (NPHM west margin) and Karakoram fault strands. Inactive faults are absent by design. |
| Igneous ages | Hasterok compilation (Gard et al. 2019) | 52 samples, **Kohistan only**. Contains none of the < 10 Ma leucogranites that source the gem pegmatites. Context only. |

**QA finding: the open suture lines are too coarse for target-scale work.**
- At Hunza, the ruby mines plot on or just south of the derived MKT, but the literature places them in Karakoram Metamorphic Complex marbles **north** of the MKT. The derived line is about 2–5 km too far north there.
- At Shigar–Dassu, pegmatites described as hosted in Dassu gneiss/KMC plot 15–20 km south-west of the derived Shyok Suture.
- Uncertainty is therefore recorded as **5–20 km** in the layer attributes.
- **Consequences:**
  1. Stage 4 will use fuzzy distance-to-suture evidence with wide transition zones, not hard domain membership.
  2. Stage 3 will attempt to refine the MKT and NPHM contacts from imagery: marble vs. arc lithology contrast in ASTER/S2 and topographic lineaments.
  3. Digitising the published GSP Mineral Map of the Northern Areas (2006) and the GSP Hunza ruby-potential map is recommended as soon as the PDFs are obtained.

## 5. Geological controls → evidence criteria for the models

Literature controls (detailed with citations in `scripts/occurrences_notes.md`) translate into the following knowledge-driven evidence. These will be computed in Stages 3–4.

### Model 1: Marble-hosted ruby / spinel (Hunza type)
| Control (literature) | Evidence layer | Data |
|---|---|---|
| Ruby in 1–10 m dolomitic/calcitic marble layers within KMC schist/gneiss (Okrusch et al. 1976; Gübelin 1982) | Carbonate index | ASTER SWIR band-8 absorption (CO₃ ~2.33 µm); S2 B11/B12 where ASTER is absent (weaker, ambiguous with chlorite) |
| Adjacent to the MKT, on the Karakoram side; belt reported to extend from Hunza to Ishkoman (GSP 2010) | Fuzzy distance to the MKT, north side weighted | Derived suture, refined |
| Amphibolite facies with inverted isograds; ruby grew at 620–670 °C, 10.8–5.4 Ma (Garnier et al. 2006, 2008) | Domain: Karakoram Metamorphic Complex | Domains layer |
| Ruby where dykes cut marble at low angle; phlogopite–fuchsite–pyrite shear bands (Alam & Cheema 1974) | Lineament density; Mg-OH (phlogopite) and ferric (pyrite gossan) proxies | DEM/S1 lineaments; ASTER band 7/8 and S2 Fe ratios |

### Model 2: Emerald (Khaltaro type)
| Control | Evidence layer |
|---|---|
| Leucogranite/pegmatite veins (~9 Ma) cutting **Cr-bearing amphibolite** in NPHM gneiss near the Kohistan contact (Laurs et al. 1996) | Mafic/Mg-OH index (amphibole, ~2.32–2.35 µm) close to pegmatite-favourable felsic rocks; NPHM domain; distance to the MMT/Raikot margin |
| Be from pegmatite + Cr from mafic rock: the **contact** is the target | Spatial co-occurrence (product) of the mafic and felsic indices within 500 m |

Emerald potential will be presented as a qualitative favourability map only, given n = 1.

### Model 3: LCT miarolitic pegmatite (aquamarine, tourmaline, topaz, morganite)
| Control | Evidence layer |
|---|---|
| Two provinces: NPHM (Iskere and Shengus gneiss) and KMC/Dassu gneiss; reported absent in Kohistan arc (GSP 2010; contested by Ali & Siddique 2026) | Domain weight: NPHM and KMC high; Ladakh/Kohistan arc low but not zero |
| Pegmatites < 10 Ma, sourced from Miocene–Pliocene leucogranite formed by melting of high-grade gneiss (Awais et al. 2022; Laurs et al. 1998) | Proximity to mapped leucogranite. **Data gap: no open leucogranite map.** Proxy: bright, Fe-poor felsic spectral unit plus high-grade gneiss domains. |
| Flat-lying sills in amphibolite–granulite facies gneiss; along shear zones; pockets near antiform crests (Laurs et al. 1998; Ali & Siddique 2026) | Lineament/fracture density; topographic position |
| Muscovite-rich (Al-OH) pegmatite and greisen | ASTER Al-OH index (2.20 µm); S2 not capable |
| Gem pockets only in **zoned** pegmatites (Agheem et al. 2011); only 2 of 10 Stak pegmatites gem-bearing | Not resolvable from orbit, so it caps attainable confidence. Field and mineral-chemistry criteria are given in the Stage 6 programme (muscovite K/Rb, Cs, Mn; Einfalt et al. 1995). |
| Secondary (placer) potential | Drainage downstream of high-favourability catchments (DEM flow accumulation) |

## 6. Limitations carried forward
1. There is no digital geological map. Domains are small-scale, and suture position errors reach 20 km.
2. Occurrence positions are mostly ±1–5 km. Modelling resolution must be ≥ 1 km for supervised tests; the 30 m evidence layers are aggregated with neighbourhood statistics.
3. Records are access-biased, cluster in three districts, and give no information on grade, quality or production.
4. Several key primary sources were not read in full: Mineralogical Record articles (Peters et al. 1985; Blauwet et al. 1997), Kazmi & O'Donoghue (1990), the GSP IR 273 scan (Gilgit–Jaglot–Hanuchal pegmatites, needs OCR) and GSP IR 291 (Hunza–Nagar). They probably hold additional mine names and coordinates. **Recommended purchases/requests are listed in §8.**
5. Mindat coordinates were not collected (automated access is blocked). A Mindat API key would allow cross-checking.

## 7. Next stage (3): satellite processing
- Sentinel-2 snow-minimum composites for 18 tiles, with masks for snow, water, vegetation and terrain shadow.
- Iron-oxide, ferrous, hydroxyl/carbonate ratios and Crosta PCA.
- ASTER SWIR mineral-group indices (Al-OH, Mg-OH/carbonate) over the 44 % of the area it covers.
- DEM and Sentinel-1 lineament extraction.
- An imagery cross-check of the grade A/B coordinates (visible workings and dumps).

## 8. Data that would materially improve the study (for the client to obtain)
| Item | From | Why |
|---|---|---|
| GSP Mineral Map of the Northern Areas (2006) PDF, high resolution | gsp.gov.pk/gb-map/mineral-map-of-gilgit-baltistan-2006/ | Digitise official occurrence symbols |
| GSP Hunza ruby-potential map | gsp.gov.pk/gb-map/ruby-potential-map-of-gb | Official ruby-mine positions |
| Searle & Khan (1996) *Geological Map of North Pakistan* 1:650k (licensed scan) | Oxford / publisher | Regional lithology and contacts; would cut suture error from ~20 km to ~1–2 km |
| GB Mines & Minerals Department licence/lease cadastre | Government of Gilgit-Baltistan | Active mineral titles (needed for the commercial assessment in Stage 5) |
| Mindat API key | mindat.org | Cross-check locality coordinates |

## 9. Key sources (full list in `scripts/occurrences_notes.md` and per row in the CSV)
- Khan, M.A. & Kausar, A.B. (2010) *Gems and Gemmology in Pakistan*. GSP Special Publication. https://gsp.gov.pk/wp-content/uploads/2026/02/Gems-and-Gemmology-in-Pakistan-2010.pdf
- Alam, M. & Cheema, M.A. (1974) Hunza spinel deposits. GSP Information Release 77.
- Gübelin, E.J. (1982) Gemstones of Pakistan: emerald, ruby and spinel. *Gems & Gemology* 18(3):123–139. https://www.gia.edu/doc/Fall-1982-Gems-Gemology-Pakistan-Emerald-Ruby-Spinel.pdf
- Laurs, B.M., Dilles, J.H. & Snee, L.W. (1996) Emerald mineralization and metasomatism of amphibolite, Khaltaro granitic pegmatite–hydrothermal vein system, Haramosh Mountains. *Canadian Mineralogist* 34:1253–1286.
- Laurs, B.M. et al. (1998) Pegmatite genesis and gem-tourmaline pockets, Stak Nala. *Canadian Mineralogist* 36:1–47.
- Garnier, V. et al. (2006, *Can. J. Earth Sci.*; 2008, *Ore Geol. Rev.*) Marble-hosted ruby ages and genesis.
- Agheem, M.H. et al. (2011, *Sindh Univ. Res. J.*; 2014, 2015, *Arab. J. Geosci.*) Shigar pegmatites.
- Awais, M. et al. (2022) *Geological Journal*: Shigar leucogranites, 7–3 Ma.
- Hasterok, D. et al. (2022) New maps of global geological provinces and tectonic plates. *Earth-Sci. Rev.* 231:104069. Data: https://doi.org/10.5281/zenodo.6586972
- Styron, R. & Pagani, M. (2020) The GEM Global Active Faults Database. *Earthquake Spectra* 36(S1).

*Points mark documented localities or their nearest settlements, not deposits. Administrative boundaries imply no position on territorial disputes.*
