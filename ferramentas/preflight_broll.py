r"""PRE-VOO DE B-ROLL (ALBA 10/11, ordem do usuario: 'fala de celular e voce poe foto aleatoria'): le a transcricao, acha SUBSTANTIVOS CONCRETOS do vocabulario (banco_novo\_vocab_broll.json),
garante banco de b-roll de cada tema (baixa Pixabay via broll_tema.py quando faltam takes) e registra regex->tema em banco_novo\_temas_extra.json (montar_sync carrega).
uso (venv-whisper): python ferramentas\preflight_broll.py realN [realM ...]   [--min 8]   -> imprime temas novos (CURAR por miniaturas antes de montar: mover lixo p/ _descartados)
Tambem lista palavras de 6+ letras NAO cobertas (candidatos): acrescente ao _vocab_broll.json o que for objeto/lugar concreto."""
import os, sys, re, json, glob, subprocess, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe'); E = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
a = sys.argv[1:]; mn = 8
if '--min' in a: i = a.index('--min'); mn = int(a[i + 1]); del a[i:i + 2]
V = json.load(open('banco_novo/_vocab_broll.json', encoding='utf-8')); XF = 'banco_novo/_temas_extra.json'; X = json.load(open(XF, encoding='utf-8')) if os.path.exists(XF) else {}
ms = open('ferramentas/montar_sync.py', encoding='utf-8-sig').read()
PES = eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', ms, re.S).group(1).replace('\n', ' ')); TEM = eval(re.search(r'TEMAS = (\[.*?\])\nTEMA_S', ms, re.S).group(1).replace('\n', ' '))
novos = []
for nome in a:
    words = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']; achou = {}; cand = {}
    for w in words:
        k = norm(w['w'])
        if not k: continue
        for tema, d in V.items():
            if re.fullmatch(d['rx'], k): achou.setdefault(tema, []).append(w['w']); break
        else:
            if len(k) >= 6 and not any(re.fullmatch(rx, k) for rx, _ in PES + TEM) and not any(re.fullmatch(rx, k) for rx in X): cand[k] = cand.get(k, 0) + 1
    for tema, ws in achou.items():
        n = len(glob.glob(f'banco_novo/{tema}/*.mp4'))
        if n < mn:
            print(f'{nome}: tema {tema} ({", ".join(sorted(set(ws)))}) tem {n} takes -> baixando Pixabay', flush=True)
            subprocess.run([PY, 'ferramentas/broll_tema.py', tema] + V[tema]['q'] + ['--n', '3', '--takes', '6'], env=E, capture_output=True)
            novos.append(tema)
        X[V[tema]['rx']] = tema
    print(f'{nome}: temas {sorted(achou)} | candidatos nao cobertos: {sorted(cand, key=lambda k: -cand[k])[:25]}', flush=True)
json.dump(X, open(XF, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('NOVOS (curar por miniaturas):', sorted(set(novos)))
