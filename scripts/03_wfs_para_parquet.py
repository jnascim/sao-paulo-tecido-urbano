"""Junta as páginas JSON baixadas do WFS da GeoSampa em um GeoParquet por camada.
Rodar em work/geo, depois de 02_baixar_geosampa_wfs.py."""
import glob, pandas as pd, geopandas as gpd
for camada in ["calcada", "quadra_viaria_editada"]:
    arquivos = sorted(glob.glob(f"wfs/{camada}_*.json"))
    g = pd.concat([gpd.read_file(f) for f in arquivos], ignore_index=True)
    g = gpd.GeoDataFrame(g, geometry="geometry", crs=31983)
    print(camada, len(g), "feições", round(g.area.sum() / 1e6, 1), "km2")
    g.to_parquet(f"{camada}.parquet")
