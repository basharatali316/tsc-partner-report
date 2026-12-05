import glob, numpy as np, pandas as pd, rasterio, geopandas as gpd
from pyproj import Transformer
from score import *
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"
occ=pd.read_csv(P+"stage2/gb_known_occurrences.csv"); occ=occ[occ.pos_grade.isin(["A","B","C"])]
tr=Transformer.from_crs(4326,32643,always_xy=True)
rows=[]
for f in sorted(glob.glob("cubes/*.npz")):
    c=load(f); I=indices(c); S=scores(I); H,W=c["blue"].shape
    for _,o in occ.iterrows():
        x,y=tr.transform(o.lon,o.lat); col,row=~c["T"]*(x,y); row,col=int(row),int(col)
        if not(0<=row<H and 0<=col<W): continue
        rad={"A":8,"B":25,"C":60}[o.pos_grade]   # search radius in 20 m pixels: 160 m, 500 m, 1.2 km
        win=(slice(max(0,row-rad),row+rad+1),slice(max(0,col-rad),col+rad+1))
        for k in ["marble","felsic"]:
            s=S[k]; allv=s[np.isfinite(s)]
            if allv.size<1000: continue
            w=s[win]; w=w[np.isfinite(w)]
            if w.size==0: continue
            pct=(allv<np.nanmax(w)).mean()*100
            # null: same-size windows at random valid positions
            rng=np.random.default_rng(0); null=[]
            vr,vc=np.where(np.isfinite(s))
            for i in rng.choice(len(vr),200):
                ww=s[max(0,vr[i]-rad):vr[i]+rad+1,max(0,vc[i]-rad):vc[i]+rad+1]; null.append(np.nanmax(ww))
            rows.append(dict(cube=f.split("/")[1][:-4],occ=o.occ_id,loc=o.locality[:30],grade=o.pos_grade,model=o.deposit_model[:12],index=k,site_max_pctile=round(pct,1),null_frac_below=round((np.array(null)<np.nanmax(w)).mean(),2)))
d=pd.DataFrame(rows).drop_duplicates(["occ","index"])
pd.set_option("display.width",200); print(d.to_string())
d.to_csv("calibration.csv",index=False)
