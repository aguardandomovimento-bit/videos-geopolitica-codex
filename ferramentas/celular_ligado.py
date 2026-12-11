"""(23/11 usuario) util: celular virtual ligado? (janela 'AMIGO.SECRET*' visivel) e marca de ultima conferencia de TELA do Frente."""
import ctypes, os, time
R = r'C:\Users\namor\videos-geopolitica'; MARCA = os.path.join(R, 'extrair', '_trabalho', 'ULTIMA_CONFERENCIA.txt')
def ligado():
    u = ctypes.windll.user32; achou = []
    CB = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def f(h, l):
        n = u.GetWindowTextLengthW(h)
        if n and u.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(n + 1); u.GetWindowTextW(h, b, n + 1)
            if 'AMIGO.SECRET' in b.value.upper(): achou.append(b.value)
        return True
    u.EnumWindows(CB(f), 0)
    if not achou: return False
    # (24/11) janela 'AMIGO.SECRET*' tambem existe com tudo desligado (titulo da janela do MoreLogin): confirmar pela API (status 4 = ligado)
    try:
        import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import celular
        return any(celular.status(v) == 4 for v in celular.PERFIS.values())
    except Exception: return True
def idade_conferencia():
    try: return time.time() - float(open(MARCA).read().strip())
    except Exception: return 1e9
def marca():
    try: open(MARCA, 'w').write(str(time.time()))
    except Exception: pass
