import numpy as np, geopandas as gpd, rasterio, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pyproj import Transformer
import grid
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"
dist=gpd.read_file(P+"stage1/gb_aoi.gpkg",layer="districts_adm2_2019").to_crs(grid.CRS)
aoi=gpd.read_file(P+"stage1/gb_aoi.gpkg",layer="aoi").to_crs(grid.CRS)
sut=gpd.read_file(P+"stage2/gb_structure.gpkg",layer="sutures_derived").to_crs(grid.CRS)
occ=gpd.read_file(P+"stage2/gb_known_occurrences.gpkg",layer="occurrences").to_crs(grid.CRS)
EXT=[grid.T.c/1e3,(grid.T.c+grid.W*grid.RES)/1e3,(grid.T.f-grid.H*grid.RES)/1e3,grid.T.f/1e3]
def read(name,band=1,step=2):
    with rasterio.open(grid.R+name) as s: return s.read(band)[::step,::step]
def frame(title,sources,figsize=(15,9.2),sut_on=True,occ_on=False,occ_sel=None):
    fig,ax=plt.subplots(figsize=figsize,dpi=170)
    ax.set_xlim(EXT[0]+5,EXT[1]-5); ax.set_ylim(EXT[2]+5,EXT[3]-5); ax.set_aspect("equal")
    ax.set_xlabel("Easting (km), WGS84 / UTM zone 43N (EPSG:32643)"); ax.set_ylabel("Northing (km)")
    ax.set_title(title,fontsize=11)
    fig.text(.01,.008,sources+"  Boundaries imply no position on disputed territory. Grid north ≈ true north (convergence < 2°).",fontsize=6.3,wrap=True)
    return fig,ax
def overlays(ax,sut_on=True,occ_on=False,occ_sel=None,lw=.5,dcol="k"):
    d=dist.copy(); d.geometry=d.geometry.scale(1e-3,1e-3,origin=(0,0)); d.boundary.plot(ax=ax,color=dcol,lw=lw,zorder=4)
    if sut_on:
        s=sut.copy(); s.geometry=s.geometry.scale(1e-3,1e-3,origin=(0,0)); s.plot(ax=ax,color="#ff00ff",lw=1.4,zorder=5)
    if occ_on:
        o=occ if occ_sel is None else occ[occ_sel(occ)]; o=o[o.pos_grade.isin(list("ABC"))]
        ax.scatter(o.geometry.x/1e3,o.geometry.y/1e3,s=14,marker="o",facecolor="none",edgecolor="cyan",lw=.9,zorder=6)
    # graticule
    tr=Transformer.from_crs(4326,grid.CRS,always_xy=True)
    for lon in np.arange(72.5,78.01,0.5):
        la=np.linspace(34.3,37.3,50); x,y=tr.transform(np.full_like(la,lon),la); ax.plot(x/1e3,y/1e3,c="grey",lw=.35,ls=":",zorder=3)
        if 72.6<lon<77.9: ax.text(x[-1]/1e3,EXT[3]-12,f"{lon:.1f}°E",fontsize=6,color="#444",ha="center")
    for lat in np.arange(34.5,37.01,0.5):
        lo=np.linspace(72.2,78.2,50); x,y=tr.transform(lo,np.full_like(lo,lat)); ax.plot(x/1e3,y/1e3,c="grey",lw=.35,ls=":",zorder=3)
        ax.text(EXT[0]+8,y[0]/1e3+(y[1]-y[0])/1e3*3,f"{lat:.1f}°N",fontsize=6,color="#444")
    x0,y0=EXT[0]+20,EXT[2]+18; ax.plot([x0,x0+50],[y0,y0],c="k",lw=4,solid_capstyle="butt",zorder=7); ax.plot([x0+25,x0+50],[y0,y0],c="w",lw=2.4,solid_capstyle="butt",zorder=8)
    ax.text(x0+25,y0+5,"0      25      50 km",ha="center",fontsize=7,zorder=8,bbox=dict(fc="w",ec="none",alpha=.7,pad=1))
    ax.annotate("N",xy=(EXT[1]-25,EXT[3]-20),xytext=(EXT[1]-25,EXT[3]-55),ha="center",fontsize=13,weight="bold",arrowprops=dict(arrowstyle="-|>",lw=2),zorder=8)
def stretch(a,p=(2,98)):
    lo,hi=np.nanpercentile(a,p); return np.clip((a-lo)/(hi-lo),0,1)
