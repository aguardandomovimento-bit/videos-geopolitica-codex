r"""(Sonnet 14/11, ordem do usuario) PREPARA video para o FACEBOOK: se for LONGO (> 30,5 s) CORTA ABRUPTAMENTE em 30 s (sem fade; video longo nao performa la). Reencoda 720p e garante < 10 MB (file_upload exige).
Os longos DO USUARIO (gravados por ele) sao a unica excecao: use --inteiro.
uso: python ferramentas\facebook\prepara_fb.py <arquivo.mp4 | realN> [saida.mp4] [--inteiro]
saida padrao: extrair\_trabalho\fb\<nome>_fb.mp4"""
import os, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.chdir(ROOT)
a = [x for x in sys.argv[1:] if not x.startswith('--')]; inteiro = '--inteiro' in sys.argv
src = a[0]
if not os.path.exists(src):
    n = src if src.startswith('real') else 'real' + src
    for c in (f'extrair/postar/v3_{n}.mp4', f'extrair/postar/FACEBOOK_v3_{n}.mp4'):
        if os.path.exists(c): src = c; break
out = a[1] if len(a) > 1 else os.path.join('extrair', '_trabalho', 'fb', os.path.splitext(os.path.basename(src))[0] + '_fb.mp4'); os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip() or 0)
corta = (not inteiro) and d > 30.5
for crf in (26, 28, 30, 32, 35):
    cmd = ['ffmpeg', '-y', '-v', 'error', '-i', src] + (['-t', '30'] if corta else []) + ['-vf', 'scale=720:-2', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True); mb = os.path.getsize(out) / 1e6
    if mb < 9.5: break
print(f'FB pronto: {out} | original {d:.1f}s -> {"CORTADO em 30 s (abrupto)" if corta else "inteiro"} | {mb:.1f} MB (crf {crf})')
