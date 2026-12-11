r"""MODELO "E SE" MAPA ALTERNATIVO DE GUERRA/INVASAO (usuario 15-16/11: os MELHORES E SE; refs r47-r56 @mapaalternativo; MODELOS_REFERENCIA M10).
Mapa de satelite (Esri, cache dados_mapa\tiles_esri) com CAMERA EM MOVIMENTO entre fases; paises preenchidos com a BANDEIRA ou cor;
territorio conquistado vira VERMELHO como MANCHA QUE SE ESPALHA (circulo crescendo a partir de um ponto); SOLDADINHOS (bolinhas com a bandeira do invasor) marchando;
CARTAO-RETRATO hexagonal do personagem (rosto conferido) com tarja amarela; titulo do topo; legenda 1 palavra (opcional).
Plano json: {"audio", "legenda"?, "fases":[
  {"t":0, "camera":[-60,-12,3.6], "titulo":"E SE O TRUMP INVADISSE O BRASIL?",
   "paises":{"Brazil":"bandeira","United States of America":"bandeira"},           bandeira | vermelho | azul | verde | amarelo | cinza
   "avanco":[{"pais":"Brazil","de":[-60,3],"cor":"vermelho","dur":6}],              mancha crescendo dentro do pais a partir de [lon,lat]
   "soldados":[{"bandeira":"us","de":[-75,20],"para":[-60,-3],"n":6}],              marcham durante a fase
   "cartao":{"p":"trump","nome":"DONALD TRUMP","lado":"esq"} } ]}
  camera = [lon, lat, zoom] (zoom 2 = continente inteiro, 4 = pais, 5.5 = regiao); transicao suave de 1,2 s entre fases.
  Estado dos paises/avancos ACUMULA entre fases (o que ficou vermelho continua vermelho). Bandeiras: animacoes\public\flags\<iso2>.png.
uso (venv-imagem): python ferramentas\e_se_mapa.py plano.json saida.mp4"""
import os, sys, json, glob, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
import mapa_gps as MG
try: from rosto_id import score as _sc, LIM as _L
except Exception: _sc = None
W, H, FPS, ZB = 1080, 1920, 30, 5
PL = json.load(open(sys.argv[1], encoding='utf-8')); OUT = sys.argv[2]; rng = random.Random(hash(OUT) % 9999)
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
D = dur(PL['audio']); FS = sorted(PL['fases'], key=lambda f: f['t'])
ISO = {'Brazil': 'br', 'United States of America': 'us', 'Argentina': 'ar', 'Mexico': 'mx', 'Paraguay': 'py', 'Venezuela': 've', 'Colombia': 'co', 'Peru': 'pe', 'Bolivia': 'bo',
       'Chile': 'cl', 'Uruguay': 'uy', 'Russia': 'ru', 'China': 'cn', 'Ukraine': 'ua', 'Israel': 'il', 'Iran': 'ir', 'France': 'fr', 'Canada': 'ca', 'Cuba': 'cu', 'Ecuador': 'ec',
       'Guyana': 'gy', 'Suriname': 'sr', 'Germany': 'de', 'United Kingdom': 'gb', 'Spain': 'es', 'Portugal': 'pt', 'Italy': 'it', 'Japan': 'jp', 'India': 'in', 'Taiwan': 'tw', 'North Korea': 'kp', 'South Korea': 'kr'}
COR = {'vermelho': (220, 30, 35), 'azul': (40, 110, 230), 'verde': (40, 170, 70), 'amarelo': (250, 200, 30), 'cinza': (120, 120, 120)}
def px(lon, lat, z=ZB):
    n = 256 * 2 ** z; lat = max(-85, min(85, lat)); return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
