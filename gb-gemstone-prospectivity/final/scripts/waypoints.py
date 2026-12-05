"""Field waypoints per priority target: (A) published mine coordinates, (B) stream/float sampling sites at DEM-derived
drainage points whose catchments drain top-decile ground, (C) outcrop inspection points (exposed bedrock, top-decile, reachable)."""
import glob, os, numpy as np, pandas as pd, geopandas as gpd, rasterio, warnings
from rasterio.warp import reproject, Resampling
from shapely.geometry import Point, shape
from rasterio.features import shapes, rasterize
np.in1d=np.isin
from pysheds.grid import Grid
from pysheds.sview import Raster
from scipy import ndimage
from score import load, indices
warnings.filterwarnings("ignore")
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"; R4=P+"stage4/rasters/"
G=gpd.read_file(P+"final/GB_gem_targets.gpkg",layer="targets").set_index("Target ID",drop=False)
occ=gpd.read_file(P+"stage2/gb_known_occurrences.gpkg",layer="occurrences").to_crs(32643)
roads=gpd.read_file(P+"stage4/roads_osm.gpkg"); rs=roads.sindex
# Optional overrides (used for the Baltistan run): ONLY=comma list of target ids, OUT=output gpkg,
# DEM_B/DEM_C = elevation ceilings for stream/outcrop points, ROAD_B/ROAD_C = max walk-in distance (m).
EV=os.environ; ONLY=set(EV["ONLY"].split(",")) if EV.get("ONLY") else None; OUT=EV.get("OUT","waypoints.gpkg")
DEM_B=float(EV.get("DEM_B",4300)); DEM_C=float(EV.get("DEM_C",4500)); ROAD_B=float(EV.get("ROAD_B",4000)); ROAD_C=float(EV.get("ROAD_C",3000))
MODEL={"Pegmatite":"pros_pegmatite_v20_pctile.tif","Ruby":"pros_ruby_spinel_pctile.tif","Emerald":"pros_emerald_pctile.tif"}
def nearest_road(pt):
    i=rs.nearest(pt,return_all=False)[1][0]; g=roads.geometry.iloc[i]; p=g.interpolate(g.project(pt)); return pt.distance(p),p,roads.highway.iloc[i]
