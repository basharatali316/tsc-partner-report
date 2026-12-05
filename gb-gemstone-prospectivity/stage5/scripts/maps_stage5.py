import numpy as np, geopandas as gpd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import grid, mapkit as mk
S5=mk.P+"stage5/"; grid.R=mk.P+"stage3/rasters/"
hs=mk.read("hillshade_4az_60m.tif",step=2); m=grid.aoimask()[::2,::2]
km=lambda d: d.set_geometry(d.geometry.scale(1e-3,1e-3,origin=(0,0)))
Z=km(gpd.read_file(S5+"gb_targets.gpkg",layer="exploration_zones")); T=km(gpd.read_file(S5+"gb_targets.gpkg",layer="targets"))
top=km(gpd.read_file(S5+"gb_targets.gpkg",layer="top20")); PA=km(gpd.read_file(S5+"gb_constraints.gpkg",layer="protected_areas").to_crs(grid.CRS))
SRC=("Stage 5 transparent multi-criteria scoring of 4.8 km blocks (scoring_scheme.json) on Stage 4 models, Stage 2 occurrences (Khan & Kausar 2010 and literature), Sentinel-2 L2A 2020-25, ASTER L1T 2000-06, Copernicus DEM, "
     "OSM roads/places (2026-12-05), WDPA protected areas (2026-12-05; CKNP boundary incomplete). Districts: geoBoundaries 2019. Targets are exploration hypotheses, not deposits.")
def base(title,xlim=None,ylim=None,fs=(15,9.2)):
    fig,ax=mk.frame(title,SRC,figsize=fs)
    ax.imshow(np.where(m,hs,np.nan),extent=mk.EXT,cmap="gray",alpha=.6)
    if xlim: ax.set_xlim(*xlim); ax.set_ylim(*ylim)
    return fig,ax
def bar_arrow(ax,x0,y0,L,top):
    ax.plot([x0,x0+L],[y0,y0],c="k",lw=4,solid_capstyle="butt",zorder=9); ax.plot([x0+L/2,x0+L],[y0,y0],c="w",lw=2.4,solid_capstyle="butt",zorder=10)
    ax.text(x0+L/2,y0+L*0.1,f"0     {L/2:.0f}     {L:.0f} km",ha="center",fontsize=7,zorder=10,bbox=dict(fc="w",ec="none",alpha=.7,pad=1))
    ax.annotate("N",xy=top,xytext=(top[0],top[1]-L*0.6),ha="center",fontsize=13,weight="bold",arrowprops=dict(arrowstyle="-|>",lw=2),zorder=10)
# --- 5.1 zones
fig,ax=base("Exploration zones covering all of Gilgit-Baltistan (district x lithotectonic domain), with priority tier")
col={"Tier 1 - priority":"#d7301f","Tier 2 - follow-up":"#fdae61","Tier 3 - low priority / regional only":"#e0e0e0"}
for t,c in col.items(): Z[Z.priority_tier==t].plot(ax=ax,color=c,alpha=.55,edgecolor="k",lw=.6,zorder=2)
mk.overlays(ax)
for _,z in Z.iterrows():
    p=z.geometry.representative_point(); ax.text(p.x,p.y,z.zone_id.replace("GB-",""),fontsize=7,ha="center",weight="bold",zorder=9,bbox=dict(fc="w",ec="none",alpha=.7,pad=.8))
