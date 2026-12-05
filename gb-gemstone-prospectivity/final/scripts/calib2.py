import glob, numpy as np, pandas as pd
from pyproj import Transformer
from score import *
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"
occ=pd.read_csv(P+"stage2/gb_known_occurrences.csv"); occ=occ[occ.pos_grade.isin(["A","B"])]
tr=Transformer.from_crs(4326,32643,always_xy=True); rows=[]
def variants(I):
    v=I["valid"]&(I["slope"]>20)&(I["slope"]<60)
    A=rz(I["alb"],v);OH=rz(I["ohco3"],v);FE=rz(I["ferric"],v);FO=rz(I["ferrous"],v)
    return v,{"albedo":A,"ohco3":OH,"low_ferric":-FE,"marble":A+OH-FE,"carb_only":OH-FE,"felsic":A+0.5*OH-FE-0.5*FO,"mafic":FO-A}
seen=set()
for f in sorted(glob.glob("cubes/*.npz")):
    c=load(f); I=indices(c); v,V=variants(I); H,W=v.shape
    for _,o in occ.iterrows():
        if o.occ_id in seen: continue
        x,y=tr.transform(o.lon,o.lat); col,row=~c["T"]*(x,y); row,col=int(row),int(col)
        if not(30<=row<H-30 and 30<=col<W-30): continue
        seen.add(o.occ_id); rad={"A":8,"B":25}[o.pos_grade]
        vr,vc=np.where(v); rng=np.random.default_rng(1); idx=rng.choice(len(vr),300)
        for k,s in V.items():
            s=np.where(v,s,np.nan)
            f_=lambda r_,c_: np.nanmean(s[max(0,r_-rad):r_+rad+1,max(0,c_-rad):c_+rad+1]) if np.isfinite(s[max(0,r_-rad):r_+rad+1,max(0,c_-rad):c_+rad+1]).sum()>=3 else np.nan
            site=f_(row,col); null=np.array([f_(vr[i],vc[i]) for i in idx]); null=null[np.isfinite(null)]
            rows.append(dict(occ=o.occ_id,loc=o.locality[:24],grade=o.pos_grade,model=o.deposit_model[:6],index=k,frac_random_below=round((null<site).mean(),2) if np.isfinite(site) else np.nan))
d=pd.DataFrame(rows); pt=d.pivot_table(index=["occ","loc","grade","model"],columns="index",values="frac_random_below"); pd.set_option("display.width",220); print(pt.to_string())
print(d.groupby(["model","index"]).frac_random_below.mean().unstack().round(2))
