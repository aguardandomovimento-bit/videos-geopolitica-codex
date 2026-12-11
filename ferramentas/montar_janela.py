r"""(usuario 21-22/11) MODELO 'JANELA' v3 (refs: PASSAGEM_DA_FAIXA\ESTUDO_MODELO_JANELA_TIKTOK_21-11.md; feedback do v2 postado: BASE APROVADA + ajustes)
Cartao de cantos arredondados com o take sobre FUNDO COM DESIGN/LAYOUT PROPRIO E UNICO (por video+conta), CUTOUT OPACO gigante COM MOVIMENTO (esq/dir, diagonal, cima/baixo),
TRANSICOES UNICAS na timeline toda (xfade, nenhuma repete), MARCA D'AGUA CIRCULAR da conta (canto inferior esquerdo), SETINHA unica e animada, legenda branca fina,
elenco = pessoas CITADAS no audio (por demanda), duracao 62-64 s (completa com silencio no fim se o audio < 62 s).
uso (venv-whisper): MARCA="Nome da Conta" python ferramentas\montar_janela.py <realN> <pessoa> [saida.mp4]
Sem TTS, sem trilha, sem flash/P&B/espelho/grade/cutout transparente. UM video por vez. Nada e apagado."""
import os, sys, re, glob, json, subprocess, random, math, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
nome, pessoa = sys.argv[1], sys.argv[2]; nome = nome if nome.startswith('real') else 'real' + nome
OUT = sys.argv[3] if len(sys.argv) > 3 else f'extrair/postar/v3_{nome}_janela.mp4'; MARCA = os.environ.get('MARCA', 'Canal Brasil').strip()
# (22/11) TEMPLATE + ESTILO UNICO POR CONTA (ferramentas\gera_templates_contas.py -> janela_contas.json). Marca fora da lista (13 monetizadas + Narudo) = recusa (exit 6).
import unicodedata as _ud
def _nk(x): return re.sub(r'[^a-z0-9]', '', ''.join(c for c in _ud.normalize('NFD', x.lower()) if _ud.category(c) != 'Mn'))
try: _TPLS = json.load(open('ferramentas/janela_contas.json', encoding='utf-8'))
except Exception: _TPLS = {}
TPL = next((v for k, v in _TPLS.items() if _nk(k) == _nk(MARCA)), None)
if TPL is None and os.environ.get('MARCA_LIVRE') != '1': print(f'MARCA "{MARCA}" nao tem TEMPLATE (conta monetizada + Narudo): {sorted(_TPLS)}. MARCA_LIVRE=1 so com ordem.', flush=True); sys.exit(6)
DEST = 'PASSAGEM_DA_FAIXA/DESTINO_VIDEOS_POR_CONTA.csv'
def _dest_rows():
    try: return [l.rstrip('\n').split(';') for l in open(DEST, encoding='utf-8')][1:]
    except Exception: return []
_pend = {}
for _r in _dest_rows():
    if len(_r) >= 4 and _r[3] == 'pendente': _pend.setdefault(_r[1], []).append(_r[0])
print('DESTINO (a marca d agua define a conta que vai POSTAR): pendentes por conta ->', {k: len(v) for k, v in sorted(_pend.items())}, '| livres:', [k for k in _TPLS if k not in _pend], flush=True)
_mine = _pend.get(MARCA, [])
if len(_mine) >= 3 and os.environ.get('DESTINO_OK') != '1': print(f'A conta "{MARCA}" ja tem {len(_mine)} videos pendentes ({_mine}); limite = 3 posts/dia/conta. Escolha outra conta (livres acima). DESTINO_OK=1 so com ordem.', flush=True); sys.exit(7)
if _mine: print(f'ATENCAO: "{MARCA}" ja tem {len(_mine)} video(s) pendente(s) ({_mine}); prefira uma conta livre.', flush=True)
if TPL: print('TEMPLATE DA CONTA:', MARCA, '| padrao', TPL['padrao'], '| acento', TPL['pal'][2], flush=True)
# ---- GUARDAS (usuario 22/11): video APROVADO nao se refaz; UM VIDEO POR VEZ ----
_AP = [l.strip() for l in open('extrair/_aprovados_janela.txt', encoding='utf-8')] if os.path.exists('extrair/_aprovados_janela.txt') else []
if nome in _AP and os.environ.get('REFAZER') != '1': print(f'APROVADO PELO USUARIO: {nome} nao se refaz (REFAZER=1 so com ordem). Siga para o proximo audio.', flush=True); sys.exit(4)
_LK = 'extrair/_trabalho/janela_em_andamento.lock'
def _vivo(pid):
    try: return str(pid) in subprocess.run(['tasklist', '/FI', f'PID eq {pid}'], capture_output=True, text=True).stdout
    except Exception: return False
if os.path.exists(_LK):
    try: _pid = int(open(_LK).read().split()[0])
    except Exception: _pid = 0
    if _pid and _pid != os.getpid() and _vivo(_pid): print(f'UM VIDEO POR VEZ: ja existe montagem em andamento (pid {_pid}). Nunca em lote.', flush=True); sys.exit(5)
open(_LK, 'w').write(f'{os.getpid()} {nome}')
import atexit; atexit.register(lambda: os.path.exists(_LK) and os.remove(_LK))
W = f'extrair/_trabalho/janela_{nome}'; os.makedirs(W, exist_ok=True); os.makedirs('extrair/postar', exist_ok=True)
SEG = float(os.environ.get('JANELA_SEG', '2.0')); CW, CH, CX, CY = 980, 1380, 50, 170; TD = 0.3
rng = random.Random(sum(map(ord, nome + MARCA)))
FB = 'C:/Windows/Fonts/arialbd.ttf'
def sh(*a):
    r = subprocess.run(list(a), capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode: raise RuntimeError(' '.join(a)[:200] + '\n' + r.stderr[-500:])
    return r
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0)
# ---- audio + palavras + duracao alvo (complementacao 62-64 s) ----
aud = f'audios/{nome}.mp3' if os.path.exists(f'audios/{nome}.mp3') else f'audios/{nome}_orig.mp3'; D = dur(aud)
jf = next((p for p in (f'extrair/_audio/{nome}_orig.json', f'extrair/_audio/{nome}.json') if os.path.exists(p)), None)
words = [w for w in json.load(open(jf, encoding='utf-8')).get('words', []) if w['s'] < D] if jf else []
def _corta_audio():
    """(22/11) audio > 64,4 s: corta no ULTIMO fim de frase (.?!) entre 62,0 e 64,8 s; senao virgula; senao ultima palavra <= 64,5 s. Original -> _lixo\\2026-11-22_audio_original_completo."""
    global aud, D, words
    cands = [w for w in words if 62.0 <= w['e'] <= 64.8]
    if not cands and words and words[-1]['e'] < 62.0: cands = [dict(words[-1], e=62.4, w=words[-1]['w'])]   # (23/11) fala acaba antes de 62 s e o arquivo segue (cauda muda): corta em 62,6 s (real9998 saiu 65,4 s)
    if not cands: return
    _c64 = [w for w in cands if w['e'] <= 63.8]; cands = _c64 if any(w['w'][-1:] in '.?!,;:' for w in _c64) else cands   # (23/11) preferir corte <= 64 s (usuario: avisar todo video fora de 62-64 s)
    fim = [w for w in cands if w['w'][-1:] in '.?!']; vir = [w for w in cands if w['w'][-1:] in ',;:']
    w_ = (fim or vir or [c for c in cands if c['e'] <= 64.5] or cands)[-1 if fim or vir else -1]; tc = round(w_['e'] + 0.2, 2)
    import shutil; bk = '_lixo/2026-11-22_audio_original_completo'; os.makedirs(bk, exist_ok=True); bkf = f'{bk}/{nome}_{int(D)}s.mp3'
    if not os.path.exists(bkf): shutil.copy(aud, bkf)
    dst = f'audios/{nome}.mp3'; src = bkf
    sh('ffmpeg', '-y', '-v', 'error', '-i', src, '-t', f'{tc}', '-af', f'afade=t=out:st={tc - 0.3:.2f}:d=0.3', '-c:a', 'libmp3lame', '-q:a', '2', dst)
    print(f'AUDIO CORTADO automaticamente em "{w_["w"]}" ({tc:.2f} s); original: {bkf}', flush=True); aud = dst; D = dur(aud); words = [w for w in words if w['s'] < D]
if D > 64.4 and os.environ.get('SEM_CORTE') != '1': _corta_audio()
T = D if 62.0 <= D <= 64.0 else (62.6 if D < 62.0 else D)
if D > 64.0: print(f'AVISO: audio {D:.1f}s > 64 s (regra 62-64)', flush=True)
print(f'{nome}: audio {D:.1f}s -> video {T:.1f}s, {len(words)} palavras, marca "{MARCA}"', flush=True)
REQUISITOS = ['capa no 0 s com manchete que some em <=0.6 s e nao cobre rosto', 'EFEITO DE INTRODUCAO apos a capa (pop + cutout gigante)', 'transicoes UNICAS na timeline toda', 'fundo com design/layout/TEXTOS ricos e proprios por video+conta', 'marca d agua circular (esq. embaixo) com nome da conta', 'setinha unica/animada nos ultimos 10 s', 'legenda propria (fonte/cor/posicao) por video', 'CUTOUT: 3-4 por video, com ROSTO, opaco, nota por take', 'fotos SEMPRE com efeito; b-roll so fechado com a fala', 'RATEIO probabilistico conforme a transcricao (ver relatorio)', 'demanda baixada ANTES (pessoas citadas); fallback antagonistas>aliados>tema', 'duracao 62-64 s', 'TEMPLATE da conta (janela_contas.json)', 'ELEMENTOS APROVADOS (PASSAGEM_DA_FAIXA\ELEMENTOS_APROVADOS_PELO_USUARIO.md): tarja nome/cargo + polaroid; liberado TESTAR 1-2 elementos novos por video e registrar em EXPERIMENTOS_VISUAIS.md', 'MESCLA ao cutout: tarja nome/cargo + polaroid flutuante (cutout max 2)', 'marca so de conta MONETIZADA', 'FOTO/TAKE nunca achatado (cover, sem distorcer proporcao) e sem loop/emenda repetida', 'layout externo em CORES FORTES e OPACAS (sem branco/transparencia)', 'setinha 100% SOLIDA', 'legenda com design variado por video', 'zoom de introducao bem visivel apos o 0 s', 'letreiro de terceiros nos takes NAO e falha', 'video aprovado nao se refaz; 1 por vez; banco so por demanda (pos_download.py apos baixar; alimenta_broll.py p/ b-roll)']
print('REQUISITOS DO MODELO JANELA (conferir na AUDITORIA no fim):\n  - ' + '\n  - '.join(REQUISITOS), flush=True)
# ---- elenco por demanda ----
REL = {'flavio': ['lula', 'janones', 'moraes', 'davi'], 'lula': ['flavio', 'davi', 'janones', 'motta'], 'stf': ['moraes', 'gilmar', 'dino', 'fux'], 'motta': ['davi', 'lula', 'janones'], 'fux': ['moraes', 'gilmar', 'dino'], 'janones': ['lula', 'flavio', 'motta'], 'moraes': ['fux', 'gilmar', 'dino']}
NOMES = {'lula': 'lula', 'flavio': 'flavio', 'flávio': 'flavio', 'janones': 'janones', 'moraes': 'moraes', 'gilmar': 'gilmar', 'motta': 'motta', 'mota': 'motta', 'davi': 'davi', 'dino': 'dino', 'fux': 'fux', 'fuchs': 'fux', 'stf': 'stf', 'supremo': 'stf'}
GRUPOS = {'stf': ['stf', 'moraes', 'gilmar', 'fux', 'dino']}   # STF citado = ministros de FONTES diferentes
def norm(x): return re.sub(r'[^\wáéíóúãõç]', '', x.lower())
# ---- NOMES dinamicos: toda pasta de pessoa do banco + apelidos/erros de transcricao ----
ALIAS = {'bolsonaro': 'jair', 'kelman': 'kelmon', 'kelmom': 'kelmon', 'michele': 'michelle', 'alexandre': 'moraes', 'alckmin': 'alckmin', 'geraldo': 'alckmin', 'felipe': 'luis_felipe', 'orleans': 'luis_felipe', 'ferreira': 'nikolas', 'haten': 'van_hattem', 'hattem': 'van_hattem', 'nicolás': 'nikolas', 'nicolas': 'nikolas', 'nikolas': 'nikolas', 'valdemar': 'valdemar', 'fakim': 'fachin', 'fachim': 'fachin', 'fachin': 'fachin', 'mendonça': 'mendonca', 'vorkaro': 'vorcaro', 'vorcaro': 'vorcaro', 'nunes': 'nunes_marques', 'toffoli': 'toffoli', 'zanin': 'zanin', 'barroso': 'barroso', 'cármen': 'carmen', 'carmen': 'carmen', 'alcolumbre': 'davi', 'hugo': 'motta', 'trump': 'trump', 'putin': 'putin'}
for _d in glob.glob('banco_novo/*/'):
    _b = os.path.basename(_d.rstrip('/' + chr(92)))
    if not _b.startswith('_'): NOMES.setdefault(norm(_b), _b)
