import numpy as np, pandas as pd, geopandas as gpd, matplotlib, pickle, os, zipfile, html
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from pyproj import Transformer
from score import load
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"; O=P+"final/field_waypoints/baltistan/"; os.makedirs(O,exist_ok=True)
W=gpd.read_file("waypoints_balt.gpkg",layer="waypoints"); C=gpd.read_file("waypoints_balt.gpkg",layer="catchments")
BALT=["Skardu","Shigar","Ghanche","Kharmang"]
dist=gpd.read_file(P+"stage1/gb_aoi.gpkg",layer="districts_adm2_2019").to_crs(32643); dist=dist[dist.district.isin(BALT)]
W=W[W.within(dist.union_all())].copy()                                   # keep points inside Baltistan only
occ=gpd.read_file(P+"stage2/gb_known_occurrences.gpkg",layer="occurrences").to_crs(32643); occ=occ[occ.pos_grade.isin(list("ABCD"))]
G=gpd.read_file(P+"final/GB_gem_targets.gpkg",layer="targets").set_index("Target ID",drop=False)
roads=gpd.read_file(P+"stage4/roads_osm.gpkg"); CH={t:(ch,T) for t,ch,T in pickle.load(open("waypoints_balt_channels.pkl","rb"))}
Gb=G[G.target_id.isin(set(W.target_id))] if "target_id" in G else G.loc[sorted(set(W.target_id))]
Gb=Gb.assign(_t=Gb["Top-20 rank"].fillna(999),_g=Gb.index.str.contains("-G").astype(int)).sort_values(["_g","_t","Prospectivity score (0-100)"],ascending=[True,True,False])
order=list(Gb.index)
# remove duplicate B/C points where overlapping targets (greenfield vs ranked) picked the same spot: keep the higher-priority target's
W["_o"]=W.target_id.map({t:i for i,t in enumerate(order)}); W=W.sort_values("_o")
keep=[]; seen=[]
for i,p in W.iterrows():
    if p.wp_type[0]!="A" and any(p.geometry.distance(q)<300 for q in seen): continue
    keep.append(i); seen.append(p.geometry) if p.wp_type[0]!="A" else None
W=W.loc[keep].drop(columns="_o")
# merge documented localities sharing one geocode (same settlement point)
A=W[W.wp_type.str.startswith("A")].copy(); A["k"]=A.target_id+A.lat.round(5).astype(str)+A.lon.round(5).astype(str)
agg=A.groupby("k").agg(target_id=("target_id","first"),wp_type=("wp_type","first"),geometry=("geometry","first"),what=("what"," || ".join),accuracy=("accuracy","first"),
    elev_m=("elev_m","first"),slope_deg=("slope_deg","first"),road_m=("road_m","first"),detail=("detail",lambda x:" || ".join(x)),lat=("lat","first"),lon=("lon","first"),
    road_access_lat=("road_access_lat","first"),road_access_lon=("road_access_lon","first"),n_loc=("what","size")).reset_index(drop=True)
agg.loc[agg.n_loc>1,"accuracy"]=agg.loc[agg.n_loc>1,"accuracy"]+f" - several localities share this settlement geocode"
W=pd.concat([gpd.GeoDataFrame(agg.drop(columns="n_loc"),crs=W.crs),W[~W.wp_type.str.startswith("A")]],ignore_index=True)
W=gpd.GeoDataFrame(W,crs=32643)
W=W.assign(_o=W.target_id.map({t:i for i,t in enumerate(order)})).sort_values(["_o","wp_type"]).drop(columns="_o").reset_index(drop=True)
W["district"]=[dist.district.iloc[int(np.argmin(dist.distance(g)))] for g in W.geometry]
dd=[occ.distance(g).min()/1e3 for g in W.geometry]; W["dist_doc_km"]=np.round(dd,2)
W["nearest_doc"]=[occ.locality.iloc[int(np.argmin(occ.distance(g)))] for g in W.geometry]
W["status"]=np.where(W.wp_type.str.startswith("A"),"DOCUMENTED (published record)",np.where(W.dist_doc_km>2,"UNDOCUMENTED (>2 km from any record)","near a documented record (<2 km)"))
def acc(p):
    f=[]
    if pd.notna(p.elev_m) and p.elev_m>=4300: f.append("HIGH >4300 m: Jul-Sep only, acclimatise")
    lim=4000 if p.wp_type[0]=="B" else 3000
    if p.wp_type[0]!="A" and p.road_m>lim: f.append(f"REMOTE: {p.road_m/1000:.1f} km off-road walk-in")
    return "; ".join(f) or "standard (road-side or short walk)"
