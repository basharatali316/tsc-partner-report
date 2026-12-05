"""Experimental supervised pegmatite model. Geological predictors only (no elevation, no road distance).
Background sampled to match the distance-to-road distribution of the occurrences (access bias control).
Validation: leave-one-cluster-out spatial CV (5 regional clusters) vs random 5-fold CV; knowledge model v20 scored on identical folds."""
import numpy as np, pandas as pd, geopandas as gpd, rasterio, json
from scipy import ndimage
from scipy.signal import fftconvolve
from sklearn.ensemble import RandomForestClassifier
from sklearn.cluster import KMeans
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold
from xgboost import XGBClassifier
import grid
S3="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage3/rasters/"; R4="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage4/rasters/"
m=grid.aoimask(); rng=np.random.default_rng(7)
def rd(p): return rasterio.open(p).read(1).astype("float32")
def smooth(a,r_m):
    r=int(r_m/grid.RES); yy,xx=np.mgrid[-r:r+1,-r:r+1]; k=(xx**2+yy**2<=r*r).astype("float32")
    ok=np.isfinite(a); s=fftconvolve(np.where(ok,a,0),k,mode="same"); n=fftconvolve(ok.astype("float32"),k,mode="same")
    return np.where(n>0.1*k.sum(),s/np.maximum(n,1e-6),np.nan)
F={}
for k in ["KAR","KOH","LAD","IND","HKP"]: F["dom_"+k]=rd(R4+f"dom_soft_{k}.tif")
F["dist_mkt"]=rd(R4+"dist_mkt_shyok_km.tif"); F["dist_mmt"]=rd(R4+"dist_mmt_km.tif")
for k in ["ferric","ohco3","ferrous"]: F["s2_"+k]=smooth(rd(S3+f"s2_{k}_z.tif"),2000)
for k in ["hydroxyl","iron"]: F["crosta_"+k]=smooth(rd(S3+f"s2_crosta_{k}.tif"),2000)
F["lineament"]=rd(S3+"lineament_density_km_per_km2.tif"); F["slope"]=smooth(rd(S3+"slope_deg_60m.tif"),2000)
AST={k:smooth(rd(S3+f"aster_{k}_z.tif"),2000) for k in ["alohRBD6","quartzTIR_QI","maficTIR_MI","calciteCLI"]}
know=rd(R4+"pros_pegmatite_v20_score.tif"); droad=rd(R4+"dist_road_km.tif")
occ=gpd.read_file("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage2/gb_known_occurrences.gpkg").to_crs(grid.CRS)
occ=occ[(occ.train_unique==1)&(occ.deposit_model=="LCT/miarolitic pegmatite")].reset_index(drop=True)
pr,pc=[np.array(x) for x in rasterio.transform.rowcol(grid.T,occ.geometry.x,occ.geometry.y)]
# background: AOI cells >3 km from positives, valid features, road-distance distribution matched to positives
mask=np.ones(m.shape,bool); mask[pr,pc]=False; dpos=ndimage.distance_transform_edt(mask)*grid.RES
cand=np.argwhere(m&(dpos>3000)&np.isfinite(F["s2_ferric"])&np.isfinite(droad))
cand=cand[rng.choice(len(cand),400000,replace=False)]
bins=[0,0.5,1,2,5,10,1e9]; pos_d=droad[pr,pc]; ph=np.histogram(pos_d,bins)[0]/len(pos_d)
cd=droad[cand[:,0],cand[:,1]]; cb=np.digitize(cd,bins)-1; ch=np.bincount(cb,minlength=6)[:6]/len(cd)
w=np.array([ph[b]/max(ch[b],1e-9) for b in cb]); w/=w.sum()
NB=2400; bg=cand[rng.choice(len(cand),NB,replace=False,p=w)]
print("road dist median pos/bg/unmatched:",np.median(pos_d).round(2),np.median(droad[bg[:,0],bg[:,1]]).round(2),np.median(cd).round(2))
rows=np.r_[pr,bg[:,0]]; cols=np.r_[pc,bg[:,1]]; y=np.r_[np.ones(len(pr)),np.zeros(NB)]
X=pd.DataFrame({k:v[rows,cols] for k,v in F.items()}); XA=X.assign(**{k:v[rows,cols] for k,v in AST.items()})
K=know[rows,cols]
# spatial folds: KMeans(5) on positive coords; every sample -> nearest centroid
xy=np.c_[cols,rows].astype(float); km=KMeans(5,random_state=0,n_init=10).fit(xy[:len(pr)]); fold=km.predict(xy)
print("positives per spatial fold:",np.bincount(fold[:len(pr)]),"bg per fold:",np.bincount(fold[len(pr):]))
def models(): return {"RandomForest":RandomForestClassifier(500,min_samples_leaf=3,class_weight="balanced_subsample",random_state=0,n_jobs=4),
                      "XGBoost":XGBClassifier(n_estimators=300,max_depth=3,learning_rate=0.05,subsample=0.8,colsample_bytree=0.8,scale_pos_weight=NB/len(pr),random_state=0,n_jobs=4,verbosity=0)}
res=[]
def evaluate(scheme,splits):
    for name in ["RandomForest","XGBoost","XGBoost+ASTER","Knowledge v20 (no training)"]:
        aucs=[]; allp=np.full(len(y),np.nan)
        for tr,te in splits:
            if y[te].sum()==0 or y[te].sum()==len(te): continue
            if name.startswith("Knowledge"): p=K[te]
            else:
                mdl=models()["XGBoost" if name.startswith("XGB") else name]; Xd=XA if "ASTER" in name else X
                if name=="RandomForest": Xd=Xd.fillna(Xd.median())
                mdl.fit(Xd.iloc[tr],y[tr]); p=mdl.predict_proba(Xd.iloc[te])[:,1]
            aucs.append(roc_auc_score(y[te],p)); allp[te]=p
        res.append(dict(scheme=scheme,model=name,AUC_mean=np.mean(aucs),AUC_min=np.min(aucs),AUC_max=np.max(aucs),folds=len(aucs),fold_AUCs=[round(a,3) for a in aucs]))
evaluate("spatial leave-one-cluster-out",[(np.where(fold!=f)[0],np.where(fold==f)[0]) for f in range(5)])
evaluate("random stratified 5-fold (optimistic)",list(StratifiedKFold(5,shuffle=True,random_state=0).split(X,y)))
R=pd.DataFrame(res); pd.set_option("display.width",220); print(R.round(3).to_string(index=False))
R.to_csv("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage4/supervised_cv_results.csv",index=False)
# full-data RF fit for feature importance only (map NOT used as main product unless spatial CV beats knowledge model)
rf=models()["RandomForest"].fit(X.fillna(X.median()),y)
imp=pd.Series(rf.feature_importances_,X.columns).sort_values(ascending=False); print(imp.round(3).to_string())
imp.to_csv("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage4/supervised_rf_importance.csv")
# predict RF over AOI at 240 m for comparison map
ds=4; mm=m[::ds,::ds]; G=pd.DataFrame({k:v[::ds,::ds][mm] for k,v in F.items()}).fillna(X.median())
pmap=np.full(mm.shape,np.nan,"float32"); pmap[mm]=rf.predict_proba(G)[:,1]
up=np.kron(pmap,np.ones((ds,ds),"float32"))[:grid.H,:grid.W]
with rasterio.open(R4+"pros_pegmatite_RF_experimental.tif","w",**grid.profile()) as d: d.write(np.where(m,up,np.nan).astype("float32"),1); d.set_band_description(1,"EXPERIMENTAL RF probability-like score, 240 m; see spatial CV")
