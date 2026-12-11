r"""Auditor da lista de midias do Codex. Uso: python ferramentas\audita_codex.py <video>_midias.csv
Colunas (separador ;): ini_s;fim_s;tipo;arquivo_fonte;transicao_de_saida;efeito;animacao"""
import sys, csv, re, os, unicodedata


def n(s):
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in unicodedata.normalize('NFD', str(s).lower()) if unicodedata.category(c) != 'Mn'))


man = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'troca_frente_codex', 'MANUAL_DO_PRODUTOR_CODEX.md'), encoding='utf-8').read()
bloco = man.split('### LISTA DE TRANSICOES (CapCut do usuario)')[1].split('### EFEITOS DE VIDEO')[0]
VALID = {n(x) for x in re.split(r'[,.]\s*', bloco.replace('\n', ' ')) if x.strip()}
rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig'), delimiter=';'))
erros = []
if not rows:
    erros.append('lista vazia')
dur = max((float(r['fim_s'].replace(',', '.')) for r in rows), default=0)
if dur < 61:
    erros.append(f'duracao {dur:.1f} s < 61')
fontes = {}
for i, r in enumerate(rows, 2):
    t = r['tipo'].strip().lower(); f = n(r['arquivo_fonte'])
    if t in ('take', 'foto', 'broll') and f:
        if f in fontes:
            erros.append(f'linha {i}: fonte repetida {r["arquivo_fonte"]} (ja usada na linha {fontes[f]})')
        fontes[f] = i
trs = [r['transicao_de_saida'].strip() for r in rows[:-1]]
if any((not x) or n(x) in ('corte', 'cortesecco', 'nenhuma', 'nenhum', 'seco') for x in trs):
    erros.append('ha corte seco / transicao vazia (todo corte precisa de transicao do catalogo)')
ts = [n(x) for x in trs if x]
if len(ts) != len(set(ts)):
    erros.append('transicao repetida: ' + ', '.join(sorted({x for x in ts if ts.count(x) > 1})))
fora = [x for x in trs if x and n(x) not in VALID]
if fora:
    erros.append('transicao fora da lista: ' + ', '.join(fora[:8]))
if len(ts) < 25:
    erros.append(f'so {len(ts)} transicoes (minimo 25)')
pers = {n(r['arquivo_fonte']) for r in rows if r['tipo'].strip().lower() == 'take'}
if len(pers) < 12:
    erros.append(f'so {len(pers)} fontes distintas de take (minimo 12)')
cut = sum(1 for r in rows if r['tipo'].strip().lower() == 'cutout')
if cut < 3:
    erros.append(f'so {cut} cutouts (minimo 3)')
print('PASSA' if not erros else 'REPROVADO')
for e in erros:
    print(' -', e)
sys.exit(1 if erros else 0)
