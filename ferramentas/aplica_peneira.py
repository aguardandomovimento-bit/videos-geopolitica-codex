r"""(usuario 19/11, ORDEM EXPRESSA) Aplica o CSV da peneira_banco.py: move o lixo do banco_novo para _lixo\banco_limpeza_<data>\<motivo>\<pasta>\ (NUNCA apaga) com manifesto => reversivel.
uso: python ferramentas\aplica_peneira.py <PENEIRA_data.csv> [--simula] | python ferramentas\aplica_peneira.py --desfaz <manifesto.csv>
Protege: qualquer arquivo referenciado em projetos do CapCut (draft_content.json) e pastas '_'. O usuario confere de manha e so entao manda esvaziar o _lixo."""
import os, sys, csv, re, glob, shutil, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); D = time.strftime('%Y-%m-%d')
if sys.argv[1] == '--desfaz':
    n = 0
    for r in csv.DictReader(open(sys.argv[2], encoding='utf-8'), delimiter=';'):
        if os.path.exists(r['destino']) and not os.path.exists(r['origem']): os.makedirs(os.path.dirname(r['origem']), exist_ok=True); shutil.move(r['destino'], r['origem']); n += 1
    print('restaurados', n); sys.exit()
simula = '--simula' in sys.argv; src = [a for a in sys.argv[1:] if not a.startswith('--')][0]
prot = set()
for dj in glob.glob(os.path.expandvars(r'%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\**\draft_content.json'), recursive=True):
    t = open(dj, encoding='utf-8', errors='ignore').read()
    for m in re.findall(r'banco_novo[\/]+[^"]+', t): prot.add(os.path.basename(m.replace(chr(92), '/')).lower())
dest = f'_lixo/banco_limpeza_{D}'; man = f'{dest}/manifesto_banco_{D}.csv'; os.makedirs(dest, exist_ok=True); cont = {}; pul = 0
novo = not os.path.exists(man); mf = open(man, 'a', encoding='utf-8', newline=''); w = csv.writer(mf, delimiter=';')
if novo: w.writerow(['origem', 'destino', 'motivo', 'detalhe'])
for r in csv.DictReader(open(src, encoding='utf-8'), delimiter=';'):
    o = f"banco_novo/{r['pasta']}/{r['arquivo']}"
    if not os.path.exists(o): continue
    if r['arquivo'].lower() in prot or r['pasta'].startswith('_'): pul += 1; continue
    d = f"{dest}/{r['motivo']}/{r['pasta']}/{r['arquivo']}"
    if not simula: os.makedirs(os.path.dirname(d), exist_ok=True); shutil.move(o, d); w.writerow([o, d, r['motivo'], r['detalhe']])
    cont[r['motivo']] = cont.get(r['motivo'], 0) + 1
print(('SIMULA ' if simula else 'MOVIDO ') + str(cont), '| protegidos/pulados', pul, '| manifesto', man)
