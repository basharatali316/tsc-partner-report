# Field waypoints: exact GPS points to visit (5 Dec 2026)

This folder lists **243 GPS waypoints** inside the 20 Priority-1 targets and the 9 road-side test targets. Each has latitude and longitude (WGS84), elevation, distance to the nearest road, and the road point to start walking from.

| File | Use |
|---|---|
| `GB_field_waypoints.gpx` | Load into a handheld GPS or a phone app (Gaia GPS, OsmAnd, Organic Maps, Garmin) |
| `GB_field_waypoints.kmz` | Google Earth: waypoints plus the catchment of each sample site |
| `GB_field_waypoints.csv` / `.gpkg` | Tables and GIS layers |
| `GB_field_atlas_waypoints.pdf` | One page per target: Sentinel-2 image, drainage, roads, numbered waypoints and a coordinate table |

## Waypoint types

**A: documented locality (42)**
- Where gems have actually been recorded.
- Seven are published mine or locality coordinates (about ±100 m to ±1 km): Gafinis, Saitkutsbul, Dongat, Dooikar, Bajoring, Murang/Dagan Das and Muhammadabad (ruby/spinel, Hunza). Shengus and Dassu are published pegmatite localities (aquamarine and topaz).
- Grade C points are settlement-level (±1–5 km). Treat them as "ask locally and search the surrounding slopes".

**B: stream / float sample site (115)**
- Each point is on a drainage channel derived from the 30 m DEM, just downstream of a catchment that drains the highest-scoring ground of the target.
- At each point:
  1. Pan 10–20 kg of stream gravel for heavy and gem minerals (beryl, tourmaline, topaz, corundum, spinel).
  2. Inspect boulders for pegmatite, marble or vein fragments.
- Positive grains or float mean "walk up this catchment". Its outline is in the KMZ and the atlas.
- This is how pegmatite and marble gem fields are traced in practice.

**C: outcrop inspection point (86)**
- Centre of at least 1 ha of exposed bedrock: snow- and vegetation-free on Sentinel-2, on a 25–50° slope, below 4,500 m, in the highest-scoring ground and within 3 km of a road.
- What to look for is given per gem model: pale pegmatite dykes; white marble bands with phlogopite; vein contacts with dark amphibolite.

## What these points are NOT

They are **not** detected gem deposits. I tested whether Sentinel-2 (10–20 m) can pick out the actual host rock at the known mines; scripts and results are in `../scripts/calib*.py` and `../scripts/calibration.csv`.

**Test result:** at the 8 published mine and locality coordinates (A/B grade), compared with random spots in the same scene, the share of random spots scoring lower was:
- marble/carbonate indices: 0.48–0.64 (0.5 = no signal)
- pegmatite (Shengus): 0.24–0.39

**What that means:**
- Free satellite data **cannot** pinpoint gem-bearing rock at mine scale.
- Gem pockets and marble lenses are metres across. Exact gem locations can only come from field work, or from high-resolution SWIR imagery (WorldView-3, 3.7 m), which is recommended in the main report.

**How the waypoints were chosen instead:**
- known gem records
- drainage logic
- exposed bedrock
- the Stage 4 model score
- access

**Caveat for the Hunza ruby belt:** nearly the whole area scores high there. The B points in that belt are therefore spread by drainage rather than ranked by evidence.

## Before visiting

1. Check licence status (GB Mines & Minerals portal), Central Karakoram NP status and community consent.
2. Many A points are working artisanal mines on community land. Visit with local permission and a guide.
3. Elevations are from Copernicus DEM GLO-30. Roads are from OpenStreetMap (2026-12-05) and may include tracks that are impassable to vehicles.
