"""Stage 6a: investor database with the brief's required fields + per-target commercial assessment."""
import geopandas as gpd, pandas as pd, numpy as np, re, os, zipfile, json
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"; F=P+"final/"
T=gpd.read_file(P+"stage5/gb_targets.gpkg",layer="targets"); top=pd.read_csv(P+"stage5/gb_top20_targets.csv")
occ=pd.read_csv(P+"stage2/gb_known_occurrences.csv").set_index("occ_id")
T["top20_rank"]=T.target_id.map(dict(zip(top.target_id,top.top20_rank)))
T["co_located"]=T.target_id.map(dict(zip(top.target_id,top.co_located.fillna(""))))
MODEL_REF={"PEG":"Model: Stage 4 pegmatite v20 (fuzzy overlay; Hasterok et al. 2022 domains; ASTER L1T); Laurs et al. 1998 (Stak Nala pegmatites); Khan & Kausar 2010 (GSP)",
 "RUB":"Model: Stage 4 ruby_spinel (MKT proximity, Karakoram marbles, ASTER carbonate); Garnier et al. 2006/2008; Gübelin 1982; Alam & Cheema 1974; GSP ruby potential map",
 "EME":"Model: Stage 4 emerald (MMT mafic contact proxy); Laurs, Dilles & Snee 1996 (Khaltaro); Gübelin 1982"}
SETTING={"PEG":{"Himalayan Orogenic Belt":"Indian-plate (Nanga Parbat-Haramosh) gneiss intruded by Miocene-Pliocene leucogranite and LCT/miarolitic pegmatite dykes",
                 "Ladakh Arc":"Mapped as Ladakh/Kohistan arc in the global compilation; locally (Shigar, Stak) the literature places pegmatites in NPHM gneiss and Shigar leucogranites (7-3 Ma)",
                 "Kohistan Arc":"Kohistan arc rocks near the MMT/MKT; pegmatites intrude amphibolite and gneiss near the suture",
                 "Karakoram Province":"Karakoram metamorphic complex near the MKT; pegmatite and aplite dykes cutting gneiss and marble"},
         "RUB":"Karakoram metamorphic complex: amphibolite-facies dolomitic-calcitic marble bands north of the Main Karakoram Thrust (MKT); ruby/spinel in phlogopite-bearing marble layers",
         "EME":"Main Mantle Thrust (MMT) zone: granitic pegmatite/quartz veins cutting Cr-bearing amphibolite/ultramafic rocks (Khaltaro model)"}
def refs(doc):
    ids=re.findall(r"GB-OCC-\d+",str(doc)); out=[]
    for i in ids[:3]:
        if i in occ.index:
            s=str(occ.at[i,"sources"]).split(";")[0].split(" https")[0].strip()
            out.append(f"{i}: {s[:140]}")
    return " | ".join(out)
