r"""BANCO GIGANTE de takes de 2s (1080x1920, x264 crf14 preset medium) de TODOS os clipes de clipes_originais\<pasta>\.
uso: python ferramentas\banco2.py [--estimar] [--so pasta1,pasta2] [--procs N]
 - pode parar com banco\PARAR.txt (termina o clipe atual) e retomar: pula o que consta em banco\feitos.txt e takes que jÃ¡ existem
 - log em banco\progresso.txt ; registro em banco\banco.csv (colunas antigas + novas) ; origem em banco\origem.csv
 - SÃ“ detecta rosto (YuNet), nunca identifica ninguÃ©m. Originais nunca sÃ£o alterados."""
import os, sys, re, csv, json, glob, random, subprocess, time, hashlib, unicodedata
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np
import cv2
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from cortes import CORTES, ZOOM_FORTE, perfil_de

PESSOAS = {'andre', 'bolsonaro', 'cleitinho', 'davi', 'dilma', 'flavio', 'lula', 'moraes', 'nikolas', 'sergio', 'tarcisio', 'trump', 'vorcaro', 'tabata', 'michele', 'teresa', 'damares'}
GRUPOS = {'famosinhos', 'mulheres', 'neymar', 'sertanejos', 'stf'}
AMBIENTES = {'geopolitica', 'mapas', 'multidÃ£o', 'multidao'}
EXT = ('.mp4', '.mov', '.mkv', '.webm', '.avi', '.m4v')
W = 640            # largura de anÃ¡lise
FPS_A = 5          # quadros analisados por segundo
TAKE = 2.0
CAB = ['take', 'clipe', 'personagem', 'inicio_s', 'perfil', 'corte_logo', 'rosto', 'zoom',
       'origem', 'pasta', 'categoria', 'rosto_tam', 'nitidez', 'res_efetiva', 'movimento', 'gancho', 'efeito']
FX = {
    'zoomlento': "scale=w='1080*(1+0.12*t/2)':h=-2:eval=frame,crop=1080:1920",
    'punchin': "scale=w='1080*(1+0.20*max(0,1-t/0.3))':h=-2:eval=frame,crop=1080:1920",
    'flash': "fade=t=in:st=0:d=0.18:color=white",
    'vinheta': "vignette=PI/4",
    'rgbsplit': "rgbashift=rh=-8:bh=8:enable='between(t,0.5,0.8)'",
    'pb_curto': "hue=s=0:enable='between(t,0.4,1.0)'",
}
_det = None
_ocr = None
TOL = '--tolerante' in sys.argv   # 2ª passada: régua flexível (resgata clipes com 0-2 takes), takes marcados como 'tolerante'


def asc(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()


def categoria(p):
    return 'pessoa' if p in PESSOAS else ('grupo' if p in GRUPOS else 'ambiente')


def log(msg):
    with open('banco/progresso.txt', 'a', encoding='utf-8') as f:
        f.write(time.strftime('%H:%M:%S ') + msg + '\n')


def probe(src):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation:format=duration',
                        '-of', 'json', src], capture_output=True, text=True).stdout
    j = json.loads(o)
    s = j['streams'][0]
    w, h = int(s['width']), int(s['height'])
    rot = 0
    for sd in s.get('side_data_list', []):
        rot = sd.get('rotation', rot)
    if abs(int(rot)) in (90, 270):
        w, h = h, w
    return float(j['format']['duration']), w, h


def perfil_arquivo(stem):
    p = perfil_de(stem)
    if p:
        return p
    m = re.match(r'(.*?)_(\d{8})_', stem)
    return m.group(1) if m else ''


def detector(hs):
    global _det
    if _det is None:
        cv2.setNumThreads(1)
        _det = cv2.FaceDetectorYN.create('ferramentas/ia/yunet.onnx', '', (W, hs), 0.7, 0.3, 500)
    _det.setInputSize((W, hs))
    return _det


