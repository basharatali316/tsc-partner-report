import numpy as np, pandas as pd, geopandas as gpd, matplotlib, pickle, os, zipfile, html
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from pyproj import Transformer
from score import load
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"; O=P+"final/field_waypoints/"
W=gpd.read_file("waypoints.gpkg",layer="waypoints"); C=gpd.read_file("waypoints.gpkg",layer="catchments")
G=gpd.read_file(P+"final/GB_gem_targets.gpkg",layer="targets").set_index("Target ID",drop=False)
roads=gpd.read_file(P+"stage4/roads_osm.gpkg"); CH={t:(ch,T) for t,ch,T in pickle.load(open("channels.pkl","rb"))}
order=list(G[G["Top-20 rank"].notna()].sort_values("Top-20 rank").index)+sorted(set(W.target_id)-set(G[G["Top-20 rank"].notna()].index))
# merge documented localities sharing one geocode (same settlement point)
A=W[W.wp_type.str.startswith("A")].copy(); A["k"]=A.target_id+A.lat.round(5).astype(str)+A.lon.round(5).astype(str)
agg=A.groupby("k").agg(target_id=("target_id","first"),wp_type=("wp_type","first"),geometry=("geometry","first"),what=("what"," || ".join),accuracy=("accuracy","first"),
    elev_m=("elev_m","first"),slope_deg=("slope_deg","first"),road_m=("road_m","first"),detail=("detail",lambda x:" || ".join(x)),lat=("lat","first"),lon=("lon","first"),
    road_access_lat=("road_access_lat","first"),road_access_lon=("road_access_lon","first"),n_loc=("what","size")).reset_index(drop=True)
