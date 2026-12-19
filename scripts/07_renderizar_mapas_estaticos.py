import numpy as np, geopandas as gpd
from PIL import Image
from pyproj import Transformer
A=np.load("raster.npy"); H,W=A.shape; RES=4.0
city=gpd.read_file("boundary.geojson").set_crs(4326,allow_override=True).to_crs(31983)
x0,y0,x1,y1=city.total_bounds; x0=np.floor(x0/RES)*RES; y1=np.ceil(y1/RES)*RES
def pal(bg,h):
    p=np.zeros((12,3),np.uint8); p[0]=bg
    for k,c in h.items(): p[k]=[int(c[i:i+2],16) for i in (1,3,5)]
    return p
CLARO=pal((250,248,244),{1:"#b9ad98",2:"#2f9e44",3:"#f4a6c3",4:"#e03131",5:"#a61e4d",6:"#f4a6c3",7:"#7048e8",8:"#f59f00",9:"#6d4c41",10:"#1c7ed6",11:"#343a40"})
ESCURO=pal((10,10,13),{1:"#6b6256",2:"#6ecf6e",3:"#ffd0e6",4:"#ff9fcf",5:"#ff6a5a",6:"#ffd0e6",7:"#a98bff",8:"#ffb347",9:"#8c8c8c",10:"#4aa3ff",11:"#e9e4d9"})
wt=np.ones(12); wt[0]=0
for k in (3,4,5,6,7,8,9): wt[k]=1.6
wt[1]=0.9
def pool(s):
    H2,W2=H//s,W//s; best=np.full((H2,W2),-1.0,np.float32); img=np.zeros((H2,W2),np.uint8)
    sub=A[:H2*s,:W2*s]
    for k in range(1,12):
        sc=(sub==k).reshape(H2,s,W2,s).sum((1,3)).astype(np.float32)*wt[k]
        m=sc>best; best[m]=sc[m]; img[m]=k
    img[(sub==0).reshape(H2,s,W2,s).all((1,3))]=0
    return img
def save(idx,pa,name):
    im=Image.fromarray(idx,"P"); im.putpalette(pa.flatten().tolist()+[0]*(768-36)); im.save(name,optimize=True)
img=pool(2); print("cidade",img.shape)
save(img,CLARO,"mapas/sao_paulo_ruas_claro_cidade.png"); save(img,ESCURO,"mapas/sao_paulo_ruas_escuro_cidade.png")
tr=Transformer.from_crs(4326,31983,always_xy=True)
def crop(lon,lat,wkm,hkm,tag,scale=3):
    cx,cy=tr.transform(lon,lat); c=int((cx-x0)/RES); r=int((y1-cy)/RES); hw=int(wkm*1000/RES/2); hh=int(hkm*1000/RES/2)
    sub=A[max(r-hh,0):r+hh,max(c-hw,0):c+hw]; sub=np.kron(sub,np.ones((scale,scale),np.uint8))
    save(sub,CLARO,f"mapas/sao_paulo_ruas_claro_{tag}.png"); save(sub,ESCURO,f"mapas/sao_paulo_ruas_escuro_{tag}.png"); print(tag,sub.shape)
crop(-46.6520,-23.5600,6.4,4.8,"centro_paulista")
