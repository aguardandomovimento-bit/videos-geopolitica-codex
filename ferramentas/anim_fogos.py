r"""Animacao 1080x960 (3 s, 30 fps) para a lacuna de baixo da abertura: foguetes subindo + fogos de artificio + nome pulsando. (VESPER 09/11)
uso: python anim_fogos.py <saida.mp4> <NOME> [seed]"""
import sys, subprocess, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
out, nome = sys.argv[1], sys.argv[2]; seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
W, H, FPS, D = 1080, 960, 30, 3.0
R = random.Random(seed)
STK = None
import os
_sp = os.path.join('banco_novo', '_adesivos2', nome.lower().replace(' ', '_') + '.png')
if os.environ.get('ADESIVO') == '1' and os.path.exists(_sp): STK = Image.open(_sp).convert('RGBA')
CORES = [(255, 60, 90), (0, 229, 255), (255, 200, 0), (124, 77, 255), (80, 255, 140), (255, 120, 0)]
yy = np.linspace(0, 1, H)[:, None, None]
c0 = np.array(R.choice([(8, 12, 48), (20, 6, 50), (4, 30, 40), (40, 8, 20)]), float); c1 = c0 * 0.45
fundo = (c0 * (1 - yy) + c1 * yy) * np.ones((1, W, 1))
FOTO = os.environ.get('FOTO'); BG = FG = None
if FOTO and os.path.exists(FOTO):  # PARALLAX 2.5D (VESPER 09/11): fundo desfocado em camada lenta + pessoa recortada (sem contorno) em camada propria que cresce/desloca
    from rembg import remove; import io
    from PIL import ImageFilter
    im0 = Image.open(FOTO).convert('RGB'); sc = max(W * 1.3 / im0.width, H * 1.3 / im0.height)
    BG = np.array(im0.resize((int(im0.width * sc), int(im0.height * sc))).filter(ImageFilter.GaussianBlur(18)), float) * 0.55 + np.array(c0) * 0.6
    cut = Image.open(io.BytesIO(remove(open(FOTO, 'rb').read()))).convert('RGBA'); cut = cut.crop(cut.getbbox())
    a_ = cut.split()[3].filter(ImageFilter.GaussianBlur(1.2)); cut.putalpha(a_); FG = cut
# foguetes: x, inicio, tempo de voo, altura do estouro, cor
fog = []
for k in range(7):
    t0 = 0.0 + k * 0.2 + R.uniform(0, 0.08); fog.append(dict(x=R.choice([R.randint(80, 330), R.randint(750, 1000)]), t0=t0, v=R.uniform(0.35, 0.5), ya=R.randint(160, 520), cor=R.choice(CORES), n=R.randint(36, 60)))
