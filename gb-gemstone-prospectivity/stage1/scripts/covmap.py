import geopandas as gpd, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
O="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage1/"
d=gpd.read_file(O+"gb_aoi.gpkg",layer="districts_adm2_2019"); aoi=gpd.read_file(O+"gb_aoi.gpkg",layer="aoi")
fp=gpd.read_file(O+"gb_aoi.gpkg",layer="scene_footprints")
s2=fp[fp.sensor=="Sentinel-2 L2A"].sort_values("score").groupby("tile").head(1)
ast=fp[fp.sensor.str.startswith("ASTER")]
fig,ax=plt.subplots(1,2,figsize=(16,7.6),dpi=150)
for k,a in enumerate(ax):
    a.set_xlim(72.3,78.0); a.set_ylim(34.4,37.2); a.set_aspect(1/np.cos(np.radians(35.8)))
    a.grid(ls=":",lw=.5,c="grey"); a.set_xlabel("Longitude (°E, WGS84 / EPSG:4326)"); a.set_ylabel("Latitude (°N)")
    d.boundary.plot(ax=a,color="k",lw=.6,zorder=5)
    if k==0:
        s2c=s2.clip(aoi); s2c["snow"]=s2c.snow.astype(float)
        s2c.plot(ax=a,column="snow",cmap="Blues",vmin=0,vmax=40,edgecolor="#555",lw=.4,legend=True,legend_kwds={"label":"Snow/ice % in best Aug–Oct scene","shrink":.7})
        for _,r in s2.iterrows():
            c=r.geometry.intersection(aoi.geometry.iloc[0]).representative_point()
            a.text(c.x,c.y,f"{r.tile}\n{r.date}",fontsize=5.5,ha="center",zorder=6)
        a.set_title("A. Sentinel-2 L2A: best Aug–Oct scene per MGRS tile (2020–2025)",fontsize=10)
    else:
        aoi.plot(ax=a,color="#eee",zorder=0)
        ast.plot(ax=a,facecolor="#e6550d",alpha=.25,edgecolor="#a63603",lw=.5,zorder=2)
        a.legend(handles=[Patch(fc="#e6550d",alpha=.3,ec="#a63603",label=f"ASTER L1T with SWIR, cloud<10%, Jul–Oct 2000–07 (n={len(ast)})"),Line2D([],[],c="k",lw=.6,label="District boundary (geoBoundaries ADM2, 2019)")],loc="lower right",fontsize=7)
        a.set_title("B. ASTER SWIR coverage (SWIR detector failed April 2008)",fontsize=10)
    for _,r in d.iterrows():
        c=r.geometry.representative_point(); a.text(c.x,c.y-.08,r.district,fontsize=7,color="#800",weight="bold",ha="center",zorder=7)
    # scale bar 50 km
    x0,y0=72.5,34.55; dx=50/(111.32*np.cos(np.radians(34.6)))
    a.plot([x0,x0+dx],[y0,y0],c="k",lw=3); a.text(x0+dx/2,y0+.05,"50 km",ha="center",fontsize=7)
    a.annotate("N",xy=(77.8,37.1),xytext=(77.8,36.8),ha="center",fontsize=11,weight="bold",arrowprops=dict(arrowstyle="-|>",lw=1.5))
fig.text(.01,.01,"Data: Sentinel-2 L2A via Element 84 Earth Search STAC (ESA Copernicus); ASTER L1T via Microsoft Planetary Computer (NASA/METI); boundaries: geoBoundaries gbOpen PAK ADM2 (2019, 10 districts; newer districts not represented). "
 "Boundaries shown are administrative data only and imply no position on disputed territory. Snow % = s2:snow_ice_percentage scene metadata. Generated 2026-12-05.",fontsize=6.5,wrap=True)
plt.tight_layout(rect=(0,.04,1,1)); plt.savefig(O+"fig_stage1_data_coverage.png"); print("ok")
