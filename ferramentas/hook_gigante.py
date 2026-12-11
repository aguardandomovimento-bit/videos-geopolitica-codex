r"""(ZEFIRO 11/11) HOOK GIGANTE (referencia aprovada: intro Putin do real42 e Trump do real138): recorta (rembg) uma foto da pessoa e poe GRANDE sobre b-roll de cidade nos primeiros s, entrada 62%->100% em 0,4 s com tremida.
Aplica SO nos primeiros segundos de um video ja pronto (resto intacto; legenda recolada).
uso (venv-whisper): python ferramentas\hook_gigante.py realN <pessoa> <video_in> <video_out> [dur=3.0]"""
import os, sys, re, glob, random, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
nome, pessoa, vin, vout = sys.argv[1:5]; D = float(sys.argv[5]) if len(sys.argv) > 5 else 3.0
rng = random.Random(int(re.sub(r'\D', '', nome) or 1) + 3)
W = os.path.join('extrair', '_trabalho', f'hook_{nome}'); os.makedirs(W, exist_ok=True)
from rembg import remove, new_session
from PIL import Image
UF = 'banco_novo/_cutouts_usados.txt'; usd = set(open(UF, encoding='utf-8').read().split('\n')) if os.path.exists(UF) else set()
raws = sorted(glob.glob(f'banco_novo/_fotos/{pessoa}/_raw/*.jpg')); nu = [f for f in raws if f.replace(chr(92), '/') not in usd]; ju = [f for f in raws if f not in nu]; rng.shuffle(nu); rng.shuffle(ju); fs = nu + ju
if os.environ.get('FOTO'): fs = [os.path.join('banco_novo', '_fotos', pessoa, '_raw', os.environ['FOTO'] + '.jpg')]  # foto escolhida a dedo (curadoria por miniaturas)
cut = None; sess = new_session('u2netp')
for f in fs[:60]:
    try: im = Image.open(f).convert('RGB')
    except Exception: continue
    if min(im.size) < 600: continue
    try:   # (Opus 14/11) foto do hook TEM que ter o rosto da pessoa como maior rosto (real246: hook do Moraes saiu um DOCUMENTO)
        sys.path.insert(0, 'ferramentas'); from rosto_id import score as _sc, LIM as _L; _s = _sc(pessoa, f)
        if _s is not None and _s < _L: continue
    except Exception as _e: print('rosto hook falhou:', _e)
    o = remove(im, session=sess); bb = o.getbbox()
    if not bb or (bb[2] - bb[0]) < im.size[0] * 0.25 or (bb[3] - bb[1]) < im.size[1] * 0.5: continue  # pessoa grande no quadro
    o = o.crop(bb); o = o.resize((max(2, int(o.size[0] * 1250 / o.size[1])), 1250)); o.thumbnail((1000, 1250))
    cut = os.path.abspath(os.path.join(W, 'cut.png')); o.save(cut); open(UF, 'a', encoding='utf-8').write(f.replace(chr(92), '/') + '\n'); print('cutout', os.path.basename(f)); break
if not cut: print('SEM CUTOUT'); sys.exit(1)
bgs = [f for f in glob.glob('broll/cidades/*.mp4')]; bg = rng.choice(bgs)
def sec(t): h, m, s = t.split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
L = open(f'extrair/_trabalho/mapas_{nome}/l.ass', encoding='utf-8-sig').read().split('\n')
keep = [l for l in L if l.startswith('Dialogue: 2') and sec(l.split(',', 3)[1]) < D]
open(os.path.join(W, 'gap.ass'), 'w', encoding='utf-8-sig').write('\n'.join([l for l in L if not l.startswith('Dialogue')] + keep) + '\n')
fc = (f"[1:v]scale=1404:2496:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)/2:0,eq=contrast=1.25:saturation=1.15,setpts=PTS-STARTPTS,format=yuv420p[bg];"
      f"[0:v][bg]overlay=x=0:y=0:enable='lt(t,{D - 0.004})':eof_action=pass[a];"
      f"[2:v]format=rgba,scale=w='trunc(1000*(0.62+0.38*min(t/0.4\\,1))/2)*2':h=-2:eval=frame,setpts=PTS-STARTPTS+0.12/TB[k];"
      f"[a][k]overlay=x='(W-w)/2+6*sin(t*40)*max(0,1-t/0.5)':y='H-h+20':enable='gte(t,0.12)*lt(t,{D - 0.004})':eof_action=pass[b];[b]ass=gap.ass,format=yuv420p[vf]")
r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.abspath(vin), '-ss', f'{rng.uniform(0.5, 5):.1f}', '-stream_loop', '-1', '-t', f'{D + 0.3}', '-i', os.path.abspath(bg), '-loop', '1', '-t', f'{D + 0.3}', '-i', cut,
                    '-filter_complex', fc, '-map', '[vf]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-c:a', 'copy', '-movflags', '+faststart', os.path.abspath(vout)], cwd=W, capture_output=True, text=True, encoding='utf-8', errors='replace')
print('OK' if r.returncode == 0 else 'ERRO ' + r.stderr[-600:])
