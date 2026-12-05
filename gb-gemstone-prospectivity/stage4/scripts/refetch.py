import requests, json, time, sys
u="https://maps.mail.ru/osm/tools/overpass/api/interpreter"
lats=[34.5,35.15,35.8,36.45,37.1]; lons=[72.4,73.775,75.15,76.525,77.9]
out=[]
for (i,j) in [tuple(map(int,a.split(','))) for a in sys.argv[1:]]:
    la=[lats[i],(lats[i]+lats[i+1])/2,lats[i+1]]; lo=[lons[j],(lons[j]+lons[j+1])/2,lons[j+1]]
    for a in range(2):
        for b in range(2):
            q=f'[out:json][timeout:180];way["highway"~"^(motorway|trunk|primary|secondary|tertiary|unclassified|track|road|residential)$"]({la[a]},{lo[b]},{la[a+1]},{lo[b+1]});out geom;'
            for k in range(5):
                try:
                    r=requests.post(u,data={"data":q},headers={"User-Agent":"geology-research-client/0.1"},timeout=240)
                    if r.status_code==200 and r.text.lstrip().startswith("{"):
                        e=r.json()["elements"]; out+=e; print(i,j,a,b,len(e),flush=True); break
                    print(i,j,a,b,"status",r.status_code,flush=True)
                except Exception as ex: print(i,j,a,b,"err",str(ex)[:60],flush=True)
                time.sleep(15*(k+1))
json.dump(out,open("roads_refetch.json","w")); print("total",len(out))
