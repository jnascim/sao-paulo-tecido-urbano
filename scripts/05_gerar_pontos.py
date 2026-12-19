import numpy as np, json, base64, geopandas as gpd
A=np.load("raster.npy"); H,W=A.shape
d=json.load(open("shares.json"))
city=gpd.read_file("boundary.geojson").set_crs(4326,allow_override=True).to_crs(31983)
x0,y0,x1,y1=city.total_bounds; RES=4.0
x0=np.floor(x0/RES)*RES; y1=np.ceil(y1/RES)*RES
# display groups: key -> raster codes
G=[("Parks, woods and gardens",[2]),("Water",[10]),("Buildings",[11]),("Railway",[9]),("Other paved or bare ground",[1]),
   ("Car lanes and street parking",[4]),("Car parks",[5]),("Bus and tram lanes",[8]),("Bike lanes",[7]),("Sidewalks and pedestrian streets",[3,6])]
cnt=np.bincount(A.ravel(),minlength=12); tot=cnt[1:].sum()
N=150000; rng=np.random.default_rng(7)
xs=[];ys=[];cs=[];meta=[]
for gi,(name,codes) in enumerate(G):
    m=np.isin(A,codes); n=int(m.sum()); pct=100*n/tot
    k=int(round(N*n/tot))
    meta.append({"name":name,"pct":round(pct,2),"km2":round(n*RES*RES/1e6,1),"n":k})
    if k==0: continue
    rr,cc=np.nonzero(m); idx=rng.choice(len(rr),size=min(k,len(rr)),replace=False)
    xs.append((cc[idx]+rng.random(len(idx)))/W); ys.append((rr[idx]+rng.random(len(idx)))/H); cs.append(np.full(len(idx),gi))
x=np.concatenate(xs);y=np.concatenate(ys);c=np.concatenate(cs).astype(np.uint8)
o=rng.permutation(len(x)); x,y,c=x[o],y[o],c[o]
q=np.stack([x*65535,y*65535],1).round().astype("<u2")
ring=np.array(city.geometry.iloc[0].exterior.coords)
ol=[[round((px-x0)/RES/W,4),round((y1-py)/RES/H,4)] for px,py in ring]
json.dump({"aspect":W/H,"groups":meta,"n":len(x),"xy":base64.b64encode(q.tobytes()).decode(),"c":base64.b64encode(c.tobytes()).decode(),"outline":ol},open("../site/points.json","w"))
print(meta,len(x))
