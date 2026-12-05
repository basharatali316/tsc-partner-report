"""ASTER L1T (pre-Apr-2008, SWIR functional): DN -> radiance (UCC per gain, ASTER User Handbook v2) -> TOA reflectance
(VNIR/SWIR) ; TIR radiance ratios. Indices: RBD6 Al-OH, RBD8 Mg-OH/CO3, CLI calcite (Ninomiya 2003), TIR CI/QI/MI (Ninomiya 2005),
ferric B2/B1. Masks: snow, vegetation, dark/shadow, invalid. Per-scene robust z-scores, averaged into the 60 m grid."""
import os, re, time, numpy as np, pandas as pd, rasterio, requests, pystac_client, planetary_computer as pc
from datetime import date
from rasterio.warp import reproject, Resampling
import grid
UCC={"HGH":[0.676,0.708,0.423,0.1087,0.0348,0.0313,0.0299,0.0209,0.0159],
     "NOR":[1.688,1.415,0.862,0.2174,0.0696,0.0625,0.0597,0.0417,0.0318],
     "LO1":[2.25,1.89,1.15,0.290,0.0925,0.0830,0.0795,0.0556,0.0424],
     "LO2":[np.nan,np.nan,np.nan,0.290,0.409,0.390,0.332,0.245,0.265]}
UCC_TIR=[6.822e-3,6.780e-3,6.590e-3,5.693e-3,5.225e-3]
ESUN=[1845.99,1555.74,1119.47,231.25,79.81,74.99,68.66,59.74,56.92]
mpc=pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1",modifier=pc.sign_inplace)
inv=pd.read_csv("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage1/scene_inventory_selected.csv")
ids=inv[inv.sensor.str.startswith("ASTER")].id.tolist()
# Stage 3 gap-fill: extra scenes (cloud<=25%, Jun-Nov) over Haramosh / Stak / Chumar Bakhoor, same QC
if os.path.exists("aster_gapfill_ids.txt"): ids+= [x for x in open("aster_gapfill_ids.txt").read().split() if x not in ids]
KEYS=["alohRBD6","mgohRBD8","calciteCLI","ferric","carbTIR_CI","quartzTIR_QI","maficTIR_MI"]
acc={k:np.zeros((grid.H,grid.W),"float32") for k in KEYS}; cnt={k:np.zeros((grid.H,grid.W),"float32") for k in KEYS}
q3acc={k:np.full((grid.H,grid.W),np.nan,"float32") for k in ["alohRBD6","mgohRBD8","calciteCLI"]}
log=[]
def rz(a,valid):
    v=a[valid&np.isfinite(a)]
    if v.size<1000: return np.full_like(a,np.nan)
    med=np.median(v); mad=np.median(np.abs(v-med))*1.4826+1e-9
    z=(a-med)/mad; z[~valid]=np.nan; return z
