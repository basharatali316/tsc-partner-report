# Baltistan-only field waypoints (Skardu, Shigar, Ghanche, Kharmang)

**Status: EXECUTED.** Generated 2026-12-05 by `final/scripts/fetch.py` (`SEL=baltistan`), `waypoints.py` and `baltistan.py`.

## What was run

- **Targets covered:** all 38 study targets located in Baltistan's four districts. Roundu falls within Skardu in geoBoundaries 2019.
- **Input data:** a 20 m Sentinel-2 L2A and Copernicus DEM cube was fetched for every target (34 new cubes). The scenes are the best August–October image from 2020–2025.
- **Waypoints:** generated with the same A/B/C method as the GB-wide atlas.
- **Relaxed limits for high ground:** many Baltistan targets sit at 4,000–5,200 m, so the limits were widened:

  | Limit | GB-wide atlas | Baltistan run |
  |---|---|---|
  | Highest stream sample site | 4,300 m | 4,800 m |
  | Highest outcrop point | 4,500 m | 5,000 m |
  | Longest walk-in | 3–4 km | 8 km |

  Every point that needed the relaxed limits is flagged in `access_note` (`HIGH` or `REMOTE`).
- **Clipping:** points are clipped to the Baltistan district polygons.
- **Duplicates removed:** B/C points closer than 300 m to each other from overlapping targets were removed. Each greenfield target (G…) lies on the same ground as a ranked target (T…), and its points are listed under that ranked target.
- **Status of each point:**
  - `DOCUMENTED`: a published record.
  - `near a documented record`: within 2 km of a grade A–D occurrence.
  - `UNDOCUMENTED`: more than 2 km from any grade A–D occurrence.

## Results

| District | Documented | Near a record | Undocumented | Total |
|---|---|---|---|---|
| Shigar | 8 | 3 | 92 | 103 |
| Ghanche | 3 | 1 | 67 | 71 |
| Skardu | 3 | 2 | 5 | 10 |
| Kharmang | none | none | none | 0 |
| **Total** | **14** | **6** | **164** | **184** |

- **Kharmang:** the models produced no target in the district (low pegmatite and ruby scores), so it has no waypoints.
- **Targets with no waypoints:** GB-T055, GB-T092, GB-T094, GB-G03-RS and GB-G11-PG. These are glaciated and have median elevations above 4,950 m, so no stream site or bare-rock outcrop passed the filters.

## Files

| File | Content |
|---|---|
| `GB_BALTISTAN_field_atlas.pdf` | An overview map with a target table, then one image page per target with a coordinate table and status column |
| `GB_BALTISTAN_waypoints.{csv,gpx,kmz,gpkg}` | All 184 points (the GPKG also holds the sample catchments) |
| `GB_BALTISTAN_waypoints_UNDOCUMENTED.{csv,gpx,kmz,gpkg}` | The 164 undocumented points only |

## Caveats

- Waypoints are places to **look and sample**. They are not detected deposits: Sentinel-2 cannot see gem host rock directly (see the parent README).
- **Ruby/spinel belt targets** (most of the Shigar and Ghanche T05x–T09x and G targets):
  - They are an extrapolation of the Hunza marble belt along the MKT suture.
  - The suture's position is uncertain by 15–20 km.
  - Field them as a test of the hypothesis.
- **Central Karakoram National Park:** most of Shigar and Ghanche may lie inside it, and its boundary is not available. Confirm park status with the GB Wildlife & Parks Department before any visit.
- **Licensing and consent:** the GB mineral licensing rules (Mining Concession Rules 2016) apply. Gemstone leases are open to Pakistani nationals only. Community consent is required.
- **Access:** `HIGH` points (above 4,300 m) are workable in July–September only. `REMOTE` points need an off-road walk-in of more than 3–4 km.
