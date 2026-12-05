import geopandas as gpd, numpy as np, rasterio
from rasterio.transform import from_origin
from rasterio.features import rasterize
S1="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage1/gb_aoi.gpkg"
R="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage3/rasters/"
CRS="EPSG:32643"; RES=60
aoi=gpd.read_file(S1,layer="aoi").to_crs(CRS)
x0,y0,x1,y1=aoi.total_bounds; x0=np.floor(x0/RES)*RES-600; y1=np.ceil(y1/RES)*RES+600; x1=np.ceil(x1/RES)*RES+600; y0=np.floor(y0/RES)*RES-600
W=int((x1-x0)/RES); H=int((y1-y0)/RES); T=from_origin(x0,y1,RES,RES)
def aoimask(): return rasterize([(g,1) for g in aoi.geometry],out_shape=(H,W),transform=T,dtype="uint8").astype(bool)
def profile(dtype="float32",count=1,nodata=np.nan):
    return dict(driver="GTiff",width=W,height=H,count=count,dtype=dtype,crs=CRS,transform=T,nodata=nodata,compress="deflate",predictor=2 if dtype!="float32" else 3,tiled=True,blockxsize=512,blockysize=512,BIGTIFF="IF_SAFER")
def write(name,arr,desc=None,dtype="float32",nodata=np.nan):
    arr=np.atleast_3d(arr) if arr.ndim==3 else arr[None]
    with rasterio.open(R+name,"w",**profile(dtype,arr.shape[0],nodata)) as d:
        d.write(arr.astype(dtype))
        if desc:
            for i,s in enumerate(desc,1): d.set_band_description(i,s)
if __name__=="__main__": print(W,H,T)
