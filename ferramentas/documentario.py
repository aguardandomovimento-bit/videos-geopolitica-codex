r"""MODELO DOCUMENTARIO / RANKING-DADOS (usuario 16/11; referencia r61 = extrair\_trabalho\refs16\r60_61\r61.mp4, folha modelo_criativo_r61.jpg).
Tudo grafico, sem take de video: fundo = foto escura desfocada (Congresso/Planalto/personagem) com zoom lento; cabecalho fixo no topo;
cenas animadas sincronizadas com o audio. O Code so escreve o PLANO (json) a partir da transcricao -> poucos tokens.
TIPOS DE CENA (campo 'tipo'; 't' = inicio em s; cena dura ate a proxima):
  titulo  {texto, cor?, sub?}                 titulo grande que entra com pulo (amarelo padrao)
  lista   {titulo, itens:[...]}                itens entram um a um (distribuidos na cena)
  cartao  {foto, faixa, cor?}                  cartao de foto com borda + faixa colorida embaixo (verde/vermelho/amarelo), zoom lento
  numero  {valor, sub?, cor?}                  numero GIGANTE (conta ate o valor se for numero; '559o', '2,5%' etc.)
  tabela  {titulo, linhas:[[nome,valor],...], destaque:[i,...], cor?}   linhas entram uma a uma; destaque amarelo (ou cor)
  barras  {titulo, barras:[[nome,valor,cor?],...]}   barras horizontais crescendo
  dupla   {fotos:[a,b], rotulos:[...], titulo?}  2 cartoes lado a lado
  segue   {texto?}                             CTA final: 'COMENTA' + botao vermelho SEGUE pulsando
  foto: caminho de imagem OU 'pessoa:<nome>' (sorteia de banco_novo\_fotos\<nome>\_raw, sem repetir no video).
VARIEDADE (usuario 16/11: nada uniforme): entrada de cada cena sorteada (pulo/slide esq/slide dir/zoom), sem repetir a anterior.
Plano: {"audio": "audios/realN.mp3", "fundo": "pessoa:lula" | caminho, "cabecalho": "texto pequeno do topo", "legenda": "extrair/_audio/realN.json" (opcional, 1 palavra embaixo),
        "cenas": [...]}
uso (venv-whisper): python ferramentas\documentario.py plano.json saida.mp4"""
import os, sys, json, glob, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
try: from rosto_id import score as _sc, LIM as _L   # (16/11) foto de 'pessoa:' com ROSTO CONFERIDO
except Exception: _sc = None
W, H, FPS = 1080, 1920, 30
PL = json.load(open(sys.argv[1], encoding='utf-8')); OUT = sys.argv[2]
rng = random.Random(hash(OUT) % 9999)
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
D = dur(PL['audio'])
def fonte(s, imp=True):
    for f in (['C:/Windows/Fonts/impact.ttf'] if imp else []) + ['C:/Windows/Fonts/arialbd.ttf', os.path.expanduser('~/fonts/bold.ttf')]:
        if os.path.exists(f): return ImageFont.truetype(f, s)
    return ImageFont.load_default()
USADAS = set()
def foto(spec):
    if spec.startswith('pessoa:'):
        p = spec.split(':', 1)[1]; fs = [f for f in glob.glob(f'banco_novo/_fotos/{p}/_raw/*.jpg') if f not in USADAS]
        if not fs: fs = glob.glob(f'banco_novo/_fotos/{p}/_raw/*.jpg')
        rng.shuffle(fs); ok = None
        for f in fs[:30]:
            try:
                s_ = _sc(p, f) if _sc else 1
                if s_ is not None and s_ >= (_L if _sc else 0): ok = f; break
            except Exception: pass
        spec = ok or fs[0]; USADAS.add(spec)
    return Image.open(spec).convert('RGB')
def cobrir(im, w, h):
    from PIL import ImageEnhance
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, max(0, (im.height - h) // 4)
    im = im.crop((x, y, x + w, y + h))
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = ImageEnhance.Color(im).enhance(1.08)
    return im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=115, threshold=2))
# ---- fundo dinamico por cena ----
_FBC = {}
def _get_fb(spec):
    if spec not in _FBC:
        fb = cobrir(foto(spec), int(W * 1.24), int(H * 1.24)).filter(ImageFilter.GaussianBlur(3))
        _FBC[spec] = Image.blend(fb, Image.new('RGB', fb.size, (8, 12, 30)), 0.40)
    return _FBC[spec]

