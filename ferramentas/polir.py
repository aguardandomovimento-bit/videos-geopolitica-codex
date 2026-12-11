r"""Polimento de dinamismo em vídeo JÁ narrado (não altera o original).
uso: python ferramentas\polir.py <nome> [<nome2> ...]
Entrada : extrair\<nome>.mp4 (vídeo sem áudio), audios\<nome>.mp3 (voz), extrair\_audio\<nome>.json (palavras), textos\<nome>_postagem.txt (título).
Saída   : extrair\postar\<nome>_v2.mp4
Acrescenta: (1) legenda com "pop" na palavra ativa; (2) palavra-chave GRANDE na tela quando é falada (nome/tema);
(3) manchete no topo nos primeiros ~4s; (4) pulsos de zoom nas palavras-chave (só movimento); (5) efeitos sonoros sintéticos
(whoosh nos cortes, impacto nas palavras-chave) e trilha grave baixinha sob a voz (tudo gerado aqui, sem direitos autorais)."""
import os, sys, re, json, subprocess, textwrap, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
os.chdir(ROOT)
import legenda
from recorte import THREADS
from narrar_pronto import ENTRADA, dur

SR = 44100
# palavra falada (minúscula, sem acento) -> texto grande na tela
CHAVES = {'lula': 'LULA', 'flavio': 'FLÁVIO', 'bolsonaro': 'BOLSONARO', 'moraes': 'MORAES', 'mendonca': 'MENDONÇA', 'trump': 'TRUMP',
          'putin': 'PUTIN', 'zelensky': 'ZELENSKY', 'xi': 'XI JINPING', 'alcolumbre': 'ALCOLUMBRE', 'fux': 'FUX', 'senado': 'SENADO',
          'supremo': 'SUPREMO', 'ucrania': 'UCRÂNIA', 'russia': 'RÚSSIA', 'apostas': 'APOSTAS', 'biblia': 'BÍBLIA', 'biblicos': 'BÍBLIA',
          'congresso': 'CONGRESSO', 'planalto': 'PLANALTO', 'brasilia': 'BRASÍLIA', 'urnas': 'URNAS', 'seguranca': 'SEGURANÇA',
          'pec': 'PEC', 'merz': 'MERZ', 'tarifa': 'TARIFA', 'china': 'CHINA', 'ira': 'IRÃ'}
MAX_CHAVES, GAP_CHAVES = 9, 4.0


def sem_acento(s):
    import unicodedata
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn').strip('.,!?;:"\'()')


def acha_chaves(words, t_min=1.2):
    out, vistos, ult = [], set(), -99
    for w in words:
        k = sem_acento(w['w'])
        if k in CHAVES and CHAVES[k] not in vistos and w['s'] > t_min and w['s'] - ult >= GAP_CHAVES and len(out) < MAX_CHAVES:
            vistos.add(CHAVES[k])
            ult = w['s']
            out.append((w['s'], CHAVES[k]))
    return out


PASTA_DE = {'LULA': 'lula', 'FLÁVIO': 'flavio', 'BOLSONARO': 'bolsonaro', 'MORAES': 'moraes', 'MENDONÇA': 'andre', 'TRUMP': 'trump', 'ALCOLUMBRE': 'davi'}


def filtra_chaves_por_clipe(nome, chaves):
    """Palavra-chave com nome de pessoa só aparece se o clipe daquele instante for dessa pessoa (evita 'FLÁVIO' sobre outro rosto)."""
    log = f'extrair/_trabalho/{nome}_log.txt'
    if not os.path.exists(log):
        log = f'extrair/{nome}_log.txt'
    if not os.path.exists(log):
        return chaves
    faixas = []
    for l in open(log, encoding='utf-8'):
        m = re.search(r'\| ([\d.]+)-([\d.]+)s .*-> (\S+)', l)
        if l.startswith('slot') and m:
            faixas.append((float(m.group(1)), float(m.group(2)), m.group(3).split('_')[0]))
    ok = []
    for s, w in chaves:
        pasta = PASTA_DE.get(w)
        if pasta is None or any(a - 0.05 <= s <= b + 0.05 and c == pasta for a, b, c in faixas):
            ok.append((s, w))
    return ok


def cortes(video):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-threads', THREADS, '-i', video, '-vf', "scale=270:-2,select='gt(scene,0.30)',showinfo", '-an', '-f', 'null', '-'], capture_output=True, text=True)
    ts = [float(x) for x in re.findall(r'pts_time:([\d.]+)', r.stderr)]
    out = []
    for t in ts:
        if t > 0.4 and (not out or t - out[-1] > 0.7):
            out.append(t)
    return out


