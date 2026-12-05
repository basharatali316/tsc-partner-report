# Gilgit-Baltistan Gemstone Prospectivity — Stage 3: Satellite Imagery Processing

**Date:** 2026-12-05 **Status:** Stage 3 complete (of 6) **Analysis grid:** WGS84 / UTM 43N (EPSG:32643), 60 m, 7,979 × 4,512 cells

---

## 1. Summary

All of the following were **executed** on real imagery in this session.
- **Sentinel-2 L2A:** 54 scenes; 3 best distinct snow-minimum dates per tile × 18 tiles; 2020-10-11 to 2025-09-28.
- **ASTER L1T:** 25 scenes considered, 23 used, 2 rejected by automated QC; 2000-07-09 to 2006-07-26.
- **Copernicus 30 m DEM:** 17 tiles.

Outputs: composites, alteration-proxy indices, Crosta PCA, ASTER mineral-group indices, unsupervised spectral units, DEM lineaments and six maps.

**Coverage after masking.** Valid bare-rock pixels make up **60.2 %** of the study area for Sentinel-2. The rest is snow/ice, cloud, water, vegetation or terrain shadow. ASTER SWIR covers **43.6 %**.

**Key findings:**
1. **Lithology is clearly mappable; gem sites are not directly detectable.**
   - The SWIR false-colour composite and ASTER indices show strong, coherent lithological contrasts that follow the suture zones, especially the Nanga Parbat–Haramosh Massif margins and the MKT.
   - But in a controlled test against local background (5–25 km from known sites), **no Sentinel-2 index separates known gem occurrences from surrounding ground** (all p > 0.1, AUC 0.41–0.61).
   - This is the expected physical result: gem pegmatites and marble layers are metres wide, well below 20–60 m pixels.
2. **Known occurrences are strongly biased to low elevation.** Median 2,570–2,890 m against about 4,240 m for local background (AUC 0.09–0.16, p < 10⁻⁶). This reflects where people can work and travel, not geology. **Elevation will be excluded from all models.** Any supervised model given elevation or distance-to-road would "succeed" by learning access.
3. **ASTER thermal indices give the only promising signals.**
   - Pegmatite sites (n = 14): higher TIR quartz (AUC 0.66, p = 0.04) and mafic indices (AUC 0.69, p = 0.013) than local background; weakly higher Al-OH (AUC 0.62, p = 0.11).
   - Ruby sites (n = 6): much higher TIR mafic index (AUC 0.94, p ≈ 5 × 10⁻⁶).
   - Caveats: about 26 tests were run, so none of the pegmatite results survives multiple-testing correction. The 6 ruby points sit in one ~15 km cluster, so they are effectively 1–2 independent observations. These are **hypotheses for Stage 4, not validated predictors.**
4. **Two data-quality problems were found and fixed** (§4):
   - ASTER scene-edge artefacts and a defective 2003-09-11 ASTER pass, now removed by a systematic, logged QC rule.
   - A sign error in the Crosta PCA, corrected and verified.
5. **Imagery check of the published mine coordinates** (10 m chips; §6). No workings are resolvable at 10 m. The Aliabad "mine" coordinate falls inside the village and was downgraded from A to C. Four published points sit on bare slopes or gorges consistent with mine positions.

## 2. Executed versus proposed