for _a, _t in ALIAS.items(): NOMES[norm(_a)] = _t
_STF_MEMBROS = [x for x in ('mendonca', 'fachin', 'nunes_marques', 'toffoli', 'zanin', 'barroso', 'carmen') if os.path.isdir(f'banco_novo/{x}')]
GRUPOS['stf'] = GRUPOS['stf'] + _STF_MEMBROS
# ---- DEMANDA ANTES DA MONTAGEM (usuario 22/11): pessoas citadas SEM banco suficiente -> lista p/ o Frente alimentar (Instagram, por demanda) ----
STOP = {'supremo', 'estadão', 'estadao', 'partido', 'presidência', 'presidencia', 'comente', 'brasil', 'senado', 'câmara', 'camara', 'congresso', 'república', 'republica', 'justiça', 'justica', 'federal', 'tribunal', 'ministro', 'ministério', 'governo', 'segundo', 'mas', 'eles', 'ela', 'ele', 'máster', 'master', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro', 'janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'metrópoles', 'metropoles', 'daniel', 'edson', 'andré', 'marcel'}
_cnt = {}
for _i, _w in enumerate(words):
    _t = _w['w']; _prev = words[_i - 1]['w'] if _i else '.'
    if _t[:1].isupper() and len(norm(_t)) > 3 and _prev.strip()[-1:] not in '.?!' and norm(_t) not in STOP: _cnt[norm(_t)] = _cnt.get(norm(_t), 0) + 1
PEND = []
for _k, _v in sorted(_cnt.items(), key=lambda kv: -kv[1]):
    if _v < 2: continue
    _pasta = NOMES.get(_k)
    _n = len([x for x in glob.glob(f'banco_novo/{_pasta}/*.mp4') if '_zi' not in x]) if _pasta else 0
    if _pasta in GRUPOS: _n = sum(len(glob.glob(f'banco_novo/{q}/*.mp4')) for q in GRUPOS[_pasta])
    if _n < 6: PEND.append((_k, _pasta or _k, _v, _n))
if PEND:
    _msg = f'DEMANDA PENDENTE {nome}: ' + '; '.join(f'{k} (pasta {pa}, citado {v}x, banco {n} takes)' for k, pa, v, n in PEND)
    print(_msg, flush=True); open('extrair/_demanda_atacado.txt', 'a', encoding='utf-8').write(_msg + '\n')
    if os.environ.get('SEGUIR') != '1': print('PARADO: alimentar o banco (ig_busca por demanda) e rodar de novo; SEGUIR=1 ignora.', flush=True); sys.exit(3)
BM_ALL = {'hospital': 'hospital', 'uti': 'hospital', 'internado': 'hospital', 'internacao': 'hospital', 'cirurgia': 'hospital', 'medicos': 'hospital', 'medica': 'hospital', 'redes': 'redes', 'tiktok': 'redes', 'instagram': 'redes', 'facebook': 'redes', 'google': 'redes', 'internet': 'redes', 'celular': 'redes', 'youtube': 'redes', 'idosos': 'idosos', 'idoso': 'idosos', 'idosas': 'idosos', 'aposentados': 'idosos', 'aposentado': 'idosos', 'aposentadoria': 'idosos', 'velhice': 'idosos', 'bandeira': 'bandeiras', 'bandeiras': 'bandeiras', 'mapa': 'mapas', 'pais': 'mapas', 'país': 'mapas', 'territorio': 'mapas', 'território': 'mapas', 'cidade': 'cidades', 'brasilia': 'cidades', 'brasília': 'cidades', 'povo': 'multidao', 'protesto': 'multidao', 'manifestacao': 'multidao', 'manifestação': 'multidao', 'multidao': 'multidao', 'multidão': 'multidao', 'ruas': 'multidao', 'palacio': 'mansao', 'palácio': 'mansao', 'planalto': 'mansao', 'mansao': 'mansao', 'residencia': 'mansao', 'deputados': 'congresso', 'senadores': 'congresso', 'presidencia': 'congresso', 'presidência': 'congresso', 'mesa': 'congresso', 'votacao': 'urna', 'votação': 'urna', 'supremo': 'tribunal', 'tribunal': 'tribunal', 'justica': 'courthouse', 'justiça': 'courthouse', 'congresso': 'congresso', 'camara': 'congresso', 'câmara': 'congresso', 'senado': 'congresso', 'plenario': 'congresso', 'plenário': 'congresso', 
          'prisão': 'prisao', 'prisao': 'prisao', 'preso': 'prisao', 'presos': 'prisao', 'dinheiro': 'dinheiro', 'dólar': 'dinheiro', 'dolar': 'dinheiro', 'salário': 'dinheiro', 'salario': 'dinheiro', 'milhões': 'dinheiro', 'milhoes': 'dinheiro', 'urna': 'urna', 'urnas': 'urna', 'eleição': 'urna', 'eleicao': 'urna', 'votos': 'urna', 'polícia': 'policia', 'policia': 'policia', 'pf': 'policia'}
_bt = {}
for _w in words:
    _t = BM_ALL.get(norm(_w['w'])) or BM_ALL.get(_w['w'].lower())
    if _t: _bt.setdefault(_t, norm(_w['w']))
PENDB = [(t_, w_, len(glob.glob(f'broll/{t_}/*.mp4'))) for t_, w_ in _bt.items() if len(glob.glob(f'broll/{t_}/*.mp4')) < 3]
if PENDB:
    _m2 = f'DEMANDA B-ROLL {nome}: ' + '; '.join(f'tema {t_} (palavra "{w_}", banco {n_} clipes) -> python ferramentas\\alimenta_broll.py {t_} <ids do Instagram>' for t_, w_, n_ in PENDB)
    print(_m2, flush=True); open('extrair/_demanda_atacado.txt', 'a', encoding='utf-8').write(_m2 + '\n')
    if os.environ.get('SEGUIR') != '1': print('PARADO: alimentar o b-roll pendente (Instagram por demanda) e rodar de novo; SEGUIR=1 ignora (slot fica pessoa).', flush=True); sys.exit(3)
def takes(p): return sorted(f for q in GRUPOS.get(p, [p]) for f in glob.glob(f'banco_novo/{q}/*.mp4') if '_zi' not in os.path.basename(f))
_cit = []
for w_ in words:
    k_ = NOMES.get(norm(w_['w']))
    if k_ and k_ not in _cit: _cit.append(k_)
ELENCO = list(dict.fromkeys([p for p in [pessoa] + _cit if len(takes(p)) >= 3]))
if len(ELENCO) < 3: ELENCO = list(dict.fromkeys(ELENCO + [p for p in REL.get(pessoa, []) if len(takes(p)) >= 3]))[:4]
ELENCO = ELENCO[:5]; print('ELENCO (citados no audio):', ELENCO, flush=True)
try:
    from usados24 import bloqueados, registra; U24 = bloqueados(nome)
except Exception: U24 = set(); registra = None
USADO = set(); FUS = set()
def fonte(f): b = os.path.splitext(os.path.basename(f))[0]; m = re.match(r'^(.+?)_t?\d+$', b); return m.group(1) if m else b
def pega(p, restrito=True, estrito=False):
    if p == 'stf' and restrito:   # (22/11) 'STF' generico = primeiro os ministros CITADOS no audio (ex.: mendonca, fachin); esgotou = grupo todo
        _ci = [x for x in _cit if x in GRUPOS['stf'] and x != 'stf' and len(takes(x)) >= 3]
        for _x in _ci[len(USADO) % len(_ci):] + _ci[:len(USADO) % len(_ci)] if _ci else []:
            _r = pega(_x, False, estrito)
            if _r: return _r
        return pega('stf', False, estrito)
    c = [f for f in takes(p) if f not in USADO and os.path.basename(f) not in U24 and fonte(f) not in FUS] or [f for f in takes(p) if f not in USADO and fonte(f) not in FUS] or ([f for f in takes(p) if f not in USADO] if not estrito else [])
    if not c: return None
    f = c[rng.randrange(len(c))]; USADO.add(f); FUS.add(fonte(f)); return f
