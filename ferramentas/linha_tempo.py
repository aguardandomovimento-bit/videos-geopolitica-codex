r"""MODELO LINHA DO TEMPO com FOTOS (usuario 16/11; referencia r60 = extrair\_trabalho\refs16\r60_61\r60.mp4, folha modelo_criativo_r60.jpg).
Fundo escuro; CAPA (titulo amarelo grande + foto-cartao + selo '18 DIAS DEPOIS'); GANCHO-pergunta com '? ? ?'; INDICE 'A LINHA DO TEMPO: N DATAS' (??/?? com a ultima = BOMBA);
cada DATA: regua vermelha na esquerda + bolinhas 'DATA k DE N' no topo + data grande; os ITENS (cartoes de foto/print/texto) vao se acumulando no quadro
em posicoes e inclinacoes variadas; CARIMBO (APAGADO/GANHOU) bate em cima do ultimo; NUMERO grande ('2,5% -> 2%', 'R$ 15,8 BI'); OUTRO LADO (foto de fundo inteira);
ENQUETE final (2 botoes) + COMENTA + SEGUIR O PERFIL. Legenda 1 palavra embaixo (opcional). Variedade (usuario): posicao/inclinacao/entrada dos cartoes sorteadas.
Plano json: {"audio", "legenda"?, "cabecalho"?, "cenas":[
  {"t":0,  "tipo":"capa", "titulo":"LULA APROVOU AJUSTE FISCAL", "sub":"e na campanha...", "foto":"pessoa:lula", "rotulo":"LULA", "selo":"18|DIAS DEPOIS"},
  {"t":5,  "tipo":"foto", "foto":"...", "full":true}                      foto/print de tela inteira (cartao grande)
  {"t":13, "tipo":"gancho", "texto":"ADIVINHA QUEM TA GRITANDO", "destaque":"TESOURACO"},
  {"t":16, "tipo":"indice", "n":6},
  {"t":20, "tipo":"data", "data":"06/10", "k":1, "n":6, "nota":"inicio da campanha"},
  {"t":22, "tipo":"item", "foto":"pessoa:flavio" | caminho, "texto":"O TESOURACO DO FLAVIO", "rotulo":"FLAVIO BOLSONARO"},   (foto e/ou texto)
  {"t":29, "tipo":"carimbo", "texto":"APAGADO", "cor":"vermelho"},
  {"t":47, "tipo":"numero", "texto":"2,5% -> 2%", "cor":"verde"},
  {"t":86, "tipo":"outro", "foto":"pessoa:lula", "texto":"NENHUM PROGRAMA SOCIAL VAI ACABAR"},
  {"t":94, "tipo":"enquete", "pergunta":"ESSE AJUSTE E...", "a":"NECESSARIO", "b":"HIPOCRISIA"} ]}
uso (venv-whisper): python ferramentas\linha_tempo.py plano.json saida.mp4"""
import os, sys, json, glob, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
try: from rosto_id import score as _sc, LIM as _L   # (16/11) foto de 'pessoa:' com ROSTO CONFERIDO
except Exception: _sc = None
W, H, FPS = 1080, 1920, 30
PL = json.load(open(sys.argv[1], encoding='utf-8')); OUT = sys.argv[2]; rng = random.Random(hash(OUT) % 9999)
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
D = dur(PL['audio'])
def fonte(s, imp=True):
    for f in (['C:/Windows/Fonts/impact.ttf'] if imp else []) + ['C:/Windows/Fonts/arialbd.ttf', os.path.expanduser('~/fonts/bold.ttf')]:
        if os.path.exists(f): return ImageFont.truetype(f, s)
    return ImageFont.load_default()
