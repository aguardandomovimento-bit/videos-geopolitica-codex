r"""(12/11 noite, ordem do usuario na rua) ABASTECE O BANCO EM LOTE, 1x1: cada rodada baixa takes novos (pessoas pouco estocadas + b-roll de temas) e logo roda aposentar_banco.py
(1 MB novo = 1 MB antigo para _lixo\banco_antigo_aposentado, reversivel). Sequencial (nunca em paralelo com montagem), timeout por comando. Para: criar extrair\PARAR_LOTE.txt.
uso: ferramentas\.venv-whisper\Scripts\python.exe ferramentas\lote_atacado.py"""
import os, sys, time, subprocess, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = sys.executable; E = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'NVID': '2', 'MAXT': '8', 'SECAO': '*00:20-01:50', 'NBUSCA': '15', 'SEM_FOTOS': '1'}
PESSOAS = [('maduro', ['Nicolas Maduro discurso', 'Nicolas Maduro entrevista']), ('obama', ['Barack Obama speech', 'Barack Obama entrevista']),
           ('lula', ['Lula discurso 2026', 'Lula entrevista coletiva', 'Lula pronunciamento']), ('tarcisio', ['Tarcisio de Freitas entrevista', 'Tarcisio discurso']),
           ('alckmin', ['Geraldo Alckmin entrevista', 'Alckmin discurso']), ('bolsonaro', ['Jair Bolsonaro discurso', 'Bolsonaro entrevista']),
           ('trump', ['Donald Trump speech', 'Trump press conference']), ('moraes', ['Alexandre de Moraes sessao STF', 'Moraes discurso']),
           ('flavio', ['Flavio Bolsonaro entrevista', 'Flavio Bolsonaro discurso']), ('davi', ['Davi Alcolumbre discurso', 'Davi Alcolumbre sessao Senado'])]
BROLL = [('tanque', ['military tank convoy footage']), ('navio', ['warship navy aerial footage']), ('base_militar', ['military base soldiers footage']),
         ('cidades', ['city skyline drone 4k']), ('multidao', ['crowd protest street footage']), ('congresso', ['parliament congress building exterior']),
         ('tribunal', ['supreme court building exterior']), ('mansao', ['luxury mansion aerial drone']), ('bandeiras', ['national flag waving footage'])]
def run(args, tmo=900):
    try: return subprocess.run(args, env=E, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=tmo).returncode
    except subprocess.TimeoutExpired: print('  TIMEOUT', args[1:3], flush=True); return -1
def mb(): return sum(os.path.getsize(f) for f in glob.glob('banco_novo/*/*.mp4') if '_fontes' not in f and '_dedo' not in f) // 2**20
from concurrent.futures import ThreadPoolExecutor
PAR = int(os.environ.get('PARALELO', '4'))   # (12/11 noite, usuario: 'tenta agilizar') varias pessoas/temas baixam AO MESMO TEMPO (14 nucleos; sem montagem em curso); 1x1 roda ao fim de cada lote
def tarefa(t):
    tipo, nome, q = t
    if os.path.exists('extrair/PARAR_LOTE.txt'): return
    if tipo == 'p': r = run([PY, 'ferramentas/baixa_pessoas_yt.py', nome] + q)
    else: r = run([PY, 'ferramentas/baixa_broll_yt.py', nome] + q + ['--videos', '2', '--por-video', '8'])
    print(f'  {tipo} {nome}: rc={r}', flush=True)
SUF = ['', ' 2026', ' ao vivo', ' coletiva de imprensa', ' ultimas noticias', ' reuniao', ' viagem', ' pronunciamento oficial', ' evento', ' 2025']   # (12/11 noite) busca igual = mesmos videos ja baixados (rodada 2 deu +66 MB, rodada 3 deu 0): sufixo muda a cada rodada
ROD0 = int(os.environ.get('ROD0', '0')); rod = ROD0
while not os.path.exists('extrair/PARAR_LOTE.txt'):
    rod += 1; t0 = time.time(); m0 = mb(); print(f'=== RODADA {rod} {time.strftime("%H:%M")} banco_novo {m0} MB (paralelo {PAR})', flush=True)
    sf = SUF[rod % len(SUF)]; tarefas = [('p', p, [x + sf for x in b]) for p, b in PESSOAS] + [('b', t, [x + sf for x in q]) for t, q in BROLL]
    for k in range(0, len(tarefas), PAR):
        if os.path.exists('extrair/PARAR_LOTE.txt'): break
        with ThreadPoolExecutor(PAR) as ex: list(ex.map(tarefa, tarefas[k:k + PAR]))
        r = run([PY, 'ferramentas/aposentar_banco.py'], 300); print(f'  1x1 aposentar: rc={r} banco_novo {mb()} MB', flush=True)
    print(f'=== FIM RODADA {rod}: +{mb() - m0} MB em {time.time() - t0:.0f} s', flush=True)
print('PARADO por PARAR_LOTE.txt', flush=True)
