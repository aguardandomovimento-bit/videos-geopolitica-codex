r"""(ALBA 10/11) B-ROLL de TEMA do YouTube -> takes de 2 s 1080x1920 em banco_novo\<tema>\ (sem detectar rosto; centro 9:16). Sujeira visual (texto/logo) e TOLERADA; mas CURAR por miniaturas (folha ffmpeg tile) e mover lixo para _descartados.
uso (venv-whisper): python ferramentas\baixa_broll_yt.py <tema> "<busca1>" ["<busca2>" ...] [--por-video 8] [--videos 3]
Brutos em banco_novo\_entrada\ytb_<tema>. Nome dos takes: yt<id>_NN.mp4 (fonte = id do video)."""
import os, sys, glob, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
a = sys.argv[1:]; pv = 8; nv = 3
if '--por-video' in a: i = a.index('--por-video'); pv = int(a[i + 1]); del a[i:i + 2]
if '--videos' in a: i = a.index('--videos'); nv = int(a[i + 1]); del a[i:i + 2]
tema, buscas = a[0], a[1:]; D = os.path.join('banco_novo', '_entrada', 'ytb_' + tema); OUT = os.path.join('banco_novo', tema); os.makedirs(D, exist_ok=True); os.makedirs(OUT, exist_ok=True)
for b in buscas:
    subprocess.run([PY, '-m', 'yt_dlp', '-q', '--no-warnings', '--no-playlist', '--match-filter', 'duration<600 & duration>20', '-f', 'bv*[height<=720][ext=mp4]/bv*[height<=720]', '--max-downloads', str(nv), '-o', os.path.join(D, '%(id)s.%(ext)s'), f'ytsearch{nv + 2}:{b}'], capture_output=True)
feitos = 0
for v in sorted(glob.glob(os.path.join(D, '*.*'))):
    vid = os.path.splitext(os.path.basename(v))[0]
    if glob.glob(os.path.join(OUT, f'yt{vid}_*.mp4')) or v.endswith(('.part', '.ytdl')): continue
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout or 0)
    if d < 12: continue
    ini, fim = d * 0.06, d * 0.94; passo = (fim - ini - 2) / max(pv - 1, 1)
    for k in range(pv):
        t = ini + k * passo
        r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{t:.2f}', '-t', '2', '-i', v, '-vf', 'scale=-2:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', os.path.join(OUT, f'yt{vid}_{k:02d}.mp4')], capture_output=True)
        feitos += r.returncode == 0
print(tema, 'takes novos:', feitos, 'total:', len(glob.glob(os.path.join(OUT, '*.mp4'))), flush=True)
