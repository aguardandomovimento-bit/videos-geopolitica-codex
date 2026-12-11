r"""FACECAM (VESPER 10/11): coloca a GRAVACAO do usuario num circulo/quadrado arredondado com RECORTE AUTOMATICO no rosto (YuNet + suavizacao) sobre um video de fundo do modelo novo.
uso (venv-whisper): python ferramentas\facecam_pip.py <gravacao.mp4> <fundo.mp4> <saida.mp4> [--forma circulo|quadrado] [--pos br|bl|tr|tl] [--tam 520] [--dur S]
Audio = o da gravacao (voz do usuario); o do fundo e descartado."""
import os, sys, subprocess, cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
a = sys.argv[1:]; rec, bg, out = a[:3]
def opt(k, d): return a[a.index(k) + 1] if k in a else d
forma, pos, S = opt('--forma', 'circulo'), opt('--pos', 'br'), int(opt('--tam', '520')); lim = float(opt('--dur', '0')) or None
cap = cv2.VideoCapture(rec); W, H = int(cap.get(3)), int(cap.get(4)); fps = cap.get(5) or 30; n = int(cap.get(7)); n = min(n, int(lim * fps)) if lim else n
det = cv2.FaceDetectorYN.create('ferramentas/ia/yunet.onnx', '', (W, H), 0.7, 0.3, 5)
pts = []; last = (W / 2, H / 2, min(W, H) * 0.5)
for i in range(n):  # passo 1: trilha do rosto (detecta a cada 3 quadros; interpola)
    ok, fr = cap.read()
    if not ok: n = i; break
    if i % 3 == 0:
        _, f = det.detect(fr)
        if f is not None and len(f): b = max(f, key=lambda r: r[2] * r[3]); last = (b[0] + b[2] / 2, b[1] + b[3] / 2, max(b[2], b[3]) * 2.4)
    pts.append(last)
P = np.array(pts); k = int(fps * 0.6) | 1; ker = np.ones(k) / k
sm = np.stack([np.convolve(np.pad(P[:, j], (k // 2, k // 2), mode='edge'), ker, mode='valid') for j in range(3)], 1)  # suavizacao (anti-tremida)
yy, xx = np.mgrid[0:S, 0:S]; c = S / 2
if forma == 'circulo': m = (np.hypot(yy - c, xx - c) <= c - 6); ring = (np.hypot(yy - c, xx - c) <= c) & ~m
else: m = np.ones((S, S), bool); r = 60; ring = np.zeros((S, S), bool); cx = np.clip(np.abs(xx - c) - (c - r), 0, None); cy = np.clip(np.abs(yy - c) - (c - r), 0, None); m = np.hypot(cx, cy) <= r - 6; ring = (np.hypot(cx, cy) <= r) & ~m
tmp = os.path.join(os.environ.get('TEMP', '.'), 'facecam.mov')
pr = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{S}x{S}', '-r', str(fps), '-i', '-', '-c:v', 'qtrle', tmp], stdin=subprocess.PIPE)
cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
for i in range(n):
    ok, fr = cap.read()
    if not ok: break
    cx_, cy_, s_ = sm[i]; s_ = max(60, min(s_, min(W, H))); x0 = int(np.clip(cx_ - s_ / 2, 0, W - s_)); y0 = int(np.clip(cy_ - s_ * 0.45, 0, H - s_)); crop = cv2.resize(fr[y0:y0 + int(s_), x0:x0 + int(s_)], (S, S), interpolation=cv2.INTER_AREA)
    rgba = np.zeros((S, S, 4), np.uint8); rgba[m, :3] = crop[m][:, ::-1]; rgba[m, 3] = 255; rgba[ring] = (255, 255, 255, 255)
    pr.stdin.write(rgba.tobytes())
pr.stdin.close(); pr.wait()
M = 40; xy = {'br': f'W-w-{M}:H-h-{M + 330}', 'bl': f'{M}:H-h-{M + 330}', 'tr': f'W-w-{M}:{M + 120}', 'tl': f'{M}:{M + 120}'}[pos]  # acima da legenda/setinha
dur = n / fps
cmd = ['ffmpeg', '-y', '-v', 'error', '-i', bg, '-i', tmp, '-i', rec, '-t', f'{dur:.2f}', '-filter_complex', f"[1:v]fade=t=in:st=0:d=0.3:alpha=1[p];[0:v][p]overlay={xy}:eof_action=pass[v]", '-map', '[v]', '-map', '2:a?', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-c:a', 'aac', '-pix_fmt', 'yuv420p', out]
r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace'); print('ERRO ' + r.stderr[-400:] if r.returncode else f'OK {out} ({dur:.1f}s, {forma}, {pos})')
