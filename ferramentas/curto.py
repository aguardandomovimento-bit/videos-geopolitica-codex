r"""Curtinho (<= 30 s) com voz Bill acelerada: voz.py (speed 1,2) -> atempo 1,1 (tempos/1,1) -> montar_novo voz -> polir (MIN_TOTAL=0, TARJA=1).
uso: ferramentas\.venv-whisper\Scripts\python.exe ferramentas\curto.py <nome>   (textos\<nome>.txt e _postagem.txt prontos)"""
import sys, os, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
n = sys.argv[1]; PY = sys.executable; BILL = 'pqHfZKP75CvOlQylNhV4'
env = dict(os.environ, MIN_TOTAL='0', TARJA='1', PYTHONIOENCODING='utf-8')
subprocess.run([PY, 'ferramentas/voz.py', n, BILL], check=True, env=env)
mp3 = f'audios/{n}.mp3'; tmp = f'audios/_{n}_orig.mp3'
os.replace(mp3, tmp)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-filter:a', 'atempo=1.1', '-b:a', '128k', mp3], check=True)
j = f'extrair/_audio/{n}.json'; d = json.load(open(j, encoding='utf-8'))
for w in d['words'] + d['segs']:
    w['s'] = round(w['s'] / 1.1, 3); w['e'] = round(w['e'] / 1.1, 3)
d['q']['duracao'] = round(d['q']['duracao'] / 1.1, 2)
json.dump(d, open(j, 'w', encoding='utf-8'), ensure_ascii=False)
for f in (f'extrair/_trabalho/{n}.mp4',):
    if os.path.exists(f): os.remove(f)
subprocess.run([PY, 'ferramentas/montar_novo.py', 'voz', '0', n], check=True, env=env)
subprocess.run([PY, 'ferramentas/polir.py', n], check=True, env=env)
