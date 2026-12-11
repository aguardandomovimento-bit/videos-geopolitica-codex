r"""(usuario 17/11) Mantem a janela do celular MoreLogin (titulo AMIGO.SECRETO*) SEMPRE por cima (TOPMOST), para o Edge/acesso remoto/terminal nao cobrirem a regiao que o script le e clica. Roda em 2o plano durante a postagem."""
import ctypes, time, sys
u = ctypes.windll.user32; CB = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
def achar():
    r = []
    def f(h, l):
        n = u.GetWindowTextLengthW(h)
        if n and u.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(n + 1); u.GetWindowTextW(h, b, n + 1)
            if b.value.startswith('AMIGO.SECRE'): r.append(h)
        return True
    u.EnumWindows(CB(f), 0); return r
POS = set()
fim = time.time() + float(sys.argv[1]) if len(sys.argv) > 1 else time.time() + 6 * 3600
while time.time() < fim:
    for h in achar():
        if h not in POS:   # (usuario 18/11) janela NOVA (celular recem-ligado, por qualquer processo/Matuto): move 1x p/ x=20,y=40 (canto ESQUERDO, TeamViewer); depois nao briga com o usuario
            class _R(ctypes.Structure): _fields_ = [('l', ctypes.c_long), ('t', ctypes.c_long), ('r', ctypes.c_long), ('b', ctypes.c_long)]
            q = _R(); u.GetWindowRect(ctypes.c_void_p(h), ctypes.byref(q))
            if q.r - q.l > 200:
                if (q.l, q.t) != (20, 40): u.MoveWindow(ctypes.c_void_p(h), 20, 40, q.r - q.l, q.b - q.t, True)
                POS.add(h)
        u.SetWindowPos(ctypes.c_void_p(h), ctypes.c_void_p(-1), 0, 0, 0, 0, 0x43)   # HWND_TOPMOST, NOMOVE|NOSIZE|SHOWWINDOW
    time.sleep(2)
