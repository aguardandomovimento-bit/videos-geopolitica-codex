r"""Montagem estilo @fenofuturo1 com banco NOVO (banco_novo\<pasta>\): falou X = aparece X, corte no inicio da palavra, legenda de 1 palavra,
abertura P&B com foto (dedo do meio) embaixo, adesivos, setinha, sons variados. Quadro 0 nitido = capa.
uso (venv-whisper): python ferramentas\montar_sync.py <nome> <pasta_inicial> [foto_abertura.png] [seed]
Entrada: audios\<nome>.mp3 + extrair\_audio\<nome>.json. Saida: extrair\postar\<nome>_v2.mp4 + extrair\_trabalho\<nome>_log.txt.
Recusa (sai com erro) se a sincronia for menor que SYNC_MIN (padrao 70)."""
import os, sys, re, glob, json, random, shutil, subprocess, unicodedata, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, 'ferramentas')
import polir as PL
import time as _t; _T0 = _t.time()
nome, inicial = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lote_excl as _LX; print('LOTE_EXCL: takes/fotos de outros videos do lote fora:', _LX.ativar(nome), flush=True)   # 13/11 usuario: take nao repete no lote
foto = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-' else None
seed = int(sys.argv[4]) if len(sys.argv) > 4 else random.randrange(1 << 30)
rng = random.Random(seed); FPS = 30; BN = 'banco_novo'; SYNC_MIN = float(os.environ.get('SYNC_MIN', '70'))
W = os.path.join('extrair', '_trabalho', 'sync_' + nome); shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
PESSOAS = [(r'jeronimo', 'jeronimo'), (r'cleitinho', 'cleitinho'), (r'fernanda', 'fernanda'), (r'marinho|rogerio', 'marinho'), (r'eduardo bolsonaro|eduardo bolso', 'eduardo'), (r'gusttavo|gustavo', 'gusttavo'), (r'zeze', 'zeze'), (r'alcolumbre|davi', 'davi'), (r'bolsonaro|capitao|jair', 'bolsonaro'), (r'flavio|flavinho', 'flavio'), (r'lula', 'lula'), (r'moraes|morais', 'moraes'), (r'trump', 'trump'),
           (r'tarcisio|tarsizio', 'tarcisio'), (r'dilma|rousseff', 'dilma'), (r'tebet|simone', 'tebet'), (r'alckmin|geraldo', 'alckmin'), (r'tabata', 'tabata'), (r'nikolas', 'nikolas'), (r'maduro', 'maduro'), (r'michelle?', 'michele'), (r'janja', 'janja'), (r'haddad', 'haddad'), (r'ricardo nunes|prefeito nunes|nunes prefeito', 'nunes'), (r'obama', 'obama'), (r'pavinat+o', 'pavinato'), (r'putin', 'putin'), (r'(?:^| )xi(?: |$)|jinping', 'xi'), (r'pezeshkian|peseshkian|mazud|masoud', 'pezeshkian'), (r'damares|damaris', 'damares'), (r'valdemar', 'valdemar'), (r'marina|ruy', 'marina'), (r'janones', 'janones'), (r'luma', 'luma'), (r'kim|jong', 'kim'), (r'ciro', 'ciro'), (r'elmano|eumano|elmo', 'elmano'), (r'camilo', 'camilo'), (r'vorkar|vorcaro', 'vorcaro'), (r'rubio', 'rubio'), (r'maduro', 'maduro'), (r'edmundo|gonzalez', 'edmundo'), (r'olavo|lavo', 'olavo'), (r'figueiredo', 'figueiredo'), (r'milei|milay', 'milei')]
TEMAS = [(r'avioes|aviao|cacas?|helicopter\w*|aeronaves?|jatos?', 'aviao'), (r'navios?|fragatas?|frota|porta', 'navio'), (r'mansao|mansoes|luxo|luxuosa|luxuosas|imovel|imoveis|residencia|piscina|cobertura', 'mansao'), (r'senado|senador\w*|plenario', 'senado'), (r'centrao|congresso|camara|deputad\w*|parlament\w*', 'congresso'), (r'direita|conservador\w*|povo|multidao|apoio|manifest\w*|anistia', 'multidao_direita'),
         (r'brasil|pais|nacao', 'brasil'), (r'branca', 'casa_branca'), (r'eua|americano\w*|americana\w*|estados|unidos|washington|democratas', 'eua'), (r'florida', 'florida'), (r'jornais|imprensa|jornal', 'jornais'), (r'policia|pf', 'policia'), (r'legislativas', 'congresso_eua'), (r'stf|supremo', 'stf'),
         (r'supermercado\w*|compras|produtos', 'supermercado'), (r'agua', 'agua'), (r'combustiv\w*|gasolina|diesel', 'combustivel'), (r'apago\w*|energia|eletric\w*|luz', 'apagao'),
         (r'ciberneticos?|hackers?|ciberataque\w*|ataque\w*', 'ciber'), (r'militar\w*|exercito|armad\w*|soldad\w*', 'militar'), (r'alemanha|europa', 'alemanha'),
         (r'familia\w*|casa|filhos', 'familia'), (r'alimento\w*|comida|suprimentos', 'alimentos'), (r'crise|emergenc\w*|mundial|internacional|guerra', 'crise'),
         (r'shows?|palco|cancelad\w*|cantor|publico|musica', 'show'), (r'igreja|culto|pastor|oracao', 'igreja'), (r'aeroporto|deporta\w*|imigra\w*|desembarc\w*', 'aeroporto'), (r'paulo|prefeitura', 'saopaulo'), (r'festa|posse|cerimonia', 'festa'), (r'caminh\w*|greve|paralisac\w*|estradas?|rodovia\w*|transportador\w*', 'caminhao'), (r'redes|sociais', 'redes'), (r'capim|nordest\w*', 'campo'), (r'polemica|criticas?|repercussao|provocacao', 'polemica'), (r'pentagono|bombardeir\w*|submarin\w*|misseis|nuclear\w*|nucleares|armada|frota|jatos?|cacas?|exercicio|treinamento|bases?', 'militar'), (r'republicanos|partidos?|legenda|siglas?|pl|conservadores', 'congresso'), (r'democrata|miami', 'eua'), (r'china|chines\w*|chinesa|filipin\w*|marinha|guarda|costeira|recifes?|venezuela|capturad\w*', 'militar'), (r'ceara|cearense\w*|banabuil|acude\w*|seca|racionamento|reservatorio\w*', 'agua'), (r'ira|irao|iraniano\w*|ucrania|ucraniano\w*|russia|russo\w*|russa|drones?|navios?|cargueiro|kursk|pantsir|coreia|noruega|artico|moscou|kremlin', 'militar')]
TEMA_S = 1.3
try:  # (ALBA 10/11) pre-voo de b-roll: substantivos CONCRETOS citados (celular, dinheiro...) -> tema com banco proprio (banco_novo\_temas_extra.json: regex -> pasta); sem isso a palavra caia em foto aleatoria
    _TX = json.load(open('banco_novo/_temas_extra.json', encoding='utf-8'))
    for _rx, _tm in _TX.items(): TEMAS.insert(0, (_rx, _tm))
except Exception: pass
try:  # (10/11 BOREAL) pre-voo: nomes do texto sem banco ganham FOTOS (banco_novo\_pessoas_extra.json: sobrenome -> pasta)
    for _sob, _pst in json.load(open('banco_novo/_pessoas_extra.json', encoding='utf-8')).items(): PESSOAS.insert(0, (_sob, _pst))
except Exception: pass


def norm(s):
    return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


_DESC = set(open('banco/descartados.txt', encoding='utf-8', errors='ignore').read().split()) if os.path.exists('banco/descartados.txt') else set()
_VELHO = {'multidao_direita': 'multidao', 'gusttavo': 'sertanejos', 'zeze': 'sertanejos'}


_USADOS_SYNC = set(open('extrair/usados_sync.txt', encoding='utf-8').read().split()) if os.path.exists('extrair/usados_sync.txt') else set()  # (07/11) takes ja usados em OUTROS videos nao voltam (anti-repeticao entre videos)


import time as _t
_T_NOVO = _t.mktime((2026, 11, 8, 0, 0, 0, 0, 0, -1))


