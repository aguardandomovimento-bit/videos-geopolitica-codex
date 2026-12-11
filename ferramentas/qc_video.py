r"""(12/11 pos-OPUS, usuario: 'se tivesse conferido o video nao sairia com os erros' + 'TikTok ataca o hash visual')
CONFERE O MP4 PRONTO (nao o plano). uso (venv-whisper): python ferramentas\qc_video.py <video.mp4> [--registrar]
- cortes de cena -> pedacos < 1,2 s (FLASH) e > 3,5 s (PARADO)
- dHash do quadro central de cada pedaco -> REPETIDO dentro do video
- dHash contra o historico (extrair\_hash_visual.json: videos ja postados/aprovados) -> PARECIDO com video antigo (risco de hash visual do TikTok)
- folha de quadros 1/s em extrair\_trabalho\qc_<nome>.jpg para o Code OLHAR e retocar
--registrar: grava os hashes deste video no historico (usar so depois de postado/aprovado).
Sai 0 = sem defeito automatico (o Code ainda olha a folha); 3 = defeitos listados."""
import sys, os, json, subprocess, re
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
HIST = 'extrair/_hash_visual.json'

def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0)
def cortes(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-vf', "select='gt(scene,0.25)',showinfo", '-an', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    return [float(x) for x in re.findall(r'pts_time:([\d.]+)', r.stderr)]
def quadro(f, t):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=9:8,format=gray', '-f', 'rawvideo', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.uint8)
    return a.reshape(8, 9) if a.size == 72 else None
def dhash(g): return int(''.join('1' if b else '0' for b in (g[:, 1:] > g[:, :-1]).flatten()), 2)
def ham(a, b): return bin(a ^ b).count('1')

def main():
    f = sys.argv[1]; reg = '--registrar' in sys.argv; nome = os.path.splitext(os.path.basename(f))[0]
    D = dur(f); _cc = [c for c in cortes(f) if c > 0.05]
    def _igual(c):   # (12/11 noite, real198: 8 'flashes' no MESMO quadro do navio) corte falso = quadro antes e depois quase iguais
        q1, q2 = quadro(f, max(0, c - 0.05)), quadro(f, c + 0.05)
        return q1 is not None and q2 is not None and ham(dhash(q1), dhash(q2)) <= int(os.environ.get('QC_IGUAL', '8'))
    _fal = [c for c in _cc if _igual(c)]; _fs = set(_fal)
    cs = [0.0] + [c for c in _cc if c not in _fs] + [D]
    _trem = sorted({round(c, 1) for c in _fal if sum(1 for x in _fal if 0 <= x - c < 1.0) >= 3})   # (usuario 12/11 noite: 'navios repetidos') varios cortes falsos seguidos = TREMOR/engasgo do take
    segs = [(a, b) for a, b in zip(cs, cs[1:]) if b - a > 0.04]
    defe = []
    if D < 61: defe.append(f'DURACAO {D:.1f}s < 61s')
    _ut = -9
    for c in _trem:
        if c - _ut > 1.5: defe.append(f'FLASH TREMOR (take engasgando) em {c:.1f}s'); _ut = c
    for a, b in segs:
        if b - a < 1.2 and a > 2.9 and b < D - 0.3: defe.append(f'FLASH {b - a:.2f}s em {a:.1f}s')
        if b - a > 4.2: defe.append(f'PARADO {b - a:.1f}s em {a:.1f}s (take/animacao longa demais)')
    hs = []
    for a, b in segs:
        if b - a < 0.3: continue
        g = quadro(f, (a + b) / 2)
        if g is not None: hs.append((round(a, 2), dhash(g)))
        if g is not None and g.mean() < float(os.environ.get('ESCURO_LIM', '30')): defe.append(f'ESCURO (media {g.mean():.0f}) em {a:.1f}s: conferir na folha; animacao de fundo escuro pode ser falso alarme')   # (12/11 tarde, usuario: 'take escuro')
    for i in range(len(hs)):
        for j in range(i + 1, len(hs)):
            if hs[j][0] - hs[i][0] > 3 and ham(hs[i][1], hs[j][1]) <= 5: defe.append(f'REPETIDO: {hs[i][0]}s ~ {hs[j][0]}s')
    hist = json.load(open(HIST, encoding='utf-8')) if os.path.exists(HIST) else {}
    par = {}
    for vn, lst in hist.items():
        if vn == nome: continue
        n = sum(1 for _, h in hs if any(ham(h, int(x)) <= 4 for x in lst))
        if n: par[vn] = n
    for vn, n in sorted(par.items(), key=lambda x: -x[1])[:5]:
        if n >= 3 or (hs and n / len(hs) > 0.15): defe.append(f'PARECIDO com {vn}: {n}/{len(hs)} trechos (hash visual)')
    # (12/11 noite, usuario: 'QC mais forte') ROSTO do hook e dos takes de pessoa contra a pasta dela, P&B, origem repetida. BLOQUEIO = so duracao e hook errado; o resto e FLAG p/ o Code avaliar
    import re as _re, io as _io, tempfile as _tf, collections as _col
    from PIL import Image as _I
    _hook = sys.argv[sys.argv.index('--hook') + 1] if '--hook' in sys.argv else ''
    _log = sys.argv[sys.argv.index('--log') + 1] if '--log' in sys.argv else ''
    def _frame(t, extra, codec):
        return subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', f, '-frames:v', '1'] + extra + ['-f', 'image2', '-c:v', codec, '-'], capture_output=True).stdout
    try:
        import rosto_id as _ri
        _tfn = os.path.join(_tf.gettempdir(), f'qc_{os.getpid()}.jpg')
        def _score(pn, t):
            b = _frame(t, ['-q:v', '2'], 'mjpeg')
            if not b: return None
            open(_tfn, 'wb').write(b); return _ri.score(pn, _tfn)
        if _hook and os.path.isdir(f'banco_novo/_fotos/{_hook}/_raw'):
            _ss = [x for x in (_score(_hook, t) for t in (0.6, 1.2, 1.8)) if x is not None]
            if not _ss or max(_ss) < _ri.LIM - 0.08: defe.append(f'HOOK: o rosto do hook NAO confere com {_hook} (melhor score {max(_ss) if _ss else None}); trocar o cutout')
        if _log and os.path.exists(_log):
            _ev = _re.findall(r"\(([\d.]+), '(\w+)', '([^']*)'\)", open(_log, encoding='utf-8', errors='replace').read().split('eventos:')[-1])
            for k, (s_, _m, nm) in enumerate(_ev):
                pn = nm.split('_')[0]
                if not os.path.isdir(f'banco_novo/_fotos/{pn}/_raw') or nm.endswith('_zi.mp4'): continue
                s_ = float(s_); e_ = float(_ev[k + 1][0]) if k + 1 < len(_ev) else D
                sc = _score(pn, s_ + min(0.8, (e_ - s_) / 2))
                if sc is not None and sc < _ri.LIM - 0.12: defe.append(f'ROSTO? take {nm} em {s_:.1f}s nao parece {pn} (score {sc:.2f})')
            for nm, n in _col.Counter(nm for _, _, nm in _ev).items():
                if n >= 4: defe.append(f'ORIGEM repetida: {nm} aparece {n}x')
    except Exception as _x: defe.append(f'QC rosto falhou: {_x}')
    for a, b in segs:
        if b - a < 0.8: continue
        try:
            _im = _I.open(_io.BytesIO(_frame((a + b) / 2, ['-vf', 'scale=48:-2'], 'png'))).convert('HSV'); _n = _im.size[0] * _im.size[1]
            if sum(_im.getchannel('S').getdata()) / _n < 14 and sum(_im.getchannel('V').getdata()) / _n > 60: defe.append(f'P&B em {a:.1f}s (quadro quase sem cor)')
        except Exception: pass
    folha = f'extrair/_trabalho/qc_{nome}.jpg'
    if not reg or '--folha' in sys.argv:   # (usuario 12/11) folha = 1 quadro por TAKE (~30), com o segundo escrito; o Code confere em ~1 min
        import io
        from PIL import ImageDraw
        ims = []
        for a, b in segs:
            r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{(a + b) / 2:.2f}', '-i', f, '-frames:v', '1', '-vf', 'scale=150:-2', '-f', 'image2', '-c:v', 'png', '-'], capture_output=True)
            try: im = Image.open(io.BytesIO(r.stdout)).convert('RGB')
            except Exception: continue
            ImageDraw.Draw(im).text((4, 4), f'{a:.1f}s {b - a:.1f}', fill=(255, 255, 0)); ims.append(im)
        if ims:
            cols = 10; w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols; sh = Image.new('RGB', (cols * w, rows * h))
            for k, im in enumerate(ims): sh.paste(im.resize((w, h)), ((k % cols) * w, (k // cols) * h))
            sh.save(folha, quality=85)
    if reg: hist[nome] = [str(h) for _, h in hs]; json.dump(hist, open(HIST, 'w', encoding='utf-8'))
    print(f'QC {nome}: {D:.1f}s, {len(segs)} pedacos, folha {folha}')
    defe = [('[BLOQUEIO] ' if d.startswith(('DURACAO', 'HOOK')) else '[FLAG] ') + d for d in defe]   # REGRA 43: so duracao e hook errado bloqueiam; o resto e flag p/ o Code avaliar e consertar (1 passada)
    print('DEFEITOS:' if defe else 'SEM DEFEITO AUTOMATICO (olhar a folha)', *defe, sep='\n  - ')
    sys.exit(3 if defe else 0)

if __name__ == '__main__': main()
