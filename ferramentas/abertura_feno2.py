r"""Abertura v2 estilo @fenofuturo1: fundo = quadro do proprio take desfocado+escurecido+tingido; personagem recortado (rembg) como ADESIVO com contorno branco, balanco leve, entrando em zoom; palavra gigante amarela. PRIMEIRO QUADRO JA COMPLETO E NITIDO (vira a CAPA do TikTok).
uso: python ferramentas\abertura_feno2.py <nome> <pasta_pessoa> "P1" "P2" "P3" [indice_take]  -> animacoes\out_<nome>_ab.mp4 (1080x1920, 30 fps, 2,25 s, sem audio)"""
import os, sys, csv, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
sys.path.insert(0, 'ferramentas')
from recorte import THREADS
from PIL import Image, ImageFilter
nome, pessoa, words = sys.argv[1], sys.argv[2], sys.argv[3:6]; idx = int(sys.argv[6]) if len(sys.argv) > 6 else 0
W = os.path.join('extrair', '_trabalho', 'abertura_' + nome); os.makedirs(W, exist_ok=True)
rows = [x for x in csv.DictReader(open('banco/banco.csv', encoding='utf8')) if x['pasta'] == pessoa and x['categoria'] != 'tolerante' and x['rosto_tam']]
rows.sort(key=lambda x: -float(x['rosto_tam']))
cand = [x for x in rows if 0.25 <= float(x['rosto_tam']) <= 0.55] or rows
take = cand[idx % len(cand)]['take']
src = next((os.path.join(d, f) for d, _, fs in os.walk(os.path.join('banco', pessoa)) for f in fs if f == take + '.mp4'), None)
frame, cut, stick = os.path.join(W, 'f.jpg'), os.path.join(W, 'cut.png'), os.path.join(W, 'sticker.png')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '0.8', '-i', src, '-frames:v', '1', frame], check=True)
from rembg import remove
open(cut, 'wb').write(remove(open(frame, 'rb').read()))
im = Image.open(cut).convert('RGBA'); a = im.split()[3]
pad = 40; big = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); big.paste(im, (pad, pad), im)
al = big.split()[3].filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(2))
white = Image.new('RGBA', big.size, (255, 255, 255, 255)); white.putalpha(al)
out = Image.alpha_composite(white, big); out.save(stick)
tint = ['0x8a0f0f', '0x0b2a5c', '0x1a1a1a']; FONT = 'C\\:/Windows/Fonts/ariblk.ttf'; segs = []
for i, w in enumerate(words):
    tf = os.path.join(W, f't{i}.txt'); open(tf, 'w', encoding='utf8').write(w.upper())
    o = os.path.join(W, f's{i}.mp4'); d = 0.75; lado = -1 if i % 2 == 0 else 1
    slide = '0' if i == 0 else f'(1-min(t/0.2,1))*{lado}*900'
    tfp = os.path.abspath(tf).replace('\\', '/').replace(':', '\\:')
    fc = (f"[0:v]scale=w='1180*(1+0.08*t/{d})':h=-2:eval=frame,crop=1080:1920,boxblur=28:2,eq=brightness=-0.22:saturation=1.25,drawbox=c={tint[i % 3]}@0.42:t=fill[bg];"
          f"[1:v]format=rgba,scale=w='960*(1+0.10*t/{d})':h=-1:eval=frame,rotate=a='0.05*sin(t*11)':ow=rotw(0.1):oh=roth(0.1):c=none[p];"
          f"[bg][p]overlay=x='(W-w)/2+{slide}':y='H-h+90*(t/{d})':eval=frame:format=auto,"
          f"drawtext=fontfile='{FONT}':textfile='{tfp}':fontsize=210:fontcolor=0xFFE600:borderw=14:bordercolor=black:x=(w-text_w)/2:y=250+25*sin(t*13),format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', THREADS, '-loop', '1', '-t', str(d), '-i', frame, '-loop', '1', '-t', str(d), '-i', stick,
                    '-filter_complex', fc, '-t', str(d), '-r', '30', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-an', o], check=True)
    segs.append(o)
lst = os.path.join(W, 'lista.txt'); open(lst, 'w').write(''.join(f"file '{os.path.abspath(s).replace(chr(92), '/')}'\n" for s in segs))
fin = os.path.join('animacoes', f'out_{nome}_ab.mp4')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', fin], check=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', fin, '-vf', 'select=eq(n\\,0)', '-frames:v', '1', os.path.join(W, 'capa_frame0.jpg')], check=True)
print('OK', fin, take)
