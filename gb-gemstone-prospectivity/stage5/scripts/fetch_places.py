import requests,time,json
q='[out:json][timeout:200];(node["place"~"^(town|village|hamlet|city|locality)$"](34.5,72.4,37.1,77.9);node["natural"~"^(peak|glacier)$"]["name"](34.5,72.4,37.1,77.9););out;'
for k in range(8):
    u=["https://maps.mail.ru/osm/tools/overpass/api/interpreter","https://overpass.private.coffee/api/interpreter"][k%2]
    try:
        r=requests.post(u,data={"data":q},headers={"User-Agent":"geology-research-client/0.1"},timeout=260)
        if r.status_code==200 and r.text.lstrip().startswith("{"):
            json.dump(r.json(),open("places.json","w")); print("ok",len(r.json()["elements"])); break
        print(k,r.status_code)
    except Exception as e: print(k,str(e)[:60])
    time.sleep(20)
