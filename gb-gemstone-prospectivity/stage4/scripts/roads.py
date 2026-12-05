import json, numpy as np, geopandas as gpd, rasterio
from shapely.geometry import LineString
from rasterio.features import rasterize
from scipy import ndimage
import grid
S="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage4/"
els=json.load(open("dl/roads_tiles.json"))+json.load(open("dl/roads_refetch.json"))
seen=set(); rows=[]
for e in els:
    if e["id"] in seen or "geometry" not in e: continue
    seen.add(e["id"]); g=[(p["lon"],p["lat"]) for p in e["geometry"] if p]
    if len(g)>1: rows.append(dict(osm_id=e["id"],highway=e["tags"].get("highway"),name=e["tags"].get("name"),geometry=LineString(g)))
g=gpd.GeoDataFrame(rows,crs=4326).to_crs(grid.CRS)
aoi=gpd.read_file("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage1/gb_aoi.gpkg",layer="aoi").to_crs(grid.CRS)
g=g[g.intersects(aoi.buffer(20000).iloc[0])]
g["length_km"]=g.length/1e3
g.to_file(S+"roads_osm.gpkg",layer="roads_osm_2026",driver="GPKG")
print(len(g),"ways;",g.groupby("highway").length_km.sum().round(0).to_dict())
r=rasterize(((geom,1) for geom in g.geometry),out_shape=(grid.H,grid.W),transform=grid.T,all_touched=True,dtype="uint8")
d=ndimage.distance_transform_edt(r==0)*grid.RES/1e3
m=grid.aoimask(); grid.R=S+"rasters/"; grid.write("dist_road_km.tif",np.where(m,d,np.nan).astype("float32"))
print("AOI dist km pct 50/90/99:",np.nanpercentile(d[m],[50,90,99]).round(1))
