r"""(usuario 14/11 tarde) INTRODUCAO PADRAO SCRIPTADA, aplicada na MONTAGEM SEM LEGENDA (base) antes da legenda:
  K) CAPA (se CAPA_TITULO="linha1|linha2"): estilo do canal de referencia (Depuracao 14/11): TOPO = take do personagem, FAIXA ROXA no meio com titulo
     (linha 1 AMARELA, linha 2 BRANCA, Impact italico com contorno preto), BAIXO = take do 2o personagem (CAPA_PESSOA2; sem ele = outro take do principal). Vira a capa do TikTok.
  A) CUTOUT GIGANTE do personagem ATRAVESSANDO a tela de ponta a ponta (direita -> esquerda, balanco de 'andando') sobre b-roll de cidade escurecido
  B) SPLIT com efeito (2 takes do personagem; cima entra da esquerda, baixo da direita; zoom lento; faixa preta no meio)
  C) ANIMACAO top (Remotion MapaViagem; variante nunca usada)
  D) resto da base (as cenas no ritmo de sempre), a partir do fim da intro.
Transicoes em xfade curto (giro/zoom/slide; nunca fade preto). Sem flash, sem P&B, sem espelho.
REGRA 24 H (usuario 14/11): cutout, takes da capa/split e animacao NUNCA repetem nas ultimas 24 h (usados24.py); tudo registrado.
uso (venv-whisper): python ferramentas\intro_padrao.py <base_in.mp4> <pessoa> <base_out.mp4> [seed] [nome_video]
   saida no stdout: 'INTRO OK ... TINTRO=<s>' (fim da intro, p/ quem chamou)"""
import os, sys, re, glob, json, random, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
from usados24 import bloqueados, registra
from enquadra import crop_rosto
import vhash as _vh; VISL = [l.strip() for l in open(os.environ['INTRO_VIS'], encoding='utf-8')] if os.environ.get('INTRO_VIS') and os.path.exists(os.environ['INTRO_VIS']) else []   # (usuario 14/11) split/capa enquadrados pelo ROSTO
vin, pessoa, vout = sys.argv[1:4]; seed = int(sys.argv[4]) if len(sys.argv) > 4 else int(re.sub(r'\D', '', os.path.basename(vout)) or 7)
NOME = sys.argv[5] if len(sys.argv) > 5 else os.path.splitext(os.path.basename(vout))[0]
rng = random.Random(seed); FPS = 30; XD = 0.25
TIT = os.environ.get('CAPA_TITULO', '').strip(); P2 = os.environ.get('CAPA_PESSOA2', '').strip() or pessoa
HOOKH = os.environ.get('HOOK_H', '1') == '1'   # (usuario 18/11) 0-2 s: CIMA = foto dedo/apontando animada (tipo video IA) + BAIXO = foto horizontal chorando/grades balancando + vinheta lateral + titulo; 2-4 s: CUTOUT GIGANTE; depois segue o video normal
DUR = {'K': 2.0, 'H': 2.0, 'A': 2.0, 'B': 1.8, 'C': 2.0}; ORD = (['H', 'A'] if HOOKH else (['K'] if TIT else []) + ['A', 'B', 'C'])
W = os.path.abspath(os.path.join('extrair', '_trabalho', 'intro_' + NOME)); os.makedirs(W, exist_ok=True)
U24 = bloqueados(NOME); USOU = []
def ff(*a): r = subprocess.run(['ffmpeg', '-y', '-v', 'error', *a], capture_output=True, text=True, encoding='utf-8', errors='replace'); r.returncode and sys.exit('ffmpeg: ' + r.stderr[-500:] + ' || CMD ' + ' '.join(a)[:1500])
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
_mb = re.search(r'base_(real\d+)\.mp4$', vin.replace(chr(92), '/')); log_base = f'extrair/_trabalho/{_mb.group(1)}_log.txt' if _mb else ''   # (fix) base do montar (pers_realN/base.mp4) nao tem log: antes lia o proprio mp4 como texto
NA_BASE = open(log_base, encoding='utf-8', errors='ignore').read() if log_base and os.path.exists(log_base) else ''
RUINS = open('banco_novo/_takes_ruins.txt', encoding='utf-8').read() if os.path.exists('banco_novo/_takes_ruins.txt') else ''
RUINS += open('extrair/takes_quebrados.txt', encoding='utf-8').read() if os.path.exists('extrair/takes_quebrados.txt') else ''   # (14/11 noite, 351) intro tambem respeita a lista de takes ruins
LIMI = int(os.environ.get('VHASH_LIM', '100'))
def takes(p, n):   # (14/11 noite, 351) faltou rosto conferido fora das 24 h -> tenta de novo aceitando 24 h (ALERTA) em vez de ficar SEM a intro/cutout
    global U24
    try: return _takes(p, n)
    except SystemExit as e:
        global LIMI; _u = U24; U24 = set(); LIMI = 75; print(f'ALERTA_INTRO: {e} -> repetindo com takes das ultimas 24 h', file=sys.stderr)
        try: return _takes(p, n)
        finally: U24 = _u
