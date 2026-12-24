"""Ranchi Urban Thermal Landscape, 2013–2025. Reproduce from existing GEE data."""
from pathlib import Path
import argparse, csv, json, warnings
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap, Normalize, BoundaryNorm, TwoSlopeNorm
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from pyproj import Transformer
try:
    import rasterio
except ImportError:
    rasterio=None
    from osgeo import gdal
    gdal.UseExceptions()

YEARS=list(range(2013,2026)); PAIRED=[y for y in YEARS if y not in (2013,2015,2021)]
SEASONS=["Pre","Post"]; MO={"Pre":("04","05"),"Post":("10","11")}
BATCHES=["2013_2016","2017_2019","2020_2022","2023_2025"]; NODATA=-9999.
NAVY="#172a3b"; MUTED="#52616b"; MISSING="#9ca3a8"; PRE="#c3532f"; POST="#327ba2"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"text.color":NAVY,
    "axes.labelcolor":MUTED,"axes.edgecolor":"#cad1d4","xtick.color":MUTED,"ytick.color":MUTED,
    "figure.facecolor":"white","savefig.facecolor":"white"})
THERMAL=LinearSegmentedColormap.from_list("surface_temperature",[(0,"#31598d"),(.19,"#5fa5c4"),(.34,"#c0e1d6"),(.49,"#f8e6a0"),(.66,"#ed9d4f"),(.83,"#cf4d31"),(1,"#8f1e28")])
THERMAL.set_bad((0,0,0,0))
TEMP={"Pre":Normalize(30,55),"Post":Normalize(20,40)}
DELTA=Normalize(0,30)
SIGNED=plt.get_cmap("RdBu_r")
LAND={10:("Tree cover","#39765a"),20:("Shrubland","#c5a761"),30:("Grassland","#a5c97d"),40:("Cropland","#ecd08b"),50:("Built-up","#c66c5d"),60:("Bare / sparse land","#b3aca3"),70:("Snow / ice","#e5eef5"),80:("Permanent water","#357eb8"),90:("Herbaceous wetland","#78c2b8"),95:("Mangroves","#386f6b"),100:("Moss / lichen","#afaf7d")}

def read_tif(p):
    if rasterio:
        with rasterio.open(p) as ds:
            a=ds.read().astype('float32');a[a==ds.nodata]=np.nan
            return a,list(ds.descriptions),ds.transform.to_gdal(),ds.crs.to_wkt(),ds.crs.to_epsg()
    from osgeo import osr
    ds=gdal.Open(str(p));a=ds.ReadAsArray().astype('float32')
    if a.ndim==2:a=a[None]
    n=[]
    for i in range(ds.RasterCount):
        b=ds.GetRasterBand(i+1);n.append(b.GetDescription());a[i][a[i]==b.GetNoDataValue()]=np.nan
    wkt=ds.GetProjection();s=osr.SpatialReference(wkt=wkt);s.AutoIdentifyEPSG()
    return a,n,ds.GetGeoTransform(),wkt,int(s.GetAuthorityCode(None))

def save_tif(p,bands,gt,wkt):
    a=np.stack(list(bands.values())).astype('float32');a[~np.isfinite(a)]=NODATA
    if rasterio:
        from rasterio.transform import Affine
        with rasterio.open(p,"w",driver="GTiff",width=a.shape[2],height=a.shape[1],count=len(a),dtype="float32",
           crs=wkt,transform=Affine.from_gdal(*gt),nodata=NODATA,compress="deflate",predictor=3,tiled=True) as d:
            d.write(a)
            for i,n in enumerate(bands,1):d.set_band_description(i,n)
    else:
        d=gdal.GetDriverByName("GTiff").Create(str(p),a.shape[2],a.shape[1],len(a),gdal.GDT_Float32,
              ["COMPRESS=DEFLATE","PREDICTOR=3","TILED=YES","INTERLEAVE=BAND"])
        d.SetGeoTransform(gt);d.SetProjection(wkt)
        for i,(n,b) in enumerate(zip(bands,a),1):
            bd=d.GetRasterBand(i);bd.SetDescription(n);bd.SetNoDataValue(NODATA);bd.WriteArray(b)
        d.FlushCache();d=None

def read_rows(p):
    with open(p,newline="",encoding="utf-8-sig") as f:return list(csv.DictReader(f))
def write_rows(p,rows):
    with open(p,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
def med(a):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning);return np.nanmedian(a,axis=0)
def pct(valid,area):return float(100*(valid&area).sum()/area.sum())
def stat(a,mask):
    v=a[mask&np.isfinite(a)]
    return (float(v.mean()),float(np.median(v))) if len(v) else (np.nan,np.nan)


def rings(geom):
    t=geom["type"]
    if t=="Polygon":return geom["coordinates"]
    if t=="MultiPolygon":return [r for p in geom["coordinates"] for r in p]
    if t=="GeometryCollection":return [r for g in geom["geometries"] for r in rings(g)]
    return []
def true_city(g):
    if g["type"]!="GeometryCollection":return g
    ps=[p for p in g["geometries"] if p["type"]=="Polygon"]
    try:
        from shapely.geometry import shape,mapping
        from shapely.ops import unary_union
        return mapping(unary_union([shape(p) for p in ps]))
    except ImportError:
        from osgeo import ogr
        m=ogr.Geometry(ogr.wkbMultiPolygon)
        for p in ps:m.AddGeometry(ogr.CreateGeometryFromJson(json.dumps(p)))
        return json.loads(m.UnionCascaded().ExportToJson())

