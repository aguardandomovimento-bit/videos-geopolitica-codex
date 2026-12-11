r"""(Opus 14/11) Marca os itens MANUAIS M1-M8 no checklist_realN.md DEPOIS de o Code olhar a folha qc_realN.jpg.
uso: python ferramentas\marca_m.py realN "M1=evidencia" "M2=FALHA: o que -> CONSERTADO: como" ...   (item sem argumento fica [ ] = portao bloqueia)"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
n = sys.argv[1]; f = f'extrair/_trabalho/checklist_{n}.md'; s = open(f, encoding='utf-8').read()
for a in sys.argv[2:]:
    k, ev = a.split('=', 1); st = '' if ev.startswith('FALHA') else 'OK: '
    s, c = re.subn(rf'^- \[[ x]\] {k} .*$', f'- [x] {k} {st}{ev}'.replace('\\', '/'), s, flags=re.M)
    if not c: sys.exit(f'{k} nao achado em {f}')
open(f, 'w', encoding='utf-8').write(s); print(n, 'marcado:', ' '.join(a.split('=')[0] for a in sys.argv[2:]))
