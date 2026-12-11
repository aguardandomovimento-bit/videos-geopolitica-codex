"""(ZEFIRO 11/11) Folha de amostras das variantes de animacao do mapa. uso: python ferramentas\\amostra_variantes.py [lugar=KREMLIN] [n=24] -> extrair\\_trabalho\\amostra_variantes.png
v embaralhado (v = i*2749 % 17280) para variar TODAS as dimensoes entre amostras vizinhas."""
import os, sys, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
NODE = os.path.join(os.environ.get('ProgramFiles', r'C:\Program Files'), 'nodejs', 'node.exe')
n = int(sys.argv[2]) if len(sys.argv) > 2 else 24
ESTILOS = ['ondas', 'silhueta', 'rota', 'bandeirafull', 'linhas', 'manchete', 'conexao', 'bandeira']
os.makedirs('extrair/_trabalho/amostras', exist_ok=True)
env = dict(os.environ, PATH=os.path.dirname(NODE) + os.pathsep + os.environ['PATH'])
for i in range(n):
    v = (i * 2749 + 11) % 17280; est = ESTILOS[i % 8]
    par = [dict(t=0.1, t0=0.1, lon=37.6, lat=55.7, z=4.5, rotulo='KREMLIN', destaque=[], flag='ru', estilo=est, v=v, forma=['Russia'], de=[-77, 38.9], hist=[[-77, 38.9]])]
    pj = os.path.abspath(f'extrair/_trabalho/amostras/p{i}.json'); json.dump(dict(duracaoS=5, paradas=par, globo=False), open(pj, 'w'))
    out = os.path.abspath(f'extrair/_trabalho/amostras/a{i:02d}.png')
    r = subprocess.run([NODE, os.path.join('node_modules', '@remotion', 'cli', 'remotion-cli.js'), 'still', 'src/index.ts', 'MapaViagem', out, '--frame=50', f'--props={pj}', '--log=error'], cwd='animacoes', env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(i, est, v, 'ok' if os.path.exists(out) else (r.stdout + r.stderr)[-300:], flush=True)
cols = 8
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '1', '-i', 'extrair/_trabalho/amostras/a%02d.png', '-vf', f'scale=200:-1,tile={cols}x{(n + cols - 1) // cols}', '-frames:v', '1', 'extrair/_trabalho/amostra_variantes.png'])