def takes(p):
    """banco NOVO primeiro; banco ANTIGO (banco\<pasta>) como complemento quando o novo tem poucos takes (sem _fx, sem descartados)."""
    novos = glob.glob(os.path.join(BN, p, '*.mp4'))
    if len(novos) >= 150:
        return novos
    v = _VELHO.get(p, p)
    velhos = [f for f in glob.glob(os.path.join('banco', v, '*.mp4')) if '_fx' not in f and os.path.basename(f)[:-4] not in _DESC]
    todos = novos + velhos
    livres = [f for f in todos if os.path.basename(f) not in _USADOS_SYNC]
    lst = livres if len(livres) >= 3 else todos
    if os.environ.get('NOVO_MIX') == '1':  # (08/11) 50% material NOVO (criado >= 08/11) / 50% antigo: equilibra o menor grupo com o maior
        nv = [f for f in lst if os.path.getmtime(f) >= _T_NOVO]; vl = [f for f in lst if os.path.getmtime(f) < _T_NOVO]
        if nv and vl:
            k = min(len(nv), len(vl)); r_ = random.Random(len(lst)); r_.shuffle(nv); r_.shuffle(vl); lst = nv[:max(k, 3)] + vl[:max(k, 3)]
    return lst


_takes_raw = takes
_TQC = {}
def takes(p):  # (09/11) TEXTO_LIMPO=1: sem takes com legenda/texto queimado de terceiros (cache de ferramentas	exto_queimado.py)
    r = _takes_raw(p)
    if os.path.exists('extrair/takes_proibidos.txt'):  # (09/11) takes sensiveis (hospital, urna) e de outra pessoa: lista de trechos de nome
        _pb = [x.strip() for x in open('extrair/takes_proibidos.txt', encoding='utf-8') if x.strip() and not x.startswith('#')]
        r3 = [f for f in r if not any(x in os.path.basename(f) for x in _pb)]
        r = r3 if len(r3) >= 3 else r
    if os.environ.get('TEXTO_LIMPO') == '1' and os.environ.get('TEXTO_LIMPO_FORCA') == '1':  # (ALBA 10/11, usuario) texto queimado/legenda/logo e TOLERADO: filtro desligado (so liga com TEXTO_LIMPO_FORCA=1)
        if not _TQC:
            _c = os.path.join('extrair', '_trabalho', 'texto_queimado.json')
            if os.path.exists(_c): _TQC.update(json.load(open(_c, encoding='utf-8')))
        r2 = [f for f in r if not _TQC.get(f.replace(chr(92), '/'), False)]
        return r2 if len(r2) >= 3 else r
    return r


def tem(p):
    return bool(takes(p)) or (os.environ.get('FOTOMODE') == '1' and bool(glob.glob(os.path.join(BN, '_fotos', p, '*_zi.mp4'))))  # (07/11) pessoa so com FOTO tambem conta


def acha(w):
    n = norm(w)
    for rx, p in PESSOAS:
        if re.fullmatch(rx, n) and tem(p):
            return p, 'p'
    for rx, p in TEMAS:
        if os.environ.get('TEMAS_OK') is not None and p not in os.environ['TEMAS_OK'].split(','):  # (09/11) so temas aprovados (b-roll fora do tema = reprovado)
            continue
        if re.fullmatch(rx, n) and tem(p):
            return p, 't'
    return None, None


words = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']
dur_a = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audios/{nome}.mp3'], capture_output=True, text=True).stdout)
fim = min(dur_a, words[-1]['e'] + 0.5)  # REGRA FIXA: voz e takes TERMINAM JUNTOS (nunca cauda muda); corta o silencio final do audio
# timeline de assunto por palavra
LADO = os.environ.get('LADO', 'direita')
LADOS = {'direita': ['bolsonaro', 'flavio', 'tarcisio', 'nikolas', 'michele', 'trump'], 'esquerda': ['lula', 'janja', 'haddad', 'dilma']}
if not os.environ.get('COMP') and os.environ.get('FILLCENTRAL', '1') == '1':  # (10/11 BOREAL) preenchimento = so pessoas CITADAS no texto (mais citadas primeiro); nunca politico aleatorio
    _cnt = {}
    for _w in words:
        _p, _k = acha(_w['w'])
        if _k == 'p': _cnt[_p] = _cnt.get(_p, 0) + 1
    if _cnt: os.environ['COMP'] = ','.join(sorted(_cnt, key=lambda x: -_cnt[x])[:3])
comp = [p for p in (os.environ['COMP'].split(',') if os.environ.get('COMP') else LADOS.get(LADO, [])) if tem(p)]
_PN = {y for _r, y in PESSOAS}; comp_rot = [p for p in comp if p in _PN] or comp  # rodizio de complemento = so PESSOAS aliadas (temas so se nao houver pessoa)
ci = 0; ult_m = 0.0; comp_ate = 0.0
mencoes = []; pessoa = inicial; tema = None; tema_ate = 0; assunto = []
for w in words:
    p, k = acha(w['w'])
    if k == 'p':
        pessoa = p; tema = None; mencoes.append((w['s'], p)); ult_m = w['s']
    elif k is None and comp_rot and w['s'] - ult_m > 2.0 and w['s'] >= comp_ate:  # complemento: figura forte do MESMO LADO nas pausas entre citacoes
        pessoa = comp_rot[ci % len(comp_rot)]; ci += 1; comp_ate = w['s'] + (1.6 if os.environ.get('COMP') else 2.6)
    elif k == 't':
        tema = p; tema_ate = w['s'] + TEMA_S; mencoes.append((w['s'], p))
    if tema and w['s'] > tema_ate:
        tema = None
    assunto.append(tema or pessoa)
# slots: corte no inicio de palavra
slots = []; i = 0
while i < len(words):
    ini = 0.0 if not slots else words[i]['s']; alvo = (rng.uniform(1.7, 2.3) if os.environ.get('MODELO_FX') == '1' else rng.uniform(1.8, 2.8)) if os.environ.get('ESTILO') == 'novo' else rng.uniform(0.6, 1.25); sub = assunto[i]; j = i + 1
    while j < len(words) and words[j]['s'] - ini < ((2.5 if os.environ.get('MODELO_FX') == '1' else 3.1) if os.environ.get('ESTILO') == 'novo' else 1.45) and assunto[j] == sub and words[j]['s'] - ini < alvo:
        j += 1
    slots.append([ini, words[j]['s'] if j < len(words) else fim, sub]); i = j
MINSLOT = float(os.environ.get('MINSLOT', '0'))  # opt-in (06/11 noite, estilo George): funde slots curtos; so vale quando definido
if MINSLOT > 0:
    def _nm(sl):
        return sum(1 for t, p in mencoes if sl[0] <= t < sl[1] and p == sl[2])
    k = 0
    while k < len(slots) - 1:
        if slots[k][1] - slots[k][0] < MINSLOT and not (_nm(slots[k]) and _nm(slots[k + 1]) and slots[k][2] != slots[k + 1][2]) and not (os.environ.get('SYNCFIX', '1') == '1' and _nm(slots[k]) and slots[k][1] - slots[k][0] >= 0.8):  # (10/11) nunca funde slot de mencao (nome aparece NA palavra)
            a_, b_ = slots[k], slots[k + 1]; slots[k:k + 2] = [[a_[0], b_[1], a_[2] if _nm(a_) > _nm(b_) else b_[2]]]
        else:
            k += 1
    if len(slots) > 1 and slots[-1][1] - slots[-1][0] < MINSLOT:
        a_, b_ = slots[-2], slots[-1]; slots[-2:] = [[a_[0], b_[1], a_[2]]]
if os.environ.get('ESTILO') == 'novo' and os.environ.get('NOCAP') != '1':  # slot > 2,5 s vira 2 takes (take de 2 s nao pode reiniciar)
    _n = []
    for a_, b_, s_ in slots:
        if b_ - a_ > 2.5:
            m_ = (a_ + b_) / 2; _n += [[a_, m_, s_], [m_, b_, s_]]
        else:
            _n.append([a_, b_, s_])
    slots = _n
while foto is not None and len(slots) > 1 and slots[0][1] < 1.9:
    slots[0:2] = [[0.0, slots[1][1], slots[0][2]]]
while slots[-1][1] - slots[-1][0] > (3.3 if os.environ.get('ESTILO') == 'novo' else 1.5):
    a, b, s = slots.pop(); slots += [[a, a + 1.2, s], [a + 1.2, b, s]]
