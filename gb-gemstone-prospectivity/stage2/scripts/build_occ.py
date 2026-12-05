"""Stage 2: turn the literature compilation into a graded, geocoded occurrence database.
Grades: A published mine-level coordinate (to the second) from a government/peer-reviewed source;
B published coordinate of lower or ambiguous precision (minute-level, mine-or-village ambiguous, or conflicting between sources);
C settlement-level position (gazetteer or OSM geocode of the village named as nearest to the occurrence; typical error 1-5 km);
D valley/district/belt-level only - shown for context, never used for training; U unlocated."""
import pandas as pd, geopandas as gpd, re, json, os, time, requests
from shapely.geometry import Point
S1="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage1/gb_aoi.gpkg"
OUT="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage2/"
aoi=gpd.read_file(S1,layer="aoi").geometry.iloc[0]
df=pd.read_csv("occurrences_literature.csv")
def dms(s):
    if pd.isna(s): return None
    m=re.findall(r"[\d.]+",str(s));
    if not m: return None
    v=[float(x) for x in m]+[0,0]; return round(v[0]+v[1]/60+v[2]/3600,6)
def ndig(s): return len(re.findall(r"[\d.]+",str(s)))
CACHE="geocode_cache.json"; cache=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def nom(q):
    if q in cache: return cache[q]
    r=requests.get("https://nominatim.openstreetmap.org/search",params=dict(q=q,format="json",limit=5,viewbox="72.4,37.1,77.9,34.5",bounded=1,countrycodes="pk"),headers={"User-Agent":"geology-research-client/0.1"},timeout=30)
    time.sleep(1.1); res=[dict(lat=float(x["lat"]),lon=float(x["lon"]),name=x.get("display_name",""),cls=x.get("class"),type=x.get("type")) for x in r.json()]
    cache[q]=res; json.dump(cache,open(CACHE,"w"),ensure_ascii=False); return res
REGIONAL={17,18,19,27,66,70,37}          # belt / valley / district statements
UNVERIFIED={14,20,21,68}                 # compilation-only or unresolved names
AMBIG={1,3,30,46}                        # mine-vs-village ambiguous or conflicting coordinates
rows=[]
for i,r in df.iterrows():
    lat,lon,grade,method,note=dms(r.lat_source),dms(r.lon_source),"","",""
    if i==8 and lat: lat=dms("36°19'"); note="Source prints 39°19'N (misprint, outside GB); corrected to 36°19'N per Hunza context. "
    if lat:
        n=ndig(r.lat_source); prec=str(r.precision).lower()
        if n>=3 and i not in AMBIG and "settlement" not in prec and "wiki" not in prec and "valley" not in prec: grade="A"
        elif "settlement" in prec or "wiki" in prec or "town" in prec: grade="C"
        else: grade="B"
        method="Published: "+str(r.coord_source)[:120]
    else:
        q0=str(r.nearest_village_for_geocode)
        if i==14 or "unknown" in q0.lower(): grade="U"
        else:
            hint=re.findall(r"\(([^)]*)\)",q0); base=re.sub(r"\(.*?\)","",q0)
            for q in [s.strip() for s in re.split(r"[;/]| - ",base) if s.strip()]:
                for qq in [f"{q}, {hint[0]}" if hint else None, f"{q}, Gilgit-Baltistan", q]:
                    if not qq: continue
                    res=[x for x in nom(qq) if aoi.contains(Point(x["lon"],x["lat"])) and x["type"] not in ("state","region")]
                    if res:
                        x=res[0]; lat,lon=x["lat"],x["lon"]; method=f"OSM Nominatim: '{qq}' -> {x['name'][:80]} [{x['cls']}/{x['type']}]"; break
                if lat: break
            grade="C" if lat else "U"
    if i in REGIONAL and grade!="U": grade="D"; note+="Regional/valley-level statement only. "
    if i in UNVERIFIED: note+="Unverified (compilation-only or unresolved names). "
    if lat and not aoi.contains(Point(lon,lat)): note+="POSITION OUTSIDE AOI - check. "
    g=str(r.gems).lower()
    flags={k:int(any(w in g for w in ws)) for k,ws in {"aquamarine":["aquamarine","beryl","goshenite"],"emerald":["emerald"],"ruby":["ruby","sapphire"],"spinel":["spinel"],"tourmaline":["tourmaline","elbaite","schorl"],"topaz":["topaz"],"morganite":["morganite"]}.items()}
    if flags["ruby"] or flags["spinel"]: model="marble-hosted ruby/spinel"
    elif flags["emerald"]: model="emerald: pegmatite/vein - mafic contact"
    elif any(flags[k] for k in ("aquamarine","tourmaline","topaz","morganite")) or "pegmatite" in str(r.host_deposit_type).lower(): model="LCT/miarolitic pegmatite"
    else: model="other/unknown"
    status=str(r.status).lower()
    train=int(grade in "ABC" and i not in UNVERIFIED and i not in REGIONAL and "reported only" not in status and "claim" not in status)
    rows.append(dict(occ_id=f"GB-OCC-{i+1:03d}",locality=r.locality,alt_names=r.alt_names,district=r.district,gems=r.gems,deposit_model=model,**flags,
        host=r.host_deposit_type,status=r.status,lat=lat,lon=lon,crs="EPSG:4326",pos_grade=grade,loc_method=method,training_eligible=train,
        sources=r.sources,reliability=r.reliability,qa_note=note.strip(),compiler_notes=r.notes))
