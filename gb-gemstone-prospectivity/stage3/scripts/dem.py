import os, numpy as np, rasterio, pystac_client, planetary_computer as pc
from rasterio.warp import reproject, Resampling
import grid
mpc=pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1",modifier=pc.sign_inplace)
import geopandas as gpd
aoi=gpd.read_file(grid.S1,layer="aoi")
items=list(mpc.search(collections=["cop-dem-glo-30"],intersects=aoi.buffer(0.1).geometry.iloc[0].__geo_interface__).items())
dem=np.full((grid.H,grid.W),np.nan,"float32")
for it in items:
    with rasterio.open(it.assets["data"].href) as s:
        tmp=np.full_like(dem,np.nan)
        reproject(rasterio.band(s,1),tmp,dst_transform=grid.T,dst_crs=grid.CRS,resampling=Resampling.average,dst_nodata=np.nan)
        dem=np.where(np.isfinite(tmp),tmp,dem)
print("tiles",len(items),"dem range",np.nanmin(dem),np.nanmax(dem))
gy,gx=np.gradient(dem,grid.RES)          # gy: +down rows (south)
slope=np.degrees(np.arctan(np.hypot(gx,gy)))
aspect=np.degrees(np.arctan2(-gx,gy)) % 360   # 0=N clockwise (downslope direction)
def hill(az,el):
    a,e=np.radians(az),np.radians(el); s=np.radians(slope); asp=np.radians(aspect)
    return np.cos(np.radians(90)-e)*np.cos(s)+np.sin(np.radians(90)-e)*np.sin(s)*np.cos(a-asp)
# illumination for mean composite sun geometry (Aug-Oct, 10:30 local): az ~155, elev ~48
cosi=hill(155,48)
grid.write("dem_copernicus_60m.tif",dem,["elevation_m (Copernicus GLO-30, mean to 60 m)"])
grid.write("slope_deg_60m.tif",slope,["slope_deg"])
grid.write("cos_illumination_60m.tif",cosi,["cos(i) for sun az155 el48"])
hs=np.stack([hill(az,30) for az in (0,45,90,135)])
grid.write("hillshade_4az_60m.tif",hs,["az000_el30","az045_el30","az090_el30","az135_el30"])
print("slope mean",np.nanmean(slope),"cosi<0.2 frac",np.nanmean(cosi<0.2))
