r"""(12/11 tarde, usuario: 'mecanismo de inteligencia: baixar takes novos SO dos personagens/temas CRITICOS = principais do audio E com pouco estoque')
uso (venv-whisper): python ferramentas\estoque_critico.py realN [--baixar]
1. le extrair\_audio\realN.json; conta citacoes de PESSOAS (montar_sync) e de TEMAS de guerra/tema (ALIAS do montar_mapas)
2. estoque UTIL por pasta = takes fora da janela de 4 h, com rosto batendo (rosto_id) e nitidos, no maximo 3 por video-fonte
3. CRITICO = principal (top 3 mais falados, ou >= 2 citacoes) com estoque < necessidade -> baixa SO isso (baixa_pessoas_yt / baixa_broll_yt)
Audio de guerra (>= 2 palavras de guerra) garante tambem aviao/caca/navio (usuario: 'faltou avioes ou navios')."""
import os, sys, re, json, glob, subprocess, unicodedata, time, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, 'ferramentas')
PY = sys.executable; E = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
nome = sys.argv[1]; BAIXA = '--baixar' in sys.argv
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
words = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']
ms = open('ferramentas/montar_sync.py', encoding='utf-8-sig').read()
PES = eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', ms, re.S).group(1).replace('\n', ' '))
try:
    for _s, _p in json.load(open('banco_novo/_pessoas_extra.json', encoding='utf-8')).items(): PES.insert(0, (_s, _p))
except Exception: pass
mm = open('ferramentas/montar_mapas.py', encoding='utf-8').read()
ALIAS = eval(re.search(r'^ALIAS = (\{.*?\})\n', mm, re.S | re.M).group(1))
# busca no YouTube (ingles traz video real; 'Iran call' trouxe telejornal BR)
EN = {'trump': ['Donald Trump speech', 'Donald Trump press conference White House', 'Trump Oval Office remarks', 'Trump rally speech 2026', 'Trump interview Fox News', 'Trump Air Force One remarks', 'Trump cabinet meeting'], 'putin': ['Vladimir Putin speech Kremlin', 'Putin press conference'], 'xi': ['Xi Jinping speech', 'Xi Jinping meeting'],
      'lula': ['Lula discurso', 'Lula entrevista coletiva'], 'maduro': ['Nicolas Maduro discurso', 'Maduro Miraflores'], 'bolsonaro': ['Jair Bolsonaro discurso', 'Bolsonaro entrevista'], 'kim': ['Kim Jong Un speech', 'Kim Jong Un inspection'],
      'pezeshkian': ['Masoud Pezeshkian speech', 'Pezeshkian press conference'], 'khamenei': ['Ayatollah Khamenei speech'], 'rubio': ['Marco Rubio press conference', 'Marco Rubio speech'], 'milei': ['Javier Milei discurso', 'Milei entrevista'],
      'obama': ['Barack Obama speech'], 'moraes': ['Alexandre de Moraes sessao STF', 'Alexandre de Moraes discurso'], 'netanyahu': ['Benjamin Netanyahu speech'], 'zelensky': ['Zelensky speech']}
TB = {'aviao': ['military jet takeoff footage', 'air force fighter jets flying'], 'caca': ['fighter jet takeoff afterburner', 'F-35 flight footage'], 'navio': ['navy warship at sea footage', 'warship sailing ocean'],
      'porta_avioes': ['aircraft carrier flight deck operations', 'aircraft carrier at sea'], 'destroier_fragata': ['navy destroyer at sea', 'frigate warship sailing'], 'submarino': ['submarine surfacing footage'],
      'bombardeiro': ['B-52 bomber flight footage', 'B-2 bomber flying'], 'lancador_missil': ['missile launch footage', 'rocket launcher firing military'], 'missil': ['missile launch footage', 'ballistic missile test launch'],
      'tanque': ['tanks military exercise footage', 'main battle tank driving'], 'drone': ['military drone flight footage'], 'helicoptero': ['military helicopter flying footage'], 'tropas': ['soldiers military exercise footage'],
      'artilharia': ['artillery firing footage'], 'base_militar': ['military air base footage'], 'nuclear': ['nuclear missile silo footage'], 'radar': ['military radar station footage'], 'porto_estreito': ['oil tanker strait of hormuz', 'oil tanker port footage'],
      'congresso_eua': ['US Capitol building footage', 'US Senate floor session'], 'casa_branca': ['White House exterior footage'], 'satelite': ['satellite orbit footage']}
