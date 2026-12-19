import pyarrow.dataset as ds, pyarrow.fs as pafs, pyarrow.parquet as pq, pyarrow as pa, time, sys
R="2026-12-16.0"
s3=pafs.S3FileSystem(anonymous=True,region="us-west-2")
xmin,ymin,xmax,ymax=-46.8262,-24.0084,-46.3651,-23.3564
F=(ds.field("bbox","xmin")<xmax)&(ds.field("bbox","xmax")>xmin)&(ds.field("bbox","ymin")<ymax)&(ds.field("bbox","ymax")>ymin)
L={"segment":("transportation/type=segment",["id","subtype","class","subclass","subclass_rules","road_surface","road_flags","width_rules","geometry"]),
"water":("base/type=water",["id","subtype","class","is_intermittent","geometry"]),
"land_use":("base/type=land_use",["id","subtype","class","geometry"]),
"land_cover":("base/type=land_cover",["id","subtype","geometry"]),
"infrastructure":("base/type=infrastructure",["id","subtype","class","geometry"]),
"building":("buildings/type=building",["id","subtype","class","height","geometry"])}
for n,(p,cols) in L.items():
    t=time.time()
    d=ds.dataset(f"overturemaps-us-west-2/release/{R}/theme={p}/",filesystem=s3,format="parquet")
    w=None;rows=0
    for b in d.to_batches(columns=cols,filter=F,batch_size=100000):
        tb=pa.Table.from_batches([b])
        if w is None: w=pq.ParquetWriter(f"{n}.parquet",tb.schema)
        w.write_table(tb);rows+=len(tb)
    w.close();print(n,rows,round(time.time()-t),"s",flush=True)
print("DONE")
