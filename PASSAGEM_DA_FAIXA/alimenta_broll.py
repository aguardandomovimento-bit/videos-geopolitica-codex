r"""(usuario 22/11) ALIMENTA B-ROLL POR DEMANDA: o montar_janela.py acusa 'DEMANDA B-ROLL tema X' quando a fala cita um tema e broll\<tema>\ tem poucos clipes.
uso (venv-whisper): python ferramentas\alimenta_broll.py <tema> <id_instagram1> [<id2> ...]   (ids = lista da busca do Instagram no Chrome, como ig_busca.py; busca sugerida: palavra do tema)
Baixa cada reel (yt-dlp, post publico), corta 5 s no MEIO em 1080x1920 sem audio e grava broll\<tema>\ig_<id>.mp4. Nada e apagado."""
import os, sys, subprocess, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
tema = sys.argv[1]; ids = sys.argv[2:]; D = os.path.join('broll', tema); os.makedirs(D, exist_ok=True); T = os.path.join('extrair', '_trabalho', 'broll_tmp'); os.makedirs(T, exist_ok=True); ok = 0
for i in ids:
    dst = os.path.join(D, f'ig_{i}.mp4')
    if os.path.exists(dst): continue
    r = subprocess.run([sys.executable, '-m', 'yt_dlp', '-q', '--no-warnings', '--no-playlist', '--max-filesize', '80M', '-f', 'bv*[height<=1080][ext=mp4]/b[ext=mp4]/b', '-o', os.path.join(T, f'{i}.%(ext)s'), f'https://www.instagram.com/reel/{i}/'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    fs = glob.glob(os.path.join(T, f'{i}.*'))
    if not fs: print('sem video', i, (r.stderr or '')[-80:].strip(), flush=True); continue
    src = fs[0]; d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout or 0)
    ss = max(0.0, d / 2 - 2.5)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{ss:.2f}', '-t', '5', '-i', src, '-an', '-vf', 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', dst], check=False)
    if os.path.exists(dst): ok += 1; print('ok', dst, flush=True)
    os.remove(src) if os.path.exists(src) else None
print(f'b-roll {tema}: +{ok}; total {len(glob.glob(os.path.join(D, "*.mp4")))}', flush=True)
