import numpy as np, pandas as pd, geopandas as gpd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import grid, mapkit as mk
P=mk.P+"stage3/"
used=pd.read_csv(P+"s2_scenes_used.csv"); d0,d1=used.date.min(),used.date.max()
S2SRC=f"Sentinel-2 L2A (ESA Copernicus) via Element 84 Earth Search: masked median of the 3 best distinct Aug–Oct dates per MGRS tile, 54 scenes, {d0} to {d1} (list: s2_scenes_used.csv); 20 m processed, 60 m display."
astr=pd.read_csv(P+"aster_scenes_used.csv"); astr=astr[astr.status=="used"]; ASRC=f"ASTER L1T (NASA/METI) via Microsoft Planetary Computer: {len(astr)} scenes (2 rejected by QC) {astr.date.min()} to {astr.date.max()} (aster_scenes_used.csv); TOA reflectance; per-scene robust z-scores."
DSRC="Copernicus DEM GLO-30 (ESA/Airbus) via Microsoft Planetary Computer, resampled to 60 m."
STR="Districts: geoBoundaries ADM2 2019. Magenta: derived sutures (Hasterok et al. 2022; ±5–20 km)."
m=grid.aoimask()[::2,::2]; valid=mk.read("s2_valid_mask_60m.tif")>0
def finish(fig,ax,name,handles=None):
    if handles: ax.legend(handles=handles,loc="lower right",fontsize=7,framealpha=.9)
    plt.tight_layout(rect=(0,.025,1,1)); fig.savefig(P+name); plt.close(fig); print(name)
# 1 true colour, 2 SWIR false colour
B=[mk.read("s2_composite_6band_60m.tif",i) for i in range(1,7)]
for name,idx,title in [("fig3_1_s2_truecolour.png",(2,1,0),"Sentinel-2 true-colour composite (B4-B3-B2), snow-minimum Aug–Oct"),
                       ("fig3_2_s2_swir_falsecolour.png",(5,3,1),"Sentinel-2 geological false colour (B12-B8A-B3): lithological contrast")]:
    rgb=np.dstack([mk.stretch(B[i]) for i in idx]); rgb[~m]=1; rgb[m&~np.isfinite(B[5])]=0.85
    fig,ax=mk.frame(title,S2SRC+" "+STR); ax.imshow(rgb,extent=mk.EXT,interpolation="nearest"); mk.overlays(ax)
    finish(fig,ax,name,[Patch(fc="#d9d9d9",label="No valid pixel (snow/ice, cloud, water, shadow)"),Line2D([],[],c="#ff00ff",lw=1.4,label="Derived suture (±5–20 km)")])
