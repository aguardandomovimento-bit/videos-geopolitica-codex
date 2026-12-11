#!/bin/bash
# uso: baixa_pasta.sh <pasta> <ids...>  -> baixa IG, depois pos_download (rosto+peneira+troca 1x1)
cd /c/Users/namor/videos-geopolitica; P=$1; shift
PY=ferramentas/.venv-whisper/Scripts/python.exe
A=$(ls banco_novo/$P/*.mp4 2>/dev/null | wc -l)
PORVID=1 PYTHONIOENCODING=utf-8 $PY ferramentas/ig_busca.py baixar $P "$@" 2>&1 | tail -15
B=$(ls banco_novo/$P/*.mp4 2>/dev/null | wc -l); N=$((B-A)); echo "novos: $N"
[ $N -gt 0 ] && MIN_FICAM=$A PYTHONIOENCODING=utf-8 $PY ferramentas/pos_download.py $P $([ $A -eq 0 ] && echo 0 || echo $N) 2>&1 | tail -20
echo "FIM $P: $(ls banco_novo/$P/*.mp4 | wc -l) takes"
