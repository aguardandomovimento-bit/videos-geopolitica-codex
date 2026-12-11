r"""(12/11 pos-OPUS, usuario: 'o maldito jornalista que nao aguento mais') IDENTIDADE POR ROSTO: take da pasta <pessoa> so vale se o rosto bater com as FOTOS da pessoa.
Referencia = media dos embeddings SFace das fotos banco_novo\_fotos\<pessoa>\_raw\*.jpg (1 rosto). Take: 3 quadros; vale o melhor rosto. Cache: extrair\_rosto_cache.json.
uso direto (teste): python ferramentas\rosto_id.py <pessoa> <take.mp4> [...]"""
import os, sys, json, glob, subprocess
os.environ.setdefault('OPENCV_LOG_LEVEL', 'ERROR')
import numpy as np, cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DET = os.path.join(ROOT, 'ferramentas', 'ia', 'yunet.onnx'); REC = os.path.join(ROOT, 'ferramentas', 'ia', 'sface.onnx')
CF = os.path.join(ROOT, 'extrair', '_rosto_cache2.json'); LIM = float(os.environ.get('ROSTO_LIM', '0.36'))   # (Opus 14/11) cache novo: criterio do maior rosto
_rec = None; _ref = {}; _cache = None

def _r():
    global _rec
    if _rec is None: _rec = cv2.FaceRecognizerSF.create(REC, '')
    return _rec

def _feats(img, maxf=3):
    h, w = img.shape[:2]; sc = min(1.0, 640 / max(h, w)); im = cv2.resize(img, (int(w * sc), int(h * sc))) if sc < 1 else img
    d = cv2.FaceDetectorYN.create(DET, '', (im.shape[1], im.shape[0]), 0.8, 0.3, 20); _, fs = d.detect(im)
    if fs is None: return []
    fs = sorted(fs, key=lambda f: -f[2] * f[3])[:maxf]
    return [_r().feature(_r().alignCrop(im, f)).flatten() for f in fs if f[2] > 28]

def ref_takes(p, maxt=90):
    """(Opus 14/11) sem fotos de 1 rosto (davi/tarcisio/obama/janones: fotos com varias pessoas): referencia = ROSTO DOMINANTE dos proprios takes
    (medoide do maior grupo de rostos parecidos; a pessoa da pasta e a maioria). Precisa grupo >= 5 e >= 35% dos rostos. Cache extrair\\_rosto_ref_<p>.npy"""
    cf = os.path.join(ROOT, 'extrair', f'_rosto_ref_{p}.npy')
    if os.path.exists(cf): return np.load(cf)
    vids = sorted(f for f in glob.glob(os.path.join(ROOT, 'banco_novo', p, '*.mp4')) if '_zi' not in f)
    if not vids: return None
    st = max(1, len(vids) // maxt); F = []
    for f in vids[::st][:maxt]:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '1.0', '-i', f, '-frames:v', '1', '-f', 'image2', '-c:v', 'png', '-'], capture_output=True)
        im = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR) if r.stdout else None
        ft = _feats(im, maxf=1) if im is not None else []
        if ft: F.append(ft[0] / np.linalg.norm(ft[0]))
    if len(F) < 8: return None
    M = np.array(F); S = M @ M.T; viz = (S >= 0.45).sum(1); i = int(viz.argmax())
    if viz[i] < 5 or viz[i] < 0.35 * len(F): return None
    m = M[S[i] >= 0.45].mean(0); m = m / np.linalg.norm(m); np.save(cf, m); return m

def referencia(p):
    if p in _ref: return _ref[p]
    fl = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'banco_novo', '_fotos', p, '_raw', '*.jpg')))[:25]:
        try: im = cv2.imdecode(np.fromfile(f, dtype=np.uint8), cv2.IMREAD_COLOR)
        except Exception: im = None
        if im is None: continue
        ft = _feats(im, maxf=2)
        if len(ft) == 1: fl.append(ft[0] / np.linalg.norm(ft[0]))
    if len(fl) < 3: _ref[p] = ref_takes(p); return _ref[p]
    m = np.mean(fl, axis=0); sims = [float(np.dot(m / np.linalg.norm(m), x)) for x in fl]
    fl = [x for x, s in zip(fl, sims) if s >= np.median(sims) - 0.1]   # tira fotos estranhas (outra pessoa na pasta)
    m = np.mean(fl, axis=0); _ref[p] = m / np.linalg.norm(m); return _ref[p]

def score(p, take):
    """similaridade (0-1) do melhor rosto do take com a pessoa; None = sem referencia (nao decide)."""
    global _cache
    if _cache is None:
        try: _cache = json.load(open(CF))
        except Exception: _cache = {}
    k = p + '|' + os.path.basename(take)
    if k in _cache: return _cache[k]
    ref = referencia(p)
    if ref is None: return None
    best = -1.0
    for t in ((0,) if take.lower().endswith(('.jpg', '.jpeg', '.png')) else (0.3, 1.0, 1.7)):   # (12/11 tarde) foto: le a imagem direto
        if take.lower().endswith(('.jpg', '.jpeg', '.png')): im = cv2.imdecode(np.fromfile(take, np.uint8), cv2.IMREAD_COLOR)
        else:
            r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', take, '-frames:v', '1', '-f', 'image2', '-c:v', 'png', '-'], capture_output=True)
            im = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR) if r.stdout else None
        if im is None: continue
        for ft in _feats(im, maxf=1): best = max(best, float(np.dot(ref, ft / np.linalg.norm(ft))))   # (Opus 14/11) so o MAIOR rosto (= o que o corte 9:16 mostra); antes 'melhor de 3' deixava passar Tarcisio com Bolsonaro ao fundo
        if best >= LIM + 0.1: break
    _cache[k] = round(best, 3)
    try: json.dump(_cache, open(CF, 'w'))
    except Exception: pass
    return _cache[k]

def nitido(take, lim=float(os.environ.get('NITIDEZ_LIM', '45'))):
    """(usuario 12/11: 'video do Trump de pessima qualidade') Laplaciano do quadro do meio em 540 px; cache."""
    global _cache
    if _cache is None:
        try: _cache = json.load(open(CF))
        except Exception: _cache = {}
    k = 'NIT|' + os.path.basename(take)
    if k not in _cache:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '1.0', '-i', take, '-frames:v', '1', '-vf', 'scale=540:-2', '-f', 'image2', '-c:v', 'png', '-'], capture_output=True)
        im = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_GRAYSCALE) if r.stdout else None
        _cache[k] = round(float(cv2.Laplacian(im, cv2.CV_64F).var()), 1) if im is not None else 0.0
        try: json.dump(_cache, open(CF, 'w'))
        except Exception: pass
    return _cache[k] >= lim

def e_a_pessoa(p, take):
    s = score(p, take)
    return True if s is None else s >= LIM

if __name__ == '__main__':
    for t in sys.argv[2:]: print(os.path.basename(t), score(sys.argv[1], t))