class Maps:
    def __init__(self,data):
        _,_,self.study,self.city,self.wc,self.refs,gt,_,boundary=data
        self.tr=Transformer.from_crs(4326,32645,always_xy=True);self.inv=Transformer.from_crs(32645,4326,always_xy=True)
        self.lines=defaultdict(list)
        for f in boundary["features"]:
            k=f["properties"]["zone"];g=f["geometry"]
            if k=="municipality":g=true_city(g)
            for r in rings(g):
                a=np.array(r);x,y=self.tr.transform(a[:,0],a[:,1]);self.lines[k].append(np.column_stack([np.asarray(x)/1000,np.asarray(y)/1000]))
        ny,nx=self.city.shape;self.extent=(gt[0]/1000,(gt[0]+gt[1]*nx)/1000,(gt[3]+gt[5]*ny)/1000,gt[3]/1000)
        q=np.concatenate(self.lines["municipality"]);self.city_ext=(q[:,0].min()-1.65,q[:,0].max()+1.65,q[:,1].min()-1.45,q[:,1].max()+1.45)
        self.study_ext=self.extent
        self.grids={k:self.grid(ex) for k,ex in [("city",self.city_ext),("study",self.study_ext)]}
    def grid(self,ex):
        xmin,xmax,ymin,ymax=ex
        lo,la=self.inv.transform(np.array([xmin,xmin,xmax,xmax])*1000,np.array([ymin,ymax,ymin,ymax])*1000)
        step=.05 if ex==self.city_ext else .1
        lon=np.arange(np.ceil(min(lo)/step)*step,np.floor(max(lo)/step)*step+.001,step)
        lat=np.arange(np.ceil(min(la)/step)*step,np.floor(max(la)/step)*step+.001,step)
        xs=np.linspace(min(lo)-.07,max(lo)+.07,200);ys=np.linspace(min(la)-.07,max(la)+.07,200)
        seg=[];xt=[];xl=[];yt=[];yl=[]
        for l in lon:
            x,y=self.tr.transform(np.full_like(ys,l),ys);x=np.array(x)/1000;y=np.array(y)/1000
            seg.append(np.c_[x,y]);p=np.interp(ymin,y,x)
            if xmin+.08<p<xmax-.08:xt.append(p);xl.append(f"{l:.2f}°E")
        for l in lat:
            x,y=self.tr.transform(xs,np.full_like(xs,l));x=np.array(x)/1000;y=np.array(y)/1000
            seg.append(np.c_[x,y]);p=np.interp(xmin,x,y)
            if ymin+.08<p<ymax-.08:yt.append(p);yl.append(f"{l:.2f}°N")
        return seg,xt,xl,yt,yl
    def line(self,ax,k,color,width,alpha=1,ls="solid",z=5):
        ax.add_collection(LineCollection(self.lines[k],colors=color,linewidths=width,alpha=alpha,linestyles=ls,zorder=z))
    def draw(self,ax,a,cmap,norm,domain="city",ward=True,ring=False,scale=True,base=True):
        ex=self.city_ext if domain=="city" else self.study_ext
        mask=self.city if domain=="city" else self.study
        ax.set_facecolor("#f8f9f8");ax.set_xlim(ex[:2]);ax.set_ylim(ex[2:]);ax.set_aspect("equal")
        seg,xt,xl,yt,yl=self.grids[domain]
        ax.add_collection(LineCollection(seg,colors="#d7dddf",linestyles=":",linewidths=.55,zorder=1))
        if base:ax.imshow(np.where(mask,1,np.nan),extent=self.extent,origin="upper",cmap=ListedColormap([MISSING]),
             vmin=0,vmax=1,interpolation="nearest",zorder=2)
        im=ax.imshow(a,extent=self.extent,origin="upper",cmap=cmap,norm=norm,interpolation="nearest",zorder=3)
        if domain=="study":self.line(ax,"study_area","#6d7b87",.8)
        if ring:self.line(ax,"rural_ring","#536671",.7,ls="dashed")
        if ward:self.line(ax,"ward","#384753",.40,alpha=.67,z=4)
        self.line(ax,"municipality","#162b3b",.98)
        ax.set_xticks(xt,xl);ax.set_yticks(yt,yl)
        ax.tick_params(labelsize=8,length=3,color="#aab5bc",pad=3)
        if scale:self.adorn(ax,domain)
        return im
    def adorn(self,ax,domain):
        x0,x1=ax.get_xlim();y0,y1=ax.get_ylim();dist=3 if domain=="city" else 5
        sx=x0+.05*(x1-x0);sy=y0+.045*(y1-y0);dh=.006*(y1-y0)
        for i in range(dist):
            ax.add_patch(Rectangle((sx+i,sy),1,dh,fc=NAVY if i%2==0 else "white",ec=NAVY,lw=.5,zorder=9))
        ax.text(sx,sy-.01*(y1-y0),"0",ha="center",va="top",fontsize=7.5,zorder=9)
        ax.text(sx+dist,sy-.01*(y1-y0),f"{dist} km",ha="center",va="top",fontsize=7.5,zorder=9)
        x=x1-.065*(x1-x0);y=y1-.15*(y1-y0);lo,la=self.inv.transform(x*1000,y*1000)
        xx,yy=self.tr.transform(lo,la+.023*((y1-y0)/25))
        tip=(xx/1000,yy/1000)
        ax.annotate("",xy=tip,xytext=(x,y),arrowprops=dict(arrowstyle="-|>",lw=1.15,color=NAVY),zorder=10)
        ax.text(tip[0],tip[1]+.23,"N",ha="center",va="bottom",fontsize=9,weight="bold",zorder=10)

def heading(fig,title,subtitle):
    fig.text(.055,.961,title,fontsize=24,weight="bold",ha="left",va="top")
    fig.text(.055,.907,subtitle,fontsize=12,ha="left",va="top",color=MUTED)
    fig.add_artist(Line2D([.055,.945],[.867,.867],transform=fig.transFigure,color="#dfe3e5",lw=1))
def panel_title(fig,left,width,title,subtitle=None):
    fig.text(left+width/2,.835,title,ha="center",fontsize=14,weight="bold")
    if subtitle:fig.text(left+width/2,.804,subtitle,ha="center",fontsize=9.8,color=MUTED)
