r"""(Opus 14/11) Reescreve extrair\_trabalho\titulos_lote.csv com TODOS os videos do lote42 (roda.log rc=0 + curtinhos), pessoa = pasta do banco. checklist A4/A11 dependem disso."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); D = 'extrair/_trabalho/lote42'
v = {}
for l in open(f'{D}/roda.log', encoding='utf-8', errors='ignore'):
    m = re.match(r'\d\d:\d\d:\d\d (real\d+) (\w+) rc=0', l)
    if m: v[m.group(1)] = m.group(2)
if os.path.exists(f'{D}/curtinhos.log'):
    for l in open(f'{D}/curtinhos.log', encoding='utf-8', errors='ignore'):
        m = re.search(r'(real\d+) (\w+) CURTINHO OK', l)
        if m: v[m.group(1)] = m.group(2)
fora = set(open(f'{D}/fora_do_lote.txt', encoding='utf-8').read().split()) if os.path.exists(f'{D}/fora_do_lote.txt') else set()   # texto desatualizado (M5) etc.: substituido por outro realN
v = {k: p for k, p in v.items() if os.path.exists(f'audios/{k}.mp3') and k not in fora}
open('extrair/_trabalho/titulos_lote.csv', 'w', encoding='utf-8', newline='\n').write(''.join(f'{k},{v[k]}\n' for k in sorted(v, key=lambda x: int(x[4:]))))
print(len(v), 'videos no lote')
