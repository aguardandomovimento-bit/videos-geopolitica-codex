r"""B-roll por TEMA pedido pelo audio: Pixabay (API) -> takes de 2 s 1080x1920 em banco_novo\<tema>\ (so ffmpeg, sem OCR; leve).
uso (venv-whisper): python ferramentas\broll_tema.py <tema> "<busca1>" ["<busca2>" ...] [--n 3] [--takes 6]"""
import os, sys, json, glob, subprocess, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, 'ferramentas')
from recorte import THREADS
a = sys.argv[1:]; n = 3; tk = 6
if '--n' in a: i = a.index('--n'); n = int(a[i + 1]); del a[i:i + 2]
if '--takes' in a: i = a.index('--takes'); tk = int(a[i + 1]); del a[i:i + 2]
tema, buscas = a[0], a[1:]
import cv2, numpy as np
MIN_BRILHO, MIN_NITIDEZ = 55, 20
key = [l.split('=', 1)[1].strip() for l in open('.env') if l.startswith('PIXABAY_API_KEY')][0]
IN = os.path.join('banco_novo', '_entrada', tema); OUT = os.path.join('banco_novo', tema); os.makedirs(IN, exist_ok=True); os.makedirs(OUT, exist_ok=True)
tot = 0
for q in buscas:
    u = 'https://pixabay.com/api/videos/?' + urllib.parse.urlencode({'key': key, 'q': q, 'per_page': 20, 'safesearch': 'true'})
    hits = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'videos-geopolitica/1.0'}), timeout=30))['hits']
    hits = [h for h in hits if 8 <= h['duration'] <= 90][:n]
    for h in hits:
        v = h['videos'].get('large') or h['videos'].get('medium'); f = os.path.join(IN, f"{tema}_{h['id']}.mp4")
        if not os.path.exists(f):
            open(f, 'wb').write(urllib.request.urlopen(urllib.request.Request(v['url'], headers={'User-Agent': 'videos-geopolitica/1.0 (uso pessoal; Pixabay API)'}), timeout=120).read())
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0)
        for k in range(tk):
            t0 = 0.5 + k * max((d - 3.0) / max(tk, 1), 1.0)
            if t0 + 2 > d: break
            o = os.path.join(OUT, f"{tema}_{h['id']}_{k:02d}.mp4")
            if os.path.exists(o): continue
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', THREADS, '-ss', f'{t0:.2f}', '-t', '2', '-i', f, '-an', '-vf', 'scale=-2:1920:flags=lanczos,crop=1080:1920,fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', o], check=True)
            cp = cv2.VideoCapture(o); cp.set(1, 30); ok, fr = cp.read(); cp.release()
            if not ok or fr.mean() < MIN_BRILHO or cv2.Laplacian(fr, cv2.CV_64F).var() < MIN_NITIDEZ:
                os.remove(o); continue  # escuro ou borrado
            tot += 1
print('OK', tema, tot, 'takes')
