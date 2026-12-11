r"""FISCAL DE 30 s (usuario 21/11): roda enquanto houver post. A cada 30 s (relogio real) imprime SO anomalias + marcos; o Frente (Monitor) age com autonomia total.
Uso: python ferramentas/fiscal30.py   (laco ate nao haver processo de postagem por 2 ciclos depois de ter havido)
Anomalias: processo sumiu, celular desligou, tela parada >= 90 s, A_CONFERIR/CHAMADO_FRENTE/PAUSA novos, log do plano sem linha nova, erro no log."""
import os, sys, time, glob, subprocess, hashlib
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
R = r'C:\Users\namor\videos-geopolitica'; T = os.path.join(R, 'extrair', '_trabalho'); sys.path.insert(0, os.path.join(R, 'ferramentas')); os.chdir(os.path.join(R, 'ferramentas'))
import celular as c
from PIL import ImageGrab
def vivos():
    o = subprocess.run(['powershell', '-NoProfile', '-Command', "(Get-CimInstance Win32_Process | Where-Object {$_.CommandLine -match 'bloco_ru[n]|rajada_tud[o]|lanca_bloc[o]'} | Measure-Object).Count"], capture_output=True, text=True).stdout.strip()
    return int(o or 0)
def _alerta(msg):   # (23/11) grava alerta que o hook Stop transforma em bloqueio ate o Frente olhar
    try: open(os.path.join(T, 'ALERTA_FRENTE.txt'), 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + msg + chr(10))
    except Exception: pass
def _empurra():   # (23/11) auto-recuperacao suave: 1 rolagem curta da roda (inofensiva em tela de edicao/feed); nunca clica
    try: c.rolar_roda(1, 1); print(time.strftime('%H:%M:%S'), 'AUTO: empurrao de roda na tela parada', flush=True)
    except Exception as _e: print('empurra falhou', str(_e)[:60], flush=True)
def mt(f): return os.path.getmtime(f) if os.path.exists(f) else 0
t0 = time.time(); ja_vi = False; zero = 0; ult_h = None; t_h = time.time(); lig_ant = None; base = {f: mt(os.path.join(T, f)) for f in ('A_CONFERIR.txt', 'CHAMADO_FRENTE.txt')}
print('FISCAL30 inicio', time.strftime('%H:%M:%S'), flush=True)
while True:
    time.sleep(30); h = time.strftime('%H:%M:%S'); n = vivos()
    if n: ja_vi = True; zero = 0
    else: zero += 1
    logs = sorted(glob.glob(os.path.join(T, 'plano_*.log')), key=os.path.getmtime)
    ult = open(logs[-1], encoding='utf-8', errors='ignore').read().strip().split(chr(10))[-1][:160] if logs else ''
    if ' OK ' in ult and 'CONSTATADO' in ult: print(h, 'MARCO POSTADO:', ult, flush=True)
    for f in ('A_CONFERIR.txt', 'CHAMADO_FRENTE.txt'):
        m = mt(os.path.join(T, f))
        if m > base[f]: base[f] = m; _alerta('novo em ' + f); print(h, 'ANOMALIA', f, 'novo:', open(os.path.join(T, f), encoding='utf-8', errors='ignore').read().strip().split(chr(10))[-1][:180], flush=True)
    if os.path.exists(r'G:\Meu Drive\vigia\PAUSA.json'): print(h, 'ANOMALIA PAUSA ativa', flush=True)
    try:
        lig = [k for k, v in c.PERFIS.items() if c.status(v) == 4]
        if ja_vi and n and not lig and lig_ant and not ('CONSTATADO' in (open(logs[-1], encoding='utf-8', errors='ignore').read()[-2500:].replace('NAO CONSTATADO','')) if logs else False):   # (25/11) post ja CONSTATADO + desligou = fim normal: NAO religar o celular (bug: religava o fla a cada minuto)
            print(h, 'ANOMALIA celular desligou com post em andamento (era %s) -> CONFERENCIA AO VIVO automatica' % lig_ant, flush=True)
            for _pf in (lig_ant if isinstance(lig_ant, (list, tuple, set)) else [lig_ant]):   # (usuario 23/11) assume na hora: liga, Tentar novamente, Perfil, OCR (prints/logs atrasados)
                try:
                    _r = subprocess.run([sys.executable, os.path.join(R, 'ferramentas', 'confere_aovivo.py'), str(_pf)], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=600)
                    for _l in (_r.stdout or '').splitlines():
                        if 'AOVIVO' in _l or 'DECISAO' in _l: print(_l[:400], flush=True)
                except Exception as _e: print(h, 'ANOMALIA conferencia ao vivo falhou', str(_e)[:80], flush=True)
        lig_ant = lig or lig_ant if n else None
        if lig:
            hh = hashlib.md5(ImageGrab.grab(bbox=c._J(), all_screens=True).resize((90, 160)).tobytes()).hexdigest()
            if hh == ult_h and time.time() - t_h >= 90 and 'rolar_noticias' not in open(logs[-1], encoding='utf-8', errors='ignore').read()[-600:] if logs else False: print(h, 'ANOMALIA tela parada %ds' % (time.time() - t_h), flush=True); t_h = time.time(); _alerta('tela parada >= 90 s'); _empurra()
            if hh != ult_h: ult_h = hh; t_h = time.time()
    except Exception as e: print(h, 'fiscal erro', str(e)[:60], flush=True)
    if ja_vi and n == 0 and zero >= 2: print(h, 'FIM: processos de postagem acabaram. ultima linha:', ult, flush=True); break
