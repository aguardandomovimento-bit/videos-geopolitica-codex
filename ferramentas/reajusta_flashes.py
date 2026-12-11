r"""(ZEFIRO 11/11) REAJUSTA um video do modelo mapas SEM refazer: detecta blocos de cortes < 1,2 s (flashes) por deteccao de cena e troca cada bloco por clipes LONGOS (>= 1,3 s) que casam com o audio
(pessoa citada -> take/foto longa dela; assunto -> b-roll/banco do tema; neutro -> cidades/multidao), recolando a legenda so nesses trechos. Resto do video intacto (audio copiado).
uso (venv-whisper): python ferramentas\reajusta_flashes.py realN <video_in> <video_out> [--so-listar]
Precisa extrair\_audio\realN.json e extrair\_trabalho\mapas_realN\l.ass (legenda). Fotos: jpg bruto em banco_novo\_fotos\<p>\_raw com zoom lento (sem loop de 1 s)."""
import os, sys, re, json, glob, random, subprocess, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
a = sys.argv[1:]; nome, vin, vout = a[0], a[1], a[2]; listar = '--so-listar' in a
rng = random.Random(int(re.sub(r'\D', '', nome) or 1) + 7)
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
words = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vin], capture_output=True, text=True).stdout)
# 1) cortes
o = subprocess.run(['ffmpeg', '-hide_banner', '-i', vin, '-vf', "select='gt(scene,0.28)',showinfo", '-an', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
cuts = [0.0] + [float(x) for x in re.findall(r'pts_time:([0-9.]+)', o)] + [dur]
seg = [(x, y) for x, y in zip(cuts, cuts[1:])]
bad = [(x, y) for x, y in seg if 0.15 <= y - x < 1.2]
sp = []
for x, y in bad:
    if sp and x - sp[-1][1] < 0.3: sp[-1][1] = y
    else: sp.append([x, y])
sp = [[x, max(y, x + 1.3)] for x, y in sp if x < dur - 0.5]
for b_ in sp:  # (ZEFIRO) se a troca terminar no MEIO de um clipe e sobrar < 1,2 s dele, estende ate o proximo corte (nao deixa resto/flash)
    nxt = min([c for c in cuts if c >= b_[1] - 0.02] + [dur])
    if 0 < nxt - b_[1] < 1.2: b_[1] = nxt

for a_ in sys.argv:  # --spans=15.8-17.3,21-22  trechos manuais (ex.: foto em loop)
    if a_.startswith('--spans='): sp += [[float(q.split('-')[0]), float(q.split('-')[1])] for q in a_[8:].split(',')]
sp.sort()
print('blocos de flash:', [(round(x, 1), round(y, 1)) for x, y in sp])
if listar or not sp: sys.exit(0)
# 2) fontes
ms = open('ferramentas/montar_sync.py', encoding='utf-8-sig').read()
PES = eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', ms, re.S).group(1).replace('\n', ' ')); TEM = eval(re.search(r'TEMAS = (\[.*?\])\nTEMA_S', ms, re.S).group(1).replace('\n', ' '))
USADOS = set(open('extrair/usados_sync.txt', encoding='utf-8').read().split()) if os.path.exists('extrair/usados_sync.txt') else set()
TEMAS_OK = ('crise', 'eua', 'casa_branca', 'policia', 'stf', 'congresso', 'senado', 'ciber')
W = os.path.join('extrair', '_trabalho', f'reaj_{nome}'); os.makedirs(W, exist_ok=True)
usadas = set(); origens = set()
# (ZEFIRO 11/11, usuario: sem a pessoa citada, usar personagem conhecido que case minimamente) PRINCIPAIS = pessoas mais citadas no audio todo + lideres dos lugares citados; entram antes de cidades/multidao
from collections import Counter
_cn = Counter(q for w in words for q in [next((q for rx, q in PES if re.fullmatch(rx, norm(w['w']))), None)] if q)
LIDER = {'russia': 'putin', 'russo': 'putin', 'russa': 'putin', 'moscou': 'putin', 'kremlin': 'putin', 'eua': 'trump', 'americano': 'trump', 'americanos': 'trump', 'washington': 'trump', 'brasil': 'lula', 'brasilia': 'lula', 'venezuela': 'maduro', 'ucrania': 'putin'}
PRINC = [q for q, _ in _cn.most_common()] + [LIDER[norm(w['w'])] for w in words if norm(w['w']) in LIDER]
PRINC = list(dict.fromkeys(PRINC)) or ['lula', 'trump']
_pi = [0]
def cands(t0, t1):
    c = []
    for w in words:
        if t0 - 2.5 <= w['s'] <= t1 + 1.0:
            k = norm(w['w']); p = next((q for rx, q in PES if re.fullmatch(rx, k)), None)
            if p and p not in c: c.append(p)
    for w in words:
        if t0 - 1.2 <= w['s'] <= t1 + 1.2:
            k = norm(w['w'])
            for rx, q in TEM:
                if re.fullmatch(rx, k) and q in TEMAS_OK and q not in c: c.append(q)
    pr = PRINC[_pi[0] % len(PRINC):] + PRINC[:_pi[0] % len(PRINC)]; _pi[0] += 1
    return c + [q for q in pr if q not in c] + ['cidades', 'multidao']
def longfoto(raw, d, out):
    vf = f"[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5[bg];[b]scale=1080:-2:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,scale=w='1080*(1+0.035*t)':h=-2:eval=frame,crop=1080:1920,format=yuv420p"
    return subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', f'{d:.2f}', '-i', raw, '-filter_complex', vf, '-r', '30', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', out], capture_output=True).returncode == 0