for n,i in enumerate(ids):
    t0=time.time(); it=next(mpc.search(collections=["aster-l1t"],ids=[i]).items())
    x=requests.get(it.assets["xml"].href,timeout=60).text
    gains=dict(g.split() for g in re.search(r"ASTERGains</PSAName>\s*<PSAValue>([^<]*)",x).group(1).split(","))
    gl=[{"LOW":"LO1"}.get(gains.get(b,"NOR"),gains.get(b,"NOR")) for b in ["01","02","3N","04","05","06","07","08","09"]]
    sz=90-it.properties["view:sun_elevation"]; doy=it.datetime.timetuple().tm_yday
    d=1-0.01672*np.cos(np.radians(0.9856*(doy-4)))
    with rasterio.open(it.assets["SWIR"].href) as s:
        sw=s.read().astype("float32"); T,C,shape=s.transform,s.crs,(s.height,s.width)
    def onto(asset):
        with rasterio.open(it.assets[asset].href) as s:
            out=np.zeros((s.count,)+shape,"float32")
            for b in range(s.count):
                reproject(rasterio.band(s,b+1),out[b],dst_transform=T,dst_crs=C,resampling=Resampling.average,src_nodata=0,dst_nodata=0)
        return out
    vn=onto("VNIR"); tir=onto("TIR")
    dn=np.concatenate([vn,sw]); valid=np.all(dn>0,0)
    from scipy.ndimage import binary_erosion
    valid=binary_erosion(valid,iterations=40)   # drop 1.2 km inside scene edges: SWIR band-to-band misregistration/smear at L1T scene ends (Stage 3 QA)
    refl=np.empty_like(dn)
    for b in range(9):
        L=(dn[b]-1)*UCC.get(gl[b],[np.nan]*9)[b]; refl[b]=np.pi*L*d**2/(ESUN[b]*np.cos(np.radians(sz)))
    R=lambda k: refl[k-1]
    Lt=[(tir[b]-1)*UCC_TIR[b] for b in range(5)]; B10,B11,B12,B13,B14=Lt
    with np.errstate(all="ignore"):
        ndsi=(R(1)-R(4))/(R(1)+R(4)); ndvi=(R(3)-R(2))/(R(3)+R(2))
        valid&=(ndsi<0.4)&(ndvi<0.3)&(R(3)>0.04)&(R(4)>0.03)&np.all(tir>0,0)
        idx={"alohRBD6":(R(5)+R(7))/(2*R(6)),"mgohRBD8":(R(7)+R(9))/(2*R(8)),"calciteCLI":(R(6)/R(8))*(R(9)/R(8)),
             "ferric":R(2)/R(1),"carbTIR_CI":B13/B14,"quartzTIR_QI":B11*B11/(B10*B12),"maficTIR_MI":B12/B13}
    # Scene QC (Stage 3): reject scenes with heavy-tailed index distributions (striping/detector/cloud artefacts)
    zq={k:np.nanpercentile(rz(idx[k],valid),99) for k in ("alohRBD6","mgohRBD8","calciteCLI")}
    if max(zq.values())>10:
        log.append(dict(id=i,date=it.datetime.date().isoformat(),gains=" ".join(gl),valid_frac=float(valid.mean()),sun_elev=it.properties["view:sun_elevation"],status="REJECTED: index z p99 "+str({k:round(float(v),1) for k,v in zq.items()})))
        print(n,i,"REJECTED",zq,flush=True); continue
    for k,a in idx.items():
        z=rz(a,valid)
        dst=np.full((grid.H,grid.W),np.nan,"float32")
        reproject(z,dst,src_transform=T,src_crs=C,dst_transform=grid.T,dst_crs=grid.CRS,resampling=Resampling.average,src_nodata=np.nan,dst_nodata=np.nan)
        ok=np.isfinite(dst); acc[k][ok]+=dst[ok]; cnt[k][ok]+=1
        if k in q3acc:
            d3=np.full_like(dst,np.nan); reproject(z,d3,src_transform=T,src_crs=C,dst_transform=grid.T,dst_crs=grid.CRS,resampling=Resampling.q3,src_nodata=np.nan,dst_nodata=np.nan)
            q3acc[k]=np.fmax(q3acc[k],d3)
    log.append(dict(id=i,date=it.datetime.date().isoformat(),gains=" ".join(gl),valid_frac=float(valid.mean()),sun_elev=it.properties["view:sun_elevation"],status="used"))
    print(n,i,it.datetime.date(),f"valid {valid.mean():.2f}",f"{time.time()-t0:.0f}s",flush=True)
m=grid.aoimask()
for k in KEYS:
    out=np.where(cnt[k]>0,acc[k]/np.maximum(cnt[k],1),np.nan); out[~m]=np.nan
    grid.write(f"aster_{k}_z.tif",out,[f"ASTER {k}, robust z-score (per scene), mean of overlapping scenes"])
for k,a in q3acc.items(): a[~m]=np.nan; grid.write(f"aster_{k}_zq3.tif",a,[f"ASTER {k} z upper-quartile within 60 m cell (max over scenes)"])
grid.write("aster_scene_count.tif",cnt["alohRBD6"],["n valid ASTER scenes"])
pd.DataFrame(log).to_csv("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage3/aster_scenes_used.csv",index=False)
print("covered frac of AOI:",float(((cnt["alohRBD6"]>0)&m).sum()/m.sum()))
