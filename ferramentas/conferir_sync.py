r"""Confere a sincronia REAL (voz já gerada) entre os nomes falados e os clipes do vídeo.
uso: python ferramentas\conferir_sync.py <nome_do_texto> <log_do_video.txt>"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prever_sync as P

ROOT = P.ROOT
nome, log = sys.argv[1], sys.argv[2]
words = json.load(open(os.path.join(ROOT, 'extrair', '_audio', nome + '.json'), encoding='utf-8'))['words']
sl = P.slots(log)
ok = bad = 0
for x in words:
    w = x['w'].strip('.,?!:;')
    for ch, nomes in P.NOMES.items():
        if w in nomes:
            good = any(s - 0.8 <= x['s'] <= e + 0.3 for s, e, c, k in sl if c == ch)
            ok += good
            bad += not good
            if not good:
                print(f'  FORA: {w} em {x["s"]:.1f}s')
print(f'sincronia real: {ok} dentro da janela, {bad} fora | fim da voz {words[-1]["e"]:.1f}s')