ax.legend(handles=[Patch(fc=c,alpha=.6,ec="k",label=t) for t,c in col.items()]+[Line2D([],[],c="#ff00ff",lw=1.4,label="Derived suture (±5–20 km)")],loc="lower right",fontsize=7.5)
plt.tight_layout(rect=(0,.025,1,1)); fig.savefig(S5+"fig5_1_exploration_zones.png"); plt.close(fig)
# --- 5.2 targets, all GB
def targets_layer(ax,lab_top=True,lab_gf=True,fs=6.5):
    PA.plot(ax=ax,facecolor="none",edgecolor="#2b8cbe",hatch="////",lw=.6,zorder=3)
    gc={"PEG":"#e6550d","RUB":"#c51b8a","EME":"#31a354"}
    for grp,c in gc.items():
        T[(T.kind=="ranked")&(T.group==grp)].plot(ax=ax,facecolor=c,edgecolor=c,alpha=.35,lw=.4,zorder=5)
        T[(T.kind=="greenfield")&(T.group==grp)].plot(ax=ax,facecolor="none",edgecolor=c,lw=1.3,ls="--",zorder=6)
    top.plot(ax=ax,facecolor="none",edgecolor="k",lw=1.4,zorder=7)
    if lab_top:
        for _,r in top.iterrows():
            p=r.geometry.centroid; ax.text(p.x,p.y,str(r.top20_rank),fontsize=fs+1,weight="bold",ha="center",va="center",zorder=11,clip_on=True,bbox=dict(boxstyle="circle,pad=.15",fc="yellow",ec="k",lw=.5))
    if lab_gf:
        for _,r in T[T.kind=="greenfield"].iterrows():
            p=r.geometry.centroid; ax.text(p.x+2.5,p.y+2.5,r.target_id.split("-")[1],fontsize=fs-.5,color="k",zorder=10,clip_on=True,bbox=dict(fc="w",ec="none",alpha=.6,pad=.3))
    return [Patch(fc=c,alpha=.4,ec=c,label=f"Ranked target - {n}") for n,c in [("pegmatite gems","#e6550d"),("ruby/spinel","#c51b8a"),("emerald","#31a354")]]+\
        [Line2D([],[],c="#555",ls="--",lw=1.3,label="Greenfield target (G01–G30; colour = model)"),Patch(fc="none",ec="k",lw=1.4,label="Top-20 target (yellow = overall rank)"),
         Patch(fc="none",ec="#2b8cbe",hatch="////",label="Protected area (WDPA/OSM)"),Line2D([],[],c="#ff00ff",lw=1.4,label="Derived suture (±5–20 km)")]
fig,ax=base("Ranked exploration targets: Top-20, all ranked and greenfield targets (all gem models)")
h=targets_layer(ax); mk.overlays(ax); ax.legend(handles=h,loc="lower right",fontsize=7)
plt.tight_layout(rect=(0,.025,1,1)); fig.savefig(S5+"fig5_2_targets_regional.png"); plt.close(fig)
# --- 5.3 zoom on central cluster
xl=(395,560); yl=(3905,4045)
fig,ax=mk.frame("Top-20 targets, central Gilgit–Hunza–Nagar–Haramosh–Shigar cluster (detail)",SRC,figsize=(15,10.5))
ax.imshow(np.where(m,hs,np.nan),extent=mk.EXT,cmap="gray",alpha=.6); ax.set_xlim(*xl); ax.set_ylim(*yl)
h=targets_layer(ax,fs=8)
d=mk.dist.copy(); d=km(d); d.boundary.plot(ax=ax,color="k",lw=.6,zorder=4); km(mk.sut).plot(ax=ax,color="#ff00ff",lw=1.4,zorder=5)
o=km(mk.occ[mk.occ.pos_grade.isin(list("ABC"))]); ax.scatter(o.geometry.x,o.geometry.y,s=16,c="cyan",edgecolor="k",lw=.4,zorder=8)
h.append(Line2D([],[],marker="o",ls="",mfc="cyan",mec="k",label="Documented occurrence (grade A–C)"))
for _,r in top.iterrows():
    p=r.geometry.centroid
    if xl[0]<p.x<xl[1] and yl[0]<p.y<yl[1]: ax.text(p.x+3,p.y-3.5,r["name"].split(" (")[0][:28],fontsize=6.5,zorder=11,clip_on=True,bbox=dict(fc="w",ec="none",alpha=.75,pad=.4))
ax.grid(True,lw=.3,color="grey"); bar_arrow(ax,xl[0]+6,yl[0]+6,20,(xl[1]-8,yl[1]-6))
ax.legend(handles=h,loc="upper left",bbox_to_anchor=(1.01,1),fontsize=7.5)
plt.tight_layout(rect=(0,.035,1,1)); fig.savefig(S5+"fig5_3_targets_central_detail.png"); plt.close(fig)
print("maps done")