# ---- paises (topojson world-atlas 50m) ----
TJ = json.load(open('animacoes/node_modules/world-atlas/countries-50m.json', encoding='utf-8')); sc, tr = TJ['transform']['scale'], TJ['transform']['translate']
ARCS = []
for a in TJ['arcs']:
    x = y = 0; pts = []
    for dx, dy in a: x += dx; y += dy; pts.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
    ARCS.append(pts)
def anel(idx):
    pts = []
    for i in idx: seg = ARCS[i] if i >= 0 else ARCS[~i][::-1]; pts += seg[1:] if pts else seg
    return pts
PAIS = {}
for g in TJ['objects']['countries']['geometries']:
    nm = g.get('properties', {}).get('name'); polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']] if g['type'] == 'Polygon' else []
    PAIS[nm] = [[np.array([px(lo, la) for lo, la in anel(r)]) for r in poly] for poly in polys]
# ---- base de satelite (zoom 5) cobrindo todas as cameras ----
cams = [f['camera'] for f in FS if f.get('camera')]
xs, ys = [], []
for lo, la, z in cams:
    cx, cy = px(lo, la); half_w = W / 2 * 2 ** (ZB - z); half_h = H / 2 * 2 ** (ZB - z); xs += [cx - half_w, cx + half_w]; ys += [cy - half_h, cy + half_h]