def colorbar(fig,im,left,bottom,width,label,ticks,extend="neither"):
    cax=fig.add_axes([left,bottom,width,.016])
    cb=fig.colorbar(im,cax=cax,orientation="horizontal",ticks=ticks,extend=extend)
    cb.outline.set_visible(False);cb.ax.tick_params(length=3,labelsize=8.7,pad=2);cb.set_label(label,fontsize=9,labelpad=2)
    return cb
def common_legend(fig,bottom=.090,handles=None,ncol=3):
    if handles is None:handles=[Line2D([0],[0],color=NAVY,lw=1.2,label="Municipal boundary"),
            Line2D([0],[0],color="#71808a",lw=.6,label="Ward boundary"),
            Patch(fc=MISSING,ec="none",label="Insufficient valid observations")]
    fig.legend(handles=handles,loc="center",bbox_to_anchor=(.5,bottom),ncol=ncol,frameon=False,fontsize=9,handlelength=1.8,columnspacing=2)
def footer(fig,line1,line2):
    fig.add_artist(Line2D([.055,.945],[.063,.063],transform=fig.transFigure,color="#dfe3e5",lw=1))
    fig.text(.055,.04,line1,fontsize=8.5,color=MUTED)
    fig.text(.055,.021,line2,fontsize=8.2,color=MUTED)
def save(fig,path):
    fig.savefig(path,dpi=300,facecolor="white");plt.close(fig)

def context_figure(mp,out):
    fig=plt.figure(figsize=(13.0,9.0));heading(fig,"Study area and surface land cover","Ranchi, Jharkhand  |  Municipal wards and fixed urban–rural reference areas")
    left=.07;right=.52;w=.41
    panel_title(fig,left,w,"Study domain and SUHI references","10 km study buffer · 2–10 km rural candidate ring")
    panel_title(fig,right,w,"Municipal land cover","WorldCover 2021 · dominant class per 100 m cell")
    ax=fig.add_axes([left,.22,w,.56])
    z=np.full(mp.city.shape,np.nan);z[mp.study]=0;z[mp.refs["mixed_rural"]]=1;z[mp.refs["urban"]]=2
    im=mp.draw(ax,z,ListedColormap(["#e5e8e7","#8eae8f","#bb6348"]),BoundaryNorm([-.5,.5,1.5,2.5],3),"study",ward=False,ring=True,base=False)
    ax=fig.add_axes([right,.22,w,.56])
    classes=sorted(int(c) for c in np.unique(mp.wc[mp.city]) if np.isfinite(c))
    a=np.full(mp.city.shape,np.nan)
    for i,c in enumerate(classes):a[mp.city&(mp.wc==c)]=i
    mp.draw(ax,a,ListedColormap([LAND[c][1] for c in classes]),BoundaryNorm(np.arange(len(classes)+1)-.5,len(classes)),base=False)
    fig.legend(handles=[Patch(fc="#bb6348",label="Urban built-up reference"),Patch(fc="#8eae8f",label="Mixed terrestrial rural reference"),Patch(fc="#e5e8e7",label="Other study surfaces"),
        Line2D([0],[0],color="#536671",ls="--",lw=.8,label="Rural candidate ring")],loc="upper center",bbox_to_anchor=(.275,.178),ncol=2,frameon=False,fontsize=8.5)
    fig.legend(handles=[Patch(fc=LAND[c][1],label=LAND[c][0]) for c in classes],loc="upper center",bbox_to_anchor=(.725,.178),ncol=3,frameon=False,fontsize=8.5)
    footer(fig,"Data: ESA WorldCover 2021; supplied municipal and ward boundaries. The reference masks are fixed, terrestrial and terrain-screened.",
        "Source grid UTM 45N, 100 m; map graticules WGS 84 degrees. Land-cover classes describe 2021, not changes in land-cover over time.")
    save(fig,out/"figures/01_Study_Area_and_Land_Cover.png")

def annual_sheet(mp,out,y,annual,summary,delta,dr):
    fig=plt.figure(figsize=(17.5,9.7));heading(fig,"Urban thermal landscape  |  "+str(y),"Ranchi, Jharkhand  ·  Pre-monsoon (April–May), post-monsoon (October–November), and matched-cell seasonal difference")
    configs=[(.060,.27,"Pre"),(.367,.27,"Post"),(.674,.27,"Delta")]
    for left,w,s in configs:
        if s!="Delta":
            r=summary[y,s];panel_title(fig,left,w,s+"-monsoon",f"{r['n_dates']} qualifying dates  ·  {r['municipal_coverage_pct']:.1f}% mapped")
            img=annual[y,s];norm=TEMP[s];cmap=THERMAL;label="LST (°C)";ticks=np.arange(30,56,5) if s=="Pre" else np.arange(20,41,5);extend="both"
            txt=f"Mean {r['mean_LST_C']:.1f} °C"
        else:
            panel_title(fig,left,w,"Seasonal difference",f"Common support: {dr['common_coverage_pct']:.1f}%")
            img=delta;norm=DELTA;cmap="YlOrRd";label="Pre − post LST (°C)";ticks=np.arange(0,31,5);extend="neither"
            txt=f"Mean difference +{dr['mean_pre_minus_post_C']:.1f} °C"
        ax=fig.add_axes([left,.225,w,.555]);im=mp.draw(ax,img,cmap,norm)
        fig.text(left+w/2,.177,txt,ha="center",weight="bold",fontsize=10.5)
        colorbar(fig,im,left+.025,.145,w-.05,label,ticks,extend)
    common_legend(fig,bottom=.086)
    footer(fig,"Landsat 8/9 C2 L2  |  100 m grid  |  Per-cell median of ≥2 valid dates. All surface classes, including water, retained when valid.",
          "Separate absolute LST scales are fixed within each season across years; compare actual °C values, not colours between seasons. Difference uses cells valid in both seasons.")
    save(fig,out/f"figures/annual_LST/Ranchi_LST_{y}.png")

