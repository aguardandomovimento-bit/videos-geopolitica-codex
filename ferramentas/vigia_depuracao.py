r"""Vigia (08/11): copia para videos_pra_postar\ todo .mp4 que aparecer em G:\Meu Drive\Depuração depois que o tamanho ficar estavel por 60 s e o ffprobe ler duracao. NAO apaga a origem. Manifesto: videos_pra_postar\_manifesto.txt (nome, tamanho, duracao)."""
import os, time, glob, shutil, subprocess
SRC = os.path.join('G:' + os.sep, 'Meu Drive', 'Depuração'); DST = r'C:\Users\namor\videos-geopolitica\videos_pra_postar'
MAN = os.path.join(DST, '_manifesto.txt'); os.makedirs(DST, exist_ok=True)
feitos = {l.split('|')[0] for l in open(MAN, encoding='utf-8')} if os.path.exists(MAN) else set()
vistos = {}
while True:
    for f in glob.glob(os.path.join(SRC, '*.mp4')):
        n = os.path.basename(f)
        if n in feitos: continue
        try: s = os.path.getsize(f)
        except OSError: continue
        t0, s0 = vistos.get(n, (time.time(), -1))
        if s != s0: vistos[n] = (time.time(), s); continue
        if time.time() - t0 < 60: continue
        d = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip()
        if not d: continue
        try:
            shutil.copy2(f, os.path.join(DST, n))
            if os.path.getsize(os.path.join(DST, n)) != s: os.remove(os.path.join(DST, n)); continue
        except OSError: continue
        open(MAN, 'a', encoding='utf-8').write(f'{n}|{s}|{float(d):.1f}|{time.strftime("%d/%m %H:%M")}\n'); feitos.add(n)
    time.sleep(20)
