r"""(usuario 14/11 tarde) ENQUADRAMENTO DO SPLIT: 'tem que enquadrar sempre o split, ele sempre sai cortando' -> o recorte de cada metade segue o ROSTO (YuNet), nao um y fixo.
uso: from enquadra import crop_rosto;  crop_rosto(arquivo, 1080, 960) -> 'scale=...,crop=1080:960:X:Y' (filtro ffmpeg pronto)
Sem rosto achado: centro horizontal e 15% do topo (cabeca costuma ficar em cima)."""
import os, subprocess, functools
import numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DET = os.path.join(R, 'ferramentas', 'ia', 'yunet.onnx')
def _quadros(f, n=3):
    if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
        im = cv2.imdecode(np.fromfile(f, dtype=np.uint8), cv2.IMREAD_COLOR); return [im] if im is not None else []
    try: d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 1)
    except Exception: d = 1
    out = []
    for i in range(n):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{d * (i + 1) / (n + 1):.2f}', '-i', f, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
        if r.stdout: im = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR); out.append(im) if im is not None else None
    return out
@functools.lru_cache(maxsize=512)
def rosto(f):
    """(w, h, cx, cy) do MAIOR rosto (media dos quadros) ou (w, h, None, None)"""
    qs = _quadros(f);
    if not qs: return (1080, 1920, None, None)
    h, w = qs[0].shape[:2]; det = cv2.FaceDetectorYN.create(DET, '', (w, h), 0.6); cs = []
    for q in qs:
        det.setInputSize((q.shape[1], q.shape[0])); _, fa = det.detect(q)
        if fa is not None and len(fa): b = max(fa, key=lambda x: x[2] * x[3]); cs.append((b[0] + b[2] / 2, b[1] + b[3] / 2))
    if not cs: return (w, h, None, None)
    return (w, h, float(np.mean([c[0] for c in cs])), float(np.mean([c[1] for c in cs])))
def crop_rosto(f, TW=1080, TH=960, alvo_y=0.42):
    w, h, cx, cy = rosto(f); s = max(TW / w, TH / h); SW, SH = int(round(w * s / 2) * 2), int(round(h * s / 2) * 2)
    if cx is None: x = (SW - TW) // 2; y = int((SH - TH) * 0.15)
    else: x = int(min(max(cx * s - TW / 2, 0), SW - TW)); y = int(min(max(cy * s - TH * alvo_y, 0), SH - TH))
    return f'scale={SW}:{SH},crop={TW}:{TH}:{x}:{y}'
if __name__ == '__main__':
    import sys
    for f in sys.argv[1:]: print(os.path.basename(f), rosto(f), crop_rosto(f))
