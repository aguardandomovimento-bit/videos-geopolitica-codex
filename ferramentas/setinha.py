r"""SETINHA MOVEL (usuario 15/11 noite; 16/11: 'setinha estatica nao serve de nada'): seta amarela que da ESTOCADAS na direcao que aponta
(vai rapido 0,18 s, volta 0,32 s, repete), por cima do video. SETA_DIR = direita (padrao, botao seguir) | esquerda | cima | baixo.
uso: python ferramentas\setinha.py in.mp4 out.mp4 [t_ini=0.8]   Env: SX, SY (padrao 760,930), SETA_ESCALA, SETA_DIR, SETA_AMP (px, padrao 90)."""
import sys, os, subprocess
from PIL import Image, ImageDraw
ent, saida = sys.argv[1], sys.argv[2]; t0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.8
SX, SY = int(os.environ.get('SX', 760)), int(os.environ.get('SY', 930)); esc = float(os.environ.get('SETA_ESCALA', 1.0))
DIR = os.environ.get('SETA_DIR', 'direita'); A = int(os.environ.get('SETA_AMP', 90))
w, h = int(240 * esc), int(170 * esc); im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
pts = [(10, h * 0.32), (w * 0.55, h * 0.32), (w * 0.55, 10), (w, h / 2 + 10), (w * 0.55, h), (w * 0.55, h * 0.68 + 10), (10, h * 0.68 + 10)]
import random as _rd, zlib as _z
_r = _rd.Random(_z.crc32(os.path.basename(saida).encode()))   # (usuario 17/11) VARIAR as setinhas: cor e movimento sorteados por video (nunca a mesma amarela parada)
COR = {'amarela': (255, 214, 0), 'vermelha': (255, 40, 60), 'verde': (40, 230, 90), 'ciano': (0, 220, 255), 'rosa': (255, 60, 200), 'laranja': (255, 130, 0), 'branca': (255, 255, 255), 'roxa': (170, 80, 255)}
_cn = os.environ.get('SETA_COR') or _r.choice(list(COR)); MOV = os.environ.get('SETA_MOV') or _r.choice(['estocada', 'pulso', 'quique'])
d.polygon([(x + 6, y + 8) for x, y in pts], fill=(0, 0, 0, 140)); d.polygon(pts, fill=COR[_cn] + (255,), outline=(0, 0, 0, 255)); d.line(pts + [pts[0]], fill=(0, 0, 0, 255), width=9, joint='curve')
im = {'direita': im, 'esquerda': im.transpose(Image.FLIP_LEFT_RIGHT), 'cima': im.rotate(90, expand=True), 'baixo': im.rotate(-90, expand=True)}[DIR]
png = os.path.splitext(saida)[0] + '_seta.png'; im.save(png)
_off = {'estocada': f"{A}*if(lt(mod(t,0.5),0.18),mod(t,0.5)/0.18,(0.5-mod(t,0.5))/0.32)",   # estocada: rapido p/ frente, volta mais devagar
        'pulso': f"{A}*0.5*(1+sin(t*14))",   # vai e vem suave e rapido
        'quique': f"{A}*abs(sin(t*7))"}   # quica
off = _off[MOV]
sx, sy = {'direita': (f'{SX}+{off}', f'{SY}'), 'esquerda': (f'{SX}-{off}', f'{SY}'), 'cima': (f'{SX}', f'{SY}-{off}'), 'baixo': (f'{SX}', f'{SY}+{off}')}[DIR]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', ent, '-i', png, '-filter_complex', f"[0:v][1:v]overlay=x='{sx}':y='{sy}':eval=frame:enable='gte(t,{t0})'[v]", '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'copy', saida], check=True)
os.remove(png); print('OK', saida, DIR, _cn, MOV)
