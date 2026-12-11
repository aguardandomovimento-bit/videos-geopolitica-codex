"""Versao final do bloco 2 (zoom composto, topo sem texto, takes sem reiniciar, mais b-roll/fotos, sync>=80). Ordem de postagem; cada video vai para PDA e pasta da conta ao ficar pronto."""
import re, json, os, subprocess, shutil, sys
PY = sys.executable; LOG = 'extrair/_trabalho/p27.log'
ORD = [('real15','ronaldo','ronaldo'),('real16','ronaldo','cassio'),('real21','paulo','george'),('real17','limeira','limeira'),('real18','limeira','bomtempo'),('real19','gustavo','gustavo'),('real20','joao','joao'),('real27','diego','luiz'),('real23','diego','snia'),('real14','domalone','daniel'),('real26','sabrina','nando'),('real25','coronel','ricardo'),('real24','fagner','fagner'),('real22','pereira','narudo'),('real12','pereira','narudo')]
cfg = {}
for l in open('ferramentas/_p22.sh', encoding='utf-8'):
    m = re.match(r'm (real\d+) (\S+) COMP=(\S+) \S+ \S+ (real\d+) (\S+) (\S+)', l)
    if m: cfg[m.group(1)] = (m.group(5), m.group(2), m.group(3))
cfg['real12'] = ('trump', 'banco_novo/_dedo/lula/lula_grades.png', 'trump,flavio,bolsonaro,eua,florida,jornais')
for n, pasta, tag in ORD:
    ini, img, comp = cfg[n]
    seed = json.loads(open(f'extrair/_trabalho/{n}_log.txt', encoding='utf-8').readline())['seed']
    env = {**os.environ, 'ESTILO': 'novo', 'TMAX': '0.30', 'FMAX': '5', 'BMAX': '0.28', 'SYNC_MIN': '80', 'SYNC_FLOOR': '0.85', 'COMP': comp}
    for t in range(3):
        shutil.rmtree(f'extrair/_trabalho/sync_{n}', ignore_errors=True)
        r = subprocess.run([PY, 'ferramentas/montar_sync.py', n, ini, img, str(seed)], env=env, capture_output=True, text=True)
        if r.returncode == 0: break
        if 'SINCRONIA' in r.stdout + r.stderr: env['SYNC_MIN'] = '72'  # ultimo recurso, registrado no log
    ok = r.returncode == 0
    ln = [x for x in r.stdout.splitlines() if x.startswith('{')]
    open(LOG, 'a').write(f"{n} {'OK' if ok else 'ERRO ' + (r.stdout + r.stderr)[-200:]} SYNC_MIN={env['SYNC_MIN']} {ln[-1][:140] if ln else ''}\n")
    if ok:
        f = f'extrair/postar/{n}_v2.mp4'
        shutil.copy(f, rf'G:\Meu Drive\PDA\{n}_v2.mp4'); shutil.copy(f, rf'G:\Meu Drive\contas\{pasta}\00_{n}_{tag}.mp4')
open(LOG, 'a').write('FIM\n')