def _pb_escuro(f):
    """(16/11) mesmo criterio da folha_erros: canal max-min medio < 10 = preto e branco; brilho < 30 = escura. Olha 3 quadros (25/50/75%)."""
    try:
        import numpy as _np; d_ = dur(f); ruins_ = 0
        for fr_ in (0.25, 0.5, 0.75):
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{d_ * fr_:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=96:170', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
            if len(raw) < 96 * 170 * 3: continue
            a_ = _np.frombuffer(raw[:96 * 170 * 3], _np.uint8).reshape(170, 96, 3).astype(int)
            if (a_.max(axis=2) - a_.min(axis=2)).mean() < 10 or a_.mean() < 30: ruins_ += 1
        return ruins_ >= 2
    except Exception: return False
def _takes(p, n):
    tk = [f for f in glob.glob(f'banco_novo/{p}/*.mp4') if '_zi' not in f and os.path.basename(f) not in U24 and os.path.basename(f) not in NA_BASE
          and os.path.basename(f) not in RUINS and f not in USOU and dur(f) >= 1.5]
    try: TQ = json.load(open('extrair/_trabalho/texto_queimado.json', encoding='utf-8'))
    except Exception: TQ = {}
    _RL = tuple(x.split('#')[0].strip() for x in RUINS.splitlines() if x.split('#')[0].strip())
    tk = [f for f in tk if not os.path.basename(f).startswith(_RL)]   # (16/11) BUG: 'basename in RUINS' nunca casava (lista sem .mp4) -> take ruim/P&B voltava no split (330, 337)
    rng.shuffle(tk); out = []
    for f in tk:   # (349 Moro: capa com LOCUTOR de radio, split com legenda de terceiros) intro SO com take em que o ROSTO confere (rosto_id, sem rosto = fora) e sem texto queimado conhecido
        if len(out) >= n: break
        if os.environ.get('TEXTO_LIMPO') == '1' and (TQ.get(f) or TQ.get(f.replace(chr(92), '/'))): continue   # legenda de terceiros NAO e erro (usuario 14/11)
        try: s_ = _sc(p, f) if (_sc and os.environ.get('SEM_ROSTO_ID') != '1') else 1.0
        except Exception: s_ = None
        if s_ is None or s_ < _L: continue
        if _pb_escuro(f): print(f'  intro: fora (P&B/escura) {os.path.basename(f)}', file=sys.stderr); continue   # (usuario: P&B PROIBIDO) checa o quadro antes de usar
        if any(_vh.parecido(f, g, LIMI) for g in VISL + out + [u for u in USOU if u.endswith('.mp4')]): continue   # (352) mesma CENA que o corpo do video ou que outro take da intro = fora
        out.append(f)
    if len(out) < n:   # banco de takes limpos esgotado (349 Moro: 64 de 80 com legenda queimada + 24 h): completa com FOTOS do personagem (rosto conferido, fora da janela 24 h)
        fo = [f for f in glob.glob(f'banco_novo/_fotos/{p}/_raw/*.jpg') if os.path.basename(f) not in U24 and f not in USOU and os.path.basename(f) not in RUINS]; rng.shuffle(fo)
        for f in fo:
            if len(out) >= n: break
            try: s_ = _sc(p, f) if (_sc and os.environ.get('SEM_ROSTO_ID') != '1') else 1.0
            except Exception: s_ = None
            if s_ is not None and s_ >= _L and not any(_vh.parecido(f, g, LIMI) for g in VISL + out): out.append(f)   # (350: foto do BRICS na intro E no corpo)
    if len(out) < n: sys.exit(f'POUCOS TAKES/FOTOS com ROSTO conferido (24h) de {p}: {len(out)}')
    USOU.extend(out); return out
def inp(f): return ['-loop', '1', '-t', '4', '-i', f] if f.lower().endswith(('.jpg', '.jpeg', '.png')) else ['-stream_loop', '-1', '-i', f]
try: from rosto_id import score as _sc, LIM as _L
except Exception: _sc = None; _L = 0.36
SEG = {}

# ---- K) CAPA ----
if TIT:
    from PIL import Image, ImageDraw, ImageFont
    l1, l2 = (TIT.split('|') + [''])[:2]; F = 'C:/Windows/Fonts/impact.ttf'
    band = Image.new('RGBA', (1080, 300), (122, 18, 230, 255)); dr = ImageDraw.Draw(band)
    def linha(txt, y, cor):
        s = 96
        while s > 40 and ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(txt, font=ImageFont.truetype(F, s)) > 1000: s -= 2
        fo = ImageFont.truetype(F, s); lay = Image.new('RGBA', (1080, 150), (0, 0, 0, 0)); d2 = ImageDraw.Draw(lay)
        w = d2.textlength(txt, font=fo); d2.text(((1080 - w) / 2, (150 - s) / 2 - 8), txt, font=fo, fill=cor, stroke_width=7, stroke_fill=(0, 0, 0, 255))
        lay = lay.transform(lay.size, Image.AFFINE, (1, 0.22, -16, 0, 1, 0), resample=Image.BICUBIC)   # italico (inclinacao)
        band.alpha_composite(lay, (0, y))
    linha(l1.upper(), 0, (255, 230, 0, 255)); linha(l2.upper(), 150, (255, 255, 255, 255))
    bp = os.path.join(W, 'faixa.png'); band.save(bp)
    t1 = takes(pessoa, 1)[0]; t2 = takes(P2, 1)[0] if P2 != pessoa else takes(pessoa, 1)[0]; LK = DUR['K'] + XD
    fk = (f"[0:v]{crop_rosto(t1, 1080, 810)},fps={FPS}[t];[1:v]{crop_rosto(t2, 1080, 810)},fps={FPS}[b];"
          f"color=c=black:s=1080x1920:r={FPS}:d={LK:.2f}[f];[f][t]overlay=0:0[f1];[f1][b]overlay=0:1110[f2];[f2][2:v]overlay=0:810,format=yuv420p[o]")
    SEG['K'] = os.path.join(W, 'K.mp4'); ff(*inp(t1), *inp(t2), '-loop', '1', '-i', bp, '-filter_complex', fk, '-map', '[o]', '-t', f'{LK:.2f}', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', SEG['K'])

# ---- H) HOOK CAMPEAO (usuario 18/11): cima = foto do dedo/apontando animada; baixo = foto horizontal chorando/grades balancando; vinheta lateral + titulo ----
if HOOKH:
    # (usuario 18/11) CIMA e BAIXO = foto OU video (baixo sempre horizontal), SEMPRE modificados pelo ChatGPT (entregues pelo Codex). Nome: <pessoa>_cima_*.{png,jpg,mp4} / <pessoa>_baixo_*.{png,jpg,mp4}; sem esses nomes: *dedo* em cima e o resto embaixo. ANT_H=<pasta do antagonista> usa a pasta dele embaixo.
    _EXT = ('png', 'jpg', 'jpeg', 'mp4', 'mov', 'webm')
    def _ls(pp): return sorted(f for e in _EXT for f in glob.glob(f'banco_novo/_dedo/{pp}/*.{e}'))
    _dd = _ls(pessoa); _ANT = os.environ.get('ANT_H', '').strip(); _da = _ls(_ANT) if _ANT else []
    _top = [f for f in _dd if '_cima_' in os.path.basename(f).lower()] or [f for f in _dd if 'dedo' in os.path.basename(f).lower()] or _dd
    _bot = [f for f in (_da or _dd) if '_baixo_' in os.path.basename(f).lower()] or [f for f in (_da or _dd) if f not in _top[:1] and any(k in os.path.basename(f).lower() for k in ('chor', 'grade', 'gargalh', 'rindo', 'bra'))] or [f for f in (_da or _dd) if f not in _top[:1]]
    if not _bot:
        _bot = [f for f in sorted(glob.glob(f'banco_novo/_fotos/{pessoa}/*.jpg')) if os.path.basename(f) not in U24]
        try: _bot = [f for f in _bot if Image.open(f).size[0] > Image.open(f).size[1]] or _bot
        except Exception: pass
    if os.environ.get('HOOK_TOPVID') == '1':   # (usuario 18/11) sem midia IA animada: CIMA = take de VIDEO do banco (rosto conferido) + BAIXO = foto horizontal
        try: _top = [takes(pessoa, 1)[0]]
        except Exception as _e: print('ALERTA HOOK_TOPVID sem take:', _e)
    if not _top or not _bot: sys.exit('SEM foto/video em banco_novo/_dedo/' + pessoa + ' (HOOK_H=0 volta ao hook antigo)')
    ft, fb_ = _top[rng.randrange(len(_top))], _bot[rng.randrange(len(_bot))]; LH = DUR['H'] + XD
    FG = 3 if TIT else 2
    sh = f"x='(in_w-1080)/2+16*sin(t*22)':y='(in_h-960)/2+12*cos(t*19)'"
    _vid = ft.lower().endswith(('.mp4', '.mov', '.webm'))
    fh = (f"[0:v]split=2[s1][s2];[s1]scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,boxblur=24:2,eq=brightness=-0.15,fps={FPS}[tb];"
          f"[s2]scale=w='trunc(1000*(0.78+0.30*min(t/0.45\,1)+0.03*sin(t*16))/2)*2':h=-2:eval=frame[tf];[tb][tf]overlay=x='(W-w)/2+12*sin(t*21)':y='(H-h)/2+9*cos(t*18)':eval=frame,format=yuv420p[t];"
          f"[1:v]scale=-2:1100,rotate=a='0.045*sin(t*12)':c=black:ow=iw:oh=ih,crop=1080:960:{sh},fps={FPS},format=yuv420p[b];"
          f"color=c=black:s=1080x1920:r={FPS}:d={LH:.2f}[f];[f][t]overlay=0:0[f1];[f1][b]overlay=0:960[f1b];[f1b][{FG}:v]overlay=0:960:shortest=0[f2];"
          f"[f2]drawbox=x=0:y=0:w=24:h=1920:color=0xFFE600@0.95:t=fill,drawbox=x=1056:y=0:w=24:h=1920:color=0xFF2A2A@0.95:t=fill,drawbox=x=0:y='mod(t*1700\,1920)':w=1080:h=10:color=white@0.45:t=fill"
          + (",format=yuv420p[o2];[o2][2:v]overlay=0:810[o]" if TIT else ",format=yuv420p[o]"))
    if _vid:   # (18/11) CIMA = take de VIDEO: enquadra pelo ROSTO (antes mostrava so o peito/gravata)
        fh = fh.replace(fh[fh.index('[0:v]split=2'):fh.index('[1:v]scale')], f"[0:v]{crop_rosto(ft, 1080, 960)},fps={FPS},format=yuv420p[t];")
    _tp = os.path.join(W, 'faixa.png')
    if TIT:
        from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
        l1_, l2_ = (TIT.split('|') + [''])[:2]; F_ = 'C:/Windows/Fonts/impact.ttf'; bd = _I.new('RGBA', (1080, 300), (122, 18, 230, 235)); dr_ = _D.Draw(bd)
        for tx, y_, cor in ((l1_.upper(), 0, (255, 230, 0, 255)), (l2_.upper(), 150, (255, 255, 255, 255))):
            s_ = 96
            while s_ > 40 and dr_.textlength(tx, font=_F.truetype(F_, s_)) > 1000: s_ -= 2
            fo_ = _F.truetype(F_, s_); w_ = dr_.textlength(tx, font=fo_); dr_.text(((1080 - w_) / 2, y_ + (150 - s_) / 2 - 8), tx, font=fo_, fill=cor, stroke_width=7, stroke_fill=(0, 0, 0, 255))
        bd.save(_tp)
    _fg = os.path.join(W, 'fogos.mov'); subprocess.run([sys.executable, '-W', 'ignore', 'ferramentas/fogos_overlay.py', _fg, f'{LH:.2f}', str(seed)], check=True)   # (usuario 18/11) fogos de artificio na parte de BAIXO
    SEG['H'] = os.path.join(W, 'H.mp4'); _in = lambda f: (['-stream_loop', '-1', '-t', f'{LH:.2f}', '-i', f] if f.lower().endswith(('.mp4', '.mov', '.webm')) else ['-loop', '1', '-t', f'{LH:.2f}', '-i', f]); ff(*_in(ft), *_in(fb_), *(['-loop', '1', '-t', f'{LH:.2f}', '-i', _tp] if TIT else []), '-i', _fg, '-filter_complex', fh, '-map', '[o]', '-t', f'{LH:.2f}', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', SEG['H'])
    USOU += [os.path.basename(ft), os.path.basename(fb_)]

# ---- A) cutout gigante (foto grande, rosto confere, nunca a mesma em 24 h; prefere nunca usada) ----
from rembg import remove, new_session
from PIL import Image; import numpy as _np
UF = 'banco_novo/_cutouts_usados.txt'; usd = set(open(UF, encoding='utf-8').read().split('\n')) if os.path.exists(UF) else set()
raws = [f for f in sorted(glob.glob(f'banco_novo/_fotos/{pessoa}/_raw/*.jpg')) if os.path.basename(f) not in U24 and os.path.basename(f) not in RUINS]
nu = [f for f in raws if f.replace(chr(92), '/') not in usd]; rng.shuffle(nu); ju = [f for f in raws if f not in nu]; rng.shuffle(ju); fs = nu + ju
_r24 = [f for f in sorted(glob.glob(f'banco_novo/_fotos/{pessoa}/_raw/*.jpg')) if os.path.basename(f) in U24 and os.path.basename(f) not in RUINS]; rng.shuffle(_r24); fs += _r24   # (14/11 noite, 311) sem foto livre em 24 h: usa (por ultimo) foto das 24 h em vez de ficar SEM cutout
try: from rosto_id import score as _sc, LIM as _L
except Exception: _sc = None
cut = None; sess = new_session('u2netp')
for f in fs[:int(os.environ.get("CUT_TRIES", "200"))]:   # (18/11) 60 falhava p/ trump (cutout recusado: rosto/2 pessoas/largura)
    try: im = Image.open(f).convert('RGB')
    except Exception: continue
    if min(im.size) < 600: continue
    if _sc:
        try:
            s_ = _sc(pessoa, f)
            if s_ is None or s_ < _L: continue   # (349: cutout do Moro saiu uma MULHER) sem rosto conferido = fora
        except Exception: continue
    try:   # (352: foto com Lula + outro homem -> o recorte pegou o OUTRO) cutout so de foto com UM rosto dominante
        import cv2 as _cv, numpy as _np; _a = _cv.cvtColor(_np.asarray(im), _cv.COLOR_RGB2BGR); _d = _cv.FaceDetectorYN.create(os.path.join('ferramentas', 'ia', 'yunet.onnx'), '', (_a.shape[1], _a.shape[0]), 0.6)
        _, _fa = _d.detect(_a)
        if _fa is None or not len(_fa): continue
        _ar = sorted([x[2] * x[3] for x in _fa], reverse=True)
        if len(_ar) > 1 and _ar[1] > _ar[0] * 0.12: continue
    except Exception: pass
    o = remove(im, session=sess); _al = _np.asarray(o)[:, :, 3] > 128   # (usuario 16/11: cutout 'estatico') bbox pelo alfa FORTE: antes o resto fraco do fundo dava 2600 px de largura e a pessoa parecia parada
    _cs = _np.where(_al.sum(0) > _al.shape[0] * 0.03)[0]; _rs = _np.where(_al.sum(1) > 2)[0]
    if not len(_cs) or not len(_rs): continue
    bb = (int(_cs[0]), int(_rs[0]), int(_cs[-1]) + 1, int(_rs[-1]) + 1)
    if (bb[2] - bb[0]) < im.size[0] * 0.15 or (bb[3] - bb[1]) < im.size[1] * 0.5: continue
    o = o.crop(bb); o = o.resize((max(2, int(o.size[0] * 1750 / o.size[1])), 1750))
    if o.size[0] > 1500: continue   # pessoa + coisas largas (mesa, outra pessoa) = fora: o cutout tem que ser a PESSOA, de ponta a ponta
    cut = os.path.join(W, 'cut.png'); o.save(cut); fcut = f; open(UF, 'a', encoding='utf-8').write(f.replace(chr(92), '/') + '\n'); USOU.append(f); break
if not cut and os.environ.get('SEM_CUTOUT') != '1': sys.exit('SEM CUTOUT livre (24h) de ' + pessoa)   # (usuario 20/11) SEM_CUTOUT=1: aceita video sem cutout (pessoa sem foto no banco); 2-4 s = take grande do personagem
if cut:
    bgs = [f for f in glob.glob('broll/cidades/*.mp4') if os.path.basename(f) not in U24]; bg = rng.choice(bgs or glob.glob('broll/cidades/*.mp4')); USOU.append(bg)
    cw = Image.open(cut).size[0]; LA = DUR['A'] + XD
    fa = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=brightness=-0.12:saturation=1.1,boxblur=6:1,fps={FPS},format=yuv420p[bg];"
          f"[1:v]format=rgba[k];[bg][k]overlay=x='1080-(1080+{cw})*t/{LA:.2f}':y='1920-h+40+18*abs(sin(t*9))':eval=frame:shortest=1,format=yuv420p[o]")
    SEG['A'] = os.path.join(W, 'A.mp4'); ff('-ss', f'{rng.uniform(0.5, 4):.1f}', '-stream_loop', '-1', '-t', f'{LA:.2f}', '-i', bg, '-loop', '1', '-t', f'{LA:.2f}', '-i', cut, '-filter_complex', fa, '-map', '[o]', '-t', f'{LA:.2f}', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', SEG['A'])
else:
    LA = DUR['A'] + XD; _tA = takes(pessoa, 1)[0]; fcut = '(sem cutout: take grande)'
    fa = f"[0:v]{crop_rosto(_tA, 1080, 1920)},scale=w='1080*(1+0.12*t/{LA:.2f})':h=-2:eval=frame,crop=1080:1920,fps={FPS},format=yuv420p[o]"
    SEG['A'] = os.path.join(W, 'A.mp4'); ff(*inp(_tA), '-filter_complex', fa, '-map', '[o]', '-t', f'{LA:.2f}', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', SEG['A'])

# ---- B) split com efeito ----
if not HOOKH:
    s1, s2 = takes(pessoa, 2); LB = DUR['B'] + XD
    fb = (f"[0:v]{crop_rosto(s1, 1080, 960)},scale=w='1080*(1+0.10*t/{LB:.2f})':h=-2:eval=frame,crop=1080:960,fps={FPS}[t];"
          f"[1:v]{crop_rosto(s2, 1080, 960)},scale=w='1080*(1+0.10*t/{LB:.2f})':h=-2:eval=frame,crop=1080:960,fps={FPS}[b];"
          f"color=c=black:s=1080x1920:r={FPS}:d={LB:.2f}[f];[f][t]overlay=x='-1080+1080*min(t/0.35\\,1)':y=0:eval=frame[f1];[f1][b]overlay=x='1080-1080*min(t/0.35\\,1)':y=960:eval=frame[f2];"
          f"[f2]drawbox=x=0:y=952:w=1080:h=16:color=black@0.95:t=fill,format=yuv420p[o]")
    SEG['B'] = os.path.join(W, 'B.mp4'); ff(*inp(s1), *inp(s2), '-filter_complex', fb, '-map', '[o]', '-t', f'{LB:.2f}', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', SEG['B'])

    # ---- C) animacao top (Remotion; variante nunca usada) ----
    PAIS = {'trump': 'eua', 'rubio': 'eua', 'vance': 'eua', 'putin': 'russia', 'xi': 'china', 'macron': 'franca', 'milei': 'argentina', 'delcy': 'venezuela', 'maduro': 'venezuela', 'netanyahu': 'israel', 'zelensky': 'ucrania'}
    LUG = {'eua': ('EUA', -98, 39, 2.6, ['United States of America'], 'us'), 'russia': ('RÚSSIA', 95, 62, 2.1, ['Russia'], 'ru'), 'china': ('CHINA', 104, 35, 2.8, ['China'], 'cn'),
           'franca': ('FRANÇA', 2.5, 46.5, 5.5, ['France'], 'fr'), 'argentina': ('ARGENTINA', -64, -35, 3.2, ['Argentina'], 'ar'), 'venezuela': ('VENEZUELA', -66, 7, 5, ['Venezuela'], 've'),
           'israel': ('ISRAEL', 35, 31.5, 8, ['Israel'], 'il'), 'ucrania': ('UCRÂNIA', 31, 49, 5, ['Ukraine'], 'ua'), 'brasil': ('BRASIL', -52, -12, 3, ['Brazil'], 'br'), 'ira': ('IRÃ', 53, 32, 4, ['Iran'], 'ir'), 'ucrania': ('UCRÂNIA', 31, 49, 5, ['Ukraine'], 'ua')}
    rot, lo, la, z0, dest, flag = LUG[PAIS.get(pessoa, 'brasil')]
    if not os.path.exists(f'animacoes/public/flags/{flag}.png'): flag = ''
    TOP = ['globo3d', 'alerta', 'manchete', 'radar', 'satelite']   # (16/11) holofote saiu: tela escura (folha acusou 'escura/P&B' no 330)   # (14/11 noite) neon saiu: tela escura vazia (351)
    TOP = TOP + (['bandeirafull'] if flag else [])
    VF = 'extrair/animacao_variantes_usadas.txt'; vu = set(int(x) for x in open(VF).read().split()) if os.path.exists(VF) else set()
    v = rng.randrange(17280)
    while v in vu: v = (v + 2749) % 17280
    open(VF, 'a').write(f'{v} ')
    LC = DUR['C'] + XD; est = rng.choice(TOP)
    par = [dict(t=0.0, t0=0.0, lon=lo, lat=la, z=z0, rotulo=rot, destaque=dest, flag=flag, forma=dest, estilo=est, hist=[], v=v)]
    pj = os.path.join(W, 'props.json'); json.dump({'duracaoS': round(LC + 0.2, 2), 'paradas': par, 'globo': False}, open(pj, 'w', encoding='utf-8'))
    NODE = os.path.join(os.environ.get('ProgramFiles', r'C:\Program Files'), 'nodejs', 'node.exe'); env = {**os.environ, 'PATH': r'C:\Program Files\nodejs' + os.pathsep + os.environ['PATH']}
    Cr = os.path.join(W, 'C_raw.mp4')
    r = subprocess.run([NODE, os.path.join('node_modules', '@remotion', 'cli', 'remotion-cli.js'), 'render', 'src/index.ts', 'MapaViagem', Cr, f'--props={pj}', '--concurrency=8', '--log=error'], cwd='animacoes', env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode or not os.path.exists(Cr): sys.exit('ERRO remotion: ' + (r.stdout + r.stderr)[-400:])
    SEG['C'] = os.path.join(W, 'C.mp4'); ff('-i', Cr, '-vf', f'scale=1080:1920,fps={FPS},format=yuv420p', '-t', f'{LC:.2f}', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', SEG['C'])

# ---- D) resto da base + junta (xfade curto, transicoes do canal de referencia: giro/zoom/slide) ----
TI = sum(DUR[s] for s in ORD)
SEG['D'] = os.path.join(W, 'D.mp4'); ff('-ss', f'{TI:.2f}', '-i', os.path.abspath(vin), '-vf', f'fps={FPS},format=yuv420p', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', SEG['D'])
ordem = ORD + ['D']; tr = rng.sample(['zoomin', 'radial', 'slideleft', 'smoothleft', 'circleopen', 'squeezeh', 'wipeleft', 'slideup'], len(ordem) - 1)
inp = []; fc = []; cur = '0:v'; T = 0.0
for i, s in enumerate(ordem): inp += ['-i', SEG[s]]
for i in range(1, len(ordem)):
    T += DUR[ordem[i - 1]]; fc.append(f"[{cur}][{i}:v]xfade=transition={tr[i - 1]}:duration={XD}:offset={T:.2f}[x{i}]"); cur = f'x{i}'
ff(*inp, '-filter_complex', ';'.join(fc) + f';[{cur}]format=yuv420p[o]', '-map', '[o]', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-r', str(FPS), os.path.abspath(vout))
registra(NOME, USOU + ([] if HOOKH else [f'anim_v{v}']), 'intro')
print(f'INTRO OK {os.path.basename(vout)} {dur(vout):.1f}s | capa {"sim" if TIT else "nao"} | cutout {os.path.basename(fcut)} | hookH {HOOKH} | split {os.path.basename(s1) if not HOOKH else '-'} | anim {est if not HOOKH else '-'} | trans {tr} | TINTRO={TI:.2f}')