def suhi_sheet(mp,out,y,suhi,summary,intensity,lim):
    fig=plt.figure(figsize=(12.5,9.2));heading(fig,"Rural-relative surface temperature  |  "+str(y),"Ranchi, Jharkhand  ·  Municipal surface temperatures relative to the same-date terrestrial mixed-rural mean")
    norm=TwoSlopeNorm(vmin=-lim,vcenter=0,vmax=lim)
    for i,s in enumerate(SEASONS):
        left=.10+i*.43;w=.36;r=summary[y,s]
        panel_title(fig,left,w,s+"-monsoon",f"{r['n_dates']} qualifying dates  ·  {r['municipal_coverage_pct']:.1f}% mapped")
        ax=fig.add_axes([left,.225,w,.55]);im=mp.draw(ax,suhi[y,s],SIGNED,norm)
        fig.text(left+w/2,.178,f"Built-up SUHI: {intensity[y,s]:+.2f} °C",ha="center",weight="bold",fontsize=11)
    colorbar(fig,im,.32,.145,.36,"Municipal temperature departure from terrestrial rural mean (°C)",np.linspace(-lim,lim,5),"both")
    common_legend(fig,bottom=.085)
    footer(fig,"Mapped departure = median of (daily municipal cell LST − same-date screened mixed-rural mean). Water is included in the map when valid.",
          "The built-up SUHI annotation uses the original terrestrial urban and rural zonal means; it is not an average of the complete-surface map.")
    save(fig,out/f"figures/annual_SUHI/Ranchi_Rural_Relative_Temperature_{y}.png")


def period_sheet(mp,out,period,prows):
    fig=plt.figure(figsize=(12.5,9.2));heading(fig,"Early-to-recent surface temperature contrast","Ranchi, Jharkhand  ·  2023–2025 minus 2017–2019  |  Median of three annual seasonal composites in each period")
    norm=TwoSlopeNorm(vmin=-5,vcenter=0,vmax=5)
    for i,s in enumerate(SEASONS):
        r=prows[i];left=.10+i*.43;w=.36
        panel_title(fig,left,w,s+"-monsoon",f"Common six-year support: {r['common_coverage_pct']:.1f}%")
        ax=fig.add_axes([left,.225,w,.55]);im=mp.draw(ax,period[s],SIGNED,norm)
        fig.text(left+w/2,.178,f"Median cell change {r['median_change_C']:+.2f} °C",ha="center",weight="bold",fontsize=11)
    colorbar(fig,im,.32,.145,.36,"Recent − early LST (°C)",[-5,-2.5,0,2.5,5],"both")
    common_legend(fig,bottom=.085)
    footer(fig,"Cells must have all three supported seasonal-year composites in each period; each composite requires ≥2 valid acquisitions.",
        "Descriptive sampled-period contrast, not a trend estimate. Different available within-year dates may influence local changes.")
    save(fig,out/"figures/05_Early_Recent_Thermal_Change.png")



ZONES=["municipal","urban","cropland","tree_cover","mixed_rural"]
REFS=ZONES[2:]
INPUT_COUNTS=(20,16,17,22)
def load(root):
    root=Path(root);dates={};context=None
    for batch,expected in zip(BATCHES,INPUT_COUNTS):
        a,n,g,w,epsg=read_tif(root/f"Ranchi_UTL_{batch}.tif")
        assert epsg==32645 and a.shape[1:]==(403,355) and len(n)==expected+3
        assert n[:3]==["study_mask","municipal_mask","worldcover_2021"]
        if context is None: context=a[:3].copy();gt=g;wkt=w
        else: assert np.array_equal(context,a[:3],equal_nan=True) and gt==g
        for name,b in zip(n[3:],a[3:]):
            assert name.startswith("LST_") and name[4:] not in dates
            dates[name[4:]]=b
    study=context[0]==1;city=context[1]==1;wc=context[2]
    assert city.sum()==17483 and study.sum()==108415 and np.all(~city|study)
    ref,n,g,w,epsg=read_tif(root/"Ranchi_P1_Reference_Zones.tif")
    assert g==gt and epsg==32645 and ref.shape[1:]==city.shape
    refs={name:ref[i]==1 for i,name in enumerate(n) if name in ZONES}
    assert all(z in refs for z in ZONES) and np.all(~refs["municipal"]|city)
    audit=read_rows(root/"Ranchi_UTL_Coverage_Audit_2013_2016.csv")
    early_rows=[r for r in audit if r["record_type"]=="date"]
    audit_years={int(r["year"]):r for r in audit if r["record_type"]=="year"}
    candidates=early_rows[:]
    new_rows=[]
    for batch in BATCHES[1:]:
        rebuilt=root/f"Ranchi_UTL_Coverage_Audit_{batch}.csv"
        if rebuilt.exists():
            audit=read_rows(rebuilt)
            dr=[r for r in audit if r["record_type"]=="date"]
            new_rows+=dr; candidates+=dr
            audit_years.update({int(r["year"]):r for r in audit if r["record_type"]=="year"})
        else:
            candidates+=read_rows(root/f"Ranchi_P1_Production_{batch}.csv")
    clean=[]
    for r in candidates:
        fields=["date","year","month","season","scenes","sensors","product_ids","p1_pass","p1_joint_pass"]
        x={k:r[k] for k in fields}
        for k in ("year","month","scenes","p1_pass","p1_joint_pass"):x[k]=int(float(x[k]))
        for z in ZONES:
            for k in [z,z+"_LST",z+"_joint_coverage",z+"_joint_LST",z+"_joint_NDVI",z+"_joint_NDMI"]:
                x[k]=float(r[k]);x[k]=np.nan if x[k]==-9999 else x[k]
        x["min_coverage"]=min(x[z] for z in ZONES[1:])
        x["min_joint_coverage"]=min(x[z+"_joint_coverage"] for z in ZONES[1:])
        assert x["p1_pass"]==int(x["min_coverage"]>=.60)
        assert x["p1_joint_pass"]==int(x["p1_pass"] and x["min_joint_coverage"]>=.60)
        clean.append(x)
    clean.sort(key=lambda r:r["date"])
    qualified={r["date"].replace("-",""):r for r in clean if r["p1_pass"]}
    assert len(clean)==244 and len({r["date"] for r in clean})==244
    assert len(qualified)==75 and set(qualified)==set(dates)
    assert all(r["scenes"]==1 and r["p1_joint_pass"]==1 for r in qualified.values())
    for r in early_rows+new_rows:
        if int(float(r["p1_pass"])):
            d=r["date"].replace("-","")
            cv=pct(np.isfinite(dates[d]),city)/100
            assert abs(cv-float(r["full_municipal_date_coverage"]))<1e-8
    boundary=json.loads((root/"Ranchi_P1_Map_Boundaries.geojson").read_text())
    return (dates,qualified,study,city,wc,refs,gt,wkt,boundary),clean,audit_years