W["access_note"]=[acc(p) for _,p in W.iterrows()]# short labels
W["n"]=W.groupby("target_id").cumcount()+1
W["label"]=W.wp_type.str[0]+W.groupby(["target_id",W.wp_type.str[0]]).cumcount().add(1).astype(str)
W["_old"]=W.wp_id
W["wp_id"]=W.target_id+"-"+W.label
C["wp_id"]=C.wp_id.map(dict(zip(W._old,W.wp_id))); C=C[C.wp_id.notna()]; W=W.drop(columns="_old")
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
    title=f"{tid}" + (f"  (Top-20 #{int(r['Top-20 rank'])})" if pd.notna(r["Top-20 rank"]) else ("  (greenfield - no documented occurrence)" if "-G" in tid else "  (ranked target)"))
    fig.text(.04,.955,title+f" - {r['Locality']}, {r['District']}",fontsize=15,weight="bold")
    fig.text(.04,.932,f"{r['Gemstone']} | {r['Deposit model']} | score {r['Prospectivity score (0-100)']} | confidence {r['Confidence level']} | {r['Recommendation']}",fontsize=9.5)
    # table
    tb=fig.add_axes([0.64,0.08,0.35,0.84]); tb.axis("off")
    rows=[[p.label,f"{p.lat:.5f}",f"{p.lon:.5f}","" if pd.isna(p.elev_m) else f"{p.elev_m:.0f}",f"{p.road_m/1000:.1f}",{"D":"Doc","U":"NEW","n":"near"}[p.status[0]]] for _,p in w.iterrows()]
    if rows:
        t=tb.table(cellText=rows,colLabels=["WP","Lat (N)","Lon (E)","Elev m","Road km","Status"],loc="upper left",cellLoc="left",colWidths=[.09,.19,.19,.12,.12,.1])
        t.auto_set_font_size(False); t.set_fontsize(8.2); t.scale(1,1.25)
    notes=[]
    for _,p in w.iterrows():
        notes.append(f"{p.label}: {p.what[:95]}{'...' if len(p.what)>95 else ''} [{p.detail[:80]}]")
    tb.text(0,0.0,"\n".join(notes[:18]),fontsize=6.3,va="bottom",family="DejaVu Sans",wrap=True)
    fig.text(.04,.035,f"Image: Sentinel-2 L2A {c['scene']} ({c['date']}), true colour 20 m. Terrain/drainage: Copernicus DEM GLO-30. Roads: OpenStreetMap 2026-12-05. Model: Stage 4 prospectivity. "+
             ("RUBY BELT CAVEAT: this target depends on the MKT suture position, uncertain by 15-20 km; treat as a test of the hypothesis. " if "Ruby" in r["Deposit model"] else "")+"Waypoints are where to LOOK and SAMPLE; they are not detected gem deposits. Grade C localities are settlement-level (1-5 km): search the surroundings. Check licence, park (CKNP) status and community consent before any visit.",fontsize=7,wrap=True)
    fig.savefig(f"pages/{len(os.listdir('pages')):03d}_{tid}.jpg",dpi=100,pil_kwargs=dict(quality=80)); 
    plt.close(fig)
