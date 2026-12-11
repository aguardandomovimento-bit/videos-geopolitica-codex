r"""Biblioteca de controle do celular virtual MoreLogin (janela visível no Windows): API local + mouse + tela.
Sem ADB. O clique vem do mouse do Windows (igual a um dedo humano). Venv: ferramentas\.venv-whisper"""
import re, ctypes, time, json, os, sys, subprocess, urllib.request
import numpy as np
from PIL import ImageGrab
# (usuario 27/11 11:50) JANELA COBERTA (ex.: ChatGPT do usuario por cima) fazia o OCR ler a janela errada -> 'arquivo do menu ('')' e NAO CONSTATADO.
# Antes de todo print, traz a janela do celular (AMIGO.SECRET*) para a frente (no maximo 1x a cada 3 s).
import ctypes as _ct, time as _tm0
_grab0 = ImageGrab.grab; _ult_frente = [0.0]
def _frente_celular():
    if _tm0.time() - _ult_frente[0] < 3: return
    _ult_frente[0] = _tm0.time()
    try:
        u = _ct.windll.user32; hs = []
        CB = _ct.WINFUNCTYPE(_ct.c_bool, _ct.c_void_p, _ct.c_void_p)
        def f(h, l):
            n = u.GetWindowTextLengthW(h)
            if n and u.IsWindowVisible(h):
                b = _ct.create_unicode_buffer(n + 1); u.GetWindowTextW(h, b, n + 1)
                if 'AMIGO.SECRET' in b.value.upper(): hs.append(h)
            return True
        u.EnumWindows(CB(f), 0)
        if hs and u.GetForegroundWindow() not in hs:
            u.keybd_event(0x12, 0, 0, 0); u.SetForegroundWindow(hs[0]); u.keybd_event(0x12, 0, 2, 0); _tm0.sleep(0.3)
    except Exception: pass
def _grab_frente(*a, **k):
    _frente_celular(); return _grab0(*a, **k)
ImageGrab.grab = _grab_frente
u = ctypes.windll.user32
try: u.SetProcessDPIAware()
except Exception: pass
API = 'http://127.0.0.1:40000/api/cloudphone/'
# (02/12) poder e patriota(coronel) RECRIADOS no MoreLogin: IDs novos (antigos 1725388587023257 e 1725388142426365 desativados)
PERFIS = {'coronel': '1739887010368874', 'poder': '1740018638252193', 'brasil': '1723939707809283', 'luz': '1723930184642434',
          'fla': '1723827124305301', 'rpi': '1723818807272956', 'bolso': '1723804865405839', 'fala': '1723789136488717',
          'direita': '1723771816111802', 'opina': '1723749299002668'}
JANELA = (962, 330, 1300, 1070)          # REFERENCIA (janela do celular em x=960,y=268 da tela 1920x1200)
WREF = (960, 268)                         # canto da janela do celular na referencia
_OFFC = [0.0, (0, 0)]
_T_INI = time.time(); _PARADA = r'C:\Users\namor\videos-geopolitica\extrair\_trabalho\fila_postagem.PARADA'
def checa_stop():
    """(usuario 18/11) STOP NA HORA: stop.py grava fila_postagem.PARADA; TODA acao do celular (clique, arrasto, digitacao, espera de pausa) confere o arquivo e MATA o processo se ele for mais novo que o inicio dele. Sem delay do Frente/Codex."""
    try:
        if os.path.getmtime(_PARADA) > _T_INI: print('STOP DO USUARIO detectado -> processo encerrado', flush=True); os._exit(5)
    except OSError: pass
    _cg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'extrair', '_trabalho', 'CONGELA_FRENTE.flag')   # (usuario 21/11) o FRENTE pausa o script na hora (pausa_frente.py pausar) para assumir likes/salvamento/comentarios e solta (soltar); congela ate 900 s
    if os.path.exists(_cg):
        _ti = time.time(); print('  [congelado pelo Frente]', flush=True)
        while os.path.exists(_cg) and time.time() - _ti < 900:
            try: ULTIMA_ACAO[0] = time.time()
            except Exception: pass
            time.sleep(0.4)
DESTINO = (20, 40)   # (usuario 18/11) janela do celular no canto ESQUERDO (TeamViewer)
def posiciona_janela(espera=150):
    """(usuario 18/11) assim que a janela AMIGO.SECRET* APARECER (antes do boot terminar) move p/ DESTINO. Roda em thread."""
    import ctypes as _c
    class _R(_c.Structure): _fields_ = [('l', _c.c_long), ('t', _c.c_long), ('r', _c.c_long), ('b', _c.c_long)]
    CBF = _c.WINFUNCTYPE(_c.c_bool, _c.c_void_p, _c.c_void_p); t0 = time.time(); ok = [False]
    def _f(h, l):
        n = _c.windll.user32.GetWindowTextLengthW(h)
        if n and _c.windll.user32.IsWindowVisible(h):
            b = _c.create_unicode_buffer(n + 1); _c.windll.user32.GetWindowTextW(h, b, n + 1)
            if b.value.startswith('AMIGO.SECRE'):
                q = _R(); _c.windll.user32.GetWindowRect(h, _c.byref(q)); w, hh = q.r - q.l, q.b - q.t
                if w > 200:
                    if (q.l, q.t) != DESTINO: _c.windll.user32.MoveWindow(h, DESTINO[0], DESTINO[1], w, hh, True)
                    ok[0] = True; return False
        return True
    while time.time() - t0 < espera and not ok[0]:
        try: _c.windll.user32.EnumWindows(CBF(_f), 0)
        except Exception: pass
        time.sleep(0.4)
    _OFFC[0] = 0
def _off():
    """(usuario 18/11) JANELA DO CELULAR MOVEL: acha a janela 'AMIGO.SECRET*' e devolve (dx, dy) em relacao a referencia (cache 1,5 s). Todas as coordenadas do script ficam em ESPACO DE REFERENCIA; capturas e mouse somam (dx, dy)."""
    import ctypes as _c
    if time.time() - _OFFC[0] < 1.5: return _OFFC[1]
    r = [None]
    class _R(_c.Structure): _fields_ = [('l', _c.c_long), ('t', _c.c_long), ('r', _c.c_long), ('b', _c.c_long)]
    CBF = _c.WINFUNCTYPE(_c.c_bool, _c.c_void_p, _c.c_void_p)
    def _f(h, l):
        n = _c.windll.user32.GetWindowTextLengthW(h)
        if n and _c.windll.user32.IsWindowVisible(h):
            b = _c.create_unicode_buffer(n + 1); _c.windll.user32.GetWindowTextW(h, b, n + 1)
            if b.value.startswith('AMIGO.SECRE'):
                q = _R(); _c.windll.user32.GetWindowRect(h, _c.byref(q))
                if q.r - q.l > 200 and q.l > -5000: r[0] = (q.l - WREF[0], q.t - WREF[1]); return False
        return True
    try: _c.windll.user32.EnumWindows(CBF(_f), 0)
    except Exception: pass
    _OFFC[0] = time.time(); _OFFC[1] = r[0] if r[0] is not None else _OFFC[1]
    return _OFFC[1]
def _ofs(reg):
    """(18/11) regiao em ESPACO DE REFERENCIA -> tela real (janela movel). Antes likes/salvar/barra liam a area errada."""
    dx, dy = _off(); return (reg[0] + dx, reg[1] + dy, reg[2] + dx, reg[3] + dy)
def _J():
    dx, dy = _off(); return (JANELA[0] + dx, JANELA[1] + dy, JANELA[2] + dx, JANELA[3] + dy)
VIGIA = r'G:\Meu Drive\vigia'


class Parar(Exception):
    pass


ULTIMA_ACAO = [time.time()]   # batimento: atualizado a cada clique/arrasto/digitacao (usado pelo vigia)


def api(ep, **d):
    r = urllib.request.Request(API + ep, data=json.dumps(d).encode(), headers={'Content-Type': 'application/json'})
    return json.loads(urllib.request.urlopen(r, timeout=30).read())


def status(pid):
    for _i in range(3):   # (usuario 18/11) API do MoreLogin as vezes devolve data=null logo apos ligar/desligar -> 'NoneType has no attribute get' derrubava a rajada; tenta 3x
        try:
            _d = api('info', id=pid).get('data') or {}
            if _d.get('envStatus') is not None: return _d.get('envStatus')
        except Exception: pass
        time.sleep(1.5)
    return None


_REL = {'on': False}
def _relatorio_min(pid):
    """(usuario 16/11) a cada 60 s: PRINT + linha de status em extrair/_trabalho/relatorio_min/ (o Code assume se algo der errado). Guarda os ultimos 40 prints."""
    import glob as _g
    d = r'C:\Users\namor\videos-geopolitica\extrair\_trabalho\relatorio_min'; os.makedirs(d, exist_ok=True)
    _t = time.time()
    while status(pid) != 4 and time.time() - _t < 240: time.sleep(3)   # (16/11) BUG: a thread saia antes do celular ligar e nao reportava nada
    while status(pid) == 4:
        try:
            nome = time.strftime('%H%M%S'); im = ImageGrab.grab(bbox=_J(), all_screens=True).convert('RGB'); im.resize((im.width // 2, im.height // 2)).save(os.path.join(d, nome + '.jpg'), quality=70)
            open(os.path.join(d, 'STATUS.log'), 'a', encoding='utf-8').write('%s perfil=%s ultima_acao_ha=%ds print=%s.jpg\n' % (time.strftime('%d/%m %H:%M:%S'), pid, time.time() - ULTIMA_ACAO[0], nome))
            for f in sorted(_g.glob(os.path.join(d, '*.jpg')))[:-40]: os.remove(f)
        except Exception: pass
        time.sleep(60)
    _REL['on'] = False
def ligar(pid, timeout=420):   # (usuario 19/11) MoreLogin pode ficar 'iniciando' (status 3) por minutos
    pid = PERFIS.get(pid, pid)   # (09/12 Antigravity) aceita nome ('bolso') ou ID numerico
    # (MERIDIANO 11/11, regra do usuario) NUNCA mais de UM celular ligado ao mesmo tempo: viola todas as regras
    for _n, _p in PERFIS.items():
        if _p != pid and status(_p) in (3, 4): raise Parar(f'regra: celular {_n} ja esta ligado/iniciando; desligue antes (1 por vez)')   # (27/11) status 3 (iniciando) tambem conta: bolso+opina ligaram juntos
    if status(pid) != 4:
        api('powerOn', id=pid, headless=False)
        import threading; threading.Thread(target=posiciona_janela, daemon=True).start()   # (18/11) posiciona assim que a janela aparecer
        subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'topmost_celular.py'), '21600'], creationflags=0x08000000)   # (usuario 18/11) vigia de posicao/topmost sempre ativo (Matuto jogou a janela p/ o canto)
    try: subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guarda_inativo.py')], creationflags=0x08000000)   # (18/11) guarda de inatividade 3 min
    except Exception: pass
    if not _REL['on']:
        _REL['on'] = True; import threading; threading.Thread(target=_relatorio_min, args=(pid,), daemon=True).start()
    t = time.time()
    while time.time() - t < timeout:
        ULTIMA_ACAO[0] = time.time()   # (08/11) esperar o celular ligar nao e 'parado': o vigia (150 s) matava o boot lento do PODER
        if status(pid) == 4:
            return
        time.sleep(3)
    raise Parar('celular não ligou')