def varre(src, w, h, dur, com_rosto):
    """Uma passada de ffmpeg em baixa resoluÃ§Ã£o: medidas por quadro (5 fps), cortes de cena e rostos."""
    hs = int(round(h * W / w / 2)) * 2
    cmd = ['ffmpeg', '-v', 'error', '-threads', '2', '-t', f'{min(dur, 600):.2f}', '-i', src, '-vf', f'fps={FPS_A},scale={W}:{hs}:flags=bilinear',
           '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    size = W * hs * 3
    det = detector(hs) if com_rosto else None
    bright, contr, sharp, motion, cut, face = [], [], [], [], [], []
    rowmax = np.zeros(hs, np.float32)
    colmax = np.zeros(W, np.float32)
    prev = None
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        fr = np.frombuffer(buf, np.uint8).reshape(hs, W, 3)
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        bright.append(float(g.mean()))
        contr.append(float(g.std()))
        sharp.append(float(cv2.Laplacian(g, cv2.CV_64F).var()))
        rowmax = np.maximum(rowmax, g.mean(1))
        colmax = np.maximum(colmax, g.mean(0))
        sm = cv2.resize(g, (64, max(2, int(hs * 64 / W))), interpolation=cv2.INTER_AREA).astype(np.float32)
        d = float(np.abs(sm - prev).mean()) if prev is not None else 0.0
        prev = sm
        cut.append(d > 30)
        motion.append(0.0 if d > 30 else d)
        fb = None
        if det is not None:
            _, fs = det.detect(fr)
            if fs is not None and len(fs):
                f = max(fs, key=lambda r: r[2] * r[3])
                x, y, fw, fh = [float(v) for v in f[:4]]
                x0, y0 = max(0, int(x)), max(0, int(y))
                roi = g[y0:int(y + fh), x0:int(x + fw)]
                fb = (x + fw / 2, y + fh / 2, fw, fh, float(f[-1]), float(roi.mean()) if roi.size else 0.0)
        face.append(fb)
    p.stdout.close()
    p.wait()
    if len(bright) < FPS_A * 4:
        return None
    ys = np.where(rowmax > 16)[0]
    xs = np.where(colmax > 16)[0]
    reg = [0.0, 0.0, float(W), float(hs)]
    if len(ys) and len(xs):
        rx0, rx1, ry0, ry1 = float(xs[0]), float(xs[-1] + 1), float(ys[0]), float(ys[-1] + 1)
        if (rx1 - rx0) * (ry1 - ry0) < 0.93 * W * hs:
            reg = [rx0, ry0, rx1 - rx0, ry1 - ry0]
    return dict(hs=hs, bright=np.array(bright), contr=np.array(contr), sharp=np.array(sharp), motion=np.array(motion), cut=np.array(cut),
                face=face, reg=reg, k=w / W)


def aplica_corte(reg, perfil, hs):
    c = CORTES.get(perfil)
    if not c:
        return reg, ''
    lado, f = c
    rx, ry, rw, rh = reg
    lw, lh = W * (1 - f), hs * (1 - f)
    x0, y0 = (W - lw) / 2, (hs * f if lado == 'top' else 0)
    nx0, ny0 = max(rx, x0), max(ry, y0)
    nx1, ny1 = min(rx + rw, x0 + lw), min(ry + rh, y0 + lh)
    return [nx0, ny0, nx1 - nx0, ny1 - ny0], 'corte'


def avalia(a, i, cat, reg, perfil, R):
    """Avalia a janela de 2s que comeÃ§a no quadro i. Retorna (candidato|None, motivo)."""
    n = int(TAKE * FPS_A)
    sl = slice(i, i + n)
    if a['cut'][i + 1:i + n].any():
        return None, 'corte_cena'
    if a['bright'][sl].mean() < (30 if TOL else 45):
        return None, 'escuro'
    sh = float(np.median(a['sharp'][sl]))
    if sh < (12 if TOL else 25):
        return None, 'borrado'
    rx, ry, rw, rh = reg
    bh0 = min(rh, rw * 16 / 9)
    mov = float(a['motion'][sl].mean())
    fbox = None
    ct = float(a['contr'][sl].mean())
    if cat == 'ambiente':
        z = 1.0
        ch = bh0 / z
        cw = ch * 9 / 16
        x, y = rx + (rw - cw) / 2, ry + (rh - ch) / 2
        ftam = 0.0
        fq = 0.0
    else:
        fs = [f for f in a['face'][sl] if f is not None]
        if len(fs) < (4 if TOL else 6):
            return None, 'sem_rosto'
        cx, cy = float(np.median([f[0] for f in fs])), float(np.median([f[1] for f in fs]))
        fh = float(np.median([f[3] for f in fs]))
        if float(np.median([f[5] for f in fs])) < (28 if TOL else 40):
            return None, 'escuro'
        zmin, zmax = ZOOM_FORTE.get(perfil, (1.15, 1.5))
        z = min(zmax, max(zmin, (0.36 if TOL else 0.30) * bh0 / max(fh, 1)))
        ch = bh0 / z
        cw = ch * 9 / 16
        if fh / ch < (0.07 if TOL else 0.10):
            return None, 'rosto_pequeno'
        x = min(max(cx - cw / 2, rx), rx + rw - cw)
        y = min(max(cy - 0.36 * ch, ry), ry + rh - ch)
        dentro = sum(1 for f in fs if x + 0.03 * cw <= f[0] - f[2] / 2 and f[0] + f[2] / 2 <= x + 0.97 * cw and y <= f[1] - f[3] / 2 and f[1] + f[3] / 2 <= y + ch)
        if dentro < (0.5 if TOL else 0.8) * len(fs):
            return None, 'rosto_fora'
        ftam = fh / ch
        fq = min(1.0, ftam / 0.30)
        fbox = (cx, cy, fh)
    k = a['k']
    ch_src = int(ch * k) // 2 * 2
    eff = ch_src / 1920.0
    if eff < (0.15 if TOL else 0.2):
        return None, 'res_baixa'
    g = 100 * (0.30 * fq + 0.20 * min(1, sh / 150) + 0.15 * min(1, mov / 12) + 0.15 * min(1, ct / 60) + 0.20 * min(1, eff / 0.6))
    if cat == 'ambiente':
        g = 100 * (0.35 * min(1, sh / 150) + 0.30 * min(1, mov / 12) + 0.15 * min(1, ct / 60) + 0.20 * min(1, eff / 0.6))
    if g < (8 if TOL else 18):
        return None, 'qualidade_baixa'
    return dict(i=i, s=i / FPS_A, box=(x, y, cw, ch), z=round(z, 2), ftam=round(ftam, 3), sharp=round(sh, 1), eff=round(eff, 2),
                mov=round(mov, 1), g=round(g, 1), face=1 if cat != 'ambiente' else 0, fbox=fbox), ''


def texto_grande(src, c, a):
    """True se o recorte final tem texto/legenda/logo grande. OCR só de DETECÇÃO (RapidOCR); só conta o texto dentro do recorte."""
    global _ocr
    if _ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr = RapidOCR(intra_op_num_threads=1, inter_op_num_threads=1)   # 1 thread por processo: sem isso o onnxruntime usa todos os núcleos em cada worker
    x, y, cw, ch = c['box']
    hs = a['hs']
    memo = a.setdefault('ocr', {})
    for t in ((int(round(c['s'] + 1.0)),) if TOL else (int(round(c['s'] + 0.4)), int(round(c['s'] + 1.5)))):   # quadro cheio a cada ~1s, reaproveitado entre janelas vizinhas
        if t not in memo and len(memo) >= (40 if TOL else 90):
            return True   # clipe cheio de legenda: já foram testados 90 quadros, o resto é descartado (limita o tempo por clipe)
        if t not in memo:
            o = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', src, '-vf', f'scale={W}:{hs}', '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                               capture_output=True).stdout
            boxes = []
            if len(o) >= W * hs * 3:
                im = np.frombuffer(o[:W * hs * 3], np.uint8).reshape(hs, W, 3)
                res, _ = _ocr(im, use_det=True, use_cls=False, use_rec=False)
                for bx in (res or []):
                    xs, ys = [q[0] for q in bx], [q[1] for q in bx]
                    boxes.append((min(xs), min(ys), max(xs), max(ys)))
            memo[t] = boxes
        area = 0.0
        for (x0, y0, x1, y1) in memo[t]:
            iw, ih = min(x1, x + cw) - max(x0, x), min(y1, y + ch) - max(y0, y)
            if iw <= 0 or ih <= 0:
                continue
            if TOL:   # tolerante: aceita legenda/poluição; só rejeita texto sobre o rosto ou texto ocupando >25% do recorte
                fb = c.get('fbox')
                if fb and min(x1, fb[0] + 0.35 * fb[2]) - max(x0, fb[0] - 0.35 * fb[2]) > 0 and min(y1, fb[1] + 0.45 * fb[2]) - max(y0, fb[1] - 0.45 * fb[2]) > 0:
                    return True
                area += iw * ih
                continue
            if iw >= 0.22 * cw and ih >= 0.012 * ch:
                return True
            area += iw * ih
        if area >= (0.25 if TOL else 0.012) * cw * ch:
            return True
    return False