X0, Y0 = int(max(0, min(xs)) // 256), int(max(0, min(ys)) // 256); X1, Y1 = int(min(256 * 2 ** ZB - 1, max(xs)) // 256), int(min(256 * 2 ** ZB - 1, max(ys)) // 256)
falta = [(ZB, x, y) for x in range(X0, X1 + 1) for y in range(Y0, Y1 + 1) if not os.path.exists(MG.tile_arq(ZB, x, y))]
if falta:
    from concurrent.futures import ThreadPoolExecutor
    print('baixando', len(falta), 'tiles...', flush=True)
    with ThreadPoolExecutor(8) as ex: list(ex.map(MG.baixar_tile, falta))
BASE = Image.new('RGB', ((X1 - X0 + 1) * 256, (Y1 - Y0 + 1) * 256))
for x in range(X0, X1 + 1):
    for y in range(Y0, Y1 + 1): BASE.paste(MG.tile(ZB, x, y), ((x - X0) * 256, (y - Y0) * 256))
BASE = Image.blend(BASE, Image.new('RGB', BASE.size, (10, 30, 70)), 0.18); OX, OY = X0 * 256, Y0 * 256
# ---- camera ----
def ease(a): a = min(max(a, 0), 1); return a * a * (3 - 2 * a)
def camera(t):
    i = max([k for k, f in enumerate(FS) if f['t'] <= t and f.get('camera')] or [0]); c1 = FS[i]['camera']
    prev = [f['camera'] for f in FS[:i] if f.get('camera')]; c0 = prev[-1] if prev else c1; a = ease((t - FS[i]['t']) / 1.2)
    lo, la, z = [c0[k] + (c1[k] - c0[k]) * a for k in range(3)]; z += 0.08 * (t - FS[i]['t']) / 10   # zoom lento continuo
    return lo, la, z
def vista(t):
    lo, la, z = camera(t); cx, cy = px(lo, la); s = 2 ** (z - ZB); ww, hh = W / s, H / s
    x0, y0 = cx - ww / 2 - OX, cy - hh / 2 - OY
    fr = BASE.crop((int(x0), int(y0), int(x0 + ww), int(y0 + hh))).resize((W, H), Image.BILINEAR)
    return fr, (lambda P: (P - (cx - ww / 2, cy - hh / 2)) * (W / ww)), s
# ---- bandeiras / cartao ----
FLAG = {}
def bandeira(iso):
    if iso not in FLAG:
        f = f'animacoes/public/flags/{iso}.png'; FLAG[iso] = Image.open(f).convert('RGB') if os.path.exists(f) else Image.new('RGB', (60, 40), (200, 200, 200))
    return FLAG[iso]
def fonte(s, imp=True):
    for f in (['C:/Windows/Fonts/impact.ttf'] if imp else []) + ['C:/Windows/Fonts/arialbd.ttf']:
        if os.path.exists(f): return ImageFont.truetype(f, s)
FT, FN, FL = fonte(84), fonte(44, False), fonte(86)
CART = {}
def cartao(p, nome):
    if p in CART: return CART[p]
    import cv2
    fs = glob.glob(f'banco_novo/_fotos/{p}/_raw/*.jpg'); rng.shuffle(fs); im = None
    for f in fs[:25]:
        a = cv2.imread(f)
        if a is None: continue
        dt = cv2.FaceDetectorYN.create('ferramentas/ia/yunet.onnx', '', (a.shape[1], a.shape[0]), 0.7); _, fc = dt.detect(a)
        if fc is None or len(fc) != 1: continue
        if _sc:
            try:
                s_ = _sc(p, f)
                if s_ is None or s_ < _L: continue
            except Exception: continue
        x, y, w, h = [int(v) for v in fc[0][:4]]; m = int(w * 0.6); cr = a[max(0, y - m):y + h + m, max(0, x - m):x + w + m]; im = Image.fromarray(cv2.cvtColor(cr, cv2.COLOR_BGR2RGB)); break
    S = 360; c = Image.new('RGBA', (S, S + 90), (0, 0, 0, 0))
    hexa = [(S / 2 + S / 2 * math.cos(math.radians(60 * k + 30)), S / 2 + S / 2 * math.sin(math.radians(60 * k + 30))) for k in range(6)]
    mk = Image.new('L', (S, S), 0); ImageDraw.Draw(mk).polygon(hexa, fill=255); d = ImageDraw.Draw(c); d.polygon(hexa, fill=(250, 200, 30))
    if im: im = im.resize((S - 24, S - 24)); m2 = mk.resize((S - 24, S - 24)); c.paste(im, (12, 12), m2)
    d.rectangle((10, S - 10, S - 10, S + 70), fill=(250, 200, 30)); d.text((S / 2, S + 30), nome.upper(), font=FN, fill=(0, 0, 0), anchor='mm')
    CART[p] = c; return c
# ---- estado acumulado por fase ----
estado = {}; avs = []
for f in FS:
    estado = {**estado, **f.get('paises', {})}; f['_est'] = dict(estado)
    for a in f.get('avanco', []): avs.append({**a, 't0': f['t']})
    f['_av'] = list(avs)
WS = json.load(open(PL['legenda'], encoding='utf-8'))['words'] if PL.get('legenda') and os.path.exists(PL['legenda']) else []
def palavra(t):
    for k, w in enumerate(WS):
        e = w.get('e', WS[k + 1]['s'] if k + 1 < len(WS) else w['s'] + 0.5)
        if w['s'] <= t < e: return w['w'].strip().upper()
    return ''
def mascara_pais(nm, T):
    m = Image.new('L', (W, H), 0); dm = ImageDraw.Draw(m)
    for poly in PAIS.get(nm, []):
        for j, r in enumerate(poly):
            q = T(r)
            if len(q) > 2: dm.polygon(q.flatten().tolist(), fill=255 if j == 0 else 0)
    return m
pw = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', PL['audio'], '-map', '0:v', '-map', '1:a',
                       '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], stdin=subprocess.PIPE)
for n in range(int(D * FPS)):
    t = n / FPS; i = max([k for k, f in enumerate(FS) if f['t'] <= t] or [0]); f = FS[i]; a = t - f['t']
    fr, T, s = vista(t); fr = fr.convert('RGBA')
    for nm, mod in f['_est'].items():
        if nm not in PAIS: continue
        m = mascara_pais(nm, T); bb = m.getbbox()
        if not bb: continue
        if mod == 'bandeira':
            fl = bandeira(ISO.get(nm, '')).resize((bb[2] - bb[0], bb[3] - bb[1])).convert('RGBA'); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.paste(fl, bb[:2])
            fr = Image.composite(Image.blend(fr, lay, 0.78), fr, m)
        else: fr = Image.composite(Image.blend(fr, Image.new('RGBA', (W, H), COR.get(mod, (200, 200, 200)) + (255,)), 0.6), fr, m)
        d = ImageDraw.Draw(fr)
        for poly in PAIS[nm]:
            q = T(poly[0])
            if len(q) > 2: d.line(q.flatten().tolist() + q[0].tolist(), fill=(255, 255, 255, 255), width=3)
    for av in f['_av']:
        g = min(1, (t - av['t0']) / av.get('dur', 6))
        if g <= 0: continue
        m = mascara_pais(av['pais'], T); cx, cy = T(np.array([px(*av['de'])]))[0]; r = g * 2600 * (W / (W / s)) / 4 + 30 * (1 + 0.05 * math.sin(t * 6))
        cm = Image.new('L', (W, H), 0); ImageDraw.Draw(cm).ellipse((cx - r, cy - r, cx + r, cy + r), fill=255); cm = cm.filter(ImageFilter.GaussianBlur(14))
        mm = Image.fromarray(np.minimum(np.asarray(m), np.asarray(cm)))
        fr = Image.composite(Image.blend(fr, Image.new('RGBA', (W, H), COR.get(av.get('cor', 'vermelho'), (220, 30, 35)) + (255,)), 0.72), fr, mm)
    d = ImageDraw.Draw(fr)
    for so in f.get('soldados', []):
        fl = bandeira(so['bandeira']); L = (FS[i + 1]['t'] if i + 1 < len(FS) else D) - f['t']; g = min(1, a / max(L * 0.85, 0.5))
        p0 = T(np.array([px(*so['de'])]))[0]; p1 = T(np.array([px(*so['para'])]))[0]; rr = random.Random(hash(str(so)))
        for k in range(so.get('n', 5)):
            ox, oy = rr.uniform(-90, 90), rr.uniform(-90, 90); x = p0[0] + (p1[0] - p0[0]) * g + ox; y = p0[1] + (p1[1] - p0[1]) * g + oy - abs(math.sin(t * 9 + k)) * 10
            mk = Image.new('L', (44, 44), 0); ImageDraw.Draw(mk).ellipse((0, 0, 43, 43), fill=255); fr.paste(fl.resize((44, 44)), (int(x - 22), int(y - 22)), mk)
            d.ellipse((x - 23, y - 23, x + 23, y + 23), outline=(255, 255, 255, 255), width=3)
    if f.get('cartao'):
        c = f['cartao']; cd = cartao(c['p'], c.get('nome', c['p'])); b = ease(a / 0.4); esq = c.get('lado', 'esq') == 'esq'
        x = int((40 if esq else W - cd.width - 40) + (1 - b) * (-500 if esq else 500)); fr.alpha_composite(cd, (x, 1180))
    d = ImageDraw.Draw(fr)
    if f.get('titulo'):
        ls, cur = [], ''
        for w in f['titulo'].upper().split():
            if FT.getlength((cur + ' ' + w).strip()) <= W - 100: cur = (cur + ' ' + w).strip()
            else: ls.append(cur); cur = w
        ls.append(cur); sc_ = 1 if a > 0.25 else 0.7 + 1.2 * a
        for j, ln in enumerate(ls): d.text((W // 2, 230 + j * 95), ln, font=FT, fill=(255, 255, 255), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0))
    p = palavra(t)
    if p: d.text((W // 2, H - 300), p, font=FL, fill=(255, 210, 0), anchor='mm', stroke_width=8, stroke_fill=(0, 0, 0))
    pw.stdin.write(fr.convert('RGB').tobytes())
pw.stdin.close(); pw.wait()
print(f'E_SE_MAPA OK {OUT} {dur(OUT):.1f}s | fases {len(FS)}')
