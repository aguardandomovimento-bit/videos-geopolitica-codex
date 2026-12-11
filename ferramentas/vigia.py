r"""Vigia: prints e gravações de tela do PC para acompanhar à distância (pasta G:\Meu Drive\vigia, Drive do Samuel).
uso: vigia.py print [legenda]        -> 1 print da tela inteira
     vigia.py gravar <segundos> [legenda] -> grava a tela (10 fps, 1280 px, sem áudio)
     vigia.py nota <texto>           -> acrescenta linha em status.txt (o que estou fazendo)
Arquivos: vigia_AAAAMMDD_HHMMSS[_legenda].png/mp4. Só uso quando estou trabalhando na máquina; apago os mais velhos que 3 dias."""
import os, sys, subprocess, time, glob
DIR = r'G:\Meu Drive\vigia'
os.makedirs(DIR, exist_ok=True)
ts = time.strftime('%Y%m%d_%H%M%S')
a = sys.argv[1:]
if not a:
    sys.exit(__doc__)
for f in glob.glob(DIR + r'\vigia_*'):
    if time.time() - os.path.getmtime(f) > 3 * 86400:
        os.remove(f)
if a[0] == 'nota':
    open(DIR + r'\status.txt', 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M ') + ' '.join(a[1:]) + '\n')
elif a[0] == 'print':
    leg = ('_' + a[1].replace(' ', '_')) if len(a) > 1 else ''
    out = os.path.join(DIR, f'vigia_{ts}{leg}.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'gdigrab', '-i', 'desktop', '-frames:v', '1', out])
    print(out)
elif a[0] == 'gravar':
    leg = ('_' + a[2].replace(' ', '_')) if len(a) > 2 else ''
    out = os.path.join(DIR, f'vigia_{ts}{leg}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'gdigrab', '-framerate', '10', '-t', a[1], '-i', 'desktop', '-vf', 'scale=1280:-2', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28', '-pix_fmt', 'yuv420p', out])
    print(out)