if inicial in {y for _r, y in PESSOAS} and tem(inicial) and slots[0][2] != inicial:  # (07/11) abertura = pessoa do assunto, nunca tema/b-roll
    _nota_ab = 'abertura forcada para ' + inicial + ' (era ' + str(slots[0][2]) + ')'; slots[0][2] = inicial
# ===== CONTA DE MIX (usuario 06/11): sincronia de personagens + ALIADOS da linha editorial + b-roll + fotos =====
# T_MAX = max. fracao do tempo em slots de TEMA citado (b-roll por palavra); B_MAX = max. de b-roll generico; excesso de tema vira figura ALIADA (comp so de pessoas)
T_MAX = float(os.environ.get('TMAX', '1.0')); B_MAX = float(os.environ.get('BMAX', '0.10')); SYNC_FLOOR = float(os.environ.get('SYNC_FLOOR', '0.72'))
PES = {y for _r, y in PESSOAS}; aliados = [p for p in comp if p in PES]
Tn = sum(b - a for a, b, _s in slots)
def cobertas_agora():
    return sum(1 for t, p in mencoes if next((x for x in slots if x[0] <= t < x[1]), slots[-1])[2] == p)
if aliados:
    tem_t = [x for x in slots if x[2] not in PES and any(x[0] <= t < x[1] for t, _p in mencoes)]
    rng.shuffle(tem_t); tt = sum(x[1] - x[0] for x in tem_t); ai = 0
    for x in tem_t:
        if tt <= T_MAX * Tn: break
        ant = x[2]; x[2] = aliados[ai % len(aliados)]
        if cobertas_agora() < SYNC_FLOOR * len(mencoes):
            x[2] = ant; continue
        ai += 1; tt -= x[1] - x[0]
# escolha de takes (sem repetir; evita mesma fonte em seguida)
pool = {}
for s in {x[2] for x in slots}:
    pool[s] = takes(s); rng.shuffle(pool[s])
usados = {}; ult = None; notas = []; uso_fonte = {}
if globals().get('_nota_ab'): notas.append(_nota_ab)
fonte = lambda f: os.path.basename(f).rsplit('_', 1)[0]
for s in slots:
    lst = pool[s[2]]
    if not lst and os.environ.get('FOTOMODE') == '1':  # TAXA DE REPOSICAO FLEXIVEL (usuario 07/11): pessoa/tema SEM takes no banco -> FOTO EM MOVIMENTO (zoom continuo) em vez de emprestar de outro tema
        _fp = [f for f in glob.glob(os.path.join(BN, '_fotos', s[2], '*_zi.mp4')) if f not in {y[3] for y in slots if len(y) > 3}]
        if _fp:
            _fp.sort(); k_ = _fp[len([y for y in slots if len(y) > 3 and '_fotos' in str(y[3]).replace(chr(92), '/') and f'/{s[2]}/' in str(y[3]).replace(chr(92), '/')]) % len(_fp)]
            s.append(k_); ult = fonte(k_); notas.append('foto-modo ' + s[2]); continue
    if not lst:
        outros = [q for q, l2 in pool.items() if l2 and q != s[2] and q not in {y for _r, y in PESSOAS}]  # NUNCA repetir: empresta de outro TEMA
        if outros:
            lst = pool[rng.choice(outros)]; notas.append('emprestou para ' + s[2])
        else:
            lst[:] = takes(s[2]); rng.shuffle(lst); notas.append('repetiu ' + s[2])
    # fonte menos usada primeiro, nunca a mesma em seguida; take nunca repetido
    cand = [x for x in lst if fonte(x) != ult] or lst
    k = min(cand, key=lambda x: uso_fonte.get(fonte(x), 0)); lst.remove(k); s.append(k); ult = fonte(k); uso_fonte[ult] = uso_fonte.get(ult, 0) + 1
# sincronia: mencao coberta = no instante do nome a tela mostra o nome
cob = sum(1 for t, p in mencoes if next((s for s in slots if s[0] <= t < s[1]), slots[-1])[2] == p)
sync = 100 * cob / max(len(mencoes), 1)
# B-ROLL e FOTOS: ~35% dos slots SEM mencao (nao afeta sincronia) viram b-roll Pixabay 16:9 recortado 9:16; fotos so com palavra-chave
BR = {'senado': ['congresso', 'parliament'], 'congresso': ['congresso', 'parliament'], 'multidao_direita': ['multidao'], 'brasil': ['cidades'], 'stf': ['tribunal', 'courthouse'], 'davi': ['congresso', 'cidades', 'multidao'], 'bolsonaro': ['multidao', 'cidades', 'congresso']}
brpool = {}
for k in {x for v in BR.values() for x in v}:
    brpool[k] = [f for f in glob.glob(os.path.join('broll', k, '*.mp4')) if os.path.basename(f) not in open('broll/descartados.txt', encoding='utf-8', errors='ignore').read()]; rng.shuffle(brpool[k])
fotos_p = {}
for p in {x[2] for x in slots} | set(comp):
    fl = glob.glob(os.path.join(BN, '_fotos', p, '*_zi.mp4'))
    if fl: rng.shuffle(fl); fotos_p[p] = fl
fotos = fotos_p  # dict pessoa -> clipes de 1 s (zoom lento, fundo desfocado)
FMAX_N = int(os.environ.get('FMAX', '5'))
for n, s in enumerate(slots):
    s.append(None)  # s[4] = start do b-roll (None = take normal)
    s_inicio = None
bt = 0.0; nb = 0; ult_b = False; usados_b = {x[3] for x in slots}
for n, s in enumerate(slots):
    if n < (1 if os.environ.get('BROLL_INI') == '1' else 3) or ult_b or s[1] - s[0] < 0.5 or any(s[0] <= t < s[1] for t, _p in mencoes):
        ult_b = False; continue
    if bt < B_MAX * Tn and rng.random() < (0.85 if os.environ.get('BROLL_INI') == '1' and s[0] < 16 else 0.5):  # (ALBA 10/11 nota do usuario) mais b-roll nos primeiros 16 s
        fp = s[2] if fotos.get(s[2]) else next((q for q in fotos if fotos[q]), None)
        if fp and nb < FMAX_N and n > 5:
            s[3] = fotos[fp].pop(); nb += 1; ult_b = True; bt += s[1] - s[0]; continue
        c = [x for x in BR.get(s[2], ['cidades']) if brpool.get(x)] if os.environ.get('BROLL_PIXABAY', '1') == '1' else []
        if not c:  # corte lateral BRASILEIRO: takes de tema do banco novo (senado/congresso/multidao), nunca b-roll estrangeiro
            for t in ('senado', 'congresso', 'multidao_direita'):
                ds = [f for f in takes(t) if f not in usados_b]
                if ds and t != s[2]:
                    f = rng.choice(ds); usados_b.add(f); s[3] = f; ult_b = True; bt += s[1] - s[0]; break
            else:
                ult_b = False
            continue
        if c:
            f = brpool[rng.choice(c)].pop() if False else None
            for x in c:
                if brpool[x]: f = brpool[x].pop(); break
            if f:
                s[3] = f; s[4] = rng.uniform(1.0, 12.0); ult_b = True; bt += s[1] - s[0]; notas.append('b-roll ' + s[2]) if False else None; continue
    ult_b = False
if os.environ.get('NOVO30') == '1':  # (09/11 VESPER, regra do usuario) 0-30 s = takes NOVOS (banco_novo, criados hoje, nunca usados em outro video), 1x1 com o banco antigo depois dos 30 s
    _tn = _t.mktime((2026, 11, 9, 0, 0, 0, 0, 0, -1)); _uso = {x[3] for x in slots if len(x) > 3}; _nn = 0
    for s in slots:
        if s[0] >= 30 or s[4] is not None or len(s) < 4 or not isinstance(s[3], str): continue
        _pn = s[2]
        if s[0] >= 16:  # (10/11 usuario) 16-30 s = FOTOS NOVAS (clipes _zi do dia); 0-16 s = takes novos
            _fc = [f for f in glob.glob(os.path.join(BN, '_fotos', _pn, '*_zi.mp4')) if os.path.getmtime(f) >= _tn and f not in _uso]
            if _fc: f = rng.choice(_fc); _uso.add(f); s[3] = f; _nn += 1; continue
        _c = [f for f in glob.glob(os.path.join(BN, _pn, '*.mp4')) if os.path.getmtime(f) >= _tn and os.path.basename(f) not in _USADOS_SYNC and f not in _uso]
        if _c and not (os.path.getmtime(s[3]) >= _tn and os.path.basename(s[3]) not in _USADOS_SYNC):
            f = rng.choice(_c); _uso.add(f); s[3] = f; _nn += 1
    notas.append(f'NOVO30: {_nn} takes novos nos 30 s iniciais')
