"""Saling/Khaplu (GB-T038) high-detail map: interactive HTML on satellite imagery + KML/KMZ for Google My Maps / Google Earth + Google Maps links."""
import geopandas as gpd, pandas as pd, json, html, zipfile, os
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"; B=P+"final/field_waypoints/baltistan/"; O=B+"saling/"
T="GB-T038"
W=gpd.read_file(B+"GB_BALTISTAN_waypoints.gpkg",layer="waypoints"); W=W[W.target_id==T].to_crs(4326)
C=gpd.read_file(B+"GB_BALTISTAN_waypoints.gpkg",layer="sample_catchments"); C=C[C.target_id==T].to_crs(4326)
G=gpd.read_file(P+"final/GB_gem_targets.gpkg",layer="targets"); G=G[G["Target ID"]==T].to_crs(4326)
R=gpd.read_file(P+"stage4/roads_osm.gpkg").to_crs(4326); R=R[R.intersects(G.geometry.iloc[0].buffer(0.03))]
W["label"]=W.wp_id.str.split("-").str[-1]
W["gmaps"]=[f"https://www.google.com/maps/search/?api=1&query={p.lat:.6f},{p.lon:.6f}" for _,p in W.iterrows()]
W["gdir"]=[f"https://www.google.com/maps/dir/?api=1&destination={p.road_access_lat:.6f},{p.road_access_lon:.6f}" for _,p in W.iterrows()]
W=W.sort_values("label")
# CSV with links
W[["label","wp_id","wp_type","status","lat","lon","elev_m","road_m","road_access_lat","road_access_lon","access_note","what","detail","gmaps","gdir"]].to_csv(O+"Saling_GB-T038_waypoints_googlemaps.csv",index=False)
# ---------- KML (Google My Maps / Google Earth)
col={"A":"ff00d7ff","B":"ffffe500","C":"ff7f3dff"}; icon={"A":"star","B":"triangle","C":"placemark_circle"}
k=['<?xml version="1.0" encoding="UTF-8"?><kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>Saling / Khaplu gem target GB-T038</name>']
for t in "ABC": k.append(f'<Style id="s{t}"><IconStyle><color>{col[t]}</color><scale>1.3</scale><Icon><href>http://maps.google.com/mapfiles/kml/shapes/{icon[t]}.png</href></Icon></IconStyle><LabelStyle><scale>1.1</scale></LabelStyle></Style>')
k.append('<Style id="poly"><LineStyle><color>ff00ffff</color><width>3</width></LineStyle><PolyStyle><fill>0</fill></PolyStyle></Style><Style id="catch"><LineStyle><color>ffffff00</color><width>2</width></LineStyle><PolyStyle><color>3300ffff</color></PolyStyle></Style>')
def ring(g): return " ".join(f"{x:.6f},{y:.6f},0" for x,y in g.exterior.coords)
def polys(g): return list(g.geoms) if g.geom_type.startswith("Multi") else [g]
k.append(f'<Folder><name>Target polygon</name><Placemark><name>GB-T038 target (46 km2)</name><styleUrl>#poly</styleUrl><MultiGeometry>'+"".join(f'<Polygon><outerBoundaryIs><LinearRing><coordinates>{ring(p)}</coordinates></LinearRing></outerBoundaryIs></Polygon>' for p in polys(G.geometry.iloc[0]))+'</MultiGeometry></Placemark></Folder>')
for t,name in [("A","A - documented locality"),("B","B - stream/float sample sites"),("C","C - outcrop inspection points")]:
    k.append(f"<Folder><name>{name}</name>")
    for _,p in W[W.wp_type.str[0]==t].iterrows():
        d=(f"<b>{p.wp_id}</b> - {p.status}<br>{p.wp_type}<br>Lat/Lon: {p.lat:.6f}, {p.lon:.6f}<br>Elevation: {'' if pd.isna(p.elev_m) else int(p.elev_m)} m<br>"
           f"Road distance: {p.road_m/1000:.1f} km; leave road at {p.road_access_lat:.5f}, {p.road_access_lon:.5f}<br>Access: {p.access_note}<br><br>{p.what}<br><i>{p.detail}</i><br><br>"
           f'<a href="{p.gmaps}">Open in Google Maps</a> | <a href="{p.gdir}">Directions to road access point</a>')
        k.append(f'<Placemark><name>{p.label}</name><description><![CDATA[{d}]]></description><styleUrl>#s{t}</styleUrl><Point><coordinates>{p.lon:.6f},{p.lat:.6f},0</coordinates></Point></Placemark>')
    k.append("</Folder>")
