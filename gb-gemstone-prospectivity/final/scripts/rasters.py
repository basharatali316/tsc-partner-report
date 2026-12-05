import rasterio, numpy as np
from rasterio.enums import Resampling
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"; R4=P+"stage4/rasters/"; O=P+"final/rasters/"
L={"pegmatite_gems_prospectivity_pctile":"pros_pegmatite_v20_pctile.tif","ruby_spinel_prospectivity_pctile":"pros_ruby_spinel_pctile.tif",
   "emerald_favourability_pctile":"pros_emerald_pctile.tif","data_confidence_x100":"confidence_index.tif",
   "pegmatite_weight_rank_sd":"pros_pegmatite_rank_sd.tif","ruby_spinel_weight_rank_sd":"pros_ruby_spinel_rank_sd.tif","emerald_weight_rank_sd":"pros_emerald_rank_sd.tif"}
for name,src in L.items():
    with rasterio.open(R4+src) as s:
        f=4; a=s.read(1,out_shape=(s.height//f,s.width//f),resampling=Resampling.average)
        t=s.transform*s.transform.scale(s.width/a.shape[1],s.height/a.shape[0])
        if "confidence" in name: a=a*100
        b=np.where(np.isfinite(a),np.clip(np.round(a),0,254),255).astype("uint8")
        prof=dict(driver="COG",width=a.shape[1],height=a.shape[0],count=1,dtype="uint8",crs=s.crs,transform=t,nodata=255,compress="DEFLATE")
        with rasterio.open(O+f"GB_{name}_240m.tif","w",**prof) as d:
            d.write(b,1); d.update_tags(source=f"stage4/rasters/{src} averaged 60 m -> 240 m",units="percentile 0-100 (255 = nodata)" if "pctile" in name else ("index x100" if "confidence" in name else "percentile-rank SD (Monte Carlo, 150 Dirichlet draws)"),date="2026-12-05")
print("ok")
