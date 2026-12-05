import geopandas as gpd, pandas as pd
from shapely.ops import linemerge
from shapely.geometry import MultiLineString
S1="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage1/gb_aoi.gpkg"
OUT="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage2/gb_structure.gpkg"
aoi=gpd.read_file(S1,layer="aoi"); A=aoi.geometry.iloc[0]
box=(72.0,34.0,78.3,37.5)
p=gpd.read_file("dl/gt/plates&provinces/global_gprv.shp",bbox=box).to_crs(32643)
lab={"Karakoram Province":"Karakoram terrane (Eurasian margin: batholith, Karakoram Metamorphic Complex)",
     "Kohistan Arc":"Kohistan island arc (Cretaceous arc, Chilas complex, Kamila amphibolites)",
     "Ladakh Arc":"Ladakh arc (eastern continuation of Kohistan arc)",
     "Himalayan Orogenic Belt":"Indian Plate (Higher Himalaya incl. Nanga Parbat–Haramosh Massif)",
     "South Pamir":"Hindu Kush–South Pamir terrane","Afghan Tajik Block":"Afghan–Tajik block"}
p["domain"]=p.prov_name.map(lab).fillna(p.prov_name)
dom=gpd.clip(p,aoi.to_crs(32643))[["prov_name","domain","prov_ref","geometry"]]
dom["area_km2"]=(dom.area/1e6).round(0); print(dom[["prov_name","area_km2"]])
names={frozenset(["Kohistan Arc","Karakoram Province"]):"Main Karakoram Thrust (MKT) / Shyok (Northern) Suture",
 frozenset(["Ladakh Arc","Karakoram Province"]):"Shyok (Northern) Suture",
 frozenset(["Kohistan Arc","Himalayan Orogenic Belt"]):"Main Mantle Thrust (MMT) / Indus Suture",
 frozenset(["Ladakh Arc","Himalayan Orogenic Belt"]):"MMT / Indus Suture (incl. NPHM eastern margin)",
 frozenset(["Karakoram Province","South Pamir"]):"Karakoram–Hindu Kush boundary (Tirich Mir zone)",
 frozenset(["Karakoram Province","Himalayan Orogenic Belt"]):"Karakoram–Himalaya contact (Karakoram fault zone)"}
rows=[]
pp=p.reset_index(drop=True)
for i in range(len(pp)):
    for j in range(i+1,len(pp)):
        k=frozenset([pp.prov_name[i],pp.prov_name[j]])
        if k not in names: continue
        b=pp.geometry[i].boundary.intersection(pp.geometry[j].buffer(50).boundary.buffer(200))
        b=pp.geometry[i].boundary.intersection(pp.geometry[j].buffer(300))
        if b.is_empty: continue
        rows.append(dict(structure=names[k],provinces=" | ".join(sorted(k)),source="Derived: shared boundary of Hasterok et al. (2022) geological provinces",positional_uncertainty_km="5-10",geometry=b))
su=gpd.GeoDataFrame(rows,crs=32643); su=gpd.clip(su,aoi.to_crs(32643).buffer(2000))
su["length_km"]=(su.length/1e3).round(0); print(su[["structure","length_km"]])
f=gpd.read_file("dl/gem_faults.geojson",bbox=box).to_crs(32643); f=gpd.clip(f,aoi.to_crs(32643).buffer(5000))
f=f[["name","slip_type","catalog_name","reference","accuracy","activity_confidence","geometry"]]; f["source"]="GEM Global Active Faults (Styron & Pagani 2020)"
f["length_km"]=(f.length/1e3).round(1); print(f[["name","slip_type","catalog_name","length_km"]])
for g,l in [(dom,"lithotectonic_domains"),(su,"sutures_derived"),(f,"active_faults_gem")]:
    g.to_crs(4326).to_file(OUT,layer=l,driver="GPKG")
ig=gpd.read_file("dl/gt/point_data/igneous_dates.shp",bbox=box); ig=ig[ig.within(A)]
ig.to_file(OUT,layer="igneous_ages_context",driver="GPKG"); print("saved")
# Post-step (applied in Stage 2): 'Songpan-Ganzi Hoh-Xil Terrane' polygon inside AOI relabelled as Karakoram terrane (generalisation artefact).