| Item | Status |
|---|---|
| Sentinel-2 L2A composites, masks, indices, Crosta PCA, k-means units | **Executed** (`scripts/s2proc.py`, `s2mosaic.py`) |
| ASTER L1T DN → TOA reflectance, SWIR/TIR mineral indices, QC | **Executed** (`scripts/aster.py`) |
| DEM derivatives, illumination, lineament extraction and density | **Executed** (`scripts/dem.py`, `lineaments.py`) |
| Occurrence-vs-background evidence test | **Executed** (`scripts/evidence_test.py` → `evidence_univariate_test.csv`) |
| 10 m imagery check of graded occurrences | **Executed** (`scripts/chips.py`) |
| Maps (6) | **Executed** (`scripts/maps_stage3.py`, `mapkit.py`) |
| Google Earth Engine equivalent of this chain | **Written, NOT executed** (`gee/gb_gem_stage3.js`; no GEE credentials) |
| **Landsat 8/9** processing | **Not executed.** S2 has better spatial resolution and the same band positions. Landsat would add redundancy, not new information, at this stage. |
| **Sentinel-1 SAR** lineaments | **Not executed.** In relief of 5–7 km, C-band SAR suffers severe layover and foreshortening, so the DEM is the more reliable lineament source. S1 remains an option for valley-floor change detection (artisanal mining activity) at target scale. |
| Hyperspectral (EnMAP/PRISMA/EMIT) or WorldView-3 SWIR | **Not available** (tasking/commercial). Recommended for shortlisted targets in Stage 6. |

## 3. Methods

### 3.1 Sentinel-2 L2A
- **Scenes.** For each of the 18 MGRS tiles, the 3 lowest-scoring **distinct dates** in Aug–Oct 2020–2025, where score = cloud % + snow/ice % + 0.5 × no-data %, from Stage 1 metadata. List in `s2_scenes_used.csv`.
  - A first run selected the same date twice for one tile (duplicate catalogue items). This was caught and fixed before final processing.
- **Masking.** Scene Classification Layer classes 4 (vegetation) and 5 (bare) kept. Dropped: shadow (2, 3), water (6), unclassified (7), cloud (8–10) and snow (11).
- **Compositing.** Per-band median of the masked dates at **native 20 m**. 10 m bands were averaged to 20 m. The baseline-05.x boundary offset was already applied by the provider.
- **Indices at 20 m:**
  - ferric B4/B2
  - OH/CO₃ B11/B12
  - ferrous B12/B8A + B3/B4
  - gossan B11/B4
  - NDVI
- **Aggregation to 60 m.** Cell mean, plus the **upper quartile of the 20 m pixels in each cell** (q3 layers). The q3 layers preserve sub-cell anomalies that a mean would dilute.
- **Final valid mask.** At least 0.5 valid dates, NDVI < 0.3, and DEM illumination cos(i) > 0.2 (sun azimuth 155°, elevation 48°).
- **Normalisation.** Robust z-scores (median/MAD) over valid pixels in the study area.
- **Crosta directed PCA:**
  - *Hydroxyl* (B2, B8A, B11, B12): PC4 selected, loadings B11 +0.64, B12 −0.54.
  - *Iron* (B2, B4, B8A, B11): PC4 selected, loadings B4 +0.73, B2 −0.65.
  - Bright = anomaly. Both PCs carry only about 0.5 % of variance, so they are noise-prone.
- **Unsupervised spectral units.** MiniBatch k-means, k = 12, on standardised log-bands plus ferric and OH/CO₃ ratios (600k-pixel training sample, seed 0).
  - Unit 4 (bright VNIR, very dark SWIR) is **residual snow/ice** that the scene classification missed.
  - Units 6 and 11 are very dark surfaces (residual shadow or dark mafic rock).
  - Centroids: `s2_spectral_units_centroids.csv`.

### 3.2 ASTER L1T (VNIR 15 m, SWIR 30 m, TIR 90 m; SWIR functional only before April 2008)
- **Scenes.** 22 primary (cloud < 10 %, Jul–Oct 2000–2008), plus 3 gap-fill scenes (cloud ≤ 25 %, Jun–Nov) over Haramosh, Stak Nala and Chumar Bakhoor. Hunza and Dassu–Braldu have **no usable ASTER SWIR scene** even with relaxed filters.
- **Radiometry:**
  - DN → radiance with per-band unit-conversion coefficients for the gain recorded in each scene's metadata (HGH/NOR/LO1; "LOW" mapped to LO1).
  - Radiance → TOA reflectance using Earth–Sun distance, solar zenith and ESUN.
  - TIR: radiance ratios.
  - **No atmospheric correction**, and **no SWIR crosstalk correction** in L1T, so indices are relative.
