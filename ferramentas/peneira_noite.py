r"""PENEIRA DA NOITE (PRIORIDADE do usuario 17/11): na madrugada, peneira o BANCO NOVO inteiro e tira o lixo com ALTA PROBABILIDADE ('pode apagar sem do'), sempre com RELATORIO ao usuario.
Responsavel: AVIAOZINHO (nivel 2). Agendada 03:00 (Windows Task Scheduler 'PeneiraNoite'). Manual: python ferramentas\peneira_noite.py [--simula] [pasta ...]
O que faz:
 1. Confere a RAM (abre mao se < 8 GB livres) e que nao ha producao em render.
 2. Roda peneira_banco.py em TODAS as pastas de banco_novo (takes).
 3. APLICA (move p/ _lixo\banco_peneira_<data>\<pasta>\, com manifesto) so o que e CERTEZA: DUPLICATA, CORROMPIDO, PRETO_E_BRANCO, ESCURA, CURTA, BORRADA com nitidez < 12 (limite de certeza; o relatorio normal marca < 25). NAO aplica FONTE_EXCESSO (so relatorio, mexe na variedade). Poupa clipes do usuario (_up-) exceto corrompidos, e takes usados por videos protegidos (PDA/em producao).
 4. Purga do _lixo as peneiras com mais de 3 dias (apagar de vez).
 5. Escreve extrair\_relatorio_banco_<data>.txt: o que saiu, SAUDE por personagem (takes, fontes distintas, % ja usado, fotos, maior fonte) e onde MELHORAR/ENXUGAR. O Frente repassa ao usuario.
banco\ (antigo), clipes_originais, Drive e fotos NAO sao tocados (fotos: so relatorio via aviaozinho.py fotos)."""
import os, sys, re, csv, glob, time, shutil, subprocess, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
SIM = '--simula' in sys.argv; D = time.strftime('%Y-%m-%d')
import hardware
t, livre, _ = hardware.ram()
if livre < 8 and not SIM: print(f'RAM livre {livre:.1f} GB < 8: peneira adiada'); sys.exit(0)
LOG = f'extrair/_relatorio_banco_{D}.txt'
inicio = time.time()
PASTAS = [a for a in sys.argv[1:] if not a.startswith('--')]   # opcional: so estas pastas (teste)
subprocess.run([sys.executable, '-W', 'ignore', 'ferramentas/peneira_banco.py'] + PASTAS, capture_output=True)   # gera extrair\_trabalho\peneira\PENEIRA_<D>.csv
csvp = f'extrair/_trabalho/peneira/PENEIRA_{D}.csv'
if not os.path.exists(csvp): print('sem CSV da peneira'); sys.exit(1)
PROT = hardware.protegidos(); usadosprot = set()
for n in PROT:
    lf = f'extrair/_trabalho/real{n}_log.txt'
    if os.path.exists(lf): usadosprot |= set(re.findall(r'[\w\-.]+?\.(?:mp4|jpg)', open(lf, encoding='utf-8', errors='ignore').read()))
CERTO = {'DUPLICATA', 'CORROMPIDO', 'PRETO_E_BRANCO', 'ESCURA', 'CURTA', 'BORRADA'}
mov = collections.Counter(); relat = collections.Counter(); dst0 = f'_lixo/banco_peneira_{D}'; manif = []
for r in csv.DictReader(open(csvp, encoding='utf-8'), delimiter=';'):
    p, a, m, det = r['pasta'], r['arquivo'], r['motivo'], r['detalhe']; relat[m] += 1
    if m not in CERTO: continue
    if m == 'BORRADA':
        x = re.search(r'nitidez ([\d.]+)', det)
        if not x or float(x.group(1)) >= 12: continue
    if '_up-' in a and m != 'CORROMPIDO': continue
    if a in usadosprot: continue
    src = f'banco_novo/{p}/{a}'
    if not os.path.exists(src): continue
    if not SIM:
        os.makedirs(f'{dst0}/{p}', exist_ok=True); shutil.move(src, f'{dst0}/{p}/{a}')
    mov[m] += 1; manif.append(f'{p};{a};{m};{det}')
if not SIM and manif: open(f'{dst0}/MANIFESTO.csv', 'w', encoding='utf-8').write('pasta;arquivo;motivo;detalhe\n' + '\n'.join(manif) + '\n')
purga = 0
if not SIM:
    for d in glob.glob('_lixo/banco_peneira_*'):
        if time.time() - os.path.getmtime(d) > 3 * 86400: shutil.rmtree(d, ignore_errors=True); purga += 1
# saude por personagem
from contencao import fonte
import ranking_banco
uso = collections.Counter()
if os.path.exists('extrair/_uso_banco.csv'):
    for r in csv.DictReader(open('extrair/_uso_banco.csv', encoding='utf-8'), delimiter=';'): uso[r['arquivo']] += 1
L = [f'RELATORIO DO BANCO {D} (peneira da noite{" SIMULADA" if SIM else ""}; {time.time() - inicio:.0f} s)', f'Marcados pela peneira: ' + ', '.join(f'{k} {v}' for k, v in relat.most_common()), f'APAGADOS/movidos agora (certeza): ' + (', '.join(f'{k} {v}' for k, v in mov.most_common()) or 'nenhum') + f' = {sum(mov.values())} takes -> {dst0} (purga automatica em 3 dias; {purga} peneiras antigas apagadas)', 'FONTE_EXCESSO NAO aplicado (so relatorio: mexe na variedade).', '', 'SAUDE POR PERSONAGEM (takes | fontes distintas | maior fonte | % ja usado | fotos):']
fraco = []
for p, _t, _f in ranking_banco.ranking():
    fs = [f for f in glob.glob(f'banco_novo/{p}/*.mp4') if '_zi' not in f]
    if not fs: continue
    src = collections.Counter(fonte(os.path.basename(f)) for f in fs); top = src.most_common(1)[0][1]
    us = sum(1 for f in fs if uso[os.path.basename(f)] > 0); fo = len(glob.glob(f'banco_novo/_fotos/{p}/_raw/*.jpg'))
    L.append(f'  {p:12s} {len(fs):4d} | {len(src):3d} fontes | maior {top:3d} | {100 * us // len(fs):3d}% usado | {fo:3d} fotos')
    if len(fs) < 80 or top > 0.35 * len(fs) or us / len(fs) > 0.4 or fo < 25: fraco.append(f'{p} ({len(fs)} takes, {len(src)} fontes, maior fonte {top}, {100 * us // len(fs)}% usado, {fo} fotos)')
L += ['', 'PRECISAM MELHORAR (poucos takes/fotos, fonte concentrada ou muito usado): ' + '; '.join(fraco[:15])]
open(LOG, 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('\n'.join(L[:5])); print('relatorio:', LOG)
