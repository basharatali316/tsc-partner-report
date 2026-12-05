import numpy as np, rasterio, grid
from scipy.ndimage import zoom
R4="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage4/rasters/"
rd=lambda n: rasterio.open(R4+n).read(1)
s2=rd("conf_s2_bare_fraction.tif"); ast=rd("conf_aster_fraction.tif"); amb=rd("conf_domain_ambiguity.tif")
sds=[]
for k in ["pegmatite","ruby_spinel","emerald"]:
    with rasterio.open(R4+f"pros_{k}_rank_sd.tif") as d:
        a=d.read(1); sds.append(a if a.shape==s2.shape else None)
print([None if a is None else a.shape for a in sds], s2.shape)
sd=np.nanmean(np.stack(sds),0)
ci=0.35*np.nan_to_num(s2)+0.25*np.nan_to_num(ast)+0.20*np.clip(1-2*np.nan_to_num(amb),0,1)+0.20*np.clip(1-np.nan_to_num(sd,nan=15)/15,0,1)
m=grid.aoimask(); grid.R=R4; grid.write("confidence_index.tif",np.where(m,ci,np.nan).astype("float32"))
print("CI pct 10/50/90",np.nanpercentile(ci[m],[10,50,90]).round(2), "low/med/high %",[round(100*np.mean(c),1) for c in [ci[m]<.4,(ci[m]>=.4)&(ci[m]<.6),ci[m]>=.6]])
