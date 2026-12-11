import sys as _s, os as _o
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
try:
    import celular_ligado as _cl; _cl.marca()   # (23/11) marca a conferencia de tela p/ o hook Stop
except Exception: pass
r"""PROVA POR PRINT (usuario 21/11): confirmar post e desligamento por print, nao so por log. Uso: python ferramentas\prova_print.py <tag>   (ex.: post_real424, desligado)
Salva extrair\_trabalho\provas\<data_hora>_<tag>.png (tela inteira) para o Frente OLHAR (nunca enviar ao usuario)."""
import sys, os, time
from PIL import ImageGrab
d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'extrair', '_trabalho', 'provas'); os.makedirs(d, exist_ok=True)
f = os.path.join(d, time.strftime('%Y%m%d_%H%M%S') + '_' + (sys.argv[1] if len(sys.argv) > 1 else 'tela') + '.png')
im = ImageGrab.grab(all_screens=True); im.resize((im.size[0] // 2, im.size[1] // 2)).save(f); print(f)
