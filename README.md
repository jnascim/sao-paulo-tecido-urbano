# Do que é feita São Paulo

Cada metro quadrado do município de São Paulo, classificado pelo que cobre o solo: verde, água, edifícios, ferrovias, ruas, calçadas e outros. O projeto reproduz, para São Paulo, o formato de uma animação sobre Paris ("What Paris is made of") usando só dados abertos.

Animação interativa (abre na versão vertical; acrescente `?layout=wide` ao endereço para a versão 16:9): <https://claude.ai/artifact/EzJvbzzp67AJSzjaZcz8dt>

## Resultado (município inteiro, 1.521 km²)

| Categoria | Parcela | Área |
|---|---:|---:|
| Parques, matas e jardins | 42,6% | 648 km² |
| Edifícios | 21,7% | 330 km² |
| Outro solo pavimentado ou exposto | 18,0% | 273 km² |
| Faixas de rolamento e vagas na rua | 8,2% | 125 km² |
| Água | 4,4% | 68 km² |
| Calçadas e ruas de pedestres | 4,1% | 62 km² |
| Estacionamentos | 0,38% | 5,7 km² |
| Ferrovias | 0,25% | 3,8 km² |
| Faixas e corredores de ônibus | 0,22% | 3,4 km² |
| Ciclovias e ciclofaixas | 0,14% | 2,2 km² |

As ruas somam cerca de 13% do município (faixas de rolamento, estacionamentos, ônibus, bicicleta e calçadas). Valores exatos em [`results/shares.json`](results/shares.json). O arquivo separa calçadas (3,86%) de ruas de pedestres mapeadas (0,24%); a tabela acima as soma.

## Como funciona

1. **Grade de 4 m.** O município é rasterizado em UTM 23S (SIRGAS 2000, EPSG:31983), cerca de 214 milhões de células. Cada célula recebe exatamente uma categoria, numa ordem fixa de prioridade (a última camada pintada vence): solo restante, verde, ruas, calçadas, estacionamentos, ônibus, pedestres, bicicleta, ferrovia, água, edifícios.
2. **Edifícios, verde, água, ferrovias, estacionamentos:** Overture Maps (4,9 milhões de pegadas de edifícios, uso e cobertura do solo, hidrografia, segmentos de via).
3. **Calçadas:** 491.383 polígonos medidos da camada `calcada` da GeoSampa (62,2 km²).
4. **Superfície das ruas:** a camada `quadra_viaria_editada` da GeoSampa traz quarteirões delimitados pelos meios-fios. Considera-se leito viário a área fora dos quarteirões a até 20 m de uma via mapeada. Onde não há quarteirões, usam-se larguras modeladas por classe de via.
5. **Ônibus, bicicleta, trem:** linhas da GeoSampa (`faixa_onibus_v2`, `corredor_onibus_v2`, `via_bicicleta`, `linha_trem_v2`), engrossadas por larguras assumidas.
6. **Animação:** 150 mil pontos amostrados em proporção à área de cada categoria escorrem do mapa para a barra empilhada. A abertura usa um recorte do centro em resolução nativa, onde a malha de ruas aparece como silhueta.

## Limitações

- **Larguras assumidas.** As camadas de ônibus e bicicleta são linhas. Usei 3,2 m por faixa de ônibus, 7 m por corredor operando, 1,6 m por ciclofaixa e 2,5 m por ciclovia. Esses dois números são aproximados. Ciclorrotas ficaram de fora, por não terem espaço dedicado.
- **"Outro solo" é a sobra.** É o que resta depois das demais categorias e a categoria menos certa. Quintais e jardins que a cobertura do solo não captura acabam nela.
- **Leito viário é derivado.** É o espaço fora dos quarteirões perto de uma via, então vazios não mapeados a menos de 20 m de uma via podem entrar como rua.
- **Defasagem dos quarteirões.** A maior parte dos polígonos de quadra viária é de 2004 (51 mil de 65,7 mil); alguns trechos são de 2017 a 2023. Ruas novas podem faltar.
- **Metrô fora.** As linhas de metrô são em grande parte subterrâneas e não entram como superfície.
- **Limite do IBGE simplificado.** O limite municipal usado tem pouco mais de mil vértices.
- **Resolução.** Com células de 4 m, ruas estreitas e becos ficam serrilhados. Na escala do município inteiro a malha de ruas se mistura com o resto, e por isso a abertura do vídeo é um recorte.

## Fontes e licenças

- **Overture Maps Foundation**, release `2026-12-16.0` (edifícios, transporte, base). As licenças variam por tema; veja <https://docs.overturemaps.org/attribution/>.
- **GeoSampa, Prefeitura de São Paulo** (calçadas, quarteirões viários, faixas e corredores de ônibus, rede cicloviária, linhas de trem). Consulte os termos de uso do GeoSampa.
- **IBGE**, malha municipal (código 3550308), em `data/`.

Este repositório não define licença para o código. Defina uma antes de reutilizar ou aceitar contribuições.

## Estrutura

```
scripts/   pipeline, na ordem de execução (00 a 08)
site/      página da animação (index.html + camadas, recortes e pontos)
maps/      mapas estáticos das ruas, estilos claro e escuro
results/   shares.json com os números finais
data/      limite municipal do IBGE
```

Os vídeos (vertical 9:16 e 16:9 para redes sociais) ficam em Releases, por causa do tamanho. Os dados brutos e os rasters intermediários (de centenas de MB) não estão versionados; os scripts os regeram.

## Como reproduzir

Requer Python 3.11 ou superior com `pip install -r requirements.txt`, além de Node com Playwright e `ffmpeg` para os vídeos.

Os scripts usam caminhos relativos e esperam esta organização:

```
work/geo/   dados da GeoSampa (entrada)
work/sp/    dados e resultados do Overture (rodar os scripts 01 e 04 a 07 daqui)
work/site/  saída da página
```

1. **Camadas da GeoSampa que vieram como shapefile.** Coloque `faixa_onibus_v2`, `corredor_onibus_v2`, `via_bicicleta` e `linha_trem_v2` em `work/geo/<nome>/<nome>.shp`.
2. **Camadas via WFS.** Em `work/geo`, rode `02_baixar_geosampa_wfs.py` e depois `03_wfs_para_parquet.py`. O endpoint é `https://wms.geosampa.prefeitura.sp.gov.br/geoserver/geoportal/ows`.
3. **Limite do IBGE.** Copie `data/boundary_ibge_3550308.geojson` para `work/sp/boundary.geojson`.
4. **Overture.** Em `work/sp`, rode `01_baixar_overture.py`. Ajuste a variável `R` para uma release disponível, pois versões antigas deixam de existir.
5. **Raster e resultados.** Em `work/sp`, rode `04_construir_raster.py`, depois `05_gerar_pontos.py`, `06_gerar_camadas_e_recortes.py` e `07_renderizar_mapas_estaticos.py` (crie antes `work/sp/mapas/`).
6. **Vídeo.** Sirva `work/site` em `localhost:8770` (`python -m http.server 8770`), rode `node 08_renderizar_video.js tall 25` ou `wide 30` e junte os quadros com `ffmpeg`.

Os scripts foram copiados como rodaram na sessão de desenvolvimento. Eu não os reexecutei do zero a partir deste repositório, então ajustes de caminho podem ser necessários.
