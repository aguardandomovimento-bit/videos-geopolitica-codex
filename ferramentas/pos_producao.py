r"""POS-PRODUCAO (VESPER 09/11): sobre o video pronto adiciona (1) PALAVRAS-CHAVE ANIMADAS com icone no ritmo da voz, (2) CARTOES DE MANCHETE (tarja AGORA + 3 palavras faladas, deslizando), (3) EFEITOS SONOROS sintetizados (whoosh/impacto) mixados baixo.
uso (venv-whisper): python ferramentas\pos_producao.py realN   -> le extrair\postar\v3_realN.mp4 e extrair\_audio\realN.json; grava extrair\postar\v3_realN_pos.mp4 (o original fica)
Sem numeros nos textos; palavras sensiveis nunca viram cartao."""
import os, sys, re, json, math, subprocess, unicodedata, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
nome = sys.argv[1]; src = sys.argv[2] if len(sys.argv) > 2 else f'extrair/postar/v3_{nome}.mp4'; dst = src[:-4] + '_pos.mp4'
W = os.path.join('extrair', '_trabalho', f'pos_{nome}'); os.makedirs(W, exist_ok=True); os.makedirs('sfx', exist_ok=True)
rng = random.Random(sum(map(ord, nome)))
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
words = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout)
SENS = re.compile(r'guerra|ataque|mort|preso|prisao|ditador|eleica|assassin|matar|bomba|terror|crime|corrup')
# palavra -> emoji (tema). Pessoas: so a tarja com o nome.
TEMA = [(r'tribunal|tse|stf|supremo|justica|ministro|juiz|lei|decisao', '⚖️'), (r'dinheiro|bolsa|familia|subsidios?|beneficios?|salario|dividas?|imposto\w*|economia|pix', '💰'), (r'combustivel|gasolina|petroleo|diesel', '⛽'),
        (r'brasil|brasileir\w*|pais', '🇧🇷'), (r'mundo|global|internacional|china|russia|eua|america', '🌎'), (r'trump|presidente|governo|planalto|casa', '🏛️'), (r'votos?|urna|campanha|chapa|partido|candidato', '🗳️'),
        (r'noticia|surpreendente|urgente|bomba|revelou|descobriu|segredo', '🚨'), (r'povo|multidao|apoiadores?|manifestacao', '👥'), (r'redes|internet|video|publicou', '📱'), (r'vitoria|venceu|derrotou|ganhou', '🏆'), (r'poder|forca|reeleicao', '🔥')]
PESS = {'lula': 'LULA', 'alckmin': 'ALCKMIN', 'flavio': 'FLÁVIO', 'bolsonaro': 'BOLSONARO', 'moraes': 'MORAES', 'trump': 'TRUMP', 'tarcisio': 'TARCÍSIO', 'janja': 'JANJA', 'haddad': 'HADDAD', 'michele': 'MICHELE', 'eduardo': 'EDUARDO', 'milei': 'MILEI'}
PAL = [((255, 45, 85), (255, 120, 0)), ((0, 140, 255), (0, 229, 255)), ((124, 77, 255), (255, 45, 150)), ((0, 180, 90), (180, 230, 0)), ((255, 170, 0), (255, 60, 60))]
FB = 'C:/Windows/Fonts/arialbd.ttf'
def emoji_img(e, size):
    f = ImageFont.truetype('C:/Windows/Fonts/seguiemj.ttf', 109); im = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 10), e, font=f, embedded_color=True)
    return im.crop(im.getbbox() or (0, 0, 10, 10)).resize((size, size))
# ---- escolha dos momentos ----
cand = []
for i, w in enumerate(words):
    n = norm(w['w'])
    if not n or SENS.search(n): continue
    if n in PESS: cand.append((w['s'], 'p', PESS[n], None, i)); continue
    for rx, em in TEMA:
        if re.fullmatch(rx, n): cand.append((w['s'], 't', w['w'].upper().strip('.,!?'), em, i)); break