o=pd.DataFrame(rows)
# --- Analyst overrides after review of geocodes (Stage 2 QA) ---
OV={"GB-OCC-013":(36.3055,74.7328,"C","OSM Nominatim 'Ahmadabad, Hunza' (Lower Hunza tehsil); first automatic match was a homonym in Kharmang - rejected"),
    "GB-OCC-014":(None,None,"U","Automatic match (Hussainabad cricket stadium, Gojal, 36.68N) rejected: not the Hunza ruby-belt village; left unlocated"),
    "GB-OCC-061":(35.6504,75.5277,"C","OSM Nominatim 'Mungo, Shigar'"),
    "GB-OCC-007":(36.317222,74.653333,"C","Published GSP 2010 coordinate retained, but Stage 3 S2 10 m check places it inside Aliabad settlement/orchards: treated as village-level"),
    "GB-OCC-039":(35.8289,74.8892,"D","OSM Nominatim 'Ishkapal' matched Ishkapal Glacier only - valley-level")}
for k,(la,lo,gr,m) in OV.items():
    j=o.index[o.occ_id==k][0]; o.loc[j,["lat","lon","pos_grade","loc_method"]]=[la,lo,gr,m]
    o.loc[j,"qa_note"]=(str(o.loc[j,"qa_note"])+" Analyst override.").strip()
    o.loc[j,"training_eligible"]=int(gr in "ABC" and o.loc[j,"training_eligible"]==1) if gr!="U" else 0
    if k=="GB-OCC-061": o.loc[j,"training_eligible"]=1
# stacked positions: several localities geocoded to the same settlement point
key=o.lat.round(4).astype(str)+","+o.lon.round(4).astype(str)
cnt=key.map(key.value_counts()); stk=o.lat.notna()&(cnt>1)
o.loc[stk,"qa_note"]=(o.loc[stk,"qa_note"].astype(str)+" Shares position with "+(cnt[stk]-1).astype(str)+" other record(s) (settlement fallback).").str.strip()
# one training point per unique position per deposit model, best grade first
o["_k"]=key; o["train_unique"]=0
el=o[o.training_eligible==1].sort_values("pos_grade")
o.loc[el.drop_duplicates(["_k","deposit_model"]).index,"train_unique"]=1
o=o.drop(columns="_k")
def grp(r):
    if r.emerald: return "emerald"
    if r.ruby or r.spinel: return "ruby/spinel"
    if r.aquamarine or r.morganite: return "aquamarine/beryl"
    if r.tourmaline: return "tourmaline"
    if r.topaz: return "topaz"
    return "other"
o["gem_group"]=o.apply(grp,axis=1)
o.to_csv(OUT+"gb_known_occurrences.csv",index=False)
g=gpd.GeoDataFrame(o[o.lat.notna()],geometry=gpd.points_from_xy(o.lon[o.lat.notna()],o.lat[o.lat.notna()]),crs=4326)
g.to_file(OUT+"gb_known_occurrences.gpkg",layer="occurrences",driver="GPKG")
print(o.pos_grade.value_counts().to_dict()); print(o.groupby("deposit_model").training_eligible.agg(["count","sum"]))
print(o[["occ_id","locality","pos_grade","lat","lon","training_eligible","qa_note"]].to_string(max_colwidth=40))
