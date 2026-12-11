"""Cria takes de 2 s (1080x1920, recorte 9:16 no rosto) de videos de UMA pessoa para banco_novo\<pasta>\. Identidade vem do video/canal baixado, NUNCA do rosto (so detecta que ha rosto).
uso (venv-whisper): python ferramentas\recortar_pessoa.py <pasta> <video> [<video>...] [--max N]"""
import os, sys, subprocess, cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
a = sys.argv[1:]; mx = int(a[a.index('--max') + 1]) if '--max' in a else 24
if '--max' in a: del a[a.index('--max'):a.index('--max') + 2]
pasta, vids = a[0], a[1:]; OUT = os.path.join('banco_novo', pasta); os.makedirs(OUT, exist_ok=True)
det = None; n = len([f for f in os.listdir(OUT) if f.endswith('.mp4')]); feitos = 0
# (ALBA 10/11) DEDUP=1: nao recorta de novo janela ja existente no banco (compara o 1o quadro da janela com o 1o quadro de cada take existente) -> permite --max maior sem repetir takes
EXG = []
if os.environ.get('DEDUP') == '1':
    for f_ in os.listdir(OUT):
        if f_.endswith('.mp4'):
            c_ = cv2.VideoCapture(os.path.join(OUT, f_)); ok_, im_ = c_.read(); c_.release()
            if ok_: EXG.append(cv2.resize(cv2.cvtColor(im_, cv2.COLOR_BGR2GRAY), (27, 48)).astype(float))
def _dup(cap_, t_, x0_, cw_, H_):
    if not EXG: return False
    cap_.set(cv2.CAP_PROP_POS_MSEC, t_ * 1000); ok_, im_ = cap_.read()
    if not ok_: return False
    g_ = cv2.resize(cv2.cvtColor(im_[:, x0_:x0_ + cw_], cv2.COLOR_BGR2GRAY), (27, 48)).astype(float)
    return any(abs(g_ - e_).mean() < 14 for e_ in EXG)
PV = int(os.environ.get('PORVID', '999'))   # (14/11 usuario) cota de takes POR VIDEO-FONTE: o banco deve ter MUITOS videos diferentes por pessoa, poucos takes de cada
for v in vids:
    nv = 0
    if feitos >= mx: break   # (12/11 pos-OPUS) cota cheia: nao varre os outros videos (antes varria todos -> lento)
    cap = cv2.VideoCapture(v); W = int(cap.get(3)); H = int(cap.get(4)); fps = cap.get(5) or 30; tot = min(cap.get(7) / fps, float(os.environ.get('SCAN_S', '180')))   # varre so os primeiros SCAN_S s
    if det is None: SC = min(1.0, 640 / W); det = cv2.FaceDetectorYN.create('ferramentas/ia/yunet.onnx', '', (int(W*SC), int(H*SC)), 0.8, 0.3, 20)
    SC = min(1.0, 640 / W); det.setInputSize((int(W*SC), int(H*SC))); amostras = []  # (t, cx, fw, gray_pequeno)
    t = 0.0
    while t < tot - 2.5:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, im = cap.read()
        if not ok: break
        _, fs = det.detect(cv2.resize(im, (int(W*SC), int(H*SC))) if SC < 1 else im);
        if fs is not None and SC < 1: fs = fs.copy(); fs[:, :4] /= SC
        g = cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (48, 27)).astype(float)
        if fs is not None and len(fs):
            x, y, fw, fh = max(fs, key=lambda r: r[2] * r[3])[:4]; lap = cv2.Laplacian(cv2.cvtColor(im[int(max(y,0)):int(y+fh), int(max(x,0)):int(x+fw)], cv2.COLOR_BGR2GRAY), cv2.CV_64F).var() if fw > 10 else 0
            amostras.append((t, x + fw / 2, fw, g, lap, y + fh / 2))
        else: amostras.append((t, None, 0, g, 0, 0))
        t += 0.5
    i = 0
    while i < len(amostras) - 4 and feitos < mx and nv < PV:
        w = amostras[i:i + 5]  # 2 s
        ok = all(s[1] is not None and s[2] >= W * (0.04 if (os.environ.get('LOOSE','1') == '1') else 0.07) and s[4] > (15 if (os.environ.get('LOOSE','1') == '1') else 40) for s in w)
        if ok:
            cxs = [s[1] for s in w]; ok = (max(cxs) - min(cxs)) < W * (0.15 if (os.environ.get('LOOSE','1') == '1') else 0.09) and max(abs(w[k][3] - w[k + 1][3]).mean() for k in range(4)) < (45 if (os.environ.get('LOOSE','1') == '1') else 28)
        if ok:
            cx = float(np.mean([s[1] for s in w])); cw = int(round(H * 9 / 16)); x0 = int(max(0, min(W - cw, cx - cw / 2)))
            if os.environ.get('DEDUP') == '1' and _dup(cap, w[0][0], x0, cw, H): i += 6; continue
            n += 1
            o = os.path.join(OUT, f"{pasta}_{os.path.splitext(os.path.basename(v))[0].replace('_', '-')}_{n:04d}.mp4")   # (12/11 tarde) ID do video no nome = origem conhecida (antes tudo virava LEGADO e travava o estoque)
            r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{w[0][0]:.2f}', '-t', '2', '-i', v, '-vf', f'crop={cw}:{H}:{x0}:0,scale=1080:1920:flags=lanczos,unsharp=5:5:0.8:5:5:0.0,fps=30,format=yuv420p', '-an', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', o], capture_output=True)
            if r.returncode == 0: feitos += 1; nv += 1
            i += 6
        else: i += 1
print('OK', pasta, feitos, 'takes')