- **Masks:**
  - NDSI-type snow mask (B1, B4)
  - NDVI < 0.3
  - dark-pixel mask
  - all bands valid
  - **1.2 km erosion of every scene's edge** (added after QA, §4)
- **Indices:**
  - Al-OH relative band depth RBD6 = (B5 + B7) / 2B6 (muscovite, sericite, clays)
  - Mg-OH/CO₃ RBD8 = (B7 + B9) / 2B8 (chlorite, amphibole, dolomite)
  - Ninomiya calcite index CLI = (B6/B8)(B9/B8)
  - ferric B2/B1
  - TIR carbonate B13/B14, quartz B11²/(B10·B12), mafic B12/B13 (Ninomiya 2005)
- **Normalisation.** Per-scene robust z-scores, averaged across overlapping scenes in the 60 m grid.
- **Automated scene QC.** Reject any scene whose Al-OH, Mg-OH or CLI z-score 99th percentile exceeds 10. **Both scenes of the 2003-09-11 pass were rejected** (Al-OH p99 = 519 and 17). Logged in `aster_scenes_used.csv`.

### 3.3 Terrain and lineaments (Copernicus GLO-30)
- **Terrain.** Mean-resampled to 60 m: elevation 596–8,565 m, mean slope 29.4°. 6.4 % of pixels have cos(i) < 0.2 at late-summer sun angles.
- **Lineament extraction:**
  - Canny edges on hillshades at azimuths 0°, 45°, 90° and 135° (elevation 30°)
  - probabilistic Hough transform (segments ≥ 1.5 km)
  - de-duplication across azimuths (300 m midpoint, 10° strike bins)
  - Result: **23,991 segments, 49,216 km.**
- **Strike.** Two dominant sets: **45–60°** (NE, cross-strike: transverse valleys) and **135–150°** (NW, parallel to the Shyok Suture / Karakoram fault grain in the east).
- **Density.** km/km² within a 2.5 km radius: median 0.51, 95th percentile 1.23. Separate densities for N–S and E–W trending sets.
- **Caveat.** These are *topographic* lineaments, dominated by drainage. They are not field-verified faults, and their density shows **no association with known occurrences** (§5).

## 4. Quality-assurance log (problems found and how they were handled)

| # | Problem | Detection | Fix |
|---|---|---|---|
| 1 | Duplicate S2 date chosen for one tile | Scene list inspection | Selection changed to distinct dates |
| 2 | Crosta PCs inverted (anomalies dark) | Loadings checked against absorption physics | Sign rule corrected; loadings verified |
| 3 | Bright striped ASTER band, 3,975–3,987 km N | Visual check of map | Traced to the overlap zone of along-track scenes; 1.2 km scene-edge erosion added |
| 4 | Band persisted after erosion | Per-scene z diagnostics | Defective 2003-09-11 pass identified (scene z p99 = 27.8; 103 in the strip); systematic QC rule rejects it |
| 5 | Unrecognised ASTER gain label "LOW" | Run crash | Mapped to LO1; unknown labels → NaN, never guessed |
| 6 | Memory kill and transient read errors in parallel S2 runs | Logs | Reads retried; reruns with one worker; finished tiles cached |
| 7 | Residual snow/ice not caught by SCL | Cyan patches in Fig. 3.2; k-means unit 4 | Flagged; unit 4 to be masked in Stage 4 |
| 8 | Ferric anomaly over the Deosai plateau (around 35.0 °N, 75.3 °E) | Fig. 3.3 | Interpreted as alpine soil/meadow, **a false positive**; down-weighted in Stage 4 |
| 9 | Aliabad published "mine" coordinate inside the village | 10 m chip | Downgraded A → C in the Stage 2 database (logged override) |

## 5. Do satellite indicators coincide with known gem sites? (`evidence_univariate_test.csv`)

**Method.** Each layer was averaged within 2 km of each training-eligible occurrence (unique positions, grade A–C). Values were compared (Mann-Whitney U, AUC) against:
- (a) **local background**: 3,000 random valid cells 5–25 km from any occurrence. This controls for region and access.
- (b) **regional background**: 5,000 cells anywhere in the study area more than 5 km from an occurrence.