import shutil; shutil.rmtree("pages",ignore_errors=True); os.makedirs("pages")
def overview():
    fig=plt.figure(figsize=(16.5,11.7),dpi=110); ax=fig.add_axes([0.04,0.07,0.62,0.86])
    dist.boundary.plot(ax=ax,color="k",lw=1)
    for _,d in dist.iterrows(): c=d.geometry.representative_point(); ax.text(c.x,c.y,d.district,fontsize=13,color="0.35",weight="bold",ha="center")
    rb=roads.cx[dist.total_bounds[0]:dist.total_bounds[2],dist.total_bounds[1]:dist.total_bounds[3]]; rb.plot(ax=ax,color="#ff8c00",lw=.5)
    G.loc[order].boundary.plot(ax=ax,color="0.5",lw=.6)
    for st,col,m,lab in [("D","#ffd700","*","Documented locality"),("n","#7fb3ff","o","New point within 2 km of a record"),("U","#e6007e","o","UNDOCUMENTED point (>2 km from any record)")]:
        s=W[W.status.str[0]==st]; ax.scatter(s.geometry.x,s.geometry.y,c=col,marker=m,s=60 if m=="*" else 14,edgecolor="k",lw=.3,label=f"{lab} ({len(s)})",zorder=5)
    for t in order:
        c=G.loc[t].geometry.centroid; ax.text(c.x+800,c.y+800,t.replace("GB-",""),fontsize=6.5,zorder=6)
    x0,x1,y0,y1=*ax.get_xlim(),*ax.get_ylim(); ax.plot([x0+5e3,x0+55e3],[y0+5e3]*2,c="k",lw=4); ax.text(x0+30e3,y0+7e3,"50 km",ha="center")
    ax.annotate("N",xy=(x1-8e3,y1-5e3),xytext=(x1-8e3,y1-25e3),ha="center",fontsize=14,weight="bold",arrowprops=dict(arrowstyle="-|>",lw=2))
    ax.legend(loc="lower right",fontsize=9); ax.set_xlabel("Easting (m) UTM 43N"); ax.set_ylabel("Northing (m)"); ax.grid(alpha=.3)
    fig.text(.04,.955,"Baltistan (Skardu, Shigar, Ghanche, Kharmang): field waypoints for gemstone exploration",fontsize=16,weight="bold")
    tb=fig.add_axes([0.68,0.07,0.31,0.86]); tb.axis("off")
    S=W.groupby("target_id").agg(n=("wp_id","size"),new=("status",lambda x:(x.str[0]=="U").sum())).reindex(order).fillna(0).astype(int)
    def same(t):
        if S.loc[t,"n"]>0: return S.loc[t,"n"],S.loc[t,"new"]
        o=[(G.loc[u].geometry.intersection(G.loc[t].geometry).area,u) for u in order if u!=t and S.loc[u,"n"]>0]; o=max(o)
        return ("see "+o[1].replace("GB-",""),"") if o[0]>0 else (0,0)
    rows=[[t.replace("GB-",""),G.loc[t,"District"],str(G.loc[t,"Gemstone"]).split(" (")[0],f"{G.loc[t,'Prospectivity score (0-100)']:.0f}",*same(t)] for t in order]
    tt=tb.table(cellText=rows,colLabels=["Target","District","Gem","Score","WPs","New"],loc="upper left",cellLoc="left",colWidths=[.15,.16,.22,.1,.15,.08]); tt.auto_set_font_size(False); tt.set_fontsize(7.4); tt.scale(1,1.12)
    fig.text(.04,.03,"No waypoints possible (glaciated / median elevation >4,950 m): "+", ".join(t.replace("GB-","") for t in NOWP)+". \"see Txxx\" = greenfield target on the same ground as that ranked target; its points are listed there. "+"Districts: geoBoundaries 2019 (Roundu within Skardu). Roads: OSM 2026-12-05. Greenfield ruby targets depend on an uncertain suture position. Most Baltistan targets may lie in or near Central Karakoram National Park (boundary not available): verify before any visit. Points are sampling/inspection locations, not deposits.",fontsize=8,wrap=True)
    fig.savefig("pages/000_overview.jpg",dpi=100,pil_kwargs=dict(quality=82)); plt.close(fig)
