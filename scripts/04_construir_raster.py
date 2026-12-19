import numpy as np, geopandas as gpd, shapely, pyarrow.parquet as pq, json, time
from shapely import make_valid
from rasterio import features
from rasterio.transform import from_origin
CRS=31983; RES=4.0; t0=time.time()
def log(*a): print(round(time.time()-t0),"s",*a,flush=True)
city=gpd.read_file("boundary.geojson").set_crs(4326,allow_override=True).to_crs(CRS)
x0,y0,x1,y1=city.total_bounds
x0=np.floor(x0/RES)*RES; y1=np.ceil(y1/RES)*RES
W=int((x1-x0)/RES)+1; H=int((y1-y0)/RES)+1; T=from_origin(x0,y1,RES,RES)
OTHER,GREEN,SIDEWALK,CARLANE,CARPARK,FOOT,BIKE,BUS,RAIL,WATER,BUILD=1,2,3,4,5,6,7,8,9,10,11
inside=features.rasterize([(city.geometry.iloc[0],1)],out_shape=(H,W),transform=T,fill=0,dtype=np.uint8).astype(bool)
A=np.zeros((H,W),np.uint8); A[inside]=OTHER
def burn(gs,val,out=None):
    out=A if out is None else out
    gs=[g for g in gs if g is not None and not g.is_empty]
    if gs: features.rasterize(((g,val) for g in gs),out=out,transform=T,default_value=val)
def chunks(gs,val,out=None,n=200000):
    gs=list(gs)
    for i in range(0,len(gs),n): burn(gs[i:i+n],val,out)
