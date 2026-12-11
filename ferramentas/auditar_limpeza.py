r"""Confere se videos ja postados (PASSAGEM_DA_FAIXA\REGISTRO_POSTADOS.csv) ainda existem em pastas de trabalho. So lista; nao move.
Uso: ferramentas\.venv-whisper\Scripts\python.exe ferramentas\auditar_limpeza.py"""
import os, csv, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = r'G:\Meu Drive'
pastas = [os.path.join(R, p) for p in ('refinamento', r'extrair\postar', 'videos_pra_postar')] + \
         [os.path.join(G, p) for p in ('postar', 'banco_prontos', 'refinamento', 'reservados', 'PDA', 'aprovados')]
cont = os.path.join(G, 'contas')
if os.path.isdir(cont):
    for c in os.listdir(cont):
        pastas.append(os.path.join(cont, c))
nomes = set()
for l in csv.DictReader(open(os.path.join(R, 'PASSAGEM_DA_FAIXA', 'REGISTRO_POSTADOS.csv'), encoding='utf-8'), delimiter=';'):
    nomes.add(l['video'].lower())
    m = re.search(r'lv_0_\d+', l['conta'])
    if m: nomes.add(m.group(0).lower())
achou = 0
for p in pastas:
    if not os.path.isdir(p): continue
    for f in os.listdir(p):
        b = os.path.splitext(f)[0].lower()
        if b in nomes or any(b.endswith('_' + n) or b == 'pda_' + n for n in nomes):
            print('RESIDUO:', os.path.join(p, f)); achou += 1
print('prontos locais:', len(os.listdir(os.path.join(R, 'refinamento'))), '| residuos de postados:', achou)