# ---------- áudio sintético ----------
def _ruido_filtrado(rng, d, c0, c1):
    n = int(SR * d)
    x = rng.standard_normal(n)
    y = np.zeros(n)
    a = 0.0
    for i in range(n):  # passa-alta de 1 polo, coeficiente de c0 a c1
        c = c0 + (c1 - c0) * (i / n)
        a += c * (x[i] - a)
        y[i] = x[i] - a
    return y / (np.abs(y).max() + 1e-9)


def whoosh_sobe(rng):
    y = _ruido_filtrado(rng, rng.uniform(0.35, 0.55), 0.02, 0.5)
    return 0.30 * y * np.sin(np.pi * np.linspace(0, 1, len(y))) ** 2


def whoosh_desce(rng):
    y = _ruido_filtrado(rng, rng.uniform(0.30, 0.50), 0.5, 0.03)
    return 0.30 * y * np.sin(np.pi * np.linspace(0, 1, len(y))) ** 1.5


def swish(rng):
    y = _ruido_filtrado(rng, rng.uniform(0.16, 0.26), 0.25, 0.35)
    return 0.26 * y * np.hanning(len(y))


def tique(rng):
    t = np.arange(int(SR * 0.09)) / SR
    return 0.22 * np.sin(2 * np.pi * rng.uniform(900, 1700) * t) * np.exp(-t * 55)


def sirene_curta(rng):
    d = 0.32
    t = np.arange(int(SR * d)) / SR
    f = 300 + 900 * (t / d) ** 2 * rng.uniform(0.8, 1.3)
    return 0.16 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2


def impacto(rng, d=0.7):
    t = np.arange(int(SR * d)) / SR
    f = rng.uniform(42, 62) + rng.uniform(60, 120) * np.exp(-t * rng.uniform(14, 24))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * rng.uniform(5, 9))
    y[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    return 0.55 * y


SONS_CORTE = [whoosh_sobe, whoosh_desce, swish, tique, whoosh_sobe, swish, sirene_curta]


def trilha(d):
    t = np.arange(int(SR * d)) / SR
    y = 0
    for f, a in ((55, 1.0), (82.4, 0.6), (110, 0.5), (130.8, 0.35), (164.8, 0.25)):
        y = y + a * np.sin(2 * np.pi * f * t + 0.3 * np.sin(2 * np.pi * 0.07 * t))
    y = y * (0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t))
    pulso = 0.5 + 0.5 * np.sin(2 * np.pi * (100 / 60 / 2) * t) ** 4  # batida lenta
    y = y * (0.7 + 0.3 * pulso)
    y = y / np.abs(y).max() * 0.10
    y[:SR] *= np.linspace(0, 1, SR)
    y[-2 * SR:] *= np.linspace(1, 0, 2 * SR)
    return y


def mistura_sfx(total, tcortes, tchaves, saida_wav):
    rng = np.random.default_rng(7)
    buf = np.zeros(int(SR * total) + SR)

    def poe(snd, t, g=1.0):
        i = int(max(0, t) * SR)
        buf[i:i + len(snd)] += snd[:len(buf) - i] * g
    ult = -1
    for t in tcortes:
        k = int(rng.integers(len(SONS_CORTE)))
        while ult >= 0 and SONS_CORTE[k] is SONS_CORTE[ult]:
            k = int(rng.integers(len(SONS_CORTE)))
        ult = k
        if rng.random() < 0.8:  # nem todo corte leva som
            poe(SONS_CORTE[k](rng), t - 0.25, 0.8)
    for t in tchaves:
        poe(impacto(rng), t - 0.02, 1.0)
    buf = buf[:int(SR * total)] + trilha(total)
    buf = np.clip(buf, -1, 1)
    with wave.open(saida_wav, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())


