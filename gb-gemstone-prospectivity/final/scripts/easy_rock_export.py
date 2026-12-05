"""Export easy-bedrock points with a manual visual check on Esri World Imagery (~0.5-1 m), as CSV/GPX/KMZ/HTML."""
import geopandas as gpd, pandas as pd, json, html, zipfile, shutil
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"; O=P+"final/field_waypoints/baltistan/easy_rock/"
p=gpd.read_file(O+"easy_rock_points.gpkg").reset_index(drop=True)
# visual verdicts recorded from 16-zoom Esri imagery screenshots (contact sheet easy_rock_imagery_check.jpg), keyed by row index
V={0:"clear rock",1:"clear rock",2:"clear rock (river-side road cut)",3:"clear rock",4:"clear rock",5:"mixed rock/debris",6:"clear rock (road cut)",7:"clear rock (cliff by river)",
   8:"unverified (haze in imagery)",9:"unverified (cloud in imagery)",10:"debris-mantled",11:"debris-mantled",12:"mixed rock/debris",13:"clear rock",14:"duplicate",15:"mixed rock/debris",
   20:"debris-mantled",21:"clear rock (river gorge)",22:"debris-mantled",23:"clear rock",54:"clear rock",55:"clear rock",56:"mixed rock/debris",57:"clear rock"}
p["imagery_check"]=p.index.map(V)
p=p[p.imagery_check.notna()&(p.imagery_check!="duplicate")].copy()
p["code"]=p.target_id.str.replace("GB-","")+"-R"+(p.groupby("target_id").cumcount()+1).astype(str)
p.drop(columns="geometry").to_csv(O+"Baltistan_easy_bedrock_points.csv",index=False)
p.to_file(O+"Baltistan_easy_bedrock_points.gpkg",layer="points",driver="GPKG")
good=p[p.imagery_check.str.startswith(("clear","mixed"))]
sym={"clear":"Summit","mixed":"Flag, Blue"}
with open(O+"Baltistan_easy_bedrock_points.gpx","w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="GB gemstone prospectivity study" xmlns="http://www.topografix.com/GPX/1/1">\n')
    for _,r in good.iterrows():
        d=f"{r.locality} ({r.gem}) | {r.imagery_check} | {r.rock_patch_ha} ha steep bedrock | {r.status} | road {r.road_m} m, leave road at {r.road_access_lat:.5f},{r.road_access_lon:.5f}"
        f.write(f'<wpt lat="{r.lat:.6f}" lon="{r.lon:.6f}"><ele>{r.elev_m}</ele><name>{r.code}</name><desc>{html.escape(d)}</desc><sym>{sym[r.imagery_check[:5]]}</sym></wpt>\n')
    f.write("</gpx>\n")
k=['<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>Baltistan - easy exposed bedrock outcrops</name>',
   '<Style id="clear"><IconStyle><color>ff00ff00</color><scale>1.2</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/placemark_circle.png</href></Icon></IconStyle></Style>',
   '<Style id="mixed"><IconStyle><color>ff00a5ff</color><scale>1.0</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/placemark_circle.png</href></Icon></IconStyle></Style>']
for t,s in good.groupby("target_id",sort=False):
    k.append(f"<Folder><name>{t} {html.escape(s.locality.iloc[0])} ({s.gem.iloc[0]})</name>")
    for _,r in s.iterrows():
        d=(f"<b>{r.code}</b> - {r.imagery_check}<br>{r.lat:.6f}, {r.lon:.6f} | {r.elev_m} m | slope {r.slope_deg} deg<br>{r.rock_patch_ha} ha steep bedrock patch<br>"
           f"Road: {r.road_m} m (leave road at {r.road_access_lat:.5f}, {r.road_access_lon:.5f})<br>{r.status} (nearest record: {html.escape(r.nearest_doc)}, {r.dist_doc_km} km)<br><a href='{r.gmaps}'>Open in Google Maps</a>")
        k.append(f'<Placemark><name>{r.code}</name><description><![CDATA[{d}]]></description><styleUrl>#{r.imagery_check[:5]}</styleUrl><Point><coordinates>{r.lon:.6f},{r.lat:.6f},0</coordinates></Point></Placemark>')
    k.append("</Folder>")
k.append("</Document></kml>")
open(O+"tmp.kml","w").write("\n".join(k))
with zipfile.ZipFile(O+"Baltistan_easy_bedrock_points.kmz","w",zipfile.ZIP_DEFLATED) as z: z.write(O+"tmp.kml","doc.kml")
import os; os.remove(O+"tmp.kml")
# interactive map
fc=json.loads(p.to_crs(4326)[["code","target_id","locality","gem","lat","lon","elev_m","slope_deg","rock_patch_ha","road_m","road_access_lat","road_access_lon","status","nearest_doc","dist_doc_km","imagery_check","gmaps","geometry"]].to_json())
rows="".join(f"<tr><td><b>{r.code}</b></td><td>{r.lat:.5f}, {r.lon:.5f}</td><td>{r.elev_m}</td><td>{r.road_m}</td><td>{r.imagery_check}</td><td><a href='{r.gmaps}' target='_blank'>Maps</a></td></tr>" for _,r in p.iterrows())
page=open(P+"final/scripts/easy_rock_template.html").read().replace("__FC__",json.dumps(fc)).replace("__ROWS__",rows)
open(O+"Baltistan_easy_bedrock_map.html","w").write(page)
shutil.copy("/tmp/claude-0/s/576500582953/scratchpad/contact.jpg",O+"easy_rock_imagery_check.jpg")
print(p.imagery_check.value_counts().to_dict()); print(good[["code","lat","lon","elev_m","road_m","rock_patch_ha","status","imagery_check"]].to_string(index=False))
