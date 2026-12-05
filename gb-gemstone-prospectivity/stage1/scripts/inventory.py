import pystac_client, planetary_computer as pc, geopandas as gpd, pandas as pd, json
from shapely.geometry import shape
OUT="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage1/"
GB=['Astore','Diamer','Ghanche','Ghizer','Gilgit','Hunza','Kharmang','Nagar','Shigar','Skardu']
adm=gpd.read_file("dl/adm2.geojson"); d=adm[adm.shapeName.isin(GB)][['shapeName','geometry']].rename(columns={'shapeName':'district'})
d.to_file(OUT+"gb_aoi.gpkg",layer="districts_adm2_2019",driver="GPKG")
aoi=d.dissolve()[['geometry']]; aoi.to_file(OUT+"gb_aoi.gpkg",layer="aoi",driver="GPKG")
A=aoi.geometry.iloc[0]; print("AOI area km2:",round(aoi.to_crs(32643).area.iloc[0]/1e6), "bounds",[round(x,3) for x in A.bounds])
bbox=list(A.bounds)
es=pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
mpc=pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1",modifier=pc.sign_inplace)
rows=[]
for it in es.search(collections=["sentinel-2-l2a"],intersects=A.__geo_interface__,datetime="2020-08-01/2025-10-31",query={"eo:cloud_cover":{"lt":15}},max_items=6000).items():
    if it.datetime.month not in (8,9,10): continue
    p=it.properties
    rows.append(dict(sensor="Sentinel-2 L2A",id=it.id,tile=p.get("grid:code","").replace("MGRS-",""),date=it.datetime.date().isoformat(),
        cloud=p.get("eo:cloud_cover"),snow=p.get("s2:snow_ice_percentage"),nodata=p.get("s2:nodata_pixel_percentage"),
        processing=p.get("s2:processing_baseline"),geom=shape(it.geometry)))
s2=pd.DataFrame(rows); s2["score"]=s2.cloud+s2.snow+0.5*s2.nodata.fillna(0)
print("S2 candidate scenes:",len(s2))
best=s2.sort_values("score").groupby("tile").head(3).sort_values(["tile","score"])
# Landsat
lr=[]
for it in mpc.search(collections=["landsat-c2-l2"],intersects=A.__geo_interface__,datetime="2021-08-01/2025-10-31",query={"eo:cloud_cover":{"lt":10},"platform":{"in":["landsat-8","landsat-9"]}},max_items=3000).items():
    if it.datetime.month not in (8,9,10): continue
    p=it.properties; lr.append(dict(sensor=p["platform"]+" C2L2",id=it.id,tile=f'{p["landsat:wrs_path"]}/{p["landsat:wrs_row"]}',date=it.datetime.date().isoformat(),cloud=p["eo:cloud_cover"],snow=None,geom=shape(it.geometry)))
ls=pd.DataFrame(lr); lsb=ls.sort_values("cloud").groupby("tile").head(2)
ar=[]
for it in mpc.search(collections=["aster-l1t"],intersects=A.__geo_interface__,datetime="2000-01-01/2008-03-31",max_items=3000).items():
    p=it.properties
    if "SWIR" not in it.assets or (p.get("eo:cloud_cover") or 100)>10 or it.datetime.month not in (7,8,9,10): continue
    ar.append(dict(sensor="ASTER L1T (VNIR+SWIR+TIR)",id=it.id,tile="",date=it.datetime.date().isoformat(),cloud=p["eo:cloud_cover"],snow=None,geom=shape(it.geometry)))
ast=pd.DataFrame(ar)
g=gpd.GeoDataFrame(ast,geometry="geom",crs=4326); cov=g.union_all().intersection(A).area/A.area
print("ASTER SWIR scenes:",len(ast),"AOI fraction covered by union:",round(cov,3))
dem=[dict(sensor="Copernicus DEM GLO-30",id=i.id,tile="",date="2011-2015 (TanDEM-X)",cloud=None,snow=None,geom=shape(i.geometry)) for i in mpc.search(collections=["cop-dem-glo-30"],intersects=A.__geo_interface__).items()]
s1n=len(list(mpc.search(collections=["sentinel-1-rtc"],intersects=A.__geo_interface__,datetime="2025-08-01/2025-09-30").items()))
inv=pd.concat([best,lsb,ast,pd.DataFrame(dem)],ignore_index=True)
inv.drop(columns=["geom"]).to_csv(OUT+"scene_inventory_selected.csv",index=False)
s2.drop(columns=["geom"]).to_csv(OUT+"s2_all_candidates_aug_oct_2020_2025.csv",index=False)
gpd.GeoDataFrame(inv,geometry="geom",crs=4326).drop(columns=[]).to_file(OUT+"gb_aoi.gpkg",layer="scene_footprints",driver="GPKG")
summ=dict(aoi_km2=float(round(aoi.to_crs(32643).area.iloc[0]/1e6)),s2_tiles=int(s2.tile.nunique()),s2_candidates=len(s2),
  s2_best_median_snow=float(s2.sort_values("score").groupby("tile").head(1).snow.median()),
  landsat_scenes=len(ls),aster_swir_scenes=len(ast),aster_aoi_coverage=float(round(cov,3)),dem_tiles=len(dem),s1_rtc_aug_sep_2025=s1n)
json.dump(summ,open(OUT+"availability_summary.json","w"),indent=1); print(summ)
print(s2.sort_values("score").groupby("tile").head(1)[["tile","date","cloud","snow","nodata"]].to_string(index=False))