NOWP=sorted(set(G[G.District.isin(BALT)].index)-set(order))
overview()
for tid in order:
    if (W.target_id==tid).any(): page(None,tid)
from PIL import Image
ims=[Image.open("pages/"+f).convert("RGB") for f in sorted(os.listdir("pages"))]
ims[0].save(O+"GB_BALTISTAN_field_atlas.pdf",save_all=True,append_images=ims[1:],resolution=100)
# exports
W2=W.copy(); W2["target_rank"]=W2.target_id.map(G["Top-20 rank"])
cols=["wp_id","target_id","target_rank","district","status","dist_doc_km","nearest_doc","access_note","wp_type","lat","lon","elev_m","slope_deg","what","accuracy","detail","road_m","road_access_lat","road_access_lon"]
def export(W2,C,NAME):
    W2[cols].to_csv(O+NAME+".csv",index=False)
    W2[cols+["geometry"]].to_file(O+NAME+".gpkg",layer="waypoints",driver="GPKG"); C.to_file(O+NAME+".gpkg",layer="sample_catchments",driver="GPKG")
    gsym={"A":"Flag, Red","B":"Water Source","C":"Summit"}
    with open(O+NAME+".gpx","w") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="GB gemstone prospectivity study" xmlns="http://www.topografix.com/GPX/1/1">\n')
        for _,p in W2.iterrows():
            e="" if pd.isna(p.elev_m) else f"<ele>{p.elev_m:.0f}</ele>"
            f.write(f'<wpt lat="{p.lat:.6f}" lon="{p.lon:.6f}">{e}<name>{html.escape(p.wp_id)}</name><desc>{html.escape(p.status+" | "+p.wp_type+": "+p.what+" | "+p.detail+" | road access "+f"{p.road_access_lat:.5f},{p.road_access_lon:.5f}")}</desc><sym>{gsym[p.wp_type[0]]}</sym></wpt>\n')
        f.write("</gpx>\n")
    k=W2.to_crs(4326).copy(); k["Name"]=k.wp_id; k["Description"]=k.status+" | "+k.wp_type+": "+k.what+" | "+k.detail+" | access: "+k.access_note+" | road access point "+k.road_access_lat.round(5).astype(str)+", "+k.road_access_lon.round(5).astype(str)
    kml=O+"tmp.kml"
    first=True
    for t in ["A","B","C"]:
        sub=k[k.wp_type.str[0]==t][["Name","Description","geometry"]]
        sub.to_file(kml,layer={"A":"A documented localities","B":"B stream-float sample sites","C":"C outcrop inspection points"}[t],driver="LIBKML",mode="w" if first else "a"); first=False
    C.to_crs(4326).assign(Name=C.wp_id+" catchment")[["Name","geometry"]].to_file(kml,layer="Sample-site catchments",driver="LIBKML",mode="a")
    with zipfile.ZipFile(O+NAME+".kmz","w",zipfile.ZIP_DEFLATED) as z: z.write(kml,"doc.kml")
    os.remove(kml); print(NAME,len(W2),"waypoints;",W2.wp_type.value_counts().to_dict())
W2=W2.assign(_o=W2.target_id.map({t:i for i,t in enumerate(order)}))
def sv(d): return d.sort_values(["_o","label"])
export(sv(W2),C[C.wp_id.isin(W2.wp_id)],"GB_BALTISTAN_waypoints")
U=W2[W2.status.str.startswith("UNDOC")]; export(sv(U),C[C.wp_id.isin(U.wp_id)],"GB_BALTISTAN_waypoints_UNDOCUMENTED")
