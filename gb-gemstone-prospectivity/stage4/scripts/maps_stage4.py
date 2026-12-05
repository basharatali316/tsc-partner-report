import numpy as np, geopandas as gpd, rasterio, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import grid, mapkit as mk
R4="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage4/rasters/"; P=mk.P+"stage4/"
m=grid.aoimask()
def rd(n,step=2): return rasterio.open(R4+n).read(1)[::step,::step]
hs=mk.read("hillshade_4az_60m.tif",2)
SRC=("Knowledge-driven fuzzy weighted overlay (Stage 4; weights in model_weights.json). Evidence: Hasterok et al. 2022 domains/sutures (±5–20 km), Sentinel-2 L2A 2020–25, ASTER L1T 2000–06, Copernicus DEM. "
     "Percentile = rank within GB (top 10% = 90–100). A high score is geological favourability, NOT probability of an economic deposit. Districts: geoBoundaries 2019.")
cm=ListedColormap(["#f7f7f7","#fee8c8","#fdbb84","#e34a33","#7f0000"])
def pmap(fname,title,occ_filter=None,legend_extra=None,outfile=None,sub=None):
    pct=rd(fname); cls=np.digitize(pct,[50,75,90,95]).astype(float); cls[~np.isfinite(pct)]=np.nan
    fig,ax=mk.frame(title,SRC) if sub is None else (sub[0],sub[1])
    ax.imshow(np.where(m[::2,::2],hs,np.nan),extent=mk.EXT,cmap="gray",alpha=.55)
    ax.imshow(cls,extent=mk.EXT,cmap=cm,vmin=-.5,vmax=4.5,alpha=.75,interpolation="nearest")
    mk.overlays(ax)
    h=[Patch(fc=c,label=l) for c,l in zip(cm.colors,["< 50th percentile","50–75","75–90","90–95 (top 10%)","95–100 (top 5%)"])]
    if occ_filter is not None:
        o=mk.occ[occ_filter(mk.occ)&mk.occ.pos_grade.isin(list("ABCD"))]
        for g,mkr in [("A","*"),("B","D"),("C","o"),("D","x")]:
            t=o[o.pos_grade==g]
            if len(t): ax.scatter(t.geometry.x/1e3,t.geometry.y/1e3,marker=mkr,s=60 if g=="A" else 22,c="#00bfff" if g!="D" else "#555",edgecolor="k",lw=.4,zorder=9)
        h+=[Line2D([],[],marker=mk_,ls="",mfc=c,mec="k",label=l) for mk_,c,l in [("*","#00bfff","Occurrence grade A (published mine-level)"),("D","#00bfff","grade B"),("o","#00bfff","grade C (settlement-level)"),("x","#555","grade D (valley-level, context)")]]
    if legend_extra: h+=legend_extra
    h+=[Line2D([],[],c="#ff00ff",lw=1.4,label="Derived suture (±5–20 km)")]
    ax.legend(handles=h,loc="lower right",fontsize=6.5,framealpha=.9)
    if outfile: plt.tight_layout(rect=(0,.025,1,1)); fig.savefig(P+outfile); plt.close(fig); print(outfile)
peg=lambda o:o.deposit_model=="LCT/miarolitic pegmatite"
pmap("pros_pegmatite_v20_pctile.tif","Pegmatite-gem prospectivity (aquamarine, tourmaline, topaz, morganite): LCT miarolitic pegmatite model",peg,outfile="fig4_1_pegmatite_prospectivity.png")
pmap("pros_ruby_spinel_pctile.tif","Ruby & spinel prospectivity: marble-hosted (Hunza-type) model",lambda o:o.deposit_model=="marble-hosted ruby/spinel",outfile="fig4_2_ruby_spinel_prospectivity.png")
pmap("pros_emerald_pctile.tif","Emerald favourability (QUALITATIVE; one known deposit): Khaltaro-type pegmatite/vein – Cr-mafic contact",lambda o:o.emerald==1,outfile="fig4_3_emerald_favourability.png")
for gem,lab in [("aquamarine","Aquamarine / beryl"),("tourmaline","Tourmaline"),("topaz","Topaz"),("morganite","Morganite (caution: some 'morganite' = pink apatite)")]:
    pmap("pros_pegmatite_v20_pctile.tif",f"{lab}: shared pegmatite favourability with documented {gem} occurrences",lambda o,g=gem:o[g]==1,outfile=f"fig4_gem_{gem}.png")
# confidence map
conf=rd("confidence_index.tif"); cc=np.digitize(conf,[0.4,0.6]).astype(float); cc[~np.isfinite(conf)]=np.nan
fig,ax=mk.frame("Data confidence of the prospectivity scores (S2 bare-rock exposure, ASTER coverage, domain ambiguity, weight-sensitivity)",
  "Confidence index = 0.35×S2 bare-rock fraction (1 km) + 0.25×ASTER coverage (2 km) + 0.20×(1 − 2×domain ambiguity) + 0.20×(1 − rank SD/15). Low = score driven mainly by coarse regional geology. "+SRC)
ax.imshow(np.where(m[::2,::2],hs,np.nan),extent=mk.EXT,cmap="gray",alpha=.55)
ax.imshow(cc,extent=mk.EXT,cmap=ListedColormap(["#d73027","#fee08b","#1a9850"]),vmin=-.5,vmax=2.5,alpha=.7,interpolation="nearest"); mk.overlays(ax)
ax.legend(handles=[Patch(fc="#d73027",label="Low (< 0.4)"),Patch(fc="#fee08b",label="Medium (0.4–0.6)"),Patch(fc="#1a9850",label="High (> 0.6)")],loc="lower right",fontsize=7)
plt.tight_layout(rect=(0,.025,1,1)); fig.savefig(P+"fig4_5_confidence.png"); plt.close(fig); print("conf")
