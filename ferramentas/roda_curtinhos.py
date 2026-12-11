r"""(14/11 noite) Curtinhos ~30 s (receita do real241): textos\realN.txt curto -> voz_edge.py realN VOZ 30 -> CURTO=1 FORCE=1 montar_personagem.py -> finaliza.py.
Le extrair\_trabalho\lote42\curtinhos.txt (blocos '### pessoa'). Feitos em curtinhos_feitos.txt; lista realN em curtinhos_lista.txt. uso: python ferramentas\roda_curtinhos.py"""
import os, sys, re, glob, hashlib, subprocess, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe'); D = os.path.join('extrair', '_trabalho', 'lote42'); FE = os.path.join(D, 'curtinhos_feitos.txt')
E = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}; EC = {**E, 'CURTO': '1', 'FORCE': '1'}
VOZES = ['pt-BR-AntonioNeural', 'pt-BR-FranciscaNeural', 'pt-BR-ThalitaMultilingualNeural', 'piper-faber', 'piper-cadu', 'piper-jeff', 'piper-edresson']
feitos = set(open(FE, encoding='utf-8').read().split()) if os.path.exists(FE) else set()
def proximo_n():
    ns = [int(m.group(1)) for pat in ('audios/real*.mp3', 'textos/real*.txt*', 'extrair/postar/v3_real*.mp4') for f in glob.glob(pat) for m in [re.search(r'real(\d+)', os.path.basename(f))] if m]
    return max(ns) + 1
def log(s): open(os.path.join(D, 'curtinhos.log'), 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + s + '\n'); print(s, flush=True)
for k, b in enumerate(re.split(r'^### ', open(os.path.join(D, 'curtinhos.txt'), encoding='utf-8').read(), flags=re.M)[1:]):
    pessoa, txt = b.split('\n', 1); pessoa = pessoa.strip(); txt = txt.strip(); h = hashlib.md5(txt.encode()).hexdigest()[:10]
    if h in feitos: continue
    if re.search(r'\d', txt): log('PULADO (numero no texto): ' + pessoa); continue
    n = 'real%d' % proximo_n(); v = VOZES[(k + 3) % len(VOZES)]
    open('textos/%s.txt' % n, 'w', encoding='utf-8', newline='\n').write(txt)
    open('extrair/voz_por_video.csv', 'a', encoding='utf-8').write('%s;%s;%s\n' % (n, v, time.strftime('%d/%m/%Y')))
    ok = True
    for cmd, env in (([PY, '-u', 'ferramentas/voz_edge.py', n, v, '30'], E), ([PY, '-u', '-W', 'ignore', 'ferramentas/montar_personagem.py', n, pessoa], EC), ([PY, '-u', 'ferramentas/finaliza.py', n[4:]], E)):
        r = subprocess.run(cmd, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
        if cmd[2].endswith('voz_edge.py') and r.returncode == 0:   # 0,5 s de folga no fim (A2)
            a = 'audios/%s.mp3' % n; t = a[:-4] + '_pad.mp3'
            if subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', a, '-af', 'apad=pad_dur=0.5', '-c:a', 'libmp3lame', '-q:a', '2', t]).returncode == 0: os.replace(t, a)
        if r.returncode: log('%s %s FALHOU em %s: %s' % (n, pessoa, cmd[3] if len(cmd) > 3 else cmd, (r.stdout + r.stderr)[-300:])); ok = False; break
    if ok:
        open(FE, 'a', encoding='utf-8').write(h + '\n'); open(os.path.join(D, 'curtinhos_lista.txt'), 'a', encoding='utf-8').write(n + ' ' + pessoa + '\n'); log('%s %s CURTINHO OK (%s)' % (n, pessoa, v))
