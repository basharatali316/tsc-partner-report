import pystac_client, planetary_computer as pc, collections, json
bbox=[72.4,34.5,77.9,37.1]
es=pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
mpc=pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1",modifier=pc.sign_inplace)
out={}
def q(cat,coll,dt,query=None,maxi=5000):
    s=cat.search(collections=[coll],bbox=bbox,datetime=dt,query=query,max_items=maxi)
    return list(s.items())
# Sentinel-2 L2A, snow-minimum window Aug-Oct, <10% cloud, 2022-2025
s2=q(es,"sentinel-2-l2a","2022-08-01/2025-10-31",{"eo:cloud_cover":{"lt":10}})
s2=[i for i in s2 if i.datetime.month in (8,9,10)]
tiles=collections.Counter(i.properties.get("grid:code",i.properties.get("s2:mgrs_tile")) for i in s2)
print("S2 L2A Aug-Oct 2022-25 cloud<10%:",len(s2),"scenes,",len(tiles),"MGRS tiles")
print(sorted(tiles.items()))
ls=q(mpc,"landsat-c2-l2","2023-08-01/2025-10-31",{"eo:cloud_cover":{"lt":10},"platform":{"in":["landsat-8","landsat-9"]}})
ls=[i for i in ls if i.datetime.month in (8,9,10)]
pr=collections.Counter((i.properties["landsat:wrs_path"],i.properties["landsat:wrs_row"]) for i in ls)
print("Landsat 8/9 C2L2 Aug-Oct 2023-25 cloud<10%:",len(ls),"scenes",sorted(pr.items()))
s1=q(mpc,"sentinel-1-rtc","2025-08-01/2025-09-30")
print("S1 RTC Aug-Sep 2025:",len(s1),"scenes; orbits:",collections.Counter(i.properties.get("sat:orbit_state") for i in s1))
dem=q(mpc,"cop-dem-glo-30",None)
print("Copernicus GLO-30 tiles:",len(dem))
for c in ["aster-l1t","esa-worldcover","io-lulc-annual-v02","modis-10A2-061"]:
    try:
        it=q(mpc,c,None,maxi=3); print(c,"available, sample:",[i.id for i in it][:2])
    except Exception as e: print(c,"ERR",str(e)[:100])
