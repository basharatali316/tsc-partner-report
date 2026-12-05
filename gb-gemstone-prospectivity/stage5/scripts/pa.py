import json, geopandas as gpd, numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union
d=json.load(open("dl/pa.json"))["elements"]
NAMES={17007574:"Deosai National Park",17094658:"Lulusar-Dudipatsar National Park",17096095:"Saiful Muluk National Park",17096127:"Broghil National Park",
 17096213:"Qurumber National Park",17100149:"Khunjerab National Park",17633977:"Shandur-Handrap National Park",18897158:"Wakhan National Park (Afghanistan)"}
rows=[]
for e in d:
    lines=[]
    if e["type"]=="way": lines=[LineString([(p["lon"],p["lat"]) for p in e["geometry"]])]
    else:
        for m in e.get("members",[]):
            if m.get("geometry") and m.get("role","outer") in ("outer",""): lines.append(LineString([(p["lon"],p["lat"]) for p in m["geometry"] if p]))
    polys=list(polygonize(unary_union(lines))) if lines else []
    if not polys: continue
    t=e.get("tags",{})
    rows.append(dict(osm=f'{e["type"]}/{e["id"]}',name=NAMES.get(e["id"],t.get("name:en") or t.get("name") or "unnamed protected_area"),tags=json.dumps(t,ensure_ascii=False)[:250],geometry=unary_union(polys)))
g=gpd.GeoDataFrame(rows,crs=4326).to_crs(32643)
aoi=gpd.read_file("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage1/gb_aoi.gpkg",layer="aoi").to_crs(32643).geometry.iloc[0]
g["area_km2"]=(g.area/1e6).round(0); g["in_gb_km2"]=(g.intersection(aoi).area/1e6).round(0)
print(g[["osm","name","area_km2","in_gb_km2","tags"]].to_string())
g[g.in_gb_km2>0].to_file("pa.gpkg",layer="protected_areas_osm")
