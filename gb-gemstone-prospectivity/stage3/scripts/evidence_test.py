"""Univariate test: evidence values at known occurrences (grade A-C, unique) vs (a) local background 5-25 km from any occurrence
(controls for access/region bias) and (b) AOI-wide background. Mean within 2 km radius. Mann-Whitney U, two-sided."""
import numpy as np, pandas as pd, geopandas as gpd, rasterio
from scipy import ndimage, stats
from scipy.signal import fftconvolve
import grid
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"
occ=gpd.read_file(P+"stage2/gb_known_occurrences.gpkg").to_crs(grid.CRS); occ=occ[occ.train_unique==1]
L={"S2 OH/CO3 B11/B12 z":"s2_ohco3_z.tif","S2 ferric B4/B2 z":"s2_ferric_z.tif","S2 ferrous z":"s2_ferrous_z.tif","S2 Crosta hydroxyl":"s2_crosta_hydroxyl.tif","S2 Crosta iron":"s2_crosta_iron.tif",
   "ASTER Al-OH RBD6 z":"aster_alohRBD6_z.tif","ASTER Mg-OH/CO3 RBD8 z":"aster_mgohRBD8_z.tif","ASTER calcite CLI z":"aster_calciteCLI_z.tif","ASTER TIR quartz z":"aster_quartzTIR_QI_z.tif","ASTER TIR mafic z":"aster_maficTIR_MI_z.tif",
   "Lineament density":"lineament_density_km_per_km2.tif","Slope deg":"slope_deg_60m.tif","Elevation m":"dem_copernicus_60m.tif"}
rad=int(2000/grid.RES); yy,xx=np.mgrid[-rad:rad+1,-rad:rad+1]; k=(xx**2+yy**2<=rad**2).astype("float32")
m=grid.aoimask(); rng=np.random.default_rng(1)
r,c=rasterio.transform.rowcol(grid.T,occ.geometry.x,occ.geometry.y); r,c=np.array(r),np.array(c)
dmask=np.ones((grid.H,grid.W),bool); dmask[r,c]=False; dist=ndimage.distance_transform_edt(dmask)*grid.RES
loc=np.argwhere(m&(dist>5000)&(dist<25000)); reg=np.argwhere(m&(dist>5000))
loc=loc[rng.choice(len(loc),3000,replace=False)]; reg=reg[rng.choice(len(reg),5000,replace=False)]
rows=[]
for name,f in L.items():
    a=rasterio.open(grid.R+f).read(1).astype("float32"); ok=np.isfinite(a)
    s=fftconvolve(np.where(ok,a,0),k,mode="same"); n=fftconvolve(ok.astype("float32"),k,mode="same")
    sm=np.where(n>k.sum()*0.1,s/np.maximum(n,1),np.nan)
    for model in ["LCT/miarolitic pegmatite","marble-hosted ruby/spinel"]:
        sel=(occ.deposit_model==model).values
        v=sm[r[sel],c[sel]]; v=v[np.isfinite(v)]
        for bname,bg in [("local 5-25 km",loc),("AOI-wide",reg)]:
            b=sm[bg[:,0],bg[:,1]]; b=b[np.isfinite(b)]
            if len(v)<5: rows.append(dict(model=model,layer=name,background=bname,n_occ=len(v))); continue
            u=stats.mannwhitneyu(v,b); auc=u.statistic/(len(v)*len(b))
            rows.append(dict(model=model,layer=name,background=bname,n_occ=len(v),occ_median=round(float(np.median(v)),3),bg_median=round(float(np.median(b)),3),AUC=round(float(auc),3),p=float(u.pvalue)))
o=pd.DataFrame(rows); o.to_csv(P+"stage3/evidence_univariate_test.csv",index=False)
pd.set_option("display.width",200); print(o.to_string(index=False))
