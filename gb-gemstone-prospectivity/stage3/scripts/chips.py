import os, numpy as np, pandas as pd, rasterio, pystac_client, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rasterio.windows import from_bounds
from pyproj import Transformer
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR",AWS_NO_SIGN_REQUEST="YES")
O="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"
occ=pd.read_csv(O+"stage2/gb_known_occurrences.csv")
sel=occ[occ.pos_grade.isin(["A","B"])|(occ.occ_id=="GB-OCC-030")].copy()
es=pystac_client.Client.open("https://earth-search.aws.element84.com/v1")
cand=pd.read_csv(O+"stage1/s2_all_candidates_aug_oct_2020_2025.csv")
fig,axs=plt.subplots(3,4,figsize=(16,12.5),dpi=150); axs=axs.ravel()
rows=[]
for ax,(_,r) in zip(axs,sel.iterrows()):
    its=list(es.search(collections=["sentinel-2-l2a"],intersects={"type":"Point","coordinates":[r.lon,r.lat]},datetime="2020-08-01/2025-10-31",query={"eo:cloud_cover":{"lt":5}},max_items=60).items())
    its=[i for i in its if i.datetime.month in (8,9,10)]
    its.sort(key=lambda i:(i.properties.get("s2:snow_ice_percentage",99)+i.properties["eo:cloud_cover"]))
    it=its[0]
    with rasterio.open(it.assets["visual"].href) as s:
        x,y=Transformer.from_crs(4326,s.crs,always_xy=True).transform(r.lon,r.lat)
        w=from_bounds(x-1500,y-1500,x+1500,y+1500,s.transform); a=s.read(window=w)
    ax.imshow(np.moveaxis(a,0,-1),extent=[-1.5,1.5,-1.5,1.5]); ax.plot(0,0,"+",c="yellow",ms=18,mew=2)
    ax.add_patch(plt.Circle((0,0),{"A":.25,"B":1.0,"C":2.5}.get(r.pos_grade,1),fill=False,ec="yellow",ls="--"))
    ax.set_title(f"{r.occ_id} {r.locality[:28]}\ngrade {r.pos_grade} | {it.id.split('_')[0]}_{it.id.split('_')[2]} {it.datetime.date()}",fontsize=7.5)
    ax.set_xticks([-1,0,1]); ax.set_yticks([-1,0,1]); ax.tick_params(labelsize=6)
    rows.append(dict(occ_id=r.occ_id,locality=r.locality,grade=r.pos_grade,lat=r.lat,lon=r.lon,scene=it.id,date=str(it.datetime.date())))
for ax in axs[len(sel):]: ax.axis("off")
fig.suptitle("Sentinel-2 L2A true colour (10 m, TCI) 3x3 km chips centred on published coordinates (grade A/B) and Khaltaro geocode (C). Axes in km from point; dashed circle = nominal positional uncertainty.\nN up. Purpose: check for visible workings/dumps/tracks. Data: ESA Copernicus Sentinel-2 via Element 84 Earth Search.",fontsize=9)
plt.tight_layout(rect=(0,0,1,.95)); plt.savefig(O+"stage3/fig_stage3_occurrence_chips.png")
pd.DataFrame(rows).to_csv(O+"stage3/occurrence_chip_scenes.csv",index=False); print(len(rows))
