#!/usr/bin/env bash
# lote.sh s01,s02,... [fracción] [salida.jpg]  →  fotografía las escenas en 4 lotes en paralelo y arma UNA hoja (ep. 23). Uso desde la carpeta del proyecto.
IDS=${1:?ids}; FR=${2:-.55}; OUT=${3:-renders/snapT.jpg}; TAG=$(basename "$OUT" .jpg); IFS=, read -ra A <<< "$IDS"; N=${#A[@]}; K=$(( (N + 3) / 4 )); DIRS=()
for ((q=0; q<N; q+=K)); do L=$(IFS=,; echo "${A[*]:q:K}"); D="renders/$TAG-$q"; rm -rf "$D"; DIRS+=("$D"); python3 tools/snap_scenes.py "$L" "$FR" "$D" > "$D.log" 2>&1 & done; wait
rm -f renders/$TAG-*.log; python3 tools/hoja.py "$OUT" "${DIRS[@]}"
