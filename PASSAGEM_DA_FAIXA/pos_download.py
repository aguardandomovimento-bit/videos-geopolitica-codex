r"""(usuario 22/11) POS-DOWNLOAD DO BANCO, SO QUANDO FOR BAIXAR (modelo POR DEMANDA). Roda DEPOIS de baixar do Instagram para uma pasta:
  1) conferencia por ROSTO: take de outra pessoa -> _lixo
  2) peneira SO dessa pasta (max 3 takes por video-fonte, duplicata, borrado...) -> _lixo
  3) TROCA 1x1: para cada take novo do Instagram que ficou, 1 take ruim do YouTube/antigo (ant_) sai para _lixo (os mais borrados / fonte repetida primeiro)
uso (venv-whisper): python ferramentas\pos_download.py <pasta> <n_novos_do_instagram>      NADA e apagado: tudo vai para _lixo\banco_limpeza_<data>\ com manifesto."""
import os, sys, glob, re, shutil, csv, time, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
pasta = sys.argv[1]; n_novos = int(sys.argv[2]) if len(sys.argv) > 2 else 0
PY = sys.executable; D = time.strftime('%Y-%m-%d'); LX = os.path.join('_lixo', f'banco_limpeza_{D}'); os.makedirs(LX, exist_ok=True)
print('1) rosto...', flush=True)
subprocess.run([PY, 'extrair/_trabalho/limpa_rosto.py', pasta], env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
print('2) peneira da pasta (max 3 por fonte)...', flush=True)
subprocess.run([PY, 'ferramentas/peneira_banco.py', pasta], env={**os.environ, 'PENEIRA_MAXF': '3', 'PENEIRA_TAG': '_pos_' + pasta, 'PYTHONIOENCODING': 'utf-8'})
csvp = f'extrair/_trabalho/peneira/PENEIRA_{D}_pos_{pasta}.csv'
if os.path.exists(csvp): subprocess.run([PY, 'ferramentas/aplica_peneira.py', csvp], env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
print(f'3) troca 1x1 ({n_novos} novos do Instagram)...', flush=True)
if n_novos > 0:
    import cv2, numpy as np
    ig = set(open('banco_novo/_ig_ids.txt', encoding='utf-8').read().split()) if os.path.exists('banco_novo/_ig_ids.txt') else set()
    def fonte(f): b = os.path.splitext(os.path.basename(f))[0]; m = re.match(r'^(.+?)_t?\d+$', b); return m.group(1) if m else b
    def e_ig(f): return any(x in os.path.basename(f) for x in ig) if ig else False
    fs = [f for f in glob.glob(f'banco_novo/{pasta}/*.mp4') if '_zi' not in os.path.basename(f)]
    velhos = [f for f in fs if not e_ig(f)]; cont = {}
    for f in velhos: cont[fonte(f)] = cont.get(fonte(f), 0) + 1
    def nitidez(f):
        try:
            c = cv2.VideoCapture(f); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT) or 1); c.set(cv2.CAP_PROP_POS_FRAMES, n // 2); ok, im = c.read(); c.release()
            return float(cv2.Laplacian(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()) if ok else 0.0
        except Exception: return 0.0
    rank = sorted(velhos, key=lambda f: (0 if cont[fonte(f)] > 3 else 1, nitidez(f)))   # fonte repetida e mais borrado primeiro
    dst_d = os.path.join(LX, 'TROCA_1x1', pasta); os.makedirs(dst_d, exist_ok=True); man = open(os.path.join(LX, f'manifesto_troca1x1_{D}.csv'), 'a', newline='', encoding='utf-8'); w = csv.writer(man, delimiter=';'); mov = 0
    _min = int(os.environ.get('MIN_FICAM', '0')); _atual = len(fs)
    for f in rank[:n_novos]:
        if _atual <= _min: break   # (22/11) nunca deixar a pasta menor que antes do download
        _atual -= 1
        dst = os.path.join(dst_d, os.path.basename(f)); shutil.move(f, dst); w.writerow([f, dst, 'troca1x1']); mov += 1
    print(f'troca 1x1: {mov} take(s) velho(s)/YouTube ruim(ns) -> _lixo (ficam {len([f for f in glob.glob(f"banco_novo/{pasta}/*.mp4") if "_zi" not in f])} takes)', flush=True)
print('FIM pos_download', pasta, flush=True)