| Layer | Pegmatite vs local (n = 24; ASTER n = 14) | Ruby/spinel vs local (n = 13; ASTER n = 6) | Reading |
|---|---|---|---|
| S2 OH/CO₃, ferric, ferrous, Crosta hydroxyl and iron (gossan not tested) | AUC 0.41–0.59, all p > 0.1 | AUC 0.38–0.61, all p > 0.1 | **No discrimination** at 20–60 m |
| ASTER Al-OH (RBD6) | AUC 0.62, p = 0.11 | 0.33, p = 0.15 | Weak, consistent with muscovite-bearing hosts; not significant |
| ASTER Mg-OH/CO₃, CLI | 0.36–0.46, n.s. | 0.43–0.48, n.s. | No discrimination. The ruby marbles are thin (1–10 m) and not resolved. |
| ASTER TIR quartz | 0.66, p = 0.04 | 0.76, p = 0.03 | Suggestive only (multiple testing) |
| ASTER TIR mafic | 0.69, p = 0.013 | **0.94, p ≈ 5 × 10⁻⁶** (effectively 1–2 independent sites) | Strongest signal; may map the amphibolite-facies Karakoram Metamorphic Complex host package. **To be tested, not assumed.** |
| Lineament density | 0.40, p = 0.08 (lower) | 0.56, n.s. | No positive association |
| Elevation | **0.16, p ≈ 10⁻⁸** | **0.10, p ≈ 6 × 10⁻⁷** | **Access bias**: excluded from models |

**What this means for the exploration strategy:**
- Satellite data contributes **host-rock and terrane mapping** (where the right rocks are). It does not identify individual gem pockets or veins. Remote sensing can narrow a 69,000 km² region to a short list of host-rock belts. Only field mapping and sampling can find the deposits.
- **Stage 4 design consequence:** the knowledge-driven models will use the remote-sensing layers as lithological evidence with modest weights. The supervised pegmatite test will use only geologically meaningful predictors (no elevation, no distance-to-road) and access-matched background sampling.

## 6. Imagery check of published coordinates (`fig_stage3_occurrence_chips.png`)

Sentinel-2 10 m true-colour chips (3 × 3 km) were made for the 11 grade A/B points and the Khaltaro geocode.
- **No individual workings are resolvable at 10 m.** Artisanal adits and pits are a few metres across.
- **Inside settlements:** Aliabad spinel mine (A, now C) and Dooikar mine (B) fall within irrigated orchards. They are village coordinates, not mines.
- **On bare slopes, gorges or pale banded rock,** consistent with mine positions: Gafinis (A), Saitkutsbul (A, Hasanabad gorge), Kaska (A, Stak Nala) and Dassu (B). The pale bands at Gafinis and Saitkutsbul are consistent with marble, but this is interpretation, not confirmation.
- **Recommendation:** check these points with sub-metre imagery (e.g. Google Earth historical imagery, or commercial Pléiades/WorldView) before any field programme.

## 7. Maps produced (all from real processing; each has a scale bar, north arrow, coordinate grid, legend, sources and dates)

| Figure | File | Content |
|---|---|---|
| 3.1 | `fig3_1_s2_truecolour.png` | S2 true colour, snow-minimum composite |
| 3.2 | `fig3_2_s2_swir_falsecolour.png` | S2 B12-B8A-B3. Lithological contrast; NPHM margins and MKT visible as colour boundaries. |
| 3.3 | `fig3_3_s2_alteration_proxies.png` | S2 OH/CO₃, ferric and ferrous anomalies (z > 2) with known occurrences |
| 3.4 | `fig3_4_aster_mineral_groups.png` | ASTER Al-OH / Mg-OH-CO₃ / calcite (z > 1.5), QC'd mosaic |
| 3.5 | `fig3_5_lineaments.png` | DEM lineaments (> 3 km) and density |
| 3.6 | `fig3_6_spectral_units.png` | k-means spectral units |
| — | `fig_stage3_occurrence_chips.png` | 10 m chips of graded occurrences |

