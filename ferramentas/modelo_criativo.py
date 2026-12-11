r"""MODELO CRIATIVO (usuario 16/11): 'sempre que selecionar o audio de extracao, usa o VIDEO de onde ele saiu como modelo criativo' (o Code trabalha melhor COPIANDO).
Acha o video-fonte do audio (modelos\audios_novos\realN.mp4, ou _lixo\*\realN.mp4) e gera, sem gastar tokens:
  - extrair\_trabalho\modelo_criativo_realN.jpg : FOLHA (1 quadro/s, com o tempo) -> o Code olha UMA imagem e copia ideias (o que aparece em cada fala, ganchos, mapas, textos, efeitos)
  - extrair\_trabalho\modelo_criativo_realN.txt : RITMO (cortes, duracao media do take, cortes nos 10 s iniciais) + transcricao com tempo a cada ~5 s
uso (venv-whisper): python ferramentas\modelo_criativo.py realN [realM ...]"""
import os, sys, glob, json, subprocess
import numpy as np
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
for nome in sys.argv[1:]:
    if nome.lower().endswith('.mp4') and os.path.exists(nome): src = nome; nome = os.path.splitext(os.path.basename(nome))[0]   # aceita caminho de video de REFERENCIA (links do usuario)
    else: src = next((f for f in [f'modelos/audios_novos/{nome}.mp4'] + glob.glob(f'_lixo/*/{nome}.mp4') if os.path.exists(f)), None)
    if not src: print(nome, 'SEM VIDEO-FONTE (so o audio)'); continue
    D = dur(src); w, h = 108, 192
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps=10,scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8)[: len(raw) // (w * h * 3) * w * h * 3].reshape(-1, h, w, 3)
    g = fr.astype(np.float32).mean(axis=3); dif = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2)); cortes = [(i + 1) / 10 for i, v in enumerate(dif) if v > 22]
    cc = []
    for c in cortes:
        if not cc or c - cc[-1] >= 0.4: cc.append(c)
    tk = np.diff([0] + cc + [D]) if cc else np.array([D])
    secs = list(range(0, int(D))); cols = 10; rows = (len(secs) + cols - 1) // cols
    sh = Image.new('RGB', (cols * w, rows * (h + 14)), 'white'); d = ImageDraw.Draw(sh)
    for k, s in enumerate(secs):
        i = min(len(fr) - 1, s * 10 + 5); x, y = (k % cols) * w, (k // cols) * (h + 14)
        sh.paste(Image.fromarray(fr[i]), (x, y + 14)); d.text((x + 3, y + 1), f'{s}s', fill='black')
    out = f'extrair/_trabalho/modelo_criativo_{nome}.jpg'; sh.save(out, quality=82)
    tx = ''
    for jf in (f'extrair/_audio/{nome}_orig.json', f'extrair/_audio/{nome}.json'):
        if os.path.exists(jf):
            ws = json.load(open(jf, encoding='utf-8'))['words']; blocos = {}
            for wd in ws: blocos.setdefault(int(wd['s'] // 5) * 5, []).append(wd['w'])
            tx = '\n'.join(f'{k:>3}s {" ".join(v)}' for k, v in sorted(blocos.items())); break
    rel = (f'{nome} fonte={src} dur={D:.1f}s | cortes={len(cc)} | take medio={tk.mean():.2f}s (min {tk.min():.2f}, max {tk.max():.2f}) | '
           f'cortes nos 10 s iniciais={sum(1 for c in cc if c < 10)} | folha={out}\n' + tx)
    open(f'extrair/_trabalho/modelo_criativo_{nome}.txt', 'w', encoding='utf-8').write(rel); print(rel.split(chr(10))[0])
