# Gilgit-Baltistan Gemstone Prospectivity — Stage 1: Data Availability Assessment

**Date:** 2026-12-05 **Status:** Stage 1 complete (of 6) **CRS:** WGS84 (EPSG:4326) for delivery; UTM 43N (EPSG:32643) for analysis

---

## 1. What was actually executed in this stage

Everything in this table was run in this session against live public catalogues. No imagery has been processed into spectral products yet; that is Stage 3.

| Action | Result |
|---|---|
| Built the study-area polygon from geoBoundaries PAK ADM2 (10 GB districts) | 69,040 km², bounds 72.540–77.815 °E, 34.572–37.004 °N → `gb_aoi.gpkg` |
| Queried Sentinel-2 L2A (Element 84 Earth Search STAC), Aug–Oct 2020–2025, cloud < 15 % | **1,744** candidate scenes across **18** MGRS tiles |
| Ranked every scene by cloud + snow/ice + 0.5 × no-data, from scene metadata | Best 3 per tile → `scene_inventory_selected.csv`; all → `s2_all_candidates_aug_oct_2020_2025.csv` |
| Queried Landsat 8/9 Collection 2 L2 (Microsoft Planetary Computer), Aug–Oct 2021–2025, cloud < 10 % | **190** scenes, 15 WRS-2 path/rows |
| Queried ASTER L1T with SWIR, Jul–Oct 2000–Mar 2008, cloud < 10 % | **22** scenes, covering **43.7 %** of the AOI |
| Queried Sentinel-1 RTC (Planetary Computer), Aug–Sep 2025 | **89** scenes, ascending and descending |
| Queried Copernicus DEM GLO-30 | **15** tiles, full coverage |
| Queried USGS MRDS (mineral deposit database) for the AOI bounding box | 2 records, neither of them gemstones. **Not usable as training data.** |
| Probed geology sources (Macrostrat, GSP site, USGS, PANGAEA) | No open, vector, ≥1:250k geological map of GB exists (see §3) |
| Rendered the coverage map from the real catalogue footprints | `fig_stage1_data_coverage.png` |

Scripts that reproduce every number: `scripts/probe.py`, `probe2.py`, `inventory.py`, `covmap.py`.

## 2. Satellite and terrain data: available and accessible

| Dataset | Resolution | Bands relevant to gem exploration | Coverage of GB | Access (verified) |
|---|---|---|---|---|
| **Sentinel-2 L2A** (ESA) | 10 m (B2–4, B8); 20 m (B5–7, B8A, **B11, B12**) | VNIR iron-oxide ratios; B11/B12 for broad hydroxyl/carbonate; NDSI for snow masking | 100 %, 18 tiles; best-scene snow/ice median 6.5 % (range 0.9–36 %) | https://earth-search.aws.element84.com/v1 (no login) |
| **Landsat 8/9 OLI C2 L2** (USGS) | 30 m | Same as S2 at coarser resolution; independent cross-check | 100 % | https://planetarycomputer.microsoft.com/api/stac/v1 (no login) |
| **ASTER L1T** (NASA/METI) | 15 m VNIR, **30 m SWIR (6 bands)**, 90 m TIR | **The only free sensor with enough SWIR bands to separate Al-OH (muscovite/sericite), Mg-OH (chlorite, amphibole), carbonate (marble) and quartz (TIR).** Directly relevant to pegmatite, marble-ruby and emerald-schist settings. | 43.7 % at the strict filter. SWIR detector failed April 2008, so no newer scenes. | Planetary Computer `aster-l1t` (no login) |
| **Sentinel-1 RTC** (ESA) | 10 m, C-band VV/VH | Structural lineaments independent of illumination and snow; surface roughness | 100 %, both look directions | Planetary Computer `sentinel-1-rtc` |
| **Copernicus DEM GLO-30** | 30 m | Hillshade lineaments, slope, illumination/shadow modelling, drainage, access | 100 % | Planetary Computer `cop-dem-glo-30` |
| ESA WorldCover 2021 | 10 m | Snow/ice, water, vegetation, built-up masks | 100 % | Planetary Computer |
| MODIS MOD10A2 snow | 500 m | Choosing the snow-minimum date, per year | 100 % | Planetary Computer |

**Datasets the brief named that are not freely obtainable at useful resolution:**
- *Hyperspectral* (EnMAP, PRISMA, EMIT). EMIT is optimised for arid mineral dust and covers ≤ 52 °N, but its GB coverage is patchy. EnMAP and PRISMA need registration and tasking. **Not acquired. Recommended for Stage-2 commercial follow-up on shortlisted targets.**
- *WorldView-3 SWIR* (8 SWIR bands at 3.7 m) is commercial. It is the best-in-class option for pegmatite and alteration mapping on a few shortlisted 100 km² blocks.
- *Google Earth Engine* is not reachable from this environment (no credentials). Equivalent GEE code will be supplied as a deliverable so a client can rerun the analysis there.