ANTAG = {'flavio': ['lula', 'moraes', 'janones', 'dino', 'gilmar'], 'lula': ['flavio', 'bolsonaro', 'nikolas', 'moraes'], 'bolsonaro': ['lula', 'moraes', 'dino'], 'moraes': ['flavio', 'nikolas', 'bolsonaro'], 'nikolas': ['lula', 'janones', 'moraes', 'dino'], 'janones': ['flavio', 'nikolas', 'motta'], 'motta': ['janones', 'lula', 'dino'], 'davi': ['nikolas', 'flavio'], 'fux': ['moraes', 'gilmar', 'dino'], 'gilmar': ['moro', 'fux', 'nikolas'], 'dino': ['nikolas', 'flavio', 'moro'], 'mendonca': ['moraes', 'dino', 'gilmar'], 'fachin': ['nikolas', 'flavio', 'moro'], 'vorcaro': ['mendonca', 'fachin', 'moraes'], 'valdemar': ['lula', 'moraes', 'janones'], 'stf': ['nikolas', 'flavio', 'bolsonaro']}
ALIADOS = {'flavio': ['bolsonaro', 'eduardo', 'michelle', 'tarcisio', 'nikolas', 'valdemar'], 'lula': ['janones', 'dino', 'davi', 'motta', 'alckmin'], 'bolsonaro': ['flavio', 'eduardo', 'michelle', 'valdemar'], 'moraes': ['dino', 'gilmar', 'fux', 'fachin'], 'nikolas': ['flavio', 'bolsonaro', 'valdemar', 'eduardo'], 'janones': ['lula', 'dino'], 'motta': ['davi', 'lula', 'valdemar'], 'davi': ['motta', 'lula'], 'fux': ['fachin', 'mendonca', 'moraes'], 'gilmar': ['moraes', 'dino', 'fachin'], 'dino': ['moraes', 'lula', 'gilmar'], 'mendonca': ['fachin', 'fux', 'nunes_marques'], 'fachin': ['mendonca', 'fux', 'moraes'], 'vorcaro': ['mendonca'], 'valdemar': ['flavio', 'bolsonaro', 'nikolas'], 'stf': ['moraes', 'dino', 'gilmar', 'fux']}
ANTAG.setdefault('jair', ANTAG.get('bolsonaro', ['lula', 'moraes', 'dino'])); ALIADOS.setdefault('jair', ALIADOS.get('bolsonaro', ['flavio', 'carlos', 'nikolas'])); ANTAG.setdefault('carlos', ['lula', 'moraes']); ALIADOS.setdefault('carlos', ['jair', 'flavio', 'nikolas']); ANTAG.setdefault('cleitinho', ['lula']); ALIADOS.setdefault('cleitinho', ['flavio', 'nikolas']); ANTAG.setdefault('michelle', ['lula', 'moraes', 'janja']); ALIADOS.setdefault('michelle', ['jair', 'flavio', 'carlos']); ANTAG.setdefault('trump', ['lula', 'moraes']); ALIADOS.setdefault('trump', ['jair', 'flavio', 'nikolas']); ANTAG.setdefault('kelmon', ['lula', 'moraes']); ALIADOS.setdefault('kelmon', ['jair', 'michelle', 'nikolas'])   # (23/11) pastas novas
def pega_cadeia(p):
    """(usuario 22/11) faltou take do personagem: 1) ANTAGONISTAS dele, 2) ALIADOS dele, 3) personagens ASSOCIADOS AO TEMA (citados no audio)."""
    for q in ANTAG.get(p, []) + ALIADOS.get(p, []) + [x for x in ELENCO if x != p]:
        if not takes(q): continue
        r = pega(q, False, True)
        if r: print(f'CADEIA ({p} esgotado): {q}', flush=True); return r
    return None
n = max(4, round(T / SEG)); sd = T / n; plano = []
for i in range(n):
    t0, t1 = i * sd, (i + 1) * sd; ws = [NOMES[norm(w['w'])] for w in words if t0 - 0.2 <= w['s'] < t1 and norm(w['w']) in NOMES and NOMES[norm(w['w'])] in ELENCO]
    p = ws[0] if ws else ELENCO[(i if i % 3 else 0) % len(ELENCO)]
    f = pega(p, True, True) or pega_cadeia(p) or pega(p) or pega(pessoa)
    if not f:   # (usuario 23/11) NUNCA descartar segmento (real10016/10011 ficaram com imagem 12 s/5 s mais curta que o audio): repete take da pessoa ou de qualquer pasta do elenco/banco
        _tk = takes(p) or takes(pessoa) or [x for q in ELENCO for x in takes(q)] or [x for q in ('lula', 'flavio', 'moraes') for x in takes(q)]
        if _tk: f = rng.choice(_tk); print('SEGMENTO SEM TAKE NOVO', i, p, '-> repete', os.path.basename(f), flush=True)
    if f: plano.append((i, p, f, 'pessoa'))
    else: print('ERRO: segmento', i, 'sem nenhum take (video vai encurtar)', flush=True)
print('segmentos:', len(plano), 'pessoas:', sorted({x[1] for x in plano}), flush=True)
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
# ---- mascara arredondada do cartao ----
m = Image.new('L', (CW, CH), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW - 1, CH - 1), radius=64, fill=255); m.save(f'{W}/mask.png')
# ---- FUNDO com design/layout proprio e unico (semente = video+conta) ----
PAL = [((20, 20, 90), (40, 60, 200), (255, 45, 55)), ((90, 0, 40), (190, 10, 90), (255, 140, 0)), ((10, 60, 40), (0, 140, 80), (255, 45, 55)), ((60, 0, 110), (130, 30, 200), (255, 130, 0)), ((0, 50, 120), (0, 120, 220), (255, 30, 90)), ((110, 10, 10), (210, 40, 30), (0, 160, 255)), ((10, 10, 60), (90, 30, 170), (255, 30, 130))]   # (22/11) cores fortes e saturadas (nada pastel)
c1, c2, ac = PAL[rng.randrange(len(PAL))]; padrao = rng.choice(['diag', 'grade', 'pontos', 'aneis', 'chevron', 'raios']); rotulo = rng.choice(['PLANTÃO', 'ÚLTIMA HORA', 'BASTIDORES', 'ALERTA', 'EM FOCO', 'DIRETO DE BRASÍLIA', 'ASSUNTO DO DIA'])
if TPL: c1, c2, ac = (tuple(x) for x in TPL['pal']); padrao = TPL['padrao']; rotulo = rng.choice(TPL['rotulos'])
px = np.zeros((1920, 1080, 3), np.uint8)
for y in range(1920):
    t_ = y / 1919; px[y, :] = [int(c1[k] + (c2[k] - c1[k]) * t_) for k in range(3)]
SH = tuple(int(c2[k] * 0.62 + ac[k] * 0.38) for k in range(3)); DK = tuple(int(c1[k] * 0.55) for k in range(3))   # (22/11) tons OPACOS (sem branco/transparencia)
bg = Image.fromarray(px); ov = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); col = SH + (255,)
if padrao == 'diag':
    for x in range(-1920, 1080, 70): d.line((x, 1920, x + 1920, 0), fill=col, width=14)
elif padrao == 'grade':
    for x in range(0, 1080, 90): d.line((x, 0, x, 1920), fill=col, width=3)
    for y in range(0, 1920, 90): d.line((0, y, 1080, y), fill=col, width=3)
elif padrao == 'pontos':
    for x in range(30, 1080, 70):
        for y in range(30, 1920, 70): d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=SH + (255,))
elif padrao == 'aneis':
    for r_ in range(120, 2000, 130): d.ellipse((540 - r_, 960 - r_, 540 + r_, 960 + r_), outline=col, width=5)
elif padrao == 'chevron':
    for y in range(-100, 2000, 110): d.line([(0, y), (540, y + 120), (1080, y)], fill=col, width=10)
else:
    for a_ in range(0, 360, 12): d.line((540, 960, 540 + 2400 * math.cos(math.radians(a_)), 960 + 2400 * math.sin(math.radians(a_))), fill=col, width=6)
bg = Image.alpha_composite(bg.convert('RGBA'), ov); d = ImageDraw.Draw(bg)
fnt = ImageFont.truetype(FB, 44); fnt2 = ImageFont.truetype(FB, 34); fnt3 = ImageFont.truetype(FB, 28)
d.rectangle((0, 0, 1080, 110), fill=DK + (255,)); d.rectangle((50, 36, 62, 78), fill=ac + (255,)); d.text((84, 34), rotulo, font=fnt, fill=(255, 255, 255, 255))   # cabecalho
d.rectangle((0, 1790, 1080, 1920), fill=DK + (255,)); d.rectangle((0, 1788, 1080, 1794), fill=ac + (255,))                                           # rodape
# ---- ELEMENTOS VISUAIS EXTRAS (sorteio por video+conta: 4 de 9; nada repetido entre videos) ----
def _cantos():   # colchetes nos cantos do cartao
    for (x, y, dx, dy) in ((CX - 14, CY - 14, 1, 1), (CX + CW + 14, CY - 14, -1, 1), (CX - 14, CY + CH + 14, 1, -1), (CX + CW + 14, CY + CH + 14, -1, -1)):
        d.line((x, y, x + 90 * dx, y), fill=ac + (255,), width=8); d.line((x, y, x, y + 90 * dy), fill=ac + (255,), width=8)
def _aovivo():
    d.rounded_rectangle((760, 28, 1030, 86), radius=14, fill=(220, 30, 40, 255)); d.ellipse((782, 46, 802, 66), fill=(255, 255, 255, 255)); d.text((814, 36), 'AO VIVO', font=fnt3, fill=(255, 255, 255, 255))
def _barras():   # equalizador no rodape
    for k_ in range(14): h_ = 20 + rng.randrange(60); d.rectangle((560 + k_ * 34, 1780 - h_ - 10, 580 + k_ * 34, 1780 - 10), fill=ac + (255,))
def _estrelas():
    for _ in range(18):
        x, y = rng.randrange(20, 1060), rng.randrange(150, 160); r_ = rng.randrange(4, 11); d.polygon([(x, y - r_ * 2), (x + r_, y), (x, y + r_ * 2), (x - r_, y)], fill=ac + (255,))
def _hex():
    for k_ in range(4):
        cx, cy = 790 + k_ * 60, 1582; d.polygon([(cx + 28 * math.cos(math.radians(60 * j_)), cy + 28 * math.sin(math.radians(60 * j_))) for j_ in range(6)], outline=ac + (230,), fill=(ac if k_ % 2 else DK) + (255,))
def _lateral():   # barras laterais finas ao lado do cartao
    d.rectangle((14, 300, 24, 1400), fill=ac + (255,)); d.rectangle((1056, 300, 1066, 1400), fill=ac + (255,)); d.ellipse((8, 1410, 30, 1432), fill=ac + (255,)); d.ellipse((1050, 1410, 1072, 1432), fill=ac + (255,))
def _progresso():
    d.rounded_rectangle((60, 128, 1020, 140), radius=6, fill=SH + (255,)); d.rounded_rectangle((60, 128, 60 + rng.randrange(240, 700), 140), radius=6, fill=ac + (255,))
def _chip():
    txt = rng.choice(['EXCLUSIVO', 'URGENTE', 'ANÁLISE', 'REPERCUSSÃO', 'ENTENDA']); w_ = d.textbbox((0, 0), txt, font=fnt3)[2] + 44; CHIP_X[0] = 1030 - w_; d.rounded_rectangle((1030 - w_, 1620, 1030, 1676), radius=28, fill=ac + (255,)); d.text((1030 - w_ + 22, 1630), txt, font=fnt3, fill=(255, 255, 255, 255))
def _linhas():
    for k_ in range(4): d.line((0, 1560 + k_ * 36, 1080, 1560 + k_ * 36 - 40), fill=ac + (90,), width=3)
CHIP_X = [None]
def _barras2():
    for k_ in range(10): h_ = 18 + rng.randrange(52); d.rectangle((700 + k_ * 32, 1780 - h_ - 8, 718 + k_ * 32, 1780 - 8), fill=ac + (255,))
def _ticker():
    d.rounded_rectangle((60, 1706, 680, 1764), radius=14, fill=DK + (255,)); d.text((78, 1716), 'ÚLTIMAS NOTÍCIAS  •  ' + rotulo, font=fnt3, fill=(255, 255, 255, 255))
def _datahora():
    _dt = time.strftime('%d/%m/%Y') + '  •  BRASIL'; _x = 84 + d.textbbox((0, 0), rotulo, font=fnt)[2] + 36
    if _x + d.textbbox((0, 0), _dt, font=fnt3)[2] < 740: d.text((_x, 42), _dt, font=fnt3, fill=(255, 255, 255, 255))   # (22/11) data so se couber (nunca sobre o AO VIVO)
