import requests,time,json
q='[out:json][timeout:240];(relation["boundary"="protected_area"](34.5,72.4,37.1,77.9);relation["boundary"="national_park"](34.5,72.4,37.1,77.9);way["boundary"="national_park"](34.5,72.4,37.1,77.9);way["boundary"="protected_area"](34.5,72.4,37.1,77.9);relation["leisure"="nature_reserve"](34.5,72.4,37.1,77.9););out geom;'
for k in range(8):
    u=["https://maps.mail.ru/osm/tools/overpass/api/interpreter","https://overpass.private.coffee/api/interpreter"][k%2]
    try:
        r=requests.post(u,data={"data":q},headers={"User-Agent":"geology-research-client/0.1"},timeout=300)
        if r.status_code==200 and r.text.lstrip().startswith("{"):
            json.dump(r.json(),open("pa.json","w")); print("ok",len(r.json()["elements"])); break
        print(k,r.status_code)
    except Exception as e: print(k,str(e)[:60])
    time.sleep(20)
