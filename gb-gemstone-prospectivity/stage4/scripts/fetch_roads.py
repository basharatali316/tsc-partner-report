import requests, json, time, itertools, sys
urls=["https://overpass.private.coffee/api/interpreter","https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
lats=[34.5,35.15,35.8,36.45,37.1]; lons=[72.4,73.775,75.15,76.525,77.9]
out=[]
for i,j in itertools.product(range(4),range(4)):
    q=f'[out:json][timeout:180];way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|track|road|residential)$"]({lats[i]},{lons[j]},{lats[i+1]},{lons[j+1]});out geom;'
    for k in range(6):
        u=urls[k%2]
        try:
            r=requests.post(u,data={"data":q},headers={"User-Agent":"geology-research-client/0.1"},timeout=240)
            if r.status_code==200 and r.text.lstrip().startswith("{"):
                e=r.json()["elements"]; out+=e; print(i,j,len(e),u.split('/')[2],flush=True); break
            print(i,j,"status",r.status_code,r.text[:80].replace("\n"," "),flush=True)
        except Exception as ex: print(i,j,"err",str(ex)[:80],flush=True)
        time.sleep(10*(k+1))
    time.sleep(3)
json.dump(out,open("roads_tiles.json","w")); print("total",len(out))