if os.environ.get('SYNCFOTO', '1') == '1':  # (10/11 BOREAL) banco antigo NAO e nomeado => nome de pasta nao prova a pessoa. Slot de PESSOA citada nos 30 s iniciais usa FOTO verificada (busca pelo nome completo) quando existir
    _fu = {x[3] for x in slots if len(x) > 3 and isinstance(x[3], str)}; _nf = 0
    for s in slots:
        if s[0] >= 30 or len(s) < 4 or s[4] is not None or s[2] not in PES and s[2] not in {y for _r, y in PESSOAS}: continue
        _FU = 'banco_novo/_fotos_usadas.txt'; _usd = set(open(_FU, encoding='utf-8').read().split(chr(10))) if os.path.exists(_FU) else set()
        _fl = [f for f in glob.glob(os.path.join(BN, '_fotos', s[2], '*_zi.mp4')) if f not in _fu]
        _fl = [f for f in _fl if f.replace(chr(92), '/') not in _usd] or _fl  # (10/11) nunca repetir a mesma foto entre videos (abertura igual reprovada)
        if _fl and '_fotos' not in str(s[3]).replace(chr(92), '/'):
            f = rng.choice(_fl); _fu.add(f); s[3] = f; _nf += 1; open(_FU, 'a', encoding='utf-8').write(f.replace(chr(92), '/') + chr(10))
    notas.append(f'SYNCFOTO: {_nf} slots de pessoa nos 30 s com foto verificada')
nbr = sum(1 for s in slots if s[4] is not None)
EF = {'shake': "scale=1188:2112,crop=1080:1920:x='54+26*sin(t*38)':y='96+26*cos(t*31)'", 'punch': "scale=w='1080*(1+0.22*min(1,t/{d}))':h=-2:eval=frame,crop=1080:1920", 'nenhum': "scale=1080:1920", 'z2': "scale=w='1080*(1+0.30*min(1,t/0.35)+0.08*t/{d})':h=-2:eval=frame,crop=1080:1920", 'zi': "scale=w='1080*(1+0.13*t/{d})':h=-2:eval=frame,crop=1080:1920", 'zo': "scale=w='max(1080,1080*(1.13-0.13*t/{d}))':h=-2:eval=frame,crop=1080:1920",
      
      
      'pd': "scale=1200:-2:flags=lanczos,crop=1080:1920:'(in_w-1080)*t/{d}':'(in_h-1920)/2'", 'pe': "scale=1200:-2:flags=lanczos,crop=1080:1920:'(in_w-1080)*(1-t/{d})':'(in_h-1920)/2'"}
EF.update({'spin': "scale=1400:2490,rotate=a='0.16*max(0,1-t/0.4)':ow=iw:oh=ih:c=black,crop=1080:1920,setsar=1",
           'pop': "scale=w='1080*(1+0.32*max(0,1-t/0.32)+0.06*t/{d})':h=-2:eval=frame,crop=1080:1920,setsar=1,eq=saturation=1.3:contrast=1.06"})
EF.update({'hue': "hue=h='70*max(0,1-t/0.6)':s=1.3,setsar=1", 'blurin': "scale=1080:1920,split[a][b];[a]gblur=sigma=16[c];[b][c]overlay=enable='lt(t,0.3)',setsar=1",
  'swing': "scale=1400:2490,rotate=a='0.05*sin(t*7)':ow=iw:oh=ih:c=black,crop=1080:1920,setsar=1",
  'bounce': "scale=w='1080*(1.04+0.07*abs(sin(t*6))*max(0,1-t/0.9))':h=-2:eval=frame,crop=1080:1920,setsar=1", 'rgbs': "scale=1080:1920,rgbashift=rh=-14:bh=14:enable='lt(t,0.45)',setsar=1"})
EF.update({'tilt': "scale=1400:2490,rotate=a='-0.11*max(0,1-t/0.45)':ow=iw:oh=ih:c=black,crop=1080:1920,setsar=1", 'tiltr': "scale=1400:2490,rotate=a='0.09*max(0,1-t/0.5)':ow=iw:oh=ih:c=black,crop=1080:1920,setsar=1",
  'glow': "scale=w='1080*(1+0.10*t/{d})':h=-2:eval=frame,crop=1080:1920,eq=saturation='1+0.7*max(0,1-t/0.5)':contrast=1.08:eval=frame,setsar=1",
  'zi2': "scale=w='1080*(1+0.26*min(1,t/{d}))':h=-2:eval=frame,crop=1080:1920,setsar=1",
  'wave': "scale=1188:2112,crop=1080:1920:x='54+44*sin(t*9)*max(0,1-t/0.6)':y=96,setsar=1",
  'rise': "scale=1080:2112,crop=1080:1920:0:'192*(1-min(1,t/0.4))',setsar=1", 'drop': "scale=1080:2112,crop=1080:1920:0:'192*min(1,t/0.4)',setsar=1"})
_NEON = "drawbox=x=0:y=0:w=iw:h=ih:color=0x00E5FF@0.95:t=18:enable='lt(mod(t,0.5),0.25)',drawbox=x=0:y=0:w=iw:h=ih:color=0xFF00C8@0.95:t=18:enable='gte(mod(t,0.5),0.25)'"
EF.update({'neonzi': EF['zi'] + ',' + _NEON, 'spinneon': EF['spin'] + ',' + _NEON, 'popneon': EF['pop'] + ',' + _NEON})
TRANS2 = ['slideleft', 'slideright', 'slideup', 'slidedown', 'wipeleft', 'wiperight', 'wipeup', 'wipedown', 'smoothleft', 'smoothright', 'smoothup', 'smoothdown', 'circleopen', 'circleclose', 'vertopen', 'vertclose', 'horzopen', 'horzclose', 'dissolve', 'diagtl', 'diagtr', 'diagbl', 'diagbr', 'hlslice', 'hrslice', 'vuslice', 'vdslice', 'radial', 'zoomin', 'squeezeh', 'squeezev', 'coverleft', 'coverright', 'revealleft', 'revealright', 'hlwind', 'hrwind', 'hblur', 'distance']  # (09/11) sem fade branco/preto/cinza (proibido flash)
for _k in list(EF): EF[_k] = EF[_k] if 'setsar' in EF[_k] else EF[_k] + ',setsar=1'  # (09/11) SAR 1:1 sempre (concat da abertura falhava)
_TQ = []; _hist = []
ult_e = None; jobs = []; pos = 0
TRANS = ['slideleft', 'slideright', 'slideup', 'slidedown', 'zoomin', 'circleopen', 'circleclose', 'wipeleft', 'wiperight', 'smoothleft', 'smoothright', 'diagtl', 'diagbr', 'hlslice', 'vuslice', 'radial']
tds = []; tnames = []; _ut = None
for n in range(len(slots) - 1):  # transicao entre slot n e n+1: ~70% com transicao visivel (0,16-0,28 s), resto quase seco; nunca a mesma 2x seguidas
    dn = slots[n][1] - slots[n][0]; dm = slots[n + 1][1] - slots[n + 1][0]
    td = 0.05 if os.environ.get('ESTILO') == 'novo' else (rng.uniform(0.16, 0.28) if rng.random() < 0.7 else 0.05)
    td = round(max(0.05, min(td, 0.45 * dn, 0.45 * dm)) * FPS) / FPS
    nm_ = 'fade' if td <= 0.06 else rng.choice([x for x in TRANS if x != _ut]); _ut = nm_ if nm_ != 'fade' else _ut
    if os.environ.get('MODELO_FX') == '1':  # (09/11) transicoes TODAS diferentes (sem repetir ate esgotar a lista), 0,22-0,34 s
        td = round(max(0.12, min(rng.uniform(0.22, 0.34), 0.45 * dn, 0.45 * dm)) * FPS) / FPS
        if not _TQ: _TQ[:] = rng.sample(TRANS2, len(TRANS2))
        if _TQ[-1] == _ut: _TQ.insert(0, _TQ.pop())
        nm_ = _TQ.pop(); _ut = nm_
    tds.append(td); tnames.append(nm_)
