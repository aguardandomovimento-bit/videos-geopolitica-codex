r"""MODELO DESENHO 2D GENERALIZADO (usuario 16/11: 'desenho de cadeiras voce nichou, aqui pode ser desenho de tudo, stick e qualquer coisa').
Bonecos PALITO animados com o ROSTO REAL do personagem (recorte redondo do rosto, banco_novo\_fotos\<p>\_raw, deteccao de rosto cv2) +
baloes de fala, objetos desenhados (cadeira, mesa, dinheiro, seta, bandeira, predio, grade, coracao, bomba, trofeu), titulo do topo, legenda 1 palavra.
Temas (variedade): papel | noite | neon | brasil  (sorteado se nao vier). Acoes do boneco: parado | andando | pulando | apontando | bracos (comemora) | caindo | sentado | correndo.
Plano json: {"audio", "legenda"?, "tema"?, "cenas":[
   {"t":0, "titulo":"LULA X FLAVIO", "bonecos":[{"p":"lula","x":300,"acao":"apontando","nome":"LULA"},{"p":"flavio","x":780,"acao":"pulando"}],
    "fala":{"quem":0,"texto":"VAI TER TESOURACO!"}, "objetos":[{"o":"cadeira","x":540,"y":1350},{"o":"dinheiro","x":200,"y":600}]} ]}
   x do boneco = centro (0-1080); 'para_x' faz o boneco ANDAR ate la durante a cena. Objetos entram com pulo.
uso (venv-whisper): python ferramentas\desenho2d.py plano.json saida.mp4"""
import os, sys, json, glob, math, random, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
W, H, FPS = 1080, 1920, 30
PL = json.load(open(sys.argv[1], encoding='utf-8')); OUT = sys.argv[2]; rng = random.Random(hash(OUT) % 9999)
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
D = dur(PL['audio'])
def fonte(s, imp=True):
    for f in (['C:/Windows/Fonts/impact.ttf'] if imp else []) + ['C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/comicbd.ttf']:
        if os.path.exists(f): return ImageFont.truetype(f, s)
    return ImageFont.load_default()
FI, FB, FL = fonte(96), fonte(48, False), fonte(88)
TEMAS = {'papel': ((245, 238, 220), (30, 30, 30), (200, 60, 40)), 'noite': ((18, 24, 48), (240, 240, 240), (255, 200, 30)),
         'neon': ((10, 8, 22), (0, 255, 230), (255, 40, 200)), 'brasil': ((0, 120, 60), (255, 255, 255), (255, 210, 0))}
TEMA = PL.get('tema') or rng.choice(list(TEMAS)); BGc, LN, AC = TEMAS[TEMA]
BG = Image.new('RGB', (W, H), BGc); _d = ImageDraw.Draw(BG)
if TEMA == 'papel':
    for y in range(200, H, 70): _d.line((0, y, W, y), fill=(215, 205, 185), width=2)
