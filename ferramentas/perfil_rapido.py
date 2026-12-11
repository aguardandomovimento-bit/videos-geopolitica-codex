r"""Automacao rapida (09/12) para perfis/paginas no MoreLogin (TikTok Studio, TikTok Lite, Instagram, Facebook, YouTube).
Usa SetThreadDesktop(Default) + clique fisico DPI-aware + rapidocr local (zero ADB, zero CDP, zero read_file de print).
Uso CLI:
  python ferramentas\perfil_rapido.py ocr [parte_janela]
  python ferramentas\perfil_rapido.py <ligar|desligar|status> <nome_ou_id>
  python ferramentas\perfil_rapido.py home
  python ferramentas\perfil_rapido.py abrir <tiktok_studio|tiktok_lite|youtube|instagram|facebook|business|arquivos|chrome>
  python ferramentas\perfil_rapido.py upload <arq1> [arq2 ...]
  python ferramentas\perfil_rapido.py fb-troca "<Nome da Pagina>"
  python ferramentas\perfil_rapido.py fb-foto <perfil|capa> [idx_galeria=0]
  python ferramentas\perfil_rapido.py fb-bio "<texto>"
  python ferramentas\perfil_rapido.py ig-foto [idx_galeria=0]
  python ferramentas\perfil_rapido.py ig-bio "<texto>"
  python ferramentas\perfil_rapido.py ttk-foto [idx_galeria=0]
  python ferramentas\perfil_rapido.py ttk-bio "<texto>"
  python ferramentas\perfil_rapido.py ttk-lite-foto [idx_galeria=0]
  python ferramentas\perfil_rapido.py yt-foto [idx_galeria=0]
  python ferramentas\perfil_rapido.py batch "cmd1:arg1;cmd2:arg1,arg2"
"""
import ctypes, ctypes.wintypes as w, sys, time, subprocess, os
import numpy as np
from PIL import ImageGrab
from rapidocr_onnxruntime import RapidOCR

u = ctypes.windll.user32
u.SetThreadDesktop(u.OpenInputDesktop(0, False, 0x01FF))
ctypes.windll.shcore.SetProcessDpiAwareness(2)
_OCR = None


def _ocr():
    global _OCR
    if _OCR is None:
        _OCR = RapidOCR()
    return _OCR


def win_cel(parte='AMIGO.SECRE'):
    found = []
    @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def cb(h, l):
        if u.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(256)
            u.GetWindowTextW(h, b, 256)
            if parte.upper() in b.value.upper():
                found.append(h)
        return True
    u.EnumWindows(cb, 0)
    if not found:
        raise RuntimeError(f'Janela {parte} nao encontrada')
    h = found[0]
    u.ShowWindow(h, 9)
    u.keybd_event(0x12, 0, 0, 0); u.SetForegroundWindow(h); u.keybd_event(0x12, 0, 2, 0)
    time.sleep(0.15)
    r = w.RECT()
    u.GetWindowRect(h, ctypes.byref(r))
    return h, r


def clk(h, r, x, y, wt=1.0, absolute=False):
    u.SetForegroundWindow(h); time.sleep(0.06)
    u.SetCursorPos(x if absolute else r.left + x, y if absolute else r.top + y)
    time.sleep(0.03)
    u.mouse_event(2, 0, 0, 0, 0); time.sleep(0.03); u.mouse_event(4, 0, 0, 0, 0)
    if wt > 0:
        time.sleep(wt)


