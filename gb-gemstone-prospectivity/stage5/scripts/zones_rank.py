"""Stage 5c: merged Top-20, per-gem rankings, exploration zones covering all GB, exports (CSV/XLSX/GPKG/KML/KMZ)."""
import numpy as np, geopandas as gpd, pandas as pd, zipfile, os, json
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"; S5=P+"stage5/"
T=gpd.read_file(S5+"gb_targets.gpkg",layer="targets"); g=gpd.read_file(S5+"gb_blocks_scored.gpkg",layer="blocks_4p8km")
R=T[T.kind=="ranked"].sort_values("target_score",ascending=False)
# ---- merged Top-20 (co-located targets of different deposit types combined)
top=[]; used={}
for _,r in R.iterrows():
    bl=set(r.blocks.split(";")); hit=[i for i,t in enumerate(top) if bl & t["_bl"]]
    if hit: top[hit[0]]["co_located"].append(f"{r.target_id} {r.primary_gem} {r.target_score}"); continue
    if len(top)<20: d=r.to_dict(); d["_bl"]=bl; d["co_located"]=[]; top.append(d)
top20=gpd.GeoDataFrame(pd.DataFrame(top).drop(columns="_bl"),crs=T.crs); top20.insert(0,"top20_rank",range(1,len(top20)+1))
top20["co_located"]=top20.co_located.map(lambda x:"; ".join(x))
# ---- per-gem top-10
GEMGRP={"aquamarine":"PEG","tourmaline":"PEG","topaz":"PEG","morganite":"PEG","ruby":"RUB","spinel":"RUB","emerald":"EME"}
pg=[]
for gem,grp in GEMGRP.items():
    s=R[R.group==grp].sort_values(f"score_{gem}",ascending=False).head(10)
    for i,(_,r) in enumerate(s.iterrows(),1):
        pg.append(dict(gem=gem,gem_rank=i,target_id=r.target_id,name=r["name"],district=r.district,lat=r.lat,lon=r.lon,gem_score=r[f"score_{gem}"],exploration_status=r.exploration_status,confidence=r.confidence,documented_occurrences=r.documented_occurrences))
PG=pd.DataFrame(pg)
# ---- exploration zones = district x lithotectonic domain (covers all GB)
dist=gpd.read_file(P+"stage1/gb_aoi.gpkg",layer="districts_adm2_2019").to_crs(T.crs); dcol=[c for c in dist.columns if c.lower() in ("shapename","district","name")][0]
dom=gpd.read_file(P+"stage2/gb_structure.gpkg",layer="lithotectonic_domains").to_crs(T.crs)
Z=gpd.overlay(dist[[dcol,"geometry"]].rename(columns={dcol:"district"}),dom[["prov_name","geometry"]],how="intersection",keep_geom_type=True)
Z=Z.explode(index_parts=False); Z["a"]=Z.area/1e6
# slivers (<150 km2) merged into the largest piece of the same district
big=Z[Z.a>=150].dissolve(by=["district","prov_name"]).reset_index()
small=Z[Z.a<150]
for _,s in small.iterrows():
    c=big[big.district==s.district]
    if len(c): i=c.geometry.distance(s.geometry).idxmin(); big.at[i,"geometry"]=big.at[i,"geometry"].union(s.geometry)