tds.append(0.0)
for n, (a, b, s, k, _st) in enumerate(slots):
    fr = round(b * FPS) - round(a * FPS) + round(tds[n] * FPS)
    if fr <= 0:
        continue
    FXL = ['punch', 'pd', 'zo', 'shake', 'zi', 'pe']
    if os.environ.get('FX') == '1' and os.environ.get('ESTILO') == 'novo':
        e0 = 'zi' if n == 0 else (FXL[(n * 5 + 1) % len(FXL)] if a < 15.0 else ('zi' if n % 2 == 0 else 'nenhum'))
        if n > 0 and e0 == ult_e and e0 != 'nenhum': e0 = FXL[(FXL.index(e0) + 1) % len(FXL)]
    e = e0 if (os.environ.get('FX') == '1' and os.environ.get('ESTILO') == 'novo') else ('z2' if a < 5.0 else 'nenhum') if os.environ.get('ESTILO') == 'novo' else ('z2' if a < 5.0 else rng.choice([x for x in EF if x not in (ult_e, 'z2')])); ult_e = e; d = max(fr / FPS, 0.1); vf = EF['nenhum' if (os.environ.get('SEMFX30') == '1' and a < 30.0) else e].format(d=f'{d:.2f}')
    if os.environ.get('MODELO_FX') == '1':  # (09/11) efeito de entrada variado em TODO take (nunca repete nos 3 ultimos)
        _L = ['spin', 'zi', 'pop', 'pd', 'punch', 'pe', 'zo', 'shake', 'tilt', 'tiltr', 'glow', 'zi2', 'wave', 'rise', 'drop', 'blurin', 'swing', 'bounce', 'rgbs', 'neonzi', 'spinneon', 'popneon']
        _cnt = lambda x: sum(1 for y in _hist if y == x); _nn = sum(1 for y in _hist if 'neon' in y)  # (09/11) usuario: cada efeito no maximo 3x; borda de luz (neon) no maximo 3x no total
        _ok = [x for x in _L if x not in _hist[-3:] and _cnt(x) < 3 and not ('neon' in x and _nn >= 3)] or [x for x in _L if _cnt(x) < 3 and not ('neon' in x and _nn >= 3)] or _L
        if n == 0: _ok = ['pop']
        e = rng.choice(_ok); _hist.append(e); ult_e = e; d = max(fr / FPS, 0.1); vf = EF[e].format(d=f'{d:.2f}')
    # (06/11 tarde) preto e branco REMOVIDO a pedido do usuario (efeito horrivel)
    # (06/11) flash branco REMOVIDO: usuario achou luminoso e feio; corte seco como no modelo 1,1 mi
    o = os.path.join(W, f'{n:04d}.mp4'); jobs.append(o)
    if a_b := slots[n][4]:
        vf = 'scale=-2:1920,crop=1080:1920,' + vf
    pos = (o, k, vf, fr, slots[n][4] or 0)
    slots[n].append(pos)


SPLIT_Y0 = None; SPLIT_FX = 540; SPLIT_FY = 480; SL = 1.7  # tela dividida: topo = recorte 1080x960 centrado no ROSTO, zoom proprio na metade (06/11 noite)
NV0 = os.environ.get('ESTILO') == 'novo' and foto is not None
if NV0 and len(slots[0]) > 5:
    import topo
    def _bom(f):
        i = topo.info(f); return i if i and i['ok'] else None
    _AB = 'banco_novo/_aberturas_usadas.txt'; _abu = set(open(_AB, encoding='utf-8').read().split(chr(10))) if os.path.exists(_AB) else set()  # (10/11 ALBA) registro de aberturas: take do topo nunca repete entre videos
    _nk = lambda f: str(f).replace(chr(92), '/')
    s0 = slots[0]; usados0 = {x[3] for x in slots}; ti = None if _nk(s0[3]) in _abu else _bom(s0[3])
    if not ti:
        alt = []
        for p in [s0[2], inicial] + aliados + [x for x in PES if tem(x)]:
            if p in PES and p not in alt: alt.append(p)
        r0 = random.Random(seed); tent = 0
        for p in alt:
            lst0 = sorted(f for f in takes(p) if f not in usados0 and _nk(f) not in _abu and fonte(f) not in {fonte(x[3]) for x in slots[1:]}); r0.shuffle(lst0); lst0.sort(key=lambda f: 0 if f.replace(chr(92), '/').startswith(BN + '/') else 1)  # (07/11) topo: banco NOVO primeiro (o antigo mistura outras pessoas no mesmo clipe)
            for f in lst0[:(90 if p == alt[0] else 30)]:
                tent += 1; ti = _bom(f)
                if ti:
                    notas.append(f'topo trocado: {os.path.basename(s0[3])} -> {os.path.basename(f)}'); s0[3] = f; s0[5] = (s0[5][0], f, s0[5][2], s0[5][3], s0[5][4]); break
            if not ti and p == alt[0]:
                lst0 = sorted(f for f in takes(p) if f not in usados0 and _nk(f) not in _abu) or sorted(takes(p)); r0.shuffle(lst0); lst0.sort(key=lambda f: 0 if f.replace(chr(92), '/').startswith(BN + '/') else 1)  # (07/11) assunto com poucas fontes: nao exclui fonte ja usada no video
            if not ti and p == alt[0]:  # (07/11) assunto SEM take estrito: tenta criterio relaxado da PROPRIA pessoa antes de trocar por outra
                for f in lst0[:120]:
                    i2 = topo.info_relax(f)
                    if i2 and i2['ok']:
                        ti = i2; notas.append(f'topo relaxado: {os.path.basename(s0[3])} -> {os.path.basename(f)}'); s0[3] = f; s0[5] = (s0[5][0], f, s0[5][2], s0[5][3], s0[5][4]); break
                if not ti:
                    for f in lst0[:150]:
                        i2 = topo.info_relax2(f)
                        if i2 and i2['ok']:
                            ti = i2; notas.append(f'topo relaxado2: {os.path.basename(s0[3])} -> {os.path.basename(f)}'); s0[3] = f; s0[5] = (s0[5][0], f, s0[5][2], s0[5][3], s0[5][4]); break
            if ti: break
    if not ti:  # (ALBA 10/11) sem take limpo: FOTO de retrato da pessoa (rosto bom, ainda nao usada em abertura)
        _pf = sorted(glob.glob(os.path.join(BN, '_fotos', s0[2], '*_zi.mp4')) + ([] if s0[2] == inicial else glob.glob(os.path.join(BN, '_fotos', inicial, '*_zi.mp4'))))
        _pf = [f for f in _pf if _nk(f) not in _abu and f not in {y[3] for y in slots[1:] if len(y) > 3}]; random.Random(seed).shuffle(_pf)
        for f in _pf:
            _i3 = topo.info(f) or topo.info_relax(f)
            if _i3 and _i3['ok']:
                ti = _i3; notas.append('topo foto-retrato: ' + os.path.basename(f)); s0[3] = f; s0[5] = (s0[5][0], f, s0[5][2], s0[5][3], s0[5][4]); break
    if ti:
        for _x in slots[1:]:  # (07/11) take do topo nao pode repetir no corpo: troca por foto da mesma pessoa
            if len(_x) > 5 and _x[3] == s0[3]:
                _fp = [f for f in glob.glob(os.path.join(BN, '_fotos', _x[2], '*_zi.mp4')) if f not in {y[3] for y in slots if len(y) > 3}]
                if _fp: _x[3] = _fp[0]; _x[5] = (_x[5][0], _fp[0], _x[5][2], _x[5][3], _x[5][4])
        SPLIT_Y0 = int(max(0, min(960, ti['cy'] - 450))); SPLIT_FX = int(ti['cx']); SPLIT_FY = int(ti['cy'] - SPLIT_Y0)
        open(_AB, 'a', encoding='utf-8').write(_nk(s0[3]) + chr(10))  # registra a abertura (topo) usada
    else:
        notas.append('topo SEM rosto bom'); SPLIT_Y0 = 120; SPLIT_FX = 540; SPLIT_FY = 360


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)