elif TEMA == 'brasil': _d.polygon([(W // 2, 300), (W - 80, H // 2), (W // 2, H - 300), (80, H // 2)], fill=(30, 140, 70))
else:
    for _ in range(160): x, y = rng.randrange(W), rng.randrange(H // 2); _d.ellipse((x, y, x + 3, y + 3), fill=(200, 200, 230))
_d.line((0, 1500, W, 1500), fill=LN, width=6)   # chao
sys.path.insert(0, 'ferramentas')
try: from rosto_id import score as _sc, LIM as _L   # rosto CONFERIDO (banco de fotos tem outras pessoas)
except Exception: _sc = None
ROST = {}
def rosto(p):
    if p in ROST: return ROST[p]
    fs = glob.glob(f'banco_novo/_fotos/{p}/_raw/*.jpg'); rng.shuffle(fs); best = None
    for f in fs[:25]:
        im = cv2.imread(f)
        if im is None: continue
        dt = cv2.FaceDetectorYN.create('ferramentas/ia/yunet.onnx', '', (im.shape[1], im.shape[0]), 0.7); _, fc = dt.detect(im)
        if fc is None or len(fc) != 1 or fc[0][2] < 80: continue
        if _sc:
            try:
                s_ = _sc(p, f)
                if s_ is None or s_ < _L: continue
            except Exception: continue
        best = (im, [int(v) for v in fc[0][:4]]); break
    S = 170; out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    if best:
        im, (x, y, w, h) = best; m = int(w * 0.25); cr = im[max(0, y - m):y + h + m, max(0, x - m):x + w + m]
        face = Image.fromarray(cv2.cvtColor(cr, cv2.COLOR_BGR2RGB)).resize((S, S)); mk = Image.new('L', (S, S), 0); ImageDraw.Draw(mk).ellipse((0, 0, S - 1, S - 1), fill=255)
        out.paste(face, (0, 0), mk); ImageDraw.Draw(out).ellipse((0, 0, S - 1, S - 1), outline=LN, width=6)
    else: ImageDraw.Draw(out).ellipse((0, 0, S - 1, S - 1), fill=(255, 220, 180), outline=LN, width=6)
    ROST[p] = out; return out
def boneco(d, fr, b, a, L):
    x = b['x'] + (b.get('para_x', b['x']) - b['x']) * min(1, a / max(L * 0.8, 0.1)); ac = b.get('acao', 'parado'); y0 = 1500; lw = 12
    if 'para_x' in b and ac == 'parado': ac = 'andando'
    pul = abs(math.sin(a * 7)) * 120 if ac == 'pulando' else abs(math.sin(a * 10)) * 25 if ac in ('andando', 'correndo') else 0
    if ac == 'caindo': ang = min(1, a / 0.6) * 80
    else: ang = 0
    q = math.sin(a * (14 if ac == 'correndo' else 8)) * (40 if ac in ('andando', 'correndo') else 0)
    hip = (x, y0 - 230 - pul) if ac != 'sentado' else (x, y0 - 170); nk = (x, hip[1] - 260)
    if ang:
        r = math.radians(ang); nk = (hip[0] + 260 * math.sin(r), hip[1] - 260 * math.cos(r))
    d.line([hip, nk], fill=LN, width=lw)
    if ac == 'sentado':
        d.line([hip, (x + 120, hip[1])], fill=LN, width=lw); d.line([(x + 120, hip[1]), (x + 120, y0)], fill=LN, width=lw)
        d.rectangle((x - 40, hip[1] + 10, x + 160, hip[1] + 30), fill=AC); d.line([(x - 40, hip[1] + 30), (x - 40, y0)], fill=AC, width=10)
    else:
        for s in (-1, 1): d.line([hip, (x + s * 70 + s * q, y0 - pul)], fill=LN, width=lw)
    sh = (hip[0] + (nk[0] - hip[0]) * 0.8, hip[1] + (nk[1] - hip[1]) * 0.8)
    if ac == 'apontando': arms = [(sh[0] + 220, sh[1] - 40 + 15 * math.sin(a * 6)), (sh[0] - 90, sh[1] + 150)]
    elif ac == 'bracos': arms = [(sh[0] - 140, sh[1] - 170 - 30 * abs(math.sin(a * 8))), (sh[0] + 140, sh[1] - 170 - 30 * abs(math.sin(a * 8)))]
    elif ac == 'pulando': arms = [(sh[0] - 150, sh[1] - 120), (sh[0] + 150, sh[1] - 120)]
    else: arms = [(sh[0] - 100 - q, sh[1] + 150), (sh[0] + 100 + q, sh[1] + 150)]
    for ar in arms: d.line([sh, ar], fill=LN, width=lw)
    rf = rosto(b['p']); fr.alpha_composite(rf, (int(nk[0] - 85), int(nk[1] - 160)))
    if b.get('nome'): d.text((x, y0 + 50), b['nome'].upper(), font=FB, fill=AC, anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    return (nk[0], nk[1] - 170)
def objeto(d, o, a):
    s = (0.4 + 0.75 * min(a / 0.2, 1)) if a < 0.2 else (1.15 - 0.15 * min((a - 0.2) / 0.1, 1)) if a < 0.3 else 1
    x, y, k = o['x'], o['y'], o['o']; z = lambda v: int(v * s)
    if k == 'cadeira': d.rectangle((x - z(70), y - z(20), x + z(70), y), fill=AC); d.rectangle((x - z(70), y - z(160), x - z(50), y), fill=AC); [d.line((x + dx, y, x + dx, y + z(120)), fill=AC, width=10) for dx in (-z(65), z(65))]
    elif k == 'mesa': d.rectangle((x - z(200), y - z(20), x + z(200), y), fill=AC); [d.line((x + dx, y, x + dx, y + z(160)), fill=AC, width=12) for dx in (-z(180), z(180))]
    elif k == 'dinheiro':
        for j in range(3): d.rectangle((x - z(90) + j * 20, y - z(45) - j * 22, x + z(90) + j * 20, y + z(45) - j * 22), fill=(60, 170, 70), outline=(20, 90, 30), width=4); d.text((x + j * 20, y - j * 22), '$', font=FB, fill=(230, 255, 230), anchor='mm')
    elif k == 'seta': d.line((x - z(150), y, x + z(130), y), fill=AC, width=22); d.polygon([(x + z(190), y), (x + z(110), y - z(60)), (x + z(110), y + z(60))], fill=AC)
    elif k == 'bandeira': d.line((x, y, x, y - z(300)), fill=LN, width=10); d.rectangle((x, y - z(300), x + z(200), y - z(170)), fill=AC)
    elif k == 'predio': d.rectangle((x - z(150), y - z(400), x + z(150), y), outline=LN, width=8); [d.rectangle((x - z(110) + c * z(80), y - z(360) + r * z(90), x - z(60) + c * z(80), y - z(300) + r * z(90)), fill=AC) for c in range(3) for r in range(4)]
    elif k == 'grade': [d.line((x - z(200) + j * z(50), y - z(450), x - z(200) + j * z(50), y), fill=(120, 120, 130), width=14) for j in range(9)]
    elif k == 'coracao': d.ellipse((x - z(80), y - z(60), x, y + z(20)), fill=(230, 40, 60)); d.ellipse((x, y - z(60), x + z(80), y + z(20)), fill=(230, 40, 60)); d.polygon([(x - z(78), y - z(5)), (x + z(78), y - z(5)), (x, y + z(110))], fill=(230, 40, 60))
    elif k == 'bomba': d.ellipse((x - z(90), y - z(90), x + z(90), y + z(90)), fill=(25, 25, 25), outline=LN, width=4); d.line((x + z(60), y - z(70), x + z(110), y - z(140)), fill=(160, 120, 60), width=8); d.ellipse((x + z(100), y - z(160), x + z(130), y - z(130)), fill=(255, 160 + int(80 * abs(math.sin(a * 20))), 0))
    elif k == 'trofeu': d.pieslice((x - z(90), y - z(200), x + z(90), y - z(20)), 0, 180, fill=(240, 190, 30)); d.rectangle((x - z(20), y - z(110), x + z(20), y - z(10)), fill=(240, 190, 30)); d.rectangle((x - z(70), y - z(10), x + z(70), y + z(20)), fill=(200, 150, 20))
    if o.get('texto'): d.text((x, y + z(70)), o['texto'].upper(), font=FB, fill=LN, anchor='mm', stroke_width=3, stroke_fill=BGc)
def balao(d, cab, texto, a):
    if a < 0.15: return
    ls, cur = [], ''
    for w in texto.upper().split():
        if FB.getlength((cur + ' ' + w).strip()) <= 560: cur = (cur + ' ' + w).strip()
        else: ls.append(cur); cur = w
    ls.append(cur); bw = int(max(FB.getlength(l) for l in ls)) + 70; bh = 60 * len(ls) + 50
    x = int(min(max(cab[0] - bw // 2, 30), W - bw - 30)); y = int(max(cab[1] - bh - 80, 260))
    d.rounded_rectangle((x, y, x + bw, y + bh), 34, fill=(255, 255, 255), outline=(0, 0, 0), width=5); d.polygon([(cab[0] - 25, y + bh - 3), (cab[0] + 25, y + bh - 3), (cab[0], y + bh + 60)], fill=(255, 255, 255))
    for j, l in enumerate(ls): d.text((x + bw // 2, y + 50 + 60 * j), l, font=FB, fill=(0, 0, 0), anchor='mm')
WS = json.load(open(PL['legenda'], encoding='utf-8'))['words'] if PL.get('legenda') and os.path.exists(PL['legenda']) else []
def palavra(t):
    for k, w in enumerate(WS):
        e = w.get('e', WS[k + 1]['s'] if k + 1 < len(WS) else w['s'] + 0.5)
        if w['s'] <= t < e: return w['w'].strip().upper()
    return ''
CS = sorted(PL['cenas'], key=lambda c: c['t'])
pw = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', PL['audio'], '-map', '0:v', '-map', '1:a',
                       '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], stdin=subprocess.PIPE)
for n in range(int(D * FPS)):
    t = n / FPS; i = max([k for k, c in enumerate(CS) if c['t'] <= t] or [0]); c = CS[i]; a = t - c['t']; L = (CS[i + 1]['t'] if i + 1 < len(CS) else D) - c['t']
    fr = BG.copy().convert('RGBA'); d = ImageDraw.Draw(fr)
    for o in c.get('objetos', []): objeto(d, o, a)
    cabs = [boneco(d, fr, b, a, L) for b in c.get('bonecos', [])]; d = ImageDraw.Draw(fr)
    if c.get('fala') and cabs: balao(d, cabs[min(c['fala'].get('quem', 0), len(cabs) - 1)], c['fala']['texto'], a)
    if c.get('titulo'): d.text((W // 2, 170), c['titulo'].upper(), font=FI, fill=AC, anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0))
    p = palavra(t)
    if p: d.text((W // 2, 1700), p, font=FL, fill=(255, 255, 255), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0))
    pw.stdin.write(fr.convert('RGB').tobytes())
pw.stdin.close(); pw.wait()
print(f'DESENHO2D OK {OUT} {dur(OUT):.1f}s | tema {TEMA} | cenas {len(CS)}')