def escolhe(src, cands, dur, ocupados, cap, a):
    cands = sorted(cands, key=lambda c: -c['g'])
    chosen, rej_texto = [], 0
    nb = max(1, min(cap, int((dur - 4 + 3) // 5)))
    def livre(c):
        return all(abs(c['s'] - o['s']) >= 5.0 for o in chosen) and all(abs(c['s'] - o) >= 5.8 for o in ocupados)
    bins = [[] for _ in range(nb)]
    for c in cands:
        bins[min(nb - 1, max(0, int((c['s'] - 1) / max(1.0, dur - 4) * nb)))].append(c)
    testados = set()

    def tenta(c):
        nonlocal rej_texto
        if id(c) in testados or not livre(c):
            return False
        testados.add(id(c))
        if texto_grande(src, c, a):
            rej_texto += 1
            return False
        chosen.append(c)
        return True
    for b in bins:  # 1Âª passada: um por faixa do clipe (espalha por toda a duraÃ§Ã£o)
        for c in b[:6]:
            if len(chosen) >= cap or tenta(c):
                break
    for c in cands:  # 2Âª passada: completa pelos melhores
        if len(chosen) >= cap:
            break
        tenta(c)
    chosen.sort(key=lambda c: c['s'])
    return chosen, rej_texto


def renderiza(src, c, fn, fn_fx, fx, a):
    k = a['k']
    x, y, cw, ch = c['box']
    base = (f'crop={int(cw * k) // 2 * 2}:{int(ch * k) // 2 * 2}:{int(x * k) // 2 * 2}:{int(y * k) // 2 * 2},scale=1080:1920:flags=lanczos,'
            f'unsharp=5:5:0.4:5:5:0.0,fps=30')
    cod = ['-an', '-c:v', 'libx264', '-crf', '17' if TOL else '14', '-preset', 'veryfast' if TOL else 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
    ent = ['-v', 'error', '-y', '-threads', '2', '-ss', f'{c["s"]:.2f}', '-t', f'{TAKE}', '-i', src]
    if fx is None:
        cmd = ['ffmpeg'] + ent + ['-vf', base + ',format=yuv420p'] + cod + [fn]
    else:
        fc = f'[0:v]{base},split=2[a][b];[a]format=yuv420p[ao];[b]{FX[fx]},format=yuv420p[bo]'
        cmd = ['ffmpeg'] + ent + ['-filter_complex', fc, '-map', '[ao]'] + cod + [fn] + ['-map', '[bo]'] + cod + [fn_fx]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(fn)


def processa(t):
    """t = (pasta, id, caminho, ocupados[inicio_s dos takes que jÃ¡ existem], primeiro_numero)."""
    pasta, cid, src, ocup, n0 = t
    if os.path.exists('banco/PARAR.txt'):
        return dict(parar=True, pasta=pasta, cid=cid)
    cat = categoria(pasta)
    pd = asc(pasta)
    out = dict(pasta=pasta, cid=cid, rows=[], motivos={}, tempo=0)
    t0 = time.time()
    try:
        dur, w, h = probe(src)
        if dur < 4.5:
            out['motivos']['clipe_curto'] = 1
            return out
        perfil = perfil_arquivo(os.path.splitext(os.path.basename(src))[0])
        a = varre(src, w, h, dur, cat != 'ambiente')
        if a is None:
            out['motivos']['clipe_curto'] = 1
            return out
        reg, corte = aplica_corte(a['reg'], perfil, a['hs'])
        N = len(a['bright'])
        cands, mot = [], {}
        for i in range(FPS_A, N - int(TAKE * FPS_A) - FPS_A, 2):
            c, m = avalia(a, i, cat, reg, perfil, None)
            if c:
                cands.append(c)
            else:
                mot[m] = mot.get(m, 0) + 1
        cap = 30 if dur >= 60 else 10
        cap = max(0, cap - len(ocup))
        chosen, rt = escolhe(src, cands, dur, ocup, cap, a)
        if rt:
            mot['texto'] = rt
        out['motivos'] = mot
        os.makedirs(f'banco/{pd}', exist_ok=True)
        for j, c in enumerate(chosen):
            nm = f'{cid}_t{n0 + j:02d}'
            fn = f'banco/{pd}/{nm}.mp4'
            R = random.Random(nm)
            fx = R.choice(list(FX)) if (R.random() < 0.15 and not TOL) else None
            fn_fx = f'banco/{pd}/{nm}_fx.mp4'
            if not (os.path.exists(fn) and os.path.getsize(fn) > 1000 and (fx is None or (os.path.exists(fn_fx) and os.path.getsize(fn_fx) > 1000))):
                if not renderiza(src, c, fn, fn_fx, fx, a):
                    out['motivos']['erro_ffmpeg'] = out['motivos'].get('erro_ffmpeg', 0) + 1
                    continue
            base = [nm, cid, pasta, f"{c['s']:.2f}", perfil, corte, c['face'], c['z'], os.path.basename(src), pasta, 'tolerante' if TOL else cat, c['ftam'], c['sharp'], c['eff'], c['mov'], c['g']]
            out['rows'].append(base + [''])
            if fx:
                out['rows'].append([nm + '_fx'] + base[1:] + [fx])
    except Exception as e:
        out['motivos']['erro'] = 1
        out['erro'] = repr(e)[:200]
    out['tempo'] = round(time.time() - t0, 1)
    return out


def contato(pasta):
    pd = asc(pasta)
    rows = [r for r in csv.DictReader(open('banco/banco.csv', encoding='utf-8')) if r.get('pasta') == pasta and not r['take'].endswith('_fx') and (not TOL or r.get('categoria') == 'tolerante')]
    rows.sort(key=lambda r: -float(r['gancho'] or 0))
    rows = rows[:40]
    if not rows:
        return
    cw_, chh, lab = 144, 256, 16
    img = np.zeros(((chh + lab) * 5, cw_ * 8, 3), np.uint8)
    for n, r in enumerate(rows):
        cap = cv2.VideoCapture(f"banco/{pd}/{r['take']}.mp4")
        cap.set(cv2.CAP_PROP_POS_FRAMES, 30)
        ok, fr = cap.read()
        cap.release()
        if not ok:
            continue
        y, x = (n // 8) * (chh + lab), (n % 8) * cw_
        img[y:y + chh, x:x + cw_] = cv2.resize(fr, (cw_, chh))
        cv2.putText(img, r['take'][-14:], (x + 2, y + chh + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.33, (255, 255, 255), 1)
    cv2.imwrite(f'banco/contato_{"tol_" if TOL else ""}{pd}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 80])


def prioridade(pastas):
    chaves = {'davi': ['alcolumbre', 'davi'], 'dilma': ['dilma'], 'tarcisio': ['tarcÃ­sio', 'tarcisio'], 'nikolas': ['nikolas'], 'cleitinho': ['cleitinho'],
              'sergio': ['moro', 'sÃ©rgio'], 'vorcaro': ['vorcaro'], 'neymar': ['neymar'], 'lula': ['lula'], 'flavio': ['flÃ¡vio', 'flavio'],
              'bolsonaro': ['bolsonaro'], 'moraes': ['moraes'], 'andre': ['mendonÃ§a'], 'trump': ['trump']}
    txt = ''
    for f in glob.glob('extrair/_audio/fb_audio_*.json') + glob.glob('extrair/_audio/modelo *.json'):
        try:
            txt += ' ' + ' '.join(x['w'] for x in json.load(open(f, encoding='utf-8'))['words']).lower()
        except Exception:
            pass
    cit = {p: sum(txt.count(k) for k in chaves.get(p, [])) for p in pastas}
    return cit


def main():
    estimar = '--estimar' in sys.argv
    so = sys.argv[sys.argv.index('--so') + 1].split(',') if '--so' in sys.argv else None
    procs = int(sys.argv[sys.argv.index('--procs') + 1]) if '--procs' in sys.argv else max(1, (os.cpu_count() or 4) - 2)
    os.makedirs('banco', exist_ok=True)
    pastas = sorted(d for d in os.listdir('clipes_originais') if os.path.isdir(f'clipes_originais/{d}'))
    if so:
        pastas = [p for p in pastas if p in so]
    arqs = {p: sorted(f for f in glob.glob(f'clipes_originais/{p}/**/*', recursive=True) if f.lower().endswith(EXT)) for p in pastas}
    cit = prioridade(pastas)
    pessoas_grupos = [p for p in pastas if categoria(p) != 'ambiente']
    ordem = sorted([p for p in pessoas_grupos if cit.get(p, 0) > 0], key=lambda p: -cit[p])
    ordem += sorted([p for p in pessoas_grupos if p not in ordem], key=lambda p: -len(arqs[p]))
    ordem += sorted([p for p in pastas if categoria(p) == 'ambiente'], key=lambda p: -len(arqs[p]))
    if TOL:   # prioridade do resgate: pastas mais pobres primeiro, ambientes por último
        pri = ['tarcisio', 'dilma', 'davi', 'trump', 'famosinhos', 'vorcaro', 'sergio', 'nikolas', 'cleitinho', 'bolsonaro', 'moraes', 'andre', 'lula', 'flavio',
               'mulheres', 'sertanejos', 'stf', 'neymar', 'geopolitica', 'mapas', 'multidão']
        ordem = [p for p in pri if p in pastas] + [p for p in ordem if p not in pri]
    # existentes
    ocup, n_exist = {}, {}
    cab_antigo = None
    if os.path.exists('banco/banco.csv'):
        rd = list(csv.reader(open('banco/banco.csv', encoding='utf-8')))
        cab_antigo = rd[0]
        for r in rd[1:]:
            try:
                ocup.setdefault(r[1], []).append(float(r[3]))
                if not r[0].endswith('_fx'):
                    n_exist[r[1]] = n_exist.get(r[1], 0) + 1
            except Exception:
                pass
    FEITOS = 'banco/feitos_tol.txt' if TOL else 'banco/feitos.txt'
    feitos = set(open(FEITOS, encoding='utf-8').read().split('\n')) if os.path.exists(FEITOS) else set()
    tarefas = []
    origem = []
    for p in ordem:
        pd = asc(p)
        for f in arqs[p]:
            stem = os.path.splitext(os.path.basename(f))[0]
            antigo = re.fullmatch(re.escape(pd) + r'_\d{3}', stem) is not None and stem in ocup
            cid = stem if (re.fullmatch(r'[a-z]+_\d{3}', stem)) else f'{pd}_' + hashlib.md5(stem.encode()).hexdigest()[:6]
            if cid in feitos or (TOL and n_exist.get(cid, 0) > 2):
                continue
            oc = ocup.get(cid, [])
            tarefas.append((p, cid, os.path.abspath(f), oc, 51 if TOL else (11 if oc else 1)))
            origem.append((cid, p, os.path.basename(f)))
    if estimar:
        tot, ntk = 0.0, 0
        from concurrent.futures import ThreadPoolExecutor
        def d(t):
            try:
                return probe(t[2])[0]
            except Exception:
                return 0.0
        with ThreadPoolExecutor(8) as ex:
            durs = list(ex.map(d, tarefas))
        for t, du in zip(tarefas, durs):
            tot += du
            if du >= 4.5:
                ntk += min(30 if du >= 60 else 10, int((du - 4 + 3) // 5)) * 0.6   # ~60% das janelas passam nos filtros
        print(f'clipes a processar: {len(tarefas)} | duraÃ§Ã£o total {tot / 3600:.1f} h | takes estimados ~{int(ntk)} (+15% fx) | tamanho ~{ntk * 1.15 * 4.5 / 1024:.0f} GB (4,5 MB/take)')
        print('ordem das pastas:', ordem)
        return
    if cab_antigo != CAB:   # migra o banco.csv antigo para o cabeÃ§alho novo (cÃ³pia de seguranÃ§a antes)
        if cab_antigo and not os.path.exists('banco/banco_antigo.csv'):
            import shutil
            shutil.copy('banco/banco.csv', 'banco/banco_antigo.csv')
        rows = [r + [''] * (len(CAB) - len(r)) for r in (rd[1:] if cab_antigo else [])]
        for r in rows:
            if len(r) >= 3 and not r[9]:
                r[9] = r[2]
                r[10] = categoria(r[2])
        with open('banco/banco.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(CAB)
            w.writerows(rows)
    faltam = {}
    for t in tarefas:
        faltam[t[0]] = faltam.get(t[0], 0) + 1
    log(f'INICIO{" TOLERANTE" if TOL else ""}: {len(tarefas)} clipes, {procs} processos. Ordem: {", ".join(ordem)}')
    tot = {'takes': 0, 'clipes': 0, 'zero': 0}
    motivos_pasta = {}
    resumo = {}
    t_ini = time.time()
    with Pool(procs) as pool, open('banco/banco.csv', 'a', newline='', encoding='utf-8') as fcsv, open(FEITOS, 'a', encoding='utf-8') as ffeitos, \
            open('banco/origem.csv', 'a', newline='', encoding='utf-8') as forig:
        wcsv, worig = csv.writer(fcsv), csv.writer(forig)
        origem_d = {o[0]: o for o in origem}
        for out in pool.imap_unordered(processa, tarefas, chunksize=1):
            if out.get('parar'):
                continue
            wcsv.writerows(out['rows'])
            fcsv.flush()
            if out['cid'] in origem_d:
                worig.writerow(origem_d[out['cid']])
                forig.flush()
            ffeitos.write(out['cid'] + '\n')
            ffeitos.flush()
            n = sum(1 for r in out['rows'] if not r[0].endswith('_fx'))
            tot['takes'] += len(out['rows'])
            tot['clipes'] += 1
            tot['zero'] += (n == 0)
            mp = motivos_pasta.setdefault(out['pasta'], {})
            for m, v in out['motivos'].items():
                mp[m] = mp.get(m, 0) + v
            rs = resumo.setdefault(out['pasta'], [0, 0, 0])
            rs[0] += 1
            rs[1] += n
            rs[2] += (n == 0)
            log(f"{out['pasta']}/{out['cid']}: {n} takes ({len(out['rows']) - n} fx) {out['tempo']}s" + (f" ERRO {out.get('erro')}" if out.get('erro') else ''))
            faltam[out['pasta']] -= 1
            if faltam[out['pasta']] == 0:
                contato(out['pasta'])
                top = sorted(mp.items(), key=lambda x: -x[1])[:6]
                log(f"=== PASTA {out['pasta']} FEITA: clipes {rs[0]}, takes {rs[1]}, clipes sem take {rs[2]}; janelas descartadas: {top}")
    parou = os.path.exists('banco/PARAR.txt')
    log(f"{'PARADO (PARAR.txt)' if parou else 'FIM'}: {tot['clipes']} clipes, {tot['takes']} itens, {(time.time() - t_ini) / 60:.1f} min")


if __name__ == '__main__':
    main()