WARRX = re.compile(r'portaavioes|cacas?|jatos?|anfibi\w*|destroi\w*|fragatas?|submarin\w*|helicopter\w*|bombardeir\w*|lancador\w*|misseis|missil|artilharia|radar\w*|nuclear\w*|tropas?|soldad\w*|navios?|avioes|aviao|drones?|tanques?|militar\w*|guerra|ataque\w*|bombard\w*')
def _recentes(arq, horas=float(os.environ.get('JANELA_H', '24'))):
    out = set(); lim = time.time() - horas * 3600
    if os.path.exists(arq):
        for l in open(arq, encoding='utf-8').read().split('\n'):
            if '|' in l:
                n_, t_ = l.rsplit('|', 1)
                try:
                    if float(t_) >= lim: out.add(n_)
                except Exception: pass
    return out
USADOS = _recentes('extrair/usados_janela.txt')
def origem(f):
    n_ = os.path.basename(f); m_ = re.match(r'^(.*?)_([A-Za-z0-9\-]{6,})_\d+\.mp4$', n_) or re.match(r'^yt([A-Za-z0-9_\-]{11})_\d+\.mp4$', n_)
    return m_.group(m_.lastindex) if m_ else ('LEGADO' if re.search(r'_\d+\.mp4$', n_) else n_)
def util(pasta, pessoa, alvo):
    """takes utilizaveis (para de contar ao atingir alvo+2: rosto_id e caro so na 1a vez; tem cache)"""
    fs = sorted([f for f in glob.glob(f'banco_novo/{pasta}/*.mp4') + glob.glob(f'broll/{pasta}/*.mp4') if os.path.basename(f) not in USADOS], key=os.path.getmtime, reverse=True)
    ri = None
    if pessoa:
        try: import rosto_id as ri
        except Exception: ri = None
    cnt = collections.Counter(); n = 0
    for f in fs:
        o = origem(f)
        if cnt[o] >= (3 if o != 'LEGADO' else 4): continue
        if ri is not None:
            try:
                if (os.path.isdir(f'banco_novo/_fotos/{pasta}/_raw') and not ri.e_a_pessoa(pasta, f)) or not ri.nitido(f): continue
            except Exception: pass
        cnt[o] += 1; n += 1
        if n >= alvo + 2: break
    return n
cit = collections.Counter(); tem = collections.Counter(); nwar = 0
for w in words:
    k = norm(w['w'])
    p = next((q for rx, q in PES if re.fullmatch(rx, k)), None)
    if p: cit[p] += 1
    for rx, v in ALIAS.items():
        if re.fullmatch(rx, k):
            for x in v[:1]: tem[x] += 1
    nwar += bool(WARRX.fullmatch(k))
guerra = nwar >= 2
top = [p for p, _ in cit.most_common(3)]
alvos = []
for p, n in cit.most_common():
    if p not in top and n < 2: continue
    need = max(8, 2 * n + 4) if p == top[0] else max(4, 2 * n + 2)   # principal: hook + varias aparicoes; demais: cada citacao + folga
    alvos.append(('P', p, n, need))
if guerra:
    for t in ('caca', 'navio', 'porta_avioes'): tem[t] = max(tem[t], 1)
for t, n in tem.most_common():
    alvos.append(('T', t, n, max(6, n * 2 + 3)))
rel = []; criticos = []
for tipo, pasta, n, need in alvos:
    u = util(pasta, tipo == 'P', need)
    rel.append(f'{pasta}: citado {n}x, util {u}/{need}' + (' CRITICO' if u < need else ''))
    if u < need: criticos.append((tipo, pasta, need - u))