**Observations from the maps** (these are observations; interpretations are labelled as such):
- **Fig. 3.2:**
  - A pink-red belt traces the **western and eastern margins of the NPHM** and the MKT in Hunza–Nagar.
  - The Kohistan arc appears in greens.
  - *Interpretation:* the lithological change across the suture zones is resolvable, so Stage 4 can tighten the ±20 km suture positions locally.
- **Fig. 3.3:**
  - High ferrous index across the NPHM and parts of Kohistan. *Interpretation:* mafic and amphibolite lithologies.
  - Ferric highs on the Deosai plateau. *Interpretation:* soil/meadow, a false positive.
  - Isolated OH/CO₃ highs in upper Hunza/Shimshal and western Ghanche.
- **Fig. 3.4:**
  - Al-OH highs along the MKT in Ghizer.
  - Mg-OH + calcite highs north of the Shyok Suture in Shigar–Braldu. *Interpretation:* Karakoram metasediments and marble.
  - Widespread Mg-OH in the Ladakh arc of Skardu–Kharmang. *Interpretation:* chlorite/amphibole in arc rocks, not carbonate.

## 8. Raster deliverables (`rasters/`, 60 m GeoTIFF, EPSG:32643; kept out of git because of size — 742 MB)
- `s2_composite_6band_60m.tif`, `s2_valid_mask_60m.tif`
- `s2_{ferric,ohco3,ferrous,gossan}_z.tif` and `_zq3.tif`
- `s2_crosta_{hydroxyl,iron}.tif`, `s2_spectral_units_k12.tif`
- `aster_{alohRBD6,mgohRBD8,calciteCLI,ferric,carbTIR_CI,quartzTIR_QI,maficTIR_MI}_z.tif`, `aster_*_zq3.tif`, `aster_scene_count.tif`
- `dem_copernicus_60m.tif`, `slope_deg_60m.tif`, `cos_illumination_60m.tif`, `hillshade_4az_60m.tif`
- `lineament_density_{km_per_km2,ns,ew}.tif`; vectors in `lineaments_dem.gpkg`

## 9. Next stage (4): prospectivity models
1. Build evidence layers from Stage 2 (domains, fuzzy distance to sutures, literature controls) and Stage 3 (lithological indices, with the false positives masked).
2. Build three knowledge-driven fuzzy-logic models:
   - LCT pegmatite (aquamarine, tourmaline, topaz, morganite)
   - marble-hosted ruby/spinel
   - Khaltaro-type emerald
3. Run an **experimental** supervised pegmatite model:
   - Random Forest / XGBoost, geological predictors only
   - access-matched background
   - spatial block cross-validation
   - reported against the knowledge-driven baseline
4. Produce per-gem prospectivity maps and an uncertainty map.

## 10. References (methods)
- Crósta, A.P. & Moore, J.McM. (1989) Enhancement of Landsat TM imagery for residual soil mapping (directed PCA).
- Ninomiya, Y. (2003) A stabilized vegetation index and several mineralogic indices defined for ASTER VNIR and SWIR data. *IGARSS 2003*.
- Ninomiya, Y., Fu, B. & Cudahy, T.J. (2005) Detecting lithology with ASTER multispectral thermal infrared data. *Remote Sens. Environ.* 99:127–139.
- Rowan, L.C. & Mars, J.C. (2003) Lithologic mapping with ASTER: relative band depths. *Remote Sens. Environ.* 84:350–366.
- van der Meer, F.D. et al. (2014) Potential of ESA's Sentinel-2 for geological applications. *Remote Sens. Environ.* 148:124–133.
- ASTER User Handbook v2 (unit-conversion coefficients, ESUN). NASA JPL.
- Data: Sentinel-2 L2A (ESA Copernicus) via https://earth-search.aws.element84.com/v1 ; ASTER L1T, Copernicus DEM GLO-30 via https://planetarycomputer.microsoft.com/api/stac/v1
