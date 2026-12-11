r"""Folha de contato de qualquer mp4 (quadro a cada 2 s, grade de 8 colunas). Uso: python ferramentas\folha_codex.py <video.mp4> -> <video>_folha.jpg ao lado do video."""
import sys, os, subprocess
v = sys.argv[1]; out = os.path.splitext(v)[0] + '_folha.jpg'
d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.strip() or 0)
n = max(1, int(d // 2)); rows = (n + 7) // 8
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', v, '-vf', f'fps=1/2,scale=135:240,tile=8x{rows}', '-frames:v', '1', '-q:v', '3', out], check=True)
print(out, f'{d:.1f}s')