def desligar(pid):
    api('powerOff', id=pid)


def foto(regiao=None):
    return ImageGrab.grab(bbox=_ofs(regiao) if regiao else _J(), all_screens=True).convert('L')


def salvar(nome, regiao=None):
    os.makedirs(VIGIA, exist_ok=True)
    p = os.path.join(VIGIA, f'{nome}.png')
    ImageGrab.grab(bbox=_ofs(regiao) if regiao else _J(), all_screens=True).save(p)
    return p


def mudou(a, b, lim=6.0):
    return float(np.abs(np.asarray(a, np.int16) - np.asarray(b, np.int16)).mean()) > lim


def estavel(timeout=20, passo=0.6, lim=1.2):
    """espera a tela parar de mudar (carregamento)"""
    ant = foto(); t = time.time()
    while time.time() - t < timeout:
        time.sleep(passo)
        n = foto()
        if not mudou(ant, n, lim):
            return True
        ant = n
    return False


def mover_suave(x, y, passos=None):
    """(usuario 17/11) CURSOR VIRTUAL VISIVEL e humano: antes teleportava (SetCursorPos). Agora desliza do ponto atual ate o alvo com curva suave + tremor leve (HUMANO=0 volta ao salto)."""
    _dx, _dy = _off(); x, y = x + _dx, y + _dy   # referencia -> tela real
    if os.environ.get('HUMANO', '1') == '0': u.SetCursorPos(int(x), int(y)); return
    import random as _r, ctypes as _ct
    class _P(_ct.Structure): _fields_ = [('x', _ct.c_long), ('y', _ct.c_long)]
    p0 = _P(); u.GetCursorPos(_ct.byref(p0)); x0, y0 = p0.x, p0.y; n = passos or _r.randint(18, 30)
    for i in range(1, n + 1):
        t = i / n; e = t * t * (3 - 2 * t)   # ease in/out
        u.SetCursorPos(int(x0 + (x - x0) * e + (_r.uniform(-2, 2) if i < n else 0)), int(y0 + (y - y0) * e + (_r.uniform(-2, 2) if i < n else 0))); time.sleep(_r.uniform(0.008, 0.022))
    u.SetCursorPos(int(x), int(y))


def clicar(x, y, espera_mudar=True, timeout=15):
    checa_stop(); ULTIMA_ACAO[0] = time.time()
    ant = foto()
    mover_suave(x, y); time.sleep(0.25)
    u.mouse_event(2, 0, 0, 0, 0); time.sleep(0.1); u.mouse_event(4, 0, 0, 0, 0)
    if not espera_mudar:
        return True
    t = time.time()
    while time.time() - t < timeout:
        time.sleep(0.5)
        if mudou(ant, foto(), 3.0):
            estavel(timeout=10)
            return True
    raise Parar(f'tela não mudou após clique em {x},{y}')


def arrastar(x, y1, y2, passos=25):
    ULTIMA_ACAO[0] = time.time()
    _dx, _dy = _off(); u.SetCursorPos(x + _dx, y1 + _dy); time.sleep(0.2); u.mouse_event(2, 0, 0, 0, 0); time.sleep(0.2)
    for i in range(1, passos + 1):
        u.SetCursorPos(x + _dx, int(y1 + (y2 - y1) * i / passos) + _dy); time.sleep(0.025)
    time.sleep(0.2); u.mouse_event(4, 0, 0, 0, 0); time.sleep(0.6)


ULTIMA_POS = [None]
PERFIL_CASA = [None]
def _fim_se_desligado():
    """(13/11 usuario) CASA: se o usuario DESLIGOU o celular (status != 4), o script encerra na hora (nao fica rolando o nada)."""
    try:
        if PERFIL_CASA[0] and status(PERFIS[PERFIL_CASA[0]]) != 4:
            print('CELULAR DESLIGADO PELO USUARIO -> script encerra (nao registra; o Code registra pelo relato)', flush=True); os._exit(0)
    except SystemExit: raise
    except Exception: pass
def _pos():
    import ctypes.wintypes as wt
    p = wt.POINT(); u.GetCursorPos(ctypes.byref(p)); return (p.x, p.y)
def cede_ao_usuario(quieto=6.0, teto=900):
    """(12/11 usuario) CASA: se o mouse NAO esta onde o script o deixou (ou botao apertado), o usuario esta operando o celular: o script NAO mexe ate o mouse ficar parado `quieto` s."""
    if ULTIMA_POS[0] is None: return
    def mexendo(): 
        p = _pos(); return abs(p[0] - ULTIMA_POS[0][0]) > 3 or abs(p[1] - ULTIMA_POS[0][1]) > 3 or (u.GetAsyncKeyState(1) & 0x8000)
    if not mexendo(): return
    print('USUARIO operando (mouse mexeu) -> script espera', flush=True); t0 = time.time(); ult = _pos(); parado = time.time()
    while time.time() - t0 < teto:
        _fim_se_desligado(); ULTIMA_ACAO[0] = time.time(); time.sleep(0.5); p = _pos()
        if p != ult or (u.GetAsyncKeyState(1) & 0x8000): ult = p; parado = time.time()
        elif time.time() - parado >= quieto: break
    ULTIMA_POS[0] = _pos(); print('mouse parado -> script volta', flush=True)
def arrastar_xy(x1, y1, x2, y2, passos=25):
    checa_stop()
    ULTIMA_ACAO[0] = time.time()
    _dx, _dy = _off(); u.SetCursorPos(x1 + _dx, y1 + _dy); time.sleep(0.2); u.mouse_event(2, 0, 0, 0, 0); time.sleep(0.2)
    for i in range(1, passos + 1):
        u.SetCursorPos(int(x1 + (x2 - x1) * i / passos) + _dx, int(y1 + (y2 - y1) * i / passos) + _dy); time.sleep(0.025)
    time.sleep(0.2); u.mouse_event(4, 0, 0, 0, 0); ULTIMA_POS[0] = (int(x2), int(y2)); time.sleep(0.6)


def digitar(texto, limpar=False):
    checa_stop()
    ULTIMA_ACAO[0] = time.time()
    if u.GetKeyState(0x14) & 1:  # Caps Lock ligado inverte as letras
        u.keybd_event(0x14, 0, 0, 0); u.keybd_event(0x14, 0, 2, 0); time.sleep(0.2)
    if limpar:
        subprocess.run(['powershell', '-NoProfile', '-Command', "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.SendKeys]::SendWait('{BS 150}')"], check=True); time.sleep(0.4)
    esc = ''.join('{' + c + '}' if c in '+^%~(){}[]' else c for c in texto)
    if os.environ.get('HUMANO', '1') != '0' and len(texto) > 1:   # (usuario 17/11) digita LETRA A LETRA com ritmo humano (antes 'cuspia' o texto inteiro de uma vez)
        ch = [('{' + c + '}' if c in '+^%~(){}[]' else c).replace("'", "''") for c in texto]
        ps = "Add-Type -AssemblyName System.Windows.Forms; foreach ($c in @(" + ','.join("'" + c + "'" for c in ch) + ")) { [System.Windows.Forms.SendKeys]::SendWait($c); Start-Sleep -Milliseconds (Get-Random -Minimum 70 -Maximum 210) }"
        subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)
    else:
        subprocess.run(['powershell', '-NoProfile', '-Command', f"Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.SendKeys]::SendWait('{esc}')"], check=True)
    time.sleep(0.5)


def frente(titulo_parte='AMIGO.SECRETO'):
    """traz a janela do celular (título do perfil) para o primeiro plano, sem mexer na posição"""
    alvo = []
    CB = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    def cb(h, _):
        n = u.GetWindowTextLengthW(h)
        if n and u.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(n + 1); u.GetWindowTextW(h, b, n + 1)
            if titulo_parte.upper() in b.value.upper():
                alvo.append(h)
        return True
    u.EnumWindows(CB(cb), 0)
    if not alvo:
        raise Parar('janela do celular não encontrada')
    h = alvo[0]
    if u.IsIconic(h):
        u.ShowWindow(h, 9)
    u.keybd_event(0x12, 0, 0, 0); u.keybd_event(0x12, 0, 2, 0)  # Alt: libera SetForegroundWindow
    u.SetForegroundWindow(h); time.sleep(0.5)
    u.SetWindowPos(h, 0, DESTINO[0], DESTINO[1], 0, 0, 0x0001 | 0x0004); time.sleep(0.6)  # (18/11) posicao PREFERIDA do usuario (canto esquerdo); _off() compensa as coordenadas


LIKE_REG = (1245, 740, 1295, 860)   # (12/11) regiao do coracao de curtir (calibrar no 1o teste; env LIKE_REG="x1,y1,x2,y2")
def curtido():
    """True se o coracao de curtir esta VERMELHO (usuario deu like). Cor, nao OCR."""
    try:
        reg = tuple(int(v) for v in os.environ['LIKE_REG'].split(',')) if os.environ.get('LIKE_REG') else LIKE_REG
        im = ImageGrab.grab(bbox=_ofs(reg), all_screens=True).convert('RGB'); px = im.getdata()
        verm = sum(1 for r_, g_, b_ in px if r_ > 200 and g_ < 80 and b_ < 100)
        print('  [like] vermelhos=%d' % verm, flush=True) if verm > 40 else None
        return verm >= 120   # coracao ~26x30 px cheio = ~340; contagem absoluta (regiao ficou maior)
    except Exception: return False