# 3 S2 alteration proxies: RGB = OH/CO3 (B11/B12) z, ferric z, ferrous z
oh,fe,fo=[np.clip(mk.read(f"s2_{k}_z.tif"),-1,4)/4 for k in ("ohco3","ferric","ferrous")]
rgb=np.dstack([np.clip(oh,0,1),np.clip(fe,0,1),np.clip(fo,0,1)]); bad=~np.isfinite(mk.read("s2_ohco3_z.tif")); rgb[bad]=.85; rgb[~m]=1
gray=mk.stretch(B[3]); base=np.dstack([gray]*3)*.35
comp=np.where(np.repeat(((oh>0.5)|(fe>0.5)|(fo>0.5))[...,None],3,2),rgb,base); comp[bad]=.85; comp[~m]=1
fig,ax=mk.frame("Sentinel-2 alteration-proxy anomalies (robust z > 2): R = OH/CO3 (B11/B12), G = ferric (B4/B2), B = ferrous index",S2SRC+" Anomalies shown where any proxy exceeds z=2 over a grey B8A background. B11/B12 cannot separate Al-OH (micas, clays), Mg-OH (chlorite, amphibole) and carbonate. "+STR)
ax.imshow(comp,extent=mk.EXT,interpolation="nearest"); mk.overlays(ax,occ_on=True)
finish(fig,ax,"fig3_3_s2_alteration_proxies.png",[Patch(fc="r",label="OH / CO3 high"),Patch(fc="g",label="Ferric iron high"),Patch(fc="b",label="Ferrous index high"),Patch(fc="y",label="OH/CO3 + ferric"),Patch(fc="#d9d9d9",label="Masked"),Line2D([],[],marker="o",ls="",mfc="none",mec="cyan",label="Known occurrence (grade A–C)")])
# 4 ASTER mineral groups: R AlOH, G MgOH/CO3, B calcite CLI (z, clipped)
al,mg,ca=[mk.read(f"aster_{k}_z.tif") for k in ("alohRBD6","mgohRBD8","calciteCLI")]
cov=np.isfinite(al)
rgb=np.dstack([np.clip(x/3,0,1) for x in (al,mg,ca)]); g=np.dstack([gray]*3)*.35
comp=np.where(np.repeat(((al>1.5)|(mg>1.5)|(ca>1.5))[...,None],3,2),rgb,g); comp[~cov]=.92; comp[~m]=1
fig,ax=mk.frame("ASTER SWIR mineral-group indices (z > 1.5): R = Al-OH (RBD6, muscovite/sericite), G = Mg-OH/CO3 (RBD8), B = calcite index (CLI)",ASRC+" Light grey = no ASTER SWIR coverage (detector failed Apr 2008). Crosstalk not corrected in L1T; indices are relative. "+STR)
ax.imshow(comp,extent=mk.EXT,interpolation="nearest"); mk.overlays(ax,occ_on=True)
finish(fig,ax,"fig3_4_aster_mineral_groups.png",[Patch(fc="r",label="Al-OH (muscovite, sericite, clays)"),Patch(fc="g",label="Mg-OH / carbonate (chlorite, amphibole, dolomite)"),Patch(fc="b",label="Calcite (CLI)"),Patch(fc="c",label="Mg-OH + calcite (marble/skarn candidates)"),Patch(fc="#ebebeb",label="No ASTER SWIR coverage"),Line2D([],[],marker="o",ls="",mfc="none",mec="cyan",label="Known occurrence")])
# 5 lineaments
den=mk.read("lineament_density_km_per_km2.tif"); hs=mk.read("hillshade_4az_60m.tif",2)
fig,ax=mk.frame("DEM lineaments (multi-azimuth hillshade edge + Hough, ≥1.5 km) and lineament density (2.5 km radius)",DSRC+" Lineaments are topographic and include structurally controlled valleys and ridges; not field-verified faults. "+STR)
ax.imshow(np.where(m,hs,np.nan),extent=mk.EXT,cmap="gray",alpha=.6)
im=ax.imshow(np.where(m,den,np.nan),extent=mk.EXT,cmap="inferno",alpha=.55,vmin=0,vmax=1.5)
L=gpd.read_file(P+"lineaments_dem.gpkg").to_crs(grid.CRS); L=L[L.length_km>3]; L.geometry=L.geometry.scale(1e-3,1e-3,origin=(0,0)); L.plot(ax=ax,color="#00e5ff",lw=.35)
mk.overlays(ax); plt.colorbar(im,ax=ax,shrink=.6,label="Lineament density (km/km²)")
finish(fig,ax,"fig3_5_lineaments.png",[Line2D([],[],c="#00e5ff",lw=1,label="DEM lineament > 3 km"),Line2D([],[],c="#ff00ff",lw=1.4,label="Derived suture")])
# 6 spectral units
lab=mk.read("s2_spectral_units_k12.tif").astype(float); lab[lab==0]=np.nan
fig,ax=mk.frame("Unsupervised spectral units (k-means, k=12) from Sentinel-2 bands + ferric and OH/CO3 ratios",S2SRC+" Units are spectral, not geological formations; centroids in s2_spectral_units_centroids.csv. "+STR)
im=ax.imshow(np.where(m,lab,np.nan),extent=mk.EXT,cmap="tab20",vmin=.5,vmax=20.5,interpolation="nearest"); mk.overlays(ax)
plt.colorbar(im,ax=ax,shrink=.6,ticks=range(1,13),label="Spectral unit")
finish(fig,ax,"fig3_6_spectral_units.png")
