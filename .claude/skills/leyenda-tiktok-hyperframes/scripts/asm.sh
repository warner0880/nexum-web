#!/bin/bash
# Ensambla los trozos de build.py de un episodio (ep. 11: plantilla genérica del ensamblador de los ep. 8-10).
# Uso: bash asm.sh <carpeta_de_trozos> <carpeta_del_proyecto>
#   carpeta_de_trozos: head.py (cabecera/helpers base), helpers*.py (helpers del episodio), sc1.py … scN.py (escenas por trozos), tail.py (ensamblado)
D="${1:?carpeta de trozos}"; P="${2:?carpeta del proyecto}"; OUT="$P/tools/build.py"
cat "$D"/head.py > "$OUT"
for f in $(ls "$D"/helpers*.py 2>/dev/null | sort -V); do cat "$f" >> "$OUT"; done
for f in $(ls "$D"/sc*.py 2>/dev/null | sort -V); do cat "$f" >> "$OUT"; done
cat "$D"/tail.py >> "$OUT"
python3 -c "import ast;ast.parse(open('$OUT').read());print('build.py sintaxis OK', sum(1 for _ in open('$OUT')), 'líneas')"