def calculate(data,candidates,audit_years,out):
    dates,rows,study,city,wc,refs,gt,wkt,boundary=data
    annual={};support={};departures={};snap={};snapdep={};display={};displaydep={}
    summary=[];intens=[];delta={};drows=[];coverage=[];assoc=[];water=city&(wc==80)
    for d,r in rows.items():
        a=dict(date=r["date"],year=r["year"],season=r["season"],sensors=r["sensors"],product_ids=r["product_ids"],
            min_reference_coverage_pct=100*r["min_coverage"],municipal_full_coverage_pct=pct(np.isfinite(dates[d]),city),
            urban_LST_C=r["urban_LST"],mixed_rural_LST_C=r["mixed_rural_LST"])
        for z in REFS:a["SUHI_"+z+"_C"]=r["urban_LST"]-r[z+"_LST"]
        a["joint_SUHI_C"]=r["urban_joint_LST"]-r["mixed_rural_joint_LST"]
        for band in ["NDVI","NDMI"]:
            a["delta_"+band+"_rural_minus_urban"]=r["mixed_rural_joint_"+band]-r["urban_joint_"+band]
        assoc.append(a)
    for y in YEARS:
        an=[r for r in candidates if r["year"]==y];c=dict(year=y,candidate_dates=len(an))
        for s in SEASONS:
            keys=sorted(d for d in dates if int(d[:4])==y and d[4:6] in MO[s])
            assert len(keys)>=1
            stack=np.stack([dates[d] for d in keys]);n=np.isfinite(stack).sum(axis=0)
            v=(n>=2)&city;lst=np.where(v,med(stack),np.nan)
            rural=np.array([rows[d]["mixed_rural_LST"] for d in keys],dtype="float32")[:,None,None]
            dep=np.where(v,med(stack-rural),np.nan)
            annual[y,s]=lst;support[y,s]=np.where(city,n,np.nan).astype("float32");departures[y,s]=dep
            eligible=len(keys)>=2
            if not eligible:
                assert len(keys)==1
                snap[y,s]=np.where(city,stack[0],np.nan)
                snapdep[y,s]=np.where(city,stack[0]-rural[0],np.nan)
            display[y,s]=lst if eligible else snap[y,s]
            displaydep[y,s]=dep if eligible else snapdep[y,s]
            mapvalid=np.isfinite(display[y,s]);st=stat(lst,city);ds=stat(display[y,s],city)
            summary.append(dict(year=y,season=s,n_dates=len(keys),dates=";".join(keys),eligible_season=int(eligible),
                map_type="seasonal_composite" if eligible else "single_date_snapshot",mapped_cells=int(v.sum()),
                mapped_area_km2=float(v.sum()*.01),municipal_coverage_pct=pct(v,city),mean_LST_C=st[0],median_LST_C=st[1],
                display_coverage_pct=pct(mapvalid,city),display_mean_LST_C=ds[0],display_median_LST_C=ds[1],
                water_dominant_cells=int(water.sum()),water_dominant_mapped_cells=int((v&water).sum()),
                water_dominant_coverage_pct=pct(v,water),water_dominant_median_LST_C=stat(lst,water)[1]))
            ri=dict(year=y,season=s,n_dates=len(keys),eligible_season=int(eligible),paired_year=int(y in PAIRED))
            for z in REFS:
                x=np.array([rows[d]["urban_LST"]-rows[d][z+"_LST"] for d in keys])
                ri["urban_built_minus_"+z+"_SUHI_C"]=float(np.median(x)) if eligible else np.nan
                ri["display_urban_minus_"+z+"_C"]=float(np.median(x))
                ri["daily_min_"+z+"_C"]=float(np.min(x));ri["daily_max_"+z+"_C"]=float(np.max(x))
            for b in ["NDVI","NDMI"]:
                ri["delta_"+b+"_rural_minus_urban"]=float(np.median([rows[d]["mixed_rural_joint_"+b]-rows[d]["urban_joint_"+b] for d in keys]))
            intens.append(ri)
            tag=s.lower()
            c[tag+"_candidate_dates"]=sum(r["season"]==s for r in an)
            c[tag+"_qualifying_dates"]=len(keys);c[tag+"_repeat_coverage_pct"]=pct(v,city)
        common=np.isfinite(annual[y,"Pre"])&np.isfinite(annual[y,"Post"])&city
        c["paired_year"]=int(y in PAIRED);c["paired_repeat_coverage_pct"]=pct(common,city)
        coverage.append(c)
        if y in audit_years:
            r=audit_years[y]
            for s in SEASONS:
                assert abs(c[s.lower()+"_repeat_coverage_pct"]/100-float(r[s.lower()+"_repeat_fraction"]))<1e-8
            assert abs(c["paired_repeat_coverage_pct"]/100-float(r["paired_repeat_fraction"]))<1e-8
        if y in PAIRED:
            z=annual[y,"Pre"]-annual[y,"Post"];delta[y]=z;dv=stat(z,city)
            drows.append(dict(year=y,common_cells=int(common.sum()),common_area_km2=float(common.sum()*.01),
                common_coverage_pct=pct(common,city),mean_pre_minus_post_C=dv[0],median_pre_minus_post_C=dv[1],
                minimum_C=float(np.nanmin(z)),maximum_C=float(np.nanmax(z))))
    assert sum(r["eligible_season"] for r in summary)==22
    assert all(np.nanmin(a)>0 for a in delta.values())
    # Fixed calendar windows; only cells with all six annual composites.
    comparisons=[("early_recent","Pre",[2017,2018,2019],[2023,2024,2025]),
                 ("early_recent","Post",[2017,2018,2019],[2023,2024,2025]),
                 ("decadal","Pre",[2013,2014,2015],[2023,2024,2025])]
    period={};prows=[];pb={}
    for kind,s,early,recent in comparisons:
        a=np.stack([annual[y,s] for y in early]);b=np.stack([annual[y,s] for y in recent])
        ea=np.isfinite(a).sum(0);rb=np.isfinite(b).sum(0);valid=(ea==3)&(rb==3)&city
        am=np.where(valid,med(a),np.nan);bm=np.where(valid,med(b),np.nan);z=bm-am
        period[kind,s]=z;pre=kind+"_"+s
        for key,value in [("early_median_C",am),("recent_median_C",bm),("recent_minus_early_C",z),
                          ("early_valid_years",np.where(city,ea,np.nan)),("recent_valid_years",np.where(city,rb,np.nan))]:
            pb[pre+"_"+key]=value
        p=z[valid]
        assert len(p)>0
        prows.append(dict(comparison=kind,season=s,early_years=";".join(map(str,early)),recent_years=";".join(map(str,recent)),
            midpoint_separation_years=float(np.mean(recent)-np.mean(early)),common_area_km2=float(valid.sum()*.01),
            common_coverage_pct=pct(valid,city),mean_change_C=float(p.mean()),median_change_C=float(np.median(p)),
            pct_positive=float(100*np.mean(p>0)),pct_increase_over_1C=float(100*np.mean(p>1)),pct_decrease_under_minus_1C=float(100*np.mean(p<-1))))
    # Date qualification robustness, no spatial-map re-computation.
    sensitivity=[]
    for name,t,only8 in [("coverage_60",.6,False),("coverage_70",.7,False),("coverage_80",.8,False),("Landsat8_only",.6,True)]:
        rr=[r for r in candidates if r["min_coverage"]>=t and (not only8 or r["sensors"]=="LANDSAT_8")]
        for s in SEASONS:
            yy=[];nn=0
            for y in YEARS:
                a=[r["urban_LST"]-r["mixed_rural_LST"] for r in rr if r["year"]==y and r["season"]==s]
                nn+=len(a)
                if len(a)>=2:yy.append(float(np.median(a)))
            sensitivity.append(dict(scenario=name,season=s,qualifying_dates=nn,supported_seasons=len(yy),
                median_of_annual_SUHI_C=float(np.median(yy)),negative_seasons=sum(x<0 for x in yy),positive_seasons=sum(x>0 for x in yy)))
    tables={"all_candidate_dates.csv":candidates,"qualified_date_statistics.csv":assoc,"annual_coverage_audit.csv":coverage,
        "seasonal_LST_summary.csv":summary,"terrestrial_SUHI_intensity.csv":intens,"seasonal_LST_difference.csv":drows,
        "period_change_summary.csv":prows,"coverage_and_sensor_sensitivity.csv":sensitivity}
    for name,r in tables.items():write_rows(out/"tables"/name,r)
    for s in SEASONS:
        bands={}
        for y in YEARS:
            bands[f"{y}_LST_C"]=annual[y,s]
            bands[f"{y}_rural_relative_departure_C"]=departures[y,s]
            bands[f"{y}_valid_dates"]=support[y,s]
        save_tif(out/"rasters"/f"{s.lower()}_monsoon_annual_LST_and_departures.tif",bands,gt,wkt)
    save_tif(out/"rasters/seasonal_pre_minus_post_LST.tif",{f"{y}_Pre_minus_Post_C":a for y,a in delta.items()},gt,wkt)
    save_tif(out/"rasters/period_LST_change.tif",pb,gt,wkt)
    sb={}
    for (y,s),a in snap.items():
        sb[f"{y}_{s}_snapshot_C"]=a;sb[f"{y}_{s}_snapshot_rural_relative_C"]=snapdep[y,s]
    save_tif(out/"rasters/single_date_snapshots.tif",sb,gt,wkt)
    save_tif(out/"rasters/map_context.tif",{"study_mask":study.astype(float),"municipal_mask":city.astype(float),
        "worldcover_2021_dominant_class":wc,"urban_terrestrial_reference":refs["urban"].astype(float),
        "mixed_rural_terrestrial_reference":refs["mixed_rural"].astype(float)},gt,wkt)
    meta=dict(candidate_dates=len(candidates),qualifying_dates=len(rows),pre_dates=sum(r["season"]=="Pre" for r in rows.values()),
        post_dates=sum(r["season"]=="Post" for r in rows.values()),joint_qualified_dates=sum(r["p1_joint_pass"] for r in rows.values()),
        grid="EPSG:32645,100m",grid_shape=[403,355],municipal_cells=int(city.sum()),municipal_area_km2=float(city.sum()*.01),
        reference_year=2021,paired_years=PAIRED,supported_seasons=sum(r["eligible_season"] for r in summary),
        snapshot_seasons=[f"{y}-{s}" for y,s in snap],minimum_reference_coverage=.6,minimum_source_fraction=.7,
        minimum_dates_per_annual_composite=2,period_support="All 3 annual seasonal composites per period",
        LST_display_limits_C={"Pre":[30,55],"Post":[20,40]},seasonal_difference_limits_C=[0,30],SUHI_display_limits_C=[-6,6])
    return annual,departures,display,displaydep,snap,summary,intens,delta,drows,period,prows,assoc,meta