def load(n,cols): return pq.read_table(f"{n}.parquet",columns=cols).to_pandas()
def geoms(df): return gpd.GeoSeries(shapely.from_wkb(df["geometry"].values),crs=4326).to_crs(CRS).values
def shp(n): return gpd.read_file(f"../geo/{n}/{n}.shp").to_crs(CRS)
def valid(a): return np.array([make_valid(g) if not g.is_valid else g for g in a],dtype=object)
# --- masks from GeoSampa kerb blocks
qv=gpd.read_parquet("../geo/quadra_viaria_editada.parquet"); qg=valid(qv.geometry.values)
Q=np.zeros((H,W),np.uint8); chunks(qg,1,Q); Q=Q.astype(bool); log("blocks mask",Q.sum()*RES*RES/1e6,"km2")
cover=np.zeros((H,W),np.uint8); chunks(shapely.buffer(qg,40,quad_segs=2),1,cover); cover=cover.astype(bool)
# --- green
lc=load("land_cover",["subtype","geometry"]); lc=lc[lc.subtype.isin(["forest","shrub","grass","wetland","mangrove","crop"])]
chunks(geoms(lc),GREEN)
lu=load("land_use",["subtype","class","geometry"])
lu=lu[lu.subtype.isin(["park","protected","horticulture","managed","golf","cemetery","agriculture"])|lu["class"].isin(["garden","village_green","meadow","park","grass"])]
chunks(geoms(lu),GREEN); log("green")
# --- roads
seg=load("segment",["subtype","class","subclass","geometry"])
road=seg[seg.subtype=="road"].copy(); road["g"]=geoms(road)
rail=seg[seg.subtype=="rail"].copy(); rail=rail[rail["class"]!="subway"]; rail["g"]=geoms(rail)
W_CAR={"motorway":14,"trunk":12,"primary":11,"secondary":9,"tertiary":7.5,"unclassified":6,"residential":6,"living_street":5,"service":3.5,"track":3,"unknown":4}
car=road[road["class"].isin(W_CAR)].copy(); car["w"]=car["class"].map(W_CAR).astype(float); car.loc[car.subclass=="link","w"]=5
aisle=car.subclass=="parking_aisle"; carr=car[~aisle]
# fallback modelled carriageway + sidewalk strips only where blocks data does not reach
Tm=np.zeros((H,W),np.uint8)
sw=carr[~carr["class"].isin(["motorway","trunk"])&(carr.subclass!="link")]
chunks(shapely.buffer(sw.g.values,sw.w.values/2+2.0,quad_segs=2),SIDEWALK,Tm)
chunks(shapely.buffer(carr.g.values,carr.w.values/2,quad_segs=2),CARLANE,Tm)
m=(Tm>0)&~cover; A[m]=Tm[m]; log("fallback modelled cells",m.sum()*RES*RES/1e6,"km2")
# kerb-based carriageway: not in a block, near a mapped road, where blocks exist
near=np.zeros((H,W),np.uint8)
chunks(shapely.buffer(carr.g.values,20.0,quad_segs=2),1,near); near=near.astype(bool)
kc=cover&near&~Q&inside
A[kc]=CARLANE; log("kerb carriageway",kc.sum()*RES*RES/1e6,"km2")
# measured sidewalks
cal=gpd.read_parquet("../geo/calcada.parquet"); chunks(valid(cal.geometry.values),SIDEWALK); log("calcada",len(cal))
# car parks
chunks(shapely.buffer(car[aisle].g.values,2.0,quad_segs=2),CARPARK)
infra=load("infrastructure",["subtype","class","geometry"]); inf=infra[infra["class"]=="parking"]
ig=[g for g in geoms(inf) if g.geom_type in("Polygon","MultiPolygon")]; chunks(ig,CARPARK); log("car parks")
# bus
fx=shp("faixa_onibus_v2"); fx=fx[fx.nm_tipo_fa!="TEMPORARIA"]
co=shp("corredor_onibus_v2"); co=co[co.dc_tipo_st=="Em Operação"]
chunks(list(shapely.buffer(fx.geometry.values,1.6,quad_segs=2))+list(shapely.buffer(co.geometry.values,3.5,quad_segs=2)),BUS); log("bus")
# footways (Overture; the sidewalk-subclass ones are superseded by the GeoSampa polygons)
foot=road[road["class"].isin(["footway","pedestrian","steps","path"])&~road.subclass.isin(["crosswalk","sidewalk"])]
chunks(shapely.buffer(foot.g.values,np.where(foot["class"]=="pedestrian",5.0,1.5),quad_segs=2),FOOT); log("footways")
# bike
cyc=road[road["class"]=="cycleway"]; chunks(shapely.buffer(cyc.g.values,1.5,quad_segs=2),BIKE)
vb=shp("via_bicicleta"); vb=vb[vb.tx_tipo_vi.isin(["ciclofaixa","ciclovia","ciclopassarela"])]
chunks(shapely.buffer(vb.geometry.values,np.where(vb.tx_tipo_vi=="ciclovia",1.25,0.8),quad_segs=2),BIKE); log("bike")
# rail
chunks(shapely.buffer(rail.g.values,3.5,quad_segs=2),RAIL)
chunks(shapely.buffer(shp("linha_trem_v2").geometry.values,5.0,quad_segs=2),RAIL); log("rail")
# water
wt=load("water",["class","geometry"]); wt=wt[wt["class"]!="swimming_pool"]
wl=[g.buffer(2.0) if g.geom_type in("LineString","MultiLineString") else g for g in geoms(wt)]; chunks(wl,WATER); log("water")
# buildings
pf=pq.ParquetFile("building.parquet"); n=0
for b in pf.iter_batches(batch_size=250000,columns=["geometry"]):
    df=b.to_pandas(); burn(list(geoms(df)),BUILD); n+=len(df)
log("buildings",n)
A[~inside]=0
np.save("raster.npy",A)
names={1:"Other paved or bare ground",2:"Parks, woods and gardens",3:"Sidewalks and pedestrian streets (sidewalk strips modelled)",4:"Car lanes and street parking",5:"Car parks",6:"Footways and pedestrian streets (mapped)",7:"Bike lanes",8:"Bus and tram lanes",9:"Railway",10:"Water",11:"Buildings"}
cnt=np.bincount(A.ravel(),minlength=12); tot=cnt[1:].sum()
out={names[k]:{"cells":int(cnt[k]),"pct":round(100*cnt[k]/tot,2),"km2":round(cnt[k]*RES*RES/1e6,1)} for k in range(1,12)}
out["_total_km2"]=round(tot*RES*RES/1e6,1)
json.dump(out,open("shares.json","w"),indent=1,ensure_ascii=False)
for k,v in out.items():
    if not k.startswith("_"): log(f"{k[:50]:50} {v['pct']:6.2f}% {v['km2']} km2")
