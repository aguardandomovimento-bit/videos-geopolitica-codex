r"""Overlay transparente 1080x960 de FOGOS DE ARTIFICIO (parte de baixo da intro; usuario 18/11). uso: python fogos_overlay.py saida.mov [dur=2.25] [seed]"""
import sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; dur = float(sys.argv[2]) if len(sys.argv) > 2 else 2.25; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
rng = random.Random(seed); FPS = 30; W, H = 1080, 960; N = int(dur * FPS)
CORES = [(255, 214, 0), (255, 60, 60), (80, 200, 255), (255, 255, 255), (255, 120, 220), (120, 255, 140)]
bursts = []
for i in range(9):
    t0 = 0.05 + i * (dur - 0.7) / 8 + rng.uniform(-0.08, 0.08)
    cx, cy = rng.choice([rng.randint(90, 330), rng.randint(750, 990), rng.randint(380, 700)]), rng.randint(130, 560)
    cor = rng.choice(CORES); n = rng.randint(60, 90); v = rng.uniform(330, 480)
    parts = [(rng.uniform(0, 2 * math.pi), v * rng.uniform(0.45, 1.0)) for _ in range(n)]
    bursts.append((t0, cx, cy, cor, parts))
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'png', '-pix_fmt', 'rgba', out], stdin=subprocess.PIPE)
for f in range(N):
    t = f / FPS; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for t0, cx, cy, cor, parts in bursts:
        a = t - t0
        if a < 0 or a > 0.95: continue
        life = 1 - a / 0.95
        for ang, v in parts:
            x = cx + math.cos(ang) * v * a * (1 - 0.35 * a); y = cy + math.sin(ang) * v * a * (1 - 0.35 * a) + 260 * a * a
            r = max(3, int(12 * life)); al = int(255 * life)
            d.ellipse((x - r, y - r, x + r, y + r), fill=cor + (al,))
            xt = x - math.cos(ang) * v * 0.03; yt = y - math.sin(ang) * v * 0.03
            d.line((xt, yt, x, y), fill=cor + (int(al * 0.6),), width=max(1, r // 2))
    im = Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(5)), im)
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
