"""Checagem do take de CIMA da abertura (tela dividida): rosto grande, nitido e a posicao vertical do rosto.
topo.info(arquivo) -> dict(cy, fw, nit) ou None (sem rosto / borrado). Só DETECTA rosto (YuNet), nunca identifica."""
import os, cv2, numpy as np
_det = None
FW_MAX = 330      # rosto maior que isso estoura o recorte depois do zoom
FW_MIN = 230      # largura minima do rosto (px, em 1080 de largura)
NIT_MIN = 60.0    # nitidez minima (variancia do Laplaciano do rosto, 160 px)
TEMPOS = (0.05, 0.8, 1.6)  # cobre a janela da abertura (1,7 s): rosto precisa estar parado no enquadramento
_ocr = None


def texto_na_imagem(im, y0, y1, k):
    """True se ha texto/logo queimado dentro da faixa y0..y1 (a metade de cima usada). RapidOCR so detecta caixas; nunca identifica ninguem."""
    global _ocr
    try:
        if _ocr is None:
            from rapidocr_onnxruntime import RapidOCR
            _ocr = RapidOCR()
        r, _ = _ocr(im, use_cls=False, use_rec=False)
    except Exception:
        return False
    for b in (r or []):
        top = min(p[1] for p in b) * k; bot = max(p[1] for p in b) * k
        if bot - top >= 18 and bot > y0 and top < y1:
            return True
    return False


def _detector(w, h):
    global _det
    if _det is None:
        cv2.setNumThreads(1)
        _det = cv2.FaceDetectorYN.create(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ia', 'yunet.onnx'), '', (w, h), 0.7, 0.3, 50)
    _det.setInputSize((w, h))
    return _det


import json as _j
_CF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'banco_novo', '_topo_cache.json')
try:
    _C = _j.load(open(_CF, encoding='utf-8'))
except Exception:
    _C = {}


def info(f):
    """cache em banco_novo\_topo_cache.json (chave: caminho|tamanho|mtime)"""
    try:
        k = f'{f}|{os.path.getsize(f)}|{int(os.path.getmtime(f))}'
    except OSError:
        return _info(f)
    if k in _C:
        return _C[k]
    r = _info(f); _C[k] = r
    try:
        _j.dump(_C, open(_CF, 'w', encoding='utf-8'))
    except Exception:
        pass
    return r


def _info(f, relax=False):
    cap = cv2.VideoCapture(f); res = []
    try:
        for t in TEMPOS:
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, im = cap.read()
            if not ok:
                return None
            h, w = im.shape[:2]; k = 1080 / w
            _, fs = _detector(w, h).detect(im)
            if fs is None or not len(fs):
                return None
            f0 = max(fs, key=lambda r: r[2] * r[3]); x, y, fw, fh = f0[:4]
            # so rosto de FRENTE: nariz entre os olhos (perfil enquadra mal e corta o rosto)
            re_x, le_x, no_x = f0[4], f0[6], f0[8]; ed = abs(le_x - re_x)
            if f0[14] < (0.68 if relax == 2 else 0.85 if relax else 0.93):  # deteccao fraca = rosto coberto (mao), borrado ou muito inclinado
                return None
            if ed < (0.2 if relax else 0.28) * fw or abs(no_x - (re_x + le_x) / 2) > (0.5 if relax == 2 else 0.32 if relax else 0.2) * ed:
                return None
            x, y, fw, fh = int(max(x, 0)), int(max(y, 0)), int(fw), int(fh)
            cr = im[y:y + fh, x:x + fw]
            if cr.size == 0:
                return None
            nit = cv2.Laplacian(cv2.resize(cv2.cvtColor(cr, cv2.COLOR_BGR2GRAY), (160, 160)), cv2.CV_64F).var()
            cyf = (y + fh / 2) * k - 0.14 * 1.2 * fw * k
            if os.environ.get('TOPO_OCR') == '1' and texto_na_imagem(im, cyf - 480, cyf + 480, k):  # desligado (usuario: texto queimado nao e problema)
                return None
            res.append(((y + fh / 2) * k, fw * k, nit, (x + fw / 2) * k))
    finally:
        cap.release()
    _st = 300 if relax == 2 else 260 if relax else 140
    if max(r[0] for r in res) - min(r[0] for r in res) > _st or max(r[3] for r in res) - min(r[3] for r in res) > _st:
        return None  # rosto se mexe demais no quadro: o recorte fixo perderia o rosto
    fw = min(r[1] for r in res); cy = float(np.mean([r[0] for r in res])) - 0.14 * 1.2 * fw  # caixa do YuNet vai da sobrancelha ao queixo: sobe para o centro da cabeca
    fw = min(r[1] for r in res); nit = min(r[2] for r in res); cx = float(np.mean([r[3] for r in res]))
    if relax:
        return {'cy': cy, 'cx': cx, 'fw': fw, 'nit': nit, 'ok': 150 <= fw <= (600 if relax == 2 else 520) and nit >= 25 and 250 <= cx <= 830 and 400 <= cy <= 1500}
    return {'cy': cy, 'cx': cx, 'fw': fw, 'nit': nit, 'ok': FW_MIN <= fw <= FW_MAX and nit >= NIT_MIN and 330 <= cx <= 750 and 470 <= cy <= 1390}


def info_relax(f):
    """(07/11) versao RELAXADA para o ASSUNTO do video: melhor rosto da propria pessoa em vez de trocar por outra pessoa. Cache proprio."""
    try:
        k = f'R|{f}|{os.path.getsize(f)}|{int(os.path.getmtime(f))}'
    except OSError:
        return _info(f, True)
    if k in _C:
        return _C[k]
    r = _info(f, True); _C[k] = r
    try:
        _j.dump(_C, open(_CF, 'w', encoding='utf-8'))
    except Exception:
        pass
    return r


def info_relax2(f):
    """(07/11) 3o nivel, so p/ o ASSUNTO sem take estrito/relaxado (ex.: Putin: deteccao 0,7-0,8, rosto grande): melhor rosto frontal da propria pessoa."""
    try:
        k = f'R2|{f}|{os.path.getsize(f)}|{int(os.path.getmtime(f))}'
    except OSError:
        return _info(f, 2)
    if k in _C:
        return _C[k]
    r = _info(f, 2); _C[k] = r
    try:
        _j.dump(_C, open(_CF, 'w', encoding='utf-8'))
    except Exception:
        pass
    return r