FI = {k: fonte(v) for k, v in {'g': 118, 'm': 80, 'p': 56, 'n': 150}.items()}; FA = {k: fonte(v, False) for k, v in {'m': 46, 'p': 36, 'pp': 28}.items()}
COR = {'amarelo': (255, 200, 30), 'vermelho': (225, 35, 35), 'verde': (40, 190, 80), 'branco': (255, 255, 255)}
def cor(c, p='amarelo'): return COR.get(c or p, COR[p])
def ease(a): a = min(max(a, 0), 1); return 1 - (1 - a) ** 3
USADAS = set()
def foto(spec):
    if spec.startswith('pessoa:'):
        p = spec.split(':', 1)[1]; fs = [f for f in glob.glob(f'banco_novo/_fotos/{p}/_raw/*.jpg') if f not in USADAS] or glob.glob(f'banco_novo/_fotos/{p}/_raw/*.jpg')
        rng.shuffle(fs); ok = None
        for f in fs[:30]:
            try:
                s_ = _sc(p, f) if _sc else 1
                if s_ is not None and s_ >= (_L if _sc else 0): ok = f; break
            except Exception: pass
        spec = ok or fs[0]; USADAS.add(spec)
    return Image.open(spec).convert('RGB')
def cobrir(im, w, h):
    from PIL import ImageEnhance, ImageFilter
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, max(0, (im.height - h) // 4)
    im = im.crop((x, y, x + w, y + h))
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = ImageEnhance.Color(im).enhance(1.08)
    return im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=115, threshold=2))
def txt(d, xy, s, f, c=(255, 255, 255), anc='mm', cont=5): d.text(xy, s, font=f, fill=c, anchor=anc, stroke_width=cont, stroke_fill=(0, 0, 0))
def quebra(s, f, larg):
    ls, cur = [], ''
    for w in s.split():
        if f.getlength((cur + ' ' + w).strip()) <= larg: cur = (cur + ' ' + w).strip()
        else: ls.append(cur); cur = w
    return ls + [cur] if cur else ls
