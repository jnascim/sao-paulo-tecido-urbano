import urllib.request, concurrent.futures as cf, os, time, sys
B="https://wms.geosampa.prefeitura.sp.gov.br/geoserver/geoportal/ows?service=WFS&version=2.0.0&request=GetFeature&outputFormat=application/json&srsName=EPSG:31983"
JOBS=[("calcada",491383,"cd_identificador_calcada",10000),("quadra_viaria_editada",65720,"cd_identificador_quadra_viaria_editada",5000)]
def get(job):
    l,start,key,cnt=job
    fn=f"wfs/{l}_{start:07d}.json"
    if os.path.exists(fn) and os.path.getsize(fn)>1000: return fn
    url=f"{B}&typeNames=geoportal:{l}&sortBy={key}&startIndex={start}&count={cnt}"
    for a in range(5):
        try:
            with urllib.request.urlopen(url,timeout=300) as r: data=r.read()
            if not data.startswith(b'{"type":"FeatureCollection"'): raise RuntimeError(data[:200])
            open(fn,"wb").write(data); return fn
        except Exception as e:
            print("retry",fn,a,str(e)[:120],flush=True); time.sleep(5*(a+1))
    raise SystemExit("FAILED "+fn)
jobs=[(l,s,k,c) for l,n,k,c in JOBS for s in range(0,n,c)]
t=time.time()
with cf.ThreadPoolExecutor(4) as ex:
    for i,f in enumerate(ex.map(get,jobs)): print(i+1,len(jobs),f,round(time.time()-t),"s",flush=True)
print("DONE")
