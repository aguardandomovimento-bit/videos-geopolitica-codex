r"""Adesivo frontal (recorte + contorno branco) a partir de um take novo: python adesivo2.py <pessoa> <take.mp4> [segundo]  -> banco_novo\_adesivos2\<pessoa>.png"""
import sys, io, subprocess, os
from PIL import Image, ImageFilter
from rembg import remove
p, take = sys.argv[1], sys.argv[2]; t = sys.argv[3] if len(sys.argv) > 3 else '1'
f = os.path.join(os.environ.get('TEMP', '.'), f'ad2_{p}.jpg'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', t, '-i', take, '-frames:v', '1', f], check=True)
im = Image.open(io.BytesIO(remove(open(f, 'rb').read()))).convert('RGBA'); im = im.crop(im.getbbox())
big = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); big.paste(im, (30, 30), im)
al = big.split()[3].filter(ImageFilter.MaxFilter(21)); wh = Image.new('RGBA', big.size, (255, 255, 255, 255)); wh.putalpha(al)
out = Image.alpha_composite(wh, big); out = out.crop((0, 0, out.width, int(out.height * 0.84))); os.makedirs('banco_novo/_adesivos2', exist_ok=True); out.save(f'banco_novo/_adesivos2/{p}.png'); print(out.size)
