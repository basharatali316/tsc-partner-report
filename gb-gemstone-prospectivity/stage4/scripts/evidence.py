"""Stage 4 evidence layers on the 60 m grid. Every membership function is documented in EVIDENCE below (also written to evidence_spec.json)."""
import numpy as np, geopandas as gpd, rasterio, json
from rasterio.features import rasterize
from scipy import ndimage
from scipy.signal import fftconvolve
import grid
S3="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage3/rasters/"
S2D="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage2/gb_structure.gpkg"
OUT="/home/user/tsc-partner-report/gb-gemstone-prospectivity/stage4/rasters/"
m=grid.aoimask()
def rd(f): 
    with rasterio.open(S3+f) as s: return s.read(1).astype("float32")
def wr(name,a,desc):
    with rasterio.open(OUT+name,"w",**grid.profile()) as d: d.write(np.where(m,a,np.nan).astype("float32"),1); d.set_band_description(1,desc)
def smooth(a,r_m):   # NaN-aware disk mean
    r=int(r_m/grid.RES); yy,xx=np.mgrid[-r:r+1,-r:r+1]; k=(xx**2+yy**2<=r*r).astype("float32")
    ok=np.isfinite(a); s=fftconvolve(np.where(ok,a,0),k,mode="same"); n=fftconvolve(ok.astype("float32"),k,mode="same")
    return np.where(n>0.1*k.sum(),s/np.maximum(n,1e-6),np.nan)
def sig(x,mid,width): return 1/(1+np.exp(-(x-mid)/width))
# --- domains ---
dom=gpd.read_file(S2D,layer="lithotectonic_domains").to_crs(grid.CRS)
code={"Karakoram Province":1,"Songpan-Ganzi Hoh-Xil Terrane":1,"Kohistan Arc":2,"Ladakh Arc":3,"Himalayan Orogenic Belt":4,"South Pamir":5}
D=rasterize([(g,code[n]) for g,n in zip(dom.geometry,dom.prov_name)],out_shape=(grid.H,grid.W),transform=grid.T,dtype="uint8")
# smooth domain favourability across boundaries (suture uncertainty up to 20 km): soft membership = disk mean (10 km) of one-hot
onehot={k:smooth((D==v).astype("float32"),10000) for k,v in [("KAR",1),("KOH",2),("LAD",3),("IND",4),("HKP",5)]}
for k,a in onehot.items(): wr(f"dom_soft_{k}.tif",a,f"soft membership of domain {k} (10 km disk mean of one-hot; suture uncertainty)")
# --- distances to sutures ---
su=gpd.read_file(S2D,layer="sutures_derived").to_crs(grid.CRS)
def dist_to(geoms):
    r=rasterize([(g,1) for g in geoms],out_shape=(grid.H,grid.W),transform=grid.T,dtype="uint8",all_touched=True)
    return ndimage.distance_transform_edt(r==0)*grid.RES/1000.
