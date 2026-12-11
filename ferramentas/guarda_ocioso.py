r"""(usuario 27/11 11:45) GUARDA DE CELULAR OCIOSO: o celular NUNCA fica ligado a toa.
Roda em segundo plano (independe do Frente conseguir rodar comandos): a cada 30 s olha a API do MoreLogin; se houver celular ligado
e NENHUM processo de postagem vivo (lanca_bloco/bloco_run/rajada_tudo/posta_um) por 180 s seguidos, DESLIGA esse celular e registra.
Excecao: extrair\_trabalho\USUARIO_ASSUMIU.txt (usuario mexendo). Log: extrair\_trabalho\guarda_ocioso.log
Tambem: 2+ celulares ligados = desliga na hora os que nao sao do post atual.
Uso: python ferramentas\guarda_ocioso.py   (deixar rodando; um so: lock em extrair\_trabalho\guarda_ocioso.lock)"""
import os, sys, time, subprocess
R = r'C:\Users\namor\videos-geopolitica'; T = os.path.join(R, 'extrair', '_trabalho'); sys.path.insert(0, os.path.join(R, 'ferramentas'))
os.chdir(os.path.join(R, 'ferramentas'))
import celular as c
LIM = int(os.environ.get('OCIOSO_S', '180')); LOG = os.path.join(T, 'guarda_ocioso.log'); LOCK = os.path.join(T, 'guarda_ocioso.lock')
def log(m): open(LOG, 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S ') + m + '\n')
def post_vivo():
    o = subprocess.run(['powershell', '-NoProfile', '-Command', "(Get-CimInstance Win32_Process | Where-Object {$_.CommandLine -match 'lanca_bloco|bloco_run|rajada_tudo|posta_um'} | Measure-Object).Count"], capture_output=True, text=True, creationflags=0x08000000).stdout.strip()
    try: return int(o) > 0
    except ValueError: return True
try:
    if os.path.exists(LOCK) and time.time() - os.path.getmtime(LOCK) < 90: sys.exit('ja ha um guarda rodando')
except OSError: pass
log('guarda iniciado (limite %d s)' % LIM); ocioso = {}
while True:
    open(LOCK, 'w').write(str(os.getpid()))
    try:
        on = [k for k, v in c.PERFIS.items() if c.status(v) == 4]
        if len(on) > 1:   # (usuario 27/11) NUNCA 2 celulares: fica so o do post atual (ultimo plano_um_*.json); os outros desligam na hora
            import glob, json
            try: atual = json.load(open(max(glob.glob(os.path.join(T, 'plano_um_real*.json')), key=os.path.getmtime), encoding='utf-8'))[0]['perfil']
            except Exception: atual = None
            for k in on:
                if k != atual: c.desligar(c.PERFIS[k]); log(f'DESLIGOU {k}: 2 celulares ligados (atual={atual})')
            on = [k for k in on if k == atual]
        if not on or os.path.exists(os.path.join(T, 'USUARIO_ASSUMIU.txt')) or post_vivo(): ocioso = {}
        else:
            for k in on:
                ocioso.setdefault(k, time.time())
                if time.time() - ocioso[k] >= LIM:
                    c.desligar(c.PERFIS[k]); log(f'DESLIGOU {k}: ligado sem postagem viva ha {int(time.time() - ocioso[k])} s'); ocioso.pop(k, None)
            ocioso = {k: t for k, t in ocioso.items() if k in on}
    except Exception as e: log('erro ' + repr(e)[:200])
    time.sleep(30)
