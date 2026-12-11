r"""Procura qual vídeo ainda não usado combina melhor com o áudio de cada modelo (1 a 10).
uso: python ferramentas\casa_modelo.py
Pontua, para cada (modelo, vídeo): nomes de personagens falados no modelo que caem na janela do clipe do mesmo personagem no vídeo."""
import os, sys, re, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prever_sync as P

ROOT = P.ROOT
# usavel -> log (nomes mudaram quando o usuário renomeou)
MAPA = {
    'usavel8_e': 'lote1_e', 'usavel9_16': 'lote3_16', 'usavel10_15': 'lote3_15', 'usavel11_14': 'lote3_14', 'usavel12_13': 'lote3_13',
    'usavel13_12': 'lote3_12', 'usavel14_01': 'lote3_01', 'usavel15_02': 'lote3_02', 'usavel16_04': 'lote3_04', 'usavel17_03': 'lote3_03',
    'usavel 18_05': 'lote3_05', 'usavel20_07': 'lote3_07', 'usavel21_06': 'lote3_06', 'usavel22_09': 'lote3_09', 'usavel23_10': 'lote3_10',
    'usavel24_11': 'lote3_11',
}
res = []
for n in range(1, 11):
    j = json.load(open(os.path.join(ROOT, 'extrair', '_audio', f'modelo {n}.json'), encoding='utf-8'))
    words = j['words']
    cit = {}
    for x in words:
        w = x['w'].strip('.,?!:;')
        for ch, nomes in P.NOMES.items():
            if w in nomes:
                cit.setdefault(ch, []).append(x['s'])
    for v, lg in MAPA.items():
        log = os.path.join(ROOT, 'extrair', lg + '_log.txt')
        if not os.path.exists(log):
            continue
        sl = P.slots(log)
        chars_video = {c for _, _, c, _ in sl if c in P.NOMES}
        ok = bad = 0
        for ch, ts in cit.items():
            for t in ts:
                good = any(s - 0.8 <= t <= e + 0.3 for s, e, c, k in sl if c == ch)
                ok += good
                bad += not good
        faltam = [c for c in cit if c not in chars_video]
        res.append((ok - bad - 3 * len(faltam), n, v, ok, bad, faltam, sorted(cit)))
import sys as _s
sel=[int(a) for a in _s.argv[1:]]
res.sort(reverse=True)
for sc, n, v, ok, bad, faltam, cit in [r for r in res if not sel or r[1] in sel][:8]:
    print(f'modelo {n:2d} x {v:14s} pontos {sc:3d} | nomes na janela {ok}, fora {bad} | citados sem clipe no video: {faltam} | citados: {cit}')
