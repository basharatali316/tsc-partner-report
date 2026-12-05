import geopandas as gpd, pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
S1="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage1/gb_aoi.gpkg"
D="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage2/"
dist=gpd.read_file(S1,layer="districts_adm2_2019")
dom=gpd.read_file(D+"gb_structure.gpkg",layer="lithotectonic_domains")
su=gpd.read_file(D+"gb_structure.gpkg",layer="sutures_derived")
fa=gpd.read_file(D+"gb_structure.gpkg",layer="active_faults_gem")
occ=gpd.read_file(D+"gb_known_occurrences.gpkg",layer="occurrences")
cols={"Kohistan Arc":"#fdd49e","Ladakh Arc":"#fee8c8","Karakoram Province":"#c6dbef","Songpan-Ganzi Hoh-Xil Terrane":"#c6dbef","Himalayan Orogenic Belt":"#d9f0d3","South Pamir":"#e0e0e0"}
fig,ax=plt.subplots(figsize=(14,9),dpi=170)
dom.plot(ax=ax,color=[cols.get(n,"#eee") for n in dom.prov_name],edgecolor="none")
dist.boundary.plot(ax=ax,color="#555",lw=.5,ls="--")
su.plot(ax=ax,color="#7a0177",lw=2.2); fa.plot(ax=ax,color="#e31a1c",lw=1.1)
mk={"aquamarine/beryl":("o","#1f78b4"),"tourmaline":("^","#33a02c"),"topaz":("D","#ff7f00"),"ruby/spinel":("s","#e31a1c"),"emerald":("*","#00b050"),"other":("P","#6a3d9a")}
gs={"A":1.0,"B":0.9,"C":0.75,"D":0.35}
for k,(m,c) in mk.items():
    s=occ[occ.gem_group==k]
    for g,a in gs.items():
        t=s[s.pos_grade==g]
        if len(t): ax.scatter(t.geometry.x,t.geometry.y,marker=m,c=c,s=55 if k!="emerald" else 160,alpha=a,edgecolor="k",lw=.5,zorder=6)
for _,r in dist.iterrows():
    p=r.geometry.representative_point(); ax.text(p.x,p.y,r.district,fontsize=7,color="#444",style="italic",ha="center")
ax.set_xlim(72.45,77.9); ax.set_ylim(34.5,37.1); ax.set_aspect(1/np.cos(np.radians(35.8)))
ax.grid(ls=":",lw=.4,c="grey"); ax.set_xlabel("Longitude (°E)  —  WGS84, EPSG:4326"); ax.set_ylabel("Latitude (°N)")
x0,y0=72.6,34.62; dx=50/(111.32*np.cos(np.radians(34.6))); ax.plot([x0,x0+dx],[y0,y0],c="k",lw=3); ax.text(x0+dx/2,y0+.04,"50 km",ha="center",fontsize=7)
ax.annotate("N",xy=(77.75,37.03),xytext=(77.75,36.8),ha="center",fontsize=12,weight="bold",arrowprops=dict(arrowstyle="-|>",lw=1.5))
h=[Patch(fc=cols[k],label=l) for k,l in [("Karakoram Province","Karakoram terrane"),("Kohistan Arc","Kohistan arc"),("Ladakh Arc","Ladakh arc"),("Himalayan Orogenic Belt","Indian Plate incl. Nanga Parbat–Haramosh Massif"),("South Pamir","Hindu Kush–South Pamir")]]
h+=[Line2D([],[],c="#7a0177",lw=2.2,label="Suture / terrane boundary (derived, ±5–10 km)"),Line2D([],[],c="#e31a1c",lw=1.1,label="Active fault (GEM GAF-DB)")]
h+=[Line2D([],[],marker=m,ls="",mfc=c,mec="k",ms=8 if k!="emerald" else 12,label=k) for k,(m,c) in mk.items() if (occ.gem_group==k).any()]
h+=[Line2D([],[],ls="",label="Opacity: grade A/B (published coords) > C (village geocode) > D (valley only)")]
ax.legend(handles=h,loc="lower right",fontsize=7,framealpha=.9)
ax.set_title("Gilgit-Baltistan — lithotectonic framework and documented gemstone occurrences (Stage 2)",fontsize=11)
fig.text(.01,.005,"Sources: domains & sutures derived from Hasterok et al. 2022 (Earth-Sci. Rev., Zenodo 10.5281/zenodo.6586972), small-scale; active faults GEM Global Active Faults DB; districts geoBoundaries ADM2 2019. "
 "Occurrences: literature compilation (see gb_known_occurrences.csv for citation and positional grade of each point). Points mark documented localities or the nearest settlement — NOT mine collars or deposits. Boundaries imply no position on disputed territory. 2026-12-05.",fontsize=6,wrap=True)
plt.tight_layout(rect=(0,.03,1,1)); plt.savefig(D+"fig_stage2_framework_occurrences.png"); print("map ok")
