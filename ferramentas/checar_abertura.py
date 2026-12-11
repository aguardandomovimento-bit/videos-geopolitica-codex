r"""CHECAGEM DE ENQUADRAMENTO DA ABERTURA (07/11, ideia aprovada pelo usuario: TODO Code deve fazer em TODO video antes de entregar).
Uso (venv-whisper): python ferramentas\checar_abertura.py <video.mp4> [...]
1) Detecta o rosto (YuNet, so detecta, nunca identifica) na METADE DE CIMA da abertura em 3 instantes (0,3 / 0,9 / 1,4 s) e imprime y_topo..y_base (limite 960). Rosto inteiro = y_base < ~900 e y_topo > ~100.
2) Salva 1 quadro (0,9 s) em extrair\_trabalho\abertura_<nome>.png para olhar UMA vez (1 print por video, nunca mais)."""
import cv2, sys, os, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
det = cv2.FaceDetectorYN.create(os.path.join(R, 'ferramentas', 'ia', 'yunet.onnx'), '', (1080, 960), 0.6, 0.3, 50)
for f in sys.argv[1:]:
    cap = cv2.VideoCapture(f); out = []; bad = False
    for t in (0.3, 0.9, 1.4):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, im = cap.read()
        if not ok: out.append('x'); continue
        top = cv2.resize(im, (1080, 1920))[:960]; det.setInputSize((1080, 960)); _, fs = det.detect(top)
        if fs is None: out.append('SEM_ROSTO'); bad = True; continue
        x, y, fw, fh = max(fs, key=lambda r: r[2] * r[3])[:4]
        if y + fh > 900 or y < 60: bad = True
        out.append(f'{int(y)}..{int(y + fh)}')
    n = os.path.splitext(os.path.basename(f))[0]
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '0.9', '-i', f, '-frames:v', '1', '-vf', 'scale=270:480', os.path.join(R, 'extrair', '_trabalho', f'abertura_{n}.png')])
    print(n, out, 'REFAZER (rosto cortado ou ausente)' if bad else 'OK')