k.append("<Folder><name>Sample-site catchments</name>")
for _,c in C.iterrows():
    for p in polys(c.geometry): k.append(f'<Placemark><name>{c.wp_id.split("-")[-1]} catchment ({c.area_km2} km2)</name><styleUrl>#catch</styleUrl><Polygon><outerBoundaryIs><LinearRing><coordinates>{ring(p)}</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark>')
k.append("</Folder></Document></kml>")
open(O+"Saling_GB-T038.kml","w").write("\n".join(k))
with zipfile.ZipFile(O+"Saling_GB-T038.kmz","w",zipfile.ZIP_DEFLATED) as z: z.write(O+"Saling_GB-T038.kml","doc.kml")
# ---------- interactive HTML (Leaflet, Esri World Imagery sub-metre basemap)
def gj(df,cols): return json.loads(df[cols+["geometry"]].to_json())
wp=gj(W.assign(elev=W.elev_m.fillna(-1)),["label","wp_id","wp_type","status","lat","lon","elev","road_m","road_access_lat","road_access_lon","access_note","what","detail","gmaps","gdir"])
cat=gj(C.assign(lab=C.wp_id.str.split("-").str[-1]),["lab","area_km2"]); tg=gj(G,["Target ID"]); rd=gj(R[["highway","geometry"]],["highway"])
rows="".join(f"<tr><td><b>{p.label}</b></td><td>{p.lat:.5f}, {p.lon:.5f}</td><td>{'' if pd.isna(p.elev_m) else int(p.elev_m)}</td><td>{p.road_m/1000:.1f}</td><td><a href='{p.gmaps}' target='_blank'>Google Maps</a></td></tr>" for _,p in W.iterrows())
page=f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Saling / Khaplu gem target GB-T038 - field map</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"><script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>html,body{{margin:0;height:100%;font:14px system-ui,sans-serif}}#map{{position:absolute;top:0;bottom:0;left:0;right:340px}}
#side{{position:absolute;top:0;bottom:0;right:0;width:340px;overflow:auto;padding:12px;box-sizing:border-box;background:#fafafa;border-left:1px solid #ccc}}
table{{border-collapse:collapse;width:100%;font-size:12px}}td,th{{border-bottom:1px solid #ddd;padding:3px}}h2{{font-size:16px;margin:4px 0}}.n{{font-size:11px;color:#555}}
.lbl{{background:#fff;border:1px solid #333;border-radius:3px;font-weight:700;font-size:11px;padding:0 3px}}
@media(max-width:700px){{#map{{right:0;bottom:45%}}#side{{top:55%;width:100%;border-left:0;border-top:1px solid #ccc}}}}</style></head><body>
<div id="map"></div><div id="side"><h2>GB-T038 Saling / Khaplu, Ghanche</h2>
<div class="n">Aquamarine (also tourmaline), pegmatite model. Score 61.2, Priority 2. Click a point for details, the Google Maps link and directions to where you leave the road.</div>
<p><span style="color:#d4a800">&#9733;</span> A documented (town-level) &nbsp; <span style="color:#00b5c8">&#9650;</span> B stream sample &nbsp; <span style="color:#ff3d7f">&#9679;</span> C outcrop</p>
<table><tr><th>WP</th><th>Lat, Lon</th><th>Elev m</th><th>Road km</th><th></th></tr>{rows}</table>
<p class="n">Imagery: Esri World Imagery (Maxar/Earthstar and others), or OpenStreetMap / OpenTopoMap via the layer switcher. Waypoints and catchments: this study (Sentinel-2, Copernicus DEM), 2026-12-05. Roads: OpenStreetMap.<br><br>
These are sampling and inspection sites, not detected deposits. A1 is a town-level gazetteer coordinate (1-5 km), not a mine. Confirm Central Karakoram National Park status, licence and community consent before any visit.</p></div>
<script>
const WP={json.dumps(wp)},CAT={json.dumps(cat)},TG={json.dumps(tg)},RD={json.dumps(rd)};
const sat=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}',{{maxZoom:19,attribution:'Imagery &copy; Esri, Maxar, Earthstar Geographics, GIS User Community'}});
const lab=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{{z}}/{{y}}/{{x}}',{{maxZoom:19,attribution:'Labels &copy; Esri'}});
const osm=L.tileLayer('https://tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',{{maxZoom:19,attribution:'&copy; OpenStreetMap contributors'}});
const topo=L.tileLayer('https://{{s}}.tile.opentopomap.org/{{z}}/{{x}}/{{y}}.png',{{maxZoom:17,attribution:'&copy; OpenStreetMap contributors, SRTM | OpenTopoMap (CC-BY-SA)'}});
const map=L.map('map',{{layers:[sat,lab]}});
const tg=L.geoJSON(TG,{{style:{{color:'#ffff00',weight:2,dashArray:'6 4',fill:false}}}}).addTo(map);
const ct=L.geoJSON(CAT,{{style:{{color:'#00e5ff',weight:2,fillOpacity:.12}},onEachFeature:(f,l)=>l.bindTooltip(f.properties.lab+' catchment, '+f.properties.area_km2+' km\\u00b2')}}).addTo(map);
const rd=L.geoJSON(RD,{{style:{{color:'#ff8c00',weight:2}}}}).addTo(map);
const C={{A:'#ffd700',B:'#00e5ff',C:'#ff3d7f'}};
const wp=L.geoJSON(WP,{{pointToLayer:(f,ll)=>{{const t=f.properties.wp_type[0];
  const m=L.circleMarker(ll,{{radius:t=='A'?10:8,color:'#000',weight:1.5,fillColor:C[t],fillOpacity:1}});
  m.bindTooltip(f.properties.label,{{permanent:true,direction:'right',className:'lbl',offset:[8,0]}});return m;}},
 onEachFeature:(f,l)=>{{const p=f.properties;l.bindPopup(`<b>${{p.wp_id}}</b> &ndash; ${{p.status}}<br>${{p.wp_type}}<br><b>${{p.lat.toFixed(6)}}, ${{p.lon.toFixed(6)}}</b><br>Elevation: ${{p.elev<0?'-':p.elev+' m'}}<br>Road: ${{(p.road_m/1000).toFixed(1)}} km (leave road at ${{p.road_access_lat.toFixed(5)}}, ${{p.road_access_lon.toFixed(5)}})<br>Access: ${{p.access_note}}<br><br>${{p.what}}<br><i>${{p.detail}}</i><br><br><a href="${{p.gmaps}}" target="_blank">Open in Google Maps</a> | <a href="${{p.gdir}}" target="_blank">Directions to road access</a>`,{{maxWidth:320}});}}}}).addTo(map);
map.fitBounds(tg.getBounds().pad(0.08));
L.control.layers({{'Satellite (Esri, high detail)':sat,'OpenStreetMap':osm,'Topographic':topo}},{{'Place labels':lab,'Waypoints':wp,'Catchments':ct,'Target polygon':tg,'Roads (OSM)':rd}}).addTo(map);
L.control.scale({{imperial:false}}).addTo(map);
</script></body></html>"""
open(O+"Saling_GB-T038_map.html","w").write(page)
print(W[["label","lat","lon","gmaps"]].to_string(index=False))