agg.loc[agg.n_loc>1,"accuracy"]=agg.loc[agg.n_loc>1,"accuracy"]+f" - several localities share this settlement geocode"
W=pd.concat([gpd.GeoDataFrame(agg.drop(columns="n_loc"),crs=W.crs),W[~W.wp_type.str.startswith("A")]],ignore_index=True)
W=gpd.GeoDataFrame(W,crs=32643)
# short labels
W["n"]=W.groupby("target_id").cumcount()+1
W["label"]=W.wp_type.str[0]+W.groupby(["target_id",W.wp_type.str[0]]).cumcount().add(1).astype(str)
W["wp_id"]=W.target_id+"-"+W.label
sym={"A":("*","#ffd700",170),"B":("^","#00e5ff",90),"C":("o","#ff3d7f",70)}
tr=Transformer.from_crs(32643,4326,always_xy=True)
def page(pdf,tid):
    r=G.loc[tid]; c=load(f"cubes/{tid}.npz"); T=c["T"]; H,Wd=c["blue"].shape
    rgb=np.dstack([c["red"],c["green"],c["blue"]])/10000; rgb=np.clip((rgb-0.02)/(np.nanpercentile(rgb,99)-0.02),0,1)**0.8
    ext=[T.c/1e3,(T.c+Wd*20)/1e3,(T.f-H*20)/1e3,T.f/1e3]
    fig=plt.figure(figsize=(16.5,11.7),dpi=110); ax=fig.add_axes([0.04,0.08,0.58,0.84])
    ax.imshow(rgb,extent=ext)
    ch,_=CH[tid]; ax.imshow(np.where(ch,1,np.nan),extent=ext,cmap="winter",alpha=.55,interpolation="nearest")
    gpd.GeoSeries([r.geometry],crs=32643).scale(1e-3,1e-3,origin=(0,0)).boundary.plot(ax=ax,color="yellow",lw=1.6,ls="--")
    cc=C[C.target_id==tid]
    if len(cc): cc.set_geometry(cc.geometry.scale(1e-3,1e-3,origin=(0,0))).boundary.plot(ax=ax,color="#00e5ff",lw=.8)
    rr=roads.cx[ext[0]*1e3:ext[1]*1e3,ext[2]*1e3:ext[3]*1e3]
    if len(rr): rr.set_geometry(rr.geometry.scale(1e-3,1e-3,origin=(0,0))).plot(ax=ax,color="#ff8c00",lw=1.0)
    w=W[W.target_id==tid]
    for _,p in w.iterrows():
        m,col,s=sym[p.wp_type[0]]; x,y=p.geometry.x/1e3,p.geometry.y/1e3
        if not(ext[0]<x<ext[1] and ext[2]<y<ext[3]): continue
        ax.scatter(x,y,marker=m,s=s,c=col,edgecolor="k",lw=.8,zorder=10)
        ax.text(x+.12,y+.12,p.label,fontsize=8.5,weight="bold",color="k",zorder=11,bbox=dict(fc="w",ec="none",alpha=.75,pad=.5),clip_on=True)
    ax.set_xlim(ext[0],ext[1]); ax.set_ylim(ext[2],ext[3]); ax.grid(True,color="w",lw=.4,alpha=.6)
    ax.set_xlabel("Easting (km), UTM 43N / EPSG:32643"); ax.set_ylabel("Northing (km)")
    L=1.0 if (ext[1]-ext[0])<14 else 2.0; x0,y0=ext[0]+.4,ext[2]+.4
    ax.plot([x0,x0+L],[y0,y0],c="k",lw=5,solid_capstyle="butt"); ax.plot([x0+L/2,x0+L],[y0,y0],c="w",lw=3,solid_capstyle="butt")
    ax.text(x0+L/2,y0+.18,f"0   {L/2:g}   {L:g} km",ha="center",fontsize=8,bbox=dict(fc="w",ec="none",alpha=.8,pad=1))
    ax.annotate("N",xy=(ext[1]-.5,ext[3]-.3),xytext=(ext[1]-.5,ext[3]-1.3),ha="center",fontsize=14,weight="bold",color="w",arrowprops=dict(arrowstyle="-|>",color="w",lw=2))
    ax.legend(handles=[Line2D([],[],marker="*",ls="",mfc="#ffd700",mec="k",ms=13,label="A  documented locality (published / settlement-level)"),
        Line2D([],[],marker="^",ls="",mfc="#00e5ff",mec="k",ms=9,label="B  stream/float sample site (outline = its catchment)"),
        Line2D([],[],marker="o",ls="",mfc="#ff3d7f",mec="k",ms=8,label="C  outcrop inspection point"),
        Line2D([],[],c="#00b3b3",lw=3,label="DEM drainage (>0.5 km2)"),Line2D([],[],c="#ff8c00",lw=1.5,label="OSM road/track"),
        Line2D([],[],c="yellow",ls="--",lw=1.5,label="Target polygon")],loc="upper left",fontsize=7.5,framealpha=.9)
    title=f"{tid}" + (f"  (Top-20 #{int(r['Top-20 rank'])})" if pd.notna(r["Top-20 rank"]) else "  (road-side hypothesis test)")
    fig.text(.04,.955,title+f" - {r['Locality']}, {r['District']}",fontsize=15,weight="bold")
    fig.text(.04,.932,f"{r['Gemstone']} | {r['Deposit model']} | score {r['Prospectivity score (0-100)']} | confidence {r['Confidence level']} | {r['Recommendation']}",fontsize=9.5)
    # table
    tb=fig.add_axes([0.64,0.08,0.35,0.84]); tb.axis("off")
    rows=[[p.label,f"{p.lat:.5f}",f"{p.lon:.5f}","" if pd.isna(p.elev_m) else f"{p.elev_m:.0f}",f"{p.road_m/1000:.1f}"] for _,p in w.iterrows()]
    if rows:
        t=tb.table(cellText=rows,colLabels=["WP","Lat (N)","Lon (E)","Elev m","Road km"],loc="upper left",cellLoc="left",colWidths=[.1,.2,.2,.13,.13])
        t.auto_set_font_size(False); t.set_fontsize(8.2); t.scale(1,1.25)
    notes=[]
    for _,p in w.iterrows():
        notes.append(f"{p.label}: {p.what[:95]}{'...' if len(p.what)>95 else ''} [{p.detail[:80]}]")
    tb.text(0,0.0,"\n".join(notes[:18]),fontsize=6.3,va="bottom",family="DejaVu Sans",wrap=True)
    fig.text(.04,.035,f"Image: Sentinel-2 L2A {c['scene']} ({c['date']}), true colour 20 m. Terrain/drainage: Copernicus DEM GLO-30. Roads: OpenStreetMap 2026-12-05. Model: Stage 4 prospectivity. "
             "Waypoints are where to LOOK and SAMPLE; they are not detected gem deposits. Grade C localities are settlement-level (1-5 km): search the surroundings. Check licence, park (CKNP) status and community consent before any visit.",fontsize=7,wrap=True)
    fig.savefig(f"pages/{len(os.listdir('pages')):03d}_{tid}.jpg",dpi=100,pil_kwargs=dict(quality=80)); 
    if tid in ("GB-T002","GB-T004"): fig.savefig(f"preview_{tid}.png",dpi=80)
    plt.close(fig)