SH={"Kohistan Arc":"Kohistan arc","Karakoram Province":"Karakoram","South Pamir":"Hindu Kush-Pamir","Himalayan Orogenic Belt":"Indian plate (NPHM)","Songpan-Ganzi Hoh-Xil Terrane":"Hindu Kush-Pamir margin","Ladakh Arc":"Ladakh arc"}
big["zone_name"]=big.district+" - "+big.prov_name.map(SH)
big=big.sort_values(["district","prov_name"]).reset_index(drop=True); big["zone_id"]=[f"GB-Z{i:02d}" for i in range(1,len(big)+1)]
cent=g.copy(); cent["geometry"]=g.geometry.centroid
j=gpd.sjoin(cent,big[["zone_id","geometry"]],predicate="within")
occ=gpd.read_file(P+"stage2/gb_known_occurrences.gpkg",layer="occurrences").to_crs(T.crs)
oj=gpd.sjoin(occ,big[["zone_id","geometry"]],predicate="within")
rows=[]
for _,z in big.iterrows():
    b=j[j.zone_id==z.zone_id]
    if b.empty: continue
    sc={k:b[[f"score_{x}" for x in v]].max(axis=1) for k,v in {"pegmatite gems":["aquamarine","tourmaline","topaz","morganite"],"ruby/spinel":["ruby","spinel"],"emerald":["emerald"]}.items()}
    top10={k:float((b[{"pegmatite gems":"M_peg","ruby/spinel":"M_rub","emerald":"M_eme"}[k]]>=0.9).mean()) for k in sc}
    o=oj[(oj.zone_id==z.zone_id)&oj.pos_grade.isin(list("ABCD"))]
    best=max(sc,key=lambda k:sc[k].quantile(.95))
    nt=T[(T.kind=="ranked")&T.geometry.centroid.within(z.geometry)]
    q95=float(sc[best].quantile(.95))
    tier="Tier 1 - priority" if ((q95>=60 and len(o)>0) or (len(nt) and nt.target_score.max()>=70)) else ("Tier 2 - follow-up" if q95>=50 or top10[best]>=0.2 else "Tier 3 - low priority / regional only")
    c4=gpd.GeoSeries([z.geometry.representative_point()],crs=T.crs).to_crs(4326).iloc[0]
    gems_doc=sorted({gm for gm in ["aquamarine","tourmaline","topaz","morganite","ruby","spinel","emerald"] if (o[gm]==1).any()})
    rat=f"{SH[z.prov_name]} domain; {100*top10[best]:.0f}% of zone in model top decile for {best}; {len(o)} documented occurrence(s)"
    sat=f"S2 bare-rock {100*b.bare_frac.mean():.0f}%, ASTER coverage {100*b.aster_frac.mean():.0f}%, lineament evidence {b['T'].mean():.2f}"
    acc=f"median distance to road {b.road_med_km.median():.1f} km; median elevation {b.elev_med_m.median():.0f} m"
    pa=b.protected_frac.mean()
    conf="High" if b.C.mean()>=0.65 else ("Medium" if b.C.mean()>=0.5 else "Low")
    nxt={"Tier 1 - priority":"Follow up the ranked targets in this zone (see target list); licence-status check with GB Mines & Minerals Dept","Tier 2 - follow-up":"Acquire geological map (GSP/Searle & Khan) and WorldView-3 SWIR over top-decile ground; reconnaissance","Tier 3 - low priority / regional only":"No action beyond regional mapping updates"}[tier]
    rows.append(dict(zone_id=z.zone_id,zone_name=z.zone_name,district=z.district,lithotectonic_domain=z.prov_name,lat=round(c4.y,4),lon=round(c4.x,4),crs="EPSG:4326 (polygon EPSG:32643)",
        area_km2=round(z.geometry.area/1e6),priority_tier=tier,leading_gem_model=best,score95_leading=round(q95,1),
        **{f"top10pct_frac_{k.split()[0].replace('/','_')}":round(v,3) for k,v in top10.items()},n_occurrences_ABCD=len(o),documented_gems="; ".join(gems_doc),n_ranked_targets=len(nt),
        rationale=rat,satellite_evidence=sat,geological_evidence=f"{z.prov_name} (Hasterok et al. 2022, +/-5-20 km boundaries); mean distance to MKT/Shyok {b.d_mkt_shyok_km.mean():.0f} km, MMT {b.d_mmt_km.mean():.0f} km",
        access=acc,protected_frac=round(float(pa),2),confidence=conf,next_stage=nxt,geometry=z.geometry))
