"""Refaz bloco 2 (real14-27, real29) com a mesma semente do log, topo com rosto e zoom proporcional na tela dividida. Retoma pulando OK."""
import re, json, os, subprocess, shutil, sys
PY = sys.executable; ok = 'extrair/_trabalho/p24.log'; feitos = open(ok).read() if os.path.exists(ok) else ''
for l in open('ferramentas/_p22.sh', encoding='utf-8'):
    m = re.match(r'm (real\d+) (\S+) COMP=(\S+) \S+ \S+ (real\d+) (\S+) (\S+)', l)
    if not m: continue
    n, img, comp, _n, ini, _i = m.groups()
    if n not in 'real15 real16 real17 real18 real19 real23 real24 real25 real27'.split(): continue
    seed = json.loads(open(f'extrair/_trabalho/{n}_log.txt', encoding='utf-8').readline())['seed']
    for t in range(3):
        shutil.rmtree(f'extrair/_trabalho/sync_{n}', ignore_errors=True)
        r = subprocess.run([PY, 'ferramentas/montar_sync.py', n, ini, img, str(seed)], env={**os.environ, 'ESTILO': 'novo', 'TMAX': '0.30', 'FMAX': '3', 'COMP': comp}, capture_output=True, text=True)
        if r.returncode == 0: break
    open(ok, 'a').write(f"{n} {'OK' if r.returncode == 0 else 'ERRO ' + r.stdout[-150:] + r.stderr[-150:]} | {[x for x in r.stdout.splitlines() if 'topo' in x][-1:] }\n")
    if r.returncode == 0: shutil.copy(f'extrair/postar/{n}_v2.mp4', rf'G:\Meu Drive\PDA\{n}_v2.mp4')
open(ok, 'a').write('FIM\n')
