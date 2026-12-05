import numpy as np, rasterio
from scipy import ndimage
def load(f):
    z=np.load(f,allow_pickle=True); c={k:z[k] for k in z.files}
    c["T"]=rasterio.Affine(*c["transform"]); return c
def indices(c):
    b,g,r,n,s1,s2=[c[k]/10000 for k in ["blue","green","red","nir","swir16","swir22"]]
    scl=c["scl"]; dem=c["dem"]
    eps=1e-4
    alb=(b+g+r+n)/4
    ndsi=(g-s1)/(g+s1+eps); ndvi=(n-r)/(n+r+eps)
    ferric=r/(b+eps); ohco3=s1/(s2+eps); ferrous=s2/(n+eps)+g/(r+eps)
    gy,gx=np.gradient(np.nan_to_num(dem),20); slope=np.degrees(np.arctan(np.hypot(gx,gy)))
    valid=(b>0)&np.isin(scl,[4,5])&(ndsi<0.2)&(ndvi<0.3)&np.isfinite(dem)
    return dict(alb=alb,ndsi=ndsi,ndvi=ndvi,ferric=ferric,ohco3=ohco3,ferrous=ferrous,slope=slope,dem=dem,valid=valid)
def rz(a,v):
    m=np.nanmedian(a[v]); s=1.4826*np.nanmedian(np.abs(a[v]-m))+1e-6; return (a-m)/s
def scores(I):
    v=I["valid"]; A=rz(I["alb"],v); OH=rz(I["ohco3"],v); FE=rz(I["ferric"],v); FO=rz(I["ferrous"],v)
    marble=A+OH-FE              # bright, strong 2.2-2.3 um absorption (carbonate), low ferric iron
    felsic=A+0.5*OH-FE-0.5*FO   # bright leucocratic rock, low Fe2+/Fe3+ (pegmatite/leucogranite/aplite)
    mafic=-A+FO                 # dark Fe2+-rich rock (amphibolite/ultramafic)
    out={}
    for k,s in [("marble",marble),("felsic",felsic),("mafic",mafic)]:
        out[k]=np.where(v,s,np.nan)
    # emerald contact: felsic top-10% pixel within 60 m of mafic top-10% pixel
    f90=np.nanpercentile(out["felsic"],90); m90=np.nanpercentile(out["mafic"],90)
    fe=np.nan_to_num(out["felsic"])>f90; ma=np.nan_to_num(out["mafic"])>m90
    near_m=ndimage.binary_dilation(ma,iterations=3)
    out["contact"]=np.where(v&fe&near_m,out["felsic"]+np.nan_to_num(out["mafic"],nan=0).clip(0)*0+1,np.nan)
    return out
