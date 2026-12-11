r"""(Opus 14/11) Pre-calcula o score de rosto (rosto_id.score) de todos os takes das pastas dadas -> cache extrair\_rosto_cache.json.
O montar_personagem.py usa esse cache para tirar takes de OUTRA pessoa (jornalista etc). Nada e movido/apagado. Relatorio: extrair\_trabalho\pre_rosto.txt
uso: python ferramentas\pre_rosto.py pessoa1 pessoa2 ..."""
import os, sys, glob, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, 'ferramentas')
from rosto_id import score, LIM
for p in sys.argv[1:]:
    t0 = time.time(); vids = [f for f in glob.glob(f'banco_novo/{p}/*.mp4') if '_zi' not in f]; fora = []
    for f in vids:
        s = score(p, f)
        if s is not None and s < LIM: fora.append((s, os.path.basename(f)))
    linha = f'{time.strftime("%H:%M")} {p}: {len(vids)} takes, {len(fora)} fora do rosto ({time.time() - t0:.0f}s) ex: {[b for s, b in sorted(fora)[:4]]}'
    print(linha, flush=True); open('extrair/_trabalho/pre_rosto.txt', 'a', encoding='utf-8').write(linha + '\n')
