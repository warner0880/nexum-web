#!/usr/bin/env bash
# lote.sh s01,s02,... [fracción] [salida.jpg]  →  fotografía las escenas en 4 lotes en paralelo y arma UNA hoja (ep. 23). Uso desde la carpeta del proyecto.
# ids admite también «todas» o un rango «s01-s26» (ep. 25). Para la pasada por instantes: .1 (arranque), .6 y .95 (final) → tres hojas por mitad; ahí se ve lo que un solo fotograma esconde.
IDS=${1:?ids}; if [ "$IDS" = todas ] || [[ "$IDS" == *-* ]]; then IDS=$(python3 -c "import json,sys; L=list(json.load(open('tools/timing.json'))['scenes']); a=sys.argv[1]; i,j=(0,len(L)) if a=='todas' else (L.index(a.split('-')[0]),L.index(a.split('-')[1])+1); print(','.join(L[i:j]))" "$IDS"); fi; FR=${2:-.55}; OUT=${3:-renders/snapT.jpg}; TAG=$(basename "$OUT" .jpg); IFS=, read -ra A <<< "$IDS"; N=${#A[@]}; K=$(( (N + 3) / 4 )); DIRS=()
for ((q=0; q<N; q+=K)); do L=$(IFS=,; echo "${A[*]:q:K}"); D="renders/$TAG-$q"; rm -rf "$D"; DIRS+=("$D"); python3 tools/snap_scenes.py "$L" "$FR" "$D" > "$D.log" 2>&1 & done; wait
rm -f renders/$TAG-*.log; python3 tools/hoja.py "$OUT" "${DIRS[@]}"
