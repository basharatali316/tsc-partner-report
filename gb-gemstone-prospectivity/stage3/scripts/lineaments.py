"""DEM lineaments: Canny edges on 4 hillshades (az 0/45/90/135, el 30) -> probabilistic Hough segments
(min 25 px = 1.5 km, gap 3 px) -> dedupe -> density (km per km2, 2.5 km radius) + orientation."""
import numpy as np, rasterio, geopandas as gpd
from skimage.feature import canny
from skimage.transform import probabilistic_hough_line
from shapely.geometry import LineString
from scipy import ndimage
import grid
hs=rasterio.open(grid.R+"hillshade_4az_60m.tif").read()
m=grid.aoimask()
segs=[]; B=1024; ov=64
rng=np.random.default_rng(0)
for k in range(4):
    h=np.nan_to_num(hs[k],nan=0.5)
    for r0 in range(0,grid.H,B):
        for c0 in range(0,grid.W,B):
            r1,c1=min(r0+B+ov,grid.H),min(c0+B+ov,grid.W)
            blk=h[r0:r1,c0:c1]
            if not m[r0:r1,c0:c1].any(): continue
            e=canny(blk,sigma=2.0,low_threshold=0.05,high_threshold=0.12)&m[r0:r1,c0:c1]
            for (x0,y0),(x1,y1) in probabilistic_hough_line(e,threshold=10,line_length=25,line_gap=3,rng=rng):
                segs.append((k,c0+x0,r0+y0,c0+x1,r0+y1))
s=np.array(segs,float); print("raw segments",len(s))
T=grid.T
def xy(c,r): return T*(c+.5,r+.5)
geoms=[LineString([xy(a,b),xy(c,d)]) for _,a,b,c,d in s]
g=gpd.GeoDataFrame({"hs_az":[(0,45,90,135)[int(k)] for k in s[:,0]]},geometry=geoms,crs=grid.CRS)
g["length_km"]=g.length/1e3
az=np.degrees(np.arctan2(s[:,3]-s[:,1],-(s[:,4]-s[:,2])))%180   # strike, 0=N
g["strike_deg"]=az.round(1)
# dedupe near-identical segments detected in several hillshades: midpoint snapped to 300 m + strike bin 10 deg
mid=g.geometry.interpolate(0.5,normalized=True)
key=(mid.x//300).astype(int).astype(str)+"_"+(mid.y//300).astype(int).astype(str)+"_"+(g.strike_deg//10).astype(int).astype(str)
g=g.loc[~key.duplicated()].reset_index(drop=True); print("deduped",len(g),"total km",round(g.length_km.sum()))
g.to_crs(4326).to_file("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage3/lineaments_dem.gpkg",layer="lineaments_dem",driver="GPKG")
# density raster
from rasterio.features import rasterize
lr=rasterize([(geom,1) for geom in g.geometry],out_shape=(grid.H,grid.W),transform=T,dtype="uint8",all_touched=False).astype("float32")
rad=int(2500/grid.RES); yy,xx=np.mgrid[-rad:rad+1,-rad:rad+1]; disk=(xx**2+yy**2<=rad**2).astype("float32")
dens=ndimage.convolve(lr,disk,mode="constant")*grid.RES/1e3/(disk.sum()*(grid.RES/1e3)**2)
dens[~m]=np.nan; grid.write("lineament_density_km_per_km2.tif",dens,["DEM lineament density km/km2, 2.5 km radius"])
# NE- and NW-trending (cross-strike to the regional E-W/NW-SE fabric) density for structural intersections
for name,(lo,hi) in {"ns":(150,30),"ew":(60,120)}.items():
    sel=g[(g.strike_deg>=lo)|(g.strike_deg<hi)] if lo>hi else g[(g.strike_deg>=lo)&(g.strike_deg<hi)]
    r=rasterize([(geom,1) for geom in sel.geometry],out_shape=(grid.H,grid.W),transform=T,dtype="uint8").astype("float32")
    d=ndimage.convolve(r,disk,mode="constant")*grid.RES/1e3/(disk.sum()*(grid.RES/1e3)**2); d[~m]=np.nan
    grid.write(f"lineament_density_{name}.tif",d,[f"density of {name}-trending lineaments"])
print("density p50/p95",np.nanpercentile(dens,[50,95]))
print(np.histogram(g.strike_deg,bins=np.arange(0,181,15))[0])