# ---------- legenda ASS com pop, palavras-chave e manchete ----------
def ass_completo(words, chaves, titulo, saida):
    n = legenda.gera_ass(words, saida)
    txt = open(saida, encoding='utf-8-sig').read()
    # pop: a palavra ativa cresce rápido e volta ao normal
    pop = lambda m: '{\\1c%s\\fscx122\\fscy122\\t(0,110,\\fscx100\\fscy100)}' % m.group(1)
    txt = re.sub(r'\{\\1c(&H[0-9A-F]{8}&)\}(?=[^{]*\{\\1c)', pop, txt)
    estilos = ("Style: Chave,Arial Black,128,&H0000E6FF&,&H0000E6FF&,&H00000000&,&H80000000&,-1,0,0,0,100,100,0,0,1,9,3,5,40,40,0,1\n"
               "Style: Manch,Arial Black,42,&H00FFFFFF&,&H00FFFFFF&,&H00000000&,&H00000000&,-1,0,0,0,100,100,0,0,1,4,0,5,50,50,0,1\n")
    txt = txt.replace('\n[Events]', estilos + '\n[Events]', 1)
    ev = []
    for s, palavra in chaves:
        a, b = legenda.t(s), legenda.t(s + 1.0)
        ev.append(f"Dialogue: 2,{a},{b},Chave,,0,0,0,,{{\\pos(540,620)\\fscx55\\fscy55\\alpha&HFF&\\t(0,120,\\fscx112\\fscy112\\alpha&H00&)\\t(120,220,\\fscx100\\fscy100)\\t(780,1000,\\alpha&HFF&)}}{palavra}")
    if titulo:
        linhas = textwrap.wrap(titulo.upper(), 30)[:2]
        larg = min(960, max(len(l) for l in linhas) * 30 + 60)
        h = 56 * len(linhas) + 30
        x0, y0 = (1080 - larg) // 2, 150
        box = f"m {x0} {y0} l {x0 + larg} {y0} {x0 + larg} {y0 + h} {x0} {y0 + h}"
        ev.append(f"Dialogue: 1,{legenda.t(0.0)},{legenda.t(2.6)},Manch,,0,0,0,,{{\\an7\\pos(0,0)\\p1\\1c&H101010&\\1a&H55&\\bord0\\shad0\\fad(0,300)}}{box}{{\\p0}}")
        ev.append(f"Dialogue: 2,{legenda.t(0.0)},{legenda.t(2.6)},Manch,,0,0,0,,{{\\an5\\pos(540,{y0 + h // 2})\\fad(0,300)}}{'\\N'.join(linhas)}")
    # SETINHA (usuario 05/11): se o texto manda clicar na setinha, desenha seta amarela pulsando apontando para o botao de compartilhar (direita)
    ini = next((w['s'] for w in words if 'setinha' in sem_acento(w['w'].lower())), None)
    if os.environ.get('SETINHA', '1') != '0':   # 06/11: setinha SEMPRE (regra fixa do usuario)
        fim = words[-1]['e'] + 1.0
        ini = max(0.0, fim - 10.0)  # ~10 s de seta grande no lado do + (seguir) do TikTok
        seta = "m 0 28 l 70 28 l 70 0 l 120 50 l 70 100 l 70 72 l 0 72"
        pulsos = ''.join(f"\\t({k * 500},{k * 500 + 250},\\fscx270\\fscy270)\\t({k * 500 + 250},{k * 500 + 500},\\fscx220\\fscy220)" for k in range(int((fim - ini) * 2) + 1))
        ev.append(f"Dialogue: 3,{legenda.t(ini)},{legenda.t(fim)},Manch,,0,0,0,,{{\\an4\\pos(660,1090)\\p1\\1c&H00E6FF&\\3c&H000000&\\bord6\\shad0\\fscx220\\fscy220{pulsos}}}{seta}{{\\p0}}")
    open(saida, 'w', encoding='utf-8-sig').write(txt + '\n'.join(ev) + '\n')


def zoom_expr(tchaves):
    termos = [f"max(0,1-abs(t-{t + 0.12:.2f})/0.22)" for t in tchaves]
    if not termos:
        return ''
    m = termos[0]
    for x in termos[1:]:
        m = f"max({m},{x})"
    return f"scale=w='1080*(1+0.06*{m})':h=-2:eval=frame,crop=1080:1920,"


MIN_TOTAL = float(os.environ.get('MIN_TOTAL', '64.1'))  # monetizacao: nunca menos de 1:04 (completa com o ultimo quadro)


def acha_fonte(nome):
    for p in (f'extrair/_trabalho/{nome}.mp4', f'extrair/{nome}.mp4'):
        if os.path.exists(p):
            return p
    raise FileNotFoundError(nome)