SAVE_XY = (1270, 925)    # (usuario 15/11 noite) botao SALVAR (bookmark) da coluna direita: NAO CALIBRADO (estimado abaixo do comentar). Calibrar no 1o teste supervisionado: env SAVE_XY="x,y" ou icones/icone_salvar.png
SAVE_REG = (1245, 895, 1295, 955)
def salvo():
    """True se o bookmark ficou AMARELO (video salvo). Cor, nao OCR."""
    try:
        reg = tuple(int(v) for v in os.environ['SAVE_REG'].split(',')) if os.environ.get('SAVE_REG') else SAVE_REG
        px = ImageGrab.grab(bbox=_ofs(reg), all_screens=True).convert('RGB').getdata()
        return sum(1 for r_, g_, b_ in px if r_ > 220 and 150 < g_ < 230 and b_ < 90) >= 80
    except Exception: return False
def salvar_video():
    """(usuario 15/11 noite) SALVAR o video (favoritos): 1 toque; confere amarelo; NAO reclica se ja salvou (toggle desliga)."""
    return True   # (usuario 19/11) SALVAR REMOVIDO do script (confundia com o like); mantem so o like
    try:
        if salvo(): print('  [salvar] ja estava salvo', flush=True); return True
        try: x, y = achar_icone('icone_salvar', minimo=0.75)
        except Exception: x, y = (tuple(int(v) for v in os.environ['SAVE_XY'].split(',')) if os.environ.get('SAVE_XY') else SAVE_XY)
        clicar(x, y, espera_mudar=False); time.sleep(1.2); ok = salvo(); STATS['salvos'] += 1 if ok else 0; print('  [salvar] salvo=%s' % ok, flush=True); return ok
    except Exception as e: print('  [salvar] erro', e, flush=True); return False
def _preenchido():
    """fracao 0-1 da barrinha de progresso do video. A altura varia 3 px entre videos: acha a linha fina mais contrastada (y 1018-1040);
    trilha = brilho do extremo direito; parte tocada = colunas > 1.5x a trilha, contiguas a partir da esquerda. Barra cheia (fim) => 0 (conta como fim/loop)."""
    a = np.asarray(foto((972, 1018, 1290, 1041)), dtype=float); lin = a.mean(axis=1); melhor = (0, None)
    for y in range(3, len(lin) - 3):
        sc = lin[y] - max(lin[y - 3], lin[y + 3])
        if sc > melhor[0]: melhor = (sc, y)
    if melhor[1] is None or melhor[0] < 15: return 0.0
    row = a[melhor[1]:melhor[1] + 2].mean(axis=0); trilha = row[-6:].mean()
    cl = row > max(30.0, trilha * 1.5); n = 0
    while n < len(cl) and cl[n]: n += 1
    return n / len(cl)
def espera_fim_video(teto=300):
    """usuario curtiu: PARA a rolagem e espera o video TERMINAR = a barrinha de progresso chega perto do fim e volta ao comeco (loop). Teto 150 s. So olha, nao toca."""
    t0 = time.time(); mx = _preenchido()
    print('LIKE detectado -> rolagem PAUSADA ate o video terminar (barra %.2f)' % mx, flush=True)
    while time.time() - t0 < teto:
        _fim_se_desligado(); ULTIMA_ACAO[0] = time.time(); time.sleep(0.5); f = _preenchido(); mx = max(mx, f)
        if mx > 0.5 and f < mx - 0.35: break   # barra voltou ao comeco = fim do video (loop)
    time.sleep(__import__('random').uniform(0.5, 1.5)); print('video terminou -> rolagem volta (barra max %.2f)' % mx, flush=True)


def _ocr_():
    r, _ = _OCR[0](np.asarray(ImageGrab.grab(bbox=_J(), all_screens=True).convert('RGB')))
    return [(t, int(b[0][0]) + 962, int(b[0][1]) + 330) for b, t, s in (r or [])]
def _achar_(txt, y_max=None):
    for t, x, y in _ocr_():
        if txt in t.lower().replace(' ', '') and (y_max is None or y < y_max): return x, y
def _espera(a, b):
    import random; fim = time.time() + random.uniform(a, b)
    while time.time() < fim: checa_stop(); ULTIMA_ACAO[0] = time.time(); time.sleep(0.7)
def _duplo_toque(x, y):
    ULTIMA_ACAO[0] = time.time(); _dx, _dy = _off(); u.SetCursorPos(x + _dx, y + _dy); time.sleep(0.15)
    for _ in range(2): u.mouse_event(2, 0, 0, 0, 0); time.sleep(0.05); u.mouse_event(4, 0, 0, 0, 0); time.sleep(0.12)
    ULTIMA_POS[0] = (x, y)
def _foto_log_like(i):
    try: ImageGrab.grab(bbox=_J(), all_screens=True).save(r'C:\Users\namor\videos-geopolitica\extrair\_trabalho\like_%d.png' % i)
    except Exception: pass
