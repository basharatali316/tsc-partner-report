"""Sentinel-2 L2A: per-tile masked median composite of the 3 best Aug-Oct scenes (Stage 1 ranking),
computed at native 20 m, then aggregated to the 60 m common grid (EPSG:32643)."""
import os, sys, time, numpy as np, pandas as pd, rasterio, pystac_client
from rasterio.warp import reproject, Resampling
from rasterio.enums import Resampling as RS
from concurrent.futures import ThreadPoolExecutor
import grid
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",AWS_NO_SIGN_REQUEST="YES",GDAL_HTTP_MAX_RETRY="5",GDAL_HTTP_RETRY_DELAY="2",CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif")
BANDS=["blue","green","red","nir08","swir16","swir22"]  # B2 B3 B4 B8A B11 B12
cand=pd.read_csv("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage1/s2_all_candidates_aug_oct_2020_2025.csv")
s2=cand.sort_values("score").drop_duplicates(["tile","date"]).groupby("tile").head(3)  # 3 best DISTINCT dates per tile
es=pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
TMP="tiles/"; os.makedirs(TMP,exist_ok=True)
def read(href,shape,tries=5):
    for k in range(tries):
        try: return _read(href,shape)
        except Exception as e:
            if k==tries-1: raise
            time.sleep(5*(k+1))
def _read(href,shape):
    with rasterio.open(href) as s:
        return s.read(1,out_shape=shape,resampling=RS.average), s.transform*s.transform.scale(s.width/shape[1],s.height/shape[0]), s.crs
def tile(t):
    out=TMP+f"{t}.npz"
    if os.path.exists(out): return out
    t0=time.time(); ids=s2[s2.tile==t].id.tolist()
    items=list(es.search(collections=["sentinel-2-l2a"],ids=ids).items())
    with rasterio.open(items[0].assets["scl"].href) as s: shape=(s.height,s.width)
    stacks={b:[] for b in BANDS}; dates=[]
    for it in items:
        scl,tr,crs=read(it.assets["scl"].href,shape)
        ok=np.isin(scl,[4,5])   # vegetation, bare soil/rock only; drops shadow(2,3), water(6), unclassified(7), cloud(8-10), snow(11)
        with ThreadPoolExecutor(6) as ex: arrs=list(ex.map(lambda b: read(it.assets[b].href,shape)[0],BANDS))
        for b,a in zip(BANDS,arrs):
            a=a.astype("float32")/10000.; a[~ok|(a<=0)]=np.nan; stacks[b].append(a)
        dates.append(it.datetime.date().isoformat())
    comp={b:np.nanmedian(np.stack(stacks[b]),0) for b in BANDS}
    nvalid=np.sum(np.isfinite(np.stack(stacks["swir22"])),0).astype("float32")
    del stacks
    B2,B3,B4,B8A,B11,B12=[comp[b] for b in BANDS]
    with np.errstate(all="ignore"):
        idx=dict(ferric=B4/B2, ohco3=B11/B12, ferrous=B12/B8A+B3/B4, gossan=B11/B4, ndvi=(B8A-B4)/(B8A+B4))
    lay={**{f"b_{b}":comp[b] for b in BANDS},**idx,"nvalid":nvalid}
    res={}
    for k,a in lay.items():
        for mode,rs in ([("mean",Resampling.average)]+([("q3",Resampling.q3)] if k in ("ferric","ohco3","ferrous","gossan") else [])):
            dst=np.full((grid.H,grid.W),np.nan,"float32")
            reproject(a,dst,src_transform=tr,src_crs=crs,dst_transform=grid.T,dst_crs=grid.CRS,resampling=rs,src_nodata=np.nan,dst_nodata=np.nan)
            res[f"{k}_{mode}"]=dst.astype("float16")
    np.savez_compressed(out,dates=np.array(dates),**res); print(t,dates,f"{time.time()-t0:.0f}s",flush=True); return out
if __name__=="__main__":
    for t in sys.argv[1:]: tile(t)
