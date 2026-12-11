"""Recorte 9:16 inteligente: centraliza no rosto (OpenCV Haar), zoom 1,15-1,3x, sem faixas nem fundo desfocado.
Também aplica o corte de logo (cortes.py) antes."""
import os, subprocess, datetime
import cv2, numpy as np
from cortes import CORTES, perfil_de

# Limite de CPU do ffmpeg: padrão 4 threads; hoje (02/11/2026) 8 a pedido do usuario. Depois de hoje volta a 4 sozinho.
THREADS = '8' if datetime.date.today() <= datetime.date(2026, 11, 2) else '4'
_casc = None


def _cascade():
    global _casc
    if _casc is None:
        _casc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    return _casc


def probe(f):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-show_entries', 'format=duration',
                        '-of', 'default=nw=1', f], capture_output=True, text=True).stdout
    d = dict(l.split('=') for l in o.split())
    return float(d['duration']), int(d['width']), int(d['height'])


def conteudo(src, w, h, dur):
    """Área do vídeo sem as faixas pretas (letterbox) embutidas no próprio clipe: união de 3 amostras do cropdetect."""
    import re
    xs0, ys0, xs1, ys1 = w, h, 0, 0
    achou = False
    for t in (2.0, dur / 2, max(2.0, dur - 3)):
        o = subprocess.run(['ffmpeg', '-threads', THREADS, '-ss', f'{t:.2f}', '-t', '1.5', '-i', src, '-vf', 'cropdetect=limit=20:round=2:reset=0', '-an', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        m = re.findall(r'crop=(\d+):(\d+):(\d+):(\d+)', o)
        if m:
            cw, ch, x, y = map(int, m[-1])
            xs0, ys0, xs1, ys1 = min(xs0, x), min(ys0, y), max(xs1, x + cw), max(ys1, y + ch)
            achou = True
    if not achou:
        return 0, 0, w, h
    cw, ch = (xs1 - xs0) // 2 * 2, (ys1 - ys0) // 2 * 2
    if cw * ch >= 0.93 * w * h:  # sem faixas relevantes
        return 0, 0, w, h
    return xs0, ys0, cw, ch


def regiao(clipe, w, h, src=None, dur=None):
    """Região útil (x0,y0,rw,rh): área sem faixas pretas, depois do corte de logo."""
    bx, by, bw, bh = conteudo(src, w, h, dur) if src else (0, 0, w, h)
    c = CORTES.get(perfil_de(clipe))
    if c:
        lado, f = c
        lw, lh = int(w * (1 - f)) // 2 * 2, int(h * (1 - f)) // 2 * 2
        lx, ly = (w - lw) // 2, (int(h * f) if lado == 'top' else 0)
        x0, y0 = max(bx, lx), max(by, ly)
        x1, y1 = min(bx + bw, lx + lw), min(by + bh, ly + lh)
        bx, by, bw, bh = x0, y0, (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
    return bx, by, bw, bh


def acha_rosto(src, t, reg):
    """Retorna (cx, cy, fw, fh) do maior rosto em coordenadas do arquivo de origem, ou None."""
    x0, y0, rw, rh = reg
    vf = f'crop={rw}:{rh}:{x0}:{y0},scale=640:-2'
    o = subprocess.run(['ffmpeg', '-v', 'error', '-threads', THREADS, '-ss', f'{t:.2f}', '-i', src, '-vf', vf, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                       capture_output=True).stdout
    im = cv2.imdecode(np.frombuffer(o, np.uint8), 0) if o else None
    if im is None:
        return None
    r = _cascade().detectMultiScale(im, 1.1, 5, minSize=(40, 40))
    if len(r) == 0:
        return None
    fx, fy, fw, fh = max(r, key=lambda b: b[2] * b[3])
    k = rw / im.shape[1]
    return x0 + (fx + fw / 2) * k, y0 + (fy + fh / 2) * k, fw * k, fh * k


def caixa(reg, face, z, asp=9 / 16):
    """Caixa de recorte 9:16 (x,y,w,h) dentro da região, com zoom z, centrada no rosto (ou no centro)."""
    x0, y0, rw, rh = reg
    if rw / rh > asp:
        bh = rh; bw = bh * asp
    else:
        bw = rw; bh = bw / asp
    cw, ch = bw / z, bh / z
    if face:
        cx, cy = face[0], face[1] + 0.08 * ch  # rosto um pouco acima do centro
    else:
        cx, cy = x0 + rw / 2, y0 + rh / 2
    x = min(max(cx - cw / 2, x0), x0 + rw - cw)
    y = min(max(cy - ch / 2, y0), y0 + rh - ch)
    ev = lambda v: int(v) // 2 * 2
    return ev(x), ev(y), ev(cw), ev(ch)


def filtro(cx, ow=1080, oh=1920):
    x, y, w, h = cx
    return f'crop={w}:{h}:{x}:{y},scale={ow}:{oh}:flags=lanczos,setsar=1'
