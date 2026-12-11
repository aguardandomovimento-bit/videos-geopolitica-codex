"""TAXA DE REPOSICAO 1x1 (usuario 07/11): para cada take NOVO adicionado ao banco_novo, tira 1 take do banco ANTIGO (banco\) -> _lixo\reposicao_<data>\ (REVERSIVEL, nunca apaga de vez).
uso (venv-whisper): python ferramentas\reposicao.py <n_novos> [--simular]
Escolhe os takes antigos MENOS usados em saida/extrair\historico_uso.csv? Nao ha uso confiavel: usa os MAIS ANTIGOS (data do arquivo), pulando banco\ganchos_aprovados.txt. Registra em banco\reposicao_log.csv."""
import os, sys, glob, shutil, time, csv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
n = int(sys.argv[1]); sim = '--simular' in sys.argv
prot = set(open('banco/ganchos_aprovados.txt', encoding='utf-8', errors='ignore').read().split()) if os.path.exists('banco/ganchos_aprovados.txt') else set()
fs = [f for f in glob.glob('banco/*/*.mp4') if os.path.basename(f)[:-4] not in prot]; fs.sort(key=os.path.getmtime)
dest = os.path.join('_lixo', 'reposicao_' + time.strftime('%d-%m')); os.makedirs(dest, exist_ok=True)
for f in fs[:n]:
    print(('SIMULA ' if sim else 'movido ') + f)
    if not sim:
        shutil.move(f, os.path.join(dest, os.path.basename(f)))
        with open('banco/reposicao_log.csv', 'a', newline='', encoding='utf-8') as g: csv.writer(g).writerow([time.strftime('%d/%m/%Y %H:%M'), f])
print('total antigos disponiveis', len(fs))
