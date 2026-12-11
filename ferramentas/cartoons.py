"""CARTOONS (modelo do usuario 15/11): video de ilustracoes geradas por IA LOCAL (FLUX.1-schnell/OpenVINO, gratis) sobre o audio.
Uso: ferramentas\\.venv-imagem\\Scripts\\python.exe ferramentas\\cartoons.py <audio_ou_video> <nome>
Plano (cenas com s, e, texto, prompt + personagens) em extrair\\_trabalho\\cartoons\\<nome>_plano.json (o Code escreve a partir da transcricao).
Sai: extrair\\_trabalho\\cartoons\\<nome>.mp4 + folha_<nome>.jpg. Imagens em cache (<nome>_img\\NN.png): apagar uma = regenerar so ela.
Melhorias sobre a referencia: legenda GRANDE, sem quadro vazio, transicao deslizante (sem flash/sem preto/sem glitch)."""
import os, sys, json, re, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = r'C:\Users\namor\videos-geopolitica'
PASTA = os.path.join(R, 'extrair', '_trabalho', 'cartoons')
MODELO = os.path.join(R, 'modelos_ia', 'flux-schnell-int4-ov')
WHISPER = os.path.join(R, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
ESTILO = ('vibrant digital caricature illustration, Pixar-like 3D cartoon painting style, warm cinematic lighting, '
          'highly detailed background, expressive exaggerated faces, vertical portrait composition, no text, no letters. ')
W, H, FPS = 1080, 1920, 30
IMPACT = r'C:\Windows\Fonts\impact.ttf'
SIMBOLO = r'C:\Windows\Fonts\seguisym.ttf'
TRANS = 7  # quadros da transicao deslizante


def transcrever(src):
    stem = os.path.splitext(os.path.basename(src))[0]
    js = os.path.join(R, 'extrair', '_audio', stem + '.json')
    if not os.path.exists(js):
        subprocess.run([WHISPER, os.path.join(R, 'ferramentas', 'transcrever.py'), src], check=True, cwd=R)
    d = json.load(open(js, encoding='utf-8'))
    return d['words'], d.get('q', {}).get('duracao') or d['words'][-1]['e']


def gerar_imagens(plano, pasta_img):
    os.makedirs(pasta_img, exist_ok=True)
    falta = [i for i in range(len(plano['cenas'])) if not os.path.exists(os.path.join(pasta_img, f'{i:02d}.png'))]
    if not falta:
        return
    if os.environ.get('LIMITE'):   # gera so N por chamada (lotes curtos em 1o plano; o Code nao deixa job pesado em 2o plano)
        falta = falta[:int(os.environ['LIMITE'])]
    import openvino_genai as og, time
    pipe = og.Text2ImagePipeline(MODELO, 'GPU', CACHE_DIR=MODELO + r'\\_cache')
    for i in falta:
        c = plano['cenas'][i]; p = c['prompt']
        for k, v in plano.get('personagens', {}).items():
            p = re.sub(rf'\b{k}\b', v, p)
        t = time.time()
        img = pipe.generate(ESTILO + p, width=768, height=1344, num_inference_steps=4,
                            rng_seed=c.get('seed', 1000 + i))
        Image.fromarray(img.data[0]).save(os.path.join(pasta_img, f'{i:02d}.png'))
        print(f'img {i:02d} {time.time() - t:.0f}s', flush=True)


def fonte(tam, simb=False):
    return ImageFont.truetype(SIMBOLO if simb else IMPACT, tam)


def texto_rgba(linhas, tam, cor, contorno=10, cor_por_palavra=None):
    """Renderiza linhas centralizadas com contorno preto grosso. '✔' sai verde com a fonte de simbolos."""
    f, fs = fonte(tam), fonte(int(tam * 0.9), True)
    def runs(l):
        out = []
        for ch in l:
            simb = ch in '✔✘'
            if out and out[-1][1] == simb: out[-1][0] += ch
            else: out.append([ch, simb])
        return out
    larg = []
    for l in linhas:
        larg.append(sum(ImageDraw.Draw(Image.new('L', (1, 1))).textlength(t, font=fs if s else f) for t, s in runs(l)))
    lh = int(tam * 1.08)
    im = Image.new('RGBA', (int(max(larg)) + 2 * contorno + 20, lh * len(linhas) + 2 * contorno + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for n, l in enumerate(linhas):
        x = (im.width - larg[n]) / 2; y = contorno + n * lh
        for t, s in runs(l):
            ff = fs if s else f
            c = (40, 220, 90) if s else (cor_por_palavra(t) if cor_por_palavra else cor)
            d.text((x, y), t, font=ff, fill=c, stroke_width=contorno, stroke_fill=(0, 0, 0))
            x += d.textlength(t, font=ff)
    return im


def quebra(t, maxc):
    pal, linhas, cur = t.split(), [], ''
    for p in pal:
        if cur and len(cur) + 1 + len(p) > maxc: linhas.append(cur); cur = p
        else: cur = (cur + ' ' + p).strip()
    return linhas + ([cur] if cur else [])


def legendas(words):
    """Grupos de ate 3 palavras / 16 letras; quebra em pontuacao."""
    g, cur = [], []
    for w in words:
        cur.append(w)
        txt = ' '.join(x['w'] for x in cur)
        if len(cur) >= 3 or len(txt) >= 16 or w['w'][-1:] in '.,?!':
            g.append(cur); cur = []
    if cur: g.append(cur)
    out = []
    for i, c in enumerate(g):
        s = c[0]['s']; e = g[i + 1][0]['s'] if i + 1 < len(g) and g[i + 1][0]['s'] - c[-1]['e'] < 0.6 else c[-1]['e'] + 0.15
        out.append((s, e, re.sub(r'[.,]$', '', ' '.join(x['w'] for x in c)).upper()))
    return out


def cor_leg(t):
    return (255, 214, 0) if re.search(r'\d|MILH', t) else (255, 255, 255)


def main():
    src, nome = sys.argv[1], sys.argv[2]
    os.makedirs(PASTA, exist_ok=True)
    plano = json.load(open(os.environ.get('PLANO') or os.path.join(PASTA, f'{nome}_plano.json'), encoding='utf-8-sig'))
    words, dur = transcrever(src)
    fix = {k.lower(): v for k, v in plano.get('fix', {}).items()}   # nomes que o whisper erra (Nicolas->Nikolas, Mota->Motta)
    for w in words:
        m = re.match(r'^(\W*)(\w+)(\W*)$', w['w'])
        if m and m.group(2).lower() in fix:
            w['w'] = m.group(1) + fix[m.group(2).lower()] + m.group(3)
    pasta_img = os.path.join(PASTA, f'{nome}_img')
    gerar_imagens(plano, pasta_img)
    if os.environ.get('SO_IMAGENS'): return
    cenas = plano['cenas']; cenas[-1]['e'] = max(cenas[-1]['e'], dur)
    imgs = []
    for i in range(len(cenas)):
        im = Image.open(os.path.join(pasta_img, f'{i:02d}.png')).convert('RGB')
        k = max(W / im.width, H / im.height) * 1.22   # margem p/ zoom e pan
        imgs.append(im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS))
    tags = [texto_rgba(quebra(c['texto'], 13), 118, (255, 214, 0), 11) if c.get('texto') else None for c in cenas]
    legs = [(s, e, texto_rgba(quebra(t, 16), 96, None, 9, cor_leg)) for s, e, t in legendas(words)]

    # (15/11 noite, usuario: 'cara de slop, mais dinamico e efeitos') DINAMISMO: sub-planos de ~1,4 s na MESMA imagem (outro foco/zoom + 'punch'), mao tremida leve,
    # 4 transicoes diferentes (desliza, zoom-atraves, whip c/ borrao, vertical), vinheta + grain + particulas, tag com balanco. DIN=0 volta ao antigo.
    DIN = os.environ.get('DIN', '1') != '0'; SUB = float(os.environ.get('SUB', '1.4'))
    FOC = [(0.5, 0.45), (0.22, 0.4), (0.78, 0.5), (0.5, 0.22), (0.5, 0.72), (0.3, 0.62), (0.72, 0.32)]
    rng = np.random.default_rng(7)
    yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - 0.38 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2).clip(0.55, 1).astype(np.float32)[..., None]
    PART = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(60, 160), rng.uniform(3, 7), rng.uniform(0, 6.28)) for _ in range(16)]

    def quadro_cena(i, tl, durc, t=0.0):
        im = imgs[i]
        if not DIN:
            p = min(1, tl / max(durc, 0.1)); p = p * p * (3 - 2 * p) * 0.6 + p * 0.4; modo = i % 4
            zz = 1.04 + 0.16 * p if modo in (0, 2) else 1.20 - 0.16 * p
            cw, ch = W * 1.22 / zz, H * 1.22 / zz; dx = (im.width - cw); dy = (im.height - ch)
            fx = {0: 0.5, 1: 0.5, 2: 0.3 + 0.4 * p, 3: 0.7 - 0.4 * p}[modo]; x0, y0 = dx * fx, dy * 0.45
            return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        sub = durc if durc < 2.3 else SUB * (durc / max(1, round(durc / SUB)) / SUB)   # divide a cena em sub-planos iguais (~1,4 s)
        sk = int(tl // sub) if sub > 0 else 0; tl2 = tl - sk * sub; p = min(1, tl2 / max(sub, 0.1)); pe = p * p * (3 - 2 * p)
        fx, fy = FOC[(i * 3 + sk * 2) % len(FOC)]
        z0 = 1.06 + 0.07 * ((i + sk) % 3); punch = 0.12 * (1 - min(1, tl2 / 0.22)) ** 2 if sk > 0 else 0
        zz = (z0 + 0.12 * pe if (i + sk) % 2 == 0 else z0 + 0.12 - 0.12 * pe) + punch
        fx = min(1, max(0, fx + 0.012 * math.sin(t * 5.1 + i) + (0.10 * (pe - 0.5) if (i + sk) % 3 == 1 else 0))); fy = min(1, max(0, fy + 0.010 * math.cos(t * 4.3)))
        cw, ch = W * 1.22 / zz, H * 1.22 / zz; x0 = (im.width - cw) * fx; y0 = (im.height - ch) * fy
        return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))

    def acabamento(fr, t):
        if not DIN: return fr
        a = np.asarray(fr).astype(np.float32) * VIG + np.repeat(np.repeat(rng.normal(0, 5, (H // 4, W // 4, 1)), 4, 0), 4, 1).astype(np.float32)
        fr = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(fr, 'RGBA')
        for (px, py, v, r, ph) in PART:
            y = (py - t * v) % H; x = px + 30 * math.sin(t * 1.3 + ph); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 235, 170, 70))
        return fr

    out = os.path.join(PASTA, f'{nome}.mp4')
    audio = src
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
    n = int(round(dur * FPS))
    ci = 0
    for f in range(n):
        t = f / FPS
        while ci + 1 < len(cenas) and t >= cenas[ci + 1]['s']: ci += 1
        c = cenas[ci]; tl = t - c['s']
        fr = quadro_cena(ci, tl, c['e'] - c['s'], t)
        if ci > 0 and tl * FPS < TRANS:   # nova cena entra por cima da anterior (4 tipos, em rodizio)
            q = (tl * FPS + 1) / (TRANS + 1); q = 1 - (1 - q) ** 3
            ant = cenas[ci - 1]; base = quadro_cena(ci - 1, t - ant['s'], ant['e'] - ant['s'], t); tp = ci % 4 if DIN else 0
            if tp == 1:   # zoom atraves: nova cena vem de perto e funde
                sc = 1 + 0.55 * (1 - q); bw, bh = W / sc, H / sc; z = fr.resize((W, H), Image.BICUBIC, box=((W - bw) / 2, (H - bh) / 2, (W + bw) / 2, (H + bh) / 2)); fr = Image.blend(base, z, min(1, q * 1.4))
            elif tp == 3:   # vertical
                off = int((1 if ci % 2 else -1) * H * (1 - q)); base.paste(fr, (0, off)); fr = base
            else:   # desliza (tp 0) ou whip com borrao (tp 2)
                off = int((1 if ci % 2 else -1) * W * (1 - q)); base.paste(fr, (off, 0)); fr = base
                if tp == 2: fr = fr.filter(ImageFilter.GaussianBlur(14 * (1 - q)))
        if tags[ci] is not None:
            tg = tags[ci]; a = min(1, tl / 0.22); sc = 0.6 + 0.4 * a + 0.12 * math.sin(min(1, tl / 0.35) * math.pi)
            tg2 = tg.resize((max(1, int(tg.width * sc)), max(1, int(tg.height * sc))), Image.BICUBIC)
            if DIN: tg2 = tg2.rotate(5 * math.sin(tl * 9) * math.exp(-tl * 2.5) + 2.0 * math.sin(tl * 2.2), expand=True, resample=Image.BICUBIC)
            fr.paste(tg2, ((W - tg2.width) // 2, 300 - tg2.height // 2 + int(tg.height * 0.0)), tg2)
        for s, e, lg in legs:
            if s <= t < e:
                fr.paste(lg, ((W - lg.width) // 2, 1430), lg); break
        fr = acabamento(fr, t)
        ff.stdin.write(fr.tobytes())
        if f % 300 == 0: print(f'quadro {f}/{n}', flush=True)
    ff.stdin.close(); ff.wait()
    folha = os.path.join(PASTA, f'folha_{nome}.jpg')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', 'fps=1,scale=216:384,tile=10x7', '-frames:v', '1', folha])
    print('OK', out)


if __name__ == '__main__':
    main()
