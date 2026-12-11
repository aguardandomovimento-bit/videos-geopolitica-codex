r"""HOOK FX (usuario 16/11, Opus): efeitos que o USUARIO poe no CapCut nos primeiros ~12 s, extraidos dos 14 videos de G:\Meu Drive\Depuracao
(nosso v3_realN x o refinado dele: ele so mexe no GANCHO; o resto do video fica igual). Analise: PASSAGEM_DA_FAIXA\ANALISE_DEPURACAO_16-11.md
Aplica, por cima do video PRONTO (com legenda), sem mexer no audio nem na duracao:
  - FOTO DO DEDO DO MEIO (banco_novo\_dedo\<pessoa>\*.png) abrindo o video: entra com pulo, fogos de artificio em volta, sai deslizando (~0,2-2,6 s), tamanho moderado embaixo.
  - ABERTURA com linhas de velocidade (manga) nos 0,4 s iniciais.
  - FILME (moldura de pelicula com furos, rolando) 0,3-3,5 s.
  - Em CADA CORTE dos primeiros HFX_T s (padrao 12): um efeito sorteado sem repetir o anterior:
      brilho (explosao de faiscas douradas), zoomblur (zoom radial), velocidade (linhas manga), glitch (fatias + RGB),
      rec (moldura REC + punch zoom), neon (borda vermelha/azul piscando), grade4 (tela em 4), tremor (rapido).
  Proibidos respeitados: sem flash branco, sem P&B, sem espelho, sem escurecer a tela.
uso (venv-whisper): python ferramentas\hook_fx.py in.mp4 out.mp4 <pessoa> [seed]   Env: HFX_T=12, DEDO=0 desliga a foto, HFX=0 nao faz nada (copia)."""
import os, sys, glob, random, subprocess, math, shutil
import numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
ent, saida, pessoa = sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else '')
seed = int(sys.argv[4]) if len(sys.argv) > 4 else (abs(hash(os.path.basename(saida))) % 10000)
rng = random.Random(seed); nrng = np.random.default_rng(seed)
if os.environ.get('HFX', '1') == '0': shutil.copy(ent, saida); print('HFX=0 copia'); sys.exit(0)
W, H, FPS = 1080, 1920, 30; T = float(os.environ.get('HFX_T', '12'))
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
D = dur(ent); T = min(T, D - 0.5); N = int(T * FPS)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', ent, '-t', f'{T:.3f}', '-vf', f'fps={FPS},scale={W}:{H},format=rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8)[: (len(raw) // (W * H * 3)) * W * H * 3].reshape(-1, H, W, 3).copy(); N = len(fr)
# ---- cortes ----
peq = np.array([cv2.resize(f, (54, 96)).astype(np.float32) for f in fr]); dif = np.abs(np.diff(peq, axis=0)).mean(axis=(1, 2, 3))
cortes = [i + 1 for i, v in enumerate(dif) if v > float(os.environ.get("HFX_LIM", "20")) and i + 1 > 8]
cc = []
for c in cortes:
    if not cc or c - cc[-1] >= 9: cc.append(c)
EF = ['brilho', 'zoomblur', 'velocidade', 'glitch', 'rec', 'neon', 'tremor']   # (usuario 21/11) grade4 (tela em 4 quadradinhos, 'visao de mosca') REMOVIDO: muito ruim
plano = {}; ant = None; usou = []   # (usuario 16/11) VARIEDADE e MUDANCAS, nada uniforme: cada efeito no maximo 1x por video (2x so se os cortes esgotarem a lista)
for c in cc:
    pool = [x for x in EF if x != ant and x not in usou] or [x for x in EF if x != ant]
    e = rng.choice(pool); ant = e; plano[c] = e; usou.append(e)
FILME = (0.3, rng.uniform(1.0, 1.8)) if rng.random() < 0.35 else None   # moldura de filme: so em ~1/3 dos videos e curta (antes 0,3-3,5 s em todos = uniforme)
# ---- utilidades de desenho ----
def add(base, lay, a):   # composicao 'tela' aditiva limitada
    return np.clip(base.astype(np.int16) + (lay.astype(np.float32) * a).astype(np.int16), 0, 255).astype(np.uint8)
def velocidade(img, k, forte=1.0):
    lay = np.zeros_like(img); cx, cy = W / 2, H / 2; r = random.Random(seed * 31 + k)
    for _ in range(int(46 * forte)):
        ang = r.uniform(0, 2 * math.pi); r0 = r.uniform(0.42, 0.62) * H; r1 = 1.4 * H; lw = r.uniform(0.012, 0.04)
        p = [(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang - lw) * r1, cy + math.sin(ang - lw) * r1), (cx + math.cos(ang + lw) * r1, cy + math.sin(ang + lw) * r1)]
        cv2.fillPoly(lay, [np.array(p, np.int32)], (255, 255, 255))
    m = lay[..., :1] > 0; return np.where(m, lay, img)
def zoomblur(img, s):
    acc = img.astype(np.float32); n = 6
    for j in range(1, n):
        z = 1 + s * j / n; ww, hh = int(W / z), int(H / z); x0, y0 = (W - ww) // 2, (H - hh) // 2
        acc += cv2.resize(img[y0:y0 + hh, x0:x0 + ww], (W, H)).astype(np.float32)
    return (acc / n).astype(np.uint8)
def zoom(img, z):
    ww, hh = int(W / z), int(H / z); x0, y0 = (W - ww) // 2, (H - hh) // 2; return cv2.resize(img[y0:y0 + hh, x0:x0 + ww], (W, H))
def brilho(img, k, prog):
    lay = np.zeros_like(img); r = random.Random(seed * 7 + k)
    for _ in range(int(260 * (1 - prog) + 40)):
        x = r.gauss(W / 2, W * 0.35 * (0.3 + prog)); y = r.gauss(H / 2, H * 0.3 * (0.3 + prog)); s = r.randint(3, 14)
        col = (255, r.randint(170, 225), r.randint(20, 90))
        cv2.circle(lay, (int(x), int(y)), s, col, -1)
        if s > 9: cv2.line(lay, (int(x) - 3 * s, int(y)), (int(x) + 3 * s, int(y)), col, 2); cv2.line(lay, (int(x), int(y) - 3 * s), (int(x), int(y) + 3 * s), col, 2)
    glow = cv2.GaussianBlur(lay, (0, 0), 14)
    warm = np.zeros_like(img); warm[:] = (255, 170, 40)
    out = add(img, warm, 0.18 * (1 - prog)); out = add(out, glow, 1.2); return add(out, lay, 0.9)
def glitch(img, k):
    r = random.Random(seed * 13 + k); out = img.copy()
    for _ in range(9):
        y = r.randint(0, H - 60); h = r.randint(20, 160); dx = r.randint(-140, 140); out[y:y + h] = np.roll(out[y:y + h], dx, axis=1)
    o2 = out.copy(); o2[..., 0] = np.roll(out[..., 0], 14, axis=1); o2[..., 2] = np.roll(out[..., 2], -14, axis=1); return o2
def rec(img, i):
    out = img.copy(); c = (255, 255, 255); L = 90; m = 110
    for (x, y, sx, sy) in [(m, m + 120, 1, 1), (W - m, m + 120, -1, 1), (m, H - m - 160, 1, -1), (W - m, H - m - 160, -1, -1)]:
        cv2.line(out, (x, y), (x + sx * L, y), c, 6); cv2.line(out, (x, y), (x, y + sy * L), c, 6)
    if (i // 8) % 2 == 0: cv2.circle(out, (m + 30, m + 50), 16, (255, 30, 30), -1)
    cv2.putText(out, 'REC', (m + 58, m + 66), cv2.FONT_HERSHEY_SIMPLEX, 1.4, c, 4, cv2.LINE_AA)
    cv2.rectangle(out, (W - m - 110, m + 28), (W - m - 10, m + 72), c, 4); cv2.rectangle(out, (W - m - 100, m + 38), (W - m - 40, m + 62), c, -1)
    cx, cy = W // 2, H // 2; cv2.rectangle(out, (cx - 70, cy - 70), (cx + 70, cy + 70), c, 3); return out
def neon(img, i):
    out = img.copy(); col = (255, 40, 60) if (i // 4) % 2 == 0 else (40, 140, 255); lay = np.zeros_like(img)
    cv2.rectangle(lay, (8, 8), (W - 8, H - 8), col, 22); glow = cv2.GaussianBlur(lay, (0, 0), 18); out = add(out, glow, 1.4); return add(out, lay, 1.0)
def grade4(img): s = cv2.resize(img, (W // 2, H // 2)); return np.vstack([np.hstack([s, s]), np.hstack([s, s])])
def tremor(img, i): dx, dy = int(math.sin(i * 2.3) * 22), int(math.cos(i * 1.7) * 22); return np.roll(np.roll(zoom(img, 1.06), dx, axis=1), dy, axis=0)
FURO = None
def filme(img, i):
    out = img.copy(); bw = 70; out[:, :bw] = (out[:, :bw] * 0.1).astype(np.uint8); out[:, -bw:] = (out[:, -bw:] * 0.1).astype(np.uint8)
    off = (i * 14) % 120
    for y in range(-120 + off, H, 120):
        for x in (18, W - bw + 18): cv2.rectangle(out, (x, y), (x + 34, y + 60), (235, 235, 235), -1)
    return out
# ---- foto do dedo + fogos ----
# (usuario 16/11) FOTO DE ABERTURA (0-2 s, embaixo, horizontal) em 3 VARIACOES, rodizio (a menos usada vai):
#   'fogos'  = foto do personagem + fogos de artificio  (banco_novo\_dedo\<p>\*fogos*.png; sem ela = foto do banco_novo\_fotos\<p>\_raw)
#   'grades' = personagem CHORANDO ATRAS DAS GRADES     (*grades*.png pronto, ou *chorando*.png + grades desenhadas aqui; sem fogos)
#   'dedo'   = personagem dando DEDO DO MEIO + fogos      (*dedo*.png)
#   Depois da foto (2 s) vem o CUTOUT GIGANTE de ponta a ponta (intro_padrao.py: capa K dura 2,0 s, cutout A comeca em 2,0 s).
#   Faltou o tipo p/ o personagem -> anotado em banco_novo\_dedo\_faltam_chatgpt.txt: o Code abre o ChatGPT do usuario, pede e salva como <p>_<tipo>N.png.
DEDO = None; TIPO = ''
def _grades(im):
    out = (im.astype(np.float32) * 0.82).astype(np.uint8); h_, w_ = out.shape[:2]; esp = max(70, w_ // 11)
    for x in range(esp // 2, w_, esp):
        cv2.rectangle(out, (x - 13, 0), (x + 13, h_), (45, 45, 50), -1); cv2.line(out, (x - 5, 0), (x - 5, h_), (150, 150, 160), 4)
    for y in (int(h_ * 0.12), int(h_ * 0.88)): cv2.rectangle(out, (0, y - 14), (w_, y + 14), (40, 40, 45), -1); cv2.line(out, (0, y - 6), (w_, y - 6), (140, 140, 150), 3)
    return out
HB, YB = 810, 1110   # (17/11) area de baixo que a foto/video preenche
def _cover(p, modo=''):
    """Devolve lista de frames RGB 1080x810 (cover, rosto no terco de cima) de uma foto (1 frame) ou video (ate 60 frames em loop)."""
    def fit(im, h=HB):
        sc = max(1080 / im.shape[1], h / im.shape[0]); im = cv2.resize(im, (int(round(im.shape[1] * sc)), int(round(im.shape[0] * sc))))
        x0 = (im.shape[1] - 1080) // 2; y0 = int((im.shape[0] - h) * 0.2); return im[y0:y0 + h, x0:x0 + 1080]
    if p.lower().endswith(('.mp4', '.mov', '.webm')):
        cap = cv2.VideoCapture(p); fs_ = []
        while len(fs_) < 60:
            ok, fr0 = cap.read()
            if not ok:
                if not fs_: break
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0); continue
            fs_.append(fit(cv2.cvtColor(fr0, cv2.COLOR_BGR2RGB)))
        cap.release(); return fs_ or None
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB); im = fit(im)
    return [_grades(im) if modo == 'grades' else im]
# HERO (usuario 17/11): VIDEO 9:16 do personagem principal em cena forte (chorando, atras das grades, dedo do meio, apontando, gargalhada), gerado pelo MATUTO no GPT, em cima (y=0..810) nos 2 s do gancho.
HERO = None
if os.environ.get('HERO', '1') != '0' and pessoa:
    _hv = sorted(glob.glob(f'banco_novo/_dedo/{pessoa}/*hero*.mp4') + glob.glob(f'banco_novo/_dedo/{pessoa}/*hero*.webm'))
    if _hv:
        _us = open('banco_novo/_dedo/_usadas_log.txt', encoding='utf-8').read().split(chr(10)) if os.path.exists('banco_novo/_dedo/_usadas_log.txt') else []
        _hv.sort(key=lambda f: (_us.count(f.replace(chr(92), '/')), rng.random())); HERO = _cover(_hv[0]); open('banco_novo/_dedo/_usadas_log.txt', 'a', encoding='utf-8').write(_hv[0].replace(chr(92), '/') + chr(10))
    else:
        _fl = 'banco_novo/_dedo/_faltam_chatgpt.txt'
        if f'{pessoa}|hero_video' not in (open(_fl, encoding='utf-8').read() if os.path.exists(_fl) else ''): open(_fl, 'a', encoding='utf-8').write(f'{pessoa}|hero_video' + chr(10))
if os.environ.get('DEDO', '1') != '0' and pessoa:
    P = f'banco_novo/_dedo/{pessoa}/'
    op = {'dedo': sorted(glob.glob(P + '*dedo*.png') + glob.glob(P + '*dedo*.mp4')), 'grades': sorted(glob.glob(P + '*grades*.png') + glob.glob(P + '*chorando*.png') + glob.glob(P + '*grades*.mp4') + glob.glob(P + '*chorando*.mp4')),
          'fogos': sorted(glob.glob(P + '*fogos*.png')) or sorted(glob.glob(f'banco_novo/_fotos/{pessoa}/_raw/*.jpg'))}
    FL = 'banco_novo/_dedo/_faltam_chatgpt.txt'
    for k in ('dedo', 'grades'):
        if not op[k] and f'{pessoa}|{k}' not in (open(FL, encoding='utf-8').read() if os.path.exists(FL) else ''): open(FL, 'a', encoding='utf-8').write(f'{pessoa}|{k}\n')
    US = 'banco_novo/_dedo/_usadas_log.txt'; usad = open(US, encoding='utf-8').read().split('\n') if os.path.exists(US) else []
    TL = 'banco_novo/_dedo/_tipos_log.txt'; tl = open(TL, encoding='utf-8').read().split('\n') if os.path.exists(TL) else []
    tipos = [k for k in ('dedo', 'grades', 'fogos') if op[k]]
    if os.environ.get('HFX_TIPO') in tipos: tipos = [os.environ['HFX_TIPO']]
    if tipos:
        TIPO = min(tipos, key=lambda k: (tl.count(k), rng.random())); cand = op[TIPO]
        if TIPO == 'fogos' and not glob.glob(P + '*fogos*.png'): rng.shuffle(cand)
        cand.sort(key=lambda f: usad.count(f.replace(chr(92), '/')))
        p = cand[0]; open(US, 'a', encoding='utf-8').write(p.replace(chr(92), '/') + '\n'); open(TL, 'a', encoding='utf-8').write(TIPO + '\n')
        # (usuario 17/11) a foto/video de baixo PREENCHE TODA a metade inferior (1080x810, y=1110..1920, onde estava o take de baixo da capa): cover + corte enviesado p/ o rosto. Sem borda, sem lacuna.
        DEDO = _cover(p, 'grades' if (TIPO == 'grades' and 'grades' not in os.path.basename(p)) else '')
D0, D1 = 0.0, 2.0   # (usuario 16/11) foto do dedo/chorando dura 0-2 s, HORIZONTAL na largura toda. Faltou foto de personagem (dedo do meio / chorando)? o Code abre o ChatGPT do usuario, pede a imagem e salva em banco_novo\_dedo\<pessoa>\<pessoa>_dedo*.png
FOG = []
r_ = random.Random(seed * 5)
for b in range(7):
    t0 = D0 + 0.05 + b * 0.3; cx, cy = r_.uniform(120, W - 120), r_.uniform(1050, 1800); col = r_.choice([(255, 60, 60), (255, 210, 40), (60, 200, 255), (120, 255, 90), (255, 90, 230)])
    FOG.append((t0, cx, cy, col, [(r_.uniform(0, 2 * math.pi), r_.uniform(260, 620)) for _ in range(48)]))
def fogos(img, t):
    lay = np.zeros_like(img); on = False
    for t0, cx, cy, col, ps in FOG:
        a = t - t0
        if 0 <= a <= 0.9:
            on = True
            for ang, v in ps:
                x = cx + math.cos(ang) * v * a; y = cy + math.sin(ang) * v * a + 380 * a * a
                cv2.circle(lay, (int(x), int(y)), max(3, int(12 * (1 - a))), col, -1)
                xb = cx + math.cos(ang) * v * max(0, a - 0.08); yb = cy + math.sin(ang) * v * max(0, a - 0.08) + 380 * max(0, a - 0.08) ** 2
                cv2.line(lay, (int(xb), int(yb)), (int(x), int(y)), col, 2)
    if not on: return img
    return add(add(img, cv2.GaussianBlur(lay, (0, 0), 10), 1.3), lay, 1.0)
def dedo(img, t, i=0):
    """(17/11) HERO (video do personagem) em cima + foto/video de baixo PREENCHENDO a metade inferior toda; pulo de entrada so por zoom >= 1 (nunca deixa lacuna); sai deslizando."""
    if not (D0 <= t <= D1) or (DEDO is None and HERO is None): return img
    a = t - D0; L = D1 - D0; out = img.copy(); k = int(a * FPS)
    sx = int(W * 1.2 * ((a - (L - 0.3)) / 0.3)) if a > L - 0.3 else 0   # saida: desliza p/ a direita
    def poe(frames, y0, h):
        fr_ = frames[k % len(frames)]; z = (1.0 + 0.10 * (1 - min(a / 0.2, 1))) if a < 0.2 else 1.0   # entra de zoom 1.10 -> 1.0 (sempre cobre a area)
        if z > 1.0:
            zz = cv2.resize(fr_, (int(1080 * z), int(h * z))); ox = (zz.shape[1] - 1080) // 2; oy = (zz.shape[0] - h) // 2; fr_ = zz[oy:oy + h, ox:ox + 1080]
        if sx > 0: out[y0:y0 + h, sx:] = fr_[:, :W - sx] if sx < W else out[y0:y0 + h, sx:]
        else: out[y0:y0 + h] = fr_
    if HERO is not None: poe(HERO, 0, HB)
    if DEDO is not None: poe(DEDO, YB, HB)
    return out
# ---- render ----
ativo = {}
for c, e in plano.items():
    n = {'rec': 26, 'grade4': 12, 'neon': 14, 'brilho': 12, 'zoomblur': 8, 'velocidade': 9, 'glitch': 7, 'tremor': 8}[e]
    for j in range(n):
        if c + j < N and (c + j) not in ativo: ativo[c + j] = (e, j, n)
# (usuario 17/11) CUTOUT GIGANTE (2,0-4,25 s) SOZINHO: nenhum efeito/moldura por cima dele (o do Moraes ficou lindo, mas 'coisa por cima' estragou)
for _i in list(ativo):
    if D1 * FPS <= _i < (D1 + 2.3) * FPS: del ativo[_i]
tmp = saida[:-4] + '_hfx_v.mp4'
pw = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
for i in range(N):
    t = i / FPS; f = fr[i]
    if i in ativo:
        e, j, n = ativo[i]; pr = j / n
        if e == 'brilho': f = brilho(f, i, pr)
        elif e == 'zoomblur': f = zoomblur(f, 0.35 * (1 - pr))
        elif e == 'velocidade': f = velocidade(f, i)
        elif e == 'glitch': f = glitch(f, i)
        elif e == 'rec': f = rec(zoom(f, 1.0 + 0.35 * min(pr * 3, 1)), i)
        elif e == 'neon': f = neon(f, i)
        elif e == 'grade4': f = grade4(f)
        elif e == 'tremor': f = tremor(f, i)
    if t < 0.4: f = velocidade(zoomblur(f, 0.25 * (1 - t / 0.4)), i, 1.2)
    if FILME and FILME[0] <= t <= min(FILME[1], D1 - 0.05): f = filme(f, i)   # (17/11) filme so ate o fim do gancho; nunca sobre o cutout
    f = dedo(f, t, i); f = f if TIPO == 'grades' else fogos(f, t)   # (17/11) fogos POR CIMA da foto/video que preenche
    pw.stdin.write(np.ascontiguousarray(f).tobytes())
pw.stdin.close(); pw.wait()
TE = N / FPS
fc = f"[1:v]fps={FPS},scale={W}:{H},trim=start={TE:.4f},setpts=PTS-STARTPTS,format=yuv420p[r];[0:v][r]concat=n=2:v=1:a=0[v]"
r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', ent, '-filter_complex', fc, '-map', '[v]', '-map', '1:a?', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-c:a', 'copy', '-r', str(FPS), saida], capture_output=True, text=True)
os.remove(tmp)
if r.returncode: sys.exit('ffmpeg: ' + r.stderr[-400:])
print(f'HOOK_FX OK {os.path.basename(saida)} {dur(saida):.2f}s (orig {D:.2f}) | foto {TIPO + " sim" if DEDO is not None else "NAO (sem foto de " + pessoa + ")"} | cortes {len(cc)}: ' + ' '.join(f'{c / FPS:.1f}s={e}' for c, e in plano.items()))
