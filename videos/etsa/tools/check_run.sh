#!/usr/bin/env bash
# `check` completo de HyperFrames con la salida a un archivo y un resumen al final (ep. 11).
# El `check` tarda > 120 s: lánzalo con run_in_background (comando directo) y lee el resumen al terminar.
# Uso, desde la carpeta del proyecto:  bash tools/check_run.sh
# (no canalices el check por `tail`: trunca el archivo; aquí el log completo queda en renders/check.log)
set -u
CLI="${HF_CLI:-/home/user/nexum-web/.agents/skills/hyperframes/scripts/plugin-cli.mjs}"
mkdir -p renders
node "$CLI" check > renders/check.log 2>&1; code=$?
echo "== resumen del check (código de salida $code) =="
sed 's/\x1b\[[0-9;]*m//g' renders/check.log | grep -E "error\(s\)|Craft|Contrast|Audio|Motion|Check passed|Check failed|Report:" | head -30
echo "== errores y avisos de craft (si hay) =="
sed 's/\x1b\[[0-9;]*m//g' renders/check.log | grep -E "^\s+(✗|✖)|line_unread|content_overlap|audio_source|http_error" | head -30
echo "log completo: renders/check.log"
