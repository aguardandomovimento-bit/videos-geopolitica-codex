r"""GUARDA DE INATIVIDADE (usuario 18/11): celular MoreLogin ligado com a TELA PARADA por 3 min = powerOff sozinho. Vale o tempo todo, independente de runner/Code.
Sobe sozinho em celular.ligar(). Instancia unica (pid em extrair\_trabalho\guarda_inativo.pid). Ignora a barra de status (relogio). Log: extrair\_trabalho\guarda_inativo.log
uso: python guarda_inativo.py [segundos=180]"""
import os, sys, time, ctypes, json, subprocess
if os.environ.get("KEEP") == "1": sys.exit(0)   # (usuario 19/11) modo teste: NUNCA desligar o celular
R = r'C:\Users\namor\videos-geopolitica'; os.chdir(R); sys.path.insert(0, os.path.join(R, 'ferramentas'))
import numpy as np, celular as c
LIM = int(sys.argv[1]) if len(sys.argv) > 1 else 300; TETO = 600; t_esc = 0
PID = os.path.join(R, 'extrair', '_trabalho', 'guarda_inativo.pid'); LOG = os.path.join(R, 'extrair', '_trabalho', 'guarda_inativo.log')
def vivo(p):
    h = ctypes.windll.kernel32.OpenProcess(0x1000, 0, p)
    if not h: return False
    ctypes.windll.kernel32.CloseHandle(h); return True
try:
    ant = int(open(PID).read().strip())
    if ant != os.getpid() and vivo(ant): sys.exit(0)
except Exception: pass
open(PID, 'w').write(str(os.getpid()))
def log(m): open(LOG, 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S ') + m + '\n')
def quadro():
    j = c._J(); im = c.ImageGrab.grab(bbox=(j[0], j[1] + 70, j[2], j[3]), all_screens=True).convert('L').resize((48, 80))
    return np.asarray(im, dtype=np.int16)
log(f'guarda iniciado (limite {LIM}s)')
ref = None; t0 = time.time(); prev = None; escalado = False; EST = os.path.join(R, 'extrair', '_trabalho', 'celular_estado.log')
while True:
    try:
        lig = [n for n, p in c.PERFIS.items() if c.status(p) == 4]
        if prev is not None and set(lig) != set(prev):   # (usuario 18/11) o Frente nao via o usuario desligar o celular: toda mudanca de estado vira linha p/ o Monitor
            for n in set(lig) - set(prev): open(EST, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + 'CELULAR LIGOU: ' + n + chr(10))
            for n in set(prev) - set(lig): open(EST, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + 'CELULAR DESLIGOU: ' + n + ' (usuario/guarda/outro; se foi o usuario, ele assumiu ou terminou)' + chr(10))
        prev = lig
        if not lig: ref = None; t0 = time.time(); time.sleep(15); continue
        _pj = os.path.join(c.VIGIA, 'PAUSA.json')
        if os.path.exists(_pj) and time.time() - os.path.getmtime(_pj) < 120: t0 = time.time()   # (18/11) pausa pendente (Frente decidindo) nao conta como inatividade
        q = quadro()
        if ref is None or np.abs(q - ref).mean() > 2.0: ref = q; t0 = time.time(); escalado = False
        if time.time() - t0 >= LIM and not escalado:   # (usuario 18/11) 2 min parado: a guarda NAO desliga mais; ESCALA: Codex diagnostica -> chama o Frente -> Frente resolve e manda REATIVAR
            escalado = True; t_esc = time.time()
            try:
                tela = ' | '.join(t for t, x, y in __import__('rajada').ocr())[:900]
            except Exception: tela = '(sem OCR)'
            json.dump({'ts': time.strftime('%d/%m %H:%M:%S'), 'celulares': lig, 'inativo_s': LIM, 'tela_ocr': tela}, open(os.path.join(R, 'extrair', '_trabalho', 'ESCALADA.json'), 'w', encoding='utf-8'), ensure_ascii=False)
            log(f'INATIVO {LIM}s: celular(es) {", ".join(lig)} LIGADO(S) e parado(s) -> ESCALADA (guarda nao desliga): chamando o Codex')
            open(os.path.join(R, 'extrair', '_trabalho', 'escalada.log'), 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + 'ESCALADA: celular ' + ', '.join(lig) + ' parado ' + str(LIM) + 's. Codex chamado; aguardando CHAMADO_FRENTE.txt' + chr(10))
            if os.path.exists(os.path.join(R, 'extrair', '_trabalho', 'SEM_MATUTO.txt')):   # (usuario 18/11) sem Matuto por enquanto: a guarda chama so o Frente
                open(os.path.join(R, 'extrair', '_trabalho', 'CHAMADO_FRENTE.txt'), 'w', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S') + ' ESCALADA (sem Matuto): celular ' + ', '.join(lig) + ' parado ' + str(LIM) + 's. Tela: ' + tela + chr(10))
            else:
                try: subprocess.Popen([r'C:\Users\namor\AppData\Local\Programs\OpenAI\Codex\bin\codex.exe', 'exec', '-s', 'danger-full-access', '--skip-git-repo-check', '-m', 'gpt-6.2-sol', '-c', 'model_reasoning_effort=high', '-C', R, '-'], stdin=open(os.path.join(R, 'ferramentas', 'prompt_escalada.txt'), encoding='utf-8'), stdout=open(os.path.join(R, 'extrair', '_trabalho', 'escalada_codex.out'), 'w'), stderr=subprocess.STDOUT, creationflags=0x08000000)
                except Exception as e: log('nao consegui chamar o Codex: ' + str(e)[:100]); open(os.path.join(R, 'extrair', '_trabalho', 'CHAMADO_FRENTE.txt'), 'w', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S') + ' ESCALADA direta (Codex indisponivel): celular ' + ', '.join(lig) + ' parado. Tela: ' + tela)
        if escalado and time.time() - t_esc >= TETO:   # (usuario 18/11) sem limite nao: o MoreLogin desliga por inatividade longa; ninguem resolveu em TETO s apos a escalada -> a guarda desliga
            for n in lig: c.desligar(c.PERFIS[n])
            log(f'ESCALADA sem solucao em {TETO}s: celular(es) {", ".join(lig)} DESLIGADO(S) (teto)'); open(os.path.join(R, 'extrair', '_trabalho', 'VISAO_PENDENTE.txt'), 'w').write(time.strftime('%d/%m %H:%M:%S') + ' guarda desligou apos escalada sem solucao: Frente roda VISAO' + chr(10)); escalado = False; ref = None; t0 = time.time()
    except Exception as e: log('erro: ' + str(e)[:120])
    time.sleep(10)
