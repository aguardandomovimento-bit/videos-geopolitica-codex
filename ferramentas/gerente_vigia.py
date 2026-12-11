r"""GERENTE-VIGIA (usuario 17/11, 'o script ficou esperando o Code e o Code nao falou com ele'): liga o script de postagem ao FRENTE em tempo real.
Cada linha impressa = 1 evento que chega ao Frente (Monitor). Emite: PAUSA (script esperando o Code; com print), FALHA/STOP (SINAIS.log), CHECKIN a cada 2 min (hora real,
perfil, ultima linha do log do plano, print mais recente) e ESTAGNADO (tela quase igual por >= 3 min sem pausa = travou). Cada evento traz a HORA REAL e o caminho do print.
uso: python ferramentas\gerente_vigia.py <log_do_plano>"""
import os, sys, time, glob, json
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
LOGP = sys.argv[1]; SIN = r'G:\Meu Drive\vigia\SINAIS.log'; PJ = r'G:\Meu Drive\vigia\PAUSA.json'; REP = 'extrair/_trabalho/relatorio_min'
def hms(): return time.strftime('%H:%M:%S')
def vec(f):
    try: return list(Image.open(f).convert('L').resize((16, 28)).getdata())
    except Exception: return None
def ultimo_print():
    fs = sorted(glob.glob(REP + '/*.jpg'), key=os.path.getmtime); return fs[-1] if fs else None
def ult_log():
    try: L = [l.strip() for l in open(LOGP, encoding='utf-8', errors='replace') if l.strip() and 'SyntaxWarning' not in l and 'open(' not in l]; return L[-1][:140] if L else ''
    except Exception: return ''
nsin = os.path.getsize(SIN) if os.path.exists(SIN) else 0; mp = os.path.getmtime(PJ) if os.path.exists(PJ) else 0
t_ck = time.time(); ref = None; t_ref = time.time(); aviso_est = 0
print(f'{hms()} VIGIA ligado; plano {os.path.basename(LOGP)}', flush=True)
while True:
    time.sleep(4)
    if os.path.exists(SIN) and os.path.getsize(SIN) > nsin:
        with open(SIN, encoding='utf-8', errors='replace') as f: f.seek(nsin); novo = f.read(); nsin = os.path.getsize(SIN)
        for l in novo.splitlines():
            if any(k in l for k in ('PAUSA', 'FALHA', 'STOP', 'DESLIG')): print(f'{hms()} SINAL: {l[:260]}', flush=True)
    if os.path.exists(PJ) and os.path.getmtime(PJ) > mp:
        mp = os.path.getmtime(PJ); pn = sorted(glob.glob(r'G:\Meu Drive\vigia\PAUSA_*.png'), key=os.path.getmtime); print(f'{hms()} >>> PAUSA ESPERANDO O FRENTE: print {pn[-1] if pn else "?"} (olhar e criar RETOMAR em <1 min)', flush=True)
    pr = ultimo_print()
    if pr:
        v = vec(pr)
        if v and ref and sum(abs(a - b) for a, b in zip(v, ref)) / len(v) > 6: ref = v; t_ref = time.time(); aviso_est = 0
        elif v and not ref: ref = v; t_ref = time.time()
        if time.time() - t_ref >= 180 and time.time() - aviso_est >= 180: aviso_est = time.time(); print(f'{hms()} ESTAGNADO: tela quase igual ha {int((time.time() - t_ref) / 60)} min | {ult_log()} | print {pr}', flush=True)
    if time.time() - t_ck >= 120: t_ck = time.time(); print(f'{hms()} CHECKIN | {ult_log()} | print {os.path.basename(pr) if pr else "-"}', flush=True)
