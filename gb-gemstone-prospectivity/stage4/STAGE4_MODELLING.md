# Stage 4: Prospectivity modelling (per deposit type)

**Status: EXECUTED.** Every number below comes from scripts in `stage4/scripts/`, run on the Stage 1–3 data. Rasters are 60 m, EPSG:32643, in `stage4/rasters/` (1.2 GB, git-ignored; rebuild with the scripts).
**Run date:** 2026-12-05

## 4.1 Why knowledge-driven models are the primary product

Stage 2–3 left very little training data:

| Deposit model | Usable training sites (unique, grade A–C) | Spatial clusters |
|---|---|---|
| LCT/miarolitic pegmatite (aquamarine, tourmaline, topaz, morganite) | 24 | 5 (Haramosh–Stak, Shigar–Braldu, Hunza–Nagar, Gilgit, Skardu) |
| Marble-hosted ruby/spinel | 13 | 1 (Hunza, ~25 km long) |
| Emerald (Khaltaro type) | 1 | 1 |

The data have further problems:
- Positions are mostly settlement-level (±1–5 km).
- The sites are heavily access-biased (median 0.67 km from a road).
- Stage 3 found **no Sentinel-2 index that discriminates** known sites from their local background (AUC 0.38–0.61).

**Approach taken:**
- The primary models are fuzzy weighted-overlay (knowledge-driven) models built on geological reasoning.
- A supervised model was tested only for pegmatite, the only type with enough sites. It was rejected (§4.4).
- No accuracy figure is quoted without spatial validation.

## 4.2 Evidence layers and weights

Each layer is a fuzzy membership from 0 to 1, defined in `evidence.py` and summarised in `evidence_layers.json`. The weights are in `model_weights.json`.

| Model | Evidence (weight) | Rationale |
|---|---|---|
| **Pegmatite (v20, adopted)** | Domain favourability (0.40); suture proximity (0.35); ASTER felsic signal (Al-OH + TIR quartz) (0.20); lineament density (0.05) | See note below |
| **Ruby/spinel** | Karakoram-domain membership (0.35); proximity to the MKT, the Main Karakoram Thrust (0.35); carbonate/marble evidence (ASTER CLI, Mg-OH/CO3, TIR carbonate; S2 fallback) (0.25); lineaments (0.05) | Hunza rubies sit in amphibolite-facies marbles of the southern Karakoram metamorphic belt, just north of the MKT |
| Ruby/spinel experimental variant | As above, plus ASTER TIR mafic index (0.15) | Strongest single Stage 3 statistic (AUC 0.94), but n = 6 in one cluster; **shown as a variant only** |
| **Emerald** | Mafic–pegmatite contact (0.40); Kohistan/Indian-plate margin (0.25); proximity to the MMT, the Main Mantle Thrust (0.25); lineaments (0.10) | Khaltaro emeralds form where pegmatite/quartz veins cut Cr-bearing mafic/ultramafic rocks along the MMT |

**Pegmatite rationale:**
- Gem pegmatites in GB cluster in the Indian-plate gneisses (Nanga Parbat–Haramosh) and the Karakoram, close to the sutures.
- The domain membership is softened over 20 km because the domain boundaries are uncertain by ±5–20 km.

**Excluded layers:**
- Elevation: it measures access bias, not geology (occurrences sit at a median of about 2,700 m against an AOI median of about 4,240 m).
- Single S2 indices: no discrimination in Stage 3.

## 4.3 Results: capture of known sites (NOT independent validation)

Capture is the share of known sites that have a cell at or above a given percentile within 1 km (`capture_efficiency.csv`). The weights were chosen with knowledge of the literature on these same deposits, so these figures show that the models are consistent with known geology. **They are not predictive accuracy.**

| Model | n | Median percentile | Top 5% | Top 10% | Top 20% | Median rank SD (weight Monte Carlo) |
|---|---|---|---|---|---|---|
| Pegmatite, 10 km domains (superseded) | 24 | 71.5 | 21% | 21% | 33% | 5.7 |
| **Pegmatite, 20 km domains (adopted)** | 24 | 76.4 | 29% | 38% | 46% | (similar) |
| **Ruby/spinel** | 13 | 96.1 | 54% | 77% | 100% | 5.2 |
| Ruby/spinel + TIR mafic (experimental) | 13 | 98.8 | 62% | 85% | 100% | – |
| Emerald | 1 | 99.1 | – | – | – | 4.2 |

**Weight sensitivity:**
- Method: 150 Dirichlet draws centred on the weights, run at 240 m (`pros_*_rank_sd.tif`, `pros_*_prob_top10.tif`).
- Percentile ranks typically move by about 5 points.
- The top-decile belts are therefore robust to reasonable changes in the weights.
- They are **not** robust to errors in the domain and suture geometry, which is the dominant uncertainty.

### Why the pegmatite model misses about half the known sites