# fundo escuro com textura leve + vinheta suave (sem escurecer o centro)
BG = Image.new('RGB', (W, H), (16, 16, 20)); _d = ImageDraw.Draw(BG)
for _ in range(900): x, y = rng.randrange(W), rng.randrange(H); g = rng.randrange(20, 34); _d.point((x, y), (g, g, g + 3))
def cartao(spec=None, texto=None, rotulo=None, w=320):
    ims = []
    if spec: ims.append(cobrir(foto(spec), w, int(w * 0.72)))
    hT = 0; ls = quebra(texto.upper(), FA['m'], w - 30) if texto else []; hT = 58 * len(ls) + (24 if ls else 0)
    hR = 50 if rotulo else 0; hh = (ims[0].height if ims else 0) + hT + hR + 20
    c = Image.new('RGBA', (w + 20, hh), (245, 240, 228, 255)) if texto and not spec else Image.new('RGBA', (w + 20, hh), (255, 255, 255, 255))
    y = 10
    if ims: c.paste(ims[0], (10, y)); y += ims[0].height
    d = ImageDraw.Draw(c)
    for j, ln in enumerate(ls): d.text((22, y + 12 + 58 * j), ln, font=FA['m'], fill=(20, 20, 20))
    y += hT
    if rotulo: d.rectangle((10, y + 4, w + 10, y + hR), fill=(20, 20, 20)); d.text((w // 2 + 10, y + 4 + hR // 2 - 2), rotulo.upper(), font=FA['p'], fill=(255, 255, 255), anchor='mm')
    return c
SLOTS = [(20, 1340), (720, 1340), (20, 1180), (720, 1180)]
CS = sorted(PL['cenas'], key=lambda c: c['t'])
# pre-render dos cartoes e estado do quadro por cena
quadro = []; ultimo = None; data_cur = None; slots = SLOTS[:]
for c in CS:
    tp = c['tipo']
    if tp in ('data', 'capa', 'gancho', 'indice', 'outro', 'enquete', 'foto'):
        quadro = []; slots = SLOTS[:]; rng.shuffle(slots)
    if tp == 'data': data_cur = c
    if tp == 'item':
        cd = cartao(c.get('foto'), c.get('texto'), c.get('rotulo')).rotate(rng.uniform(-5, 5), expand=True, resample=Image.BICUBIC)
        pos = slots[len(quadro) % len(slots)]; ent = rng.choice(['pulo', 'esq', 'dir', 'cima'])
        quadro = quadro + [dict(img=cd, pos=pos, t=c['t'], ent=ent)]; ultimo = quadro[-1]
    if tp == 'carimbo' and quadro:
        f = FI['m']; s = c['texto'].upper(); ww = int(f.getlength(s)) + 60; st = Image.new('RGBA', (ww, 130), (0, 0, 0, 0)); dd = ImageDraw.Draw(st)
        dd.rectangle((4, 4, ww - 4, 126), outline=cor(c.get('cor'), 'vermelho') + (255,), width=10); dd.text((ww // 2, 65), s, font=f, fill=cor(c.get('cor'), 'vermelho') + (255,), anchor='mm')
        st = st.rotate(rng.choice([-14, -10, 10, 14]), expand=True, resample=Image.BICUBIC); lx, ly = quadro[-1]['pos']
        quadro = quadro + [dict(img=st, pos=(lx + 40, ly + 120), t=c['t'], ent='carimbo')]
    if tp == 'numero':
        f = FI['n']; s = c['texto'].upper(); ww = int(f.getlength(s)) + 80; st = Image.new('RGBA', (ww, 210), (0, 0, 0, 0)); dd = ImageDraw.Draw(st)
        dd.rounded_rectangle((0, 0, ww, 210), 24, fill=(10, 10, 10, 230), outline=cor(c.get('cor'), 'verde') + (255,), width=6); dd.text((ww // 2, 105), s, font=f, fill=cor(c.get('cor'), 'verde') + (255,), anchor='mm', stroke_width=4, stroke_fill=(0, 0, 0))
        quadro = quadro + [dict(img=st, pos=((W - ww) // 2, 1450 if len(quadro) < 4 else 300), t=c['t'], ent='pulo')]
    c['_q'] = quadro; c['_data'] = data_cur if tp in ('item', 'carimbo', 'numero', 'data') else None
    if tp in ('capa', 'outro', 'foto'): c['_f'] = cobrir(foto(c['foto']), W if tp == 'outro' else 900, H if tp == 'outro' else (1100 if tp == 'foto' else 640))
def entra(img, ent, a):
    if ent == 'carimbo':
        s = 1.8 - 0.8 * ease(a / 0.18); return img.resize((max(1, int(img.width * s)), max(1, int(img.height * s)))), (int(img.width * (1 - s) / 2), int(img.height * (1 - s) / 2))
    b = ease(a / 0.3)
    if ent == 'esq': return img, (int(-900 * (1 - b)), 0)
    if ent == 'dir': return img, (int(900 * (1 - b)), 0)
    if ent == 'cima': return img, (0, int(-700 * (1 - b)))
    s = 0.5 + 0.6 * b if b < 0.9 else 1.0; return img.resize((max(1, int(img.width * s)), max(1, int(img.height * s)))), (int(img.width * (1 - s) / 2), int(img.height * (1 - s) / 2))
_LG = json.load(open(PL['legenda'], encoding='utf-8')) if PL.get('legenda') and os.path.exists(PL['legenda']) else {}
WS = _LG.get('words', []) if isinstance(_LG, dict) else []
SEGS = _LG if isinstance(_LG, list) else []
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
pw = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', PL['audio'], '-map', '0:v', '-map', '1:a',
                       '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], stdin=subprocess.PIPE)
_LTC = {}
def _lt_bg(spec, t):
    if spec not in _LTC:
        im = cobrir(foto(spec), int(W * 1.24), int(H * 1.24)).filter(ImageFilter.GaussianBlur(3))
        _LTC[spec] = Image.blend(im, Image.new('RGB', im.size, (10, 12, 22)), 0.40)
    fb = _LTC[spec]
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
    for k in range(18):
        hh = 18 + int(75 * abs(math.sin(t * 6.5 + k * 0.55)))
        x = 18 + k * 59
        d.rectangle((x, H - 110 - hh, x + 34, H - 110), fill=ac + (115,))
        d.rectangle((x, 120, x + 34, 120 + hh // 2), fill=ac + (85,))
    est = idx % 8
    if est == 0:
        for k in range(5):
            r = 140 + k * 150 + int(55 * math.sin(t * 5 + k))
            d.ellipse((W // 2 - r, H // 2 - r, W // 2 + r, H // 2 + r), outline=ac + (120,), width=7)
    elif est == 1:
        for k in range(6):
            off = int((t * 560 + k * 240) % (W + 600) - 300)
            d.polygon([(off, 0), (off + 95, 0), (off - 220, H), (off - 315, H)], fill=ac + (75,))
    elif est == 2:
        for gx in range(90, W, 150): d.line((gx, 0, gx, H), fill=ac + (60,), width=3)
        for gy in range(180, H, 220): d.line((0, gy, W, gy), fill=ac + (50,), width=3)
        yy = int(((t * 0.8) % 1.0) * H)
        d.rectangle((0, yy, W, yy + 14), fill=ac + (185,))
    elif est == 3:
        cx, cy = W // 2, 460
        for rr in (140, 280, 420, 560): d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=ac + (105,), width=5)
        ang = t * 4.5
        d.line((cx, cy, cx + 560 * math.cos(ang), cy + 560 * math.sin(ang)), fill=ac + (210,), width=10)
    elif est == 4:
        cx, cy = W // 2, H // 2
        for a_ in range(0, 360, 15):
            an = math.radians(a_ + t * 50)
            d.line((cx, cy, cx + 1150 * math.cos(an), cy + 1150 * math.sin(an)), fill=ac + (80,), width=7)
    elif est == 5:
        for k in range(6):
            yy = int(H - ((t * 360 + k * 310) % H))
            d.polygon([(20, yy), (62, yy - 44), (104, yy)], fill=ac + (190,))
            d.polygon([(W - 104, yy), (W - 62, yy - 44), (W - 20, yy)], fill=ac + (190,))
    elif est == 6:
        for k in range(14):
            px = int((k * 113 + t * 110) % W)
            py = int((k * 173 + 95 * math.sin(t * 3.5 + k)) % H)
            d.polygon([(px, py - 24), (px + 18, py), (px, py + 24), (px - 18, py)], fill=ac + (165,))
    else:
        for k in range(4):
            pad = 24 + k * 28 + int(10 * math.sin(t * 5 + k))
            d.rectangle((pad, 190 + pad, W - pad, H - 190 - pad), outline=ac + (110,), width=5)

for n in range(int(D * FPS)):
    t = n / FPS; i = max([k for k, c in enumerate(CS) if c['t'] <= t] or [0]); c = CS[i]; a = t - c['t']; tp = c['tipo']
    fundos = PL.get('fundos') or []
    fspec = c.get('fundo') or (fundos[i % len(fundos)] if fundos else None)
    fr = (_lt_bg(fspec, t) if fspec else BG.copy()).convert('RGBA'); d = ImageDraw.Draw(fr, 'RGBA')
    _draw_anim_fx(d, t, i, cor(['amarelo', 'verde', 'azul', 'vermelho'][i % 4]))
    d.rectangle((0, 0, int(W * min(1.0, t / max(D, 1))), 14), fill=cor('amarelo'))
    if PL.get('cabecalho'): txt(d, (W - 60, 70), PL['cabecalho'].upper(), FA['pp'], (255, 210, 40), 'rm', 3)
    if tp == 'video':
        vf = _vid_frame(c['video'], a)
        fr.paste(vf, ((W - vf.width) // 2, 340))
        d.rectangle(((W - vf.width) // 2, 340, (W + vf.width) // 2, 340 + vf.height), outline=cor(c.get('cor', 'amarelo')), width=8)
        if c.get('texto'): txt(d, (W // 2, 260), c['texto'].upper(), FI['m'], cor('amarelo'), cont=6)
        if c.get('rotulo'): d.rounded_rectangle((120, 340 + vf.height + 20, W - 120, 340 + vf.height + 96), 18, fill=cor('vermelho')); txt(d, (W // 2, 340 + vf.height + 58), c['rotulo'].upper(), FA['m'], cont=0)
    elif tp == 'capa':
        y = 330
        for ln in quebra(c['titulo'].upper(), FI['g'], W - 100): txt(d, (W // 2, y), ln, FI['g'], cor('amarelo'), cont=7); y += 125
        if c.get('sub'): txt(d, (W // 2, y + 10), c['sub'].upper(), FA['m'], cont=3); y += 80
        fo = c['_f']; s = min(1.06, 0.85 + 0.15 * ease(a / 0.3) + 0.06 * min(1.0, a / 3.0)); f2 = fo.resize((int(fo.width * 0.62 * s), int(fo.height * 0.62 * s)))
        cy_f = y + 40 + int(8 * math.sin(a * 2.8))
        fr.paste(f2, (70, cy_f)); d.rectangle((70, cy_f + f2.height, 70 + f2.width, cy_f + f2.height + 60), fill=(255, 255, 255)); txt(d, (70 + f2.width // 2, cy_f + 30 + f2.height), (c.get('rotulo') or '').upper(), FA['m'], (0, 0, 0), cont=0)
        if c.get('selo'):
            n1, n2 = (c['selo'].split('|') + [''])[:2]; sx, sy = 70 + f2.width + 30, y + 80 + int(10 * math.cos(a * 3.0)); d.rounded_rectangle((sx, sy, W - 60, sy + 360), 20, fill=(255, 200, 30), outline=(0, 0, 0), width=6)
            txt(d, ((sx + W - 60) // 2, sy + 140), n1.upper(), FI['n'], (0, 0, 0), cont=0); txt(d, ((sx + W - 60) // 2, sy + 280), n2.upper(), FA['m'], (0, 0, 0), cont=0)
    elif tp == 'foto':
        fo = c['_f']; s = 1.0 + 0.14 * min(1.5, a / 3.0); f2 = fo.resize((int(fo.width * s), int(fo.height * s))); px = int(18 * math.sin(a * 1.5)); py = int(12 * math.cos(a * 1.2)); fr.paste(f2, ((W - f2.width) // 2 + px, (H - f2.height) // 2 - 80 + py))
    elif tp == 'gancho':
        y = 700
        for ln in quebra(c['texto'].upper(), FI['m'], W - 140): txt(d, (W // 2, y), ln, FI['m'], cont=6); y += 90
        dw = int(FI['g'].getlength('“' + c['destaque'].upper() + '”')) + 60; d.rectangle(((W - dw) // 2, y + 20, (W + dw) // 2, y + 160), fill=(210, 30, 30)); txt(d, (W // 2, y + 90), '“' + c['destaque'].upper() + '”', FI['g'], cont=4)
        for j in range(3):
            if a > 0.6 + j * 0.35: d.rectangle((W // 2 - 190 + j * 130, y + 230, W // 2 - 110 + j * 130, y + 330), fill=(255, 200, 30)); txt(d, (W // 2 - 150 + j * 130, y + 280), '?', FI['m'], (0, 0, 0), cont=0)
    elif tp == 'indice':
        nn = c.get('n', 6); txt(d, (90, 300), f'A LINHA DO TEMPO: {nn} DATAS', FI['p'], cor('amarelo'), 'lm', 4)
        for j in range(nn):
            if a < j * 0.3: continue
            y = 420 + j * 150; bomba = j == nn - 1; d.ellipse((80, y - 22, 124, y + 22), outline=cor('vermelho' if bomba else 'amarelo'), width=6)
            txt(d, (160, y), 'A BOMBA' if bomba and a > nn * 0.3 + 0.5 else '??/??', FI['p'], cor('vermelho' if bomba else 'amarelo'), 'lm', 3)
        d.line((102, 420, 102, 420 + (nn - 1) * 150), fill=cor('amarelo'), width=4)
    elif tp == 'outro':
        s = 1.0 + 0.12 * min(1.5, a / 3.0); fz = c['_f'].resize((int(W * s), int(H * s)), Image.BILINEAR)
        cx, cy = (fz.width - W) // 2 + int(16 * math.sin(a * 1.3)), (fz.height - H) // 2
        cx = max(0, min(fz.width - W, cx))
        fo = Image.blend(fz.crop((cx, cy, cx + W, cy + H)), Image.new('RGB', (W, H), (0, 0, 0)), 0.45); fr.paste(fo, (0, 0)); d = ImageDraw.Draw(fr)
        txt(d, (W // 2, 330), 'O OUTRO LADO', FI['m'], cor('amarelo'), cont=6)
        if a > 0.5:
            ls = quebra(c['texto'].upper(), FI['p'], W - 260); h2 = 70 * len(ls) + 40; d.rectangle((110, 460, W - 110, 460 + h2), fill=(255, 255, 255))
            for j, ln in enumerate(ls): txt(d, (W // 2, 500 + 70 * j), ln, FI['p'], (0, 0, 0), cont=0)
    elif tp == 'enquete':
        txt(d, (W // 2, 520), c['pergunta'].upper(), FI['m'], cont=6)
        for j, k in enumerate(('a', 'b')):
            b = ease((a - 0.3 - j * 0.4) / 0.3)
            if b > 0: x = 110 + j * 450 + int((1 - b) * (-500 if j == 0 else 500)); d.rounded_rectangle((x, 640, x + 410, 780), 20, fill=cor('verde' if j == 0 else 'vermelho')); txt(d, (x + 205, 710), c[k].upper(), FI['p'], cont=3)
        if a > 1.6: d.rounded_rectangle((110, 830, W - 110, 920), 45, fill=(255, 255, 255)); txt(d, (150, 875), 'COMENTA: ' + (c['a'] if int(a) % 4 < 2 else c['b']).upper(), FA['m'], (0, 0, 0), 'lm', 0)
        if a > 2.4: p = 1 + 0.05 * math.sin(a * 8); bw = int(560 * p); d.rounded_rectangle(((W - bw) // 2, 980, (W + bw) // 2, 1100), 60, fill=cor('amarelo')); txt(d, (W // 2, 1040), '+ SEGUIR O PERFIL', FI['p'], (0, 0, 0), cont=0)
    if c.get('_data'):
        dc = c['_data']; nn, kk = dc.get('n', 6), dc.get('k', 1)
        d.line((60, 260, 60, H - 380), fill=cor('vermelho'), width=8)
        for j in range(nn): d.ellipse((90 + j * 46, 150, 120 + j * 46, 180), fill=cor('amarelo') if j < kk else (70, 70, 70))
        txt(d, (100 + nn * 46 + 20, 165), f'DATA {kk} DE {nn}', FA['pp'], anc='lm', cont=0)
        dy = 270 if tp != 'data' else 270 + int(400 * (1 - ease(a / 0.35))); txt(d, (100, dy), dc['data'], FI['m'], cor('amarelo'), 'lm', 5)
        if dc.get('nota'): txt(d, (100, dy + 75), dc['nota'].upper(), FA['pp'], (210, 210, 210), 'lm', 0)
    for idx_q, q in enumerate(c.get('_q', [])):
        aq = t - q['t']
        if aq < 0: continue
        im, off = entra(q['img'], q['ent'], aq)
        dx_f = int(7 * math.sin(aq * 2.6 + idx_q * 1.3)); dy_f = int(10 * math.cos(aq * 3.1 + idx_q * 0.9))
        x, y = q['pos'][0] + off[0] + dx_f, q['pos'][1] + off[1] + dy_f
        if x < W and y < H and x + im.width > 0 and y + im.height > 0:
            fr.alpha_composite(im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
    p = palavra(t)
    try:
        from identidades_visuais import get_identidade as _get_id
        _id_lt = _get_id(PL.get('identidade'))
    except Exception:
        _id_lt = {'sub': (255, 255, 255), 'seta': (255, 30, 30), 'ac': (255, 230, 40)}
    if p: txt(ImageDraw.Draw(fr), (W // 2, H - 250), p, fonte(88), _id_lt['sub'], cont=7)
    if t >= max(0.0, D - 10.0):
        dx_s = int(18 * math.sin(t * 7.0)); ax, ay = W - 150 + dx_s, 1140
        dd = ImageDraw.Draw(fr)
        dd.polygon([(ax - 95, ay - 26), (ax + 15, ay - 26), (ax + 15, ay - 68), (ax + 98, ay), (ax + 15, ay + 68), (ax + 15, ay + 26), (ax - 95, ay + 26)], fill=_id_lt['seta'], outline=_id_lt['ac'], width=6)
    pw.stdin.write(fr.convert('RGB').tobytes())
pw.stdin.close(); pw.wait()
print(f'LINHA_TEMPO OK {OUT} {dur(OUT):.1f}s | cenas {len(CS)}')
