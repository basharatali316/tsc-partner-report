"""Fetch Sentinel-2 L2A (10/20 m) + Copernicus DEM 30 m cubes for each field target, on a 20 m UTM grid."""
import os, sys, numpy as np, pandas as pd, geopandas as gpd, rasterio, pystac_client, time
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",AWS_NO_SIGN_REQUEST="YES",GDAL_HTTP_MAX_RETRY="5",GDAL_HTTP_RETRY_DELAY="3")
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"
D=pd.read_csv(P+"final/GB_gem_targets_database.csv")
G=gpd.read_file(P+"final/GB_gem_targets.gpkg",layer="targets")
if os.environ.get("SEL")=="baltistan": sel=G[G.District.isin(["Skardu","Shigar","Ghanche","Kharmang"])].copy()   # Baltistan division
else: sel=G[G["Top-20 rank"].notna()|G["Recommendation"].str.startswith("LOW-COST")].copy()
es=pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
os.makedirs("cubes",exist_ok=True)
def s3(h): return h.replace("s3://copernicus-dem-30m/","https://copernicus-dem-30m.s3.amazonaws.com/")
for _,r in sel.iterrows():
    out=f"cubes/{r['Target ID']}.npz"
    if os.path.exists(out): continue
    x0,y0,x1,y1=r.geometry.buffer(1000).bounds; x0=np.floor(x0/20)*20; y1=np.ceil(y1/20)*20
    W=int(np.ceil((x1-x0)/20)); H=int(np.ceil((y1-y0)/20)); T=from_origin(x0,y1,20,20)
    c=gpd.GeoSeries([r.geometry.centroid],crs=G.crs).to_crs(4326).iloc[0]
    its=list(es.search(collections=["sentinel-2-l2a"],intersects={"type":"Point","coordinates":[c.x,c.y]},datetime="2020-08-01/2025-10-31",query={"eo:cloud_cover":{"lt":10}},max_items=100).items())
    its=[i for i in its if i.datetime.month in (8,9,10)]
    its.sort(key=lambda i:(i.properties.get("s2:snow_ice_percentage",99)+2*i.properties["eo:cloud_cover"]+0.5*i.properties.get("s2:nodata_pixel_percentage",0)))
    it=its[0]; cube={}
    for b,res in [("blue",10),("green",10),("red",10),("nir",10),("swir16",20),("swir22",20),("scl",20)]:
        for k in range(4):
            try:
                with rasterio.open(it.assets[b].href) as s:
                    dst=np.zeros((H,W),"float32")
                    reproject(rasterio.band(s,1),dst,dst_transform=T,dst_crs=G.crs,resampling=Resampling.nearest if b=="scl" else Resampling.average,dst_nodata=0)
                cube[b]=dst; break
            except Exception as e: print("retry",b,str(e)[:60]); time.sleep(5)
    dem=np.full((H,W),np.nan,"float32")
    for d in es.search(collections=["cop-dem-glo-30"],bbox=gpd.GeoSeries([r.geometry.buffer(1000)],crs=G.crs).to_crs(4326).total_bounds.tolist()).items():
        with rasterio.open(s3(d.assets["data"].href)) as s:
            tmp=np.full((H,W),np.nan,"float32"); reproject(rasterio.band(s,1),tmp,dst_transform=T,dst_crs=G.crs,resampling=Resampling.bilinear,dst_nodata=np.nan)
            dem=np.where(np.isfinite(tmp),tmp,dem)
    np.savez_compressed(out,**cube,dem=dem,transform=np.array(T)[:6],scene=it.id,date=str(it.datetime.date()),snow=it.properties.get("s2:snow_ice_percentage",-1),cloud=it.properties["eo:cloud_cover"])
    print(r["Target ID"],it.id,str(it.datetime.date()),W,H,flush=True)