### What the coverage map shows (Figure 1)
- **Least snow** (< 2 % in the best scene): Diamer, southern Astore, Skardu–Kharmang and Rondu tiles (43SCU, 43SDU, 43SEU, 43SCV). These are the Indus, Astore and Shyok valley corridors and the Kohistan–Ladakh arc. Spectral data here will be the most complete.
- **Moderate snow** (5–20 %): Ghizer, Gilgit, Nagar, lower Hunza and lower Shigar.
- **Most snow** (20–36 %): upper Hunza/Shimshal (43SEA), Baltoro–Hushe/Masherbrum (43SFV) and Siachen-facing Ghanche (43SGU). Permanent ice is a **hard limit**: no optical or SWIR sensor sees bedrock under glaciers. These areas will be scored on geology and DEM structure only, with lower confidence.
- **ASTER SWIR** covers western GB (Ghizer–Gilgit–Diamer) and a central strip (Shigar–Skardu–Kharmang). It does **not** cover Hunza–Nagar, Haramosh–Stak or most of Astore. In those gaps, mineral-group mapping falls back to Sentinel-2's 2-band SWIR, which cannot separate muscovite from chlorite from calcite. This is a real loss of discrimination exactly where some key gem districts sit. Relaxing the filter (cloud < 20 %, Jun–Nov) will be tested in Stage 3.

## 3. Geological data: the critical gap

| Source | What exists | Usability |
|---|---|---|
| Macrostrat / GSC world geology (Chorlton 2007) | Global polygons, "tiny" scale. The AOI test point returned only "Mesozoic-Cenozoic sedimentary rocks". | **Too coarse.** It would mislabel the Karakoram batholith and Kohistan arc. Context only. |
| Geological Survey of Pakistan (gsp.gov.pk) | Published PDF quadrangle maps and reports: e.g. Sumal 42 H/11 (Ghizer, 2023); Kar Gah 43 I/1 and Kiner Gah 43 I/2 (1999); *Geology and pegmatites of the Gilgit–Jaglot–Hanuchal area*; *Geology and geochemistry of part of Hunza area*; *Gems and Gemmology in Pakistan* (2010) | **Partial, raster PDFs only.** Must be georeferenced and digitised by hand. Covers only a fraction of GB. Some reports are listed as titles without downloadable maps. |
| USGS OFR 75-273, *Geology of the Gilgit–Hispar area* (1975) | 1:250k plate | Public domain; can be georeferenced |
| Searle & Khan (1996), *Geological Map of North Pakistan*, 1:650,000 | The standard regional compilation: MKT, MMT, Karakoram batholith, Nanga Parbat–Haramosh massif, Kohistan arc units | Copyright, paper/scan only. **The single most valuable regional layer.** Licensed use or digitisation needed. |
| Le Fort & Gaetani 1:250k/1:100k (Karakoram); Ahmad, Jan & Drüppel (2025, *J. Maps*) 1:50k (Kohistan) | Detailed sheets | Journal of Maps content is typically open access (check licence); others copyright |
| GEM Global Active Faults; HimaTibetMap | Open fault vectors | Accessible (raw.githubusercontent.com returned 200). To be downloaded in Stage 2. |

**Consequence:** there is no machine-readable lithology layer for GB. The lithological evidence in the model will come from (a) the regional structural framework (suture zones and the Nanga Parbat massif), digitised at coarse but defensible scale from published maps, plus (b) remote-sensing lithological discrimination. This is a major source of uncertainty and will be carried explicitly into confidence ratings.

## 4. Known gemstone occurrences: the training-data problem

- **USGS MRDS has no gemstone records for GB.** Mindat's API needs a personal key (it returned HTTP 401). Mindat locality pages are often approximate (village or valley centroids), so they would need positional grading anyway.
- Literature names the main districts but rarely gives mine coordinates: Shigar/Braldu/Dassu pegmatites (aquamarine, tourmaline, topaz); Hunza marble belt (ruby, spinel); Khaltaro (emerald, pegmatite–amphibolite contact); Haramosh/Stak/Shengus/Bulachi (aquamarine, tourmaline); Gilgit–Jaglot–Hanuchal pegmatites. Sources: GIA *Gems & Gemology* (Gübelin 1982; Gem News 2018); Laurs, Dilles & Snee (1996, *Can. Mineral.*); Agheem et al. (2014, *Arab. J. Geosci.*); Kazmi et al. (1985).
- **Expected outcome:** a few tens of occurrence points for pegmatite gems, fewer than ~15 for marble-hosted ruby/spinel, and **1–3 for emerald** (Khaltaro is the only documented pegmatite-hosted emerald in Pakistan). Positional accuracy will mostly be valley-scale (±1–5 km), and points are clustered along the Karakoram Highway and roads (a heavy access bias).