def assess(r):
    grp=r.group; doc=str(r.documented_occurrences) if r.documented_occurrences else ""
    hist="Yes - "+doc.split(" | ")[0] if r.exploration_status.startswith("Brown") else ("Nearby only - "+doc.split(" | ")[0] if doc and doc!="None" else "No documented mineralisation within 15 km")
    geo_ok={"PEG":"Favourable: pegmatite-bearing domain within suture-proximal belt","RUB":"Favourable if Karakoram marble present (model score); marble presence must be field-confirmed","EME":"Permissive: MMT mafic contact proxy; no independent evidence of Cr-mafic + pegmatite contact"}[grp]
    if r.comp_geology<0.6: geo_ok="Uncertain: low geology component - domain assignment questionable at this site"
    pri_sec={"PEG":"Primary: miarolitic pockets in pegmatite dykes. Secondary: eluvial/colluvial pocket debris below outcrops; minor alluvial gem gravels in nala fans",
             "RUB":"Primary: marble-hosted ruby/spinel layers. Secondary: limited (talus/eluvium below marble outcrops); no significant placers expected",
             "EME":"Primary: vein/contact zones in mafic host. Secondary: minor colluvium; placer potential low"}[grp]
    mapping="Yes - 1:5,000 mapping of mineralised horizons" if r.exploration_status.startswith("Brown") else ("Yes - 1:10,000 reconnaissance mapping" if r.exploration_status.startswith("Near") else "Only after desk check (Searle & Khan / GSP maps, WorldView-3 SWIR) is positive")
    gt={"PEG":"Verify workings on <=1 m imagery; traverse pegmatite dykes; record pocket zones, zoning, mineralogy (lepidolite, cleavelandite, tourmaline colour = LCT fractionation indicators); interview local miners",
        "RUB":"Trace marble bands; map phlogopite-bearing horizons; check existing workings; UV lamp for ruby fluorescence at night/in shade",
        "EME":"Locate pegmatite/vein contacts with amphibolite/ultramafic rock; map phlogopite-schist reaction zones; check Cr-bearing hosts with handheld XRF"}[grp]
    lab={"PEG":"Rough-gem samples: gemmological ID (RI, SG, spectroscopy) at an accredited lab; pegmatite whole-rock and K-feldspar/muscovite Li-Cs-Rb-Ta by ICP-MS to rank fractionation; heat-treatment trials for aquamarine colour",
         "RUB":"Gemmological ID and origin-characteristic trace elements (LA-ICP-MS Cr, V, Fe, Ga); marble whole-rock chemistry; bulk-sample yield per tonne before any economic statement",
         "EME":"Gemmological ID; LA-ICP-MS Cr/V/Fe and alkalis for origin; host-rock Cr/Ni by XRF"}[grp]
    acc=f"{r.access}; access score {r.access_score}"
    env="Communal pasture and customary land; irrigation channels downstream; snow leopard/markhor habitat; GLOF and rockfall hazards"
    if r.protected: env=f"Protected-area overlap: {r.constraints}; "+env
    lic="Pakistani nationals only for gemstone leases (2016 rules r.185-186); foreign party via JV with GB firm/community; check GB portal for existing titles; Gemstone Mining Permit route for traditional mines (2024); GB-EPA IEE/EIA; community certificate and royalty account"
    if "CKNP" in str(r.constraints): lic="CKNP boundary must be verified first; "+lic
    # recommendation
    if r.kind=="ranked":
        if r.protected and "class A" in str(r.constraints): rec="DEFER - inside mapped national park"
        elif pd.notna(r.top20_rank) and r.confidence in ("High","Medium") and r.elev_median_m<4300: rec="PRIORITY 1 - PRELIMINARY RECONNAISSANCE" + (" (after CKNP/licence check)" if "CKNP" in str(r.constraints) else " (after licence check)")
        elif r.target_score>=60 and r.confidence in ("High","Medium") and r.elev_median_m<4300: rec="PRIORITY 2 - reconnaissance if Priority-1 results are positive"
        else: rec="DEFER - lower confidence or high/glaciated ground; desk work first"
    else:
        if r.group=="RUB": rec="DEFER - depends on uncertain suture geometry; verify on published geological maps first"
        elif r.confidence=="High" and r.road_km<=1 and r.elev_median_m<3000: rec="LOW-COST ROADSIDE RECONNAISSANCE (hypothesis test)"
        else: rec="DEFER - desk verification first"
    return pd.Series(dict(geology_suitable=geo_ok,documented_mineralisation=hist,primary_secondary_potential=pri_sec,further_mapping_justified=mapping,
        ground_truthing_methods=gt,sampling_and_lab_verification=lab,terrain_access=acc,environmental_social=env,land_rights_licensing=lic,recommendation=rec))
A=T.join(T.apply(assess,axis=1))
gemname=lambda r: r.primary_gem+((" (also: "+", ".join(g for g in ["aquamarine","tourmaline","topaz","morganite","ruby","spinel","emerald"] if g!=r.primary_gem and pd.notna(r.get(f"score_{g}")) and r[f"score_{g}"]>=r.target_score-8)+")") if True else "")
D=pd.DataFrame({
 "Target ID":A.target_id,"Top-20 rank":A.top20_rank,"Target type":A.kind.map({"ranked":"Ranked (all evidence)","greenfield":"Greenfield (no documented occurrence within 15 km)"}),
 "Gemstone":A.apply(gemname,axis=1).str.replace(r" \(also: \)","",regex=True),"Deposit model":A.deposit_model,"District":A.district,"Locality":A.name,
 "Latitude":A.lat,"Longitude":A.lon,"Coordinate reference system":"WGS84 (EPSG:4326); polygon in GPKG (EPSG:32643)","UTM 43N E":A.utm_e,"UTM 43N N":A.utm_n,"Area km2":A.area_km2,
 "Target description":A.exploration_status+"; "+A.rationale+(" ; co-located targets: "+A.co_located.fillna("")).where(A.co_located.fillna("")!="",""),
 "Geological setting":[SETTING[g] if isinstance(SETTING[g],str) else SETTING[g].get(gpd_dom,list(SETTING[g].values())[0]) for g,gpd_dom in zip(A.group,A.geological_evidence.str.split(";").str[0])],
 "Geological evidence (computed)":A.geological_evidence,"Satellite observations":A.satellite_evidence,
 "Supporting references":[(refs(d)+" | " if refs(d) else "")+MODEL_REF[g] for d,g in zip(A.documented_occurrences,A.group)],
 "Prospectivity score (0-100)":np.where(A.kind=="ranked",A.target_score,A.greenfield_score),"Score basis":np.where(A.kind=="ranked","target score","greenfield score"),
 "Confidence level":A.confidence,"Recommended verification work":A.next_stage,"Recommendation":A.recommendation,
 "Historical vs new":np.where(A.exploration_status.str.startswith("Brown"),"Historical occurrence area (documented)",np.where(A.exploration_status.str.startswith("Near"),"New target adjacent to documented occurrences","New target (model-only)"))})