def vertical(f):
    try:
        from PIL import Image
        w, h = Image.open(os.path.join(os.path.dirname(f), '_raw', os.path.basename(f)[:-7] + '.jpg')).size; return h > w * 1.05
    except Exception: return False
def escolhe(p, d, k):
    """devolve (arquivo, ss) de um clipe >= d s de p, sem repetir arquivo/origem neste video; foto -> longfoto"""
    if p in ('cidades', 'multidao'):
        fs = [f for f in glob.glob(f'broll/{p}/*.mp4') if f not in usadas]; rng.shuffle(fs)
        if fs: usadas.add(fs[0]); return fs[0], rng.uniform(0.5, 4)
        return None
    tk = [f for f in glob.glob(f'banco_novo/{p}/*.mp4') if os.path.basename(f) not in USADOS and f not in usadas and not os.path.basename(os.path.dirname(f)).startswith('_')]
    tk = [f for f in tk if float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0) >= d - 0.15][:40]
    rng.shuffle(tk)
    for f in tk:
        m = re.match(r'^(.*?)_([A-Za-z0-9\-]{6,})_\d+\.mp4$', os.path.basename(f)); og = (p, m.group(2)) if m else (p, 'LEGADO' if re.search(r'_\d+\.mp4$', os.path.basename(f)) else os.path.basename(f))  # takes numerados = pedacos do MESMO video
        if og not in origens: origens.add(og); usadas.add(f); return f, 0
    ph = [f for f in glob.glob(f'banco_novo/_fotos/{p}/*_zi.mp4') if f not in usadas]; rng.shuffle(ph)
    ph.sort(key=lambda f: 0 if vertical(f) else 1)  # (usuario 11/11) fotos VERTICAIS sao as boas; horizontais so se nao houver
    for f in ph:
        raw = os.path.join(os.path.dirname(f), '_raw', os.path.basename(f)[:-7] + '.jpg')
        out = os.path.join(W, f'lf{len(usadas)}_{os.path.basename(f)}')
        if os.path.exists(raw) and longfoto(raw, d, out): usadas.add(f); return out, 0
    return None
ev = []
for x, y in sp:
    n = max(1, round((y - x) / 2.2)); cl = (y - x) / n
    for k in range(n):
        s0 = x + k * cl; fo = None
        for p in cands(s0, s0 + cl):
            fo = escolhe(p, cl, k)
            if fo: break
        if fo: ev.append((s0, cl, fo[0], fo[1]))
        print(f'  {s0:.1f}-{s0 + cl:.1f}', os.path.basename(fo[0]) if fo else 'SEM FONTE')
# 3) legenda so nos trechos
def sec(t): h, m, s = t.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
L = open(f'extrair/_trabalho/mapas_{nome}/l.ass', encoding='utf-8-sig').read().split('\n')
keep = [l for l in L if l.startswith('Dialogue: 2') and any(sec(l.split(',', 3)[1]) < y and sec(l.split(',', 3)[2]) > x for x, y in sp)]
open(os.path.join(W, 'gap.ass'), 'w', encoding='utf-8-sig').write('\n'.join([l for l in L if not l.startswith('Dialogue')] + keep) + '\n')
inp = ['-i', os.path.abspath(vin)]; fc = []; cur = '0:v'
for i, (s0, d, f, ss) in enumerate(ev, 1):
    inp += (['-ss', f'{ss:.1f}'] if ss else []) + ['-stream_loop', '-1', '-t', f'{d + 0.3:.2f}', '-i', os.path.abspath(f)]
    fc.append(f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setpts=PTS-STARTPTS+{s0:.2f}/TB,format=yuv420p[c{i}]")
    fc.append(f"[{cur}][c{i}]overlay=enable='gte(t,{s0 - 0.004:.3f})*lt(t,{s0 + d - 0.004:.3f})':eof_action=pass[v{i}]"); cur = f'v{i}'
fc.append(f"[{cur}]ass=gap.ass,format=yuv420p[vf]")
r = subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', ';'.join(fc), '-map', '[vf]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-c:a', 'copy', '-movflags', '+faststart', os.path.abspath(vout)], cwd=W, capture_output=True, text=True, encoding='utf-8', errors='replace')
print('OK' if r.returncode == 0 else 'ERRO ' + r.stderr[-500:])
if r.returncode == 0:
    open('extrair/usados_sync.txt', 'a', encoding='utf-8').write('\n'.join(os.path.basename(f) for _, _, f, _ in ev if not os.path.basename(f).startswith('lf')) + '\n')
