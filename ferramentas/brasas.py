r"""Gera banco_novo\_efeitos\brasas.mp4: particulas douradas subindo (fundo preto, 540x960, 30 fps, 80 s) para blend 'screen' sutil sobre o video."""
import os, subprocess, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
o = 'banco_novo/_efeitos/brasas.mp4'
if os.path.exists(o): raise SystemExit('ja existe')
os.makedirs('banco_novo/_efeitos', exist_ok=True)
W, H, FPS, D = 540, 960, 30, 80; rng = np.random.default_rng(7); N = 70
x = rng.uniform(0, W, N); y = rng.uniform(0, H, N); v = rng.uniform(25, 85, N); r = rng.uniform(1.0, 2.6, N); ph = rng.uniform(0, 6.28, N); sw = rng.uniform(8, 30, N)
yy, xx = np.mgrid[0:H, 0:W]
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', o], stdin=subprocess.PIPE)
for f in range(FPS * D):
    t = f / FPS; fr = np.zeros((H, W, 3), np.float32)
    for i in range(N):
        cx = (x[i] + sw[i] * np.sin(t * 0.9 + ph[i])) % W; cy = (y[i] - v[i] * t) % H; b = 0.55 + 0.45 * np.sin(t * 3 + ph[i])
        x0, x1, y0, y1 = int(max(cx - 6, 0)), int(min(cx + 7, W)), int(max(cy - 6, 0)), int(min(cy + 7, H))
        if x1 <= x0 or y1 <= y0: continue
        d2 = (xx[y0:y1, x0:x1] - cx) ** 2 + (yy[y0:y1, x0:x1] - cy) ** 2; g = np.exp(-d2 / (2 * r[i] ** 2)) * b
        fr[y0:y1, x0:x1, 0] += g * 255; fr[y0:y1, x0:x1, 1] += g * 175; fr[y0:y1, x0:x1, 2] += g * 60
    p.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('OK', o)