def render(s):
    o, k, vf, fr, ss = s[5]
    if ss:  # (07/11) b-roll curto: inicio alem da duracao gerava slot VAZIO e quebrava o xfade; limita o inicio
        _D = _dur(k); ss = max(0.0, min(ss, _D - fr / FPS - 0.1)) if _D else 0.0
    kj = os.path.join(os.path.dirname(k), '_raw', os.path.basename(k).split('_')[0] + '.jpg')
    if '_fotos' in k.replace(chr(92), '/') and os.path.exists(kj):  # FOTO: zoom continuo ate o fim do slot (o clipe de 1 s reiniciava = "reboot")
        dd = fr / FPS
        fcf = (f"[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5[bg];[b]scale=1080:-2:force_original_aspect_ratio=decrease[fg];"
               f"[bg][fg]overlay=(W-w)/2:(H-h)/2,scale=w='1080*(1+0.12*t/{dd:.2f})':h=-2:eval=frame,crop=1080:1920,unsharp=5:5:0.8:5:5:0.0,fps=30,format=yuv420p[o]")
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '2', '-loop', '1', '-t', f'{dd + 0.2:.2f}', '-i', kj, '-filter_complex', fcf, '-map', '[o]', '-frames:v', str(fr), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', o], check=True, stderr=subprocess.PIPE)
        return
    if not ss:  # take normal (nao b-roll): se o slot e maior que o take, ESTICA levemente (<=1,25x) em vez de reiniciar o take
        D = _dur(k); need = fr / FPS
        if D and need > D - 0.05:
            vf = f"setpts=PTS*{min(need / D, 1.25) + 0.01:.3f}," + vf
    if SPLIT_Y0 is not None and os.path.basename(o) == '0000.mp4' and fr / FPS > SL + 0.2:
        fc0 = (f"[0:v]scale=1080:1920,split=2[a][b];[a]crop=1080:960:0:{SPLIT_Y0},"+("scale=w='1080*(1+0.30*max(0,1-t/0.4))':h=-2:eval=frame,crop=1080:960:'(in_w-1080)/2':'(in_h-960)/2',fade=t=in:st=0:d=0.3," if os.environ.get('MODELO_FX') == '1' else '')+f"pad=1080:1920:0:0,setsar=1,trim=duration={SL},setpts=PTS-STARTPTS[s1];"
               f"[b]{vf},trim=start={SL},setpts=PTS-STARTPTS[s2];[s1][s2]concat=n=2:v=1:a=0,unsharp=5:5:0.8:5:5:0.0,fps=30,format=yuv420p[o]")
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '2', '-ss', f'{ss:.2f}', '-stream_loop', '1', '-i', k, '-filter_complex', fc0, '-map', '[o]', '-frames:v', str(fr), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', o], check=True, stderr=subprocess.PIPE)
        return
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '2', '-ss', f'{ss:.2f}', '-stream_loop', '1', '-i', k, '-vf', vf + ',unsharp=5:5:0.8:5:5:0.0,fps=30,format=yuv420p', '-frames:v', str(fr), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', o], check=True, stderr=subprocess.PIPE)


print(f'[tempo] preparo+topo {_t.time()-_T0:.0f}s', flush=True)
with ThreadPoolExecutor(int(os.environ.get('WORKERS', '4'))) as ex:
    list(ex.map(render, [s for s in slots if len(s) > 5]))
def xfade_chain(files, lens, tds_, names, out):
    if len(files) == 1:
        shutil.copy(files[0], out); return
    SAFE = ['slideleft', 'slideright', 'wipeleft', 'wiperight', 'smoothleft', 'smoothright']
    for tent in range(3):  # tentativa 0 = como sorteado; 1 = subconjunto seguro; 2 = so fade (xfade do ffmpeg pode dar segfault intermitente)
        nm = list(names) if tent == 0 else ([rng.choice(SAFE) if x != 'fade' else 'fade' for x in names] if tent == 1 else ['fade'] * len(names))
        inp = []; fc = []
        for f in files: inp += ['-i', f]
        cur = '0:v'; T = lens[0]
        for i in range(1, len(files)):
            td = tds_[i - 1]; off = T - td
            fc.append(f"[{cur}][{i}:v]xfade=transition={nm[i - 1]}:duration={td:.3f}:offset={off:.3f}[x{i}]"); cur = f'x{i}'; T = off + lens[i]
        r_ = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '4', *inp, '-filter_complex', ';'.join(fc), '-map', f'[{cur}]', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-r', '30', out], capture_output=True, text=True)
        if r_.returncode == 0: return
    raise SystemExit('XFADE ERRO: ' + r_.stderr[-400:])


print(f'[tempo] slots {_t.time()-_T0:.0f}s', flush=True)
lens = [round(sl[5][3]) / FPS for sl in slots if len(sl) > 5]; BL = 10; blocos = []; blens = []; btd = []; bnm = []
for i0 in range(0, len(jobs), BL):
    js = jobs[i0:i0 + BL]; ob = os.path.join(W, f'blk{i0 // BL:02d}.mp4')
    xfade_chain(js, lens[i0:i0 + BL], tds[i0:i0 + len(js) - 1], tnames[i0:i0 + len(js) - 1], ob)
    blocos.append(ob); blens.append(sum(lens[i0:i0 + len(js)]) - sum(tds[i0:i0 + len(js) - 1]))
    if i0 + BL < len(jobs): btd.append(tds[i0 + len(js) - 1]); bnm.append(tnames[i0 + len(js) - 1])
base = os.path.join(W, 'base.mp4'); xfade_chain(blocos, blens, btd, bnm, base)
print(f'[tempo] xfade {_t.time()-_T0:.0f}s', flush=True)
# adesivos com contorno branco
def adesivo(p):
    from PIL import Image, ImageFilter
    from rembg import remove
    os.makedirs(os.path.join(BN, '_adesivos'), exist_ok=True); o = os.path.join(BN, '_adesivos', p + '.png')
    if os.path.exists(o):
        return o
    f = os.path.join(W, f'ad_{p}.jpg'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '1', '-i', sorted(takes(p))[0], '-frames:v', '1', f], check=True)
    im = Image.open(__import__('io').BytesIO(remove(open(f, 'rb').read()))).convert('RGBA'); im = im.crop(im.getbbox())
    big = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); big.paste(im, (30, 30), im)
    al = big.split()[3].filter(ImageFilter.MaxFilter(21)); wh = Image.new('RGBA', big.size, (255, 255, 255, 255)); wh.putalpha(al)
    out = Image.alpha_composite(wh, big); r = 560 / out.width; out = out.resize((560, int(out.height * r))); out = out.crop((0, 0, 560, min(out.height, 760))); out.save(o); return o


pess = []
for _, p, *_x in [(0, x[2]) for x in slots]:
    if p in [y for _r, y in PESSOAS] and p not in pess:
        pess.append(p)
ads = [] if (os.environ.get('ESTILO') == 'novo' or os.environ.get('ADESIVOS_OK') != '1') else [adesivo(p) for p in pess[:2]]  # (ALBA 10/11) FIGURINHAS BANIDAS pelo usuario: so com ADESIVOS_OK=1
# legenda: 1 palavra + setinha
def tt(t):
    return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'


ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
       "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
       ("Style: P,Arial Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,1,0,0,100,100,0,0,1,8,2,5,20,20,0,1" if os.environ.get('ESTILO') == 'novo' else "Style: P,Arial Black,92,&H0000E6FF,&H0000E6FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,9,2,5,20,20,0,1"), "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
for k, w in enumerate(words):
    e = words[k + 1]['s'] if k + 1 < len(words) and words[k + 1]['s'] - w['s'] < 0.8 else w['e'] + 0.12
    tx = re.sub(r'[,.;:"]', '', w['w']).upper().replace('{', '')
    if tx:
        ass.append(f"Dialogue: 2,{tt(w['s'])},{tt(e)},P,,0,0,0,,{{\\an5\\pos(540,{1520 if os.environ.get('ESTILO') == 'novo' else 1200})\\fscx82\\fscy82\\t(0,70,\\fscx100\\fscy100)}}{tx}")
