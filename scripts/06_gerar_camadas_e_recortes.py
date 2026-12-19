import numpy as np, geopandas as gpd
from PIL import Image
from pyproj import Transformer
A=np.load("raster.npy"); H,W=A.shape; RES=4.0; OUT="../site/"
city=gpd.read_file("boundary.geojson").set_crs(4326,allow_override=True).to_crs(31983)
x0,y0,x1,y1=city.total_bounds; x0=np.floor(x0/RES)*RES; y1=np.ceil(y1/RES)*RES
COL=["#2f9e44","#1c7ed6","#343a40","#6d4c41","#b9ad98","#e03131","#a61e4d","#f59f00","#7048e8","#f4a6c3"]
GROUPS=[[2],[10],[11],[9],[1],[4],[5],[8],[7],[3,6]]
rgb=lambda h:[int(h[i:i+2],16) for i in (1,3,5)]
# camadas de cobertura (fração por pixel, s=10 células = 40 m)
s=10; H2,W2=H//s,W//s; sub=A[:H2*s,:W2*s]
F=[]
for codes in GROUPS:
    m=np.isin(sub,codes); F.append(m.reshape(H2,s,W2,s).sum((1,3)).astype(np.float32)/(s*s))
cum=np.zeros_like(F[0])
for k,f in enumerate(F):
    cum=cum+f; a=np.where(cum>0,f/np.maximum(cum,1e-6),0)
    im=np.zeros((H2,W2,4),np.uint8); im[...,:3]=rgb(COL[k]); im[...,3]=np.clip(a*255,0,255).astype(np.uint8)
    Image.fromarray(im,"RGBA").save(f"{OUT}layer_{k}.png",optimize=True)
print("camadas",H2,W2)
# recortes em resolução nativa (paleta clara, calçadas novas) para a abertura
P=np.zeros((12,3),np.uint8); P[0]=(250,248,244)
for k,c in {1:"#b9ad98",2:"#2f9e44",3:"#f4a6c3",4:"#e03131",5:"#a61e4d",6:"#f4a6c3",7:"#7048e8",8:"#f59f00",9:"#6d4c41",10:"#1c7ed6",11:"#343a40"}.items(): P[k]=rgb(c)
tr=Transformer.from_crs(4326,31983,always_xy=True)
def crop(lon,lat,mpp,Wp,Hp,name):
    cx,cy=tr.transform(lon,lat); c=int((cx-x0)/RES); r=int((y1-cy)/RES)
    hw=int(Wp*mpp/RES/2); hh=int(Hp*mpp/RES/2); sub=A[r-hh:r+hh,c-hw:c+hw]
    im=Image.fromarray(P[sub]).resize((Wp,Hp),Image.LANCZOS); im.save(OUT+name,quality=93); print(name,im.size,round(Wp*mpp/1000,1),"km")
crop(-46.6500,-23.5550,5.93,1080,1920,"crop_tall.jpg")
crop(-46.6500,-23.5550,5.0,1920,1080,"crop_wide.jpg")