for c in ["geology_suitable","documented_mineralisation","primary_secondary_potential","further_mapping_justified","ground_truthing_methods","sampling_and_lab_verification","terrain_access","environmental_social","land_rights_licensing"]:
    D[c.replace("_"," ").capitalize()]=A[c]
for c in ["comp_geology","comp_model","comp_occurrence","comp_satellite","comp_literature","comp_structure","comp_confidence","access_score","elev_median_m","road_km","constraints","documented_occurrences"]: D[c]=A[c]
D=D.sort_values(["Target type","Top-20 rank","Prospectivity score (0-100)"],ascending=[False,True,False],na_position="last")
D.to_csv(F+"GB_gem_targets_database.csv",index=False)
G=gpd.GeoDataFrame(D,geometry=A.loc[D.index].geometry.values,crs=T.crs)
G.to_file(F+"GB_gem_targets.gpkg",layer="targets",driver="GPKG")
gpd.read_file(P+"stage5/gb_targets.gpkg",layer="exploration_zones").to_file(F+"GB_gem_targets.gpkg",layer="exploration_zones",driver="GPKG")
gpd.read_file(P+"stage2/gb_known_occurrences.gpkg",layer="occurrences").to_file(F+"GB_gem_targets.gpkg",layer="known_occurrences",driver="GPKG")
gpd.read_file(P+"stage5/gb_constraints.gpkg",layer="protected_areas").to_file(F+"GB_gem_targets.gpkg",layer="protected_areas",driver="GPKG")
# KML: top20 / recon / deferred / greenfield + occurrences
kml=F+"GB_gem_targets.kml"; 
if os.path.exists(kml): os.remove(kml)
K=G.to_crs(4326).copy(); K["Name"]=K["Target ID"]+" "+K["Locality"]
keep=["Name","Gemstone","District","Prospectivity score (0-100)","Confidence level","Recommendation","Target description","Recommended verification work","geometry"]
first=True
for lab,sel in [("Top-20 targets",K["Top-20 rank"].notna()),("Other ranked targets",K["Top-20 rank"].isna()&K["Target type"].str.startswith("Ranked")),("Greenfield targets",K["Target type"].str.startswith("Green"))]:
    K[sel][keep].to_file(kml,layer=lab,driver="LIBKML",mode="w" if first else "a"); first=False
o=gpd.read_file(P+"stage2/gb_known_occurrences.gpkg",layer="occurrences").to_crs(4326); o["Name"]=o.occ_id+" "+o.locality
o[["Name","gems","pos_grade","loc_method","sources","geometry"]].to_file(kml,layer="Known occurrences (historical)",driver="LIBKML",mode="a")
with zipfile.ZipFile(F+"GB_gem_targets.kmz","w",zipfile.ZIP_DEFLATED) as z: z.write(kml,"doc.kml")
os.remove(kml)
# Excel
with pd.ExcelWriter(F+"GB_gem_targets_database.xlsx") as xw:
    pd.DataFrame({"Read me":["Gilgit-Baltistan gemstone prospectivity - target database (final, 2026-12-05)",
      "All values computed from real satellite, terrain, geological-compilation and literature data (see report). No field verification has been carried out.",
      "Ranked targets: target score with documented occurrences. Greenfield: model-only score in areas without documented occurrences.",
      "A score is geological favourability, not a resource. No commercial extraction is recommended until occurrence, quality, grade, continuity, recoverability, economics and legal rights are independently established.",
      "Coordinates: WGS84 decimal degrees (EPSG:4326) of the highest-scoring block centre; polygons in GB_gem_targets.gpkg (EPSG:32643) and KMZ."]}).to_excel(xw,sheet_name="README",index=False)
    D[D["Top-20 rank"].notna()].to_excel(xw,sheet_name="Top20",index=False)
    D.to_excel(xw,sheet_name="All_targets",index=False)
    pd.read_csv(P+"stage5/gb_per_gem_rankings.csv").to_excel(xw,sheet_name="Per_gem_top10",index=False)
    pd.read_csv(P+"stage5/gb_exploration_zones.csv").to_excel(xw,sheet_name="Exploration_zones",index=False)
    pd.read_csv(P+"stage2/gb_known_occurrences.csv").to_excel(xw,sheet_name="Known_occurrences",index=False)
    sch=json.load(open(P+"stage5/scoring_scheme.json")); pd.DataFrame([(k,v if isinstance(v,str) else json.dumps(v)) for k,v in sch.items()],columns=["parameter","definition"]).to_excel(xw,sheet_name="Scoring_scheme",index=False)
print(D["Recommendation"].value_counts().to_string()); print(len(D))
print(D[D["Top-20 rank"].notna()][["Target ID","Top-20 rank","Locality","Gemstone","Recommendation"]].to_string())