ZZ=gpd.GeoDataFrame(rows,crs=T.crs)
print(ZZ.priority_tier.value_counts()); print(round(ZZ.area_km2.sum()),"km2 in",len(ZZ),"zones")
print(ZZ[["zone_id","zone_name","area_km2","priority_tier","leading_gem_model","score95_leading","n_occurrences_ABCD","n_ranked_targets"]].to_string())
# ---- exports
ZZ.to_file(S5+"gb_targets.gpkg",layer="exploration_zones",driver="GPKG")
top20.to_file(S5+"gb_targets.gpkg",layer="top20",driver="GPKG")
ZZ.drop(columns="geometry").to_csv(S5+"gb_exploration_zones.csv",index=False)
top20.drop(columns="geometry").to_csv(S5+"gb_top20_targets.csv",index=False); PG.to_csv(S5+"gb_per_gem_rankings.csv",index=False)
sch=json.load(open(S5+"scoring_scheme.json"))
readme=pd.DataFrame({"item":["Project","Run date","Status","Target score","Weights","Greenfield score","Access score","Confidence","CRS","Caveat"],
 "value":["Gilgit-Baltistan gemstone prospectivity - Stage 5 target database","2026-12-05","EXECUTED (computed from Stage 2-4 data); no field verification",
  "0-100 = 100 x sum(weight x component); components 0-1",json.dumps(sch["weights"]),sch["greenfield_score"],sch["access_score"],
  "High/Medium/Low from data-confidence index, weight-sensitivity rank SD and occurrence grade","lat/lon EPSG:4326; polygons EPSG:32643 (GPKG/KML in EPSG:4326)",
  "A high score = favourable geology & evidence, NOT a proven deposit. Pegmatite gems share one model. Emerald surface is qualitative (one deposit). National-park and community constraints must be checked before any work."]})
with pd.ExcelWriter(S5+"gb_target_database.xlsx") as xw:
    readme.to_excel(xw,sheet_name="README",index=False); top20.drop(columns="geometry").to_excel(xw,sheet_name="Top20",index=False)
    PG.to_excel(xw,sheet_name="Per_gem_top10",index=False); T.drop(columns="geometry").to_excel(xw,sheet_name="All_targets",index=False)
    ZZ.drop(columns="geometry").to_excel(xw,sheet_name="Exploration_zones",index=False)
    pd.read_csv(P+"stage2/gb_known_occurrences.csv").to_excel(xw,sheet_name="Known_occurrences",index=False)
    pd.DataFrame([(k,json.dumps(v) if not isinstance(v,str) else v) for k,v in sch.items()],columns=["parameter","definition"]).to_excel(xw,sheet_name="Scoring_scheme",index=False)
# KML (EPSG:4326) and KMZ
kml=S5+"gb_targets.kml"
if os.path.exists(kml): os.remove(kml)
def kmlcols(df,keep): d=df[keep+["geometry"]].to_crs(4326).copy(); d["Name"]=d[keep[0]].astype(str)+" "+d[keep[1]].astype(str); return d
kmlcols(top20,["target_id","name","primary_gem","target_score","exploration_status","confidence","constraints","next_stage"]).to_file(kml,layer="Top20 targets",driver="LIBKML")
kmlcols(T[T.kind=="ranked"],["target_id","name","primary_gem","target_score","exploration_status","confidence"]).to_file(kml,layer="All ranked targets",driver="LIBKML",mode="a")
kmlcols(T[T.kind=="greenfield"],["target_id","name","primary_gem","greenfield_score","exploration_status"]).to_file(kml,layer="Greenfield targets",driver="LIBKML",mode="a")
kmlcols(ZZ,["zone_id","zone_name","priority_tier","leading_gem_model","n_occurrences_ABCD"]).to_file(kml,layer="Exploration zones",driver="LIBKML",mode="a")
with zipfile.ZipFile(S5+"gb_targets.kmz","w",zipfile.ZIP_DEFLATED) as z: z.write(kml,"doc.kml")
print(top20[["top20_rank","target_id","primary_gem","name","target_score","co_located"]].to_string())
