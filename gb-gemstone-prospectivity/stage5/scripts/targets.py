"""Stage 5b: merge top-scoring blocks into targets; rankings; descriptive fields."""
import numpy as np, geopandas as gpd, pandas as pd, json, math
from shapely.ops import unary_union
from shapely.geometry import Point
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"; S5=P+"stage5/"
g=gpd.read_file(S5+"gb_blocks_scored.gpkg",layer="blocks_4p8km").set_index("block_id",drop=False)
GROUPS={"PEG":dict(label="Pegmatite gems (aquamarine, tourmaline, topaz, morganite)",gems=["aquamarine","tourmaline","topaz","morganite"],k="peg",model="pegmatite"),
        "RUB":dict(label="Ruby & spinel (marble-hosted)",gems=["ruby","spinel"],k="rub",model="ruby_spinel"),
        "EME":dict(label="Emerald (Khaltaro-type)",gems=["emerald"],k="eme",model="emerald")}
# places for naming
import json as js
pl=js.load(open("dl/places.json"))["elements"]
pl=gpd.GeoDataFrame([dict(name=(e["tags"].get("name:en") or e["tags"].get("name")),kind=e["tags"].get("place") or e["tags"].get("natural"),geometry=Point(e["lon"],e["lat"])) for e in pl if e["tags"].get("name")],crs=4326).to_crs(g.crs)
pl=pl[pl.name.str.match(r"^[A-Za-z]")] if pl.name.str.match(r"^[A-Za-z]").sum()>500 else pl
def bearing(dx,dy):
    a=(math.degrees(math.atan2(dx,dy))+360)%360; return ["N","NE","E","SE","S","SW","W","NW"][int((a+22.5)//45)%8]
def name_for(pt):
    sel=pl[pl.kind.isin(["town","village","hamlet","city","locality"])]
    d=sel.distance(pt); i=d.idxmin(); r=sel.loc[i]; dk=d[i]/1e3
    if dk<2: return f"{r['name']}", r["name"], dk
    return f"{dk:.0f} km {bearing(pt.x-r.geometry.x, pt.y-r.geometry.y)} of {r['name']}", r["name"], dk
nb=lambda by,bx: [f"B{by+dy:02d}-{bx+dx:03d}" for dy in (-1,0,1) for dx in (-1,0,1) if (dy,dx)!=(0,0)]
def grow(scorecol, cand_frac=0.04, maxb=4, rel=0.85, exclude=None):
    s=g[scorecol].copy()
    if exclude is not None: s=s[~exclude]
    thr=s.quantile(1-cand_frac); cand=set(s[s>=thr].index); used=set(); out=[]
    for bid in s[s>=thr].sort_values(ascending=False).index:
        if bid in used: continue
        mem=[bid]; used.add(bid); front=[bid]
        while front and len(mem)<maxb:
            nxt=[n for f in front for n in nb(g.at[f,"by"],g.at[f,"bx"]) if n in cand and n not in used and g.at[n,scorecol]>=rel*g.at[bid,scorecol]]
            nxt=sorted(set(nxt),key=lambda n:-g.at[n,scorecol])[:maxb-len(mem)]
            mem+=nxt; used.update(nxt); front=nxt
        out.append(mem)
    return out
def describe(mem, grp, kind):
    G=GROUPS[grp]; sub=g.loc[mem]; seed=sub.iloc[0]; geom=unary_union(sub.geometry)
    c=sub.geometry.iloc[0].centroid; c4=gpd.GeoSeries([c],crs=g.crs).to_crs(4326).iloc[0]
    nm,place,dk=name_for(c)
    gs={gm:float(sub[f"score_{gm}"].max()) for gm in G["gems"]}; gfs={gm:float(sub[f"gf_score_{gm}"].max()) for gm in G["gems"]}
    best=max(gs,key=gs.get)
    k=G["k"]; comp={c_:float(sub[f"{c_}_{k}"].max()) for c_ in "GSM"}; comp["T"]=float(sub["T"].max()); comp["C"]=float(sub["C"].mean())
    comp["O"]=float(sub[f"O_{best}"].max()); comp["L"]=float(sub[f"L_{best}"].max())
    import re
    nd={}
    for gm in G["gems"]:
        for x in sub[f"nearest_occ_{gm}"]:
            if not x: continue
            mm=re.match(r"(GB-OCC-\d+) (.*) \((\w), ([\d.]+) km\)$",x)
            if mm:
                oid,loc,gr,dd=mm.groups(); dd=float(dd)
                if oid not in nd or dd<nd[oid][2]: nd[oid]=(loc,gr,dd)
    near=[f"{k_} {v[0]} (grade {v[1]}, {v[2]:.1f} km)" for k_,v in sorted(nd.items(),key=lambda kv:kv[1][2])]
    inside=[v for v in nd.values() if v[2]==0 and v[1] in "ABC"]
    if inside:
        nm=inside[0][0].split("(")[0].strip().replace(" ruby mine","").replace(" emerald deposit","")+f" ({nm})"
    Omax=max(float(sub[f"O_{gm}"].max()) for gm in G["gems"]); Lmax=max(float(sub[f"L_{gm}"].max()) for gm in G["gems"])
    status="Brownfield (documented occurrence in/adjacent)" if Omax>=0.3 else ("Near-field (documented occurrences within 15 km)" if Lmax>0 else "Greenfield (no documented occurrence within 15 km)")
    ast=float(sub.aster_frac.mean()); bare=float(sub.bare_frac.mean())
    sat_txt={"peg":f"ASTER felsic (Al-OH/TIR-quartz) evidence p90 {comp['S']:.2f}","rub":f"carbonate/marble evidence p90 {comp['S']:.2f}","eme":f"mafic (S2 ferrous + TIR) evidence p90 {comp['S']:.2f}"}[k]
    sat_txt+=f"; ASTER coverage {100*ast:.0f}%; S2 snow-free bare-rock fraction {100*bare:.0f}%; lineament evidence {comp['T']:.2f}"
    if ast<0.05: sat_txt+=" (no ASTER - spectral term neutral)"
    dom=sub.domain.mode().iloc[0]
    geo_txt={"peg":f"{dom}; nearest derived suture (MKT/Shyok) {sub.d_mkt_shyok_km.min():.0f} km, MMT {sub.d_mmt_km.min():.0f} km (sutures +/-5-20 km)",
             "rub":f"{dom}; {sub.d_mkt_shyok_km.min():.0f} km from derived MKT/Shyok suture; marble belt context","eme":f"{dom}; {sub.d_mmt_km.min():.0f} km from derived MMT; mafic-pegmatite contact proxy"}[k]
    ranked=sorted(["G","S","M","O","L"],key=lambda x:-comp[x]*{"G":.2,"S":.1,"M":.2,"O":.25,"L":.1}[x])
    lab={"G":"favourable lithotectonic setting","S":"supporting spectral signal","M":"top-percentile model score","O":"documented occurrence","L":"within documented gem district"}
    rat="; ".join(lab[x] for x in ranked[:3] if comp[x]>0.3) or "moderate multi-criteria score"
    road=float(sub.road_min_km.min()); el=float(sub.elev_med_m.median()); elp10=float(sub.elev_p10_m.min())
    acc=f"nearest OSM road {road:.1f} km; elevation median {el:.0f} m (p10 {elp10:.0f} m); median slope {sub.slope_med_deg.median():.0f} deg"
    pa=sub.protected_area[sub.protected_frac>0]; pac=sub.protected_class[sub.protected_frac>0]
    con=("; ".join(sorted(set(f"{a} (class {b})" for a,b in zip(pa,pac)))) if len(pa) else "no mapped protected area")
    dmode=sub.district.mode().iloc[0]
    if dmode in ("Shigar","Ghanche","Nagar","Hunza","Skardu") and "Central Karakuram" not in con:
        con+=f"; CKNP: park extends over high Karakoram ground of {dmode} district but its boundary is not in open data - VERIFY with GB Parks & Wildlife before any work"
    rsd=float(sub[f"rank_sd_{G['model']}"].mean())
    cscore=comp["C"]-(0.15 if rsd>8 else 0)+(0.15 if Omax>=0.6 else 0)
    conf="High" if cscore>=0.7 else ("Medium" if cscore>=0.45 else "Low")
    if status.startswith("Brown"): nxt="Verify workings on <=1 m imagery; field visit with local miners; map and sample pegmatites/marbles; community engagement; licence status check" if k!="rub" else "Map marble horizons at 1:5,000; channel sampling; check existing small-scale leases; community engagement"
    elif status.startswith("Near"): nxt="WorldView-3 SWIR / airborne hyperspectral over target; reconnaissance traverse with float and stream-sediment sampling; local-miner interviews"
    else: nxt="Desk check against Searle & Khan / GSP maps; WorldView-3 SWIR; helicopter or trekking reconnaissance only if desk check positive"
    if any(pac=="A"): nxt="LEGAL CHECK FIRST (national park). "+nxt
    if elp10>5000: nxt+="; very high/glaciated ground - seasonal access only"
    return dict(group=grp,deposit_model=G["label"],kind=kind,name=nm,district=sub.district.mode().iloc[0],lat=round(c4.y,5),lon=round(c4.x,5),
        crs="EPSG:4326 (polygon stored in EPSG:32643)",utm_e=round(c.x),utm_n=round(c.y),area_km2=round(geom.area/1e6,1),n_blocks=len(mem),blocks=";".join(mem),
        primary_gem=best,target_score=round(gs[best],1),greenfield_score=round(gfs[best],1),**{f"score_{gm}":round(v,1) for gm,v in gs.items()},
        comp_geology=round(comp["G"],2),comp_satellite=round(comp["S"],2),comp_structure=round(comp["T"],2),comp_model=round(comp["M"],2),comp_occurrence=round(comp["O"],2),comp_literature=round(comp["L"],2),comp_confidence=round(comp["C"],2),
        exploration_status=status,rationale=rat,satellite_evidence=sat_txt,geological_evidence=geo_txt,documented_occurrences=" | ".join(near[:6]),
        access=acc,road_km=round(road,1),elev_median_m=round(el),access_score=round(float(sub.access_score.max()),1),constraints=con,
        protected=bool(len(pa)),confidence=conf,weight_rank_sd=round(rsd,1),next_stage=nxt,geometry=geom)
rows=[]
for grp,G in GROUPS.items():
    g[f"grp_{grp}"]=g[[f"score_{gm}" for gm in G["gems"]]].max(axis=1)
    g[f"grpgf_{grp}"]=g[[f"gf_score_{gm}" for gm in G["gems"]]].max(axis=1)
    for mem in grow(f"grp_{grp}",cand_frac=0.04 if grp!="EME" else 0.015): rows.append(describe(mem,grp,"ranked"))
    hasL=g[[f"L_{gm}" for gm in G["gems"]]].max(axis=1)>0
    for mem in grow(f"grpgf_{grp}",cand_frac=0.03 if grp!="EME" else 0.01,exclude=hasL)[:10]: rows.append(describe(mem,grp,"greenfield"))
T=gpd.GeoDataFrame(rows,crs=g.crs)
T=T.sort_values(["kind","target_score"],ascending=[False,False]).reset_index(drop=True)
R=T[T.kind=="ranked"].copy(); R["rank_overall"]=range(1,len(R)+1)
pre={"PEG":"PG","RUB":"RS","EME":"EM"}
R["target_id"]=[f"GB-T{r:03d}" for r in R.rank_overall]
GF=T[T.kind=="greenfield"].sort_values("greenfield_score",ascending=False).copy(); GF["rank_overall"]=np.nan
GF["target_id"]=[f"GB-G{i:02d}-{pre[gp]}" for i,gp in enumerate(GF.group,1)]
for gem in ["aquamarine","tourmaline","topaz","morganite","ruby","spinel","emerald"]:
    s=R[f"score_{gem}"] if f"score_{gem}" in R else None
    R[f"rank_{gem}"]=R[f"score_{gem}"].rank(ascending=False,method="first") if s is not None else np.nan
ALL=pd.concat([R,GF],ignore_index=True)
cols=["target_id","rank_overall","kind","group","deposit_model","primary_gem","name","district","lat","lon","crs","utm_e","utm_n","area_km2","target_score","greenfield_score"]+[c for c in ALL.columns if c.startswith("score_")]+[c for c in ALL.columns if c.startswith("rank_") and c!="rank_overall"]+["comp_geology","comp_satellite","comp_structure","comp_model","comp_occurrence","comp_literature","comp_confidence","exploration_status","rationale","satellite_evidence","geological_evidence","documented_occurrences","access","road_km","elev_median_m","access_score","constraints","protected","confidence","weight_rank_sd","next_stage","n_blocks","blocks","geometry"]
ALL=gpd.GeoDataFrame(ALL[cols],crs=g.crs)
ALL.to_file(S5+"gb_targets.gpkg",layer="targets",driver="GPKG")
ALL.drop(columns="geometry").to_csv(S5+"gb_targets.csv",index=False)
print(len(R),"ranked targets,",len(GF),"greenfield")
pd.set_option("display.width",250)
print(R.head(25)[["target_id","group","primary_gem","name","district","target_score","exploration_status","road_km","elev_median_m","constraints","confidence"]].to_string())
print(GF[["target_id","group","name","district","greenfield_score","road_km","elev_median_m","constraints"]].to_string())