kws = []; ult = -9
for c in cand:
    if c[0] < 3.6 or c[0] > dur - 5.5 or c[0] - ult < 5.5: continue
    kws.append(c); ult = c[0]
kws = kws[:9]
# cartoes de manchete: 2 momentos, 3 palavras seguintes (sem numeros / sensiveis)
cards = []
for t0 in (dur * 0.30, dur * 0.66):
    j = next((k for k, w in enumerate(words) if w['s'] >= t0), None)
    if j is None: continue
    fr = [w['w'].strip('.,!?') for w in words[j:j + 3]]
    if any(SENS.search(norm(x)) or re.search(r'\d', x) for x in fr) or any(abs(t0 - k[0]) < 3 for k in kws): continue
    cards.append((words[j]['s'], ' '.join(fr).upper()))
# ---- render dos clipes com alfa (qtrle) ----
FPS = 30
def clip(path, w, h, n, draw):
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'qtrle', path]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n): pr.stdin.write(np.array(draw(k / FPS, k / n)).tobytes())
    pr.stdin.close(); pr.wait()
def ease_out_back(x):
    c1 = 1.9; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2
def draw_kw(tipo, txt, em, pal, estilo):
    BW, BH = 900, 330; ico = emoji_img(em, 150) if em else None; fonte = ImageFont.truetype(FB, 120 if len(txt) < 9 else 92)
    def f(t, p):
        im = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); tin = min(1, t / 0.28); tout = min(1, max(0, (t - 1.05) / 0.25))
        sc = max(0.01, ease_out_back(tin)) * (1 - 0.6 * tout); a = int(255 * (1 - tout)); b = d.textbbox((0, 0), txt, font=fonte); tw, th = b[2] - b[0], b[3] - b[1]
        pw, ph = tw + 90 + (60 if ico else 0), 170; lay = Image.new('RGBA', (pw, ph + 90), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((0, 90, pw, 90 + ph), 40, fill=pal[0] + (235,), outline=(255, 255, 255, 255), width=7); ld.rounded_rectangle((0, 90, pw, 90 + ph // 2), 40, fill=pal[1] + (70,))
        ld.text((45 + (60 if ico else 0), 90 + (ph - th) / 2 - b[1]), txt, font=fonte, fill=(255, 255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0, 255))
        if ico: lay.alpha_composite(ico.rotate(10 * math.sin(t * 9), expand=True), (pw // 2 - 70 if False else 20, 8 + int(10 * abs(math.sin(t * 8)))))
        r = lay.rotate({0: 0, 1: 4 * math.sin(t * 10), 2: 0}[estilo % 3] * (1 - tout), expand=True, resample=Image.BICUBIC)
        r = r.resize((max(2, int(r.width * sc)), max(2, int(r.height * sc)))); al = r.split()[3].point(lambda v: v * a // 255); r.putalpha(al)
        dx = int(-300 * (1 - tin) ** 2) if estilo % 3 == 1 else 0; im.alpha_composite(r, (max(0, (BW - r.width) // 2 + dx), max(0, (BH - r.height) // 2))); return im
    return BW, BH, f
def draw_card(txt):
    BW, BH = 1080, 190; ft = ImageFont.truetype(FB, 64); _sz = 64
    while ft.getlength(txt) > 740 and _sz > 30: _sz -= 2; ft = ImageFont.truetype(FB, _sz)
    tg = ImageFont.truetype(FB, 46)
    def f(t, p):
        im = Image.new('RGBA', (BW, BH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); tin = min(1, t / 0.35); tout = min(1, max(0, (t - 2.3) / 0.3)); x0 = int(-1100 * (1 - (1 - (1 - tin) ** 3)) ** 1 * 0 + (-1100) * (1 - tin) ** 3 + 1100 * tout ** 2)
        d.rectangle((x0, 30, x0 + 1080, 160), fill=(10, 10, 30, 235)); d.rectangle((x0, 30, x0 + 230, 160), fill=(230, 20, 40, 255)); d.rectangle((x0, 150, x0 + 1080, 160), fill=(255, 200, 0, 255))
        d.text((x0 + 22, 62), 'AGORA', font=tg, fill=(255, 255, 255, 255)); sc = 0.5 * (1 + math.sin(t * 8)) * 0.15 + 0.85; blink = int(255 * (0.55 + 0.45 * abs(math.sin(t * 5))))
        d.ellipse((x0 + 190, 82, x0 + 206, 98), fill=(255, 255, 255, blink)); d.text((x0 + 255, 70), txt, font=ft, fill=(255, 255, 255, 255)); return im
    return BW, BH, f
ov = []  # (arquivo, t, x, y, dur)
for k, (t, tp, txt, em, i) in enumerate(kws):
    w_, h_, f = draw_kw(tp, txt, em, PAL[k % len(PAL)], k); p = os.path.join(W, f'kw{k}.mov'); clip(p, w_, h_, int(1.4 * FPS), f); ov.append((p, max(0, t - 0.1), (1080 - w_) // 2, 1010 if k % 2 == 0 else 1090, 1.4, 'hit'))
for k, (t, txt) in enumerate(cards):
    w_, h_, f = draw_card(txt); p = os.path.join(W, f'cd{k}.mov'); clip(p, w_, h_, int(2.7 * FPS), f); ov.append((p, t, 0, 920, 2.7, 'whoosh'))
# ---- SFX sintetizados (1x) ----
def sfx(n, fc):
    p = f'sfx/{n}.wav'
    if not os.path.exists(p): subprocess.run(['ffmpeg', '-y', '-v', 'error'] + fc + [p], check=True)
    return p
wh = sfx('whoosh', ['-f', 'lavfi', '-i', 'anoisesrc=d=0.55:c=pink:a=0.9', '-af', 'bandpass=f=900:w=1.6,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.25,volume=2.2'])
ht = sfx('hit', ['-f', 'lavfi', '-i', 'sine=f=70:d=0.4', '-af', 'afade=t=out:st=0.02:d=0.38,volume=3,aecho=0.6:0.5:60:0.3'])
pp = sfx('pop', ['-f', 'lavfi', '-i', 'sine=f=620:d=0.12', '-af', 'afade=t=out:st=0.01:d=0.11,volume=0.8'])
# ---- composicao final ----
inp = ['-i', src]; fc = []; cur = '0:v'; au = []
for k, (p, t, x, y, d_, snd) in enumerate(ov):
    inp += ['-itsoffset', f'{t:.2f}', '-i', p]; fc.append(f"[{cur}][{k + 1}:v]overlay=x={x}:y={y}:eof_action=pass[v{k}]"); cur = f'v{k}'
base = len(ov) + 1; sf = []
for k, (p, t, x, y, d_, snd) in enumerate(ov):
    files = [ht, pp] if snd == 'hit' else [wh]
    for q, fl in enumerate(files):
        inp += ['-i', fl]; idx = base + len(sf); ms = int((t + (0.0 if q == 0 else 0.0)) * 1000); sf.append(idx); fc.append(f'[{idx}:a]adelay={ms}|{ms},volume={0.45 if snd == "hit" else 0.35}[s{idx}]')
if sf:
    fc.append('[0:a]' + ''.join(f'[s{i}]' for i in sf) + f'amix=inputs={len(sf) + 1}:normalize=0:dropout_transition=0[aa]'); amap = '[aa]'
else: amap = '0:a'
cmd = ['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', ';'.join(fc), '-map', f'[{cur}]' if ov else '0:v', '-map', amap, '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', '-pix_fmt', 'yuv420p', dst]
r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
if r.returncode: print('ERRO', r.stderr[-600:]); sys.exit(1)
print(f'OK {dst} kw={len(kws)} cards={len(cards)} :: ' + ', '.join(f'{k[0]:.1f}s {k[2]}' for k in kws) + ' | ' + ', '.join(f'{c[0]:.1f}s {c[1]}' for c in cards))
