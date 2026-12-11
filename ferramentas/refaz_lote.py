r"""(Opus 14/11) REFAZ a montagem de videos ja narrados (mesmo realN, mesmo audio, mesma trilha): montar_personagem + finaliza. Usado depois do filtro de rosto.
uso: python ferramentas\refaz_lote.py real242:trump real243:lula ...   (PAD=1 poe 0,5 s de folga no audio antes)"""
import os, sys, subprocess, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe'); E = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
LOG = 'extrair/_trabalho/lote42/refaz.log'
for a in sys.argv[1:]:
    n, p = a.split(':'); t0 = time.time()
    if os.environ.get('PAD') == '1' or n in os.environ.get('PADN', '').split(','):
        au = f'audios/{n}.mp3'; t = au[:-4] + '_pad.mp3'
        if subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', au, '-af', 'apad=pad_dur=0.5', '-c:a', 'libmp3lame', '-q:a', '2', t]).returncode == 0: os.replace(t, au)
    if os.environ.get('NOVO', '1') == '1':   # cursor NOVO: apaga a 'run' deste video no seq_personagem -> takes ainda nao usados por ninguem (evita repeticao cruzada)
        import json; sf = 'extrair/seq_personagem.json'; st = json.load(open(sf, encoding='utf-8'))
        st['run'] = {k: v for k, v in st.get('run', {}).items() if not k.startswith(n + '|')}; json.dump(st, open(sf, 'w', encoding='utf-8'))
    v3 = f'extrair/postar/v3_{n}.mp4'; bk = f'extrair/_trabalho/lote42/v1_backup/v3_{n}.mp4'   # versao antiga GUARDADA (copia) antes de sobrescrever: nada se perde
    if os.path.exists(v3) and not os.path.exists(bk): os.makedirs(os.path.dirname(bk), exist_ok=True); import shutil; shutil.copy2(v3, bk)
    env = {**E, 'FORCE': '1'}; env = {**env, 'CURTO': '1'} if os.path.exists(f'extrair/_trabalho/lote42/curto_{n}') else env
    r = subprocess.run([PY, '-u', '-W', 'ignore', 'ferramentas/montar_personagem.py', n, p], env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    ok = r.returncode == 0
    if ok: r2 = subprocess.run([PY, '-u', 'ferramentas/finaliza.py', n[4:]], env=E, capture_output=True, text=True, encoding='utf-8', errors='replace'); ok = r2.returncode == 0
    fr = [l for l in r.stdout.splitlines() if 'filtro rosto' in l or 'ALERTA' in l or 'SUJA' in l]
    s = f"{time.strftime('%H:%M:%S')} {n} {p} {'OK' if ok else 'FALHOU'} {time.time() - t0:.0f}s {' | '.join(fr)[:200]}" + ('' if ok else ' ' + (r.stdout + r.stderr)[-300:])
    open(LOG, 'a', encoding='utf-8').write(s + '\n'); print(s, flush=True)
