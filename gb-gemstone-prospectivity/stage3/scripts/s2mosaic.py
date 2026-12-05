import glob, numpy as np, rasterio, pandas as pd
from sklearn.cluster import MiniBatchKMeans
import grid
m=grid.aoimask(); files=sorted(glob.glob("tiles/*.npz")); print(len(files),"tiles")
keys=[k for k in np.load(files[0]).files if k!="dates"]
acc={k:np.zeros((grid.H,grid.W),"float32") for k in keys}; wsum=np.zeros((grid.H,grid.W),"float32")
for f in files:
    z=np.load(f); w=np.nan_to_num(z["nvalid_mean"].astype("float32"))
    for k in keys:
        a=z[k].astype("float32"); ok=np.isfinite(a)&(w>0); acc[k][ok]+=a[ok]*w[ok]
    wsum+=w
mos={k:np.where(wsum>0,acc[k]/np.maximum(wsum,1e-6),np.nan) for k in keys}
cosi=rasterio.open(grid.R+"cos_illumination_60m.tif").read(1)
valid=m&(mos["nvalid_mean"]>=0.5)&(mos["ndvi_mean"]<0.3)&(cosi>0.2)&np.isfinite(mos["b_swir22_mean"])
print("valid fraction of AOI:",valid.sum()/m.sum())
B=["b_blue_mean","b_green_mean","b_red_mean","b_nir08_mean","b_swir16_mean","b_swir22_mean"]
bands=np.stack([np.where(m,mos[b],np.nan) for b in B])
grid.write("s2_composite_6band_60m.tif",bands,["B2","B3","B4","B8A","B11","B12"])
grid.write("s2_valid_mask_60m.tif",valid.astype("uint8"),["1=valid bare-rock pixel (not snow/cloud/shadow/water/veg, cos(i)>0.2)"],dtype="uint8",nodata=0)
def rz(a):
    v=a[valid]; med=np.nanmedian(v); mad=np.nanmedian(np.abs(v-med))*1.4826
    o=(a-med)/mad; o[~valid]=np.nan; return o
names={"ferric":"Ferric iron B4/B2","ohco3":"Hydroxyl/carbonate B11/B12","ferrous":"Ferrous B12/B8A+B3/B4","gossan":"Gossan B11/B4"}
for k,d in names.items():
    grid.write(f"s2_{k}_z.tif",rz(mos[f"{k}_mean"]),[d+" robust z (60 m mean)"])
    grid.write(f"s2_{k}_zq3.tif",rz(mos[f"{k}_q3"]),[d+" robust z of 20 m upper quartile in 60 m cell"])
# Crosta directed PCA
def crosta(bnames,target,opp):
    X=np.stack([mos[b][valid] for b in bnames],1); mu=X.mean(0); C=np.cov((X-mu).T); ev,V=np.linalg.eigh(C); V=V[:,::-1]; ev=ev[::-1]
    i_t,i_o=bnames.index(target),bnames.index(opp)
    score=[abs(V[i_t,j]-V[i_o,j]) * (np.sign(V[i_t,j])!=np.sign(V[i_o,j])) for j in range(len(bnames))]
    j=int(np.argmax(score)); vec=V[:,j]*(1 if V[i_o,j]>0 else -1)   # bright = high reflectance in the non-absorbing band (opp), low in the absorbing band (target)
    pc=np.full((grid.H,grid.W),np.nan,"float32"); pc[valid]=(X-mu)@vec
    return pc,j,vec,ev/ev.sum()
pcs={}
for nm,bn,t,o in [("hydroxyl",["b_blue_mean","b_nir08_mean","b_swir16_mean","b_swir22_mean"],"b_swir22_mean","b_swir16_mean"),
                  ("iron",["b_blue_mean","b_red_mean","b_nir08_mean","b_swir16_mean"],"b_blue_mean","b_red_mean")]:
    pc,j,vec,var=crosta(bn,t,o); pcs[nm]=dict(pc=j+1,loadings=dict(zip(bn,vec.round(3))),var=var.round(4).tolist())
    grid.write(f"s2_crosta_{nm}.tif",rz(pc),[f"Crosta {nm} PC{j+1} robust z (bright=anomaly)"])
print(pcs)
# unsupervised spectral units: k-means on standardised log-bands + indices
F=np.stack([np.log(np.clip(mos[b],1e-3,None)) for b in B]+[mos["ferric_mean"],mos["ohco3_mean"]],-1)[valid]
F=(F-F.mean(0))/F.std(0)
km=MiniBatchKMeans(12,random_state=0,batch_size=20000,n_init=5).fit(F[np.random.default_rng(0).choice(len(F),min(600000,len(F)),replace=False)])
lab=np.zeros((grid.H,grid.W),"uint8"); lab[valid]=km.predict(F)+1
grid.write("s2_spectral_units_k12.tif",lab,["k-means spectral unit 1..12 (0 = masked)"],dtype="uint8",nodata=0)
cent=pd.DataFrame(km.cluster_centers_,columns=["B2","B3","B4","B8A","B11","B12","ferric","ohco3"]); cent.index=range(1,13)
cent["n_px"]=np.bincount(lab[valid],minlength=13)[1:]; cent.round(3).to_csv("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage3/s2_spectral_units_centroids.csv")
import json; json.dump(pcs,open("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage3/s2_crosta_pca.json","w"),indent=1,default=str)