mkt=su[su.structure.str.contains("MKT|Shyok")].geometry
mmt=su[su.structure.str.contains("MMT")].geometry
d_mkt=dist_to(mkt); d_mmt=dist_to(mmt); d_any=np.minimum(d_mkt,d_mmt)
wr("dist_mkt_shyok_km.tif",d_mkt,"distance to derived MKT/Shyok suture (km)"); wr("dist_mmt_km.tif",d_mmt,"distance to derived MMT incl. NPHM margins (km)")
# --- fuzzy evidence ---
E={}
# Pegmatite: domain favourability (NPHM/Indian 0.9, Karakoram KMC 0.8, Ladakh 0.35 [contested], HK-Pamir 0.3, Kohistan 0.2 [GSP: absent])
E["peg_domain"]=0.9*onehot["IND"]+0.8*onehot["KAR"]+0.35*onehot["LAD"]+0.3*onehot["HKP"]+0.2*onehot["KOH"]
# proximity to sutures / NPHM margins: 1 near, 0.5 at 20 km, ->0.1 at ~45 km (wide because suture error up to 20 km)
E["peg_suture"]=0.1+0.9*(1-sig(d_any,20,6))
# muscovite/quartz-rich felsic host: ASTER Al-OH z and TIR quartz z (2 km mean); 0.5 where no ASTER (neutral, flagged in confidence)
al=smooth(rd("aster_alohRBD6_z.tif"),2000); qz=smooth(rd("aster_quartzTIR_QI_z.tif"),2000)
f=0.5*sig(al,0.5,0.5)+0.5*sig(qz,0.5,0.5); E["peg_felsic"]=np.where(np.isfinite(f),f,0.5)
# structural: lineament density (weak; documented low weight)
ld=rd("lineament_density_km_per_km2.tif"); E["struct_lineament"]=np.clip(ld/1.2,0,1)
# Ruby/spinel: domain (Karakoram/KMC 1.0; Indian 0.15 [Astore report]; Ladakh 0.2 [Rondu report, unverified]; others 0.05)
E["rub_domain"]=1.0*onehot["KAR"]+0.15*onehot["IND"]+0.2*onehot["LAD"]+0.05*(onehot["KOH"]+onehot["HKP"])
# MKT proximity, Karakoram side favoured: near MKT (any side, error 2-20 km) -> high; decays by 30 km
E["rub_mkt"]=0.05+0.95*(1-sig(d_mkt,15,5))*(0.4+0.6*np.clip(onehot["KAR"]+0.5,0,1))
# carbonate/marble: ASTER CLI + Mg-OH/CO3 + TIR carbonate (2 km mean, upper part); fallback S2 B11/B12 z (weaker) where no ASTER
cli=smooth(rd("aster_calciteCLI_zq3.tif"),2000); mg=smooth(rd("aster_mgohRBD8_zq3.tif"),2000); ci=smooth(rd("aster_carbTIR_CI_z.tif"),2000)
ast=np.nanmean(np.stack([sig(cli,0.5,0.5),sig(mg,0.5,0.5),sig(ci,0.5,0.5)]),0)
s2c=smooth(rd("s2_ohco3_zq3.tif"),2000); s2f=0.3+0.4*sig(s2c,0.5,0.5)     # compressed range: S2 cannot separate carbonate from Mg-OH/Al-OH
E["rub_carbonate"]=np.where(np.isfinite(ast),ast,np.where(np.isfinite(s2f),s2f,0.5))
# experimental: ASTER TIR mafic (AUC 0.94, n=6 clustered) - used only in sensitivity variant
mi=smooth(rd("aster_maficTIR_MI_z.tif"),2000); E["rub_tirmafic_exp"]=np.where(np.isfinite(mi),sig(mi,0.5,0.5),0.5)
# Emerald (Khaltaro type): mafic host x felsic/pegmatite proximity; NPHM margin proximity; domain
fer=smooth(rd("s2_ferrous_z.tif"),1000); mafic=np.nanmean(np.stack([sig(fer,0.5,0.5),np.where(np.isfinite(mi),sig(mi,0.5,0.5),np.nan)]),0)
mafic=np.where(np.isfinite(mafic),mafic,0.5); E["eme_mafic"]=mafic
E["eme_domain"]=1.0*onehot["IND"]+0.5*onehot["KOH"]+0.35*(onehot["KAR"]+onehot["LAD"])+0.1*onehot["HKP"]
E["eme_margin"]=0.05+0.95*(1-sig(d_mmt,10,4))
for k,a in E.items(): wr(f"ev_{k}.tif",a,k)
# masks / confidence components
valid=rasterio.open(S3+"s2_valid_mask_60m.tif").read(1)>0
lab=rasterio.open(S3+"s2_spectral_units_k12.tif").read(1); valid&=lab!=4      # unit 4 = residual snow/ice
s2frac=smooth(valid.astype("float32"),1000); astcov=np.isfinite(rd("aster_alohRBD6_z.tif")).astype("float32"); astfrac=smooth(astcov,2000)
bound_amb=1-np.max(np.stack(list(onehot.values())),0)       # 0 inside a domain, ~0.5 on a boundary
wr("conf_s2_bare_fraction.tif",s2frac,"fraction of valid bare-rock S2 pixels within 1 km"); wr("conf_aster_fraction.tif",astfrac,"ASTER coverage fraction within 2 km"); wr("conf_domain_ambiguity.tif",bound_amb,"domain ambiguity (0 certain - 0.5+ boundary)")
json.dump({"note":"see STAGE4 report section 3 for the membership functions and rationale","layers":list(E)},open(OUT+"../evidence_layers.json","w"),indent=1)
print("done",{k:(float(np.nanmin(a[m])),float(np.nanmax(a[m]))) for k,a in E.items()})
