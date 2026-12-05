"""Pegmatite variant: domain soft-membership width matched to the Stage-2 measured suture error (20 km disk) instead of 10 km.
Weights and domain values unchanged (no tuning to occurrences)."""
import numpy as np, rasterio, geopandas as gpd, pandas as pd
from rasterio.features import rasterize
from scipy import ndimage
from scipy.signal import fftconvolve
import grid
R4="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage4/rasters/"; m=grid.aoimask()
def rd(n): return rasterio.open(R4+n).read(1).astype("float32")
def wr(name,a,desc):
    with rasterio.open(R4+name,"w",**grid.profile()) as d: d.write(np.where(m,a,np.nan).astype("float32"),1); d.set_band_description(1,desc)
def smooth(a,r_m):
    r=int(r_m/grid.RES); yy,xx=np.mgrid[-r:r+1,-r:r+1]; k=(xx**2+yy**2<=r*r).astype("float32")
    ok=np.isfinite(a); s=fftconvolve(np.where(ok,a,0),k,mode="same"); n=fftconvolve(ok.astype("float32"),k,mode="same")
    return np.where(n>0.1*k.sum(),s/np.maximum(n,1e-6),np.nan)
dom=gpd.read_file("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage2/gb_structure.gpkg",layer="lithotectonic_domains").to_crs(grid.CRS)
code={"Karakoram Province":1,"Songpan-Ganzi Hoh-Xil Terrane":1,"Kohistan Arc":2,"Ladakh Arc":3,"Himalayan Orogenic Belt":4,"South Pamir":5}
D=rasterize([(g,code[n]) for g,n in zip(dom.geometry,dom.prov_name)],out_shape=(grid.H,grid.W),transform=grid.T,dtype="uint8")
oh={k:smooth((D==v).astype("float32"),20000) for k,v in [("KAR",1),("KOH",2),("LAD",3),("IND",4),("HKP",5)]}
pd20=0.9*oh["IND"]+0.8*oh["KAR"]+0.35*oh["LAD"]+0.3*oh["HKP"]+0.2*oh["KOH"]
wr("ev_peg_domain_20km.tif",pd20,"pegmatite domain favourability, 20 km soft boundary")
s=(.40*pd20+.35*rd("ev_peg_suture.tif")+.20*rd("ev_peg_felsic.tif")+.05*rd("ev_struct_lineament.tif"))
v=s[m]; pct=np.full(s.shape,np.nan,"float32"); o=v.argsort(); pr=np.empty_like(v); pr[o]=np.linspace(0,100,len(v)); pct[m]=pr
wr("pros_pegmatite_v20_score.tif",s,"pegmatite score, 20 km domain softening"); wr("pros_pegmatite_v20_pctile.tif",pct,"percentile")
occ=gpd.read_file("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage2/gb_known_occurrences.gpkg").to_crs(grid.CRS)
occ=occ[(occ.train_unique==1)&(occ.deposit_model=="LCT/miarolitic pegmatite")]
r,c=rasterio.transform.rowcol(grid.T,occ.geometry.x,occ.geometry.y)
for name,P in [("v10 (main)",rd("pros_pegmatite_pctile.tif")),("v20",pct)]:
    pm=ndimage.maximum_filter(np.nan_to_num(P,nan=-1),size=33); vv=pm[np.array(r),np.array(c)]
    print(name,"median",np.median(vv).round(1),"top10",(vv>=90).mean().round(3),"top20",(vv>=80).mean().round(3))
occ["pct_v10"]=ndimage.maximum_filter(np.nan_to_num(rd("pros_pegmatite_pctile.tif"),nan=-1),size=33)[np.array(r),np.array(c)]
occ["dom_lad"]=oh["LAD"][np.array(r),np.array(c)].round(2); occ["d_sut"]=np.minimum(rd("../rasters/dist_mkt_shyok_km.tif"),rd("dist_mmt_km.tif"))[np.array(r),np.array(c)].round(1)
print(occ[["occ_id","locality","pos_grade","pct_v10","dom_lad","d_sut"]].sort_values("pct_v10").to_string(index=False))