def polir(nome, clips=None):
    """clips: lista de (arquivo.mp4, inicio_s) de animações Remotion sobrepostas ao vídeo (opaco, no intervalo do clipe)."""
    clips = clips or []
    src, mp3 = acha_fonte(nome), f'audios/{nome}.mp3'
    words = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']
    titulo = ''
    p = f'textos/{nome}_postagem.txt'
    if os.path.exists(p):
        ls = open(p, encoding='utf-8').read().splitlines()
        titulo = ls[1].strip() if len(ls) > 1 else ''
    dv, da = dur(src), dur(mp3)
    total = max(dv, da + 0.1, MIN_TOTAL)
    blocos = [(s, s + dur(c)) for c, s in clips]
    abre = any(s <= 0.01 for _, s in clips)
    if abre:
        titulo = ''  # a introdução animada já traz o título
    chaves = [(s, w) for s, w in acha_chaves(words, 1.2 if not abre else (max(b for _, b in blocos if _ <= 0.01) + 0.8)) if not any(a - 0.2 <= s <= b + 0.2 for a, b in blocos)]
    chaves = filtra_chaves_por_clipe(nome, chaves)
    tc = cortes(src)
    tk = [s for s, _ in chaves]
    pasta = os.path.abspath('extrair/_audio')
    ass = os.path.join(pasta, f'{nome}_v2.ass')
    if os.environ.get('TARJA', '0') != '1':
        titulo = ''  # tarja DESLIGADA por padrao (usuario 05/11: nao estao boas); TARJA=1 liga
    ass_completo(words, chaves, titulo, ass)
    wav = os.path.join(pasta, f'{nome}_sfx.wav')
    mistura_sfx(total, tc, tk, wav)
    out = os.path.abspath(f'extrair/postar/{nome}_v2.mp4')
    cadeia = '[0:v]' + ('' if abre else ENTRADA) + zoom_expr(tk) + 'null[b0]'
    for k, ((c, s), (a, b)) in enumerate(zip(clips, blocos)):
        cadeia += f";[{3 + k}:v]setpts=PTS+{s:.3f}/TB[c{k}];[b{k}][c{k}]overlay=enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[b{k + 1}]"
    cadeia += f";[b{len(clips)}]ass={os.path.basename(ass)}" + (f',tpad=stop_mode=clone:stop_duration={total - dv + 0.3:.2f}' if total > dv + 0.02 else '') + '[vv]'
    af = '[1:a]volume=1.0[v];[2:a]volume=1.0[s];[v][s]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]'
    ent = ['-i', os.path.abspath(src), '-i', os.path.abspath(mp3), '-i', wav]
    for c, _ in clips:
        ent += ['-i', os.path.abspath(c)]
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', THREADS, '-filter_threads', THREADS, '-filter_complex_threads', THREADS] + ent +
                       ['-filter_complex', f'{cadeia};{af}', '-map', '[vv]', '-map', '[a]',
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                        '-t', f'{total:.3f}', '-movflags', '+faststart', out], cwd=pasta, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError('ffmpeg: ' + r.stderr[-600:])
    return out, len(tc), chaves


def guarda_trabalho(nome):
    """Move os arquivos intermediários do vídeo (sem legenda, log, contato) para extrair\\_trabalho\\ — só o final fica em postar."""
    os.makedirs('extrair/_trabalho', exist_ok=True)
    if os.path.exists(f'extrair/postar/{nome}_v2.mp4') and os.path.exists(f'extrair/postar/{nome}.mp4'):
        os.replace(f'extrair/postar/{nome}.mp4', f'extrair/_trabalho/{nome}_sem_polimento.mp4')  # só a versão final fica em postar
    for f in (f'extrair/{nome}.mp4', f'extrair/{nome}_log.txt', f'extrair/{nome}_contato.jpg'):
        if os.path.exists(f):
            os.replace(f, os.path.join('extrair/_trabalho', os.path.basename(f)))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    a = sys.argv[1:]
    clips, nomes, i = [], [], 0
    while i < len(a):
        if a[i] == '--intro':
            clips.append((a[i + 1], 0.0)); i += 2
        elif a[i] == '--clip':
            f, _, s = a[i + 1].rpartition('@')
            clips.append((f, float(s))); i += 2
        else:
            nomes.append(a[i]); i += 1
    for n in nomes:
        try:
            out, nc, ch = polir(n, clips)
            guarda_trabalho(n)
            print(f'OK {out} | cortes {nc} | chaves {[c for _, c in ch]}')
        except Exception as e:
            print('ERRO', n, e)