print(f'[{nome}] guerra={guerra} | ' + ' | '.join(rel), flush=True)
open(f'extrair/_estoque_{nome}.txt', 'w', encoding='utf-8').write('\n'.join(rel) + '\n')
if criticos: open('extrair/_demanda_atacado.txt', 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M') + f' {nome}: ' + ' '.join(f'{p}(+{f})' for _, p, f in criticos) + chr(10))   # REGRA 26: fila do abastecimento em LOTE
# REGRA 32 (usuario 12/11): COTA FIXA DE CONTEUDO NOVO POR VIDEO (no script p/ ninguem esquecer)
COTA = dict(VIDEOS_PERSONAGEM=2, FOTOS=5, VIDEOS_BROLL=1, TAKES_BROLL=6, ANIMACOES_VARIANTE_INEDITA=10)
if '--fresco' in sys.argv:
    _ps = []; _alvo = (top[:2] if len(top) >= 2 else top * 2)[:COTA['VIDEOS_PERSONAGEM']]
    for _k, _p in enumerate(_alvo):   # 1 video por busca; principal e 2o mais citado (ou 2 buscas do principal)
        bs = EN.get(_p) or [_p.replace('_', ' ') + ' discurso', _p.replace('_', ' ') + ' entrevista']
        _BU = f'banco_novo/_entrada/yt_{_p}/_buscas_usadas.txt'; _u = open(_BU, encoding='utf-8').read().split(chr(10)) if os.path.exists(_BU) else []
        _livres = [b for b in bs if b not in _u] or bs; _b = _livres[_k % len(_livres)]; os.makedirs(os.path.dirname(_BU), exist_ok=True); open(_BU, 'a', encoding='utf-8').write(_b + chr(10))
        _ps.append(subprocess.Popen([PY, 'ferramentas/baixa_pessoas_yt.py', _p, _b], env={**E, 'NVID': '1', 'MAXT': '8', 'SECAO': '*00:20-01:50', 'NBUSCA': '20', 'SEM_FOTOS': '1'}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    if top: _ps.append(subprocess.Popen([PY, 'ferramentas/fotos_pessoa.py', top[0], (EN.get(top[0]) or [top[0]])[0].replace(' speech', '').replace(' discurso', ''), str(COTA['FOTOS'])], env=E, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    _tm = next((t for t, _ in tem.most_common() if t in TB), 'navio' if guerra else None)
    if _tm: _ps.append(subprocess.Popen([PY, 'ferramentas/baixa_broll_yt.py', _tm] + TB[_tm][-1:] + ['--videos', str(COTA['VIDEOS_BROLL']), '--por-video', str(COTA['TAKES_BROLL'])], env=E, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    _t0 = time.time()
    for _q in _ps:
        try: _q.wait(timeout=max(5, float(os.environ.get('FRESCO_S', '90')) - (time.time() - _t0)))
        except subprocess.TimeoutExpired: _q.kill()
    print(f'[{nome}] FRESCO (cota {COTA}): personagens {_alvo} + fotos {top[:1]} + b-roll {_tm} em {time.time() - _t0:.0f} s', flush=True)
if not BAIXA or not criticos: sys.exit(0)
for tipo, pasta, falta in criticos:
    t0 = time.time()
    if tipo == 'P':
        bs = EN.get(pasta) or [pasta.replace('_', ' ') + ' discurso', pasta.replace('_', ' ') + ' entrevista']
        _BU = f'banco_novo/_entrada/yt_{pasta}/_buscas_usadas.txt'; _u = open(_BU, encoding='utf-8').read().split(chr(10)) if os.path.exists(_BU) else []
        bs = ([b for b in bs if b not in _u] or bs)[:2]   # (12/11 tarde) busca repetida = mesmos videos = 0 takes novos; gira as buscas
        os.makedirs(os.path.dirname(_BU), exist_ok=True); open(_BU, 'a', encoding='utf-8').write(chr(10).join(bs) + chr(10))
        subprocess.run([PY, 'ferramentas/baixa_pessoas_yt.py', pasta] + bs, env={**E, 'NVID': '2' if falta <= 6 else '3', 'MAXT': str(min(30, falta * 2 + 6))})
    else:
        bs = TB.get(pasta)
        if not bs: print('sem busca definida para tema', pasta); continue
        subprocess.run([PY, 'ferramentas/baixa_broll_yt.py', pasta] + bs + ['--videos', '2', '--por-video', str(min(8, max(4, falta)))], env=E)
    print(f'[{nome}] baixado {pasta} em {time.time() - t0:.0f} s; util agora {util(pasta, tipo == "P", 99)}', flush=True)
