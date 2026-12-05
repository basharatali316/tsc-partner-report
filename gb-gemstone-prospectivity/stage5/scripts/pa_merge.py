import geopandas as gpd, pandas as pd
aoi=gpd.read_file("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage1/gb_aoi.gpkg",layer="aoi").to_crs(32643).geometry.iloc[0]
w=gpd.read_file("dl/wdpa.geojson").to_crs(32643)
w=w.assign(name=w.name_eng,designation=w.desig_eng,source="WDPA (UNEP-WCMC/IUCN Protected Planet), queried 2026-12-05",status_yr=w.status_yr,reported_km2=w.rep_area)[["name","designation","iucn_cat","status_yr","reported_km2","source","geometry"]]
o=gpd.read_file("pa.gpkg").to_crs(32643); o=o[o.name.isin(["Deosai National Park","Qurumber National Park","Lulusar-Dudipatsar National Park"])]
o=o.assign(designation="National Park (NP)",iucn_cat="",status_yr=None,reported_km2=None,source="OpenStreetMap ("+o.osm+"), 2026-12-05; not in WDPA query")[["name","designation","iucn_cat","status_yr","reported_km2","source","geometry"]]
g=pd.concat([w,o],ignore_index=True); g["in_gb_km2"]=(g.intersection(aoi).area/1e6).round(0); g=g[g.in_gb_km2>0]
def cls(d):
    d=str(d)
    if "National Park" in d: return "A: National park - mining expected to be prohibited"
    if "Sanctuary" in d or "Game Reserve" in d: return "B: Wildlife sanctuary/game reserve - restrictions, permission needed"
    return "C: Community-controlled hunting area/other - community consent essential"
g["constraint_class"]=g.designation.map(cls)
g["note"]=""
g.loc[g.name.str.contains("Central Karakuram"),"note"]="WDPA polygon (843 km2) covers only a fraction of the reported 10,558 km2 park; true boundary (Baltoro/Biafo/Hispar/Hushe catchments) NOT available in open data"
g.loc[g.name.str.contains("Khunjerab"),"note"]="WDPA polygon used; OSM polygon differs substantially"
g.to_file("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage5/gb_constraints.gpkg",layer="protected_areas",driver="GPKG")
print(g[["name","designation","in_gb_km2","constraint_class"]].to_string())