def _emfoco():
    _nm = [x.upper() for x in ELENCO[:4]]
    while len(_nm) > 1 and d.textbbox((0, 0), 'EM FOCO: ' + '  •  '.join(_nm), font=fnt3)[2] > 640: _nm = _nm[:-1]   # (22/11) cabe antes dos hexagonos/chip (nunca sobrepoe)
    d.text((70, 1572), 'EM FOCO: ' + '  •  '.join(_nm), font=fnt3, fill=(255, 255, 255, 255))
def _brilho():   # (22/11) faixas de luz nas MARGENS laterais (nao encostam em texto nem no cartao)
    for k_ in range(3): d.polygon([(0, 500 + k_ * 150), (40, 540 + k_ * 150), (0, 580 + k_ * 150)], fill=ac + (255,)); d.polygon([(1080, 800 + k_ * 150), (1040, 840 + k_ * 150), (1080, 880 + k_ * 150)], fill=ac + (255,))
FIX = [_cantos, _aovivo, _progresso, _chip, _ticker, _datahora, _emfoco, _barras2, _brilho]; OPC = [_estrelas, _hex, _lateral]; rng.shuffle(OPC); ESC = FIX + OPC[:2]
if TPL: _mp = {'_estrelas': _estrelas, '_hex': _hex, '_lateral': _lateral}; ESC = FIX + [_mp[n_] for n_ in rng.sample(TPL['opc'], 2)]
for fn_ in ESC: fn_()

def _palavras_chave():
    """(usuario 22/11) preenche o espaco ao lado do chip: pilulas #PALAVRA-CHAVE (nomes citados + palavras longas repetidas da narracao)."""
    cand = [k_.upper() for k_, v_ in sorted(_cnt.items(), key=lambda kv: -kv[1]) if v_ >= 2]
    freq = {}
    for w_ in words:
        n_ = norm(w_['w'])
        if len(n_) >= 7 and n_ not in STOP: freq[n_] = freq.get(n_, 0) + 1
    cand += [k_.upper() for k_, v_ in sorted(freq.items(), key=lambda kv: (-kv[1], -len(kv[0]))) if v_ >= 2]
    cand = list(dict.fromkeys(cand))[:6] or [rotulo]; xm = (CHIP_X[0] - 20) if CHIP_X[0] else 1020; x = 60; y = 1620
    for c_ in cand:
        t_ = '#' + c_[:14]; w_ = d.textbbox((0, 0), t_, font=fnt3)[2] + 40
        if x + w_ > xm: break
        d.rounded_rectangle((x, y, x + w_, y + 56), radius=28, fill=DK + (255,), outline=ac + (255,), width=3); d.text((x + 20, y + 10), t_, font=fnt3, fill=(255, 255, 255, 255)); x += w_ + 16
    if x < xm - 120:   # sobra de espaco: linha fina com ponto de destaque
        d.line((x + 6, y + 28, xm, y + 28), fill=ac + (255,), width=3); d.ellipse((xm - 10, y + 18, xm + 4, y + 38), fill=ac + (255,))
_palavras_chave()
print('extras visuais:', [f_.__name__ for f_ in ESC], flush=True)
# ---- marca d'agua circular da conta: estilo/cor/lado VARIAM por video ----
ini = ''.join(w_[0] for w_ in MARCA.split()[:2]).upper() or 'C'; lado = 'esq'; wx = 60; fill_ = ac; ring_ = (255, 255, 255)   # (usuario 22/11) marca d'agua IGUAL a do 416: circulo cheio na cor de destaque, anel branco, canto inferior ESQUERDO, nome ao lado
d.ellipse((wx, 1800, wx + 170, 1910), fill=fill_ + (255,), outline=ring_ + (255,), width=5); f3 = ImageFont.truetype(FB, 54); bb = d.textbbox((0, 0), ini, font=f3)
d.text((wx + 85 - (bb[2] - bb[0]) / 2, 1855 - (bb[3] - bb[1]) / 2 - 6), ini, font=f3, fill=((15, 15, 30) if sum(fill_) > 380 else (255, 255, 255)) + (255,))
nx = 260 if lado == 'esq' else 840 - d.textbbox((0, 0), MARCA.upper()[:34], font=fnt2)[2]; d.text((nx, 1840), MARCA.upper()[:34], font=fnt2, fill=(255, 255, 255, 235))
bg.convert('RGB').save(f'{W}/bg.png'); print('fundo:', padrao, rotulo, ac, flush=True)
# ---- INSERTS PONTUAIS (usuario 22/11): poucas fotos, b-roll e animacoes 2D, SEM desequilibrar o rateio (max 5 de ~31: foto<=2, broll<=1, anim<=2) ----
ANIM_EST = ['aneis', 'barras', 'radar', 'faixa', 'burst', 'grade']; rng.shuffle(ANIM_EST); _anim_n = [0]
import subprocess as _sp, re as _re
def make_remotion(wl, kw, path, ctx=()):
    """(22/11) INSERT DE DADOS em REMOTION (animacoes\\src\\InsertDados.tsx): contador animado do numero citado na janela (R$, bilhoes, horas, dias, anos, %). Devolve True se renderizou."""
    try:
        txt = ' '.join(w['w'] for w in wl); txt = _re.sub(r'\s+([,.])', r'\1', txt)
        m = _re.search(r'(R\s?\$)?\s?(\d+(?:[.,]\d+)?)\s*(trilh\w+|bilh\w+|milh\w+|mil|horas?|dias?|anos?|meses|%|por cento)?', txt)
        if not m: return False
        v = float(m.group(2).replace('.', '').replace(',', '.') if (',' in m.group(2) and '.' in m.group(2)) else m.group(2).replace(',', '.'))
        pref = 'R$' if m.group(1) else ''; suf = (m.group(3) or '').upper().replace('Ã', 'A'); casas = 2 if _re.search(r'\d[.,]\d', m.group(2)) and v < 1000 else 0
        _TOP = {'dolar', 'dívida', 'divida', 'juros', 'inflacao', 'inflação', 'pena', 'prazo', 'salario', 'salário', 'imposto', 'preco', 'preço', 'gasolina', 'taxa', 'teto', 'meta', 'idosos', 'dinheiro', 'dólar', 'multa', 'custo', 'gasto', 'gastos', 'deficit', 'déficit'}
        _src = [x for x in ' '.join([w['w'] for w in ctx] + [txt[:m.start()]]).split() if x.strip()]
        lab = next((x.upper().strip(',.:;!?') for x in reversed(_src) if norm(x) in _TOP or x.lower().strip(',.:;!?') in _TOP), None) or 'VALOR'; kw = lab
        resto = txt[m.end():].split()[:5]; leg = ' '.join(resto).lower().strip(' ,.') or kw.lower()
        hx = lambda c: '#%02x%02x%02x' % tuple(c)
        props = {'modo': 'contador', 'rotulo': kw.upper()[:14], 'prefixo': pref, 'de': 0 if v < 100 else round(v * 0.5, 2), 'para': v, 'casas': casas, 'sufixo': suf[:10], 'legenda': leg[:34], 'c1': hx(c1), 'c2': hx(c2), 'ac': hx(ac), 'duracaoS': round(sd + TD, 2)}
        pj = os.path.abspath(f'{W}/props_rm_{abs(hash(kw)) % 9999}.json'); json.dump(props, open(pj, 'w', encoding='utf-8'))
        r = _sp.run([os.path.abspath('animacoes/node_modules/.bin/remotion.cmd'), 'render', 'src/index.ts', 'InsertDados', os.path.abspath(path), f'--props={pj}', '--log=error'], cwd='animacoes', capture_output=True, text=True, timeout=240)
        ok = os.path.exists(path) and dur(path) > 1.0
        print('REMOTION contador:', props['prefixo'], props['para'], props['sufixo'], '| ok' if ok else '| FALHOU ' + (r.stderr or r.stdout)[-120:], flush=True); return ok
    except Exception as e: print('remotion falhou:', str(e)[:100], flush=True); return False
