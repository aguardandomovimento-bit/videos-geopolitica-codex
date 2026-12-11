r"""PALAVRA MESTRE 'VAPO' (usuario 15/11 noite): usuario escreve 'vapo' + link(s) de TikTok => guardar NO BANCO DE AUDIOS o audio do video (sem montar nada).
uso (venv-whisper): python ferramentas\vapo.py <link> [<link> ...]   -> modelos\audios_novos\realN.mp4 (fonte), audios\realN_orig.mp3 + realN.mp3, extrair\_audio\realN_orig.json (transcricao),
registro em extrair\_vapo.txt (N, link, duracao, 1as palavras). Numera acima de TUDO (como bloco_prep). Imprime 'realN dur Ns texto...' (curto)."""
import os, sys, re, json, glob, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
AN = 'modelos/audios_novos'; os.makedirs(AN, exist_ok=True)
links = [a for a in sys.argv[1:] if a.startswith('http')]
nums = [int(m.group(1)) for f in glob.glob(AN + '/real*.mp4') + glob.glob('audios/real*') + glob.glob('extrair/_audio/real*') + glob.glob('textos/real*') + glob.glob('extrair/postar/*real*.mp4')
        for m in [re.search(r'real(\d+)', os.path.basename(f))] if m]; n0 = max(nums) + 1; ns = []
for i, u in enumerate(links):
    n = n0 + i; dst = f'{AN}/real{n}.mp4'
    r = subprocess.run([sys.executable, '-m', 'yt_dlp', '-q', '-o', dst, u], capture_output=True, text=True)
    if not os.path.exists(dst): print('FALHOU', u, (r.stderr or '')[-160:]); continue
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', dst, '-vn', '-ac', '1', '-ar', '44100', '-af', 'volume=-8dB,adeclip=threshold=25:window=55:overlap=75,loudnorm=I=-17:TP=-2:LRA=9', '-c:a', 'libmp3lame', '-b:a', '160k', f'audios/real{n}_orig.mp3'], check=True)
    shutil.copy(f'audios/real{n}_orig.mp3', f'audios/real{n}.mp3'); ns.append((n, u))
if ns: subprocess.run([sys.executable, 'ferramentas/transcrever.py'] + [f'audios/real{n}_orig.mp3' for n, _ in ns], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for n, u in ns:
    try: d = json.load(open(f'extrair/_audio/real{n}_orig.json', encoding='utf-8')); txt = ' '.join(w['w'] for w in d['words'][:14]); dur = d['q']['duracao']
    except Exception: txt, dur = '(sem transcricao)', 0
    open('extrair/_vapo.txt', 'a', encoding='utf-8').write(f'real{n}\t{u}\t{dur:.0f}s\t{txt}\n'); print(f'real{n} {dur:.0f}s {txt}')
