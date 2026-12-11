r"""Banco NOVO por pessoa/tema (banco_novo\<pasta>\), a partir de busca/URL do YouTube (sem login) ou arquivo local. Detecta rosto (YuNet, sem identificar) e texto queimado (RapidOCR).
uso (venv-whisper): python ferramentas\banco_novo.py <pasta> pessoa|tema "<busca ou URL ou arquivo>" [n_videos=2] [max_takes=40]
Takes: 2 s, 1080x1920, 30 fps, sem audio. A PASTA define quem e quem. Depois: aposentar_banco.py libera o mesmo tamanho do banco antigo."""
import os, sys, glob, hashlib, subprocess
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, 'ferramentas')
from recorte import THREADS
pasta, tipo, fonte = sys.argv[1], sys.argv[2], sys.argv[3]; nv = int(sys.argv[4]) if len(sys.argv) > 4 else 2; mx = int(sys.argv[5]) if len(sys.argv) > 5 else 40
FT = os.path.join('banco_novo', '_fontes'); OUT = os.path.join('banco_novo', pasta); os.makedirs(FT, exist_ok=True); os.makedirs(OUT, exist_ok=True)
def baixa():
    if os.path.isfile(fonte): return [fonte]
    url = fonte if fonte.startswith('http') else f'ytsearch{nv * 3}:{fonte}'
    tag = hashlib.md5(fonte.encode()).hexdigest()[:6]; tpl = os.path.join(FT, f'{pasta}_{tag}_%(id)s.%(ext)s')
    subprocess.run([sys.executable, '-m', 'yt_dlp', '-q', '--no-warnings', '--ignore-errors', '--max-downloads', str(nv), '--match-filter', 'duration>40 & duration<1200', '-f', 'bv*[height<=1080][ext=mp4]/b[height<=1080]', '--download-sections', '*0:20-7:00', '-o', tpl, url])
    return glob.glob(os.path.join(FT, f'{pasta}_{tag}_*.mp4'))
yn = None
def rostos(img):
    global yn
    h, w = img.shape[:2]
    if yn is None: yn = cv2.FaceDetectorYN.create('ferramentas/ia/yunet.onnx', '', (w, h), 0.7)
    yn.setInputSize((w, h)); return [f[:4] for f in (yn.detect(img)[1] if yn.detect(img)[1] is not None else [])]
ocr = None
def tem_texto(img, x0, x1):
    global ocr
    if ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        ocr = RapidOCR()
    r, _ = ocr(img[:, x0:x1]);
    if not r: return False
    Hc, Wc = img.shape[:2]; area = 0; meio = False
    for b in r:
        if len(b[1]) < 3: continue
        xs = [p[0] for p in b[0]]; ys = [p[1] for p in b[0]]; a = (max(xs) - min(xs)) * (max(ys) - min(ys)); area += a
        cy = sum(ys) / 4
        if 0.25 * Hc < cy < 0.72 * Hc and a > 0.012 * Hc * Wc: meio = True
        if cy > 0.62 * Hc and (max(xs) - min(xs)) > 0.22 * Wc: meio = True  # tarja/lower-third de telejornal
    return meio or area > 0.07 * Hc * Wc
def hist(f):
    return cv2.calcHist([cv2.resize(f, (64, 64))], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3).flatten()
tot = 0; motivos = {}
for src in baixa():
    cap = cv2.VideoCapture(src); fps = cap.get(5) or 30; dur = cap.get(7) / fps; W, H = int(cap.get(3)), int(cap.get(4)); sid = os.path.basename(src)[-12:-4].replace('_', ''); n = 0; t = 1.0
    passo = 3.0 if tipo == 'pessoa' else 5.0
    while t + 2.2 < dur and n < mx:
        t += passo; ini = t
        fs = []
        for dt in (0.1, 1.0, 1.9):
            cap.set(0, (ini + dt) * 1000); ok, fr = cap.read()
            if not ok: break
            fs.append(fr)
        if len(fs) < 3 or cv2.compareHist(hist(fs[0]), hist(fs[2]), cv2.HISTCMP_CORREL) < 0.65 or fs[1].mean() < 35 or cv2.Laplacian(fs[1], cv2.CV_64F).var() < 25: motivos['qualidade'] = motivos.get('qualidade', 0) + 1; continue
        ch = H; cx = W // 2; cy = H // 2
        if tipo == 'pessoa':
            rs = sorted(rostos(fs[1]), key=lambda r: -r[3])
            if not rs or rs[0][3] < 0.10 * H or (len(rs) > 1 and rs[1][3] > 0.7 * rs[0][3]): motivos['rosto'] = motivos.get('rosto', 0) + 1; continue
            x, y, w, h = rs[0]
            est = True
            for ff in (fs[0], fs[2]):
                r2 = sorted(rostos(ff), key=lambda r: -r[3])
                if not r2 or abs((r2[0][0] + r2[0][2] / 2) - (x + w / 2)) > 0.12 * W or r2[0][3] < 0.75 * h or r2[0][3] > 1.35 * h: est = False
            if not est or h < 0.14 * H: motivos['rosto_instavel'] = motivos.get('rosto_instavel', 0) + 1; continue
            ch = int(min(H, max(h / 0.30, 400))); cx = int(x + w / 2); cy = int(y + h / 2 + ch * 0.12)
        cw = int(ch * 9 / 16)
        if cw > W: cw = W; ch = int(cw * 16 / 9)
        x0 = int(np.clip(cx - cw / 2, 0, W - cw)); y0 = int(np.clip(cy - ch / 2, 0, H - ch))
        if tem_texto(fs[1][y0:y0 + ch], 0, cw): motivos['texto'] = motivos.get('texto', 0) + 1; continue
        o = os.path.join(OUT, f'{pasta}_{sid}_{int(ini):04d}.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', THREADS, '-ss', f'{ini:.2f}', '-t', '2', '-i', src, '-an', '-vf', f'crop={cw}:{ch}:{x0}:{y0},scale=1080:1920:flags=lanczos,fps=30,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', o], check=True)
        n += 1; tot += 1
    cap.release(); print(pasta, sid, 'takes', n, motivos, flush=True)
print('OK', pasta, tot, flush=True)