def incomplete_sheet(mp,out,y,display,displaydep,summary,intensity,kind):
    is_lst=kind=="LST";fig=plt.figure(figsize=(12.5,9.2))
    heading(fig,("Urban thermal landscape" if is_lst else "Rural-relative surface temperature")+"  |  "+str(y),
        "Ranchi, Jharkhand  ·  Seasonal composite where supported; single-date snapshots explicitly identified")
    for i,s in enumerate(SEASONS):
        left=.10+i*.43;w=.36;r=summary[y,s];ir=intensity[y,s]
        title=s+"-monsoon "+("composite" if r["eligible_season"] else "snapshot")
        date=f"{r['n_dates']} qualifying dates" if r["eligible_season"] else r["dates"][:4]+"-"+r["dates"][4:6]+"-"+r["dates"][6:]
        panel_title(fig,left,w,title,f"{date}  ·  {r['display_coverage_pct']:.1f}% mapped")
        ax=fig.add_axes([left,.225,w,.55])
        if is_lst:
            im=mp.draw(ax,display[y,s],THERMAL,TEMP[s])
            label=f"Mean {r['display_mean_LST_C']:.1f} °C"
            colorbar(fig,im,left+.045,.145,w-.09,"LST (°C)",np.arange(30,56,5) if s=="Pre" else np.arange(20,41,5),"both")
        else:
            im=mp.draw(ax,displaydep[y,s],SIGNED,TwoSlopeNorm(vmin=-6,vcenter=0,vmax=6))
            lab="Built-up SUHI" if r["eligible_season"] else "Single-date SUHI"
            label=f"{lab}: {ir['display_urban_minus_mixed_rural_C']:+.2f} °C"
        fig.text(left+w/2,.178,label,ha="center",weight="bold",fontsize=10.5)
    if not is_lst:colorbar(fig,im,.32,.145,.36,"Municipal temperature departure from terrestrial rural mean (°C)",[-6,-3,0,3,6],"both")
    common_legend(fig,bottom=.085)
    footer(fig,"One date alone is an observation, not a seasonal median. Snapshots are excluded from seasonal comparisons and period contrasts.",
        "All valid surfaces including water are displayed. "+("Absolute colour scales are fixed independently by season." if is_lst else "Rural-relative map uses same-date screened rural LST."))
    file=f"figures/annual_LST/Ranchi_LST_{y}.png" if is_lst else f"figures/annual_SUHI/Ranchi_Rural_Relative_Temperature_{y}.png"
    save(fig,out/file)

