r"""(27/11) FACEBOOK APP DESKTOP (Windows): traz a janela p/ frente e le por OCR (coordenadas de TELA). Sem prints ao usuario.
Uso: python ferramentas\fb_desk.py janelas | ocr | clica X Y [espera] | acha "Texto" [clica]
NUNCA digitar senha; trocar conta so por clique em perfil ja salvo."""
import sys, time, ctypes, ctypes.wintypes as W
import numpy as np
from PIL import ImageGrab
u = ctypes.windll.user32
try: ctypes.windll.shcore.SetProcessDpiAwareness(2)   # coordenadas reais de tela (sem isso clique e print ficam em escalas diferentes)
except Exception: pass
def janelas():
    out = []
    CB = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def cb(h, _):
        n = u.GetWindowTextLengthW(h)
        if n and u.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(n + 1); u.GetWindowTextW(h, b, n + 1); out.append((h, b.value))
        return True
    u.EnumWindows(CB(cb), 0); return out
def fb():
    import os; alvo = os.environ.get('FB_JANELA', '').lower()   # (27/11) usuario deixa uma ABA/janela pre-liberada: fixar pelo titulo
    js = [(h, t) for h, t in janelas() if (alvo in t.lower() if alvo else ('facebook' in t.lower() and 'chrome' not in t.lower()))]
    if not js: sys.exit('janela do app Facebook nao encontrada')
    h = js[0][0]
    if u.IsIconic(h): u.ShowWindow(h, 9)   # (27/11) so restaura se MINIMIZADA: SW_RESTORE tirava a janela da TELA CHEIA e o clique caiu no MoreLogin
    u.SetForegroundWindow(h); time.sleep(1)
    r = W.RECT(); u.GetWindowRect(h, ctypes.byref(r)); return (r.left, r.top, r.right, r.bottom)
_O = [None]
def ocr(box):
    if _O[0] is None:
        from rapidocr_onnxruntime import RapidOCR
        _O[0] = RapidOCR()
    r, _ = _O[0](np.asarray(ImageGrab.grab(bbox=box, all_screens=True).convert('RGB')))
    return [(t, int(b[0][0]) + box[0], int(b[0][1]) + box[1]) for b, t, s in (r or [])]
def clicar(x, y):
    u.SetCursorPos(int(x), int(y)); time.sleep(0.2); u.mouse_event(2, 0, 0, 0, 0); time.sleep(0.08); u.mouse_event(4, 0, 0, 0, 0)
a = sys.argv[1:] or ['ocr']
if a[0] == 'janelas':
    for h, t in janelas(): print(t.encode('ascii', 'replace').decode())
    sys.exit()
box = fb()
if a[0] == 'clica': clicar(int(a[1]), int(a[2])); time.sleep(float(a[3]) if len(a) > 3 else 3)
elif a[0] == 'acha':
    p = [(x, y) for t, x, y in ocr(box) if a[1].lower() in t.lower()]; print('ACHOU', a[1], p[:3])
    if p and len(a) > 2 and a[2] == 'clica': clicar(p[0][0] + 8, p[0][1] + 6); time.sleep(4)
print('JANELA', box)
for t, x, y in ocr(box): print('%5d %5d  %s' % (x, y, t.encode('ascii', 'replace').decode()))
