import os, sys, glob, subprocess
import numpy as np
from PIL import Image

folder = os.path.expanduser(sys.argv[1])
clips = sorted(glob.glob(os.path.join(folder, '*.mp4')))
kept, removed = 0, 0
for p in clips:
    try:
        raw = subprocess.check_output(
            ['ffmpeg', '-v', 'error', '-i', p, '-vf', 'fps=1,scale=160:90', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
            timeout=15
        )
        sz = 160 * 90 * 3
        n = len(raw) // sz
        if n < 2:
            os.remove(p); removed += 1; continue
        frames = [np.frombuffer(raw[i*sz:(i+1)*sz], dtype=np.uint8).astype(np.float32) for i in range(min(n, 5))]
        mean_luma = float(np.mean([f.mean() for f in frames]))
        motion = float(np.mean([np.abs(frames[i+1] - frames[i]).mean() for i in range(len(frames)-1)]))
        std_c = float(np.mean([f.std() for f in frames]))
        # Descarta tela preta/branca, imagem estatica ou take sem contraste
        if mean_luma < 18 or mean_luma > 240 or std_c < 18 or motion < 2.2:
            os.remove(p); removed += 1
        else:
            kept += 1
    except Exception:
        if os.path.exists(p): os.remove(p)
        removed += 1
print(f'FILTRA_TAKES OK kept={kept} removed={removed}')