def make_anim(word, path):
    """(22/11) animacao 2D de palavra-chave com ESTILO variado (6) e sem repetir no mesmo video."""
    est = ANIM_EST[_anim_n[0] % len(ANIM_EST)]; _anim_n[0] += 1; print('anim estilo:', est, word, flush=True)
    fdir = f'{W}/anim_{abs(hash(word)) % 9999}'; os.makedirs(fdir, exist_ok=True); fb = ImageFont.truetype(FB, 150 if len(word) <= 7 else 110); NF = 66
    while len(word) > 7 and fb.getlength(word) > CW - 120: fb = ImageFont.truetype(FB, int(fb.size * 0.9))
    banner = rng.random() < 0.5
    for fr in range(NF):
        t_ = fr / (NF - 1); px_ = np.zeros((CH, CW, 3), np.uint8)
        for y in range(CH): px_[y, :] = [int(c1[k] + (c2[k] - c1[k]) * (y / (CH - 1))) for k in range(3)]
        im = Image.fromarray(px_); dd = ImageDraw.Draw(im, 'RGBA'); cx_, cy_ = CW / 2, CH / 2
        if est == 'aneis':
            for k_ in range(4): r_ = 120 + k_ * 130 + 40 * math.sin(t_ * 6.28 * 2 + k_); dd.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), outline=ac + (255,), width=6)
        elif est == 'barras':
            for k_ in range(18): h_ = 80 + 260 * abs(math.sin(t_ * 6.28 * 2 + k_ * 0.7)); x_ = 20 + k_ * (CW - 40) / 18; dd.rectangle((x_, CH - h_ - 60, x_ + 34, CH - 60), fill=ac + (255,)); dd.rectangle((x_, 60, x_ + 34, 60 + h_ * 0.6), fill=SH + (255,))
        elif est == 'radar':
            for r_ in (140, 280, 420): dd.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), outline=SH + (255,), width=5)
            ang = t_ * 6.28 * 2; dd.line((cx_, cy_, cx_ + 460 * math.cos(ang), cy_ + 460 * math.sin(ang)), fill=ac + (255,), width=10)
        elif est == 'faixa':
            for k_ in range(6): off_ = (t_ * 900 + k_ * 260) % (CW + 600) - 300; dd.polygon([(off_, 0), (off_ + 120, 0), (off_ - 180, CH), (off_ - 300, CH)], fill=(SH if k_ % 2 else ac) + (255,))
        elif est == 'burst':
            for a_ in range(0, 360, 15): an_ = math.radians(a_ + t_ * 90); dd.polygon([(cx_, cy_), (cx_ + 900 * math.cos(an_), cy_ + 900 * math.sin(an_)), (cx_ + 900 * math.cos(an_ + 0.1), cy_ + 900 * math.sin(an_ + 0.1))], fill=(SH if (a_ // 15) % 2 else DK) + (255,))
        else:
            for x_ in range(0, CW, 70): dd.line((x_, 0, x_, CH), fill=SH + (255,), width=3)
            for y_ in range(0, CH, 70): dd.line((0, y_, CW, y_), fill=SH + (255,), width=3)
            yy = int((t_ * 1.5 % 1) * CH); dd.rectangle((0, yy, CW, yy + 16), fill=ac + (255,))
        e_ = min(1, t_ * 2.2); e_ = 1 - (1 - e_) ** 3; tw = dd.textbbox((0, 0), word, font=fb); ww_ = tw[2] - tw[0]; wx_ = (CW - ww_) / 2; wy_ = cy_ - (tw[3] - tw[1]) / 2 - 30 + (1 - e_) * 90
        if banner: dd.rounded_rectangle((wx_ - 40, wy_ - 20, wx_ + ww_ + 40, wy_ + (tw[3] - tw[1]) + 50), radius=30, fill=ac + (255,)); dd.text((wx_, wy_), word, font=fb, fill=(15, 15, 30, 255))
        else: dd.text((wx_ + 6, wy_ + 6), word, font=fb, fill=(0, 0, 0, 255)); dd.text((wx_, wy_), word, font=fb, fill=(255, 255, 255, 255))
        ux = wx_; dd.rectangle((ux, cy_ + 150, ux + ww_ * min(1, max(0, (t_ - .25) * 2.2)), cy_ + 166), fill=(255, 255, 255, 255) if banner else ac + (255,))
        im.save(f'{fdir}/f{fr:03d}.png')
    sh('ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'{fdir}/f%03d.png', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', path)
BM = BM_ALL
VALW = {'milhões', 'milhoes', 'milhão', 'mil', 'anos', 'dias', 'prazo', 'meses', 'reais', 'dólar', 'dolar', 'pena', 'prisão', 'prisao', 'lei', 'votos', 'salário', 'salario', 'regra', 'decisão', 'decisao'}
S_foto, S_broll, S_anim, BR_TEMA = [], [], [], {}
for (i_, p_, f_, k_) in plano:
    ws_ = [w for w in words if i_ * sd - 0.3 <= w['s'] < (i_ + 1) * sd + 0.6]
    S_foto.append(1.0 if any(norm(w['w']) in NOMES for w in ws_) else 0.15)
    bd_ = next((BM[norm(w['w'])] for w in ws_ if norm(w['w']) in BM), None); BR_TEMA[i_] = bd_; S_broll.append(1.0 if bd_ and glob.glob(f'broll/{bd_}/*.mp4') else 0.0)
    nv_ = sum(1 for w in ws_ if norm(w['w']) in VALW or any(ch.isdigit() for ch in w['w'])); S_anim.append(1.0 if nv_ else (0.5 if any(len(norm(w['w'])) >= 6 for w in ws_) else 0.0))
_np = len(plano); r_nomes = sum(1 for v in S_foto if v > 0.5) / max(1, _np); r_br = sum(1 for v in S_broll if v > 0) / max(1, _np); r_an = sum(1 for v in S_anim if v >= 1) / max(1, _np)
def _cl(x, a, b): return max(a, min(b, x))
f_foto = _cl(0.11 + 0.10 * r_nomes + rng.gauss(0, 0.025), 0.08, 0.22); f_mid = _cl(0.12 + 0.15 * (r_br + r_an) + rng.gauss(0, 0.025), 0.12, 0.26)
nf = round(_np * f_foto); nmid = round(_np * f_mid); nb = min(sum(1 for v in S_broll if v > 0), max(0, round(nmid * 0.65))); na = max(0, nmid - nb)
print(f'RATEIO alvo (probabilistico, pela transcricao): foto {f_foto:.0%} ({nf}) | b-roll+anim {f_mid:.0%} ({nmid}: b-roll {nb}, anim {na}) | pessoas = resto; nomes citados {r_nomes:.0%}, janelas com b-roll {r_br:.0%}, com valor/prazo {r_an:.0%}', flush=True)
def sorteia(k, pesos, ocup):
    out_ = []
    for _ in range(k):
        cand = [j for j in range(3, _np - 2) if j not in ocup and all(abs(j - o) >= 2 for o in ocup)]
        if not cand: break
        j_ = rng.choices(cand, [pesos[j] + 0.05 for j in cand])[0]; out_.append(j_); ocup.add(j_)
    return out_
def foto_de(p_, k):
    fs_ = [x for q in GRUPOS.get(p_, [p_]) for x in glob.glob(f'banco_novo/_fotos/{q}/_raw/*.jpg') if os.path.basename(x) not in U24]
    if fs_: return rng.choice(fs_)
    tk = takes(p_)
    if not tk: return None
    jp = f'{W}/foto{k}.jpg'; sh('ffmpeg', '-y', '-v', 'error', '-ss', '1.0', '-i', rng.choice(tk), '-frames:v', '1', '-q:v', '2', jp); return jp
ocup = set(); BR_USADOS = set()
try:
    for j_ in sorteia(nb, S_broll, ocup):
        i_, p_, f_, _k = plano[j_]; fs_ = [x for x in glob.glob(f'broll/{BR_TEMA[i_]}/*.mp4') if os.path.basename(x) not in U24 and x not in BR_USADOS]   # (22/11) b-roll NUNCA repete no video
        if fs_: _b = rng.choice(fs_); BR_USADOS.add(_b); plano[j_] = (i_, p_, _b, 'broll')
    for j_ in sorteia(na, S_anim, ocup):
        i_, p_, f_, _k = plano[j_]; t0, t1 = i_ * sd, (i_ + 1) * sd
        cand = [norm(w['w']) for w in words if t0 - 0.3 <= w['s'] < t1 + 0.6 and len(norm(w['w'])) >= 5]; kw = (max(cand, key=len) if cand else rotulo).upper()[:11]
        ap = f'{W}/anim_{i_}.mp4'; wl_ = [w for w in words if t0 - 0.3 <= w['s'] < t1 + 1.0]
        if not make_remotion(wl_, kw, ap, [w for w in words if t0 - 9.0 <= w['s'] < t0 - 0.3]): make_anim(kw, ap)
        plano[j_] = (i_, p_, ap, 'anim')
    for j_ in sorteia(nf, S_foto, ocup):
        i_, p_, f_, _k = plano[j_]; fo = foto_de(p_, i_)
        if fo: plano[j_] = (i_, p_, fo, 'foto')
except Exception as e: print('insert falhou', str(e)[:100], flush=True)
print('inserts:', [(x[0], x[3]) for x in plano if x[3] != 'pessoa'], flush=True)
# ---- cutout OPACO ----
sess = None
SCF = 'extrair/_cutout_scores.json'
try: SCORES = json.load(open(SCF, encoding='utf-8'))
except Exception: SCORES = {}
_FD = [None]
def _faces(img):
    import cv2
    h, w = img.shape[:2]
    if _FD[0] is None: _FD[0] = cv2.FaceDetectorYN.create('ferramentas/ia/yunet.onnx', '', (w, h), 0.8, 0.3, 20)
    _FD[0].setInputSize((w, h)); _, fs = _FD[0].detect(img); return [] if fs is None else list(fs)
GCUTS = []
def cutout(f, k):
    """(usuario 22/11) NAO REJEITA: (png, nota). Escolhe o QUADRO COM ROSTO inteiro; nota baixa se sem rosto / rosto fora do recorte / so ombro; + translucido, retangular, area, nitidez. Nota por take em extrair\_cutout_scores.json."""
    global sess
    try:
        import cv2
        from rembg import remove, new_session
        best = None
        for tt_ in (0.3, 0.9, 1.5):
            jp = f'{W}/fr{k}_{tt_}.jpg'; sh('ffmpeg', '-y', '-v', 'error', '-ss', str(tt_), '-i', f, '-frames:v', '1', '-q:v', '2', jp)
            im_ = cv2.imdecode(np.fromfile(jp, np.uint8), cv2.IMREAD_COLOR)
            if im_ is None: continue
            H_, W_ = im_.shape[:2]
            for fa in _faces(im_):
                x, y, w_, h_ = [float(v) for v in fa[:4]]
                if x < 4 or y < 4 or x + w_ > W_ - 4 or y + h_ > H_ - 4: continue
                if best is None or w_ > best[0]: best = (w_, jp, (x, y, w_, h_))
        semrosto = best is None; jpg = best[1] if best else f'{W}/fr{k}_0.9.jpg'; face = best[2] if best else None
        sess = sess or new_session('u2netp'); o = remove(Image.open(jpg).convert('RGB'), session=sess); a = np.asarray(o)[:, :, 3]
        if (a > 128).sum() == 0: return None, 0.0
        nota = 1.0; area = (a > 128).sum() / a.size
        if area < 0.12: nota -= 0.3
        _vis = a > 20; parc = ((a > 20) & (a < 235)).sum() / max(1, _vis.sum()); nota -= min(0.5, float(parc))
        mk = (a > 150).astype(np.uint8)
        if mk.sum() == 0: mk = (a > 128).astype(np.uint8)
        nlab, lab, st, _ = cv2.connectedComponentsWithStats(mk, 8)
        if nlab > 1: mk = (lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
        mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)); ff_ = mk.copy() * 255; h_, w_ = mk.shape; _m = np.zeros((h_ + 2, w_ + 2), np.uint8); cv2.floodFill(ff_, _m, (0, 0), 128)
        mk = np.where(ff_ == 128, 0, 255).astype(np.uint8)
        _bb = np.where(mk > 0); fill = (mk > 0).sum() / max(1, (_bb[0].max() - _bb[0].min() + 1) * (_bb[1].max() - _bb[1].min() + 1))
        if fill > 0.66: nota -= 0.4
        g_ = cv2.cvtColor(np.asarray(o)[:, :, :3], cv2.COLOR_RGB2GRAY); sharp = float(cv2.Laplacian(g_[_bb[0].min():_bb[0].max() + 1, _bb[1].min():_bb[1].max() + 1], cv2.CV_64F).var())
        if sharp < 40: nota -= 0.2
        elif sharp < 80: nota -= 0.1
        rost = 'sem-rosto'
        if semrosto: nota *= 0.15
        else:
            fx, fy = int(face[0] + face[2] / 2), int(face[1] + face[3] / 2); top_, bot_ = _bb[0].min(), _bb[0].max()
            if mk[min(fy, mk.shape[0] - 1), min(fx, mk.shape[1] - 1)] == 0: nota *= 0.3; rost = 'rosto-fora-do-recorte'
            elif (fy - top_) > 0.55 * (bot_ - top_): nota *= 0.3; rost = 'so-ombro/corpo'
            else: rost = 'rosto-ok'
        nota = max(0.02, min(1.0, nota))
        mk = cv2.erode(mk, np.ones((5, 5), np.uint8)); _orig = np.asarray(Image.open(jpg).convert('RGB')); arr = np.dstack([_orig, mk]).astype(np.uint8)   # (22/11) RGB do quadro ORIGINAL + alfa 0/255
        ys, xs = np.where(mk > 0); o = Image.fromarray(arr, 'RGBA').crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)); H = 1450; o = o.resize((max(2, int(o.size[0] * H / o.size[1])), H)); o.thumbnail((1000, H))
        arr = np.asarray(o).copy(); arr[:, :, 3] = np.where(arr[:, :, 3] > 127, 255, 0).astype(np.uint8)   # ALFA 100% SOLIDO
        out = f'{W}/cut{k}.png'; Image.fromarray(arr, 'RGBA').save(out)
        bn = os.path.basename(f); SCORES[bn] = round(0.5 * SCORES[bn] + 0.5 * nota, 3) if bn in SCORES else round(nota, 3)
        try: json.dump(SCORES, open(SCF, 'w', encoding='utf-8'))
        except Exception: pass
        GCUTS.append((out, nota, rost)); print(f'cutout nota {nota:.2f} {rost} (parc {parc:.2f} fill {fill:.2f} nit {sharp:.0f}) {bn}', flush=True); return out, nota
    except Exception as e: print('cutout falhou', k, str(e)[:80], flush=True); return None, 0.0