fonte = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 150)
# camada de texto fixa
def texto(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    esc = 1 + 0.06 * math.sin(t * 7)
    f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', int(150 * esc)); tx = nome.upper()[:14]
    b = d.textbbox((0, 0), tx, font=f); x = (W - (b[2] - b[0])) / 2; y = ((H - 190 - (b[3] - b[1]) / 2) if FG is not None else ((H - (b[3] - b[1])) / 2)) - b[1] + 12 * math.sin(t * 7)
    d.text((x, y), tx, font=f, fill=(255, 255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0, 255))
    return np.array(im)
cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', out]
pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
Y, X = np.mgrid[0:H, 0:W]
# (ALBA 10/11, pedido do usuario) ATRATIVOS variaveis por video (sorteio pelo seed): confete, brilhos, anel (onda), neon (borda)
# 13/11: 'flash' REMOVIDO do sorteio (usuario proibiu flash; real216 saiu com flash). So volta com EXTRAS=... explicito.
_RV = random.Random(seed * 7 + 3); _EXTRAS = _RV.sample(['confete', 'brilhos', 'anel', 'neon'], _RV.choice([2, 3])); _EXTRAS = os.environ['EXTRAS'].split(',') if os.environ.get('EXTRAS') else _EXTRAS
print('extras:', _EXTRAS, flush=True)
_CF = [(_RV.randint(20, W - 20), _RV.uniform(0, 1.2), _RV.uniform(260, 520), _RV.choice(CORES), _RV.randint(8, 16)) for _ in range(70)]
_BR = [(_RV.randint(60, W - 60), _RV.randint(60, H - 60), _RV.uniform(0, 6.3), _RV.choice(CORES)) for _ in range(16)]
_NEON = _RV.choice(CORES)
for i in range(int(D * FPS)):
    t = i / FPS; lum = np.zeros((H, W, 3), float)
    def ponto(x, y, cor, r=4, a=1.0):
        x, y = int(x), int(y)
        if 0 <= x < W and 0 <= y < H:
            r = r + 3; y0, y1, x0, x1 = max(0, y - r), min(H, y + r + 1), max(0, x - r), min(W, x + r + 1)
            yy_, xx_ = np.mgrid[y0:y1, x0:x1]; k_ = np.clip(1 - np.hypot(yy_ - y, xx_ - x) / r, 0, 1) ** 1.6
            lum[y0:y1, x0:x1] += k_[:, :, None] * np.array(cor, float) * a * 1.4
    for f in fog:
        dt = t - f['t0']
        if dt < 0: continue
        tv = f['v']
        if dt < tv:  # sobe com rastro
            p = dt / tv; y = H - (H - f['ya']) * (1 - (1 - p) ** 2)
            for s in range(10):
                pp = max(0, p - s * 0.012); yv = H - (H - f['ya']) * (1 - (1 - pp) ** 2)
                ponto(f['x'] + R.uniform(-2, 2), yv + R.uniform(0, 6), (255, 190, 90), 3, 1 - s / 11)
            ponto(f['x'], y, (255, 255, 255), 5)
        else:  # estoura: particulas radiais com gravidade e fade
            e = dt - tv
            if e > 1.5: continue
            rr = random.Random(int(f['x'] * 7 + f['t0'] * 100))
            for k in range(f['n'] * 2):
                ang = 2 * math.pi * k / (f['n'] * 2) + rr.uniform(-0.05, 0.05); sp = rr.uniform(160, 330)
                px = f['x'] + math.cos(ang) * sp * e; py = f['ya'] + math.sin(ang) * sp * e + 160 * e * e
                ponto(px, py, f['cor'], 4, max(0, 1 - e / 1.5))
    if 'brilhos' in _EXTRAS:
        for bx, by, ph, bc in _BR: ponto(bx, by, bc, int(5 + 5 * max(0, math.sin(t * 6 + ph))), 0.5 + 0.5 * max(0, math.sin(t * 6 + ph)))
    if 'anel' in _EXTRAS:
        for q in (0.0, 0.9, 1.8):
            rt = t - q
            if 0 < rt < 1.1: lum += (np.abs(np.hypot(X - W / 2, Y - H / 2) - 1300 * rt) < 9)[:, :, None] * np.array(_NEON, float) * (1 - rt / 1.1) * 1.2
    # brilho suave (blur barato por soma deslocada)
    glow = lum.copy()
    for dx, dy in ((-14, 0), (14, 0), (0, -14), (0, 14), (-8, -8), (8, 8), (-8, 8), (8, -8)): glow += 0.22 * np.roll(lum, (dy, dx), (0, 1))
    if BG is not None:
        ox = int((BG.shape[1] - W) / 2 + 60 * (t / D - 0.5)); oy = int((BG.shape[0] - H) / 2 - 30 * (t / D - 0.5)); base = BG[oy:oy + H, ox:ox + W]
    else: base = fundo
    frame = np.clip(base + glow, 0, 255)
    if 'flash' in _EXTRAS:
        for q in (0.0, 1.5):
            if 0 <= t - q < 0.14: frame = np.clip(frame + 140 * (1 - (t - q) / 0.14), 0, 255)
    if 'confete' in _EXTRAS:
        for cx, c0_, cv, cc, cs in _CF:
            cy_ = int((t - c0_) * cv - 30)
            if 0 <= cy_ < H - cs and t >= c0_: frame[cy_:cy_ + cs, max(0, cx + int(14 * math.sin(t * 5 + cx))):max(0, cx + int(14 * math.sin(t * 5 + cx))) + cs] = cc
    if 'neon' in _EXTRAS:
        _k = 0.55 + 0.45 * math.sin(t * 9); _bd = np.zeros((H, W), bool); _bd[:16, :] = _bd[-16:, :] = True; _bd[:, :16] = _bd[:, -16:] = True; frame[_bd] = np.array(_NEON, float) * _k + frame[_bd] * (1 - _k) * 0.3
    if FG is not None:  # pessoa na frente dos fogos de fundo: cresce 8% e desliza em sentido oposto ao fundo
        fh = int(max(H * 0.95, min(0.85 * W * FG.height / FG.width, H * 1.6)) * (1 + 0.08 * t / D)); fw = int(FG.width * fh / FG.height); st = FG.resize((fw, fh)); sx = (W - fw) // 2 - int(40 * (t / D - 0.5)); sy = 25 if fh > H else H - fh + 40  # pessoa GRANDE: >=85% da largura (corpo cortado embaixo, cabeca sempre visivel)
        im = Image.fromarray(frame.astype(np.uint8)).convert('RGBA'); im.alpha_composite(st, (max(0, sx) if sx >= 0 else 0, max(0, sy))) if False else im.paste(st, (sx, sy), st); frame = np.array(im.convert('RGB'), float)
    if STK is not None:
        sc = (700 / STK.height) * (1 + 0.04 * math.sin(t * 6)); st = STK.resize((int(STK.width * sc), int(STK.height * sc)))
        im = Image.fromarray(frame.astype(np.uint8)).convert('RGBA'); sx = (W - st.width) // 2; sy = H - st.height + 30 + int(14 * abs(math.sin(t * 5))) - (int(240 * max(0, 1 - t / 0.35) ** 2))
        im.alpha_composite(st, (sx, sy)) if sy >= 0 else None; frame = np.array(im.convert('RGB'), float)
    tx = texto(t); a = tx[:, :, 3:4] / 255.0; frame = frame * (1 - a) + tx[:, :, :3] * a
    pr.stdin.write(frame.astype(np.uint8).tobytes())
pr.stdin.close(); pr.wait()
