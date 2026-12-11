r"""(13/11 noite) Reforca a TRILHA ja embutida (montagem a 0,35 ficou no limite do portao: dif 0,10 dB < 0,12). Mistura de novo a MESMA trilha do video
(musica\_trilhas_usadas.csv), alinhada em t=0 e com os mesmos fades, a +EXTRA (padrao 0,15 -> ~0,5, nivel dos aprovados de 13/11). Video copiado sem recodificar.
uso: python ferramentas\reforca_trilha.py N [N ...]   (EXTRA=0.15). Backup: extrair\_trabalho\_backup_pre_reforco_trilha\."""
import os, sys, csv, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
EX = float(os.environ.get('EXTRA', '0.15')); BK = 'extrair/_trabalho/_backup_pre_reforco_trilha'; os.makedirs(BK, exist_ok=True)
reg = {r[0]: r[1] for r in csv.reader(open('musica/_trilhas_usadas.csv', encoding='utf-8')) if len(r) > 1}
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())
for n in sys.argv[1:]:
    nome = n if n.startswith('real') else 'real' + n; src = f'extrair/postar/v3_{nome}.mp4'; tri = f"musica/{reg.get(nome, 'trilha_1.mp3')}"; d = dur(src); tmp = src[:-4] + '_trtmp.mp4'
    af = f"[1:a]volume={EX},afade=t=in:d=1.5,afade=t=out:st={max(d - 2.5, 1):.2f}:d=2.5[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]"
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-stream_loop', '-1', '-i', tri, '-filter_complex', af, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{d:.2f}', '-movflags', '+faststart', tmp], capture_output=True, text=True)
    if r.returncode or abs(dur(tmp) - d) > 0.3: print(nome, 'FALHOU', r.stderr[-300:]); continue
    shutil.copy2(src, os.path.join(BK, os.path.basename(src))); os.replace(tmp, src); print(nome, 'trilha reforcada', tri, f'+{EX}')