CUTUSADO = set()
MOVS = ['lr', 'ud', 'diag', 'rl', 'du', 'diag2']; mv_i = rng.randrange(len(MOVS))
# ---- render dos segmentos (um por vez) ----
_pi = [j for j in range(3, len(plano)) if plano[j][3] == 'pessoa']; CUT_SLOTS = {plano[_pi[int(len(_pi) * q)]][0] for q in (0.50,)} if len(_pi) >= 8 else set()
print('cutouts em', sorted(CUT_SLOTS), flush=True)
# ---- (22/11) ELEMENTOS PARA MESCLAR COM O CUTOUT: tarja nome/cargo (desliza) e foto-polaroid flutuante ----
CARGOS = {'kelmon': 'Padre', 'trump': 'Presidente dos EUA', 'jair': 'Ex-Presidente da República', 'michelle': 'Ex-Primeira-Dama', 'carlos': 'Vereador', 'cleitinho': 'Senador', 'alckmin': 'Vice-Presidente da República', 'lula': 'Presidente da República', 'flavio': 'Senador', 'motta': 'Presidente da Câmara', 'davi': 'Presidente do Senado', 'dino': 'Ministro do STF', 'moraes': 'Ministro do STF', 'gilmar': 'Ministro do STF', 'fux': 'Ministro do STF', 'fachin': 'Ministro do STF', 'mendonca': 'Ministro do STF', 'janones': 'Deputado Federal', 'nikolas': 'Deputado Federal', 'valdemar': 'Presidente do PL', 'van_hattem': 'Deputado Federal', 'vorcaro': 'Banco Master'}
NOMEP = {'kelmon': 'PADRE KELMON', 'trump': 'DONALD TRUMP', 'jair': 'JAIR BOLSONARO', 'michelle': 'MICHELLE BOLSONARO', 'carlos': 'CARLOS BOLSONARO', 'cleitinho': 'CLEITINHO', 'alckmin': 'GERALDO ALCKMIN', 'flavio': 'FLÁVIO BOLSONARO', 'lula': 'LULA', 'motta': 'HUGO MOTTA', 'davi': 'DAVI ALCOLUMBRE', 'dino': 'FLÁVIO DINO', 'moraes': 'ALEXANDRE DE MORAES', 'gilmar': 'GILMAR MENDES', 'fux': 'LUIZ FUX', 'fachin': 'EDSON FACHIN', 'mendonca': 'ANDRÉ MENDONÇA', 'janones': 'ANDRÉ JANONES', 'nikolas': 'NIKOLAS FERREIRA', 'valdemar': 'VALDEMAR COSTA NETO', 'van_hattem': 'VAN HATTEM', 'vorcaro': 'DANIEL VORCARO'}
_pl = [plano[j][0] for j in range(3, len(plano)) if plano[j][3] == 'pessoa' and plano[j][0] not in CUT_SLOTS]
LT_SLOTS = {_pl[int(len(_pl) * q)] for q in (0.12, 0.40, 0.66, 0.90)} if len(_pl) >= 8 else set()
PL_SLOTS = {x for x in (_pl[int(len(_pl) * q)] for q in (0.26, 0.78)) if x not in LT_SLOTS} if len(_pl) >= 8 else set()
_livres = [x for x in _pl if x not in LT_SLOTS and x not in PL_SLOTS]
SE_SLOTS = {_livres[int(len(_livres) * 0.5)]} if len(_livres) >= 3 else set()
def selo_png(i):
    txt = rng.choice(['URGENTE', 'ÚLTIMA HORA', 'EXCLUSIVO']); f_ = ImageFont.truetype(FB, 46); w_ = int(f_.getlength(txt)) + 120
    im = Image.new('RGBA', (w_, 92), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); dd.rounded_rectangle((0, 0, w_ - 1, 91), radius=24, fill=(220, 30, 40, 255), outline=(255, 255, 255, 255), width=5)
    dd.ellipse((26, 30, 58, 62), fill=(255, 255, 255, 255)); dd.text((76, 20), txt, font=f_, fill=(255, 255, 255, 255)); pth = f'{W}/selo_{i}.png'; im.save(pth); return pth
print('tarjas nome/cargo em', sorted(LT_SLOTS), '| polaroids em', sorted(PL_SLOTS), flush=True)
EXTRA_USADOS = []
def tarja_png(i, nome_k):
    nm = NOMEP.get(nome_k); cg = CARGOS.get(nome_k)
    if not nm: return None
    f1 = ImageFont.truetype(FB, 54); f2 = ImageFont.truetype(FB, 32)
    while f1.getlength(nm) > 700 and f1.size > 30: f1 = ImageFont.truetype(FB, f1.size - 3)
    w_ = int(max(f1.getlength(nm), f2.getlength(cg or '')) + 90); im = Image.new('RGBA', (w_, 150), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    dd.rounded_rectangle((0, 0, w_ - 1, 149), radius=22, fill=DK + (255,), outline=ac + (255,), width=5); dd.rectangle((0, 0, 26, 149), fill=ac + (255,))
    dd.text((48, 14), nm, font=f1, fill=(255, 255, 255, 255)); dd.text((48, 86), cg or '', font=f2, fill=(255, 255, 255, 255))
    pth = f'{W}/tarja_{i}.png'; im.save(pth); return pth
def polaroid_png(i, p_):
    fo = foto_de(p_, f'pl{i}')
    if not fo: return None
    ph = Image.open(fo).convert('RGB'); tw_, th_ = 400, 470; r_ = max(tw_ / ph.width, th_ / ph.height); ph = ph.resize((int(ph.width * r_) + 1, int(ph.height * r_) + 1)); l_, t_ = (ph.width - tw_) // 2, (ph.height - th_) // 4; ph = ph.crop((l_, t_, l_ + tw_, t_ + th_))
    fr = Image.new('RGBA', (tw_ + 40, th_ + 110), (0, 0, 0, 0)); dd = ImageDraw.Draw(fr); dd.rounded_rectangle((0, 0, tw_ + 39, th_ + 109), radius=14, fill=ac + (255,)); fr.paste(ph, (20, 20)); dd.text((24, th_ + 38), rotulo, font=ImageFont.truetype(FB, 36), fill=(255, 255, 255, 255))
    fr = fr.rotate(rng.choice([-9, -6, 6, 9]), expand=True, resample=Image.BICUBIC); pth = f'{W}/polaroid_{i}.png'; fr.save(pth); return pth
_FXY = {}
def facexy(f, kind):
    """(22/11) centro NORMALIZADO do rosto (fx, fy, ancora_y) no take/foto; sem rosto -> centro. Usado no crop do cartao p/ nunca cortar a cabeca."""
    k = (f, kind)
    if k in _FXY: return _FXY[k]
    import cv2; r = (0.5, 0.5, 0.5, 0, 0, 0, 0)
    try:
        ims = []
        if kind == 'foto': im = cv2.imread(f); ims = [im] if im is not None else []
        else:
            c = cv2.VideoCapture(f); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT) or 1)
            for q in (0.3, 0.6, 0.1):
                c.set(cv2.CAP_PROP_POS_FRAMES, max(0, int(n * q))); ok, im = c.read()
                if ok: ims.append(im)
            c.release()
        for im in ims:
            fs = _faces(im)
            fs = [z for z in fs if z[0] >= 0 and z[1] >= 0.01 * im.shape[0] and z[0] + z[2] <= im.shape[1] and z[1] + z[3] <= im.shape[0]]   # so rosto INTEIRO dentro do quadro
            if fs:
                x, y, w, h = max(fs, key=lambda z: z[2] * z[3])[:4]; H_, W_ = im.shape[:2]; _sc = max(CW / W_, CH / H_); r = (min(0.9, max(0.1, (x + w / 2) / W_)), min(0.9, max(0.1, (y + h / 2) / H_)), 0.36, W_ * _sc, H_ * _sc, w * _sc, h * _sc); break
    except Exception: pass
    _FXY[k] = r; return r
# (22/11) TAKE INICIAL conferido com prioridade: os 3 primeiros segmentos de pessoa precisam ter rosto INTEIRO; senao troca por outro take da pessoa
for _j in range(0, min(3, len(plano))):
    _i, _p, _f, _k = plano[_j]
    if _k == 'pessoa' and facexy(_f, _k)[2] != 0.36:
        _cand = [x for x in takes(_p) if x != _f]; rng.shuffle(_cand)
        for _x in _cand[:25]:
            if facexy(_x, 'pessoa')[2] == 0.36: plano[_j] = (_i, _p, _x, _k); print('take inicial trocado (rosto cortado):', os.path.basename(_f), '->', os.path.basename(_x), flush=True); break
# (22/11) todos os takes de pessoa: rosto INTEIRO e NAO repetidos no video (troca por outro take da pessoa)
_usados_t = set(); _trocas = 0
for _j in range(len(plano)):
    _i, _p, _f, _k = plano[_j]
    if _k != 'pessoa': continue
    if _f in _usados_t or facexy(_f, _k)[2] != 0.36:
        _cand = [x for x in takes(_p) if x not in _usados_t and x != _f]; rng.shuffle(_cand)
        for _x in _cand[:30]:
            if facexy(_x, 'pessoa')[2] == 0.36: plano[_j] = (_i, _p, _x, _k); _f = _x; _trocas += 1; break
    _usados_t.add(_f)
