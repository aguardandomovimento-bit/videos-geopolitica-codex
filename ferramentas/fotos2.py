r"""Banco de FOTOS: fotos\geral\* -> fotos_banco\<nome>.jpg (1080x1920) + dois clipes de 1s (_zi = zoom-in, _zo = zoom-out) + variantes _fx (~15%).
uso: ferramentas\.venv-whisper\Scripts\python.exe ferramentas\fotos2.py [--procs N]
Retoma de onde parou (pula o que existe; banco\PARAR.txt para). Registra em banco\banco.csv (pasta=fotos, categoria=foto). Só detecta rosto, nunca identifica."""
import os, sys, csv, random, subprocess, time, glob
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
import numpy as np
import cv2
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from banco2 import FX, CAB, log, texto_grande  # noqa
EXT = ('.jpg', '.jpeg', '.png', '.webp', '.bmp', '.avif', '.jfif')
OUT = 'fotos_banco'
_det = None


def le(f):
    im = cv2.imread(f, cv2.IMREAD_COLOR)
    if im is None:   # formatos que o OpenCV não abre (avif etc.): decodifica via ffmpeg
        o = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        im = cv2.imdecode(np.frombuffer(o, np.uint8), cv2.IMREAD_COLOR) if o else None
    return im


def acha_rosto(im):
    global _det
    cv2.setNumThreads(1)
    h, w = im.shape[:2]
    k = 960 / max(h, w)
    sm = cv2.resize(im, (int(w * k), int(h * k))) if k < 1 else im
    k = sm.shape[1] / w
    if _det is None:
        _det = cv2.FaceDetectorYN.create('ferramentas/ia/yunet.onnx', '', (sm.shape[1], sm.shape[0]), 0.7, 0.3, 500)
    _det.setInputSize((sm.shape[1], sm.shape[0]))
    _, fs = _det.detect(sm)
    if fs is None or not len(fs):
        return None
    f = max(fs, key=lambda r: r[2] * r[3])
    return (f[0] + f[2] / 2) / k, (f[1] + f[3] / 2) / k, f[2] / k, f[3] / k, float(f[-1])


