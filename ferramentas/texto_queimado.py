r"""Detecta legenda/texto QUEIMADO de terceiros dentro de takes (regra 09/11: nunca texto de terceiros no take).
Uso: ferramentas\.venv-whisper\Scripts\python.exe ferramentas\texto_queimado.py lula dilma ...   (preenche o cache)
Cache: extrair\_trabalho\texto_queimado.json  {caminho: true=TEM TEXTO}. montar_sync.py (TEXTO_LIMPO=1) so usa takes sem texto."""
import os, sys, json, glob, subprocess
import numpy as np
CACHE = os.path.join('extrair', '_trabalho', 'texto_queimado.json')
def carrega():
    return json.load(open(CACHE, encoding='utf-8')) if os.path.exists(CACHE) else {}
def tem_texto(f, ocr, H=24, CF=0.6, LN=4):
    try: d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], stderr=subprocess.DEVNULL))
    except Exception: return False
    for r in (0.15, 0.35, 0.55, 0.8):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(d * r), '-i', f, '-vf', 'scale=540:960', '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'bmp', '-'], capture_output=True).stdout
        if not b: continue
        import cv2
        img = cv2.imdecode(np.frombuffer(b, np.uint8), 1)
        res, _ = ocr(img)
        for box, txt, conf in (res or []):
            h = max(p[1] for p in box) - min(p[1] for p in box)
            if float(conf) >= CF and len(txt.strip()) >= LN and h >= H: return True
    return False
if __name__ == '__main__' and '--rigoroso' in sys.argv:
    from rapidocr_onnxruntime import RapidOCR
    ocr = RapidOCR(); C = carrega(); n = 0
    for k in [k for k, v in C.items() if not v]:
        if tem_texto(k, ocr, 14, 0.45, 3): C[k] = True; n += 1
    json.dump(C, open(CACHE, 'w', encoding='utf-8')); print('FIM rigoroso', n, 'novos com texto; limpos:', sum(1 for v in C.values() if not v), flush=True); sys.exit()
if __name__ == '__main__':
    from rapidocr_onnxruntime import RapidOCR
    ocr = RapidOCR(); C = carrega(); n = 0
    for p in sys.argv[1:]:
        for f in glob.glob(os.path.join('banco_novo', p, '*.mp4')) + [x for x in glob.glob(os.path.join('banco', p, '*.mp4')) if '_fx' not in x]:
            k = f.replace(chr(92), '/')
            if k in C: continue
            C[k] = tem_texto(f, ocr); n += 1
            if n % 25 == 0: json.dump(C, open(CACHE, 'w', encoding='utf-8')); print(n, flush=True)
    json.dump(C, open(CACHE, 'w', encoding='utf-8')); print('FIM', n, sum(1 for v in C.values() if v), 'com texto', flush=True)

# 2a passada (mais rigorosa) sobre os que passaram: python texto_queimado.py --rigoroso
