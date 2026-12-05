# Final deliverables: Gilgit-Baltistan gemstone prospectivity (5 Dec 2026)

| File | Content |
|---|---|
| `GB_Gemstone_Prospectivity_Report.pdf` | Investor report, 12 sections, with maps (PDF built from the `.md` source) |
| `GB_GEMSTONE_PROSPECTIVITY_REPORT.md` | Report source (images linked from the stage folders) |
| `GB_gem_targets_database.xlsx` / `.csv` | Target database: fields required by the brief plus the per-target commercial assessment; also per-gem top-10, zones, occurrences, scoring scheme |
| `GB_gem_targets.gpkg` | Layers `targets`, `exploration_zones`, `known_occurrences`, `protected_areas` |
| `GB_gem_targets.kmz` | Google Earth: Top-20, other ranked targets, greenfield targets, known occurrences |
| `rasters/*.tif` | 240 m cloud-optimised GeoTIFFs: prospectivity percentiles (3 models), data confidence, weight-sensitivity rank SD (uint8, 255 = nodata) |
| `field_waypoints/` | **243 exact GPS waypoints** (GPX/KMZ/CSV) and a 29-page field atlas: documented localities, stream/float sample sites and outcrop inspection points for the Priority-1 and road-side targets (see its README) |
| `scripts/` | Database, raster packaging and PDF build scripts |

**Earlier stages:** the stage reports and all processing scripts are in `../stage1`–`../stage5`. The full-resolution rasters are git-ignored and can be rebuilt from the stage scripts.

**Status:** desk study. All analyses were executed on real public data. Nothing has been verified in the field.