import shutil; shutil.rmtree("pages",ignore_errors=True); os.makedirs("pages")
for tid in order: page(None,tid)
from PIL import Image
ims=[Image.open("pages/"+f).convert("RGB") for f in sorted(os.listdir("pages"))]
ims[0].save(O+"GB_field_atlas_waypoints.pdf",save_all=True,append_images=ims[1:],resolution=100)
# exports
W2=W.copy(); W2["target_rank"]=W2.target_id.map(G["Top-20 rank"])
cols=["wp_id","target_id","target_rank","wp_type","lat","lon","elev_m","slope_deg","what","accuracy","detail","road_m","road_access_lat","road_access_lon"]
W2.sort_values(["target_rank","target_id","label"],na_position="last")[cols].to_csv(O+"GB_field_waypoints.csv",index=False)
W2[cols+["geometry"]].to_file(O+"GB_field_waypoints.gpkg",layer="waypoints",driver="GPKG"); C.to_file(O+"GB_field_waypoints.gpkg",layer="sample_catchments",driver="GPKG")
gsym={"A":"Flag, Red","B":"Water Source","C":"Summit"}
with open(O+"GB_field_waypoints.gpx","w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="GB gemstone prospectivity study" xmlns="http://www.topografix.com/GPX/1/1">\n')
    for _,p in W2.sort_values(["target_rank","target_id","label"],na_position="last").iterrows():
        e="" if pd.isna(p.elev_m) else f"<ele>{p.elev_m:.0f}</ele>"
        f.write(f'<wpt lat="{p.lat:.6f}" lon="{p.lon:.6f}">{e}<name>{html.escape(p.wp_id)}</name><desc>{html.escape(p.wp_type+": "+p.what+" | "+p.detail+" | road access "+f"{p.road_access_lat:.5f},{p.road_access_lon:.5f}")}</desc><sym>{gsym[p.wp_type[0]]}</sym></wpt>\n')
    f.write("</gpx>\n")
k=W2.to_crs(4326).copy(); k["Name"]=k.wp_id; k["Description"]=k.wp_type+": "+k.what+" | "+k.detail
kml=O+"tmp.kml"
first=True
for t in ["A","B","C"]:
    sub=k[k.wp_type.str[0]==t][["Name","Description","geometry"]]
    sub.to_file(kml,layer={"A":"A documented localities","B":"B stream-float sample sites","C":"C outcrop inspection points"}[t],driver="LIBKML",mode="w" if first else "a"); first=False
C.to_crs(4326).assign(Name=C.wp_id+" catchment")[["Name","geometry"]].to_file(kml,layer="Sample-site catchments",driver="LIBKML",mode="a")
with zipfile.ZipFile(O+"GB_field_waypoints.kmz","w",zipfile.ZIP_DEFLATED) as z: z.write(kml,"doc.kml")
os.remove(kml); print(len(W2),"waypoints;",W2.wp_type.value_counts().to_dict())