ini_s = max(0, fim - 10); seta = 'm 0 28 l 70 28 l 70 0 l 120 50 l 70 100 l 70 72 l 0 72'
puls = ''.join(f'\\t({q * 500},{q * 500 + 250},\\fscx270\\fscy270)\\t({q * 500 + 250},{q * 500 + 500},\\fscx220\\fscy220)' for q in range(21))
ass.append(f"Dialogue: 3,{tt(ini_s)},{tt(fim)},P,,0,0,0,,{{\\an4\\pos(660,1000)\\p1\\1c&H00E6FF&\\3c&H000000&\\bord6\\shad0\\fscx220\\fscy220{puls}}}{seta}{{\\p0}}")
if os.environ.get('ESTILO') == 'novo':
    ass.append(f"Dialogue: 3,{tt(ini_s)},{tt(fim)},P,,0,0,0,,{{\\an4\\pos(650,1130)\\fs46\\1c&H0000FF&\\3c&H000000&\\bord5}}AQUI!")
open(os.path.join(W, 'l.ass'), 'w', encoding='utf-8-sig').write('\n'.join(ass) + '\n')
# sons: varia, nem todo corte, nunca o mesmo seguido
SR = PL.SR; r2 = np.random.default_rng(seed % (1 << 31)); tot = int((fim + 1) * SR); sf = np.zeros(tot); sons = [PL.whoosh_sobe, PL.whoosh_desce, PL.swish, PL.tique]; us = None
for s in slots[1:]:
    if rng.random() < 0.45:
        f_ = rng.choice([x for x in sons if x is not us]); us = f_; y = np.asarray(f_(r2), dtype=float); a0 = int(s[0] * SR); y = y[:max(0, tot - a0)]; sf[a0:a0 + len(y)] += y * 0.28
wf = os.path.join(W, 's.wav')
with wave.open(wf, 'wb') as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((np.clip(sf, -1, 1) * 32767).astype(np.int16).tobytes())
# composicao final
inp = ['-i', os.path.abspath(base), '-i', os.path.abspath(f'audios/{nome}.mp3'), '-i', os.path.abspath(wf)]; fc = []; cur = '0:v'; idx = 3
if foto:
    fv = os.path.join(W, 'foto.mp4')  # pre-render: overlay de PNG em loop trava o ffmpeg (descoberto 06/11)
    NV = os.environ.get('ESTILO') == 'novo'  # tela dividida: imagem do GPT em 1080x960 embaixo por 1,7 s
    vfx = "scale=-2:960,crop=1080:960,format=yuv420p" if NV else "scale=w='1080*(1+0.07*t/3)':h=-2:eval=frame,format=yuv420p"
    if os.environ.get('ANIMFILL') == '3':  # (09/11 VESPER) PARALLAX 2.5D com foto da pessoa + fogos + nome
        _rw = sorted(glob.glob(os.path.join(BN, '_fotos', '_raw', '*.jpg'))); _ids = [os.path.basename(x)[:-7] for x in glob.glob(os.path.join(BN, '_fotos', inicial, '*_zi.mp4'))]
        _fj = [os.path.join(BN, '_fotos', inicial, '_raw', i + '.jpg') for i in _ids if os.path.exists(os.path.join(BN, '_fotos', inicial, '_raw', i + '.jpg'))]
        _AB2 = 'banco_novo/_aberturas_usadas.txt'; _abu2 = set(open(_AB2, encoding='utf-8').read().split(chr(10))) if os.path.exists(_AB2) else set()
        _fj = [x for x in _fj if x.replace(chr(92), '/') not in _abu2] or _fj  # (ALBA) foto do parallax tambem nao repete
        _fesc = random.Random(seed).choice(_fj) if _fj else ''
        if _fesc: open(_AB2, 'a', encoding='utf-8').write(_fesc.replace(chr(92), '/') + chr(10))
        _e = {**os.environ, 'FOTO': _fesc}
        subprocess.run([sys.executable, 'ferramentas/anim_fogos.py', fv, inicial.replace('_', ' '), str(seed)], check=True, env=_e)
    elif os.environ.get('ANIMFILL') == '2':  # (09/11 VESPER) foguetes + fogos de artificio + nome pulsando (ferramentasnim_fogos.py)
        subprocess.run([sys.executable, 'ferramentas/anim_fogos.py', fv, (sys.argv[2] if len(sys.argv) > 2 else 'BRASIL').replace('_', ' '), str(seed)], check=True)
    elif os.environ.get('ANIMFILL') == '1':  # (09/11 ZENITE, pedido do usuario) SEM foto de dedo do meio (fingerprint visual): lacuna de baixo = ANIMACAO gerada (gradiente em movimento + nome da pessoa pulsando)
        import random as _rn; _r = _rn.Random(seed); _cols = _r.choice([('0x0a1a5c', '0xff2d55', '0x00e5ff'), ('0x2b0a5c', '0xffb300', '0xff2d55'), ('0x003d33', '0x00e5ff', '0x7c4dff'), ('0x5c0a0a', '0xff6d00', '0xffd600')])
        _nm = re.sub(r'[^A-Z0-9 ]', '', (sys.argv[2] if len(sys.argv) > 2 else 'BRASIL').upper().replace('_', ' '))[:14] or 'BRASIL'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f'gradients=s=1080x960:d=3:speed=0.05:c0={_cols[0]}:c1={_cols[1]}:c2={_cols[2]}:nb_colors=3:type=linear,format=yuv420p', '-vf', f"drawtext=fontfile='C\:/Windows/Fonts/arialbd.ttf':text='{_nm}':fontsize=150:fontcolor=white:borderw=8:bordercolor=black:x=(w-tw)/2:y=(h-th)/2+22*sin(t*7)", '-r', '30', '-c:v', 'libx264', '-preset', 'ultrafast', fv], check=True)
    else:
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', '3', '-i', os.path.abspath(foto), '-vf', vfx, '-r', '30', '-c:v', 'libx264', '-preset', 'ultrafast', fv], check=True)
    inp += ['-i', os.path.abspath(fv)]
    _yy = "H-h+h*(pow(max(0,1-t/0.35),2)+pow(max(0,(t-1.42)/0.28),2))" if os.environ.get('MODELO_FX') == '1' else 'H-h'
    fc.append(f"[{cur}][{idx}:v]overlay=x='(W-w)/2':y='{_yy}':eval=frame:eof_action=pass:enable='lt(t,{1.7 if NV else 3})'[v{idx}]"); cur = f'v{idx}'; idx += 1
    if NV:  # ZOOM 2 do CapCut: o quadro composto (cima+baixo) amplia junto; a divisa fica no centro e os dois takes ocupam a mesma proporcao
        _POP = '+0.20*max(0,1-t/0.4)' if os.environ.get('MODELO_FX') == '1' else ''; _NEONI = (',' + _NEON) if os.environ.get('MODELO_FX') == '1' else ''
        fc.append(f"[{cur}]split[za][zb];[za]trim=duration={SL},setpts=PTS-STARTPTS,scale=w='1080*(1+0.03*t/{SL}{_POP})':h=-2:eval=frame,crop=1080:1920{_NEONI}[zc];[zb]trim=start={SL},setpts=PTS-STARTPTS[zd];[zc][zd]concat=n=2:v=1:a=0[v{idx}]"); cur = f'v{idx}'; idx += 1
elif ads:  # ABERTURA: 2 personagens (recortes com contorno) ENTRAM VOANDO pelos lados e flutuam embaixo por ~3 s (06/11: substitui o dedo do meio)
    for k, ad in enumerate(ads[:2]):
        inp += ['-i', os.path.abspath(ad)]
        xe = "if(lt(t,0.5),-560+560*t/0.5,0)" if k == 0 else "if(lt(t,0.5),1080-560*t/0.5,520)"
        fc.append(f"[{cur}][{idx}:v]overlay=x='{xe}':y='H-h+12*sin(t*4+{k})':eval=frame:enable='between(t,0.15,3.4)'[v{idx}]"); cur = f'v{idx}'; idx += 1
    dedo = os.path.abspath('banco_novo/_dedo/emoji_dedo.png')  # dedo do meio estilizado, voando e pulsando (06/11 tarde)
    if os.path.exists(dedo):
        dv = os.path.join(W, 'dedo.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', '3.5', '-i', dedo, '-vf', "scale=w='300+90*abs(sin(t*6))':h=-2:eval=frame,format=rgba", '-r', '30', '-c:v', 'qtrle', os.path.abspath(os.path.join(W, 'dedo.mov'))], check=True)
        inp += ['-i', os.path.abspath(os.path.join(W, 'dedo.mov'))]
        fc.append(f"[{cur}][{idx}:v]overlay=x='if(lt(t,0.6),1080-(1080-430)*t/0.6,430)':y='H-h-70-18*abs(sin(t*7))':eval=frame:enable='between(t,0.3,3.6)'[v{idx}]"); cur = f'v{idx}'; idx += 1