def scroll(h, r, x, y1, y2, wt=0.8):
    u.SetForegroundWindow(h); time.sleep(0.06)
    u.SetCursorPos(r.left + x, r.top + y1)
    u.mouse_event(2, 0, 0, 0, 0)
    steps = max(4, abs(y2 - y1) // 50)
    for i in range(1, steps + 1):
        u.SetCursorPos(r.left + x, r.top + int(y1 + (y2 - y1) * i / steps))
        time.sleep(0.025)
    u.mouse_event(4, 0, 0, 0, 0)
    if wt > 0:
        time.sleep(wt)


def paste(h, txt):
    subprocess.run(
        ['powershell', '-NoProfile', '-Command', "Set-Clipboard -Value '%s'" % txt.replace("'", "''")],
        check=True
    )
    u.SetForegroundWindow(h); time.sleep(0.08)
    u.keybd_event(0x11, 0, 0, 0); u.keybd_event(0x56, 0, 0, 0); time.sleep(0.04)
    u.keybd_event(0x56, 0, 2, 0); u.keybd_event(0x11, 0, 2, 0); time.sleep(0.4)


def ocr_tela(r):
    im = ImageGrab.grab(bbox=(r.left, r.top, r.left + 405, r.bottom), all_screens=True)
    res, _ = _ocr()(np.asarray(im))
    return res or []


def find_txt(r, alvo):
    al = alvo.lower()
    for box, txt, _ in ocr_tela(r):
        if al in txt.lower():
            return int(sum(p[0] for p in box) / 4), int(sum(p[1] for p in box) / 4)
    return None


def subir_arquivos(arquivos):
    h, r = win_cel()
    def _ocr_full():
        im = ImageGrab.grab(all_screens=True)
        res, _ = _ocr()(np.asarray(im))
        return res or []
    def _find_full(alvo, right_edge=False):
        al = alvo.lower()
        for box, txt, _ in _ocr_full():
            if al in txt.lower():
                cy = int(sum(p[1] for p in box) / 4)
                cx = int(box[1][0] - 45) if right_edge else int(sum(p[0] for p in box) / 4)
                return cx, cy
        return None
    clk(h, r, 373, 250, 1.4)
    pt_env = _find_full('Enviar os documentos') or _find_full('Enviar arquivo') or _find_full('Upload')
    if not pt_env:
        clk(h, r, 372, 290, 1.4)
        pt_env = _find_full('Enviar os documentos') or _find_full('Enviar arquivo') or _find_full('Upload')
    if pt_env:
        clk(h, r, pt_env[0], pt_env[1], 1.0, True)
    def _find_dlg():
        res_d = []
        @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
        def _cb(hd, l):
            b = ctypes.create_unicode_buffer(64); u.GetWindowTextW(hd, b, 64)
            if b.value in ('Abrir', 'Open') and u.IsWindowVisible(hd):
                res_d.append(hd)
            return True
        u.EnumWindows(_cb, 0)
        return res_d
    pt_loc = None if _find_dlg() else _find_full('Upload Local', right_edge=True)
    if pt_loc:
        clk(h, r, pt_loc[0], pt_loc[1], 1.5, True)
    dlgs = _find_dlg()
    if not dlgs:
        raise RuntimeError('Dialogo Abrir nao apareceu')
    edits, bot = [], []
    @ctypes.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
    def cc(hc, l):
        c = ctypes.create_unicode_buffer(64); u.GetClassNameW(hc, c, 64)
        t = ctypes.create_unicode_buffer(64); u.GetWindowTextW(hc, t, 64)
        p = ctypes.create_unicode_buffer(64); u.GetClassNameW(u.GetParent(hc), p, 64)
        if c.value == 'Edit' and p.value == 'ComboBox': edits.append(hc)
        if c.value == 'Button' and t.value.replace('&', '') in ('Abrir', 'Open'): bot.append(hc)
        return True
    u.EnumChildWindows(dlgs[0], cc, 0)
    paths = ' '.join(f'"{a}"' for a in arquivos)
    u.SendMessageW(edits[0], 0x000C, 0, ctypes.c_wchar_p(paths)); time.sleep(0.3)
    u.SendMessageW(bot[0], 0x00F5, 0, 0)
    time.sleep(max(4.0, 2.5 * len(arquivos)))
    h2, r2 = win_cel()
    clk(h2, r2, r2.right - 28, r2.top + 32, 0.8, True)


def fb_troca_pagina(nome):
    h, r = win_cel()
    clk(h, r, 22, 148, 1.2)
    clk(h, r, 254, 128, 2.2)
    pt = find_txt(r, nome)
    if not pt:
        raise RuntimeError(f'Pagina "{nome}" nao encontrada no switcher')
    clk(h, r, pt[0], pt[1], 3.5)
    clk(h, r, 305, 148, 2.0)


def fb_foto(tipo='perfil', idx=0):
    h, r = win_cel()
    if tipo == 'perfil':
        pt_add = find_txt(r, 'foto do perfil') or find_txt(r, 'doperfil')
        clk(h, r, pt_add[0] if pt_add else 51, pt_add[1] if pt_add else 262, 1.6)
        pt = find_txt(r, 'Escolher foto do perfil')
        if pt:
            clk(h, r, pt[0], pt[1], 1.6)
        _pick_gallery(h, r, idx, 285)
    else:
        pt_add = find_txt(r, 'dacapa') or find_txt(r, 'foto da capa')
        clk(h, r, pt_add[0] if pt_add else 315, pt_add[1] if pt_add else 225, 1.6)
        pt = find_txt(r, 'Carregar')
        if pt:
            clk(h, r, pt[0], pt[1], 1.6)
        _pick_gallery(h, r, idx, 200)
    pt_feed = find_txt(r, 'Compartilhar sua')
    if pt_feed:
        clk(h, r, 314, pt_feed[1], 0.5)
    else:
        clk(h, r, 314, 780 if tipo == 'capa' else 695, 0.5)
    pt_sv = find_txt(r, 'SALVAR')
    clk(h, r, pt_sv[0] if pt_sv else 294, pt_sv[1] if pt_sv else 108, 4.0)


def fb_bio(texto):
    h, r = win_cel()
    pt_ed = find_txt(r, 'Editar perfil')
    clk(h, r, pt_ed[0] if pt_ed else 225, pt_ed[1] if pt_ed else 360, 1.8)
    pt_bio = find_txt(r, 'Bio') or find_txt(r, 'Apresenta')
    if not pt_bio:
        scroll(h, r, 170, 650, 300, 1.0)
        pt_bio = find_txt(r, 'Bio') or find_txt(r, 'Apresenta')
    if not pt_bio:
        raise RuntimeError('Secao Bio nao encontrada em Editar perfil')
    clk(h, r, 310, pt_bio[1], 1.2)
    clk(h, r, 170, 240, 0.6)
    paste(h, texto)
    pt_sv = find_txt(r, 'Salvar')
    clk(h, r, pt_sv[0] if pt_sv else 305, pt_sv[1] if pt_sv else 108, 2.5)
    clk(h, r, 23, 108, 1.5)


def ocr_dump(parte='AMIGO.SECRE'):
    _, r = win_cel(parte)
    for box, txt, conf in ocr_tela(r):
        cx = int(sum(p[0] for p in box) / 4)
        cy = int(sum(p[1] for p in box) / 4)
        print(f'({cx:3d},{cy:3d}) [{conf:.2f}] {txt}')


def cel_cmd(acao, alvo):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import celular
    pid = celular.PERFIS.get(alvo, alvo)
    if acao == 'ligar':
        print(celular.ligar(pid))
    elif acao == 'desligar':
        print(celular.desligar(pid))
    else:
        print(celular.status(pid))


def _pick_gallery(h, r, idx=0, top_y=285):
    col, row = idx % 3, idx // 3
    clk(h, r, 56 + col * 112, top_y + row * 112, 1.5)


def ig_foto(idx=0):
    h, r = win_cel()
    pt_ed = find_txt(r, 'Editar perfil')
    if pt_ed:
        clk(h, r, pt_ed[0], pt_ed[1], 1.6)
    pt_alt = find_txt(r, 'Alterar foto') or find_txt(r, 'Editar foto')
    clk(h, r, pt_alt[0] if pt_alt else 170, pt_alt[1] if pt_alt else 210, 1.5)
    pt_lib = find_txt(r, 'Escolher da biblioteca') or find_txt(r, 'Nova foto')
    if pt_lib:
        clk(h, r, pt_lib[0], pt_lib[1], 1.5)
    _pick_gallery(h, r, idx, 320)
    pt_av = find_txt(r, 'Avan') or find_txt(r, 'Concluir')
    clk(h, r, pt_av[0] if pt_av else 315, pt_av[1] if pt_av else 108, 2.5)
    pt_ok = find_txt(r, 'Concluir') or find_txt(r, 'Salvar')
    if pt_ok:
        clk(h, r, pt_ok[0], pt_ok[1], 2.5)


def ig_bio(texto):
    h, r = win_cel()
    pt_ed = find_txt(r, 'Editar perfil')
    if pt_ed:
        clk(h, r, pt_ed[0], pt_ed[1], 1.6)
    pt_bio = find_txt(r, 'Bio')
    if not pt_bio:
        raise RuntimeError('Campo Bio nao encontrado no Instagram')
    clk(h, r, pt_bio[0] + 60, pt_bio[1], 1.2)
    paste(h, texto)
    pt_ok = find_txt(r, 'Concluir') or find_txt(r, 'Salvar')
    clk(h, r, pt_ok[0] if pt_ok else 315, pt_ok[1] if pt_ok else 108, 2.0)


def ttk_foto(idx=0):
    h, r = win_cel()
    pt_alt = find_txt(r, 'Alterar foto')
    clk(h, r, pt_alt[0] if pt_alt else 170, pt_alt[1] if pt_alt else 210, 1.5)
    pt_gal = find_txt(r, 'Selecionar da Galeria')
    if pt_gal:
        clk(h, r, pt_gal[0], pt_gal[1], 1.5)
    _pick_gallery(h, r, idx, 280)
    for alvo in ('Avan', 'Proximo'):
        pt = find_txt(r, alvo)
        if pt:
            clk(h, r, pt[0], pt[1], 1.5)
    pt_st = find_txt(r, 'Publicar esta foto no Story')
    if pt_st:
        clk(h, r, 45, pt_st[1], 0.5)
    pt_sv = find_txt(r, 'Salvar')
    clk(h, r, pt_sv[0] if pt_sv else 285, pt_sv[1] if pt_sv else 805, 3.0)


def ttk_bio(texto):
    h, r = win_cel()
    pt_bio = find_txt(r, 'Bio')
    if not pt_bio:
        raise RuntimeError('Campo Bio nao encontrado no TikTok Studio')
    clk(h, r, pt_bio[0] + 60, pt_bio[1], 1.2)
    paste(h, texto)
    pt_sv = find_txt(r, 'Salvar')
    clk(h, r, pt_sv[0] if pt_sv else 315, pt_sv[1] if pt_sv else 108, 2.0)


APPS_HOME = {
    'chrome': (132, 145),
    'tiktok_studio': (130, 242),
    'youtube': (209, 242),
    'instagram': (289, 242),
    'facebook': (52, 338),
    'business': (128, 338),
    'tiktok_lite': (208, 338),
    'arquivos': (210, 750),
}


def _guarda(r, esperado, ctx=''):
    pt = find_txt(r, esperado)
    if not pt:
        os.makedirs(r'extrair\_trabalho\provas', exist_ok=True)
        out = r'extrair\_trabalho\provas\erro_tela.png'
        ImageGrab.grab(bbox=(r.left, r.top, r.left + 405, r.bottom), all_screens=True).save(out)
        raise RuntimeError(f'Tela inesperada ({ctx}): esperava "{esperado}". Print salvo em {out}')
    return pt


def home():
    h, r = win_cel()
    clk(h, r, 175, 825, 1.5)


def abrir(app):
    key = app.lower().strip()
    if key not in APPS_HOME:
        raise ValueError(f'App desconhecido: {app}. Opcoes: {", ".join(APPS_HOME)}')
    home()
    h, r = win_cel()
    x, y = APPS_HOME[key]
    clk(h, r, x, y, 3.2)


def yt_foto(idx=0):
    h, r = win_cel()
    pt_ver = find_txt(r, 'Ver canal') or find_txt(r, 'Vercanal')
    if pt_ver:
        clk(h, r, pt_ver[0], pt_ver[1], 2.5)
    pt_ed = find_txt(r, 'Editar canal') or find_txt(r, 'Editarcanal')
    if pt_ed:
        clk(h, r, pt_ed[0], pt_ed[1], 3.0)
    _guarda(r, 'Editar', 'yt_foto:abrir_editar')
    clk(h, r, 170, 175, 2.0)
    pt_gal = _guarda(r, 'Galeria', 'yt_foto:galeria')
    clk(h, r, pt_gal[0], pt_gal[1], 1.8)
    _pick_gallery(h, r, idx, 593)
    pt_sv = _guarda(r, 'Salvar', 'yt_foto:salvar')
    clk(h, r, pt_sv[0], pt_sv[1], 3.5)


def ttk_lite_foto(idx=0):
    h, r = win_cel()
    clk(h, r, 171, 160, 1.8)
    pt_gal = _guarda(r, 'Galeria', 'ttk_lite_foto:galeria')
    clk(h, r, pt_gal[0], pt_gal[1], 2.0)
    pt_perm = find_txt(r, 'PERMITIR')
    if pt_perm:
        clk(h, r, pt_perm[0], pt_perm[1], 2.0)
    _pick_gallery(h, r, idx, 188)
    pt_sv = _guarda(r, 'Salvar', 'ttk_lite_foto:salvar')
    clk(h, r, pt_sv[0], pt_sv[1], 4.0)


def run_cmd(cmd, args):
    if cmd == 'ocr':
        ocr_dump(args[0] if args else 'AMIGO.SECRE')
    elif cmd in ('ligar', 'desligar', 'status'):
        cel_cmd(cmd, args[0])
    elif cmd == 'home':
        home()
    elif cmd == 'abrir':
        abrir(args[0])
    elif cmd == 'upload':
        subir_arquivos(args)
    elif cmd == 'fb-troca':
        fb_troca_pagina(args[0])
    elif cmd == 'fb-foto':
        fb_foto(args[0], int(args[1]) if len(args) > 1 else 0)
    elif cmd == 'fb-bio':
        fb_bio(args[0])
    elif cmd == 'ig-foto':
        ig_foto(int(args[0]) if args else 0)
    elif cmd == 'ig-bio':
        ig_bio(args[0])
    elif cmd == 'ttk-foto':
        ttk_foto(int(args[0]) if args else 0)
    elif cmd == 'ttk-bio':
        ttk_bio(args[0])
    elif cmd == 'ttk-lite-foto':
        ttk_lite_foto(int(args[0]) if args else 0)
    elif cmd == 'yt-foto':
        yt_foto(int(args[0]) if args else 0)
    else:
        raise ValueError(f'Comando desconhecido: {cmd}')


def batch(spec):
    for item in spec.split(';'):
        item = item.strip()
        if not item:
            continue
        if ':' in item:
            c, raw = item.split(':', 1)
            run_cmd(c.strip(), [a.strip() for a in raw.split(',') if a.strip()])
        else:
            run_cmd(item, [])


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if not cmd:
        print(__doc__.strip())
    elif cmd == 'batch':
        batch(sys.argv[2])
    else:
        run_cmd(cmd, sys.argv[2:])
