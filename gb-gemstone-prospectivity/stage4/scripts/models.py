"""Knowledge-driven fuzzy weighted-overlay models + Monte Carlo weight sensitivity + capture-efficiency check."""
import numpy as np, rasterio, json, geopandas as gpd, pandas as pd
from scipy import ndimage
import grid
R4="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage4/rasters/"
m=grid.aoimask()
def rd(n):
    with rasterio.open(R4+n) as s: return s.read(1).astype("float32")
def wr(name,a,desc):
    with rasterio.open(R4+name,"w",**grid.profile()) as d: d.write(np.where(m,a,np.nan).astype("float32"),1); d.set_band_description(1,desc)
ev={k:rd(f"ev_{k}.tif") for k in ["peg_domain","peg_suture","peg_felsic","struct_lineament","rub_domain","rub_mkt","rub_carbonate","rub_tirmafic_exp","eme_mafic","eme_domain","eme_margin"]}
SPEC={
 "pegmatite":{"peg_domain":.40,"peg_suture":.35,"peg_felsic":.20,"struct_lineament":.05},
 "ruby_spinel":{"rub_domain":.35,"rub_mkt":.35,"rub_carbonate":.25,"struct_lineament":.05},
 "ruby_spinel_exp_tirmafic":{"rub_domain":.30,"rub_mkt":.30,"rub_carbonate":.20,"rub_tirmafic_exp":.15,"struct_lineament":.05},
}
def combine(spec,E): return sum(w*E[k] for k,w in spec.items())/sum(spec.values())
S={k:combine(v,ev) for k,v in SPEC.items()}
# emerald: contact = sqrt( focal max(1 km) of mafic  x  focal max(1 km) of normalised pegmatite favourability )
fp=ndimage.maximum_filter(np.nan_to_num(S["pegmatite"]),size=33); fm=ndimage.maximum_filter(np.nan_to_num(ev["eme_mafic"]),size=33)
pn=(fp-np.nanpercentile(S["pegmatite"][m],5))/(np.nanpercentile(S["pegmatite"][m],99)-np.nanpercentile(S["pegmatite"][m],5)); pn=np.clip(pn,0,1)
ev["eme_contact"]=np.sqrt(np.clip(fm,0,1)*pn)
SPEC["emerald"]={"eme_contact":.40,"eme_domain":.25,"eme_margin":.25,"struct_lineament":.10}
S["emerald"]=combine(SPEC["emerald"],ev)
wr("ev_eme_contact.tif",ev["eme_contact"],"emerald contact co-occurrence")
# percentile-rank scores (0-100, AOI) so models are comparable; raw scores also saved
for k,a in list(S.items()):
    v=a[m]; ranks=np.full(a.shape,np.nan,"float32"); order=v.argsort(); pr=np.empty_like(v); pr[order]=np.linspace(0,100,len(v)); ranks[m]=pr
    wr(f"pros_{k}_score.tif",a,f"{k} fuzzy weighted score 0-1"); wr(f"pros_{k}_pctile.tif",ranks,f"{k} AOI percentile rank 0-100")
    S[k+"_pct"]=ranks
# Monte Carlo weight sensitivity at 240 m (Dirichlet, concentration 20 x weights)
rng=np.random.default_rng(42); ds=4; mm=m[::ds,::ds]
unc={}
for k in ["pegmatite","ruby_spinel","emerald"]:
    keys=list(SPEC[k]); w0=np.array([SPEC[k][x] for x in keys]); Es=np.stack([ev[x][::ds,::ds][mm] for x in keys],1)
    R=[]
    for it in range(150):
        w=rng.dirichlet(w0*20); s=Es@w; R.append(s.argsort().argsort()/len(s)*100)
    R=np.array(R,dtype="float32"); sd=np.full(mm.shape,np.nan,"float32"); sd[mm]=R.std(0)
    p10=np.full(mm.shape,np.nan,"float32"); p10[mm]=(R>=90).mean(0)
    up=lambda x: np.kron(x,np.ones((ds,ds),"float32"))[:grid.H,:grid.W]
    wr(f"pros_{k}_rank_sd.tif",up(sd),"SD of percentile rank under Dirichlet weight perturbation (150 draws)")
    wr(f"pros_{k}_prob_top10.tif",up(p10),"fraction of weight draws placing the cell in the top 10%")
    unc[k]=float(np.nanmedian(sd))
# capture efficiency + AUC vs local/regional background (NB: weights chosen from literature that was itself built on these sites -> not independent validation)
occ=gpd.read_file("/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage2/gb_known_occurrences.gpkg").to_crs(grid.CRS); occ=occ[occ.train_unique==1]
r,c=rasterio.transform.rowcol(grid.T,occ.geometry.x,occ.geometry.y); r,c=np.array(r),np.array(c)
rows=[]
for k,model in [("pegmatite","LCT/miarolitic pegmatite"),("ruby_spinel","marble-hosted ruby/spinel"),("ruby_spinel_exp_tirmafic","marble-hosted ruby/spinel"),("emerald","emerald: pegmatite/vein - mafic contact")]:
    sel=(occ.deposit_model==model).values; pct=S[k+"_pct"]
    # use max percentile within 1 km of point (positional error of grade C)
    pm=ndimage.maximum_filter(np.nan_to_num(pct,nan=-1),size=33)
    v=pm[r[sel],c[sel]]
    rows.append(dict(model=k,n=int(sel.sum()),median_pctile=float(np.median(v)),in_top5=float((v>=95).mean()),in_top10=float((v>=90).mean()),in_top20=float((v>=80).mean()),median_rank_sd=unc.get(k)))
cap=pd.DataFrame(rows); cap.to_csv(R4+"../capture_efficiency.csv",index=False); print(cap.round(3).to_string(index=False))
json.dump(SPEC,open(R4+"../model_weights.json","w"),indent=1)