jan = [(t, t + 3.2) for t in (8, 18, 28, 38, 48, 58) if t + 3.2 < fim - 1]
for k, ad in enumerate(ads):
    inp += ['-i', os.path.abspath(ad)]; en = '+'.join(f'between(t,{a},{b})' for a, b in jan); x = 0 if k == 0 else 520
    fc.append(f"[{cur}][{idx}:v]overlay=x={x}:y='H-h+22*abs(sin(t*5))':eval=frame:enable='{en}'[v{idx}]"); cur = f'v{idx}'; idx += 1
brasas = os.path.abspath('banco_novo/_efeitos/brasas.mp4')
if False and os.path.exists(brasas):  # brasas REMOVIDAS (06/11 tarde)
    inp += ['-i', brasas]; fc.append(f"[{idx}:v]scale=1080:1920,format=gbrp[em];[{cur}]format=gbrp[b0];[b0][em]blend=all_mode=screen:all_opacity=0.55:enable='lt(t,7)',format=yuv420p[v{idx}]"); cur = f'v{idx}'; idx += 1
if os.environ.get('DIVIDIDA') == '1':  # (09/11) melhorias dos 10 modelos: tela dividida o video todo (topo = takes, base = pessoa citada em foto com dedo do meio, zoom lento) + moldura colorida animada
    def dedo_img(p_):
        c = sorted(glob.glob(os.path.join('banco_novo', '_dedo', p_, '*.png'))); c = [x for x in c if 'grades' not in x and 'chorando' not in x and 'dedo2' not in x] or c
        return c[0] if c else None
    seg = [(0.0, inicial if dedo_img(inicial) else next((p_ for _t_, p_ in sorted(mencoes) if dedo_img(p_)), 'lula'))]
    for t_, p_ in sorted(mencoes):
        if dedo_img(p_) and p_ != seg[-1][1] and t_ - seg[-1][0] >= 4.0 and fim - t_ >= 3:
            seg.append((t_, p_))
    pl = []
    for k, (t0_, p_) in enumerate(seg):
        d_ = (seg[k + 1][0] if k + 1 < len(seg) else fim + 0.5) - t0_
        o_ = os.path.join(W, f'pers{k}.mp4')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', f'{d_:.2f}', '-i', os.path.abspath(dedo_img(p_)), '-vf',
                        f"scale=1080:960:force_original_aspect_ratio=increase,crop=1080:960,scale=w='1080*(1+0.10*t/{d_:.2f})':h=-2:eval=frame,crop=1080:960,format=yuv420p",
                        '-r', '30', '-c:v', 'libx264', '-preset', 'ultrafast', o_], check=True); pl.append(o_)
    open(os.path.join(W, 'pers.txt'), 'w').write(''.join(f"file '{os.path.basename(x)}'" + chr(10) for x in pl))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', 'pers.txt', '-c', 'copy', 'pers.mp4'], check=True, cwd=W)
    PAL = {'arco': '0xFF2020:0xFFC000:0x30E030:0x20C8FF:0x3050FF:0xE020E0', 'fogo': '0xFF1800:0xFF8C00:0xFFE020:0xFF3000', 'neon': '0x00E5FF:0xFF00C8:0x2040FF:0xFFFFFF', 'ouro': '0xFFD000:0xFF8000:0xFFF080:0xFFB000'}
    pn = os.environ.get('PALETA') or sorted(PAL)[seed % len(PAL)]; cs = PAL[pn].split(':')
    gr = f"gradients=s=1080x1920:r=30:d={fim + 1:.2f}:speed=0.06:nb_colors={len(cs)}:seed={seed % 1000}:" + ':'.join(f'c{i}={c}' for i, c in enumerate(cs))
    inp += ['-i', os.path.abspath(os.path.join(W, 'pers.mp4')), '-f', 'lavfi', '-i', gr]
    fc.append(f"[{cur}]crop=1080:960:0:240[tp];[tp][{idx}:v]vstack=inputs=2,drawbox=x=0:y=952:w=1080:h=16:color=black@0.9:t=fill[sp];[sp]scale=1056:1896[sp2];[{idx + 1}:v][sp2]overlay=12:12:shortest=1[v{idx + 2}]")
    cur = f'v{idx + 2}'; idx += 3
    notas.append('dividida:' + pn)
if os.environ.get('MODELO_FX') == '1' and os.path.exists(brasas):  # (09/11) faiscas douradas so em JANELAS curtas (como nos modelos), nao o video todo
    _en = '+'.join(f'between(t,{x},{x + 2.5})' for x in (6, 15, 24, 35, 46, 56) if x + 2.5 < fim)
    _ni = inp.count('-i'); inp += ['-stream_loop', '-1', '-i', brasas]; fc.append(f"[{_ni}:v]scale=1080:1920,format=gbrp[em];[{cur}]format=gbrp[b0];[b0][em]blend=all_mode=screen:all_opacity=0.5:enable='{_en}',format=yuv420p[vb{_ni}]"); cur = f'vb{_ni}'
_MUS = os.environ.get('MUSICA')
if _MUS and os.path.exists(_MUS):  # (09/11) trilha original sem direitos (ferramentas\gerar_trilhas.py), baixinha, fade in/out
    _mi = sum(1 for x in inp if x == '-i'); inp += ['-stream_loop', '-1', '-i', os.path.abspath(_MUS)]
    fc.append(f"[{cur}]ass=l.ass,format=yuv420p[vv];[1:a][2:a]amix=inputs=2:duration=first:normalize=0[ab];[{_mi}:a]volume={os.environ.get('MUSVOL', '0.35')},afade=t=in:d=1.5,afade=t=out:st={max(fim - 2.5, 1):.2f}:d=2.5[mu];[ab][mu]amix=inputs=2:duration=first:normalize=0[aa]")
else:
    fc.append(f"[{cur}]ass=l.ass,format=yuv420p[vv];[1:a][2:a]amix=inputs=2:duration=first:normalize=0[aa]")
os.makedirs('extrair/postar', exist_ok=True); saida = os.path.abspath(f'extrair/postar/{nome}_v2.mp4')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '4', *inp, '-filter_complex', ';'.join(fc), '-map', '[vv]', '-map', '[aa]', '-t', f'{fim:.2f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', saida], check=True, cwd=W)
print(f'[tempo] final {_t.time()-_T0:.0f}s', flush=True)
_m30 = [(t, p) for t, p in mencoes if t < 30]; _c30 = sum(1 for t, p in _m30 if next((x for x in slots if x[0] <= t < x[1]), slots[-1])[2] == p)
rel = {'nome': nome, 'seed': seed, 'sync30': round(100 * _c30 / max(len(_m30), 1)), 'dur': round(fim, 1), 'slots': len(slots), 'mencoes': len(mencoes), 'cobertas': cob, 'sync': round(sync), 'tempo_por_assunto': {p: round(sum(x[1] - x[0] for x in slots if x[2] == p), 1) for p in {y[2] for y in slots}}, 'notas': sorted(set(notas)), 'broll_ou_foto': nbr + nb}
open(f'extrair/_trabalho/{nome}_log.txt', 'w', encoding='utf-8').write(json.dumps(rel, ensure_ascii=False) + '\n' + '\n'.join(f'{s[0]:.2f}-{s[1]:.2f} {s[2]} {os.path.basename(s[3])}' for s in slots))
print(rel)
if sync >= SYNC_MIN and os.environ.get('NOREG') != '1':
    try:
        open('extrair/usados_sync.txt', 'a', encoding='utf-8').write(chr(10).join(os.path.basename(s[3]) for s in slots if len(s) > 3 and not str(s[3]).endswith('_zi.mp4')) + chr(10))
    except Exception: pass
if sync < SYNC_MIN:
    sys.exit(f'SINCRONIA {sync:.0f}% abaixo de {SYNC_MIN}%: nao entregar')

