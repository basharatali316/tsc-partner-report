"""Rank Baltistan targets by EASY EXPOSED BEDROCK: snow-free, unvegetated, unshadowed Sentinel-2 pixels on slopes >= 38 deg
(steeper than the ~33-37 deg angle of repose of scree/talus, so mostly in-situ rock faces, not loose debris or fans),
below 4,000 m and within 1.5 km of an OSM road/track. Then pick outcrop points on that ground."""
import glob, os, numpy as np, pandas as pd, geopandas as gpd, rasterio, warnings
from rasterio.warp import reproject, Resampling
from rasterio.features import rasterize
from scipy import ndimage
from shapely.geometry import Point
from score import load, indices, scores
warnings.filterwarnings("ignore")
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"; R4=P+"stage4/rasters/"; O=P+"final/field_waypoints/baltistan/easy_rock/"; os.makedirs(O,exist_ok=True)
BALT=["Skardu","Shigar","Ghanche","Kharmang"]
G=gpd.read_file(P+"final/GB_gem_targets.gpkg",layer="targets").set_index("Target ID",drop=False); G=G[G.District.isin(BALT)]
dist=gpd.read_file(P+"stage1/gb_aoi.gpkg",layer="districts_adm2_2019").to_crs(32643); balt=dist[dist.district.isin(BALT)].union_all()
occ=gpd.read_file(P+"stage2/gb_known_occurrences.gpkg",layer="occurrences").to_crs(32643); occ=occ[occ.pos_grade.isin(list("ABCD"))]
roads=gpd.read_file(P+"stage4/roads_osm.gpkg"); rs=roads.sindex
MODEL={"Pegmatite":"pros_pegmatite_v20_pctile.tif","Ruby":"pros_ruby_spinel_pctile.tif","Emerald":"pros_emerald_pctile.tif"}
ROCK_SLOPE=38; MAXEL=4000; ROADMAX=1500
rows=[]; pts=[]
for tid in G.index:
    f=f"cubes/{tid}.npz"
    if not os.path.exists(f): continue
    r=G.loc[tid]; c=load(f); T=c["T"]; H,W=c["blue"].shape; I=indices(c); S=scores(I); dem=c["dem"]
    key=[k for k in MODEL if r["Deposit model"].startswith(k)][0]
    pct=np.full((H,W),np.nan,"float32")
    with rasterio.open(R4+MODEL[key]) as s: reproject(rasterio.band(s,1),pct,dst_transform=T,dst_crs="EPSG:32643",resampling=Resampling.nearest)
    inpoly=rasterize([(r.geometry.buffer(500).intersection(balt),1)],out_shape=(H,W),transform=T).astype(bool)
    rr=roads[roads.intersects(r.geometry.buffer(4000))]
    rmask=rasterize([(g,1) for g in rr.geometry],out_shape=(H,W),transform=T,all_touched=True).astype(bool) if len(rr) else np.zeros((H,W),bool)
    droad=ndimage.distance_transform_edt(~rmask)*20 if rmask.any() else np.full((H,W),9e9)
    med=float(np.nanmedian(pct[inpoly]))
    bare=I["valid"]&inpoly
    rock=bare&(I["slope"]>=ROCK_SLOPE)&(dem<MAXEL)&(np.nan_to_num(pct)>=med)
    easy=rock&(droad<=ROADMAX)
    gentle=bare&(I["slope"]<25)           # fans, terraces, valley fill = "dirt"
    hint=S["marble"] if key=="Ruby" else S["felsic"]
    rows.append(dict(target_id=tid,locality=r["Locality"],district=r["District"],gem=str(r["Gemstone"]).split(" (")[0],score=r["Prospectivity score (0-100)"],
        easy_rock_ha=round(easy.sum()*0.04,1),rock_ha=round(rock.sum()*0.04,1),bare_ha=round(bare.sum()*0.04,1),
        pct_bare_gentle_debris=round(100*gentle.sum()/max(bare.sum(),1)),pct_bare_steep_rock=round(100*(bare&(I['slope']>=ROCK_SLOPE)).sum()/max(bare.sum(),1)),
        scene=str(c["date"])))
    # points: clusters of easy rock >= 2 ha, prefer large + close to road + bright (felsic/marble hint)
    lab,n=ndimage.label(easy)
    if not n: continue
    idx=range(1,n+1); size=ndimage.sum(easy,lab,idx); dr=ndimage.mean(droad,lab,idx); hm=ndimage.mean(np.nan_to_num(hint),lab,idx)
    ok=[k for k in range(n) if size[k]>=50]
    ok.sort(key=lambda k:-(np.log(size[k])-dr[k]/1000+0.2*hm[k]))
    chosen=[]
    for k in ok:
        yy,xx=np.where(lab==k+1); j=np.argmin(droad[yy,xx]+5*((yy-yy.mean())**2+(xx-xx.mean())**2)**.5)   # near road but inside the cluster
        x,y=T*(xx[j]+0.5,yy[j]+0.5); p=Point(x,y)
        if any(p.distance(q)<700 for q in chosen): continue
        chosen.append(p)
        i=rs.nearest(p,return_all=False)[1][0]; g=roads.geometry.iloc[i]; rp=g.interpolate(g.project(p))
        pts.append(dict(target_id=tid,locality=r["Locality"],district=r["District"],gem=str(r["Gemstone"]).split(" (")[0],
            geometry=p,elev_m=round(float(dem[yy[j],xx[j]])),slope_deg=round(float(I["slope"][yy[j],xx[j]])),
            rock_patch_ha=round(size[k]*0.04,1),road_m=round(p.distance(rp)),road_pt=rp,
            dist_doc_km=round(occ.distance(p).min()/1e3,2),nearest_doc=occ.locality.iloc[int(np.argmin(occ.distance(p)))],
            bright_rock_hint=round(float(hm[k]),2)))
        if len(chosen)>=4: break
    print(tid,rows[-1]["easy_rock_ha"],len(chosen),flush=True)
R=pd.DataFrame(rows).sort_values("easy_rock_ha",ascending=False); R.to_csv(O+"baltistan_targets_easy_rock_ranking.csv",index=False)
Pt=gpd.GeoDataFrame(pts,crs=32643); P4=Pt.to_crs(4326); Pt["lat"]=P4.geometry.y.round(6); Pt["lon"]=P4.geometry.x.round(6)
rp=gpd.GeoSeries(Pt.road_pt,crs=32643).to_crs(4326); Pt["road_access_lat"]=rp.y.round(6); Pt["road_access_lon"]=rp.x.round(6); Pt=Pt.drop(columns="road_pt")
Pt["status"]=np.where(Pt.dist_doc_km>2,"UNDOCUMENTED","near documented record")
Pt["gmaps"]=[f"https://www.google.com/maps/search/?api=1&query={a:.6f},{b:.6f}" for a,b in zip(Pt.lat,Pt.lon)]
Pt.to_file(O+"easy_rock_points.gpkg",layer="points",driver="GPKG")
print(R.head(15).to_string(index=False))
