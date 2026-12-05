"""Stage 5a: 4.8 km block grid over GB, per-block evidence statistics and per-gem transparent scores."""
import numpy as np, rasterio, geopandas as gpd, pandas as pd, json
from shapely.geometry import box
import grid
P="/home/user/tsc-partner-report/gb-gemstone-prospectivity/"; R3=P+"stage3/rasters/"; R4=P+"stage4/rasters/"; S5=P+"stage5/"
B=80; nby=int(np.ceil(grid.H/B)); nbx=int(np.ceil(grid.W/B)); BS=B*grid.RES/1e3
m=grid.aoimask()
def blocks(a):
    out=np.full((nby*B,nbx*B),np.nan,"float32"); out[:grid.H,:grid.W]=np.where(m,a,np.nan)
    return out.reshape(nby,B,nbx,B).transpose(0,2,1,3).reshape(nby,nbx,B*B)
def rd(p): return rasterio.open(p).read(1).astype("float32")
def stat(p,f):
    b=blocks(rd(p))
    with np.errstate(all="ignore"): return f(b)
p90=lambda b: np.nanpercentile(b,90,axis=2); mean=lambda b: np.nanmean(b,axis=2); med=lambda b: np.nanmedian(b,axis=2)
mn=lambda b: np.nanmin(b,axis=2); p10=lambda b: np.nanpercentile(b,10,axis=2)
cnt=blocks(m.astype("float32")); aoif=np.nansum(cnt,axis=2)/(B*B)
F={}
F["M_peg"]=stat(R4+"pros_pegmatite_v20_pctile.tif",p90)/100; F["M_rub"]=stat(R4+"pros_ruby_spinel_pctile.tif",p90)/100; F["M_eme"]=stat(R4+"pros_emerald_pctile.tif",p90)/100
F["G_peg"]=(stat(R4+"ev_peg_domain_20km.tif",p90)+stat(R4+"ev_peg_suture.tif",p90))/2
F["G_rub"]=(stat(R4+"ev_rub_domain.tif",p90)+stat(R4+"ev_rub_mkt.tif",p90))/2
F["G_eme"]=(stat(R4+"ev_eme_domain.tif",p90)+stat(R4+"ev_eme_margin.tif",p90))/2
F["S_peg"]=stat(R4+"ev_peg_felsic.tif",p90); F["S_rub"]=stat(R4+"ev_rub_carbonate.tif",p90); F["S_eme"]=stat(R4+"ev_eme_mafic.tif",p90)
F["T"]=stat(R4+"ev_struct_lineament.tif",mean)
F["C"]=stat(R4+"confidence_index.tif",mean)
F["aster_frac"]=stat(R4+"conf_aster_fraction.tif",mean); F["bare_frac"]=stat(R4+"conf_s2_bare_fraction.tif",mean)
F["road_min_km"]=stat(R4+"dist_road_km.tif",mn); F["road_med_km"]=stat(R4+"dist_road_km.tif",med)
F["elev_med_m"]=stat(R3+"dem_copernicus_60m.tif",med); F["elev_p10_m"]=stat(R3+"dem_copernicus_60m.tif",p10)
F["slope_med_deg"]=stat(R3+"slope_deg_60m.tif",med)
F["d_mkt_shyok_km"]=stat(R4+"dist_mkt_shyok_km.tif",mn); F["d_mmt_km"]=stat(R4+"dist_mmt_km.tif",mn)
for k in ["pegmatite","ruby_spinel","emerald"]: F[f"rank_sd_{k}"]=stat(R4+f"pros_{k}_rank_sd.tif",mean)
for k in ["KAR","KOH","LAD","IND","HKP"]: F["dom_"+k]=stat(R4+f"dom_soft_{k}.tif",mean)
iy,ix=np.mgrid[0:nby,0:nbx]
x0=grid.T.c+ix*B*grid.RES; y1=grid.T.f-iy*B*grid.RES
df=pd.DataFrame({"by":iy.ravel(),"bx":ix.ravel(),"aoi_frac":aoif.ravel(),**{k:v.ravel() for k,v in F.items()}})
df["geometry"]=[box(a,b-B*grid.RES,a+B*grid.RES,b) for a,b in zip(x0.ravel(),y1.ravel())]
g=gpd.GeoDataFrame(df,crs=grid.CRS); g=g[g.aoi_frac>=0.2].copy()
aoi=gpd.read_file(P+"stage1/gb_aoi.gpkg",layer="aoi").to_crs(grid.CRS); g["geometry"]=g.intersection(aoi.geometry.iloc[0])
g["block_id"]=[f"B{r:02d}-{c:03d}" for r,c in zip(g.by,g.bx)]
g["area_km2"]=g.area/1e6
# district & domain (largest overlap)
dist=gpd.read_file(P+"stage1/gb_aoi.gpkg",layer="districts_adm2_2019").to_crs(grid.CRS)
dcol=[c for c in dist.columns if c.lower() in ("shapename","district","name")][0]
def major(poly,lay,col):
    s=lay[lay.intersects(poly)]
    return None if s.empty else s.loc[s.intersection(poly).area.idxmax(),col]
