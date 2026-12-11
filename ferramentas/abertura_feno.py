r"""Abertura estilo @fenofuturo1: 3 cortes de 1 palavra gigante + recorte (rembg) do personagem entrando em zoom.
uso: venv-whisper python ferramentas\abertura_feno.py <nome> <pasta_pessoa> "P1" "P2" "P3" [indice_take]
saida: animacoes\out_<nome>_ab.mp4 (1080x1920, 30fps, ~2,25 s, sem audio). Depois: polir.py <nome> --intro animacoes\out_<nome>_ab.mp4"""
import os, sys, csv, subprocess, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sys.path.insert(0, 'ferramentas')
from recorte import THREADS
nome, pessoa, words = sys.argv[1], sys.argv[2], sys.argv[3:6]
idx = int(sys.argv[6]) if len(sys.argv) > 6 else 0
W = os.path.join(ROOT, 'extrair', '_trabalho', 'abertura_' + nome); os.makedirs(W, exist_ok=True)
rows = [x for x in csv.DictReader(open('banco/banco.csv', encoding='utf8')) if x['pasta'] == pessoa and x['categoria'] != 'tolerante' and x['rosto_tam']]
rows.sort(key=lambda x: -float(x['rosto_tam']))
cand = [x for x in rows if 0.25 <= float(x['rosto_tam']) <= 0.55] or rows
take = cand[idx % len(cand)]['take']
src = next((os.path.join(d, f) for d, _, fs in os.walk(os.path.join('banco', pessoa)) for f in fs if f == take + '.mp4'), None)
frame, cut = os.path.join(W, 'f.jpg'), os.path.join(W, 'cut.png')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '0.8', '-i', src, '-frames:v', '1', frame], check=True)
from rembg import remove
open(cut, 'wb').write(remove(open(frame, 'rb').read()))
cores = ['0x7a0a0a', '0x0b1d3a', '0x111111']
FONT = 'C\:/Windows/Fonts/ariblk.ttf'
segs = []
for i, w in enumerate(words):
    tf = os.path.join(W, f't{i}.txt'); open(tf, 'w', encoding='utf8').write(w.upper())
    out = os.path.join(W, f's{i}.mp4'); d = 0.75; lado = -1 if i % 2 == 0 else 1
    fc = (f"[1:v]scale=w='980*(1+0.2*t/{d})':h=-1:eval=frame[p];"
          f"[0:v][p]overlay=x='(W-w)/2+(1-min(t/0.22,1))*{lado}*1000':y='H-h+120*(t/{d})':eval=frame,"
          f"drawtext=fontfile='{FONT}':textfile='{tf.replace(chr(92), '/').replace(':', chr(92) + ':')}':fontsize=200:fontcolor=white:borderw=12:bordercolor=black:"
          f"x=(w-text_w)/2:y=300+40*sin(t*12),format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', THREADS, '-f', 'lavfi', '-i', f'color=c={cores[i % 3]}:s=1080x1920:d={d}:r=30',
                    '-loop', '1', '-t', str(d), '-i', cut, '-filter_complex', fc, '-t', str(d), '-r', '30', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-an', out], check=True)
    segs.append(out)
lst = os.path.join(W, 'lista.txt'); open(lst, 'w').write(''.join(f"file '{s.replace(chr(92), '/')}'\n" for s in segs))
fin = os.path.join(ROOT, 'animacoes', f'out_{nome}_ab.mp4')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', fin], check=True)
print('OK', fin, take)