STATS = {'likes': 0, 'salvos': 0, 'politicos': 0, 'longos': 0, 'rolagem_s': 0}
def curtir_seguindo(i, n, com_salvar=False):
    import random
    """(usuario 14/11) LIKES so em perfis que JA SEGUE: aba 'Seguindo' (so videos de quem segue), ASSISTE parte do video, curte (toque duplo; confere coracao vermelho) e assiste mais. i=0 abre a aba; o ultimo volta ao 'Para voce'."""
    try:
        for _a in range(4):   # (usuario 16/11) parou num ANUNCIO: nunca curte anuncio -> passa e tenta o proximo
            _tt = tipo_video()
            if _tt == 'live': sai_da_live(); break
            if _tt not in ('anuncio', 'foto'): break
            print('  [like] ANUNCIO/FOTO na tela -> passa', flush=True); y1 = random.randint(880, 990); arrastar_xy(1110, y1, 1110, y1 - random.randint(330, 470), passos=random.randint(10, 22)); time.sleep(random.uniform(2, 4))
        _espera(9, 18)   # (usuario 14/11) fica na aba PARA VOCE; assiste parte do video do feed e curte
        if curtido(): print('  [like] ja estava curtido', flush=True)
        else:
            _duplo_toque(1131, 640); time.sleep(1.2)
            if not curtido():
                x1, y1, x2, y2 = LIKE_REG; clicar((x1 + x2) // 2, (y1 + y2) // 2, espera_mudar=False); time.sleep(1.2)
        _cv = curtido(); STATS['likes'] += 1 if _cv else 0; print('  [like] %d/%d curtido=%s' % (i + 1, n, _cv), flush=True); _foto_log_like(i)
        if com_salvar: time.sleep(random.uniform(0.8, 2.0)); salvar_video()   # (usuario 15/11) 3 dos likes tambem SALVAM
        _espera(8, 20)
        return True
    except Exception as e: print('  [like] erro', e, flush=True); return False
POLIT = ('lula', 'bolsonaro', 'moraes', 'stf', 'trump', 'congresso', 'senado', 'camara', 'governo', 'politic', 'presidente', 'ministro', 'flavio', 'tarcisio', 'haddad', 'putin', 'zelensky', 'eleic', 'supremo', 'pt ', ' pl ', 'direita', 'esquerda', 'brasilia', 'planalto')
ANUNCIO = ('patrocinado', 'anuncio', 'anúncio', 'sponsored', 'saibamais', 'saiba mais', 'compraragora', 'comprar agora', 'compre agora', 'instalar agora', 'baixar agora', 'promovido', 'publicidade', 'ver produto', 'tiktok shop')
NOTICIA = ('jornal', 'noticia', 'notícia', 'news', 'cnn', 'g1', 'globonews', 'jornal nacional', 'band news', 'bandnews', 'band jornalismo', 'record news', 'recordnews', 'sbt news', 'sbtnews', 'jovem pan', 'jovempan', 'uol', 'metropoles', 'metrópoles', 'poder360', 'estadao', 'estadão', 'folha', 'bbc', 'r7', 'plantao', 'plantão', 'urgente', 'reporter', 'repórter', 'jornalismo', 'ultimas', 'últimas', 'agora:')
def tipo_video(txt=None):
    """(usuario 16/11) o que esta na tela do feed: 'anuncio' (passa direto, NUNCA para/curte) | 'noticia' (canal de jornalismo: para, watch time, like, as vezes salva) | 'politico' | ''."""
    try: txt = (txt if txt is not None else ler_texto(foto())).lower().replace(chr(10), ' ')
    except Exception: return ''
    if any(k in txt for k in LIVE): return 'live'
    if any(k in txt for k in NOVELA): return 'novela'
    if any(k in txt for k in ANUNCIO): return 'anuncio'
    if any(k in txt for k in FOTO) or re.search(r'(?<![\d/])([1-9]|[12]\d)\s?/\s?([2-9]|[1-3]\d)(?![\d/])', txt) and int(re.search(r'(?<![\d/])([1-9]|[12]\d)\s?/\s?([2-9]|[1-3]\d)(?![\d/])', txt).group(1)) <= int(re.search(r'(?<![\d/])([1-9]|[12]\d)\s?/\s?([2-9]|[1-3]\d)(?![\d/])', txt).group(2)): return 'foto'
    _pol = any(k in txt for k in NOTICIA) or any(k in txt for k in POLIT)
    if not _pol and any(k in txt for k in MULHER): return 'mulher'   # (usuario 18/11) pula video de MULHER (por pistas de texto; nao ha classificador de rosto)
    if not _pol and any(k in txt for k in ENTRETE): return 'entretenimento'   # (usuario 18/11) pula ENTRETENIMENTO: so politica/jornalismo
    if any(k in txt for k in NOTICIA): return 'noticia'
    return 'politico' if any(k in txt for k in POLIT) else ''
MULHER = ('maquiagem', 'makeup', 'vestido', 'biquini', 'biquíni', 'moda feminina', 'salto alto', 'unhas', 'cabelo', 'gestante', 'gravida', 'grávida', 'sou mulher', 'mulheres', 'namorada', 'esposa', 'novinha', 'garota', 'gatinha', 'musa', 'modelo fitness', 'lingerie')
ENTRETE = ('danca', 'dança', 'dancinha', 'desafio', 'challenge', 'humor', 'meme', 'engracado', 'engraçado', 'pegadinha', 'receita', 'culinaria', 'culinária', 'funk', 'sertanejo', 'musica nova', 'música nova', 'clipe', 'show', 'treino', 'academia', 'fitness', 'pet', 'cachorro', 'gatinho', 'game', 'gameplay', 'futebol', 'gol ', 'famosos', 'celebridade', 'bbb', 'fofoca', 'trend', 'fyp', 'paravoce', 'viral')
FOTO = ('carrossel', 'modo foto', 'deslize para ver', 'deslize p/ ver', 'fotos')   # (usuario 16/11) FOTO/carrossel = passa direto, NUNCA para/curte/retem (so VIDEO)
NOVELA = ('novela', 'episodio', 'episódio', 'temporada', 'minisserie', 'minissérie', 'assistir serie', 'assistir série', 'proximo episodio', 'ep.', 'capitulo completo')   # (usuario 16/11) NOVELINHAS/series: NUNCA entrar (o script se perdeu); passa direto e, se entrou, sai
LIVE = ('ao vivo', 'aovivo', ' live ', 'live:', 'assistindo', 'entrou na live', 'presente', 'enviar presente', 'lives')
_NOT_LIKES = [0]
def reiniciar_celular(espera_boot=45):
    """(usuario 18/11) TikTok carregando infinito: em vez de DESLIGAR, clica no botao REINICIAR da ABA LATERAL da janela do celular virtual (MoreLogin). Acha o botao por OCR de texto numa area que inclui a barra lateral (janela +-320 px). True se clicou. NAO TESTADO: conferir na proxima vez com o celular ligado (se nao achar o texto, devolve False e o chamador desliga como antes)."""
    try:
        import ctypes as _c
        class _R(_c.Structure): _fields_ = [('l', _c.c_long), ('t', _c.c_long), ('r', _c.c_long), ('b', _c.c_long)]
        CBF = _c.WINFUNCTYPE(_c.c_bool, _c.c_void_p, _c.c_void_p); w = []
        def _f(h, l):
            n = _c.windll.user32.GetWindowTextLengthW(h)
            if n and _c.windll.user32.IsWindowVisible(h):
                b = _c.create_unicode_buffer(n + 1); _c.windll.user32.GetWindowTextW(h, b, n + 1)
                if b.value.startswith('AMIGO.SECRE'):
                    q = _R(); _c.windll.user32.GetWindowRect(h, _c.byref(q)); w.append((q.l, q.t, q.r, q.b))
            return True
        _c.windll.user32.EnumWindows(CBF(_f), 0)
        if not w: return False
        l, t, r, b = w[0]; x0 = max(0, l - 320); box = (x0, t, min(1920 * 2, r + 320), b)
        for _ in range(2):
            im = ImageGrab.grab(bbox=box, all_screens=True).convert('RGB')
            if _OCR[0] is None: ler_texto(im)
            res, _x = _OCR[0](np.asarray(im))
            for bx, tx, sc in (res or []):
                tl = tx.lower().replace(' ', '')
                if any(k in tl for k in ('reiniciar', 'restart', 'reboot', 'reinici')):
                    cx = x0 + int((bx[0][0] + bx[2][0]) / 2); cy = t + int((bx[0][1] + bx[2][1]) / 2)
                    ULTIMA_ACAO[0] = time.time(); u.SetCursorPos(cx, cy); time.sleep(0.3); u.mouse_event(2, 0, 0, 0, 0); time.sleep(0.1); u.mouse_event(4, 0, 0, 0, 0); time.sleep(2)
                    im2 = ImageGrab.grab(bbox=box, all_screens=True).convert('RGB'); r2, _x = _OCR[0](np.asarray(im2))   # confirmacao (OK/Confirmar/Sim)
                    for b2, t2, s2 in (r2 or []):
                        if t2.lower().replace(' ', '') in ('ok', 'confirmar', 'sim', 'confirm', 'yes', 'restart', 'reiniciar') and (int((b2[0][1] + b2[2][1]) / 2) + t) != cy:
                            u.SetCursorPos(x0 + int((b2[0][0] + b2[2][0]) / 2), t + int((b2[0][1] + b2[2][1]) / 2)); time.sleep(0.3); u.mouse_event(2, 0, 0, 0, 0); time.sleep(0.1); u.mouse_event(4, 0, 0, 0, 0); break
                    print('  [reiniciar] botao Reiniciar da aba lateral clicado', flush=True)
                    t_b = time.time()
                    while time.time() - t_b < espera_boot: ULTIMA_ACAO[0] = time.time(); time.sleep(2)
                    return True
            time.sleep(1.5)
    except Exception as e: print('  [reiniciar] erro', str(e)[:80], flush=True)
    return False
def nao_tenho_interesse():
    """(usuario 18/11) o algoritmo sugere video aleatorio: em video de MULHER/ENTRETENIMENTO faz toque LONGO e clica 'Nao tenho interesse' (ensina o feed a so mostrar politica/jornalismo). Seguro: so clica se o OCR achar 'interesse'; senao nao faz nada alem de seguir."""
    if os.environ.get('NAO_INTERESSE', '1') != '1': return False
    try:
        checa_stop(); ULTIMA_ACAO[0] = time.time(); _dx, _dy = _off(); u.SetCursorPos(1131 + _dx, 640 + _dy); time.sleep(0.2)
        u.mouse_event(2, 0, 0, 0, 0); time.sleep(1.3); u.mouse_event(4, 0, 0, 0, 0); time.sleep(1.5)
        for _t, _x, _y in _ocr_():
            if 'interesse' in _t.lower().replace(' ', '') and 'naotenho' in _t.lower().replace(' ', '').replace('ã', 'a'):
                clicar(_x + 20, _y + 5, espera_mudar=False); STATS['nao_interesse'] = STATS.get('nao_interesse', 0) + 1; print('  [feed] Nao tenho interesse clicado', flush=True); time.sleep(1.5); return True
    except Exception: pass
    return False
def sai_da_live():
    """(usuario 16/11) LIVES SEMPRE EVITADAS: o toque numa live levou a aba de lives. Sai: X da live, botao voltar do Android (2x) e volta ao feed (Inicio)."""
    print('  [live] LIVE detectada -> sai', flush=True)
    for xy in ((1281, 349), (1047, 1093), (1047, 1093)):
        clicar(*xy, espera_mudar=False); time.sleep(2.5)
        if tipo_video() != 'live': break
    clicar(994, 1045, espera_mudar=False); time.sleep(2)   # aba Inicio

def curte_aqui(salvar_p=0.35):
    """(usuario 16/11) like no video ATUAL do feed (toque duplo; confere vermelho) e as vezes salva."""
    import random
    if curtido(): return
    _duplo_toque(1131, 640); time.sleep(1.2)
    if not curtido(): x1, y1, x2, y2 = LIKE_REG; clicar((x1 + x2) // 2, (y1 + y2) // 2, espera_mudar=False); time.sleep(1.2)
    _cv = curtido(); STATS['likes'] += 1 if _cv else 0; print('  [like noticia] curtido=%s' % _cv, flush=True)
    if _cv and random.random() < salvar_p: time.sleep(random.uniform(0.8, 2.0)); salvar_video()
def assiste_inteligente():
    """(usuario 15/11 noite) Parou num video do PARA VOCE: se a legenda tem tema POLITICO (OCR) assiste ate o fim (teto 150 s); se for LONGO (barrinha enche devagar) assiste 40-110 s; senao so uns segundos.
    (usuario 16/11) ANUNCIO = passa direto (devolve 'anuncio'); CANAL DE JORNALISMO/NOTICIAS = otimo lugar p/ parar: watch time ate o fim + LIKE + as vezes SALVA (ate 4 por rolagem)."""
    import random
    try:
        time.sleep(random.uniform(1.5, 3)); txt = ler_texto(foto()).lower().replace(chr(10), ' '); tv = tipo_video(txt)
        if tv in ('anuncio', 'foto'): print('  [assiste] %s -> passa direto' % tv.upper(), flush=True); return 'anuncio'
        time.sleep(random.uniform(2, 4)); a = _preenchido()
        pol = tv in ('politico', 'noticia'); print('  [assiste] tipo=%s barra=%.2f' % (tv or '-', a), flush=True)
        if tv == 'noticia':
            STATS['politicos'] += 1; _espera(8, 16)
            if _NOT_LIKES[0] < 4: curte_aqui(); _NOT_LIKES[0] += 1
            espera_fim_video(150); return 'noticia'
        if pol: STATS['politicos'] += 1; espera_fim_video(150)
        elif a < 0.12: STATS['longos'] += 1; _espera(40, 110)   # ~7 s e ainda < 12% = video com mais de ~1 min
        else: _espera(3, 9)
    except Exception as e: print('  [assiste] erro', e, flush=True)


def fecha_comentarios():
    """(usuario 18/11) painel de COMENTARIOS aberto (rolagem presa): acha 'comentarios' + campo 'Adicionar comentario' por OCR e fecha no X / voltar. So age se o painel estiver visivel."""
    try:
        import unicodedata as _ud; it = _ocr_(); tx = ''.join(ch for ch in _ud.normalize('NFD', ' '.join(t for t, _, _ in it).lower()) if _ud.category(ch) != 'Mn').replace(' ', '')   # (21/11) sem acento: OCR le 'comentário'
        if 'adicionarcomentario' in tx or ('comentarios' in tx and 'responder' in tx):
            for t, x, y in it:
                if t.strip().lower() in ('x', '×', '✕') and y < 700: clicar(x, y, espera_mudar=False); time.sleep(1.5); return True
            clicar(1047, 1093, espera_mudar=False); time.sleep(1.5)   # botao voltar do Android
            print('  [comentarios] painel fechado (voltar)', flush=True); return True
    except Exception: pass
    return False
def _classifica_tela_v1(txt):
    """(usuario 21/11) 'bad' (pular na hora) | 'news' (assistir) | 'neutro'. So texto OCR; genero/mulher NAO e detectavel por texto."""
    import re as _re
    n = _re.sub(r'[^a-z0-9 ]', ' ', txt.lower())
    # (21/11 12:32 BUG: 36 pulados/0 noticias: 'live', 'loja', 'musica', 'serie' aparecem em TODA tela do TikTok (abas LIVE/Loja, nome da musica) -> tudo virava 'bad'. Removidos os termos de interface; a tela tambem e recortada sem topo/rodape em rolar_noticias)
    ruim = ('deslize para cima para ver mais', 'usuarios estao vendo', 'black friday', 'oferta relampago', 'publicidade', 'saber mais', 'ao vivo agora', 'toque para assistir', 'novela', 'episodio', ' ep0', 'patrocinado', 'anuncio', 'compre', 'comprar', 'danca', 'fofoca', 'futebol', 'gol ', 'biquini', 'oferta', 'cupom', 'receita', 'maquiagem', 'sorteio', 'desafio', 'bbb', 'celebridade')
    if any(k in n for k in ruim): return 'bad'
    if _re.search(r'foto', n): return 'bad'   # (21/11 14:56) post de FOTO (selo 'Foto' no canto) nao e video de noticia: pula
    noticia = ('governo', 'presidente', 'lula', 'bolsonaro', 'stf', 'supremo', 'senado', 'congresso', 'camara', 'ministro', 'moraes', 'politica', 'eleicao', 'eleicoes', 'urgente', 'jornal', 'g1', 'cnn', 'band', 'sbt', 'record', 'globonews', 'poder360', 'metropoles', 'folha', 'estadao', 'noticia', 'noticias', 'trump', 'putin', 'guerra', 'economia', 'dolar', 'inflacao', 'policia federal', 'pf ', 'tse', 'deputado', 'senador', 'brasilia', 'planalto', 'itamaraty', 'ucrania', 'israel', 'ira ', 'china')
    return 'news' if any(k in n for k in noticia) else 'neutro'



# ===== (usuario 21/11) INTERACAO NO PROPRIO SCRIPT: 3 likes + 1 salvamento + 1 comentario espacados na rolagem de noticias. Coordenadas do referencial do script (= tela + (942,229)); ver PASSAGEM_DA_FAIXA/MAPA_INTERACOES.md =====
POS_LIKE, POS_COM, POS_SAVE, POS_CAMPO, POS_ENVIA, POS_FECHA = (1272, 795), (1272, 845), (1272, 895), (1092, 1045), (1264, 837), (1280, 632)
_CRON = 'C:/Users/namor/videos-geopolitica/extrair/_trabalho/cronologia_post.txt'; _PROVAS = 'C:/Users/namor/videos-geopolitica/extrair/_trabalho/provas'
def cron(ev):
    """cronologia do post com o relogio da maquina (Brasilia); o Frente conta ao usuario e apaga."""
    try: open(_CRON, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ev + chr(10))
    except Exception: pass
_COMENT = {'acidente': ['Situação delicada, torcendo para que todos fiquem bem.', 'Que tudo se resolva da melhor forma possível.', 'Triste acompanhar uma notícia dessas.'],
           'politica': ['Importante acompanhar de perto essa notícia.', 'Cada dia um capítulo novo nessa história.', 'O Brasil precisa de respostas claras sobre isso.', 'Vamos ver os próximos passos disso tudo.', 'Cenário difícil de acompanhar, mas necessário.'],
           'geral': ['Notícia importante, vale acompanhar.', 'Bom ter informação de qualidade sobre isso.', 'Vamos acompanhar os desdobramentos.']}
def _escolhe_comentario(txt):
    import random, re as _re
    n = _re.sub(r'[^a-z ]', ' ', (txt or '').lower())
    cat = 'acidente' if any(k in n for k in ('bombeiro', 'acidente', 'incendio', 'tragedia', 'policia', 'resgate', 'isolado')) else ('politica' if any(k in n for k in ('lula', 'bolsonaro', 'stf', 'moraes', 'senado', 'camara', 'governo', 'presidente', 'eleic', 'congresso', 'ministro', 'pt ', 'pl ')) else 'geral')
    uf = 'C:/Users/namor/videos-geopolitica/extrair/_trabalho/comentarios_usados.txt'
    try: usados = open(uf, encoding='utf-8').read().splitlines()
    except Exception: usados = []
    ops = [c_ for c_ in _COMENT[cat] if c_ not in usados[-20:]] or _COMENT[cat]; c_ = random.choice(ops)
    try: open(uf, 'a', encoding='utf-8').write(c_ + chr(10))
    except Exception: pass
    return c_
def _print_prova(tag):
    try: os.makedirs(_PROVAS, exist_ok=True); ImageGrab.grab(bbox=_J(), all_screens=True).save(os.path.join(_PROVAS, time.strftime('%H%M%S_') + tag + '.png'))
    except Exception: pass
def _vermelho_like():
    """pixels do vermelho EXATO do coracao do TikTok (#FE2C55) na area do like (referencial do script)"""
    try:
        px = ImageGrab.grab(bbox=_ofs((1250, 770, 1294, 822)), all_screens=True).convert('RGB').getdata()
        return sum(1 for r_, g_, b_ in px if r_ > 235 and 25 < g_ < 75 and 55 < b_ < 115)
    except Exception: return 0
def _interagir_raw(tipo, txt=''):
    """tipo: like | save | comentario. Confere o resultado (coracao vermelho / toast Salvo / texto na tela) e registra na cronologia."""
    try:
        if tipo == 'like':
            a0 = _vermelho_like()   # (21/11 14:58) curtido() dava falso 'ja estava curtido' com video de fundo vermelho: agora compara ANTES x DEPOIS do clique (vermelho exato #FE2C55 na area do coracao)
            if a0 >= 260: cron('CURTIU (coracao ja vermelho, %d px) | %s' % (a0, txt[:40])); return True
            clicar(*POS_LIKE, espera_mudar=False); time.sleep(1.1); a1 = _vermelho_like(); ok = a1 >= a0 + 90; STATS['likes'] += 1 if ok else 0
            cron('CURTIU ok=%s (vermelho %d->%d) | %s' % (ok, a0, a1, txt[:40])); return ok
        if tipo == 'save':
            clicar(*POS_SAVE, espera_mudar=False); time.sleep(1.0)
            ok = 'salvo' in ler_texto(ImageGrab.grab(bbox=_J(), all_screens=True)).lower(); STATS['salvos'] += 1 if ok else 0
            cron('SALVOU ok=%s | %s' % (ok, txt[:40])); return ok
        if tipo == 'comentario':
            t = _escolhe_comentario(txt)
            clicar(*POS_COM, espera_mudar=False); time.sleep(4.5)   # (21/11 14:59) painel demora a carregar: com 2,8 s o clique no campo se perdia
            for _t in range(3):
                clicar(*POS_CAMPO, espera_mudar=False); time.sleep(1.8)
                if 'qwert' in ler_texto(ImageGrab.grab(bbox=_J(), all_screens=True)).lower().replace(' ', ''): break   # teclado aberto
            else: cron('COMENTARIO abortado: teclado nao abriu'); _print_prova('comentario_falha'); clicar(*POS_FECHA, espera_mudar=False); time.sleep(1.0); fecha_comentarios(); return False
            digitar(t); time.sleep(1.0); clicar(*POS_ENVIA, espera_mudar=False); time.sleep(2.2)
            vis = ler_texto(ImageGrab.grab(bbox=_J(), all_screens=True)).lower().replace(' ', ''); ok = t.lower().replace(' ', '')[:14] in vis
            _print_prova('comentario'); cron('COMENTOU ok=%s: %s | video: %s' % (ok, t, txt[:40]))
            clicar(*POS_FECHA, espera_mudar=False); time.sleep(1.2); fecha_comentarios(); return ok
    except Exception as e: cron('ERRO interacao %s: %s' % (tipo, str(e)[:80])); print('  [interagir] erro', e, flush=True)
    return False


_FALHAS_INTER = [0]
def _tela_feed():
    """True se a tela e o FEED (barra de baixo Inicio/Amigos/Mensagens visivel) e nao ha painel/teclado aberto."""
    try:
        import unicodedata as _ud
        tx = ler_texto(ImageGrab.grab(bbox=_J(), all_screens=True)).lower(); n = ''.join(ch for ch in _ud.normalize('NFD', tx) if _ud.category(ch) != 'Mn').replace(' ', '')
        return 'inicio' in n and 'amigos' in n and 'mensagens' in n and 'adicionarcomentario' not in n and 'qwert' not in n
    except Exception: return False
def interagir(tipo, txt=''):
    """(21/11) casca de seguranca: so interage no FEED; 2 falhas seguidas = suspende as interacoes do post (evita clique errado em cascata)."""
    if _FALHAS_INTER[0] >= 2: cron('interacao %s suspensa (2 falhas seguidas)' % tipo); return False
    if not _tela_feed(): cron('interacao %s adiada: tela nao e o feed' % tipo); return False
    ok = _interagir_raw(tipo, txt)
    _FALHAS_INTER[0] = 0 if ok else _FALHAS_INTER[0] + 1
    return ok

def _classifica_tela(txt):
    """(21/11 15:33) usa o CLASSIFICADOR DO USUARIO (tipo_video: live/novela/anuncio/foto/mulher/entretenimento/noticia/politico) + o filtro v1; live/novela/anuncio/foto/mulher/entretenimento = 'bad'."""
    try:
        t = tipo_video(txt)
        if t in ('live', 'novela', 'anuncio', 'foto', 'mulher', 'entretenimento'): return 'bad'
        v1 = _classifica_tela_v1(txt)
        if v1 == 'bad': return 'bad'
        return 'news' if (t in ('noticia', 'politico') or v1 == 'news') else 'neutro'
    except Exception: return _classifica_tela_v1(txt)

def rolar_noticias(total=300):
    """(usuario 21/11) ROLAGEM POS-POST = RELOGIO REAL (horario de Brasilia): 5 min cronologicos; so ve politica/jornalismo/noticias; pula na hora entretenimento, foto, anuncio, live, novela, dancinha; NENHUM like."""
    import random
    from datetime import datetime
    t_fim = time.time() + total; n_ok = n_bad = 0; cls_ant = 'neutro'; tx_ant = ''; cron('ROLAGEM inicio')
    print('  [rolar_noticias] inicio %s ate %s (relogio real, %ds)' % (datetime.now().strftime('%H:%M:%S'), datetime.fromtimestamp(t_fim).strftime('%H:%M:%S'), total), flush=True)
    _plano = []; _is = 0   # (usuario 22/11) LIKES, SALVAMENTO e COMENTARIOS RETIRADOS do script: so rolagem fixa (backup: extrair_trabalholular_bak_22-11_pre_sem_interacao.py)   # (usuario 21/11) 3 likes + 1 salvamento + 1 comentario espacados
    _t0 = time.time(); _pts = [60, 150, 235]; _ip = 0   # (usuario 21/11) INTERACAO ESPACADA NA PROPRIA ROLAGEM (sem caminho por Mensagens/Atividade): 3 pontos; em cada um o script PAUSA (CHECKIN) em video de NOTICIA e o Frente faz like (+ salvamento no 2o) e 1 comentario curto, registra com relogio.py e libera (pausa_code.py retomar). Total: 3 likes, 1 salvamento, 3 comentarios. INTERACAO=0 desliga; teto 120 s por pausa
    while time.time() < t_fim:
        ULTIMA_ACAO[0] = time.time(); checa_stop()
        if os.environ.get('INTERACAO', '0') == '1' and _ip < len(_pts) and time.time() - _t0 >= _pts[_ip] and (cls_ant == 'news' or time.time() - _t0 >= _pts[_ip] + 45):
            _ip += 1
            try: pausa_para_code('INTERACAO CHECKIN %d/3: Frente curte%s e comenta o video de noticia atual (RETOMAR quando acabar)' % (_ip, ' + salva' if _ip == 2 else ''), espera=120)
            except Exception as _e: print('  [interacao] erro', str(_e)[:80], flush=True)
        if os.environ.get('INTERACAO_SCRIPT', '0') == '1' and _is < len(_plano) and time.time() - _t0 >= _plano[_is][0]:
            try:
                _im2 = ImageGrab.grab(bbox=_J(), all_screens=True); _w2, _h2 = _im2.size; _tx2 = ler_texto(_im2.crop((0, int(_h2 * 0.14), _w2, int(_h2 * 0.86)))); _c2 = _classifica_tela(_tx2)   # (21/11 14:59) texto/classe da tela de AGORA
            except Exception: _tx2, _c2 = '', 'neutro'
            if _c2 == 'news' or time.time() - _t0 >= _plano[_is][0] + 70:
                if _c2 == 'bad': cron('interacao %s adiada: tela ruim (anuncio/foto/entretenimento)' % _plano[_is][1])
                else:
                    for _ac in _plano[_is][1].split('+'): interagir(_ac, _tx2); time.sleep(0.8)
                _is += 1
        fecha_comentarios()
        try:
            _im = ImageGrab.grab(bbox=_J(), all_screens=True); _w, _h = _im.size
            tx_ant = ler_texto(_im.crop((0, int(_h * 0.14), _w, int(_h * 0.86)))); cls = _classifica_tela(tx_ant)   # sem abas do topo e barra de baixo
        except Exception: cls = 'neutro'
        cls_ant = cls
        # (22/11) SEM ENGESSAR: tela igual 2x seguidas (nada mudou apos o swipe) = provavel pop-up/aviso; tenta dispensar por rotulo neutro (biblioteca + OCR); se nao achar, grava o texto da tela em popups_log p/ aprender e SEGUE rolando
        _sig = ''.join(ch for ch in (tx_ant or '').lower() if ch.isalnum())[:160]
        if _sig and _sig == globals().get('_SIG_ANT', ''):
            _PARADO = globals().get('_PARADO', 0) + 1; globals()['_PARADO'] = _PARADO
            if _PARADO >= 2:
                try:
                    if fecha_popups(rolagem=True): cron('POPUP dispensado na rolagem'); globals()['_PARADO'] = 0; continue
                    open(os.path.join(VIGIA, 'popups_log.txt'), 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + 'TELA PARADA sem botao conhecido: ' + (tx_ant or '')[:200].replace(chr(10), ' ') + chr(10)); globals()['_PARADO'] = 0
                except Exception: pass
        else: globals()['_PARADO'] = 0
        globals()['_SIG_ANT'] = _sig
        try:
            if tipo_video(tx_ant) == 'live': cron('LIVE na tela -> sai'); sai_da_live(); continue
        except Exception: pass
        if cls == 'bad': espera = random.uniform(0.6, 1.4); n_bad += 1
        elif cls == 'news': espera = random.uniform(6, 14); n_ok += 1
        else: espera = random.uniform(2, 4)
        time.sleep(min(espera, max(0, t_fim - time.time())))
        if time.time() >= t_fim: break
        x = random.randint(1070, 1150); y1 = random.randint(880, 990); y2 = y1 - random.randint(330, 470)
        arrastar_xy(x, y1, x + random.randint(-15, 15), y2, passos=random.randint(10, 28))
    cron('ROLAGEM fim'); print('  [rolar_noticias] fim %s: %d videos de noticia vistos, %d pulados' % (datetime.now().strftime('%H:%M:%S'), n_ok, n_bad), flush=True)


def rolar(total=120):
    """Rolagem de feed com ritmo IRREGULAR (usuário 05/11: intervalo fixo = padrão robótico): pausas de 1,5 a 28 s (cauda longa),
    às vezes dois swipes seguidos, distância/velocidade/posição do swipe variáveis, às vezes volta um vídeo. Sem curtir nem tocar em nada."""
    if os.environ.get('NOTICIAS', '1') == '1': return rolar_noticias(int(total) if total else 300)   # (usuario 21/11) so noticias, relogio real, sem like
    import random
    _t_ini = time.time()
    _lk = os.environ.get('LIKES', 'rand')   # (16/11) padrao agora = 5-8 likes (rolagem chamada fora do bloco_run saiu SEM like)
    NL = random.randint(5, 8) if _lk == 'rand' else int(_lk)   # (usuario 15/11 noite) 5 a 8 likes DISTRIBUIDOS ao longo da rolagem (LIKES=rand)
    t0 = time.time(); _marc = sorted(total * (0.07 + 0.86 * (i + random.uniform(0.15, 0.85)) / NL) for i in range(NL)) if NL else []; _il = 0; _salvam = set(random.sample(range(len(_marc)), min(3, len(_marc))))   # (usuario 15/11) dos 5-8 likes, 3 tambem SALVAM   # (usuario 14/11) NL likes ESPACADOS (viagens/politica longo)
    _full = False; _ck = time.time() + random.uniform(120, 180)
    while time.time() - t0 < total or (_il < len(_marc) and time.time() - _t_ini < total * 2.5):   # (16/11) nao termina com likes pendentes (teto 2,5x)
        if time.time() - _t_ini >= float(os.environ.get('ROLAGEM_MAX_S', '360')): print('  [rolar] TETO 9 min atingido -> encerra', flush=True); break   # (usuario 18/11) rolagem apos publicar NUNCA passa de 9 min (conta Nikolas rolou 15)
        if _il < len(_marc) and time.time() - t0 >= _marc[_il]:
            _ti = time.time(); curtir_seguindo(_il, len(_marc), _il in _salvam); _il += 1; t0 += time.time() - _ti   # o tempo dos likes nao come a rolagem
        if os.environ.get('CHECKIN', '0') == '1' and time.time() >= _ck:   # (usuario 16/11) a cada 2-3 min a rolagem PEDE AUTORIZACAO do Code (fiscaliza): print + pausa ate RETOMAR
            _ti = time.time(); print('CHECKIN rolagem %ds likes=%d/%d' % (time.time() - _t_ini, _il, len(_marc)), flush=True)
            pausa_para_code('CHECKIN rolagem: Code OLHA o print (feed certo? sem live/novela/anuncio/foto?) e cria RETOMAR p/ continuar (auto-continua em 75 s)', espera=75)   # (18/11) nao trava mais a rolagem
            if DESLIGAR_PEDIDO[0]: break
            t0 += time.time() - _ti; _ck = time.time() + random.uniform(120, 180)
        if os.environ.get('CASA') == '1': _fim_se_desligado(); cede_ao_usuario()   # (12/11) nao briga com o mouse do usuario
        if os.environ.get('CASA') == '1' and curtido(): espera_fim_video()   # (12/11 usuario) like no modo CASA = espera o video acabar
        fecha_comentarios()   # (18/11) script ficava preso nos comentarios
        x = random.randint(1070, 1150); y1 = random.randint(880, 990); y2 = y1 - random.randint(330, 470)
        arrastar_xy(x, y1, x + random.randint(-15, 15), y2, passos=random.randint(10, 28))
        if random.random() < 0.04:
            time.sleep(random.uniform(0.6, 1.5)); arrastar_xy(x, y1, x, y2, passos=random.randint(10, 20))  # passa direto
        if random.random() < 0.07:
            time.sleep(random.uniform(1, 3)); arrastar_xy(x, y2, x, y1 + 40, passos=random.randint(12, 24))  # volta um vídeo
        # REGRA 36 (usuario 12/11) ROLAGEM HUMANA: as vezes rola e PARA num video; as vezes rola 3, 4 a 6 vezes seguidas ate parar; tempo parado variavel (curto/longo)
        _rajada = random.choice([0, 0, 0, 1, 2, 3, 4, 5]) if os.environ.get('ROLAGEM_HUMANA', '1') == '1' else 0
        for _k in range(_rajada):
            time.sleep(random.uniform(0.5, 1.8)); y1 = random.randint(880, 990); arrastar_xy(x, y1, x + random.randint(-15, 15), y1 - random.randint(330, 470), passos=random.randint(10, 24))
            ULTIMA_ACAO[0] = time.time()
        pausa = min(40, random.lognormvariate(2.5, 0.55)) if random.random() < 0.7 else random.uniform(2, 6)
        if _rajada >= 2 and random.random() < 0.85: pausa = random.uniform(8, 35)   # (12/11 usuario) depois de rolar varias vezes, PARA num video (pausa mais longa)   # mistura: parada curta (2-6 s) ou longa (mediana ~12 s)  # (08/11 usuario: rolava rapido demais) mediana ~12 s; cauda ate 40
        _tv = tipo_video()   # (usuario 16/11) TODA parada olha a tela: anuncio = passa direto; jornalismo/noticias = para, watch time, like, as vezes salva
        if _tv in ('live', 'novela'):
            if _tv == 'novela': print('  [rolar] NOVELA/serie na tela -> passa/sai', flush=True)
            sai_da_live(); pausa = random.uniform(0.6, 1.2)
        elif _tv in ('anuncio', 'foto', 'mulher', 'entretenimento'): print('  [rolar] %s -> passa direto' % _tv.upper(), flush=True); pausa = random.uniform(0.6, 1.6)   # (usuario 18/11) so assiste POLITICA/JORNALISMO; (_tv in ('mulher', 'entretenimento') and nao_tenho_interesse()) and None
        elif not _full and time.time() - t0 > total * 0.4:   # (usuario 16/11) sentiu falta de assistir 1 video COMPLETO: garante pelo menos 1 por rolagem
            _ti = time.time(); print('  [rolar] assistindo 1 video completo', flush=True); espera_fim_video(150); _full = True; t0 += (time.time() - _ti) * 0.5
        elif _tv == 'noticia' or (_rajada >= 3 and random.random() < 0.65): _ti = time.time(); assiste_inteligente(); _full = True; t0 += (time.time() - _ti) * 0.5   # (usuario 15/11) varios swipes e PARA: se politico/longo, assiste mais
        _fim = min(time.time() + min(pausa, max(0.0, total - (time.time() - t0))), _t_ini + float(os.environ.get('ROLAGEM_MAX_S', '360')))
        while time.time() < _fim:      # (08/11) batimento durante a pausa: o vigia nunca desliga o celular enquanto a rolagem esta em andamento
            ULTIMA_ACAO[0] = time.time(); time.sleep(min(1.0, max(0.0, _fim - time.time())))
            if _il < len(_marc) and time.time() - t0 >= _marc[_il]:   # (16/11) like vence DURANTE a pausa (parado no video) -> curte agora; antes so checava 1x por ciclo e saiu 1 like de 7
                _ti = time.time(); curtir_seguindo(_il, len(_marc), _il in _salvam); _il += 1; t0 += time.time() - _ti; _fim += time.time() - _ti
    STATS['rolagem_s'] = int(time.time() - _t_ini); print('STATS ' + json.dumps(STATS), flush=True)   # (usuario 15/11) relatorio da rodada (bloco_run grava em relatorio_rodadas.csv)


def achar_icone(nome, regiao=None, minimo=0.68):
    """Procura ferramentas/icones/<nome>.png na tela (template matching MULTI-ESCALA: cada janela do MoreLogin renderiza um pouco diferente).
    Devolve (x, y) em coordenadas da tela ou levanta Parar."""
    import cv2
    regiao = regiao or _J(); _dx, _dy = _off()
    ic = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icones', nome + '.png'))
    im = np.asarray(ImageGrab.grab(bbox=regiao, all_screens=True).convert('RGB'))[:, :, ::-1].copy()
    melhor = (-1, None, None)
    for esc in (1.0, 0.95, 1.05, 0.9, 1.1):
        t = ic if esc == 1.0 else cv2.resize(ic, None, fx=esc, fy=esc)
        if t.shape[0] >= im.shape[0] or t.shape[1] >= im.shape[1]:
            continue
        r = cv2.matchTemplate(im, t, cv2.TM_CCOEFF_NORMED)
        _, v, _, p = cv2.minMaxLoc(r)
        if v > melhor[0]:
            melhor = (v, p, t.shape)
        if v >= 0.9:
            break
    v, p, sh = melhor
    if v < minimo:
        raise Parar(f'icone {nome} nao encontrado (melhor {v:.2f})')
    return regiao[0] - _dx + p[0] + sh[1] // 2, regiao[1] - _dy + p[1] + sh[0] // 2   # coordenadas em espaco de REFERENCIA


def clicar_icone(nome, **k):
    x, y = achar_icone(nome); return clicar(x, y, **k)


PAUSA = os.path.join(VIGIA, 'PAUSA.json'); RETOMAR = os.path.join(VIGIA, 'RETOMAR.txt'); DESLIGAR = os.path.join(VIGIA, 'DESLIGAR.txt')   # DESLIGAR.txt = o CODE decidiu desligar (usuario 16/11)
MISSAO = os.environ.get('MISSAO', '1') == '1'   # (usuario 16/11) MODO MISSAO: dificuldade > 2 min = PAUSA + sinal p/ o Code (sem limite de vezes, espera sem prazo); celular NUNCA desliga sozinho enquanto a missao nao acabar; so o Code desliga (DESLIGAR.txt). MISSAO=0 volta ao antigo
DESLIGAR_PEDIDO = [False]


def fecha_popups(rolagem=False):
    """(usuario 15/11 noite) BIBLIOTECA DE POP-UPS: clica nos botoes salvos em ferramentas/icones/popups/*.png (ex.: 'Agora nao', 'Entendi'). True se fechou algum."""
    import glob
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icones', 'popups', '*.png'))):
        n = os.path.splitext(os.path.basename(f))[0]
        try:
            x, y = achar_icone('popups/' + n, minimo=0.82); clicar(x, y, espera_mudar=False)
            try: open(os.path.join(VIGIA, 'popups_log.txt'), 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + 'fechou ' + n + chr(10))
            except Exception: pass
            time.sleep(0.8); return True
        except Parar:
            pass
    # (usuario 17/11) POP-UP DE PERMISSAO (contatos/localizacao/notificacoes): SEMPRE 'Nao permitir'/'Agora nao' (nunca aceitar permissao). Acha o botao por OCR de texto.
    try:
        import re as _re, rajada as _rj
        for _t, _x, _y in _rj.ocr():
            _k = _re.sub(r'[^a-z]', '', _t.lower())   # (23/11) 'tentarnovamente' = queda do MoreLogin: sempre clicar
            # (22/11) POP-UP NA ROLAGEM (post-it/aviso do TikTok parou o script): na rolagem aceita tambem rotulos NEUTROS de dispensar (nunca 'permitir/aceitar/ativar'); fora da rolagem so permissao
            if _k in ('naopermitir', 'nopermitir', 'agoranao', 'tentarnovamente') or (rolagem and _k in ('entendi', 'fechar', 'depois', 'maistarde', 'talvezdepois', 'naoobrigado', 'dispensar', 'pular', 'ok', 'cancelar', 'naoagora', 'agoranao')):
                clicar(_x, _y, espera_mudar=False)
                try: open(os.path.join(VIGIA, 'popups_log.txt'), 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + 'fechou (OCR) ' + _t + chr(10))
                except Exception: pass
                time.sleep(0.8); return True
    except Exception:
        pass
    return False


def pausa_para_code(motivo, espera=None):
    """(usuario 15/11 noite) PAUSA-E-PASSA: tela inesperada => NAO desliga; grava vigia/PAUSA.json + print, mantem o batimento (vigia nao mata) e espera o Code criar vigia/RETOMAR.txt
    (Code ve o print, clica, e retoma). Limite PAUSA_S (padrao 90 s; modo teste use 300): passou = False (o chamador levanta Parar como antes)."""
    if 'AUTORIZAR' in motivo and os.environ.get('AUTORIZA_DIRETO', '1') == '1':   # (usuario 20/11) TRAVAS REMOVIDAS: pausas AUTORIZAR 1/2 e 2/2 nao param mais o script (publica direto); se der ruim o Frente assume. AUTORIZA_DIRETO=0 volta a travar.
        print('AUTORIZAR sem trava (usuario 20/11):', motivo[:60], flush=True); return True
    espera = espera if espera is not None else int(os.environ.get('PAUSA_S', '0' if MISSAO else '90')); img = salvar('PAUSA_' + time.strftime('%H%M%S'))   # 0 = sem prazo (MISSAO)
    try: open(os.path.join(VIGIA, 'SINAIS.log'), 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S ') + 'PAUSA: ' + motivo + chr(10))
    except Exception: pass
    json.dump({'motivo': motivo, 'print': img, 'ts': time.time(), 'espera_s': espera}, open(PAUSA, 'w', encoding='utf-8'), ensure_ascii=False)
    if not any(k in motivo for k in ('CHECKIN', 'AUTORIZAR', 'CONFERIR')):   # (usuario 18/11) tela/erro inesperado = o SCRIPT CHAMA O FRENTE NA HORA (CHAMADO_FRENTE.txt); Frente assume com o celular LIGADO, resolve e devolve com pausa_code.py retomar
        try: open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'extrair', '_trabalho', 'CHAMADO_FRENTE.txt'), 'w', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S') + ' SCRIPT CHAMA O FRENTE (celular LIGADO; assumir e devolver com pausa_code.py retomar): ' + motivo + ' | print ' + str(img) + chr(10))
        except Exception: pass
    if os.environ.get('AUTO_AUTORIZA', '1') == '1' and 'AUTORIZAR' in motivo:   # (usuario 19/11) auto-autoriza quando a conferencia visual passa; senao espera o Code
        try:
            if '1/2' in motivo:
                import re as _re; _t = ler_texto(ImageGrab.grab(bbox=_J(), all_screens=True)); _n = _re.sub(r'[^a-z#]', '', _t.lower())
                if 'editarcapa' in _n and _n.count('#') >= 3 and 'rascunhos' in _n and 'publicar' in _n:
                    print('AUTO-AUTORIZADO 1/2 (capa+hashtags+Publicar visiveis)', flush=True); open(PAUSA, 'w').close(); os.remove(PAUSA); return True
            elif '2/2' in motivo:
                for _k in range(3):
                    try: _x, _y = achar_icone('icone_ia', minimo=0.68); break
                    except Exception: arrastar(1131, 700, 1000); time.sleep(1.2)
                else: _x = None
                if _x is not None and toggle_ligado(_x + 278, _y):
                    print('AUTO-AUTORIZADO 2/2 (IA ligada por cor)', flush=True)
                    try: os.remove(PAUSA)
                    except OSError: pass
                    return True
        except Exception as _e: print('auto-autoriza falhou:', str(_e)[:80], flush=True)
    try: os.remove(RETOMAR)
    except OSError: pass
    t = time.time()
    while espera == 0 or time.time() - t < espera:
        checa_stop(); ULTIMA_ACAO[0] = time.time()
        if os.path.exists(DESLIGAR):
            DESLIGAR_PEDIDO[0] = True
            try: os.remove(PAUSA)
            except OSError: pass
            return False
        if os.path.exists(RETOMAR):
            try: os.remove(RETOMAR); os.remove(PAUSA)
            except OSError: pass
            return True
        time.sleep(0.5)
    try: os.remove(PAUSA)
    except OSError: pass
    return False


def esperar_icone(nome, timeout=40, minimo=0.68, regiao=None):
    """Espera (poll 0,4 s) o icone aparecer e devolve (x, y); substitui sleeps fixos. No timeout: (PAUSA_CODE=1) pausa p/ o Code resolver ate 2x; senao levanta Parar.
    A cada ~2 s sem achar tenta fechar pop-ups conhecidos (biblioteca icones/popups)."""
    t = time.time(); pausas = 0; ult_pop = 0
    if MISSAO: timeout = min(timeout, 120)   # (usuario 16/11) nao achou em 2 min = pausa e chama o Code
    if nome == 'btn_video': timeout = 300   # (usuario 18/11) TikTok travado carregando a folha de compartilhar: 300 s e falha -> runner desliga/religa o celular e refaz o caminho (max 2x, depois pula); NAO pausa esperando o Frente
    while True:
        while time.time() - t < timeout:
            ULTIMA_ACAO[0] = time.time()   # (usuario 13/11) esperar infra lenta nao e inatividade: o timeout abaixo e quem limita
            try:
                return achar_icone(nome, regiao, minimo)
            except Parar:
                if reconectar():
                    continue
                _fb = {'btn_video': ('video', 450), 'btn_avancar': ('avancar', 0)}.get(nome)   # (18/11) icone nao casou (TikTok mudou o visual): acha o BOTAO pelo TEXTO por OCR
                if _fb and time.time() - t > 6:
                    try:
                        _c = [(_y, _x) for _t, _x, _y in _ocr_() if _t.strip().lower().replace('í', 'i').replace('á', 'a').replace('é', 'e').rstrip('.') in (_fb[0], _fb[0] + 's') and _y > _fb[1]]   # (18/11) limiar 900->450 (Nando 386 travou: 'Video' lido acima de 900); pega o MAIS BAIXO da tela (aba da folha de compartilhar)
                        if _c: _y, _x = max(_c); print('  [icone] %s por OCR de texto em (%d,%d)' % (nome, _x, _y), flush=True); return _x + 8, _y + 6
                    except Exception: pass
                if time.time() - ult_pop > 2.0:
                    ult_pop = time.time()
                    if fecha_popups(): t = time.time(); continue
                time.sleep(0.4)
        if nome == 'btn_video': raise Parar('TIKTOK_TRAVADO: btn_video nao apareceu em %ds (folha Compartilhe no TikTok carregando) -> desligar/religar e refazer' % timeout)
        if (os.environ.get('PAUSA_CODE') == '1' or MISSAO) and (pausas < 2 or MISSAO) and pausa_para_code(f'tela esperada ({nome}) nao apareceu em {timeout}s'):
            pausas += 1; t = time.time(); continue
        raise Parar(f'tela esperada ({nome}) nao apareceu em {timeout}s')


def duracao_rolagem():
    """segundos de rolagem por conta (usuario 05/11): 2-3 min (80%), 3-4 min (20%), valores quebrados/irregulares."""
    import random
    return 300  # (usuario 21/11) rolagem = 5 MINUTOS CRONOLOGICOS (relogio real de Brasilia), so noticias
    return random.uniform(420, 480)  # (usuario 16/11 noite) rolagem de 6 a 8 min depois de postar. antes ~10 min  # (usuario 15/11 noite) NOVA MODALIDADE (pacote simultaneo, celular ligado nao custa por minuto): rolagem de ~10 min. antes: uniform(60,120) # (AUSTRAL 11/11, usuario autorizou margem 1-2 min; conta a partir do Publicar/post visivel) piso 1:30 da regra; antes 90-150 # usuario 08/11 noite: MINIMO 1:30, MAXIMO 2:30 de rolagem. (antes 60-90) # usuario 06/11 (tarde): rolar 1:00 a 1:30 depois de upado e sair (teste para economizar dolar)


def reconectar():
    """Tela 'Desconectar / Tentar novamente' (queda por inatividade): clica no botao azul. Devolve True se clicou."""
    im = foto((1162 - 40, 938 - 6, 1162 + 40, 938 + 6)); a = np.asarray(im)  # cinza: botao azul-escuro sobre fundo claro
    g = ImageGrab.grab(bbox=_ofs((1130, 934, 1194, 942)), all_screens=True).convert('RGB'); px = np.asarray(g).reshape(-1, 3).mean(axis=0)
    if px[2] > 200 and px[0] < 130 and px[1] < 150:
        clicar(1162, 938, espera_mudar=False); time.sleep(8); return True
    return False


def toggle_ligado(x, y):
    """True se a chave (switch) em (x,y) esta ligada (trilho verde-agua a esquerda do botao)."""
    g = ImageGrab.grab(bbox=_ofs((x - 22, y - 3, x - 10, y + 3)), all_screens=True).convert('RGB')
    r, gg, b = np.asarray(g).reshape(-1, 3).mean(axis=0)
    if gg > 170 and b > 170 and r < 110: return True   # tema antigo: trilho verde-agua
    return bool(60 < gg < 205 and abs(r - b) < 18 and abs(gg - b) < 18)   # (16/11) era < 225: o trilho OFF (~218-226) dava FALSO 'ligado' -> Fagner postou SEM IA   # (AUSTRAL 11/11) TikTok novo: ON = trilho cinza-escuro (~190), OFF = cinza claro (~241)


_OCR = [None]


def ler_texto(img):
    """OCR local (RapidOCR) em uma imagem PIL/ndarray; devolve o texto junto."""
    if _OCR[0] is None:
        from rapidocr_onnxruntime import RapidOCR
        _OCR[0] = RapidOCR()
    r, _ = _OCR[0](np.asarray(img.convert('RGB')) if hasattr(img, 'convert') else img)
    return ' '.join(x[1] for x in (r or []))


def confere_nome_menu(nome_arquivo, regiao=None):
    _dx, _dy = _off(); regiao = regiao or (962 + _dx, 380 + _dy, 1300 + _dx, 450 + _dy)
    """Le o cabecalho do menu do Drive e confere se e o arquivo esperado; senao levanta Parar (nunca compartilhar arquivo errado)."""
    import difflib, re
    txt = ler_texto(ImageGrab.grab(bbox=regiao, all_screens=True))
    a = re.sub(r'[^a-z0-9]', '', os.path.splitext(nome_arquivo)[0].lower())
    b = re.sub(r'[^a-z0-9]', '', os.path.splitext(txt.lower())[0] if '.mp4' in txt.lower() else txt.lower())
    tok = re.sub(r'^[0-9]{2}', '', a)  # parte distintiva (ex.: real43), tolera lixo do OCR no prefixo 00_/01_
    if difflib.SequenceMatcher(None, a, b).ratio() < 0.75 and a not in b and not (len(tok) >= 5 and tok in b and not re.search(tok + r'[0-9]', b)):
        # (08/11) regiao fixa pode errar: guarda print p/ diagnostico e tenta a janela inteira do celular
        try:
            im = ImageGrab.grab(bbox=_J(), all_screens=True); im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', '_trabalho', 'falha_menu.png'))
            full = re.sub(r'[^a-z0-9]', '', ler_texto(im).lower())
            if a in full or (len(tok) >= 5 and tok in full): return txt
        except Exception: pass
        raise Parar(f'arquivo do menu ({txt!r}) nao e o esperado ({nome_arquivo})')
    return txt



def cancela_publico_controlado():
    """(usuario 19/11) NUNCA clicar em 'Controles do publico' / 'publico controlado': opcao SEMPRE DESLIGADA. Se o aviso 'Voce sinalizou este video como publico controlado' aparecer, clica em CANCELAR. Devolve True se cancelou."""
    try:
        import re as _re
        t = _re.sub(r'[^a-z]', '', ler_texto(ImageGrab.grab(bbox=_J(), all_screens=True)).lower())
        if 'publicocontrolado' in t or 'sinalizouestevideo' in t:
            clicar(1064, 801, espera_mudar=False); time.sleep(1.2); print('AVISO publico controlado -> CANCELAR clicado', flush=True); return True
    except Exception as e:
        print('cancela_publico_controlado falhou:', str(e)[:80], flush=True)
    return False


def rolar_roda(passos=3, sentido=1):
    """(23/11 usuario) ROLAR MENU/SHEET COM A RODA DO MOUSE: o arrastar nao rola o sheet 'Mais opcoes' na janela flutuante do celular (falha 'IA/HQ nao achados', Limeira real9994). sentido +1 = rola para BAIXO (conteudo sobe), -1 = para CIMA. Cada passo = 1 clique de roda (120)."""
    import ctypes as _c
    class _R(_c.Structure): _fields_ = [('l', _c.c_long), ('t', _c.c_long), ('r', _c.c_long), ('b', _c.c_long)]
    alvo = []
    CBF = _c.WINFUNCTYPE(_c.c_bool, _c.c_void_p, _c.c_void_p)
    def _f(h, l):
        n = _c.windll.user32.GetWindowTextLengthW(h)
        if n and _c.windll.user32.IsWindowVisible(h):
            b = _c.create_unicode_buffer(n + 1); _c.windll.user32.GetWindowTextW(h, b, n + 1)
            if 'AMIGO.SECRET' in b.value.upper(): alvo.append(h)
        return True
    _c.windll.user32.EnumWindows(CBF(_f), 0)
    if not alvo: return False
    r = _R(); _c.windll.user32.GetWindowRect(alvo[0], _c.byref(r))
    x = int(r.l + (r.r - r.l) * 0.45); y = int(r.t + (r.b - r.t) * 0.62)
    ULTIMA_ACAO[0] = time.time(); u.SetCursorPos(x, y); time.sleep(0.25)
    for _ in range(max(1, int(passos))):
        u.mouse_event(0x0800, 0, 0, (-120 if sentido > 0 else 120) & 0xFFFFFFFF, 0); time.sleep(0.2)
    time.sleep(0.6); return True