WP=[]; CATCH=[]; CH=[]
for f in sorted(glob.glob("cubes/*.npz")):
    tid=os.path.basename(f)[:-4]
    if ONLY and tid not in ONLY: continue
    r=G.loc[tid]; c=load(f); T=c["T"]; H,W=c["blue"].shape
    I=indices(c); dem=c["dem"]
    key=[k for k in MODEL if r["Deposit model"].startswith(k)][0]
    pct=np.full((H,W),np.nan,"float32")
    with rasterio.open(R4+MODEL[key]) as s: reproject(rasterio.band(s,1),pct,dst_transform=T,dst_crs="EPSG:32643",resampling=Resampling.nearest)
    poly=r.geometry; inpoly=rasterize([(poly.buffer(500),1)],out_shape=(H,W),transform=T).astype(bool)
    xy=lambda row,col: T*(col+0.5,row+0.5)
    # ---------- (A) documented localities in/near target
    near=occ[occ.geometry.within(poly.buffer(1500))&occ.pos_grade.isin(list("ABC"))]
    for _,o in near.iterrows():
        d,rp,hw=nearest_road(o.geometry)
        WP.append(dict(target_id=tid,wp_type="A-documented locality",wp_id=f"{tid}-A-{o.occ_id[-3:]}",geometry=o.geometry,
            what=f"{o.locality}: {o.gems}",accuracy={"A":"published mine coordinate (~100 m)","B":"published locality (~1 km)","C":"settlement-level (1-5 km) - search radius"}[o.pos_grade],
            elev_m=float(np.nan),slope_deg=float(np.nan),road_m=round(d),road_pt=rp,detail=f"grade {o.pos_grade}; source: {str(o.sources)[:120]}"))
    # ---------- (B) drainage sampling sites
    tmp=f"/tmp/claude-0/s/576500582953/scratchpad/s7/dem_{tid}.tif"
    with rasterio.open(tmp,"w",driver="GTiff",width=W,height=H,count=1,dtype="float32",crs="EPSG:32643",transform=T,nodata=-9999) as d: d.write(np.nan_to_num(dem,nan=-9999).astype("float32"),1)
    gr=Grid.from_raster(tmp); dm=gr.read_raster(tmp)
    fl=gr.resolve_flats(gr.fill_depressions(gr.fill_pits(dm)))
    fd=gr.flowdir(fl); acc=np.asarray(gr.accumulation(fd)).astype("float64")
    thr=min(90.0,float(np.nanpercentile(pct[inpoly],75))); hi=np.nan_to_num(pct)>=thr; acc_hi=np.asarray(gr.accumulation(fd,weights=Raster(hi.astype('float64'),viewfinder=dm.viewfinder))).astype("float64")
    km2=acc*400/1e6; frac=np.where(acc>0,acc_hi/np.maximum(acc,1),0)
    chan=km2>=0.5; CH.append((tid,chan,T))
    cand=chan&(km2<=40)&(frac>=0.4)&(dem<DEM_B)&(I["slope"]<35)&inpoly
    rows,cols=np.where(cand)
    picked=[]
    if len(rows):
        sc=frac[rows,cols]*np.log10(km2[rows,cols]*10)
        for k in np.argsort(-sc):
            x,y=xy(rows[k],cols[k]); pt=Point(x,y)
            if any(pt.distance(p)<1200 for p in picked): continue
            d,rp,hw=nearest_road(pt)
            if d>ROAD_B: continue
            picked.append(pt)
            try:
                cm=gr.catchment(x=x,y=y,fdir=fd,xytype="coordinate"); cm=np.asarray(cm).astype("uint8")
                cpoly=[shape(g) for g,v in shapes(cm,mask=cm>0,transform=T)]; cpoly=max(cpoly,key=lambda g:g.area) if cpoly else None
            except Exception: cpoly=None
            wid=f"{tid}-S{len(picked)}"
            WP.append(dict(target_id=tid,wp_type="B-stream/float sample site",wp_id=wid,geometry=pt,
                what="Collect float + heavy-mineral (panned) stream sediment; inspect boulders for pegmatite, marble or vein fragments carrying gem minerals" ,
                accuracy="DEM-derived channel point (~30 m)",elev_m=round(float(dem[rows[k],cols[k]])),slope_deg=round(float(I['slope'][rows[k],cols[k]])),road_m=round(d),road_pt=rp,
                detail=f"catchment {km2[rows[k],cols[k]]:.1f} km2, {100*frac[rows[k],cols[k]]:.0f}% of it in high-score ground (pctile >= {thr:.0f})"))
            if cpoly is not None: CATCH.append(dict(target_id=tid,wp_id=wid,area_km2=round(cpoly.area/1e6,2),geometry=cpoly))
            if len(picked)>=4: break
    # ---------- (C) outcrop inspection points
    oc=I["valid"]&(I["slope"]>=25)&(I["slope"]<=50)&(dem<DEM_C)&(np.nan_to_num(pct)>=thr)&inpoly
    lab,n=ndimage.label(oc)
    if n:
        sizes=ndimage.sum(oc,lab,range(1,n+1)); meanp=ndimage.mean(np.nan_to_num(pct),lab,range(1,n+1))
        order=np.argsort(-(sizes*meanp)); chosen=[]
        for k in order:
            if sizes[k]<25: break           # >= 1 ha of exposed bedrock
            rr,cc=np.where(lab==k+1); j=np.argmin((rr-rr.mean())**2+(cc-cc.mean())**2)
            x,y=xy(rr[j],cc[j]); pt=Point(x,y)
            if any(pt.distance(p)<800 for p in chosen): continue
            d,rp,hw=nearest_road(pt)
            if d>ROAD_C: continue
            chosen.append(pt)
            look={"Pegmatite":"pale pegmatite/aplite dykes, quartz-feldspar pockets, schorl/coloured tourmaline, beryl, mica books",
                  "Ruby":"white/grey marble bands, phlogopite-rich layers, red-pink corundum/spinel grains (UV lamp)",
                  "Emerald":"contacts of pale veins/pegmatite with dark amphibolite/ultramafic rock; green beryl, phlogopite schist"}[key]
            WP.append(dict(target_id=tid,wp_type="C-outcrop inspection point",wp_id=f"{tid}-C{len(chosen)}",geometry=pt,what="Look for: "+look,
                accuracy="20 m pixel cluster centre",elev_m=round(float(dem[rr[j],cc[j]])),slope_deg=round(float(I['slope'][rr[j],cc[j]])),road_m=round(d),road_pt=rp,
                detail=f"{sizes[k]*0.04:.1f} ha exposed bedrock (S2 {str(c['date'])}), slope 25-50 deg, model pctile {meanp[k]:.0f}"))
            if len(chosen)>=3: break
    os.remove(tmp)
    print(tid, sum(w["target_id"]==tid for w in WP), flush=True)
W=gpd.GeoDataFrame(WP,crs=32643)
W4=W.to_crs(4326); W["lat"]=W4.geometry.y.round(6); W["lon"]=W4.geometry.x.round(6)
rp=gpd.GeoSeries(W.road_pt,crs=32643).to_crs(4326); W["road_access_lat"]=rp.y.round(6); W["road_access_lon"]=rp.x.round(6)
W=W.drop(columns="road_pt")
W.to_file(OUT,layer="waypoints",driver="GPKG")
gpd.GeoDataFrame(CATCH,crs=32643).to_file(OUT,layer="catchments",driver="GPKG")
import pickle; pickle.dump(CH,open(OUT.replace(".gpkg","_channels.pkl") if OUT!="waypoints.gpkg" else "channels.pkl","wb"))
print(W.wp_type.value_counts())
