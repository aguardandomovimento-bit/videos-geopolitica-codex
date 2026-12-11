r"""(usuario 16/11) Ingere os videos da pasta G:\Meu Drive\Áudios no BANCO DE AUDIOS (como o vapo, mas de arquivos): numera acima de tudo, copia p/ modelos\audios_novos\realN.mp4, extrai audios\realN_orig.mp3 + realN.mp3, transcreve, registra em extrair\_vapo.txt e em extrair\_trabalho\audios_drive_16-11.csv (hash->realN).
NAO apaga nem move nada do Drive. Pula o que ja esta no CSV. uso (venv-whisper): python ferramentas\ingere_audios_drive.py"""
import os, sys, re, json, glob, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
SRC = r'G:\Meu Drive\Áudios'; AN = 'modelos/audios_novos'; CSV = 'extrair/_trabalho/audios_drive_16-11.csv'
os.makedirs(AN, exist_ok=True); os.makedirs('extrair/_trabalho', exist_ok=True)
ja = set(l.split(';')[0] for l in open(CSV, encoding='utf-8')) if os.path.exists(CSV) else set()
nums = [int(m.group(1)) for f in glob.glob(AN + '/real*.mp4') + glob.glob('audios/real*') + glob.glob('extrair/_audio/real*') + glob.glob('textos/real*') + glob.glob('extrair/postar/*real*.mp4')
        for m in [re.search(r'real(\d+)', os.path.basename(f))] if m]; n = max(nums) + 1
ns = []
for f in sorted(glob.glob(SRC + '/*.mp4')):
    h = os.path.basename(f)
    if h in ja: continue
    dst = f'{AN}/real{n}.mp4'; shutil.copy(f, dst)
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', dst, '-vn', '-ac', '1', '-ar', '44100', '-af', 'volume=-8dB,adeclip=threshold=25:window=55:overlap=75,loudnorm=I=-17:TP=-2:LRA=9', '-c:a', 'libmp3lame', '-b:a', '160k', f'audios/real{n}_orig.mp3'])
    if r.returncode or not os.path.exists(f'audios/real{n}_orig.mp3'): print('FALHOU', h); continue
    shutil.copy(f'audios/real{n}_orig.mp3', f'audios/real{n}.mp3'); ns.append((n, h))
    open(CSV, 'a', encoding='utf-8').write(f'{h};real{n}\n'); n += 1
print('copiados', len(ns), flush=True)
for i in range(0, len(ns), 4):
    subprocess.run([sys.executable, 'ferramentas/transcrever.py'] + [f'audios/real{k}_orig.mp3' for k, _ in ns[i:i + 4]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for k, h in ns:
    try: d = json.load(open(f'extrair/_audio/real{k}_orig.json', encoding='utf-8')); txt = ' '.join(w['w'] for w in d['words'][:14]); dur = d['q']['duracao']
    except Exception: txt, dur = '(sem transcricao)', 0
    open('extrair/_vapo.txt', 'a', encoding='utf-8').write(f'real{k}\tdrive:{h}\t{dur:.0f}s\t{txt}\n'); print(f'real{k} {dur:.0f}s {txt}', flush=True)
print('INGERE FIM', len(ns))