def decadal_sheet(mp,out,period,r):
    fig=plt.figure(figsize=(13,9.2));heading(fig,"Pre-monsoon decadal temperature contrast",
        "Ranchi, Jharkhand  ·  2023–2025 minus 2013–2015 | Ten years between period midpoints")
    ax=fig.add_axes([.085,.19,.53,.59]);im=mp.draw(ax,period,SIGNED,TwoSlopeNorm(vmin=-5,vcenter=0,vmax=5))
    colorbar(fig,im,.17,.14,.36,"Recent − early LST (°C)",[-5,-2.5,0,2.5,5],"both")
    fig.text(.65,.73,"Matched six-year support",fontsize=12,weight="bold")
    fig.text(.65,.66,f"{r['common_coverage_pct']:.1f}%",fontsize=32,weight="bold")
    fig.text(.65,.62,f"{r['common_area_km2']:.2f} km² of municipal grid",fontsize=11,color=MUTED)
    fig.text(.65,.53,"Median change",fontsize=12,weight="bold")
    fig.text(.65,.455,f"{r['median_change_C']:+.2f} °C",fontsize=32,weight="bold",color="#a54a35" if r["median_change_C"]>0 else "#31598d")
    fig.text(.65,.355,"Cells with positive change",fontsize=11,weight="bold")
    fig.text(.65,.295,f"{r['pct_positive']:.1f}%",fontsize=23,weight="bold")
    fig.text(.65,.21,"Post-monsoon decade unavailable:\n2013 and 2015 have single-date observations.",fontsize=10,color=MUTED,linespacing=1.6)
    common_legend(fig,bottom=.085)
    footer(fig,"Median of three annual composites per period; each cell must have ≥2 valid dates in each of all six sampled seasonal-years.",
        "Descriptive clear-sky surface change, not a trend, attribution of warming, or resident heat exposure.")
    save(fig,out/"figures/06_PreMonsoon_Decadal_Change.png")