**Methodological decision this forces (as the brief requires):**
- **Emerald, ruby, spinel:** knowledge-driven models only (fuzzy-logic / weighted multi-criteria analysis with published weights). A supervised model on so few points would only be memorising them.
- **Pegmatite gems (aquamarine, tourmaline, topaz, morganite):** knowledge-driven baseline, *plus* an experimental Random Forest/XGBoost trained on graded occurrences with access-bias-matched background sampling and **spatial block cross-validation**. It is reported only if it beats the baseline on held-out blocks; otherwise it is reported as a failed test.

## 5. Technical constraints confirmed

| Constraint | Status | Mitigation planned |
|---|---|---|
| Compute and storage | 61 GB free; full 20 m S2 processing of 18 tiles is feasible | Process by tile in UTM 43N; deliver 20 m and 100 m products |
| Topographic shadow (relief > 5 km) | Severe; affects ratios on north-facing slopes | Illumination mask from DEM and sun geometry per scene; band ratios (partly shadow-invariant); exclude cos(i) < 0.2 |
| Snow/glacier | 0.9–36 % per tile even in the best scene | NDSI + WorldCover masks; multi-date medoid composite; masked pixels flagged "no evidence", not "low prospectivity" |
| Vegetation | Minor (irrigated valley floors) | NDVI mask > 0.3 |
| Atmosphere | S2/Landsat L2 are already surface reflectance; ASTER L1T is radiance only | Dark-object subtraction for ASTER; ratio-based indices |
| Sensor mismatch (10/20/30 m) | — | Resample evidence layers to a common 30 m grid for modelling |

## 6. Plan for the remaining stages

| Stage | Content | Output |
|---|---|---|
| **2. Geology and occurrence compilation** | Literature mining for gem localities with positional-accuracy grades (A ≤ 250 m … D valley-scale); download fault databases; georeference the GSP/USGS PDFs that are available; digitise the regional tectonic framework | `known_occurrences.csv/gpkg`, structural layers, Figure: known-occurrence map |
| **3. Satellite processing** | S2 snow-minimum composites for 18 tiles; masks; iron-oxide, ferrous, hydroxyl/carbonate ratios; PCA (Crosta); ASTER SWIR mineral indices (Al-OH, Mg-OH/carbonate, ferric); DEM hillshade + S1 lineament extraction and density | GeoTIFFs; RGB/SWIR composite maps; alteration and lineament maps |
| **4. Prospectivity modelling** | Separate models: (a) pegmatite beryl–tourmaline–topaz; (b) marble-hosted ruby/spinel; (c) emerald (pegmatite/vein–mafic/ultramafic contact); spatial CV where applicable | Per-gem prospectivity rasters and maps |
| **5. Targets** | Exploration-zone division of all GB; top-20 ranking with transparent scores; per-gem rankings | CSV/XLSX, KML, GeoPackage target database; ranked target map |
| **6. Report** | Investor-grade report: commercial assessment, licensing (GB Mineral Policy / Mines & Minerals Dept.), next-stage programme and budget; GEE scripts | Final report (PDF/HTML) |

## 7. Data sources and links
- Sentinel-2 L2A: https://earth-search.aws.element84.com/v1 (collection `sentinel-2-l2a`); Copernicus licence
- Landsat C2 L2, ASTER L1T, Sentinel-1 RTC, Copernicus DEM, WorldCover, MODIS snow: https://planetarycomputer.microsoft.com/api/stac/v1
- geoBoundaries gbOpen PAK ADM2/ADM3: https://www.geoboundaries.org (2019 boundaries; newer districts such as Roundu, Gupis-Yasin, Darel and Tangir are not separate polygons)
- USGS MRDS: https://mrdata.usgs.gov/mrds/
- GSP reports: https://gsp.gov.pk (e.g. https://gsp.gov.pk/wp-content/uploads/2026/02/42_H_11-1.pdf; https://gsp.gov.pk/report/geology-and-pegmatites-of-the-gilgit-jaglot-hanuchal-area-gilgit-district-northern-areas-pakistan/; https://gsp.gov.pk/wp-content/uploads/2026/02/Gems-and-Gemmology-in-Pakistan-2010.pdf)
- USGS OFR 75-273: https://pubs.usgs.gov/publication/ofr75273
- Laurs et al. 1996 (Khaltaro): https://www.usgs.gov/publications/emerald-mineralization-and-metasomatism-amphibolite-khaltaro-granitic-pegmatite
- Gübelin 1982 (Hunza ruby/spinel): https://www.gia.edu/doc/Fall-1982-Gems-Gemology-Pakistan-Emerald-Ruby-Spinel.pdf
- GIA Gem News 2018 (aquamarine): https://www.gia.edu/gems-gemology/spring-2018-gemnews-aquamarine-from-pakistan
- Macrostrat API: https://macrostrat.org/api

*Boundary note: administrative polygons are used only to define the study area and imply no position on any territorial dispute.*