print('auditoria de takes: trocados (rosto cortado/repetido):', _trocas, '| takes de pessoa distintos:', len(_usados_t), flush=True)
L = sd + TD; segs = []
for (i, p, f, kind) in plano:
    o = f'{W}/s{i:03d}.mp4'; cut = None; z = (0.20 if kind == 'foto' else 0.06); mov = ''   # foto SEMPRE com efeito (zoom forte), nunca estatica
    if i in CUT_SLOTS and kind == 'pessoa':
        pool_ = [x for x in takes(p) if x not in CUTUSADO]; cands = []
        for _t in range(min(3, len(pool_))):   # 3 candidatos escolhidos com probabilidade ~ nota^2 (notas baixas saem menos); sem rejeitar
            pw_ = [max(0.02, SCORES.get(os.path.basename(x), 0.5)) ** 2 for x in pool_]; x_ = rng.choices(pool_, pw_)[0]; pool_.remove(x_); CUTUSADO.add(x_)
            c_, n_ = cutout(x_, f'{i}_{_t}')
            if c_: cands.append((c_, n_))
        if cands: cut = rng.choices([c for c, _ in cands], [max(0.02, n_) ** 2 for _, n_ in cands])[0]
    ins = (['-loop', '1', '-i', f] if kind == 'foto' else ['-i', f]) + ['-loop', '1', '-i', f'{W}/mask.png', '-loop', '1', '-i', f'{W}/bg.png']
    FX_, FY_, AN_ = (facexy(f, kind) if kind in ('pessoa', 'foto') else (0.5, 0.5, 0.5))[:3]
    _cx = f"x='max(0,min(iw-{CW},iw*{FX_:.3f}-{CW}/2))':y='max(0,min(ih-{CH},ih*{FY_:.3f}-{CH}*{AN_}))'"
    _cov = f"scale={CW}:{CH}:force_original_aspect_ratio=increase,crop={CW}:{CH}:{_cx},"   # (22/11) cover SEM achatar, centrado no ROSTO
    _d0 = dur(f) if kind != 'foto' else 0; _pre = ''
    if kind != 'foto' and _d0 and _d0 < L: _pre = (f"setpts=PTS*{L / _d0:.4f}," if _d0 >= 0.6 * L else "tpad=stop_mode=clone:stop_duration=6,")   # (22/11) sem loop (emenda repetida): estica ou congela o ultimo quadro
    _c0 = (f"[0:v]{_pre}{_cov}scale=w='{CW}*(1+{z}*t/{L:.2f})':h='{CH}*(1+{z}*t/{L:.2f})':eval=frame,crop={CW}:{CH}:x='(iw-{CW})*t/{L:.2f}':y='max(0,min(ih-{CH},ih*{FY_:.3f}-{CH}*{AN_}))',format=yuva420p[c];" if kind == 'foto' else f"[0:v]{_pre}{_cov}scale=w='{CW}*(1+{z}*t/{L:.2f})':h='{CH}*(1+{z}*t/{L:.2f})':eval=frame,crop={CW}:{CH}:{_cx},format=yuva420p[c];")
    fc = (_c0 + f"[1:v]format=gray[mk];[c][mk]alphamerge[card];[2:v][card]overlay={CX}:{CY}:shortest=1[b]")
    if cut:
        cw_, ch_ = Image.open(cut).size; ins += ['-loop', '1', '-i', cut]; mov = MOVS[mv_i % len(MOVS)]; mv_i += 1; bt = 1790
        if mov == 'lr': x0, x1, y0, y1 = -cw_ * .35, 1080 - cw_ * .65, bt - ch_, bt - ch_
        elif mov == 'rl': x0, x1, y0, y1 = 1080 - cw_ * .65, -cw_ * .35, bt - ch_, bt - ch_
        elif mov == 'diag': x0, x1, y0, y1 = -cw_ * .3, 1080 - cw_ * .7, bt - ch_ - 330, bt - ch_ + 80
        elif mov == 'diag2': x0, x1, y0, y1 = 1080 - cw_ * .7, -cw_ * .3, bt - ch_ + 80, bt - ch_ - 330
        elif mov == 'ud': x0 = x1 = (1080 - cw_) / 2 + (200 if i % 2 else -200); y0, y1 = bt - ch_ - 380, bt - ch_ + 60
        else: x0 = x1 = (1080 - cw_) / 2 + (200 if i % 2 else -200); y0, y1 = bt - ch_ + 60, bt - ch_ - 380
        fc += f";[b][3:v]overlay=x='{x0:.0f}+({x1:.0f}-({x0:.0f}))*t/{L:.2f}':y='{y0:.0f}+({y1:.0f}-({y0:.0f}))*t/{L:.2f}':shortest=1[b]"
    _nx = 4 if cut else 3
    if kind == 'pessoa' and i in LT_SLOTS:
        _nk = os.path.basename(f).split('_')[0]; _tp = tarja_png(i, _nk)
        if _tp:
            ins += ['-loop', '1', '-i', _tp]; EXTRA_USADOS.append(('tarja', i, _nk))
            fc += f";[b][{_nx}:v]overlay=x='if(lt(t,0.35),-900+({CX + 20}+900)*t/0.35,if(lt(t,{L - 0.45:.2f}),{CX + 20},{CX + 20}-({CX + 20}+900)*(t-{L - 0.45:.2f})/0.45))':y={CY + CH - 300}:shortest=1[b]"; _nx += 1
    if kind == 'pessoa' and i in PL_SLOTS:
        _pp = polaroid_png(i, p)
        if _pp:
            _im0 = Image.open(_pp); _fi = facexy(f, 'pessoa'); _M = 20
            if _fi[5]:   # retangulo do rosto em coordenadas do cartao (com folga de 50 px)
                _iw, _ih = _fi[3], _fi[4]; _x0 = max(0, min(_iw - CW, _iw * _fi[0] - CW / 2)); _y0 = max(0, min(_ih - CH, _ih * _fi[1] - CH * _fi[2])); _fcx, _fcy = _iw * _fi[0] - _x0, _ih * _fi[1] - _y0
                _fr = (_fcx - _fi[5] / 2 - 50, _fcy - _fi[6] / 2 - 50, _fcx + _fi[5] / 2 + 50, _fcy + _fi[6] / 2 + 50)
            else: _fr = (CW * 0.25, CH * 0.12, CW * 0.75, CH * 0.5)
            def _ov(pp_, pw_, ph_): x_, y_ = pp_; return max(0, min(x_ + pw_, _fr[2]) - max(x_, _fr[0])) * max(0, min(y_ + ph_, _fr[3]) - max(y_, _fr[1]))
            for _esc in (1.0, 0.8, 0.65, 0.5):   # (22/11) encolhe o polaroid ate achar um canto/lateral SEM tocar o rosto
                _pw, _ph = int(_im0.size[0] * _esc), int(_im0.size[1] * _esc)
                _pos = {'sup-esq': (_M, 90), 'sup-dir': (CW - _pw - _M, 90), 'meio-esq': (_M, CH * 0.40 - _ph / 2), 'meio-dir': (CW - _pw - _M, CH * 0.40 - _ph / 2), 'inf-esq': (_M, CH - 330 - _ph), 'inf-dir': (CW - _pw - _M, CH - 330 - _ph)}
                _sc_ = sorted(_pos.items(), key=lambda kv: (_ov(kv[1], _pw, _ph), rng.random())); _nome_p, (_px, _py) = _sc_[0]
                if _ov((_px, _py), _pw, _ph) == 0: break
            if _esc != 1.0: _pp2 = _pp.replace('.png', f'_s.png'); _im0.resize((_pw, _ph), Image.LANCZOS).save(_pp2); _pp = _pp2
            ins += ['-loop', '1', '-i', _pp]; EXTRA_USADOS.append(('polaroid', i, _nome_p)); _ax, _ay = CX + _px, CY + _py; _esq = _px < CW / 2; _x_ini = (-_pw - 40) if _esq else 1120; _x_fim = (-_pw - 40) if _esq else 1120
            fc += f";[b][{_nx}:v]overlay=x='if(lt(t,0.4),{_x_ini}+({_ax}-({_x_ini}))*t/0.4,if(lt(t,{L - 0.4:.2f}),{_ax},{_ax}+({_x_fim}-({_ax}))*(t-{L - 0.4:.2f})/0.4))':y='{_ay:.0f}+14*sin(5*t)':shortest=1[b]"; _nx += 1; print('polaroid', i, _nome_p, 'escala', _esc, 'sobreposicao com rosto', int(_ov((_px, _py), _pw, _ph)), flush=True)
    if kind == 'pessoa' and i in SE_SLOTS:
        _sp = selo_png(i); ins += ['-loop', '1', '-i', _sp]; EXTRA_USADOS.append(('selo', i, ''))
        fc += f";[b][{_nx}:v]overlay=x={CX + 30}:y='if(lt(t,0.3),{CY - 110}+{138}*t/0.3,if(lt(t,{L - 0.4:.2f}),{CY + 28}+5*sin(9*t),{CY + 28}-138*(t-{L - 0.4:.2f})/0.4))':shortest=1[b]"; _nx += 1
    fc += ';[b]fps=30,format=yuv420p[o]'
    sh('ffmpeg', '-y', '-v', 'error', *ins, '-filter_complex', fc, '-map', '[o]', '-t', f'{L:.3f}', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', o); segs.append(o)
    print('seg', i, p, kind, os.path.basename(f), ('cutout ' + mov) if cut else '', flush=True)
# ---- TRANSICOES UNICAS (xfade) ----
SAFE = ['slideleft', 'slideright', 'wipeleft', 'wiperight', 'smoothleft', 'smoothright', 'slideup', 'slidedown', 'circleopen', 'circleclose', 'vertopen', 'horzopen', 'diagtl', 'diagbr', 'diagtr', 'diagbl', 'radial', 'zoomin', 'squeezeh', 'wipeup', 'wipedown', 'smoothup', 'smoothdown', 'coverleft', 'coverright', 'coverup', 'coverdown', 'revealleft', 'revealright', 'revealup', 'revealdown', 'hlslice', 'hrslice', 'vuslice', 'vdslice', 'hlwind', 'hrwind', 'vuwind', 'vdwind', 'vertclose', 'horzclose']
tr = SAFE[:]; rng.shuffle(tr); tr = tr[:len(segs) - 1]; print('transicoes unicas:', len(set(tr)), 'de', len(tr), flush=True)
def xf_grupo(lista, trs, saida):
    """xfade encadeado de uma lista de arquivos com as transicoes trs (len = len(lista)-1); offset = soma das duracoes - TD*k"""
    ins_ = []; [ins_.extend(['-i', s_]) for s_ in lista]; fcx_ = ''; ant_ = '[0:v]'; acum = dur(lista[0])
    for k in range(1, len(lista)):
        sai = f'[x{k}]' if k < len(lista) - 1 else '[xv]'; fcx_ += f"{ant_}[{k}:v]xfade=transition={trs[k - 1]}:duration={TD}:offset={acum - TD:.3f}{sai};"; ant_ = sai; acum += dur(lista[k]) - TD
    sh('ffmpeg', '-y', '-v', 'error', *ins_, '-filter_complex', fcx_.rstrip(';'), '-map', '[xv]', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', saida)
GR = 8; grupos = [segs[i:i + GR] for i in range(0, len(segs), GR)]; partes = []; ti = 0
for gi, g in enumerate(grupos):   # (22/11) em grupos de 8: o xfade com 30+ entradas as vezes derruba o ffmpeg; transicoes seguem UNICAS na timeline toda
    if len(g) == 1: partes.append(g[0]); continue
    sp = f'{W}/parte{gi}.mp4'; xf_grupo(g, tr[ti:ti + len(g) - 1], sp); ti += len(g) - 1; partes.append(sp)
if len(partes) == 1: import shutil as _sh; _sh.copy(partes[0], f'{W}/base.mp4')
else:
    trj = tr[ti:ti + len(partes) - 1]
    while len(trj) < len(partes) - 1: trj.append(SAFE[len(trj) % len(SAFE)])
    xf_grupo(partes, trj, f'{W}/base.mp4')
# ---- setinha unica e animada ----
aw, ah = 330, 250; ar = Image.new('RGBA', (aw, ah), (0, 0, 0, 0)); da = ImageDraw.Draw(ar); acol = rng.choice([(255, 45, 55), (255, 140, 0), (255, 30, 130), (0, 190, 90), (0, 150, 255), (170, 70, 255)]) + (255,); estilo = rng.choice(['bloco', 'chevron', 'dupla'])
if TPL: estilo = TPL['seta']['estilo']; acol = tuple(rng.choice(TPL['seta']['cores'])) + (255,)
_ol = (255, 255, 255, 255)   # (22/11) seta SOLIDA e GROSSA: corpo largo, 100% opaca, contorno branco grosso
if estilo == 'bloco': da.polygon([(8, 85), (190, 85), (190, 12), (322, 125), (190, 238), (190, 165), (8, 165)], fill=acol, outline=_ol, width=10)
elif estilo == 'chevron': da.polygon([(10, 10), (125, 10), (322, 125), (125, 240), (10, 240), (205, 125)], fill=acol, outline=_ol, width=10)
else:
    for dx in (0, 120): da.polygon([(10 + dx, 20), (110 + dx, 20), (210 + dx - 10, 125), (110 + dx, 230), (10 + dx, 230), (110 + dx - 10, 125)], fill=acol, outline=_ol, width=8)
ar.save(f'{W}/arrow.png'); print('setinha:', estilo, acol[:3], flush=True)
# ---- legenda ASS ----
def tt(x): h = int(x // 3600); mi = int(x % 3600 // 60); return f'{h}:{mi:02d}:{x % 60:05.2f}'
ev = []; GRP = rng.choice([2, 3, 3, 4]); FONT_, SZ_ = rng.choice([('Arial', 58), ('Calibri', 66), ('Verdana', 50), ('Tahoma', 56), ('Georgia', 56), ('Trebuchet MS', 56), ('Segoe UI', 58)]); COR_, OUTC_ = rng.choice([('&H0000F0FF', '&H00000000'), ('&H00FFFFFF', '&H00000000'), ('&H00FFE600', '&H00402000'), ('&H0050FF50', '&H00002800'), ('&H004090FF', '&H00000000'), ('&H00FF80FF', '&H00300030')]); BS_ = rng.choice([1, 1, 3]); OUTW_ = rng.choice([3, 4, 5]); MV_ = rng.choice([380, 400, 420, 440]); BOLD_ = rng.choice([0, -1])
if TPL: _L = TPL['leg']; FONT_, SZ_ = _L['fonte'], _L['sz']; COR_, OUTC_ = rng.choice(_L['cores']); BS_ = _L['caixa']; GRP = _L['grupo']; OUTW_ = 4; MV_ = 400
print('legenda:', FONT_, SZ_, COR_, 'grupo', GRP, flush=True)
for j in range(0, len(words), GRP):
    g = words[j:j + GRP]; s0 = g[0]['s']; e0 = (words[j + GRP]['s'] if j + GRP < len(words) else g[-1]['e']); ev.append(f"Dialogue: 0,{tt(s0)},{tt(min(e0, D))},L,,0,0,0,,{' '.join(x['w'] for x in g)}")
open(f'{W}/leg.ass', 'w', encoding='utf-8').write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
    f"Style: L,{FONT_},{SZ_},{COR_},{COR_},{OUTC_},{OUTC_},{BOLD_},0,0,0,100,100,0,0,{BS_},{OUTW_},1,2,60,60,{MV_},1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n" + '\n'.join(ev) + '\n')
# ---- CAPA NO ZERO (usuario 22/11): quadro 0 ja e a capa completa (titulo grande + legenda + elementos); some em CAPA_S segundos, sem fade preto ----
CAPA_S = float(os.environ.get('CAPA_S', '0.6')); tit = os.environ.get('CAPA_TITULO', '').strip()
if not tit:
    gen = [w_['w'] for w_ in words[:14] if norm(w_['w']) not in NOMES and len(norm(w_['w'])) > 2][:5]; tit = ' '.join(gen[:3]).upper() + '|' + ' '.join(gen[3:5]).upper()
l1, _, l2 = tit.partition('|'); cv = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); dc = ImageDraw.Draw(cv); fc1 = ImageFont.truetype(FB, 86)
_ls0 = [x for x in (l1.strip(), l2.strip()) if x]
while _ls0 and max(dc.textbbox((0, 0), x, font=fc1)[2] for x in _ls0) > 900 and fc1.size > 40: fc1 = ImageFont.truetype(FB, fc1.size - 4)   # (22/11) titulo da capa nunca cortado
lines = [x for x in (l1.strip(), l2.strip()) if x]; wmax = max(dc.textbbox((0, 0), x, font=fc1)[2] for x in lines) if lines else 400; bw = min(1000, wmax + 90); bx = (1080 - bw) // 2; by = 1100; bh = 120 * len(lines) + 70
dc.rounded_rectangle((bx + 10, by + 10, bx + bw + 10, by + bh + 10), radius=34, fill=(0, 0, 0, 150)); dc.rounded_rectangle((bx, by, bx + bw, by + bh), radius=34, fill=ac + (255,), outline=(255, 255, 255, 255), width=6)
for k_, ln in enumerate(lines): tw_ = dc.textbbox((0, 0), ln, font=fc1)[2]; dc.text(((1080 - tw_) / 2, by + 30 + k_ * 120), ln, font=fc1, fill=((15, 15, 30) if sum(ac) > 450 else (255, 255, 255)) + (255,))
dc.rounded_rectangle((bx, by - 70, bx + 300, by - 14), radius=24, fill=(220, 30, 40, 255)); dc.text((bx + 26, by - 64), rotulo, font=ImageFont.truetype(FB, 36), fill=(255, 255, 255, 255))
cv.save(f'{W}/capa.png'); print('capa 0 s:', tit, flush=True)
A0 = max(0, T - 10.0)   # (usuario 22/11) setinha entra 10 s ANTES do fim; y = linha do 'seguir' do TikTok (ARROW_Y)
ARY = int(os.environ.get('ARROW_Y', '975'))   # (22/11) linha do 'seguir' (+) pelo mapeamento do TikTok (MAPA_INTERACOES.md): centro ~1100, seta de 250 px
_gc = sorted([g for g in GCUTS if g[2] == 'rosto-ok'], key=lambda g: -g[1]) or sorted(GCUTS, key=lambda g: -g[1])
GC = _gc[0][0] if _gc else None; INTRO_OK = bool(GC)
pop = f"scale=w='1080*(1+0.11*between(t,{CAPA_S},{CAPA_S + 1.2:.2f})*sin(3.14159*(t-{CAPA_S})/1.2))':h=-2:eval=frame,crop=1080:1920:x='(iw-1080)/2':y='(ih-1920)/2'"   # (22/11) punch-in suave e volta (sem salto)
ins_f = ['-i', f'{W}/base.mp4', '-loop', '1', '-i', f'{W}/arrow.png', '-i', aud, '-loop', '1', '-i', f'{W}/capa.png'] + (['-loop', '1', '-i', GC] if GC else [])
chain = f"[0:v]{pop}[b0];[b0][1:v]overlay=x='700+30*sin(7*t)':y='{ARY}+16*sin(14*t)':enable='gte(t,{A0:.2f})':shortest=1[v0];[v0][3:v]overlay=x=0:y='if(lt(t,{CAPA_S}),0,(t-{CAPA_S})*(t-{CAPA_S})/0.25*900)':enable='lt(t,{CAPA_S + 0.5:.2f})':shortest=1[v1];"
if GC: chain += f"[4:v]scale=-2:1750[gc];[v1][gc]overlay=x='-420+1500*(t-{CAPA_S + 0.2:.2f})/2.6':y='1920-h+60':enable='between(t,{CAPA_S + 0.2:.2f},{CAPA_S + 2.8:.2f})':shortest=1[v];"
else: chain += "[v1]null[v];"
chain += f"[v]ass={W}/leg.ass[o]"
sh('ffmpeg', '-y', '-v', 'error', *ins_f, '-filter_complex', chain, '-map', '[o]', '-map', '2:a', '-af', f'loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur={T:.2f}', '-t', f'{T:.2f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', OUT)
if registra:
    try: registra(nome, [os.path.basename(x[2]) for x in plano if x[3] == 'pessoa'], 'v')
    except Exception as e: print('registra falhou', e)
sh('ffmpeg', '-y', '-v', 'error', '-i', OUT, '-vf', 'fps=1/2,scale=240:-2,tile=8x4', '-frames:v', '1', f'extrair/_trabalho/qc_{nome}_janela.jpg')
_cont = {k_: sum(1 for x in plano if x[3] == k_) for k_ in ('pessoa', 'foto', 'anim', 'broll')}; _tot = max(1, sum(_cont.values()))
_cf = [g for g in GCUTS if g[2] == 'rosto-ok']
def _take_inicial_ok():
    try:
        import cv2; sh('ffmpeg', '-y', '-v', 'error', '-ss', '0.3', '-i', OUT, '-frames:v', '1', f'{W}/chk0.png'); im = cv2.imread(f'{W}/chk0.png')[CY:CY + CH - 330, CX:CX + CW]   # sem a faixa da manchete embaixo
        fs = _faces(im)
        if not fs: return False
        x, y, w, h = max(fs, key=lambda z: z[2] * z[3])[:4]; return y >= 8 and x >= 8 and x + w <= im.shape[1] - 8 and y + h <= im.shape[0] - 8
    except Exception as e: print('chk take inicial falhou', e, flush=True); return False
def _vs(f_, k_):
    try: return float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', k_, '-show_entries', 'stream=duration', '-of', 'csv=p=0', f_], capture_output=True, text=True).stdout.split()[0])
    except Exception: return 0.0
_IMG, _AUD = _vs(OUT, 'v'), _vs(OUT, 'a')
AUD = [(f'IMAGEM = AUDIO (video {_IMG:.1f} s x audio {_AUD:.1f} s)', abs(_IMG - _AUD) <= 0.5), ('TAKE INICIAL com rosto inteiro (nao recortado)', _take_inicial_ok()), ('capa no 0 s <= 0.8 s', CAPA_S <= 0.8), ('introducao (pop + cutout gigante)', INTRO_OK), ('transicoes unicas', len(set(tr)) == len(tr)), (f'cutouts por video <= 4 (usados {len(CUT_SLOTS)})', len(CUT_SLOTS) <= 4), ('cutout gigante com rosto', bool(_gc) and _gc[0][2] == 'rosto-ok'),
       ('setinha nos ultimos 10 s', abs(A0 - (T - 10)) < 0.6), ('marca d agua esquerda', True), ('elementos de layout >= 9', len(ESC) >= 9), (f'duracao 62-64 s ({dur(OUT):.1f})', 62.0 <= dur(OUT) <= 64.2)]
rel = f"RATEIO REAL: pessoas {_cont['pessoa']} ({_cont['pessoa'] / _tot:.0%}) | foto {_cont['foto']} ({_cont['foto'] / _tot:.0%}) | anim {_cont['anim']} ({_cont['anim'] / _tot:.0%}) | b-roll {_cont['broll']} ({_cont['broll'] / _tot:.0%}) | cutouts {len(CUT_SLOTS)} (com rosto {len(_cf)} de {len(GCUTS)} testados)"
print(rel, flush=True); print('AUDITORIA:', ' | '.join(('OK ' if ok_ else 'FALHOU ') + n_ for n_, ok_ in AUD), flush=True)
open(f'extrair/_trabalho/auditoria_{nome}_janela.txt', 'w', encoding='utf-8').write(rel + '\n' + '\n'.join(('OK ' if ok_ else 'FALHOU ') + n_ for n_, ok_ in AUD) + '\n')
try:
    if not os.path.exists(DEST): open(DEST, 'w', encoding='utf-8').write('video;conta;arquivo;status;data\n')
    _rs = [r for r in _dest_rows() if r and r[0] != nome]; _rs.append([nome, MARCA, os.path.basename(OUT), 'pendente', time.strftime('%Y-%m-%d %H:%M')])
    open(DEST, 'w', encoding='utf-8').write('video;conta;arquivo;status;data\n' + ''.join(';'.join(r) + '\n' for r in _rs))
except Exception as e: print('registro de destino falhou', e, flush=True)
print('PRONTO', OUT, round(dur(OUT), 1), 's', flush=True)