def time_series(out,summary,intensity):
    fig,axs=plt.subplots(1,2,figsize=(14,6.5));heading(fig,"Surface thermal contrasts across years",
        "Ranchi, Jharkhand  ·  2013–2025 | Seasonal values and explicitly marked single-date snapshots")
    fig.subplots_adjust(left=.075,right=.96,top=.77,bottom=.24,wspace=.23)
    for s,c in [("Pre",PRE),("Post",POST)]:
        for ax,key,dkey,src in [(axs[0],"mean_LST_C","display_mean_LST_C",summary),
            (axs[1],"urban_built_minus_mixed_rural_SUHI_C","display_urban_minus_mixed_rural_C",intensity)]:
            ax.plot(YEARS,[src[y,s][key] for y in YEARS],"o-",color=c,lw=1.8,ms=5,label=s+"-monsoon")
            yy=[y for y in YEARS if not src[y,s]["eligible_season"]]
            ax.scatter(yy,[src[y,s][dkey] for y in yy],marker="D",facecolor="white",edgecolor=c,s=40,lw=1.5,zorder=4)
    for ax in axs:
        ax.axvspan(2020.77,2021.23,color="#e7ebed",zorder=0)
        ax.set_xticks(YEARS);ax.set_xticklabels([str(y) for y in YEARS],rotation=40,ha="right",fontsize=8)
        ax.grid(axis="y",color="#dfe3e5",lw=.6);ax.spines["top"].set_visible(False);ax.spines["right"].set_visible(False)
    axs[0].set_title("Municipal mean LST",loc="left",weight="bold");axs[0].set_ylabel("LST (°C)")
    axs[1].axhline(0,color="#75808a",lw=.8,ls="--");axs[1].set_title("Built-up − terrestrial mixed rural",loc="left",weight="bold");axs[1].set_ylabel("SUHI intensity (°C)")
    fig.legend(handles=[Line2D([0],[0],marker="o",color=PRE,label="Pre-monsoon"),
        Line2D([0],[0],marker="o",color=POST,label="Post-monsoon"),
        Line2D([0],[0],marker="D",markerfacecolor="white",color=MUTED,ls="",label="Single date (not seasonal)")],
        loc="center",bbox_to_anchor=(.5,.124),ncol=3,frameon=False)
    footer(fig,"LST: mean of mapped municipal cells; SUHI: median of same-date terrestrial zonal contrasts. Missing seasonal estimates are not interpolated.",
        "Open diamonds mark individual acquisitions only. The series describes clear-sky observations rather than a continuous climatology.")
    save(fig,out/"figures/04_Annual_LST_and_SUHI.png")

def rank(a):
    a=np.asarray(a);o=np.argsort(a);r=np.empty(len(a));i=0
    while i<len(a):
        j=i+1
        while j<len(a) and a[o[j]]==a[o[i]]:j+=1
        r[o[i:j]]=(i+j-1)/2;i=j
    return r
def association_figure(out,assoc):
    fig,axs=plt.subplots(1,2,figsize=(13.8,6.5));heading(fig,"Vegetation, moisture and relative surface heating",
        "Ranchi, Jharkhand  ·  Date-matched urban–rural differences | All 75 jointly qualified dates")
    fig.subplots_adjust(left=.08,right=.965,top=.77,bottom=.22,wspace=.22)
    results=[]
    for ax,b in zip(axs,["NDVI","NDMI"]):
        for s,c in [("Pre",PRE),("Post",POST)]:
            r=[x for x in assoc if x["season"]==s];x=np.array([z["delta_"+b+"_rural_minus_urban"] for z in r]);y=np.array([z["joint_SUHI_C"] for z in r])
            rho=float(np.corrcoef(rank(x),rank(y))[0,1]);results.append(dict(index=b,season=s,n_dates=len(r),spearman_rho=rho))
            ax.scatter(x,y,s=32,color=c,alpha=.8,edgecolors="white",linewidth=.4,label=f"{s}-monsoon (n={len(r)}, ρ={rho:+.2f})")
        ax.axhline(0,color="#818d95",lw=.8,ls="--");ax.axvline(0,color="#818d95",lw=.8,ls="--")
        ax.set_xlabel(f"Rural − urban {b}");ax.set_ylabel("Joint-valid built-up SUHI (°C)")
        ax.set_title("Vegetation greenness" if b=="NDVI" else "Moisture-related spectral contrast",loc="left",weight="bold")
        ax.grid(alpha=.25);ax.legend(fontsize=9,loc="upper left",frameon=False);ax.spines[["top","right"]].set_visible(False)
    footer(fig,"Each point is one Landsat date; LST, NDVI and NDMI use the same valid cells within each zone. Spearman ρ is descriptive, by season.",
        "NDMI is not measured soil moisture or evapotranspiration; associations do not establish causal effects. Dates within years are not independent.")
    save(fig,out/"figures/07_NDVI_NDMI_SUHI_Associations.png")
    write_rows(out/"tables"/"spectral_association_summary.csv",results)

def run(input_dir,output_dir):
    out=Path(output_dir)
    for p in ["figures","figures/annual_LST","figures/annual_SUHI","rasters","tables"]:(out/p).mkdir(parents=True,exist_ok=True)
    data,candidates,audit_years=load(input_dir)
    a,s,disp,dd,snap,srows,irows,d,drows,period,prows,assoc,meta=calculate(data,candidates,audit_years,out)
    summary={(r["year"],r["season"]):r for r in srows}
    intensity={(r["year"],r["season"]):r for r in irows}
    iv={k:r["urban_built_minus_mixed_rural_SUHI_C"] for k,r in intensity.items()}
    dr={r["year"]:r for r in drows};mp=Maps(data)
    context_figure(mp,out)
    for y in YEARS:
        if y in PAIRED:
            annual_sheet(mp,out,y,a,summary,d[y],dr[y])
            suhi_sheet(mp,out,y,s,summary,iv,6.)
        else:
            incomplete_sheet(mp,out,y,disp,dd,summary,intensity,"LST")
            incomplete_sheet(mp,out,y,disp,dd,summary,intensity,"SUHI")
        print("Rendered",y,flush=True)
    time_series(out,summary,intensity)
    period_sheet(mp,out,{s:period["early_recent",s] for s in SEASONS},prows[:2])
    decadal_sheet(mp,out,period["decadal","Pre"],prows[2])
    association_figure(out,assoc)
    (out/"analysis_metadata.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(json.dumps(meta,indent=2),flush=True)
    return meta

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--input",default="../local-inputs")
    parser.add_argument("--output",default="outputs")
    args=parser.parse_args();run(args.input,args.output)
