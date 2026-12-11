r"""(ZEFIRO 11/11) Remove flashes de 1-3 QUADROS (milesimos de segundo) de um video: quadro(s) muito diferentes dos vizinhos, que sao parecidos entre si, sao trocados pelo quadro anterior. Audio copiado.
uso (venv-whisper): python ferramentas\tira_flashes_quadros.py <in> <out> [--listar]"""
import sys, os, subprocess, cv2, numpy as np
vin, vout = sys.argv[1], sys.argv[2]; listar = '--listar' in sys.argv
cap = cv2.VideoCapture(vin); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); fr = []
while True:
    ok, f = cap.read()
    if not ok: break
    fr.append(f)
cap.release(); n = len(fr)
sm = [cv2.cvtColor(cv2.resize(f, (54, 96)), cv2.COLOR_BGR2GRAY).astype(float) for f in fr]
D = lambda a, b: float(np.abs(sm[a] - sm[b]).mean())
bad = set()
import re
o = subprocess.run(['ffmpeg', '-hide_banner', '-i', vin, '-vf', "select='gt(scene,0.15)',showinfo", '-an', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
cuts = [int(round(float(x) * fps)) for x in re.findall(r'pts_time:([0-9.]+)', o)]  # 1o quadro de cada segmento novo (deteccao de cena)
for c1, c2 in zip(cuts, cuts[1:]):
    if 1 <= c2 - c1 <= 3 and c1 > 2:  # segmento de 1-3 quadros entre dois cortes = flash (milesimos)
        for a_ in range(c1, c2): bad.add(a_)
ts = sorted(bad); print('quadros de flash:', len(ts), [round(t / fps, 2) for t in ts][:30])
if listar or not ts: sys.exit(0)
tmp = vout + '.tmp.mp4'; h, w = fr[0].shape[:2]
p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', f'{fps}', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
last = None
for i, f in enumerate(fr):
    if i in bad and last is not None: f = last
    p.stdin.write(f.tobytes()); last = f
p.stdin.close(); p.wait()
r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', vin, '-map', '0:v', '-map', '1:a', '-c', 'copy', '-movflags', '+faststart', vout]); os.remove(tmp); print('OK' if r.returncode == 0 else 'ERRO')
