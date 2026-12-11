r"""Regra 1x1: para cada MB de takes novos em banco_novo\<pasta>\ (sem _fontes), move 1 MB de takes do banco ANTIGO para _lixo\banco_antigo_aposentado\ (reversivel).
Ordem: categoria tolerante primeiro, depois resto. Controle em banco_novo\_aposentado.txt (MB ja aposentados). uso: python ferramentas\aposentar_banco.py"""
import os, csv, shutil, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
novo = sum(os.path.getsize(f) for f in glob.glob('banco_novo/*/*.mp4') if '_fontes' not in f and '_dedo' not in f)
led = 'banco_novo/_aposentado.txt'; ja = int(open(led).read() or 0) if os.path.exists(led) else 0
meta = novo - ja; print('novo MB', novo // 2**20, 'ja aposentado MB', ja // 2**20, 'a aposentar MB', max(meta, 0) // 2**20)
rows = list(csv.DictReader(open('banco/banco.csv', encoding='utf-8')))
desc = set(open('banco/descartados.txt', encoding='utf-8').read().split()) if os.path.exists('banco/descartados.txt') else set()
cand = [r for r in rows if r['pasta'] and r['take'] not in desc and r.get('categoria') != 'fotos']
cand.sort(key=lambda r: (r.get('categoria') != 'tolerante', r['take']))
mov = 0; novos = []
for r in cand:
    if mov >= meta: break
    f = os.path.join('banco', r['pasta'], r['take'] + '.mp4')
    if not os.path.exists(f): continue
    d = os.path.join('_lixo', 'banco_antigo_aposentado', r['pasta']); os.makedirs(d, exist_ok=True); sz = os.path.getsize(f); shutil.move(f, os.path.join(d, os.path.basename(f))); mov += sz; novos.append(r['take'])
open('banco/descartados.txt', 'a', encoding='utf-8').write(''.join(t + '\n' for t in novos)); open(led, 'w').write(str(ja + mov))
print('movidos', len(novos), 'takes,', mov // 2**20, 'MB para _lixo\banco_antigo_aposentado')