def fundo(t, spec=None):
    fb = _get_fb(spec or PL['fundo'])
    z = 1 + 0.22 * ((t % 3.0) / 3.0); w, h = int(W * 1.24 / z), int(H * 1.24 / z); x, y = (fb.width - w) // 2, (fb.height - h) // 2
    return fb.crop((x, y, x + w, y + h)).resize((W, H))

_VC = {}
def _vid_frame(vpath, a, w=940, h=1160):
    if vpath not in _VC:
        _VC.clear()
        raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', vpath, '-t', '2.5', '-vf', f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        sz = w * h * 3; nfr = max(1, len(raw) // sz)
        _VC[vpath] = [Image.frombytes('RGB', (w, h), raw[k * sz:(k + 1) * sz]) for k in range(nfr)]
    frs = _VC[vpath]; return frs[min(len(frs) - 1, int(a * FPS))]

def _draw_anim_fx(d, t, idx, ac=(255, 205, 30)):
    # camada base continua preenchida na tela toda
    for k in range(18):
        hh = 18 + int(75 * abs(math.sin(t * 6.5 + k * 0.55)))
        x = 18 + k * 59
        d.rectangle((x, H - 110 - hh, x + 34, H - 110), fill=ac + (115,))
        d.rectangle((x, 120, x + 34, 120 + hh // 2), fill=ac + (85,))
    est = idx % 8
    if est == 0:
        for k in range(5): r = 140 + k * 150 + int(55 * math.sin(t * 5 + k)); d.ellipse((W // 2 - r, H // 2 - r, W // 2 + r, H // 2 + r), outline=ac + (120,), width=7)
    elif est == 1:
        for k in range(6): off = int((t * 560 + k * 240) % (W + 600) - 300); d.polygon([(off, 0), (off + 95, 0), (off - 220, H), (off - 315, H)], fill=ac + (75,))
    elif est == 2:
        for gx in range(90, W, 150): d.line((gx, 0, gx, H), fill=ac + (60,), width=3)
        for gy in range(180, H, 220): d.line((0, gy, W, gy), fill=ac + (50,), width=3)
        yy = int(((t * 0.8) % 1.0) * H); d.rectangle((0, yy, W, yy + 14), fill=ac + (185,))
    elif est == 3:
        cx, cy = W // 2, 460
        for rr in (140, 280, 420, 560): d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=ac + (105,), width=5)
        ang = t * 4.5; d.line((cx, cy, cx + 560 * math.cos(ang), cy + 560 * math.sin(ang)), fill=ac + (210,), width=10)
    elif est == 4:
        cx, cy = W // 2, H // 2
        for a_ in range(0, 360, 15): an = math.radians(a_ + t * 50); d.line((cx, cy, cx + 1150 * math.cos(an), cy + 1150 * math.sin(an)), fill=ac + (80,), width=7)
    elif est == 5:
        for k in range(6): yy = int(H - ((t * 360 + k * 310) % H)); d.polygon([(20, yy), (62, yy - 44), (104, yy)], fill=ac + (190,)); d.polygon([(W - 104, yy), (W - 62, yy - 44), (W - 20, yy)], fill=ac + (190,))
    elif est == 6:
        for k in range(14): px = int((k * 113 + t * 110) % W); py = int((k * 173 + 95 * math.sin(t * 3.5 + k)) % H); d.polygon([(px, py - 24), (px + 18, py), (px, py + 24), (px - 18, py)], fill=ac + (165,))
    else:
        for k in range(4):
            pad = 24 + k * 28 + int(10 * math.sin(t * 5 + k))
            d.rectangle((pad, 190 + pad, W - pad, H - 190 - pad), outline=ac + (110,), width=5)
# ---- texto ----
def txt(d, xy, s, f, cor=(255, 255, 255), anc='mm', cont=6):
    d.text(xy, s, font=f, fill=cor, anchor=anc, stroke_width=cont, stroke_fill=(0, 0, 0))
def quebra(s, f, larg):
    ls, cur = [], ''
    for w in s.split():
        if f.getlength((cur + ' ' + w).strip()) <= larg: cur = (cur + ' ' + w).strip()
        else: ls.append(cur); cur = w
    return ls + [cur] if cur else ls
COR = {'amarelo': (255, 205, 30), 'vermelho': (230, 40, 40), 'verde': (40, 190, 80), 'branco': (255, 255, 255), 'azul': (40, 120, 230)}
def cor(c, pad='amarelo'): return COR.get(c or pad, COR[pad]) if not isinstance(c, list) else tuple(c)
def ease(a): a = min(max(a, 0), 1); return 1 - (1 - a) ** 3
def pulo(a): a = min(max(a / 0.25, 0), 1); return 0.6 + 0.5 * a if a < 0.7 else 1.1 - 0.1 * (a - 0.7) / 0.3
# ---- cenas -> camada RGBA ----
FT = {k: fonte(v) for k, v in {'g': 120, 'm': 78, 'p': 52, 'n': 300}.items()}; FA = {k: fonte(v, False) for k, v in {'m': 54, 'p': 40, 'pp': 32}.items()}
CACHE = {}
def cartao(spec, w, h, faixa=None, c=None, key=None):
    k = (key, w, h)
    if k not in CACHE:
        im = cobrir(foto(spec), w, h); card = Image.new('RGBA', (w + 16, h + 16 + (80 if faixa else 0)), cor(c) + (255,))
        card.paste(im, (8, 8))
        if faixa:
            d = ImageDraw.Draw(card); txt(d, (card.width // 2, h + 16 + 38), faixa.upper(), FA['m'] if FA['m'].getlength(faixa.upper()) < w - 20 else FA['p'], (255, 255, 255) if c in ('vermelho', 'verde', 'azul') else (0, 0, 0), cont=0)
        CACHE[k] = card
    return CACHE[k]
def cena(c, a, L, i):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); tp = c['tipo']
    if tp == 'titulo':
        y = 760
        for j, ln in enumerate(quebra(c['texto'].upper(), FT['g'], W - 120)): txt(d, (W // 2, y + j * 135), ln, FT['g'], cor(c.get('cor')), cont=8)
        if c.get('sub'): txt(d, (W // 2, y + 135 * len(quebra(c['texto'].upper(), FT['g'], W - 120)) + 40), c['sub'].upper(), FA['m'], cont=4)
    elif tp == 'lista':
        txt(d, (W // 2, 520), c['titulo'].upper(), FT['m'], cor(c.get('cor')), cont=6); n = len(c['itens'])
        for j, it in enumerate(c['itens']):
            b = ease((a - j * (L * 0.45 / max(1, n))) / 0.25)
            if b <= 0: continue
            y = 660 + j * 115; x = int(-700 + 780 * b)
            d.rounded_rectangle((x, y, x + 920, y + 92), 14, fill=(15, 20, 40, 225), outline=cor('amarelo') + (255,), width=3); txt(d, (x + 30, y + 46), '• ' + it.upper(), FA['m'], anc='lm', cont=0)
    elif tp == 'cartao':
        card = cartao(c['foto'], 760, 860, c.get('faixa'), c.get('cor', 'verde'), key=(i, 'c'))
        z = 1 + 0.05 * a / max(L, 1); cw = card.resize((int(card.width * z), int(card.height * z))); lay.alpha_composite(cw, ((W - cw.width) // 2, 560 - (cw.height - card.height) // 2))
        if c.get('titulo'): txt(d, (W // 2, 470), c['titulo'].upper(), FT['m'], cor(c.get('cor_t')), cont=6)
    elif tp == 'numero':
        v = str(c['valor']); s = v
        dig = ''.join(ch for ch in v if ch.isdigit())
        if dig and len(dig) <= 6 and a < 1.2: s = v.replace(dig, str(int(int(dig) * ease(a / 1.2))), 1)
        txt(d, (W // 2, 920), s, FT['n'], cor(c.get('cor'), 'vermelho'), cont=10)
        if c.get('sub'): txt(d, (W // 2, 1150), c['sub'].upper(), FA['m'], cont=4)
    elif tp == 'tabela':
        txt(d, (W // 2, 480), c['titulo'].upper(), FT['m'], cor(c.get('cor_t')), cont=6); n = len(c['linhas']); dest = set(c.get('destaque', []))
        for j, (nm, vl) in enumerate(c['linhas']):
            if a < j * (L * 0.45 / max(1, n)): continue
            y = 580 + j * 88; hl = j in dest; bg = cor(c.get('cor')) + (235,) if hl else (20, 26, 48, 220)
            d.rectangle((90, y, W - 90, y + 76), fill=bg); fc = (0, 0, 0) if hl and c.get('cor', 'amarelo') == 'amarelo' else (255, 255, 255)
            txt(d, (120, y + 38), f'{j + 1}. {nm}'.upper(), FA['p'], fc, 'lm', 0); txt(d, (W - 120, y + 38), str(vl), FA['p'], fc, 'rm', 0)
    elif tp == 'barras':
        txt(d, (W // 2, 460), c['titulo'].upper(), FT['m'], cor(c.get('cor_t')), cont=6); bs = c['barras']; mx = max(float(b[1]) for b in bs) or 1
        step = min(115, int(940 / max(1, len(bs)))); bh = max(42, step - 24)
        stag = (L * 0.45) / max(1, len(bs)); dur = max(0.22, L * 0.28)
        for j, b in enumerate(bs):
            g = ease((a - j * stag) / dur); y = 580 + j * step; wl = int((W - 420) * float(b[1]) / mx * g)
            txt(d, (90, y + bh // 2), str(b[0]).upper(), FA['p'] if len(bs) <= 7 else FA['pp'], anc='lm', cont=0); d.rectangle((320, y + 4, 320 + wl, y + bh - 4), fill=cor(b[2] if len(b) > 2 else None, 'verde') + (255,))
            if g > 0.85: txt(d, (332 + wl, y + bh // 2), str(b[1]), FA['pp'], anc='lm', cont=3)
    elif tp == 'dupla':
        if c.get('titulo'): txt(d, (W // 2, 520), c['titulo'].upper(), FT['m'], cor(c.get('cor_t')), cont=6)
        for j, fsp in enumerate(c['fotos'][:2]):
            b = ease((a - j * 0.3) / 0.35); card = cartao(fsp, 440, 560, (c.get('rotulos') or ['', ''])[j] or None, c.get('cor', 'amarelo'), key=(i, j))
            x = int((60 + j * 510) + (1 - b) * (-600 if j == 0 else 600)); lay.alpha_composite(card, (x, 640))
    elif tp == 'segue':
        txt(d, (W // 2, 820), (c.get('texto') or 'COMENTA AQUI EMBAIXO').upper(), FT['m'], cor('amarelo'), cont=6)
        p = 1 + 0.06 * math.sin(a * 8); bw, bh = int(520 * p), int(150 * p); x, y = (W - bw) // 2, 980
        d.rounded_rectangle((x, y, x + bw, y + bh), 30, fill=cor('vermelho') + (255,)); txt(d, (W // 2, y + bh // 2), '+ SEGUE', FT['m'], cont=0)
    return lay
ENTR = ['pulo', 'esq', 'dir', 'zoom']
def entrada(lay, tipo, a):
    if a >= 0.35: return lay, (0, 0)
    b = ease(a / 0.35)
    if tipo == 'esq': return lay, (int(-W * (1 - b)), 0)
    if tipo == 'dir': return lay, (int(W * (1 - b)), 0)
    s = pulo(a) if tipo == 'pulo' else 0.3 + 0.7 * b
    w, h = int(W * s), int(H * s); l2 = lay.resize((w, h)); return l2, ((W - w) // 2, (H - h) // 2)
# ---- legenda (1 palavra) ----
_LG = json.load(open(PL['legenda'], encoding='utf-8')) if PL.get('legenda') and os.path.exists(PL['legenda']) else {}
WS = _LG.get('words', []) if isinstance(_LG, dict) else []
SEGS = _LG if isinstance(_LG, list) else []
FL = fonte(96)
def palavra(t):
    for k, w in enumerate(WS):
        e = w.get('e', WS[k + 1]['s'] if k + 1 < len(WS) else w['s'] + 0.5)
        if w['s'] <= t < e: return w['w'].strip().upper()
    for s in SEGS:
        if s['start'] <= t < s['end']:
            ws = s['text'].strip().split()
            if not ws: return ''
            idx = min(len(ws) - 1, int((t - s['start']) / max(0.05, s['end'] - s['start']) * len(ws)))
            return ws[idx].upper().strip(',.:;!?')
    return ''
# ---- render ----
try:
    from identidades_visuais import get_identidade
    _ID_TEMA = get_identidade(PL.get('identidade'))
except Exception:
    _ID_TEMA = {'bg': (12, 16, 28), 'ac': (255, 205, 30), 'borda': (255, 205, 30), 'sub': (255, 255, 255), 'sub_hl': (255, 220, 80), 'seta': (255, 30, 30)}
CS = sorted(PL['cenas'], key=lambda c: c['t']); ant = None
for c in CS: c['_e'] = rng.choice([e for e in ENTR if e != ant]); ant = c['_e']
pw = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', PL['audio'],
                       '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], stdin=subprocess.PIPE)
CAB = PL.get('cabecalho', '')
for n in range(int(D * FPS)):
    t = n / FPS
    i = max([k for k, c in enumerate(CS) if c['t'] <= t] or [0]); c = CS[i]; L = (CS[i + 1]['t'] if i + 1 < len(CS) else D) - c['t']; a = t - c['t']
    fundos = PL.get('fundos') or []
    fspec = c.get('fundo') or (fundos[i % len(fundos)] if fundos else PL['fundo'])
    fr = fundo(t, fspec).convert('RGBA'); d = ImageDraw.Draw(fr, 'RGBA')
    _draw_anim_fx(d, t, i, _ID_TEMA['ac'] if PL.get('identidade') else cor(['amarelo', 'verde', 'azul', 'vermelho'][i % 4]))
    d.rectangle((0, 0, int(W * min(1.0, t / max(D, 1))), 14), fill=_ID_TEMA['ac'])
    if CAB: txt(d, (W // 2, 150), CAB.upper(), FA['pp'], _ID_TEMA['sub_hl'], cont=3)
    if c['tipo'] == 'video':
        vf = _vid_frame(c['video'], a)
        fr.paste(vf, ((W - vf.width) // 2, 340))
        d.rectangle(((W - vf.width) // 2, 340, (W + vf.width) // 2, 340 + vf.height), outline=_ID_TEMA['borda'] if PL.get('identidade') else cor(c.get('cor', 'amarelo')), width=8)
        if c.get('texto'): txt(d, (W // 2, 260), c['texto'].upper(), FI['m'] if 'FI' in globals() else FT['m'], cor('amarelo'), cont=6)
        if c.get('rotulo'): d.rounded_rectangle((120, 340 + vf.height + 20, W - 120, 340 + vf.height + 96), 18, fill=cor('vermelho')); txt(d, (W // 2, 340 + vf.height + 58), c['rotulo'].upper(), FA['m'], cont=0)
        if c.get('postit'):
            # Pequeno cartão nos cantos inferiores: nunca cobre a região do rosto.
            px = 32 if i % 2 else W - 352
            py = 1260 + int(7 * math.sin(a * 4))
            d.rounded_rectangle((px, py, px + 320, py + 158), 10, fill=(255, 217, 60), outline=(34, 29, 22), width=5)
            d.polygon([(px + 280, py), (px + 320, py), (px + 320, py + 40)], fill=(235, 173, 36))
            for j, line in enumerate(quebra(c['postit'].upper(), FA['p'], 280)[:2]):
                txt(d, (px + 160, py + 56 + j * 53), line, FA['p'], (25, 25, 25), cont=0)
    else:
        lay, off = entrada(cena(c, a, L, i), c['_e'], a)
        if off[0] < W and off[1] < H and off[0] + lay.width > 0 and off[1] + lay.height > 0:
            fr.alpha_composite(lay, (max(0, off[0]), max(0, off[1])), (max(0, -off[0]), max(0, -off[1])))
    p = palavra(t)
    if p: txt(ImageDraw.Draw(fr), (W // 2, 1560), p, FL, (255, 255, 255), cont=8)
    if t >= max(0.0, D - 10.0):
        dx_s = int(18 * math.sin(t * 7.0)); ax, ay = W - 150 + dx_s, 1120
        dd = ImageDraw.Draw(fr)
        dd.polygon([(ax - 95, ay - 26), (ax + 15, ay - 26), (ax + 15, ay - 68), (ax + 98, ay), (ax + 15, ay + 68), (ax + 15, ay + 26), (ax - 95, ay + 26)], fill=(255, 30, 30), outline=(255, 230, 40), width=6)
    pw.stdin.write(fr.convert('RGB').tobytes())
pw.stdin.close(); pw.wait()
print(f'DOCUMENTARIO OK {OUT} {dur(OUT):.1f}s | cenas {len(CS)} | entradas ' + ' '.join(c['_e'] for c in CS))
