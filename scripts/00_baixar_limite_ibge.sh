#!/bin/sh
# Limite municipal de São Paulo (código IBGE 3550308), GeoJSON. Já incluído em data/.
curl -sS -o boundary.geojson "https://servicodados.ibge.gov.br/api/v3/malhas/municipios/3550308?formato=application/vnd.geo%2Bjson&qualidade=maxima"