The Stak Nala cluster (including grade-A Kaska), Rondu, Tormiq, Alchuri and Mungo all fall inside the "Ladakh arc" polygon of the global Hasterok et al. (2022) compilation, 20–41 km from the derived sutures. Published local geology places Stak in Nanga Parbat–Haramosh gneiss, so the **global domain map is wrong here** at the scale that matters.

I deliberately did **not** move the boundaries to fit the occurrences, because that would be circular. The proper fix is to digitise the 1:650,000 Searle & Khan (1996) geological map of North Pakistan, or the GSP 1:250,000 sheets, and re-run the model. That is Stage 6 recommendation #1.

**Until then:**
- the Shigar–Stak–Rondu corridor should be treated as **favourable on occurrence evidence**, despite its low model score
- Stage 5 ranking carries occurrence evidence as a separate score component, so it is not lost

## 4.4 Supervised test (pegmatite): rejected

**Design** (`supervised.py`):
- 24 positives
- 2,400 background points, matched to the positives' distance-to-road histogram so the model cannot simply learn "near a road" (median road distance 0.67 km for both, against 5.7 km for unmatched random points)
- Features: soft domains, distance to MKT/MMT, Sentinel-2 indices and Crosta components (2 km smoothed), lineament density, slope; ASTER added in one variant
- Validation: five spatial folds (KMeans clusters of the sites, leave one cluster out) compared with ordinary random 5-fold CV

| Scheme | Random Forest | XGBoost | XGBoost + ASTER | Knowledge v20 (no training) |
|---|---|---|---|---|
| Random stratified 5-fold (optimistic) | **0.80** | 0.75 | 0.79 | 0.68 |
| Spatial leave-one-cluster-out | 0.60 (fold range 0.16–0.81) | 0.57 | 0.64 | **0.72** (0.22–1.00) |

**Interpretation:**
- Random CV inflates the machine-learning AUC by about 0.2, the classic symptom of spatial autocorrelation leaking between training and test points.
- Under honest spatial CV, every supervised model does worse than the untrained knowledge model.
- The RF's top features (distance to MKT/MMT, then S2 ferrous/Crosta) say the same thing: tectonic position matters, and the spectral layers add noise.

**Decision:**
- The supervised model is **not used** for ranking.
- `pros_pegmatite_RF_experimental.tif` is kept for transparency only.
- All AUCs come from very few positives per fold (1–8). The fold range is the honest summary.

## 4.5 Data confidence

`confidence_index.tif` combines four inputs:
- 0.35 × Sentinel-2 bare-rock fraction (1 km)
- 0.25 × ASTER coverage (2 km)
- 0.20 × (1 − 2 × domain ambiguity)
- 0.20 × (1 − rank SD / 15)

AOI share by confidence class:

| Class | Share of AOI |
|---|---|
| Low (< 0.4) | 17% |
| Medium (0.4–0.6) | 33% |
| High (> 0.6) | 50% |

**Low-confidence areas:**
- glaciated high ground
- the Hunza ruby belt and Dassu–Braldu, where no usable ASTER exists
- areas along the domain boundaries

**Road network:**
- 10,078 OpenStreetMap ways (about 10,860 km), downloaded 2026-12-05 via Overpass and saved to `roads_osm.gpkg`
- Median distance to the nearest road across GB: 6 km (90th percentile 18.6 km)
- Used for the access-matched sampling here and for the access scoring in Stage 5

## 4.6 Maps

All maps have a UTM grid with lat/lon graticule, scale bar, north arrow, legend, sources and dates.

| File | Content |
|---|---|
| `fig4_1_pegmatite_prospectivity.png` | Pegmatite gems, adopted v20 model, with known pegmatite occurrences by positional grade |
| `fig4_2_ruby_spinel_prospectivity.png` | Ruby & spinel |
| `fig4_3_emerald_favourability.png` | Emerald (qualitative; one known deposit) |
| `fig4_gem_{aquamarine,tourmaline,topaz,morganite}.png` | Per-gem views: shared pegmatite surface, each gem's own documented occurrences |
| `fig4_5_confidence.png` | Data-confidence classes |

## 4.7 Limitations (carried into the final report)

1. **Domain geometry:** the global domain/suture geometry (±5–20 km) dominates every model and is wrong in the Stak–Rondu area.
2. **Separate gem rankings are not possible:**
   - Aquamarine, tourmaline, topaz and morganite share one pegmatite model.
   - Distinguishing them needs pegmatite fractionation data (e.g. Li, Cs, B geochemistry) that no satellite can provide.
3. **Emerald:**
   - The emerald surface is a hypothesis map built from one deposit.
   - The ruby/spinel model is fitted, in effect, to one 25 km cluster. The long extension of its high scores to the SE (Shigar–Kharmang) is extrapolation along the same tectonic belt and is untested.
4. **No ground truth:** none of this has been field-checked. A high score means geologically favourable ground, not a deposit.
