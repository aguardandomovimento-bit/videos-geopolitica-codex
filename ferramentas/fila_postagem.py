r"""(Opus 14/11) FILA DE POSTAGEM: le extrair\_trabalho\fila_postagem.txt (1 plano .json por linha, pode crescer enquanto roda), lanca um por vez pelo lanca_bloco.py
(modo viagens), espera o 'BLOCO COMPLETO' do log e nenhum celular ligado, intervalo de INT min entre celulares. Linha feita vira '#ok <plano>'. Log: fila_postagem.log
uso: python ferramentas\fila_postagem.py [INT_min=8]"""
import os, sys, time, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
import celular as c
F = 'extrair/_trabalho/fila_postagem.txt'; LOG = 'extrair/_trabalho/fila_postagem.log'; INT = float(sys.argv[1]) if len(sys.argv) > 1 else 8
PY = os.path.join(R, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
def log(m): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + m + '\n'); print(m, flush=True)
def ligado(): return [n for n, p in c.PERFIS.items() if c.status(p) == 4]
def rodando():   # bloco_run ativo (entre 2 contas o celular fica DESLIGADO 7-10 min: so 'ligado()' lancaria outro celular por cima)
    o = subprocess.run(['powershell', '-NoProfile', '-Command', "(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'bloco_run' -and $_.CommandLine -notmatch 'Get-CimInstance' }).Count"], capture_output=True, text=True).stdout.strip()
    return o not in ('', '0')
if rodando() or ligado():   # bloco lancado fora da fila: espera terminar + intervalo
    while ligado() or rodando(): time.sleep(20)
    time.sleep(__import__('random').uniform(*[float(x) for x in os.environ.get('ENTRE_CELULARES_MIN', '0.1,0.3').split(',')]) * 60)   # (usuario 15/11 noite) segue direto p/ o proximo celular apos a rolagem (ENTRE_CELULARES_MIN='10,15' volta ao antigo)
while True:
    L = [l.strip() for l in open(F, encoding='utf-8')] if os.path.exists(F) else []
    pend = [l for l in L if l and not l.startswith('#')]
    if not pend:
        if os.path.exists('extrair/_trabalho/fila_postagem.FIM'): log('FILA VAZIA e FIM pedido: encerrando'); break
        time.sleep(30); continue
    pl = pend[0]
    while ligado() or rodando(): time.sleep(20)
    for _t in range(4):   # (Opus 14/11) 11:31 a API do MoreLogin deu HTTP 400 passageiro no lanca_bloco: tenta de novo apos 60 s
        r = subprocess.run([PY, 'ferramentas/lanca_bloco.py', pl, '8', '--modo=viagens'], capture_output=True, text=True, encoding='utf-8', errors='replace')
        log(f'LANCA {pl}: ' + (r.stdout + r.stderr).strip().replace('\n', ' | ')[-300:])
        if r.returncode == 0 or 'HTTPError' not in (r.stdout + r.stderr): break
        time.sleep(60)
    if r.returncode != 0: log(f'RECUSADO {pl}: fila PARADA (Code confere)'); break
    lg = pl.replace('.json', '.log')
    while 'BLOCO COMPLETO' not in open(lg, encoding='utf-8', errors='replace').read(): time.sleep(20)
    fim = [l for l in open(lg, encoding='utf-8', errors='replace') if 'BLOCO COMPLETO' in l][-1].strip()
    log(f'FIM {pl}: {fim}')
    L = [l.strip() for l in open(F, encoding='utf-8')]; open(F, 'w', encoding='utf-8').write('\n'.join(('#ok ' + l) if l == pl else l for l in L) + '\n')
    if 'NAO POSTADOS' in fim: log('ATENCAO: conta nao postada -> fila PARADA (Code confere a tela)'); break
    while ligado(): time.sleep(20)
    time.sleep(__import__('random').uniform(*[float(x) for x in os.environ.get('ENTRE_CELULARES_MIN', '0.1,0.3').split(',')]) * 60)   # (usuario 15/11 noite) segue direto p/ o proximo celular apos a rolagem (ENTRE_CELULARES_MIN='10,15' volta ao antigo)