g["district"]=[major(p,dist,dcol) for p in g.geometry]
dom=gpd.read_file(P+"stage2/gb_structure.gpkg",layer="lithotectonic_domains").to_crs(grid.CRS)
g["domain"]=[major(p,dom,"prov_name") for p in g.geometry]
pa=gpd.read_file(S5+"gb_constraints.gpkg",layer="protected_areas")
def pa_info(poly):
    s=pa[pa.intersects(poly)]
    if s.empty: return "",0.0,""
    fr=s.intersection(poly).area/poly.area; i=fr.idxmax(); cl=sorted(s.constraint_class)[0]
    return s.loc[i,"name"], round(float(fr.sum()),2), cl[0]
pi=[pa_info(p) for p in g.geometry]; g["protected_area"]=[a for a,_,_ in pi]; g["protected_frac"]=[b for _,b,_ in pi]; g["protected_class"]=[c for _,_,c in pi]
# --- occurrence (O) and literature/district (L) components, per gem
occ=gpd.read_file(P+"stage2/gb_known_occurrences.gpkg",layer="occurrences").to_crs(grid.CRS)
W={"A":1.0,"B":0.9,"C":0.7,"D":0.35}
GEMS=["aquamarine","tourmaline","topaz","morganite","ruby","spinel","emerald"]
cent=g.geometry.centroid
for gem in GEMS:
    o=occ[(occ[gem]==1)&occ.pos_grade.isin(list(W))]
    O=np.zeros(len(g)); L=np.zeros(len(g)); near=[""]*len(g)
    for _,r in o.iterrows():
        d=g.geometry.distance(r.geometry).values/1e3
        f=np.where(d<=0,1.0,np.exp(-d/3.0))*(d<=10)*W[r.pos_grade]
        better=f>O; O=np.where(better,f,O)
        for i in np.where(better&(f>0))[0]: near[i]=f"{r.occ_id} {r.locality} ({r.pos_grade}, {d[i]:.1f} km)"
        L+=(cent.distance(r.geometry).values/1e3<=15)
    g[f"O_{gem}"]=O; g[f"L_{gem}"]=np.minimum(1,L/4); g[f"nearest_occ_{gem}"]=near
GRP={"aquamarine":"peg","tourmaline":"peg","topaz":"peg","morganite":"peg","ruby":"rub","spinel":"rub","emerald":"eme"}
WT=dict(G=0.20,S=0.10,T=0.05,M=0.20,O=0.25,L=0.10,C=0.10)
for gem,k in GRP.items():
    comp=dict(G=g[f"G_{k}"],S=g[f"S_{k}"],T=g["T"],M=g[f"M_{k}"],O=g[f"O_{gem}"],L=g[f"L_{gem}"],C=g["C"])
    g[f"score_{gem}"]=100*sum(WT[c]*comp[c].fillna(0.5 if c=="S" else 0) for c in WT)
    g[f"gf_score_{gem}"]=100*sum(WT[c]*comp[c].fillna(0.5 if c=="S" else 0) for c in "GSTMC")/0.65
# access/feasibility (0-1), NOT part of the target score
ra=np.interp(g.road_min_km.fillna(40),[0,1,5,10,25],[1,1,.7,.4,0]); el=np.interp(g.elev_p10_m.fillna(6000),[0,3500,4500,5500],[1,1,.5,0])
g["access_score"]=(100*(0.6*ra+0.4*el)).round(1)
g.to_file(S5+"gb_blocks_scored.gpkg",layer="blocks_4p8km",driver="GPKG")
json.dump(dict(block_km=BS,weights=WT,grade_weights=W,O_decay="exp(-d/3 km), 0 beyond 10 km, 1 if inside block; max over occurrences of that gem",
  L="count of same-gem occurrences (grade A-D) within 15 km of block centroid / 4, capped at 1",
  G={"peg":"mean(p90 ev_peg_domain_20km, p90 ev_peg_suture)","rub":"mean(p90 ev_rub_domain, p90 ev_rub_mkt)","eme":"mean(p90 ev_eme_domain, p90 ev_eme_margin)"},
  S={"peg":"p90 ev_peg_felsic (ASTER Al-OH + TIR quartz; 0.5 = no ASTER)","rub":"p90 ev_rub_carbonate","eme":"p90 ev_eme_mafic"},
  T="mean lineament-density evidence",M="p90 of model percentile/100 (Stage 4: pegmatite v20, ruby_spinel, emerald)",C="mean confidence_index",
  greenfield_score="(0.20G+0.10S+0.05T+0.20M+0.10C)/0.65, i.e. without occurrence and literature terms",
  access_score="0.6*road term (min road distance in block: <=1 km 1, 5 km .7, 10 km .4, 25 km 0) + 0.4*elevation term (p10 elevation: <=3500 m 1, 4500 .5, 5500 0); NOT part of the target score"),
  open(S5+"scoring_scheme.json","w"),indent=1)
print(len(g),"blocks; area",round(g.area_km2.sum()))
print(g[[f"score_{x}" for x in GEMS]].describe().round(1).to_string())