def faz_9x16(im):
    """Retorna (imagem 1080x1920, modo, rosto_tam, res_efetiva)."""
    h, w = im.shape[:2]
    f = acha_rosto(im)
    if f and f[3] / h >= 0.10:
        cx, cy, fw, fh, _ = f
        bh0 = min(h, w * 16 / 9)
        z = min(1.5, max(1.0, 0.30 * bh0 / fh))
        ch = bh0 / z
        cw = ch * 9 / 16
        x = min(max(cx - cw / 2, 0), w - cw)
        y = min(max(cy - 0.36 * ch, 0), h - ch)
        crop = im[int(y):int(y + ch), int(x):int(x + cw)]
        modo, ft = 'rosto', fh / ch
    elif w / h >= 1.2:   # horizontal sem rosto útil: foto inteira sobre fundo desfocado
        bg = im[:, int(max(0, (w - h * 9 / 16) / 2)):int(min(w, (w + h * 9 / 16) / 2))]
        bg = cv2.resize(bg, (1080, 1920), interpolation=cv2.INTER_AREA)
        bg = cv2.GaussianBlur(bg, (0, 0), 40)
        bg = (bg * 0.55).astype(np.uint8)
        nh = int(round(h * 1080 / w))
        fg = cv2.resize(im, (1080, nh), interpolation=cv2.INTER_LANCZOS4)
        y0 = (1920 - nh) // 2
        bg[y0:y0 + nh] = fg
        return bg, 'fundo_desfocado', 0.0, round(min(1.0, w / 1080), 2)
    else:
        ch = min(h, w * 16 / 9)
        cw = ch * 9 / 16
        x, y = (w - cw) / 2, (h - ch) / 2
        crop = im[int(y):int(y + ch), int(x):int(x + cw)]
        modo, ft = 'centro', 0.0
    res = crop.shape[0] / 1920.0
    out = cv2.resize(crop, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(out, (0, 0), 1.2)
    out = cv2.addWeighted(out, 1.4, blur, -0.4, 0)   # nitidez leve
    return out, modo, round(ft, 3), round(res, 2)


def clipe(jpg, fn, tipo, fx):
    z = "min(1+0.15*on/29,1.15)" if tipo == 'zi' else "max(1.15-0.15*on/29,1)"
    zp = f"scale=2160:3840:flags=lanczos,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=30:s=1080x1920:fps=30"
    vf = zp + (',' + FX[fx] if fx else '') + ',format=yuv420p'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '2', '-i', jpg, '-vf', vf, '-frames:v', '30', '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium',
                        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', fn], capture_output=True, text=True)
    return r.returncode == 0 and os.path.exists(fn)


def processa(f):
    if os.path.exists('banco/PARAR.txt'):
        return None
    stem = os.path.splitext(os.path.basename(f))[0]
    import unicodedata
    stem_a = unicodedata.normalize('NFKD', stem).encode('ascii', 'ignore').decode()   # nomes só ASCII (o OpenCV não abre caminho com acento no Windows)
    sid = ''.join(c if (c.isascii() and c.isalnum()) or c in '-_' else '_' for c in stem_a)[:60]
    import hashlib
    sid = sid + '_' + hashlib.md5(stem.encode()).hexdigest()[:4]
    jpg = f'{OUT}/{sid}.jpg'
    rows = []
    try:
        im = le(f)
        if im is None:
            return dict(sid=sid, rows=[], erro='ilegivel')
        if not os.path.exists(jpg):
            out, modo, ft, res = faz_9x16(im)
            cv2.imwrite(jpg, out, [cv2.IMWRITE_JPEG_QUALITY, 95])
        else:
            modo, ft, res = '?', 0, 0
        R = random.Random(sid)
        fx = R.choice(list(FX)) if R.random() < 0.15 else None
        sharp = float(cv2.Laplacian(cv2.cvtColor(cv2.resize(im, (640, int(640 * im.shape[0] / im.shape[1]))), cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())
        for tipo in ('zi', 'zo'):
            nm = f'{sid}_{tipo}'
            fn = f'{OUT}/{nm}.mp4'
            if not (os.path.exists(fn) and os.path.getsize(fn) > 1000):
                if not clipe(jpg, fn, tipo, None):
                    continue
            base = [nm, sid, 'fotos', '0', '', '', 1 if modo == 'rosto' else 0, '', os.path.basename(f), 'fotos', 'foto', ft, round(sharp, 1), res, '', '', '']
            rows.append(base)
            if fx and tipo == R.choice(('zi', 'zo')):
                fnx = f'{OUT}/{nm}_fx.mp4'
                if (os.path.exists(fnx) and os.path.getsize(fnx) > 1000) or clipe(jpg, fnx, tipo, fx):
                    rows.append([nm + '_fx'] + base[1:16] + [fx])
        return dict(sid=sid, rows=rows, modo=modo)
    except Exception as e:
        return dict(sid=sid, rows=rows, erro=repr(e)[:150])


def contato():
    jpgs = sorted(glob.glob(f'{OUT}/*.jpg'))
    sel = [j for j in jpgs if not j.endswith('contato.jpg')][:40]
    cw_, chh, lab = 144, 256, 16
    img = np.zeros(((chh + lab) * 5, cw_ * 8, 3), np.uint8)
    for n, j in enumerate(sel):
        fr = cv2.imread(j)
        if fr is None:
            continue
        y, x = (n // 8) * (chh + lab), (n % 8) * cw_
        img[y:y + chh, x:x + cw_] = cv2.resize(fr, (cw_, chh))
        cv2.putText(img, os.path.basename(j)[:22], (x + 2, y + chh + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (255, 255, 255), 1)
    cv2.imwrite('banco/contato_fotos.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 80])


def main():
    procs = int(sys.argv[sys.argv.index('--procs') + 1]) if '--procs' in sys.argv else max(1, (os.cpu_count() or 4) - 2)
    os.makedirs(OUT, exist_ok=True)
    fotos = sorted(f for f in glob.glob('fotos/geral/**/*', recursive=True) if f.lower().endswith(EXT))
    ja = set()
    if os.path.exists('banco/banco.csv'):
        ja = {r['take'] for r in csv.DictReader(open('banco/banco.csv', encoding='utf-8')) if r.get('pasta') == 'fotos'}
    log(f'FOTOS INICIO: {len(fotos)} fotos')
    n = erros = modos = 0
    cont = {}
    with Pool(procs) as pool, open('banco/banco.csv', 'a', newline='', encoding='utf-8') as fc:
        w = csv.writer(fc)
        for out in pool.imap_unordered(processa, fotos, chunksize=1):
            if out is None:
                continue
            novos = [r for r in out['rows'] if r[0] not in ja]
            w.writerows(novos)
            fc.flush()
            n += 1
            if out.get('erro'):
                erros += 1
                log(f"FOTO erro {out['sid']}: {out['erro']}")
            cont[out.get('modo', '?')] = cont.get(out.get('modo', '?'), 0) + 1
    contato()
    log(f'=== FOTOS FEITAS: {n} fotos, erros {erros}, modos {cont}')


if __name__ == '__main__':
    main()
