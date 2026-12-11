r"""Marca os itens MANUAIS (M1-M8) do extrair\_trabalho\checklist_realN.md depois de o Code OLHAR a folha qc_realN.jpg.
uso: python ferramentas\marca_checklist.py realN "M1 OK: hook Lula grande" "M2 ALERTA: jornalista aos 32 s" "M5 FALHA: ... -> CONSERTADO: ..."
Status: OK | ALERTA (defeito tolerado, vai no relato ao usuario) | FALHA (bloqueia o portao ate ter '-> CONSERTADO')."""
import sys, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
nome = sys.argv[1] if sys.argv[1].startswith('real') else 'real' + sys.argv[1]
p = f'extrair/_trabalho/checklist_{nome}.md'; L = open(p, encoding='utf-8').read().splitlines()
for arg in sys.argv[2:]:
    m = re.match(r'(M\d+) (OK|ALERTA|FALHA)\b:?\s*(.*)', arg)
    if not m: print('ignorado (formato "M1 OK: evidencia"):', arg); continue
    for i, l in enumerate(L):
        if re.match(rf'- \[( |x|X)\] {m.group(1)}\b', l): L[i] = f'- [x] {m.group(1)} {m.group(2)}: {m.group(3)}'
open(p, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print(nome, 'pendentes:', [l[6:9] for l in L if l.startswith('- [ ] M')] or 'nenhum')
