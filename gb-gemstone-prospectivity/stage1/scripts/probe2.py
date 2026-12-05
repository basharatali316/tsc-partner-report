import pystac_client, planetary_computer as pc, collections
bbox=[72.4,34.5,77.9,37.1]
mpc=pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1",modifier=pc.sign_inplace)
it=list(mpc.search(collections=["aster-l1t"],bbox=bbox,datetime="2000-01-01/2008-03-31",max_items=3000).items())
print("ASTER L1T pre-Apr2008:",len(it))
good=[i for i in it if (i.properties.get("eo:cloud_cover") or 100)<10 and i.datetime.month in (7,8,9,10)]
print("  cloud<10% Jul-Oct:",len(good))
if good: print("  props sample:",{k:v for k,v in good[0].properties.items() if 'aster' in k or 'cloud' in k}, list(good[0].assets)[:12])
