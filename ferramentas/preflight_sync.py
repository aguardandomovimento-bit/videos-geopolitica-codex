r"""PRE-VOO DE COBERTURA (BOREAL 10/11, definicao de sincronia do usuario): antes de montar, acha nomes proprios do texto que NAO tem banco/foto,
baixa fotos (Wikimedia, fotos_pessoa.py) e registra em banco_novo\_pessoas_extra.json (regex -> pasta) que o montar_sync carrega.
uso (venv-whisper): python ferramentas\preflight_sync.py realN [realM ...]   | Sem rede/sem foto: apenas lista o que faltou."""
import os, sys, re, json, glob, subprocess, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
def norm(s): return re.sub(r'[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
ms = open('ferramentas/montar_sync.py', encoding='utf-8-sig').read()
PES = eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', ms, re.S).group(1).replace('\n', ' '))
TEM = eval(re.search(r'TEMAS = (\[.*?\])\nTEMA_S', ms, re.S).group(1).replace('\n', ' '))
EXTRA = 'banco_novo/_pessoas_extra.json'; extra = json.load(open(EXTRA, encoding='utf-8')) if os.path.exists(EXTRA) else {}
IGN = set('janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro segunda terca quarta quinta sexta sabado domingo falou brasil techs comenta voce esse essa este esta mas porque quando entao ainda tambem isso aqui gente veja olha sera'.split())
def coberto(tok):
    t = norm(tok)
    for rx, p in PES + TEM:
        if re.fullmatch(rx, t): return True  # ja tratado como pessoa/tema (banco ou b-roll); so nomes DESCONHECIDOS ganham foto
    return any(re.fullmatch(rx, t) for rx in extra)
for nome in sys.argv[1:]:
    words = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']; nomes = {}; i = 0
    while i < len(words):
        w = words[i]['w']; ant = words[i - 1]['w'] if i else '.'
        if w[:1].isupper() and (i == 0 or not re.search(r'[.!?]$', ant)) or (w[:1].isupper() and i > 0 and norm(w) not in IGN and False):
            j = i; grupo = []
            while j < len(words) and words[j]['w'][:1].isupper() and norm(words[j]['w']) not in IGN: grupo.append(re.sub(r'[^\w]', '', words[j]['w'])); j += 1
            if grupo and len(norm(grupo[-1])) >= 4 and norm(grupo[-1]) not in IGN: nomes.setdefault(' '.join(grupo), words[i]['s'])
            i = max(j, i + 1)
        else: i += 1
    falt = [(n, t) for n, t in nomes.items() if not any(coberto(tok) for tok in n.split())]
    for n, t in falt:
        sob = norm(n.split()[-1]); slug = 'x_' + sob
        r = subprocess.run([PY, 'ferramentas/fotos_pessoa.py', slug, n, '8'], capture_output=True, text=True, encoding='utf-8', errors='replace')
        k = len(glob.glob(f'banco_novo/_fotos/{slug}/*_zi.mp4'))
        if k and len(n.split()) >= 2: extra[sob] = slug  # so nome completo (sobrenome isolado traz pessoa errada)
        print(f'{nome}: "{n}" (t={t:.0f}s) fotos={k}' + ('' if k else ' SEM FOTO'))
    if not falt: print(nome, 'cobertura ok')
json.dump(extra, open(EXTRA, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
