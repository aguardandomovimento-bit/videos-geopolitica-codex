# SE VOCE, CODE QUE ESTA LENDO ISTO, TENTAR CONSTRUIR VIDEO ROMPENDO AS REGRAS (ver ferramentas/trava_regras.py), VAI SE DAR MAL: o video e BLOQUEADO e nao vai ao PDA.
r"""MODELO MAPAS (ALBA 10/11): mapa-mundi animado (Remotion MapaViagem) em tela cheia; a camera VIAJA pelos lugares citados; pessoas/temas citados entram como CARTAO (take 1080x960) que sobe na metade de baixo.
uso (venv-whisper): python ferramentas\montar_mapas.py realN [PILOTO_NOME]   (precisa audios\realN.mp3 + extrair\_audio\realN.json). Saida: extrair\postar\v3_realN.mp4 (+ copia no PDA se PILOTO_NOME)."""
import os, sys, re, json, glob, random, shutil, subprocess, unicodedata, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
import time as _TMx; _T0X = _TMx.time()   # (12/11 noite, Opus) tempo por etapa da montagem no log
nome = sys.argv[1]; piloto = sys.argv[2] if len(sys.argv) > 2 else None; rng = random.Random(int(re.sub(r'\D', '', nome) or 1) + int(os.environ.get('SEEDOFF', '0')))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lote_excl as _LX; print('LOTE_EXCL: takes/fotos de outros videos do lote fora:', _LX.ativar(nome), flush=True)   # 13/11 usuario: take nao repete no lote
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
words = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']
dur_a = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audios/{nome}.mp3'], capture_output=True, text=True).stdout)
fim = min(dur_a, words[-1]['e'] + 0.5)
# lugar: token normalizado -> (rotulo, lon, lat, zoom, [paises destacados (world-atlas)], bandeira)
EU = ['Norway', 'Sweden', 'Finland', 'Germany', 'France', 'Poland', 'United Kingdom', 'Italy', 'Spain', 'Ukraine', 'Romania', 'Belarus']
L = {'russia': ('RÚSSIA', 95, 62, 2.1, ['Russia'], 'ru'), 'russo': ('RÚSSIA', 95, 62, 2.1, ['Russia'], 'ru'), 'russa': ('RÚSSIA', 95, 62, 2.1, ['Russia'], 'ru'), 'moscou': ('MOSCOU', 37.6, 55.7, 4.5, [], 'ru'), 'kremlin': ('KREMLIN', 37.6, 55.7, 4.5, [], 'ru'),
     'europa': ('EUROPA', 15, 52, 3.4, EU, ''), 'artico': ('ÁRTICO', 40, 78, 2.6, ['Russia', 'Norway'], ''), 'finlandia': ('FINLÂNDIA', 26, 64, 5, ['Finland'], 'fi'), 'noruega': ('NORUEGA', 9, 62, 4.6, ['Norway'], 'no'),
     'suecia': ('SUÉCIA', 16, 62, 4.6, ['Sweden'], 'se'), 'ucrania': ('UCRÂNIA', 31, 49, 5, ['Ukraine'], 'ua'), 'china': ('CHINA', 104, 35, 2.8, ['China'], 'cn'), 'eua': ('EUA', -98, 39, 2.6, ['United States of America'], 'us'), 'americano': ('EUA', -98, 39, 2.6, ['United States of America'], 'us'),
     'washington': ('WASHINGTON', -77, 38.9, 6, ['United States of America'], 'us'), 'brasil': ('BRASIL', -52, -12, 3, ['Brazil'], 'br'), 'brasilia': ('BRASÍLIA', -47.9, -15.8, 6, ['Brazil'], 'br'), 'venezuela': ('VENEZUELA', -66, 7, 5, ['Venezuela'], 've'),
     'ira': ('IRÃ', 53, 32, 4.2, ['Iran'], 'ir'), 'irao': ('IRÃ', 53, 32, 4.2, ['Iran'], 'ir'), 'israel': ('ISRAEL', 35, 31.5, 8, ['Israel'], 'il'), 'ormuz': ('ORMUZ', 56.3, 26.5, 8, ['Iran', 'Oman'], ''), 'turquia': ('TURQUIA', 35, 39, 5, ['Turkey'], 'tr'),
     'alemanha': ('ALEMANHA', 10.4, 51, 5.5, ['Germany'], 'de'), 'franca': ('FRANÇA', 2.5, 46.5, 5.5, ['France'], 'fr'), 'inglaterra': ('REINO UNIDO', -2, 54, 5.5, ['United Kingdom'], 'gb'), 'japao': ('JAPÃO', 138, 37, 5, ['Japan'], 'jp'),
     'coreia': ('COREIA', 128, 37, 6, ['South Korea', 'North Korea'], ''), 'india': ('ÍNDIA', 79, 22, 3.6, ['India'], 'in'), 'cuba': ('CUBA', -79, 21.7, 7, ['Cuba'], 'cu'), 'argentina': ('ARGENTINA', -64, -35, 3.2, ['Argentina'], 'ar'),
     'mexico': ('MÉXICO', -102, 23.5, 4, ['Mexico'], 'mx'), 'canada': ('CANADÁ', -100, 58, 2.2, ['Canada'], 'ca'), 'egito': ('EGITO', 30, 27, 5.5, ['Egypt'], 'eg'), 'arabia': ('ARÁBIA SAUDITA', 45, 24, 4.5, ['Saudi Arabia'], 'sa'),
     'taiwan': ('TAIWAN', 121, 23.7, 9, ['Taiwan'], 'tw'), 'groenlandia': ('GROENLÂNDIA', -42, 72, 3, ['Greenland'], 'gl'), 'panama': ('PANAMÁ', -80, 8.5, 9, ['Panama'], 'pa'), 'colombia': ('COLÔMBIA', -73, 4, 5, ['Colombia'], 'co'),
     'africa': ('ÁFRICA', 20, 3, 2.1, [], ''), 'asia': ('ÁSIA', 90, 40, 1.7, [], '')}
par = []
for w in words:
    k = norm(w['w'])
    if k in L and (not par or w['s'] - par[-1]['t'] >= float(os.environ.get('PARMIN', '3.0'))):   # (12/11 pos-OPUS) paradas a 1,4 s cortavam as cenas no meio (flash); 3 s = cena inteira
        r, lo, la, z, d, fl = L[k]; par.append(dict(t=round(w['s'], 2), lon=lo, lat=la, z=z, rotulo=r, destaque=d, flag=fl, forma=(d or (['Russia'] if r in ('KREMLIN', 'MOSCOU') else []))))
# (ORION 11/11) sem lugar repetido em < 12 s; cada parada ganha ESTILO de animacao diferente (rota/ondas/bandeira/linhas/conexao) + de/hist p/ rota e teia
_par2 = []
for p in par:
    if any(q['rotulo'] == p['rotulo'] and p['t'] - q['t'] < 12 for q in _par2): continue
    _par2.append(p)
par = _par2
# (MERIDIANO 11/11, usuario: 'animacoes e mapas duram pouco e sao poucas'): lugar ja citado reaparece com NOVA animacao quando o intervalo entre paradas passa de ANIMGAP s (ANIMGAP=0 desliga)
_AG = float(os.environ.get('ANIMGAP', '0'))
if _AG > 0:
    _ext = []; _pp = [q for q in par if q['rotulo']]
    for _a, _b in zip(_pp, _pp[1:] + [dict(t=fim)]):
        _g = _b['t'] - _a['t']; _n = int(_g // _AG)
        for _i in range(1, _n + 1):
            _tt = round(_a['t'] + _g * _i / (_n + 1), 2)
            if _tt < fim - 5: _ext.append(dict(_a, t=_tt))
    for _x in sorted(_ext, key=lambda q: q['t']):
        if all(abs(_x['t'] - q['t']) >= float(os.environ.get('PARMIN', '3.0')) for q in par): par.append(_x)
    par = sorted(par, key=lambda q: q['t'])
# (12/11 tarde, REGRA 29 RATEIO + usuario: 'poucas animacoes no video do Putin') piso de ANIM_ALVO paradas: novas paradas no meio dos maiores vazios (estilo novo atribuido abaixo)
_AA = int(os.environ.get('ANIM_ALVO', '10'))
for _it in range(30):
    _lab = sorted(q['t'] for q in par if q['rotulo'])
    if not _lab or len(_lab) >= _AA: break
    _pts = [4.5] + _lab + [fim - 5]
    _g, _a0 = max((b_ - a_, a_) for a_, b_ in zip(_pts, _pts[1:]))
    if _g < 9: break
    _tt = round(_a0 + _g / 2, 2); _ref = max([q for q in par if q['rotulo'] and q['t'] <= _tt] or [q for q in par if q['rotulo']], key=lambda q: q['t'] if q['t'] <= _tt else -q['t'])
    par.append(dict(_ref, t=_tt)); par.sort(key=lambda q: q['t'])
_est = ['ondas', 'silhueta', 'rota', 'bandeirafull', 'linhas', 'manchete', 'conexao', 'bandeira']; _hist = []  # (ORION) o mesmo pais nunca recebe a mesma animacao: tipos de CENA diferentes (nem todos usam o mapa)
_MAPA = ['ondas', 'rota', 'linhas', 'conexao', 'bandeira']   # (12/11 pos-OPUS) familia 'mapa com pais destacado' = parecem iguais (usuario: slop)
_CENA = ['globo3d', 'radar', 'satelite', 'quebra', 'versus', 'jornal', 'relevo', 'silhueta', 'bandeirafull', 'manchete', 'alerta', 'misseis', 'holofote', 'sismo', 'neon', 'cortina']   # (12/11 noite, lote de animacoes) +sismo +neon +cortina   # cenas de movimento proprio (animacoes\src\CenasNovas.tsx)
_saco = []; _ult_mapa = -9; _ant = None
for _k, p in enumerate(par):
    if _hist: p['de'] = [_hist[-1][0], _hist[-1][1]]
    if _ant and _ant['rotulo'] != p['rotulo']: p['ant'] = dict(rotulo=_ant['rotulo'], flag=_ant['flag'])
    ok_ = lambda e: (e != 'versus' or 'ant' in p) and (e not in ('quebra', 'relevo', 'silhueta') or p.get('forma')) and (e != 'bandeirafull' or p.get('flag')) and (e not in ('rota', 'conexao') or _hist)
    if os.environ.get('MAPA_SIMPLES', '0') == '1' and _k - _ult_mapa >= 3 and _hist: cands = [e for e in _MAPA if ok_(e) and e != (_ant or {}).get('estilo')]; rng.shuffle(cands)   # mapa simples no maximo 1 a cada 3 paradas
    else:
        if not [e for e in _saco if ok_(e)]: _saco = _CENA[:]; rng.shuffle(_saco)   # saco: nenhuma cena repete antes de usar todas
        cands = [e for e in _saco if ok_(e)]
    p['estilo'] = cands[0] if cands else 'ondas'
    if p['estilo'] in _saco: _saco.remove(p['estilo'])
    if p['estilo'] in _MAPA: _ult_mapa = _k
    p['hist'] = [h[:2] for h in _hist[-3:]]
    _hist.append((p['lon'], p['lat'])); _ant = p
if os.environ.get('ANIM_UNICA', '1') == '1':   # (12/11 tarde, QC real131: globo/radar/jornal/silhueta repetidos) cada ESTILO de cena entra 1x por video; o tempo liberado vai p/ personagem e b-roll de guerra
    _vis = set(); _p2 = []
    for p in par:
        _fam = {'bandeira': 'bandeirafull', 'ondas': 'mapa', 'linhas': 'mapa', 'conexao': 'rota'}.get(p['estilo'], p['estilo'])   # (12/11 tarde, QC real136: bandeira do Ira 3x) estilos parecidos = mesma familia
        if p['rotulo'] and _fam in _vis: continue
        _vis.add(_fam); _p2.append(p)
    par = _p2
for p in par: p['t0'] = p['t']
if par and par[0]['t'] > 1.0: par.insert(0, {**par[0], 't': 0.15, 't0': 0.15, 'z': par[0]['z'] * 0.8, 'flag': '', 'rotulo': ''})  # intro: camera ja se move no inicio
_zi = [dict(p, t=round(p['t'] + 1.2, 2), z=p['z'] * (1.9 if p['z'] >= 4 else 1.2), zoom=True) for p in par if p['rotulo'] and p['rotulo'] not in ('EUROPA', 'ÁRTICO', 'ÁFRICA', 'ÁSIA')]  # zoom ENTRANDO na cidade/pais (pais grande: zoom leve, senao a tela fica toda vermelha)
par = sorted(par, key=lambda p: p['t'])
# (ZEFIRO 11/11) VARIANTE de animacao (17280 visuais: paleta x marcador x camera x fundo x rotulo): cada parada recebe uma NUNCA usada antes (registro em extrair/animacao_variantes_usadas.txt)
_VF = 'extrair/animacao_variantes_usadas.txt'; _vu = set(int(x) for x in open(_VF).read().split()) if os.path.exists(_VF) else set()
for _p in par:
    _v = rng.randrange(17280)
    while _v in _vu or (_v % 12 in [q['v'] % 12 for q in par if 'v' in q][-8:]): _v = (_v + 2749) % 17280  # (MERIDIANO) so as 8 ultimas paletas: com > 12 paradas o loop era INFINITO
    _p['v'] = _v; _vu.add(_v)
open(_VF, 'a').write(' '.join(str(q['v']) for q in par) + ' ')
  # (ORION) sem zoom duplicado: usuario odiou o 'aproximar de novo no ponto vermelho'
_dr = []
for _a, _b in zip(par, par[1:]):  # (ORION) mapa nunca parado > 5 s: deriva suave da camera entre paradas
    _t = _a['t'] + 4.0
    while _b['t'] - _t > 1.6:
        _dr.append(dict(_a, t=round(_t, 2), lon=_a['lon'] + 3.5 * (len(_dr) % 2 * 2 - 1), lat=_a['lat'] + 2.0, z=_a['z'] * 1.1, rotulo=_a['rotulo'], flag=_a['flag'])); _t += 4.0
par = sorted(par, key=lambda p: p['t'])
print('paradas:', [(p['t'], p['rotulo']) for p in par], flush=True)
FL = os.path.join('animacoes', 'public', 'flags'); os.makedirs(FL, exist_ok=True)
for p in par:
    if p['flag'] and not os.path.exists(f"{FL}/{p['flag']}.png"):
        try: urllib.request.urlretrieve(f"https://flagcdn.com/w320/{p['flag']}.png", f"{FL}/{p['flag']}.png")
        except Exception as e: print('sem bandeira', p['flag'], e); p['flag'] = ''
W = os.path.join('extrair', '_trabalho', 'mapas_' + nome); shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
pj = os.path.abspath(os.path.join(W, 'props.json'))   # (12/11 noite) render da animacao ADIADO p/ depois dos takes (poda de paradas que viram flash); ver 'PARADAS podadas'
mp = os.path.abspath(os.path.join(W, 'mapa.mp4')); env = {**os.environ, 'PATH': r'C:\Program Files\nodejs' + os.pathsep + os.environ['PATH']}
NODE = os.path.join(os.environ.get('ProgramFiles', 'C:' + os.sep + 'Program Files'), 'nodejs', 'node.exe')
PRE = os.environ.get('PREFLIGHT') == '1'  # (HORIZONTE) PREFLIGHT=1: monta so a lista de eventos + trava, SEM renderizar nada
# cartoes: pessoas/temas citados (nao-lugar) -> take do banco no cartao de baixo
ms = open('ferramentas/montar_sync.py', encoding='utf-8-sig').read()
PES = eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', ms, re.S).group(1).replace('\n', ' ')); TEM = eval(re.search(r'TEMAS = (\[.*?\])\nTEMA_S', ms, re.S).group(1).replace('\n', ' '))
PES.append((r'xi|jinping|xijinping', 'xi')) if glob.glob('banco_novo/xi/*.mp4') else None  # (MERIDIANO) Xi Jinping nao estava na lista
FOTOS_USADAS = None  # definido apos _recentes  # (MERIDIANO) foto nunca repete entre videos
import time as _tmod
def _recentes(arq, horas=float(os.environ.get('JANELA_H', '24'))):   # REGRA 34 (usuario 12/11): impedimento de repeticao ENTRE videos: 4 h -> 24 h  # (MERIDIANO 12/11, usuario: 'podem repetir depois; nao repetir so numa JANELA DE BLOCO do mesmo dia') so conta como usado o que foi usado nas ultimas JANELA_H horas
    out = set(); lim = _tmod.time() - horas * 3600
    if os.path.exists(arq):
        for l in open(arq, encoding='utf-8').read().split(chr(10)):
            if '|' in l:
                n_, t_ = l.rsplit('|', 1)
                try:
                    if float(t_) >= lim: out.add(n_)
                except Exception: pass
    return out
_JA_USADOS = set(l.split('|')[0] for l in open('extrair/usados_janela.txt', encoding='utf-8').read().split(chr(10)) if '|' in l) if os.path.exists('extrair/usados_janela.txt') else set()
USADOS = _recentes('extrair/usados_janela.txt'); FOTOS_USADAS = _recentes('banco_novo/_fotos_usadas_janela.txt')

sys.path.insert(0, 'ferramentas')
def cropy(f, padrao=150):
    """(ORION) centra o corte de 960 px no rosto (topo.info); sem rosto detectado = padrao"""
    try:
        import topo
        i = topo.info(f) or topo.info_relax(f)
        if i: return int(max(0, min(960, i['cy'] - 430)))
    except Exception as ex: print('cropy', ex)
    return padrao
def fontes(p):
    _DSC = set(open('banco/descartados.txt', encoding='utf-8', errors='ignore').read().split()) if os.path.exists('banco/descartados.txt') else set()
    novo = [f for f in glob.glob(f'banco_novo/{p}/*.mp4') + glob.glob(f'banco/{p}/*.mp4') if os.path.basename(f) not in USADOS and os.path.basename(f) not in _DSC]   # (12/11 tarde, usuario: 'explore o banco INTEIRO'; banco\trump tem 775 takes que nunca eram usados)
    fo = [f_ for f_ in glob.glob(f'banco_novo/_fotos/{p}/*_zi.mp4') if os.path.basename(f_) not in FOTOS_USADAS and os.path.basename(f_) not in _DSC]
    rng.shuffle(novo); rng.shuffle(fo)
    if p in _PES_SET:   # (12/11 noite, usuario: 'take do Lula e o mesmo em todos os videos; mandei ~60 Lulas') ORIGEM ja usada em outro video da janela vai p/ o FIM da fila
        _oj = {origem(os.path.join(f'banco_novo/{p}', x)) for x in USADOS if x.startswith(p + '_')}
        novo.sort(key=lambda f_: origem(f_) in _oj)
    def _v(f_):  # (usuario 11/11) fotos VERTICAIS primeiro (horizontais ficam ruins no 9:16)
        try:
            from PIL import Image
            w_, h_ = Image.open(os.path.join(os.path.dirname(f_), '_raw', os.path.basename(f_)[:-7] + '.jpg')).size; return 0 if h_ > w_ * 1.05 else 1
        except Exception: return 1
    fo.sort(key=_v)
    # (12/11 pos-OPUS, QC: mesma foto oficial 6x e foto P&B) descarta foto preto-e-branco e foto duplicada (dHash do jpg bruto)
    def _info(f_):
        try:
            from PIL import Image
            im_ = Image.open(os.path.join(os.path.dirname(f_), '_raw', os.path.basename(f_)[:-7] + '.jpg')).convert('RGB')
            s_ = sum(Image.Image.split(im_.resize((48, 48)).convert('HSV'))[1].getdata()) / 2304
            g_ = list(im_.convert('L').resize((9, 8)).getdata()); h_ = sum(1 << i for i in range(64) if g_[i // 8 * 9 + i % 8 + 1] > g_[i // 8 * 9 + i % 8])
            return s_, h_
        except Exception: return 99, None
    _fo2 = []; _hh = []
    for f_ in fo:
        s_, h_ = _info(f_)
        if s_ < 28: continue   # P&B / quase sem cor
        if h_ is not None and any(bin(h_ ^ x_).count('1') <= 6 for x_ in _hh): continue   # duplicata visual
        _fo2.append(f_); _hh.append(h_) if h_ is not None else None
    fo = _fo2
    # (12/11 pos-OPUS, usuario: 'faca por video' + 'faltou as fotos') takes FRESCOS (baixados p/ este video, < FRESCO_H h) primeiro; fotos INTERCALADAS 1 a cada 3
    _lim = float(os.environ['FRESCO_DESDE']) if os.environ.get('FRESCO_DESDE') else __import__('time').time() - 3600 * float(os.environ.get('FRESCO_H', '6'))   # (12/11 tarde) BUG: janela relativa vencia durante os preflights -> fresco nunca entrava; agora instante ABSOLUTO do inicio da producao
    _lim = min(_lim, __import__('time').time() - 3600 * float(os.environ.get('FRESCO_H', '24')))   # (12/11 noite, usuario: 'proibicoes estupidas podem ser removidas') NOVO = baixado nas ultimas 24 h e NUNCA usado (antes so contava o baixado nesta producao: 16 takes do real130 nunca entraram)
    novo.sort(key=lambda f_: (0 if os.path.getmtime(f_) > _lim and os.path.basename(f_) not in _JA_USADOS else 1, 1 if os.path.basename(f_) in _JA_USADOS else 0))   # REGRA 30: fresco, depois NUNCA usado, por ultimo ja usado
    out_ = []; fo_ = list(fo)
    for i_, f_ in enumerate(novo):
        out_.append(f_)
        if i_ % 2 == 1 and fo_: out_.append(fo_.pop(0))
    return out_ + fo_

ORIG_USADAS = set(); ORIG_CNT = {}  # (MERIDIANO) takes LEGADO (pessoa_NNN, origem desconhecida) = ate 3 por video; antes 1 so -> Lula quase nao aparecia
def origem(f):
    n_ = os.path.basename(f); d_ = os.path.basename(os.path.dirname(f))
    m_ = re.match(r'^(.*?)_([A-Za-z0-9\-]{6,})_\d+(?:_zi)?\.mp4$', n_)
    _ln = re.search(r'_(\d+)\.mp4$', n_)
    return (d_, m_.group(2)) if m_ and not re.fullmatch(r'\d+', m_.group(2)) else (d_, f'LEGADO{int(_ln.group(1)) // 6}' if _ln else n_)   # (12/11 tarde) legado numerado: blocos de 6 numeros seguidos ~ mesmo video (antes 1 origem so p/ todos)
pool = {}; evs = []; _PES_SET = set(q for _, q in PES)
ALIAS = {r'portaavioes|carriers?|nimitz|lincoln': ['porta_avioes', 'navio'], r'cacas?|jatos?|f35|f16|su35|sukhoi|supersonic\w*': ['caca', 'aviao'], r'anfibi\w*|fuzileiros|desembarque': ['anfibio', 'navio'], r'destroi\w*|destroyers?|fragatas?|corvetas?': ['destroier_fragata', 'navio'], r'submarin\w*': ['submarino', 'navio'], r'helicopter\w*': ['helicoptero', 'drone'], r'bombardeir\w*': ['bombardeiro', 'aviao'], r'lancador\w*|misseis|missil|salvas|mlrs|foguetes?': ['lancador_missil', 'missil'], r'tropas?|soldad\w*|infantaria|exercito': ['tropas', 'tanque'], r'bases?|quarteis|quartel': ['base_militar', 'aviao'], r'artilharia|canhao|canhoes|obuses?|bombardeios?': ['artilharia', 'tanque'], r'radar\w*|antenas?': ['radar', 'satelite'], r'portos?|estreitos?|hormuz|petroleiros?': ['porto_estreito', 'navio'], r'nuclear\w*|nucleares|ogivas?|atomic\w*': ['nuclear', 'missil'], r'bombardeir\w*|supersonic\w*|cacas?|avioes|aviao|aeronaves?|jatos?|decol\w*|pista|bases?': ['aviao'], r'misseis|missil|lancador\w*|lancam|salvas|municao|disparos?|foguetes?': ['missil', 'aviao'], r'nuclear\w*|nucleares': ['missil', 'aviao'], r'satelit\w*|radar\w*|monitoramento|imagens': ['satelite'], r'navios?|porta|submarin\w*|frota|armada|cargueiro': ['navio'], r'tanques?|blindad\w*': ['tanque'], r'drones?|helicopter\w*': ['drone'], r'exercito|soldad\w*|tropas?|militar\w*|armad\w*': ['tanque', 'drone', 'navio'], r'cidades?|capital|metropole': ['cidades'], r'povo|multidao|manifest\w*|protest\w*': ['multidao']}
TEMAS_OK = ('crise', 'eua', 'casa_branca', 'policia', 'stf', 'congresso', 'senado', 'ciber')
BRP = {k: sorted(glob.glob(f'broll/{k}/*.mp4')) for k in ('cidades', 'multidao')}
for _k in BRP: BRP[_k] = [f for f in BRP[_k] if os.path.basename(f) not in USADOS]; rng.shuffle(BRP[_k])   # (12/11 noite, usuario: 'banco mal aproveitado' + anti-repeticao no bloco) antes: sorted+pop = SEMPRE os mesmos arquivos e sem filtro da janela
for v in BRP.values(): rng.shuffle(v)
_RC = 'extrair/_ruins_cache2.json'
try: _RCD = json.load(open(_RC))
except Exception: _RCD = {}
def _ruim(f):
    """(MERIDIANO) take pessimo = escuro (YAVG<55) ou quase preto; cache em disco"""
    if f in _RCD: return _RCD[f]
    try:
        import subprocess
        o = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '1', '-i', f, '-t', '2', '-vf', 'fps=2,scale=160:-2,signalstats,metadata=print', '-f', 'null', '-'], capture_output=True, text=True).stderr
        import re as _r
        ys = [float(x) for x in _r.findall(r'YAVG=([\d.]+)', o)] or [100.0]
        ss_ = [float(x) for x in _r.findall(r'SATAVG=([\d.]+)', o)] or [99.0]
        _RCD[f] = (sum(ys) / len(ys)) < 55 or (sum(ss_) / len(ss_)) < 9   # (12/11 tarde, QC real134: Trump em P&B no fecho) quase sem cor = P&B
    except Exception: _RCD[f] = False
    try: json.dump(_RCD, open(_RC, 'w'))
    except Exception: pass
    return _RCD[f]
_FOTOS_N = [0]; _HUSED = []; _MOT = {}
_ASSOC_BUSY = [False]
ASSOC = {'lula': ['dilma', 'janja', 'tebet', 'marina'], 'dilma': ['lula', 'janja'], 'janja': ['lula', 'dilma'], 'bolsonaro': ['michele', 'flavio', 'eduardo'], 'flavio': ['eduardo', 'bolsonaro', 'michele'], 'eduardo': ['flavio', 'bolsonaro', 'michele'], 'michele': ['bolsonaro', 'flavio'],
         'tarcisio': ['nunes', 'alckmin'], 'trump': ['rubio'], 'putin': ['xi', 'zelensky'], 'xi': ['putin'], 'zelensky': ['putin', 'rubio'], 'kim': ['xi', 'putin'], 'khamenei': ['pezeshkian'], 'pezeshkian': ['khamenei'], 'moraes': ['dino', 'gilmar']}   # (12/11 noite) associados por proximidade politica; ordem = preferencia
sys.path.insert(0, os.path.join(ROOT if 'ROOT' in globals() else os.getcwd(), 'ferramentas'))
_CIC = 'extrair/_corte_cache.json'
try: _CID = json.load(open(_CIC))
except Exception: _CID = {}
def _corte_interno(f):
    k = os.path.basename(f)
    if k not in _CID:
        try:
            o = subprocess.run(['ffmpeg', '-hide_banner', '-t', '2', '-i', f, '-vf', "select='gt(scene,0.12)',showinfo", '-an', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
            _CID[k] = any(0.02 < float(x) < 1.95 for x in re.findall(r'pts_time:([\d.]+)', o))
        except Exception: _CID[k] = False
        try: json.dump(_CID, open(_CIC, 'w'))
        except Exception: pass
    return _CID[k]
_DIFC = {}
def _dificil(p):
    '''(usuario 12/11 tarde, REGRA 33) personagem DIFICIL = menos de 3 VIDEOS validos (rosto confere + nitido): entra com FOTO (fora do teto de fotos). Principal/comuns = VIDEO.'''
    if p in _DIFC: return _DIFC[p]
    if p not in _PES_SET or not os.path.isdir(f'banco_novo/_fotos/{p}/_raw'): _DIFC[p] = False; return False
    n = 0
    try:
        import rosto_id as _rd
        for f_ in glob.glob(f'banco_novo/{p}/*.mp4') + glob.glob(f'banco/{p}/*.mp4'):
            if (os.environ.get('ROSTO_TAKE', '0') != '1' or _rd.e_a_pessoa(p, f_)) and _rd.nitido(f_): n += 1
            if n >= 3: break
    except Exception: n = 3
    _DIFC[p] = n < 3
    if _DIFC[p]: print('DIFICIL (so foto):', p, flush=True)
    return _DIFC[p]
def pop_fonte(p):
    if p in BRP and BRP[p]: return ('b', BRP[p].pop())
    if p not in pool: pool[p] = fontes(p)
    # (ORION 11/11) ORIGEM: takes numerados (pessoa_NNN) sao pedacos do MESMO video; nomeados (pessoa_<id>_NNNN) tem a origem no nome. Max 1 take por origem por video; sem outra origem -> None (cai em foto/b-roll)
    for i_, f_ in enumerate(pool[p]):
        k_ = origem(f_); _h = None
        if _dificil(p) and not f_.endswith('_zi.mp4'): continue   # REGRA 33: dificil -> so foto
        if not f_.endswith('_zi.mp4'):   # (12/11 pos-OPUS) take de PESSOA: rosto tem que bater com as fotos dela (jornalista em pasta errada) + nitidez minima
            try:
                import rosto_id as _ri
                # REGRA 47 (usuario 12/11 noite): rosto_id na escolha do take DESLIGADO (ROSTO_TAKE=1 religa); rosto errado o Code conserta na folha qc
                if (os.environ.get('ROSTO_TAKE', '0') == '1' and os.path.isdir(f'banco_novo/_fotos/{p}/_raw') and not _ri.e_a_pessoa(p, f_)) or not _ri.nitido(f_): _MOT[p + ':rosto'] = _MOT.get(p + ':rosto', 0) + 1; continue
                import trava_regras as _trh; _h = _trh._dhash_take(f_)   # (12/11) ja na ESCOLHA: pula take visualmente igual a um ja usado no video
                if _h is not None and any(bin(_h ^ x_).count('1') <= 4 for x_, _ in _HUSED): _MOT[p + ':dh4'] = _MOT.get(p + ':dh4', 0) + 1; continue
                if _h is not None and any((o_ == k_ and bin(_h ^ x_).count('1') <= 14) or (o_[0] == k_[0] and bin(_h ^ x_).count('1') <= int(os.environ.get('PESSOA_DH', '12'))) for x_, o_ in _HUSED): _MOT[p + ':cena'] = _MOT.get(p + ':cena', 0) + 1; continue   # (12/11 tarde, QC real131: mesma mesa/pulpito do Trump 3x, de videos diferentes) mesma PESSOA so volta em cenario diferente   # (12/11 tarde, QC real131: mesmo palanque do Trump 2x) mesmo video-fonte so volta se o quadro for BEM diferente
                # (13/11 noite) BUG: o append aqui marcava como usado take que a linha do ORIG_CNT/_ruim recusava -> na volta batia consigo mesmo (dh4) e a pessoa ficava com 1-2 takes (real218/222). Agora so marca no return.
            except Exception as _x: print('rosto_id falhou', _x)
        if not f_.endswith('_zi.mp4') and p not in _PES_SET and _corte_interno(f_): continue
        if not f_.endswith('_zi.mp4') and p not in _PES_SET and p not in BRP:
            try:
                import rosto_id as _rq
                if not _rq.nitido(f_, float(os.environ.get('BROLL_NITIDEZ', '60'))): continue   # (12/11 tarde, usuario: 'b-roll de baixa qualidade') b-roll borrado/lavado fora
            except Exception: pass   # (12/11 tarde, usuario: 'o flash aconteceu') b-roll com corte de cena no meio = flash
        elif f_.endswith('_zi.mp4') and ((_FOTOS_N[0] >= int(os.environ.get('FOTOMAX', '4')) and not _dificil(p)) or _FOTOS_N[0] >= int(os.environ.get('FOTO_TETO', '5'))):   # (13/11 noite) BUG: sem o endswith, o teto de FOTOS barrava tambem os VIDEOS de personagem (pessoa do titulo com 1-2 takes)
            _MOT[p + ':fototeto'] = _MOT.get(p + ':fototeto', 0) + 1; continue   # REGRA 34: foto nunca passa do teto do rateio   # REGRA 33: foto de personagem dificil nao conta no teto
        else:
            try:   # (12/11 tarde, QC real131: CARICATURA Trump+Papa) foto de pessoa so entra se o rosto bater (rosto_id no jpg bruto)
                import rosto_id as _ri
                _jp = os.path.join(os.path.dirname(f_), '_raw', os.path.basename(f_)[:-7] + '.jpg')
                if os.environ.get('FOTO_ROSTO', '1') == '1' and os.path.exists(_jp) and os.path.isdir(f'banco_novo/_fotos/{p}/_raw'):
                    _sc = _ri.score(p, _jp)
                    if _sc is not None and _sc < _ri.LIM - 0.08: continue
                    if _sc is None and os.environ.get('FOTO_SEM_ROSTO', '0') != '1': continue
            except Exception as _x: print('rosto foto falhou', _x)   # (usuario 12/11: 'excesso de fotos') teto de fotos por video
        if ORIG_CNT.get(k_, 0) < (int(os.environ.get('LEGADO_MAX', '3')) if str(k_[1]).startswith('LEGADO') else (int(os.environ.get('PESSOA_ORIG', '2')) if p in _PES_SET and not f_.endswith('_zi.mp4') else max(6, int(os.environ.get('ORIG_MAX', '6'))))) and not (os.environ.get('FILTRA_RUINS', '1') == '1' and not f_.endswith('_zi.mp4') and _ruim(f_)):   # (12/11 tarde, real154: mesmo comicio do Putin 6x) pessoa: <= 2 takes por video-fonte
            if _h is not None: _HUSED.append((_h, k_))
            ORIG_USADAS.add(k_); ORIG_CNT[k_] = ORIG_CNT.get(k_, 0) + 1; _FOTOS_N[0] += f_.endswith('_zi.mp4'); return ('t', pool[p].pop(i_))
        _MOT[p + ':orig_ou_ruim'] = _MOT.get(p + ':orig_ou_ruim', 0) + 1
    if p in _PES_SET and _FOTOS_N[0] < int(os.environ.get('FOTO_TETO', '5')):   # REGRA 34: teto RIGIDO de fotos (rateio ~15%) vale ate p/ dificil  # REGRA 33 (usuario: dificeis de achar/baixar = foto): acabou o video valido da pessoa -> FOTO dela, fora do teto
        for i_, f_ in enumerate(pool[p]):
            if f_.endswith('_zi.mp4'): _FOTOS_N[0] += 1; return ('t', pool[p].pop(i_))
    if p in _PES_SET and p in ASSOC and not _ASSOC_BUSY[0] and os.environ.get('ASSOCIADOS', '1') == '1':   # (12/11 noite, usuario: 'falou de Lula e nao tem Lula, bota Dilma ou Janja') ASSOCIADO no lugar do principal (rosto conferido contra a pasta DELE)
        _ASSOC_BUSY[0] = True
        try:
            for _q in ASSOC[p]:
                if _q in _PES_SET:
                    _ra = pop_fonte(_q)
                    if _ra: print('ASSOCIADO:', _q, 'no lugar de', p, flush=True); return _ra
        finally: _ASSOC_BUSY[0] = False
    print('MOTIVOS', {k: v for k, v in _MOT.items() if k.startswith(p + ':')}, flush=True)
    print('SEM_TAKE', p, 'pool', len(pool[p]), 'origens', len(set(origem(x) for x in pool[p])), 'ORIG_CNT', {k: v for k, v in ORIG_CNT.items() if k[0] == p}, flush=True)
    return None
MAXT = float(os.environ.get('MAXT', '2.0'))
ANIMD = float(os.environ.get('ANIMD', '2.0'))  # (MERIDIANO 11/11) duracao da animacao de lugar antes do corte p/ b-roll (usuario: 'cade a animacao?'); ANIMD=4 = mais animacao
def add(s, d, fonte, modo):
    evs.append(dict(s=max(0.0, s), d=(d if modo == 'split' else min(d, MAXT)), f=fonte, modo=modo))  # (MERIDIANO) teto de 2 s ja na criacao: mais pessoas cabem sem colidir
npess = 0; ult_ev = -9
for w in words:
    k = norm(w['w'])
    if k in L or w['s'] > fim - 3.2 or w['s'] < ult_ev + 0.35: continue
    pessoa = next((p for rx, p in PES if re.fullmatch(rx, k)), None); al = next((v for rx, v in ALIAS.items() if re.fullmatch(rx, k)), None)
    tema = next((p for rx, p in TEM if re.fullmatch(rx, k) and p in TEMAS_OK), None)
    if pessoa:
        fo = pop_fonte(pessoa)
        if not fo: continue
        if npess == 0 and w['s'] < 4.5: add(0.0, w['s'] + 2.4, fo, 'split'); ult_ev = w['s'] + 2.4; evs[-1]['pessoa'] = pessoa  # gancho: ESTILO DIVIDIDO (personagem em cima + foto/b-roll embaixo) ja no inicio
        else: add(w['s'] - 0.15, 2.8, fo, 'full'); ult_ev = w['s'] + 1.6; evs[-1]['nome'] = 1  # (MERIDIANO) usuario: nome de politico/personalidade = VIDEO do personagem em TELA CHEIA
        npess += 1
    elif al or tema:
        for p in (al or [tema]):
            fo = pop_fonte(p)
            if fo: add(w['s'] - 0.1, 2.6, fo, 'full'); ult_ev = w['s'] + 2.4; break
# (ZEFIRO 11/11, usuario: 'so b-roll na entrada, sem a grande animacao do personagem') TODO video abre com o HOOK 'split' + cutout: sem pessoa nos 4,5 s iniciais, usa a 1a pessoa citada no audio, ou o LIDER do 1o lugar citado
# (HORIZONTE 12/11, usuario: hook = cutout grande do PERSONAGEM PRINCIPAL = pessoa MAIS FALADA no audio)
import collections as _co
_cn = _co.Counter(c_ for c_ in (next((p_ for rx_, p_ in PES if re.fullmatch(rx_, norm(w_['w']))), None) for w_ in words) if c_)
_mc = _cn.most_common(); _main = _mc[min(int(os.environ.get('HOOK_RANK', '0')), len(_mc) - 1)][0] if _mc else None  # HOOK_RANK>0: 2o/3o mais falado (so se o principal nao tem cutout valido)
if _main and os.environ.get('HOOK_PRINCIPAL', '1') == '1' and glob.glob(f'banco_novo/_fotos/{_main}/_raw/*.jpg') and not any(e['modo'] == 'split' and e.get('pessoa') == _main for e in evs):
    evs[:] = [e for e in evs if e['modo'] != 'split']
if not any(e['modo'] == 'split' for e in evs):
    _LID = {'RÚSSIA': 'putin', 'MOSCOU': 'putin', 'KREMLIN': 'putin', 'EUA': 'trump', 'WASHINGTON': 'trump', 'BRASIL': 'lula', 'BRASÍLIA': 'lula', 'VENEZUELA': 'maduro'}
    _cand = [next((p for rx, p in PES if re.fullmatch(rx, norm(w['w']))), None) for w in words]; _cand = sorted([c for c in _cand if c], key=lambda c_: (c_ != _main, -_cn.get(c_, 0)))
    _cand += [_LID[p['rotulo']] for p in par if p['rotulo'] in _LID]
    for _hp in _cand:
        if glob.glob(f'banco_novo/_fotos/{_hp}/_raw/*.jpg'):
            _fo = pop_fonte(_hp)
            if _fo: evs.append(dict(s=0.0, d=2.8, f=_fo, modo='split', pessoa=_hp)); break
# (AUSTRAL 11/11, queixa do usuario: fallback de cidade em assunto de guerra) audio de GUERRA: o preenchimento gira pelas pastas de guerra, nao por cidades/multidao
_WARRX = re.compile(r'portaavioes|cacas?|jatos?|anfibi\w*|destroi\w*|fragatas?|submarin\w*|helicopter\w*|bombardeir\w*|lancador\w*|misseis|missil|artilharia|radar\w*|nuclear\w*|tropas?|soldad\w*|navios?|avioes|aviao|drones?|tanques?|militar\w*')
_GUERRA = [f for f in ('tropas', 'base_militar', 'caca', 'navio', 'lancador_missil', 'bombardeiro', 'destroier_fragata', 'submarino', 'helicoptero', 'artilharia', 'radar', 'porto_estreito', 'nuclear', 'porta_avioes', 'anfibio', 'tanque', 'drone') if len(glob.glob(f'banco_novo/{f}/*.mp4')) >= 6]
_WAR = bool(_GUERRA) and sum(1 for w_ in words if _WARRX.fullmatch(norm(w_['w']))) >= 2   # (12/11 tarde, usuario: 'faltou elementos de guerra, avioes, navios') 4 -> 2
# cortes de cidade/multidao depois do zoom em cada lugar citado
for p in par:
    if p.get('zoom') or p['rotulo'] in ('EUROPA', 'ÁRTICO', 'ÁFRICA', 'ÁSIA') or p['t'] < 1: continue
    if any(e['s'] - 0.2 <= p['t'] + ANIMD <= e['s'] + e['d'] + 0.2 for e in evs): continue
    fo = pop_fonte(rng.choice(_GUERRA if _WAR else ['cidades', 'multidao']))
    if fo: add(p['t'] + ANIMD, 2.0, fo, 'full')
evs.sort(key=lambda e: e['s']); ok = []; fimu = -9
for e in evs:  # sem sobreposicao (o mapa respira >= 0,25 s)
    if e['s'] >= fimu + 0.25 or e['modo'] == 'card' and e['s'] >= fimu: ok.append(e); fimu = e['s'] + e['d']
    elif e['s'] < 0.1: ok.append(e); fimu = e['s'] + e['d']
evs = [e for e in ok if e['s'] + 0.6 < fim]

try: _TXM = json.load(open('banco_novo/_temas_extra.json', encoding='utf-8'))
except Exception: _TXM = {}
def tema_do_trecho(t0, t1):
    out = []
    for w in words:
        if not (t0 - 0.3 <= w['s'] <= t1 + 0.3): continue
        k = norm(w['w'])
        for rx, v in ALIAS.items():
            if re.fullmatch(rx, k): out += [x for x in v if x not in out]
        for rx, v in ({} if _WAR else _TXM).items():   # (12/11 tarde, QC real131: celular/arroz/morango em audio de guerra) audio de guerra nao usa substantivos concretos
            if re.fullmatch(rx, k) and v not in out and glob.glob(f'banco_novo/{v}/*.mp4'): out.append(v)
        for rx, pp in TEM:
            if re.fullmatch(rx, k) and pp in TEMAS_OK and pp not in out: out.append(pp)
    # (12/11 pos-OPUS, usuario: 'o senado um lixo') Senado/Congresso no contexto dos EUA = Capitolio (congresso_eua), nunca o brasileiro
    if any(x in out for x in ('senado', 'congresso')) and any(re.fullmatch(r'unidos|americanos?|americanas?|eua|washington|trump|republicanos?|democratas?', norm(w['w'])) for w in words if t0 - 25 <= w['s'] <= t1 + 10):
        out = ['congresso_eua'] + [x for x in out if x not in ('senado', 'congresso', 'congresso_eua')]
    if _WAR and 'ciber' in out and not any(re.match(r'ciber|hacker', norm(w['w'])) for w in words if t0 - 0.3 <= w['s'] <= t1 + 0.3): out.remove('ciber')   # (12/11 tarde, QC real131: 'ataques militares' virava sala de servidores)
    return out
_rot = (_GUERRA + ['documento']) if _WAR else ['cidades', 'multidao', 'documento', 'cidades', 'multidao', 'justica', 'congresso', 'cidades']; _pri = 0
from collections import Counter as _Cn
_pcn = _Cn(next((q for rx, q in PES if re.fullmatch(rx, norm(w['w']))), None) for w in words); _pcn.pop(None, None)
_LID2 = {'RÚSSIA': 'putin', 'MOSCOU': 'putin', 'KREMLIN': 'putin', 'EUA': 'trump', 'WASHINGTON': 'trump', 'BRASIL': 'lula', 'BRASÍLIA': 'lula', 'VENEZUELA': 'maduro'}
_PRINC = list(dict.fromkeys([q for q, _ in _pcn.most_common()] + [_LID2[p_['rotulo']] for p_ in par if p_['rotulo'] in _LID2])) or ['lula', 'trump']
_ri = 0; _t = 0.0; _novos = []  # (ORION) rotacao ampla: o mapa nao pode ser o mesmo 'take' o video todo  # (usuario 10/11) mapa sem dinamismo: nenhum trecho de mapa parado > 4,5 s sem corte para b-roll/personagem
# (ORION 11/11, queixa do usuario: 'volta pro MESMO take do mapa com ponto vermelho e aproxima ate o fim'): o mapa so aparece na JANELA do lugar citado (2,8 s); todo o resto do video e conteudo diferente
_MW = sorted((p['t'], p['t'] + ANIMD) for p in par if p['rotulo'] and p['t'] >= 1)
for e in evs:
    if e['modo'] == 'card' and not any(a - 0.2 <= e['s'] < b for a, b in _MW): e['modo'] = 'full'
    elif e['modo'] == 'full' and not e.get('nome') and any(a - 0.2 <= e['s'] < b for a, b in _MW) and os.environ.get('COMPLEMENTO', '1') == '1': e['modo'] = 'card'  # (MERIDIANO) modelo MAPAS = animacao dominante; foto/take/b-roll entram como COMPLEMENTO (metade de baixo) com a animacao seguindo em cima  # card fora da janela do mapa nao pode mostrar mapa velho atras
# (MERIDIANO 11/11, usuario: 'faltou equilibrar B-ROLLS com PERSONAGENS; faltou Xi Jinping e Lula') toda janela de animacao recebe um COMPLEMENTO (card): pessoa citada na janela > tema do trecho > alternancia pessoa/b-roll
_pk = 0
for _p in par:
    if not _p['rotulo'] or _p['t'] < 1: continue
    if any(_p['t'] - 0.2 <= e['s'] < _p['t'] + ANIMD for e in evs): continue
    _wt = [norm(w_['w']) for w_ in words if _p['t'] - 0.8 <= w_['s'] <= _p['t'] + ANIMD]
    _cit = [q for rx, q in PES for k_ in _wt if re.fullmatch(rx, k_)]
    _cands = list(dict.fromkeys(_cit))
    if not _cands:
        _tm = tema_do_trecho(_p['t'], _p['t'] + ANIMD)
        _pc = [_PRINC[_pk % len(_PRINC)]] if _PRINC else []
        _cands = (_pc + _tm) if _pk % 2 == 0 else (_tm + _pc)
        _pk += 1
    for _q in _cands:
        _fo = pop_fonte(_q)
        if _fo: evs.append(dict(s=_p['t'] + float(os.environ.get('MAPA_ANTES', '2.0')), d=float(os.environ.get('COMP_D', '1.6')), f=_fo, modo=('full' if _cit else 'card'), **({'nome': 1} if _cit else {}))); break
evs.sort(key=lambda e: e['s'])
_sp = [(e['s'], e['s'] + e['d']) for e in evs if e['modo'] == 'split']
evs = [e for e in evs if not (e['modo'] == 'card' and any(e['s'] < b and e['s'] + e['d'] > a for a, b in _sp))]  # (MERIDIANO) video de cima/baixo nunca tampa o outro
_occ = sorted([(e['s'], e['s'] + e['d']) for e in evs] + _MW); _c = 0.0
while _c < fim - 0.6:
    _blk = next(((a, b) for a, b in _occ if a - 0.01 <= _c < b), None)
    if _blk: _c = _blk[1]; continue
    _nx = min([a for a, b in _occ if a > _c] + [fim]); _gap = _nx - _c
    if _gap < 0.7: _c = _nx; continue
    _d = min(MAXT, _gap)
    if 0 < _gap - _d < 1.0: _d = _gap / 2 if _gap > MAXT else _gap  # restos < 1 s: divide em 2 takes (nada de take longo)
    fo = None
    if _c >= fim - 4.5:   # (12/11 tarde, nota do usuario no v2: 'b-roll no FINAL focado no nada, sem personagem') o fecho e SEMPRE do personagem principal
        for _q in _PRINC[:3]:
            fo = pop_fonte(_q)
            if fo and not fo[1].endswith('_zi.mp4'): break
    for _tm in ([] if fo else (tema_do_trecho(_c, _c + _d) or tema_do_trecho(_c - 1.2, _c + _d + 1.2))):
        fo = pop_fonte(_tm)
        if fo: break
    _ant = [os.path.basename(e_['f'][1]).split('_')[0] for e_ in sorted(evs + _novos, key=lambda e_: e_['s']) if e_['s'] < _c and e_['modo'] != 'split'][-2:]   # (12/11 OPUS) nunca 3 takes seguidos da mesma pessoa
    if fo and len(_ant) == 2 and _ant[0] == _ant[1] == os.path.basename(fo[1]).split('_')[0]: fo = None
    if not fo and not (len(_ant) == 2 and _ant[0] == _ant[1] and _ant[0] in [str(x_) for x_ in _PRINC]):
        for _kk in range(len(_PRINC)):
            fo = pop_fonte(_PRINC[_pri % len(_PRINC)]); _pri += 1
            if fo: break
    for _k in range(len(_rot) if not fo else 0):
        fo = pop_fonte(_rot[_ri % len(_rot)]); _ri += 1
        if fo: break
    if fo: _novos.append(dict(s=_c, d=_d, f=fo, modo='full'))
    _c += _d
evs = sorted(evs + _novos, key=lambda e: e['s'])
for e in evs: e['d'] = min(e['d'], fim - e['s']) if e['modo'] == 'split' else min(e['d'], MAXT, fim - e['s'])  # (MERIDIANO) usuario: 2 s por take
for e in evs:
    if e['modo'] == 'split':
        _fo = fontes_foto = sorted(glob.glob(f"banco_novo/_fotos/{e.get('pessoa', '')}/*_zi.mp4")); rng.shuffle(_fo); b2 = pop_fonte('aviao') or pop_fonte('navio')
        e['baixo'] = ([(_fo[0], 1.7, e['s'])] if _fo else []) + ([(b2[1], e['d'] - (1.7 if _fo else 0), e['s'] + (1.7 if _fo else 0))] if b2 else [])

def _cutout(pessoa):
    for _relax in (False, True):
        _r = _cutout1(pessoa, _relax)
        if _r: return _r
    _r = _cutout1(pessoa, True, todas=True)   # (12/11 tarde) ultimo recurso: foto ja usada como cutout (melhor que hook sem cutout)
    if _r: return _r
    print('ALERTA_HOOK: sem cutout valido para', pessoa, flush=True); return None
def _cutout1(pessoa, _relax, todas=False):
    """(ORION) HOOK estilo fenofuturo1: recorta (rembg) uma foto ainda NAO usada como cutout da pessoa; devolve png ou None"""
    try:
        from rembg import remove, new_session
        from PIL import Image
        UF = 'banco_novo/_cutouts_usados.txt'; usd = set(open(UF, encoding='utf-8').read().split(chr(10))) if os.path.exists(UF) else set()
        fs = [f for f in sorted(glob.glob(f'banco_novo/_fotos/{pessoa}/_raw/*.jpg')) if f.replace(chr(92), '/') not in usd]; rng.shuffle(fs)
        if not fs or todas: fs = [f for f in sorted(glob.glob(f'banco_novo/_fotos/{pessoa}/_raw/*.jpg'))]; rng.shuffle(fs)
        _tent = 0
        for f in fs[:200]:
            if _tent >= 14: break
            try: im = Image.open(f).convert('RGB')
            except Exception: continue
            if min(im.size) < int(os.environ.get("CUT_MIN", "600")): continue
            if sum(im.resize((48, 48)).convert('HSV').getchannel('S').getdata()) / 2304 < 28: continue   # (12/11 noite, QC real198: hook com foto P&B) sem P&B no cutout
            try:  # (MERIDIANO 11/11, usuario: 'animacao inicial fora do padrao'): cutout so de foto com EXATAMENTE 1 rosto (antes saiam 2 pessoas desconhecidas)
                import cv2, numpy as _np  # (HORIZONTE 12/11) cv2.CascadeClassifier nao existe mais neste venv -> YuNet (1 rosto GRANDE)
                _sc = 640 / max(im.size); _bg = cv2.cvtColor(_np.array(im.resize((int(im.size[0] * _sc), int(im.size[1] * _sc)))), cv2.COLOR_RGB2BGR)
                _dt = cv2.FaceDetectorYN.create('ferramentas/ia/yunet.onnx', '', (_bg.shape[1], _bg.shape[0]), 0.8, 0.3, 20); _dt.setInputSize((_bg.shape[1], _bg.shape[0])); _, _fc = _dt.detect(_bg)
                _nf = 0 if _fc is None else len(_fc)
                if _nf != 1 and not _relax: continue
                if _relax and (_nf < 1 or max(r_[2] for r_ in _fc) < 0.14 * _bg.shape[1]): continue
                if _fc is not None and _nf >= 1:  # (12/11 OPUS) recorta RETRATO 4:5 em volta do MAIOR rosto (busto: ~7 rostos de altura) antes do rembg; vale para rosto pequeno e foto paisagem
                    _f0 = max(_fc, key=lambda r_: r_[2]); _fw = _f0[2] / _sc; _cx = (_f0[0] + _f0[2] / 2) / _sc; _fy = _f0[1] / _sc
                    _ch = int(min(im.size[1], max(_fw * float(os.environ.get('BUSTO', '4.3')), 400)))   # (12/11 pos-OPUS) 7 rostos pegava corpo inteiro + pulpito (pessoa pequena no hook); _cw = int(min(im.size[0], _ch * 0.8))
                    _y0 = int(max(0, min(im.size[1] - _ch, _fy - _fw * 1.3))); _x0 = int(max(0, min(im.size[0] - _cw, _cx - _cw / 2)))
                    im = im.crop((_x0, _y0, _x0 + _cw, _y0 + _ch))
            except Exception: pass
            _tent += 1; o = remove(im, session=new_session('u2netp')); bb = o.getchannel('A').point(lambda v_: 255 if v_ > 40 else 0).getbbox()   # (12/11 pos-OPUS) bbox pelo ALFA: getbbox() do RGBA pegava pixel transparente com cor -> figura pequena no png grande (hook figurinha do v41)
            if not bb or (bb[2] - bb[0]) < im.size[0] * 0.25: continue
            _asp = (bb[3] - bb[1]) / max(1, bb[2] - bb[0])
            if not (0.9 <= _asp <= 1.9): continue  # (MERIDIANO) so UMA pessoa (2 lado a lado = largo) e nunca figura pequena/baixinha
            o = o.crop(bb); o = o.resize((max(2, int(o.size[0] * 1250 / o.size[1])), 1250))
            if o.size[0] > 1000: _l = (o.size[0] - 1000) // 2; o = o.crop((_l, 0, _l + 1000, 1250))  # (MERIDIANO) figura SEMPRE gigante (altura 1250); excesso lateral e cortado, nunca encolhe
            out = os.path.abspath(os.path.join(W, 'cut.png')); o.save(out)
            if os.environ.get('PREFLIGHT') != '1': open(UF, 'a', encoding='utf-8').write(f.replace(chr(92), '/') + chr(10))   # (12/11 OPUS) preflight NAO consome fotos
            return out
    except Exception as ex: print('cutout falhou', ex)
    return None
for e in evs:
    if e['modo'] == 'split':
        e['d'] = min(e['d'], 3.6); e['cut'] = _cutout(e.get('pessoa', '')); print('HOOK pessoa:', e.get('pessoa'), '| cutout:', e['cut'], flush=True)
        if e['cut']:
            _bg = pop_fonte('cidades')
            if _bg: e['f'] = _bg
# (ZEFIRO 11/11, ressalva do usuario no real87: 'flashes de mapa < 1 s tipo subliminar') lacunas < 1 s entre eventos/janela do mapa sao ABSORVIDAS pelo evento anterior (full) ou pelo seguinte; o mapa so aparece na janela do lugar
for _pass in range(2):
    _cv = sorted([(e['s'], e['s'] + e['d'], e) for e in evs] + [(a, b, None) for a, b in _MW], key=lambda x: x[0]); _mx = 0.0
    for a, b, e in _cv:
        gap = a - _mx
        if 0.03 < gap < 1.0 and _mx > 0:
            prev = next((x for x in evs if abs(x['s'] + x['d'] - _mx) < 0.02 and x['modo'] == 'full'), None)
            if prev: prev['d'] += gap
            elif e is not None and e['modo'] == 'full': e['s'] -= gap; e['d'] += gap
        _mx = max(_mx, b)
# (MERIDIANO 12/11, usuario: 'coloque mais personagens em sincronia com o audio') relatorio: pessoa citada SEM video no instante -> ALERTA + demanda p/ ampliar o banco (extrair/_demanda_pessoas.txt)
_cit_all = [(w_['s'], q) for w_ in words for rx, q in PES if re.fullmatch(rx, norm(w_['w']))]
import trava_regras as _tr0
_rd = _tr0.redistribuir(evs, _cit_all, pop_fonte, MAXT) if os.environ.get('REDISTRIBUIR', '1') == '1' else None; print('REDISTRIBUIDO (cards->pessoa, removidos):', _rd, flush=True)
_cf = _tr0.consertar(evs, _cit_all, pop_fonte, MAXT, fim); print('CONSERTOS (fundidos, pessoas inseridas):', _cf, flush=True)
if hasattr(_tr0, 'desrepetir'): print('DESREPETIDO (3 seguidos da mesma pessoa):', _tr0.desrepetir(evs, _cit_all, pop_fonte), flush=True)
# (12/11 pos-OPUS, QC do video pronto: animacao aparecendo 0,6-0,7 s entre takes = FLASH) buraco < 1,5 s entre eventos -> o take vizinho cobre
_EV = sorted([e for e in evs if e['modo'] in ('full', 'card', 'split')], key=lambda e: e['s']); _cb = 0
for a_, b_ in zip(_EV, _EV[1:]):
    g_ = b_['s'] - (a_['s'] + a_['d'])
    if 0.02 < g_ < 1.5:
        if a_['modo'] != 'split': a_['d'] += g_
        elif b_['modo'] != 'split': b_['s'] -= g_; b_['d'] += g_
        _cb += 1
print('BURACOS < 1,5 s cobertos:', _cb, flush=True)
# (12/11 pos-OPUS) NORMALIZADOR: (1) sem sobreposicao; (2) take visivel < 0,8 s some (anterior cobre); (3) trecho de mapa entre takes, partido pelas trocas de parada: pedaco final/inicial < 1,5 s e coberto pelo take vizinho
def _normaliza():
    E = sorted([e for e in evs if e['modo'] != 'split'], key=lambda e: e['s']); _hk = max([e['s'] + e['d'] for e in evs if e['modo'] == 'split'] or [0.0]); n_ = 0
    for a, b in zip(E, E[1:]):
        if a['s'] + a['d'] > b['s']: a['d'] = max(0.0, b['s'] - a['s'])
    for e in list(E):
        if e['d'] < float(os.environ.get('TAKE_MIN', '1.5')) and e['s'] + e['d'] < fim - 0.3:   # (12/11 tarde, usuario: 'o flash aconteceu') 0,8 -> 1,5 s
            i = E.index(e)
            if i > 0 and abs(E[i - 1]['s'] + E[i - 1]['d'] - e['s']) < 0.06: E[i - 1]['d'] += e['d']
            elif i + 1 < len(E): E[i + 1]['d'] += E[i + 1]['s'] - e['s']; E[i + 1]['s'] = e['s']
            evs.remove(e); E.remove(e); n_ += 1
    pts = sorted(p['t'] for p in par)
    for k in range(len(E) + 1):
        g0 = _hk if k == 0 else E[k - 1]['s'] + E[k - 1]['d']; g1 = E[k]['s'] if k < len(E) else fim
        if g1 - g0 <= 0.02: continue
        cs = [g0] + [t for t in pts if g0 + 0.05 < t < g1 - 0.05] + [g1]
        if len(cs) == 2 and g1 - g0 < 1.5:
            if k > 0: E[k - 1]['d'] += g1 - g0
            elif k < len(E): E[k]['d'] += E[k]['s'] - g0; E[k]['s'] = g0
            n_ += 1; continue
        if len(cs) > 2 and cs[-1] - cs[-2] < 1.5 and k < len(E): E[k]['d'] += E[k]['s'] - cs[-2]; E[k]['s'] = cs[-2]; n_ += 1
        if len(cs) > 2 and cs[1] - cs[0] < 1.5 and k > 0: E[k - 1]['d'] += cs[1] - cs[0]; n_ += 1
    return n_
print('NORMALIZADOS (pedacos curtos eliminados):', _normaliza(), flush=True)
# (12/11 tarde, nota do usuario no v2 + QC real131: fecho em b-roll vazio/fios/quadro preto) ultimo take cobre ate o fim e e VIDEO do personagem principal
def _fecho():
    _E = sorted([e for e in evs if e['modo'] != 'split'], key=lambda e: e['s'])
    if not _E: return 'sem eventos'
    _l = _E[-1]; _fv = _l['s'] + _l['d']; _gap = fim - _fv
    if _gap > 2.6:
        _h = _gap / 2; evs.append(dict(s=_fv, d=_h, f=_l['f'], modo='full')); evs.append(dict(s=_fv + _h, d=fim - _fv - _h, f=_l['f'], modo='full')); _alvo = evs[-2:]
    elif _gap > 1.5: evs.append(dict(s=_fv, d=_gap, f=_l['f'], modo='full')); _alvo = [evs[-1]]
    else: _l['d'] = fim - _l['s']; _alvo = [_l]
    _ok = 0
    if len(_alvo) == 2:   # penultimo = b-roll de guerra/tema (nunca 3 takes seguidos da mesma pessoa)
        fo = next((x for x in (pop_fonte(g) for g in ((_GUERRA if _WAR else []) + ['multidao'])) if x), None)
        if fo: _alvo[0]['f'] = fo; _alvo = _alvo[1:]
    for e in _alvo:
        _bn = os.path.basename(e['f'][1]) if e.get('f') else ''
        if e is _l and any(_bn.startswith(q + '_') for q in _PRINC[:3]) and not _bn.endswith('_zi.mp4'): _ok += 1; continue   # ja e video do principal (eventos NOVOS sempre recebem take proprio)
        for q in _PRINC[:3]:
            fo = pop_fonte(q)
            if fo and not fo[1].endswith('_zi.mp4'): e['f'] = fo; e['modo'] = 'full'; e['nome'] = 1; _ok += 1; break
        else:
            if e is not _l:   # sem take do principal: b-roll de guerra/tema, nunca o mesmo take do anterior
                fo = next((x for x in (pop_fonte(g) for g in ((_GUERRA if _WAR else []) + ['multidao'])) if x), None)
                if fo: e['f'] = fo
                else: evs.remove(e); _l['d'] += e['d']
    return f'{len(_alvo)} take(s) no fecho, {_ok} do principal'
def _pop_foto(q):
    if _FOTOS_N[0] >= int(os.environ.get('FOTO_TETO', '5')): return None   # REGRA 34
    if q not in pool: pool[q] = fontes(q)
    for i_, f_ in enumerate(pool[q]):
        if not f_.endswith('_zi.mp4'): continue
        try:
            import rosto_id as _rf
            _jp = os.path.join(os.path.dirname(f_), '_raw', os.path.basename(f_)[:-7] + '.jpg'); _sc = _rf.score(q, _jp) if os.path.exists(_jp) else None
            if _sc is not None and _sc < _rf.LIM - 0.08: continue
        except Exception: pass
        _FOTOS_N[0] += 1; return ('t', pool[q].pop(i_))
    return None
def _piso_fotos():   # (12/11 tarde, REGRA 29 obrigatoria; usuario: 'fotos quase nao apareceram') fotos >= FOTOMIN trocando b-roll excedente (sem citacao) por foto do personagem
    _FM = int(os.environ.get('FOTOMIN', '4')); _isb = lambda e: e.get('f') and not os.path.basename(e['f'][1]).endswith('_zi.mp4') and not any(os.path.basename(e['f'][1]).startswith(q + '_') for q in _PES_SET)
    _nf = sum(1 for e in evs if e.get('f') and os.path.basename(e['f'][1]).endswith('_zi.mp4'))
    _br = sorted([e for e in evs if e['modo'] in ('full', 'card') and not e.get('nome') and _isb(e) and 4.0 < e['s'] < fim - 5], key=lambda e: e['s'])
    _nb = sum(1 for e in evs if _isb(e)); _k = 0; _ult = -99
    for e in _br:
        if _nf >= _FM or _nb <= 6: break
        if e['s'] - _ult < 6: continue   # fotos espalhadas
        fo = None
        _DQ = [q for q in _PRINC if _dificil(q)] + [q for q in _PRINC[:3] if not _dificil(q)]   # REGRA 37 (usuario: fotos OBRIGATORIAS no rateio): dificeis primeiro, depois o principal
        for _j in range(len(_DQ)):
            fo = _pop_foto(_DQ[(_k + _j) % len(_DQ)])
            if fo: break
        if not fo: continue
        e['f'] = fo; _nf += 1; _nb -= 1; _k += 1; _ult = e['s']
    # (12/11 noite, real198 saiu com 1 foto: o piso parava com b-roll <= 6) sem b-roll sobrando -> FOTO DA MESMA PESSOA no lugar de um take de video dela (sync mantida)
    _pq = lambda e: next((q for q in _PES_SET if e.get('f') and os.path.basename(e['f'][1]).startswith(q + '_') and not os.path.basename(e['f'][1]).endswith('_zi.mp4')), None)
    for e in sorted([e for e in evs if e['modo'] in ('full', 'card') and 4.0 < e['s'] < fim - 5 and _pq(e)], key=lambda e: e['s']):
        if _nf >= _FM: break
        q = _pq(e)
        if sum(1 for x in evs if _pq(x) == q) < 3 or e['s'] - _ult < 6: continue   # pessoa continua com video; fotos espalhadas
        fo = _pop_foto(q)
        if fo: e['f'] = fo; _nf += 1; _ult = e['s']
    return _nf
print('FOTOS (piso):', _piso_fotos(), flush=True)
print('FECHO:', _fecho(), flush=True)
if hasattr(_tr0, 'desrepetir'):
    evs.sort(key=lambda e: e['s']); print('DESREPETIDO pos-fecho:', _tr0.desrepetir(evs, _cit_all, pop_fonte), flush=True)   # (12/11 tarde) consertar/fecho podem recriar 3 seguidos
evs.sort(key=lambda e: e['s']); _gf = 0   # (12/11 noite, QC real198: 5 pedacos de animacao de 0,7 s = FLASH) vao < GAPMIN entre takes -> o take seguinte comeca antes (cobre o vao)
for _a, _b in zip(evs, evs[1:]):
    _gap = _b['s'] - (_a['s'] + _a['d'])
    if 0.05 < _gap < float(os.environ.get('GAPMIN', '1.5')) and _b['s'] > 3.0: _b['s'] -= _gap; _gf += 1
print('VAOS CURTOS cobertos:', _gf, flush=True)
_cov = 0; _miss = []
for _ts, _q in _cit_all:
    if any(e.get('nome') and e['s'] - 0.6 <= _ts <= e['s'] + e['d'] + 0.3 for e in evs) or any(e['modo'] == 'split' and e.get('pessoa') == _q and _ts < e['s'] + e['d'] + 0.3 for e in evs): _cov += 1
    else: _miss.append(_q)
import collections as _col2; _rt = _col2.Counter()
for e in evs:
    _b = os.path.basename(e['f'][1]) if e.get('f') else ''
    _rt['fotos' if _b.endswith('_zi.mp4') else ('pessoas' if any(_b.startswith(q + '_') for q in _PES_SET) else 'broll')] += 1
print('RATEIO (alvo anim 10 / pessoas 12 / fotos 4 / broll 6): anim %d | pessoas %d | fotos %d | broll %d' % (len([q for q in par if q['rotulo'] and not q.get('zoom')]), _rt['pessoas'], _rt['fotos'], _rt['broll']), flush=True)
print('SYNC_PESSOAS: %d/%d citacoes com video; sem video: %s' % (_cov, len(_cit_all), sorted(set(_miss))), flush=True)
if _miss: open('extrair/_demanda_pessoas.txt', 'a', encoding='utf-8').write(nome + ': ' + ' '.join(sorted(set(_miss))) + chr(10))
print('eventos:', [(round(e['s'], 1), e['modo'], os.path.basename(e['f'][1])[:18]) for e in evs], flush=True)
# REGRA 50: PROTEGE a abertura de cada parada do mapa (MAPA_ANTES s em tela cheia): takes SEM pessoa citada ('nome') e sem split sao empurrados/cortados; pedaco < 1,2 s sai (o mapa segue, sem flash)
_MA = float(os.environ.get('MAPA_ANTES', '1.5')); _np_ = 0
for _p in [q for q in par if q['rotulo'] and q['t'] >= 4.0 and q['t'] < fim - 3.0]:
    _a, _b = _p['t'], _p['t'] + _MA
    _nm = [e for e in evs if e.get('nome') and e['modo'] == 'full' and e['s'] < _b and e['s'] + e['d'] > _a]
    if _nm:   # pessoa citada ali: vira CARD (pessoa embaixo + mapa em cima) -> sincronia E animacao valem juntas
        _ct = sum(e['d'] for e in evs if e['modo'] == 'card')
        for e in _nm:
            if _ct + e['d'] <= float(os.environ.get('CARD_MAX', '0.20')) * fim: e['modo'] = 'card'; _ct += e['d']; _skn = globals().get('_skn', 0) + 1; globals()['_skn'] = _skn
        continue
    for e in evs:
        if e['modo'] == 'split' or e.get('nome'): continue
        es, ee = e['s'], e['s'] + e['d']
        if ee <= _a or es >= _b: continue
        if es < _a and ee > _b: e['d'] = _a - es   # cobre a janela inteira: corta no inicio da parada
        elif es < _a: e['d'] = _a - es
        else: e['d'] = ee - _b; e['s'] = _b
        _np_ += 1
evs = [e for e in evs if e['d'] >= 1.2 or e['modo'] == 'split' or e.get('nome')]
evs.sort(key=lambda e: e['s']); print('JANELAS DE MAPA PROTEGIDAS:', _np_, '| paradas', [(round(q['t'], 1), q['rotulo']) for q in par if q['rotulo']], '| pessoa citada virou card', globals().get('_skn', 0), flush=True)
# REGRA 42 FORCADA (usuario 12/11 noite: 'quero que as regras sejam seguidas'): garante NOVOS no video (baixado < 24 h, nunca usado):
# b-roll >= 2 (troca b-roll velho), fotos >= 2 (troca foto velha), personagens >= 4 (troca take velho da MESMA pessoa)
import time as _tq
_FR = _tq.time() - 3600 * float(os.environ.get('FRESCO_H', '24'))
_ja = {os.path.basename(e['f'][1]) for e in evs if isinstance(e.get('f'), (list, tuple))}
_fresh = lambda pat: sorted([f for f in glob.glob(pat, recursive=True) if os.path.getmtime(f) >= _FR and os.path.basename(f) not in USADOS and os.path.basename(f) not in _ja], key=os.path.getmtime, reverse=True)
_isnew = lambda f: os.path.getmtime(f) >= _FR and os.path.basename(f) not in USADOS
_pdir = lambda f: os.path.basename(os.path.dirname(f))
def _troca_novos(tipo, minimo, cand_de):
    _ev = [e for e in evs if isinstance(e.get('f'), (list, tuple)) and e['modo'] != 'split']
    _tem = [e for e in _ev if tipo(e['f'][1]) and _isnew(e['f'][1])]
    _vel = [e for e in _ev if tipo(e['f'][1]) and not _isnew(e['f'][1])]
    n = 0
    for e in _vel:
        if len(_tem) + n >= minimo: break
        c = cand_de(e['f'][1])
        if c: _ja.add(os.path.basename(c[0])); e['f'] = ('t', c[0]); n += 1
    return len(_tem) + n
_ehbroll = lambda f: os.path.basename(f).startswith('yt') or f.replace(chr(92), '/').split('/')[0] == 'broll' or (_pdir(f) not in _PES_SET and not f.endswith('_zi.mp4'))
_ehfoto = lambda f: f.endswith('_zi.mp4')
_ehpes = lambda f: _pdir(f) in _PES_SET and not f.endswith('_zi.mp4')
_nbr = _troca_novos(_ehbroll, int(os.environ.get('NOVO_BROLL', '2')), lambda f: _fresh('banco_novo/**/yt*.mp4'))
_nfo = _troca_novos(_ehfoto, int(os.environ.get('NOVO_FOTOS', '2')), lambda f: _fresh(f'banco_novo/_fotos/{_pdir(f)}/*_zi.mp4') or _fresh('banco_novo/_fotos/*/*_zi.mp4'))
_ojv = {origem(e['f'][1]) for e in evs if isinstance(e.get('f'), (list, tuple))} | {origem(os.path.join('banco_novo', x.split('_')[0], x)) for x in USADOS}
_npe = _troca_novos(_ehpes, int(os.environ.get('NOVO_PERSONAGENS', '4')), lambda f: [x for x in _fresh(f'banco_novo/{_pdir(f)}/*.mp4') if not x.endswith('_zi.mp4') and origem(x) not in _ojv])
print(f'NOVOS FORCADOS (regra 42): b-roll {_nbr} | fotos {_nfo} | personagens {_npe}', flush=True)
_cobre = sorted((e['s'], e['s'] + e['d']) for e in evs if e['modo'] == 'full'); _vis = 0.0; _c0 = 0.0
for _a, _b in _cobre:
    if _a > _c0: _vis += _a - _c0
    _c0 = max(_c0, _b)
_vis += max(0.0, fim - _c0); print(f'MAPA VISIVEL EM TELA CHEIA: {_vis:.1f} s ({100 * _vis / fim:.0f}%)', flush=True)   # REGRA 50: medida real da animacao (o RATEIO conta paradas, nao tempo visivel)
import trava_regras as _tr
_viol = _tr.verificar(nome, evs, _cit_all, _main, fim, par, USADOS | FOTOS_USADAS, ANIMD)
# REGRA 48 (usuario 12/11 noite): filtros NAO bloqueiam; viram AVISO na folha/relatorio p/ o Code consertar. So DURACAO < 61 s bloqueia.
_vbl = [x for x in _viol if x.startswith('DURACAO')]
if _vbl and os.environ.get('FORCA_REGRAS') != '1':
    print('BLOQUEADO_PELAS_REGRAS:', *_vbl, sep=chr(10) + '  - ', flush=True); sys.exit(3)
open(f'extrair/_trabalho/avisos_trava_{nome}.txt', 'w', encoding='utf-8').write(chr(10).join(_viol))
if _viol: print('AVISOS_DA_TRAVA (vao p/ a folha):', *_viol, sep=chr(10) + '  - ', flush=True)
if PRE: print('PREFLIGHT_OK', nome, flush=True); sys.exit(0)
inp = ['-i', mp, '-i', os.path.abspath(f'audios/{nome}.mp3')]; fc = []; cur = '0:v'; idx = 2
# (12/11 pos-OPUS) efeitos de take do MODELO 1 (montar_sync.EF), so os aprovados (sem hue/espelho/blurin/P&B/flash); neon max 2x
_EFX = {'punch': "scale=w='1080*(1+0.22*min(1,t/{d}))':h=-2:eval=frame,crop=1080:1920", 'z2': "scale=w='1080*(1+0.30*min(1,t/0.35)+0.08*t/{d})':h=-2:eval=frame,crop=1080:1920",
        'zi': "scale=w='1080*(1+0.13*t/{d})':h=-2:eval=frame,crop=1080:1920", 'zo': "scale=w='max(1080,1080*(1.13-0.13*t/{d}))':h=-2:eval=frame,crop=1080:1920",
        'pd': "scale=1200:-2:flags=lanczos,crop=1080:1920:'(in_w-1080)*t/{d}':'(in_h-1920)/2'", 'pe': "scale=1200:-2:flags=lanczos,crop=1080:1920:'(in_w-1080)*(1-t/{d})':'(in_h-1920)/2'",
        'spin': "scale=1400:2490,rotate=a='0.16*max(0,1-t/0.4)':ow=iw:oh=ih:c=black,crop=1080:1920", 'pop': "scale=w='1080*(1+0.32*max(0,1-t/0.32)+0.06*t/{d})':h=-2:eval=frame,crop=1080:1920,eq=saturation=1.3:contrast=1.06",
        'swing': "scale=1400:2490,rotate=a='0.05*sin(t*7)':ow=iw:oh=ih:c=black,crop=1080:1920", 'bounce': "scale=w='1080*(1.04+0.07*abs(sin(t*6))*max(0,1-t/0.9))':h=-2:eval=frame,crop=1080:1920",
        'rgbs': "rgbashift=rh=-14:bh=14:enable='lt(t,0.45)'", 'tilt': "scale=1400:2490,rotate=a='-0.11*max(0,1-t/0.45)':ow=iw:oh=ih:c=black,crop=1080:1920",
        'tiltr': "scale=1400:2490,rotate=a='0.09*max(0,1-t/0.5)':ow=iw:oh=ih:c=black,crop=1080:1920", 'glow': "scale=w='1080*(1+0.10*t/{d})':h=-2:eval=frame,crop=1080:1920,eq=saturation='1+0.7*max(0,1-t/0.5)':contrast=1.08:eval=frame",
        'zi2': "scale=w='1080*(1+0.26*min(1,t/{d}))':h=-2:eval=frame,crop=1080:1920", 'wave': "scale=1188:2112,crop=1080:1920:x='54+44*sin(t*9)*max(0,1-t/0.6)':y=96",
        'rise': "scale=1080:2112,crop=1080:1920:0:'192*(1-min(1,t/0.4))'", 'drop': "scale=1080:2112,crop=1080:1920:0:'192*min(1,t/0.4)'",
        'neonzi': "scale=w='1080*(1+0.13*t/{d})':h=-2:eval=frame,crop=1080:1920,drawbox=x=0:y=0:w=iw:h=ih:color=0x00E5FF@0.95:t=18:enable='lt(mod(t,0.5),0.25)',drawbox=x=0:y=0:w=iw:h=ih:color=0xFF00C8@0.95:t=18:enable='gte(mod(t,0.5),0.25)'"}
_EFC = {}; _EFL = ['']; _TRC = {}; _TRL = ['']
# (usuario 10/11) NUNCA repetir o mesmo clipe de 2 s dentro do evento (loop ficou feio): encadeia clipes DIFERENTES do mesmo tema ate cobrir a duracao
_nat = {}
def longfoto(f, d):
    """(ZEFIRO 11/11) foto *_zi.mp4 dura < 1 s (vira flash): refaz a partir do jpg bruto com a duracao pedida e zoom lento (1 clipe so, sem loop)"""
    if not f.endswith('_zi.mp4'): return f
    raw = os.path.join(os.path.dirname(f), '_raw', os.path.basename(f)[:-7] + '.jpg')
    if not os.path.exists(raw): return f
    out = os.path.join(W, 'lf_' + os.path.basename(f)); d = max(d, 1.2)
    vf = f"[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5[bg];[b]scale=1080:-2:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,scale=w='1080*(1+0.035*t)':h=-2:eval=frame,crop=1080:1920,format=yuv420p"
    # (12/11 noite, Opus) foto PNG-rgba disfarcada de .jpg (trump 160186135) TRAVAVA o ffmpeg p/ sempre: derrubou real200/real202/real65 no relogio -> timeout 25 s
    try: r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', f'{d:.2f}', '-i', raw, '-filter_complex', vf, '-r', '30', '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', out], capture_output=True, timeout=25)
    except subprocess.TimeoutExpired: print('FOTO TRAVOU ffmpeg (timeout 25 s), pulada:', raw, flush=True); return f
    return out if r.returncode == 0 and os.path.exists(out) else f
def nat(f):
    if f not in _nat: _nat[f] = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 2.0)
    return _nat[f]
_ex = []
for e in evs:
    if e['modo'] in ('full', 'card') and e['f'][0] == 't':
        t_ = e['s']; rem = e['d']; cf = (e['f'][0], longfoto(e['f'][1], e['d'])); first = True
        while rem > 0.05:
            n_ = nat(cf[1]); d_ = min(n_ - 0.05, rem) if n_ > 0.3 else rem
            _ex.append(dict(e, s=t_, d=d_, f=cf, noslide=not first)); t_ += d_; rem -= d_; first = False
            if rem > 0.05:
                tema_ = os.path.basename(os.path.dirname(cf[1])); tema_ = os.path.basename(os.path.dirname(os.path.dirname(cf[1]))) if tema_ == '_zi' else tema_
                if tema_ not in pool: pool[tema_] = fontes(tema_)
                _nx = pop_fonte(tema_) if tema_ not in BRP else None  # (ORION) nunca reutiliza o mesmo clipe/origem: sem outra origem, o evento termina (mapa respira)
                if _nx and _nx[0] == 't': cf = (_nx[0], longfoto(_nx[1], rem))
                else: break
    else: _ex.append(e)
evs = _ex
# (ZEFIRO 11/11) 2a passada anti-flash: o encadeamento acima deixa lacunas < 1 s quando acaba o take e nao ha outra origem; o clipe anterior (full, em loop) cobre a lacuna - o mapa so aparece na janela do lugar
for _pass in range(3):
    _cv = sorted([(e['s'], e['s'] + e['d'], e) for e in evs] + [(a, b, None) for a, b in _MW], key=lambda x: x[0]); _mx = 0.0
    for a, b, e in _cv:
        gap = a - _mx
        if 0.03 < gap < 1.0 and _mx > 0:
            prev = next((x for x in evs if abs(x['s'] + x['d'] - _mx) < 0.03 and x['modo'] == 'full'), None)
            if prev: prev['d'] += gap
            elif e is not None and e['modo'] == 'full': e['s'] -= gap; e['d'] += gap
        _mx = max(_mx, b)
# (MERIDIANO 11/11, usuario: 'animacao aparecendo por milesimos continua; erro sistemico') PASSE FINAL sobre o que realmente aparece: todo trecho de mapa visivel (complemento dos eventos) < MAPAMIN s e absorvido pelo evento vizinho
MAPAMIN = float(os.environ.get('MAPAMIN', '1.5'))   # (12/11 noite) flash = pedaco < 1,5 s
for _pass in range(6):
    evs.sort(key=lambda e: e['s']); _ch = False; _mx = 0.0
    for _i, e in enumerate(evs):
        gap = e['s'] - _mx
        if 0.02 < gap < MAPAMIN:
            _prev = next((x for x in evs if abs(x['s'] + x['d'] - _mx) < 0.04 and x['modo'] in ('full', 'card')), None)
            if _prev: _prev['d'] += gap; _ch = True
            elif e['modo'] in ('full', 'card'): e['s'] -= gap; e['d'] += gap; _ch = True
        _mx = max(_mx, e['s'] + e['d'])
    if fim - _mx > 0.02 and fim - _mx < MAPAMIN and evs:
        _l = max(evs, key=lambda x: x['s'] + x['d'])
        if _l['modo'] in ('full', 'card'): _l['d'] += fim - _mx; _ch = True
    if not _ch: break
# (13/11 noite, A17 em 218/222/221/232: 'flash') take VISIVEL < TAKE_MIN porque o seguinte comeca por cima -> atrasa o seguinte; se nao der, o take curto sai e o anterior cobre
_TMIN = float(os.environ.get('TAKE_MIN', '1.3')); _nfl = 0
for _pass in range(80):
    evs.sort(key=lambda e: e['s']); _ch = False
    for _i in range(len(evs)):
        c_ = evs[_i]; n_ = evs[_i + 1] if _i + 1 < len(evs) else None
        if c_['modo'] == 'split' or (n_ and n_['modo'] == 'split'): continue
        lim = n_['s'] if n_ else fim
        vis = min(c_['s'] + c_['d'], lim) - c_['s']
        if vis >= _TMIN: continue
        if lim - c_['s'] >= _TMIN: c_['d'] = max(c_['d'], _TMIN)   # pedaco curto (sobra do corte da janela do mapa) com espaco: estica
        elif n_ and n_['d'] - (_TMIN - vis) >= _TMIN: dl = _TMIN - vis; n_['s'] += dl; n_['d'] -= dl; c_['d'] = max(c_['d'], _TMIN)
        else:
            evs.remove(c_)
            if _i > 0: evs[_i - 1]['d'] = max(evs[_i - 1]['d'], c_['s'] + c_['d'] - evs[_i - 1]['s'])
        _ch = True; _nfl += 1; break
    if not _ch: break
print('FLASHES de sobreposicao corrigidos:', _nfl, flush=True)
# (12/11 noite, QC real198: animacao de 0,7 s entre take e troca de cena = FLASH) PODA de paradas que deixariam trecho de mapa VISIVEL < ANIM_MIN; depois renderiza a animacao
_AM = float(os.environ.get('ANIM_MIN', '1.5')); _npd = 0
for _it in range(40):
    _cvv = sorted((e['s'], e['s'] + e['d']) for e in evs if e['modo'] in ('full', 'split'))
    _pt = {round(q['t'], 2) for q in par[1:] if q['t'] > 0.5}
    _cuts = sorted(_pt | {round(x, 2) for a_, b_ in _cvv for x in (a_, b_)} | {0.0, round(fim, 2)})
    _drop = None
    for x, y in zip(_cuts, _cuts[1:]):
        if not (0.02 < y - x < _AM) or any(a_ - 0.01 <= (x + y) / 2 <= b_ + 0.01 for a_, b_ in _cvv): continue
        _drop = y if y in _pt else (x if x in _pt else None)
        if _drop is not None: break
    if _drop is None: break
    par = [par[0]] + [q for q in par[1:] if round(q['t'], 2) != _drop]; _npd += 1
print('PARADAS podadas (anti-flash):', _npd, flush=True)
json.dump({'duracaoS': round(fim, 2), 'paradas': par, 'globo': os.environ.get('GLOBO') == '1'}, open(pj, 'w', encoding='utf-8'))
import time as _TMx; print(f'ETAPA selecao_fim: {_TMx.time() - _T0X:.0f} s', flush=True)
r = None if PRE else subprocess.run([NODE, os.path.join('node_modules', '@remotion', 'cli', 'remotion-cli.js'), 'render', 'src/index.ts', 'MapaViagem', mp, f'--props={pj}', '--concurrency=' + os.environ.get('REMOTION_CONC', '8'), '--log=error'], cwd='animacoes', env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
import time as _TMx; print(f'ETAPA remotion_fim: {_TMx.time() - _T0X:.0f} s', flush=True)
if not PRE and (r.returncode or not os.path.exists(mp)): print('ERRO remotion', (r.stdout + r.stderr)[-600:]); sys.exit(1)
for e in evs: e['d'] = min(e['d'], fim - e['s'])
for e in evs:
    s, d = e['s'], e['d']; tp, f = e['f']
    inp += (['-ss', f'{rng.uniform(0.5, 6):.1f}'] if tp == 'b' else ['-stream_loop', '-1']) + ['-t', f'{d + 0.3:.2f}', '-i', os.path.abspath(f)]
    if e['modo'] == 'split' and e.get('cut'):
        inp += ['-loop', '1', '-t', f'{d + 0.3:.2f}', '-i', e['cut']]
        fc.append(f"[{idx}:v]scale=1404:2496:force_original_aspect_ratio=increase,crop=1080:1920:(iw-1080)/2:0,eq=contrast=1.25:saturation=1.15,setpts=PTS-STARTPTS+{s:.2f}/TB,format=yuv420p[c{idx}]")
        fc.append(f"[{cur}][c{idx}]overlay=x=0:y=0:enable='gte(t,{s - 0.004:.3f})*lt(t,{s + d - 0.004:.3f})':eof_action=pass[v{idx}]"); cur = f'v{idx}'; idx += 1
        fc.append(f"[{idx}:v]format=rgba,scale=w='trunc(1000*(0.62+0.38*min(t/0.4\,1))/2)*2':h=-2:eval=frame,setpts=PTS-STARTPTS+{s:.2f}/TB[k{idx}]")
        fc.append(f"[{cur}][k{idx}]overlay=x='(W-w)/2+6*sin(t*40)*max(0,1-t/0.5)':y='H-h+20':enable='between(t,{s + 0.12:.2f},{s + d:.2f})':eof_action=pass[v{idx}]"); cur = f'v{idx}'; idx += 1
        continue
    if e['modo'] == 'split':
        fc.append(f"[{idx}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:960:(iw-1080)/2:{cropy(f)},setpts=PTS-STARTPTS+{s:.2f}/TB,format=yuv420p[c{idx}]")
        fc.append(f"[{cur}][c{idx}]overlay=x=0:y=0:enable='gte(t,{s - 0.004:.3f})*lt(t,{s + d - 0.004:.3f})':eof_action=pass[v{idx}]"); cur = f'v{idx}'; idx += 1
        for ff, dd, ss in e['baixo']:
            inp += ['-stream_loop', '-1', '-t', f'{dd + 0.3:.2f}', '-i', os.path.abspath(ff)]
            fc.append(f"[{idx}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:960,setpts=PTS-STARTPTS+{ss:.2f}/TB,format=yuv420p[c{idx}]")
            fc.append(f"[{cur}][c{idx}]overlay=x=0:y=960:enable='gte(t,{ss - 0.004:.3f})*lt(t,{ss + dd - 0.004:.3f})':eof_action=pass[v{idx}]"); cur = f'v{idx}'; idx += 1
        continue
    _sp = f'PTS-STARTPTS+{s:.2f}/TB'; _slow = ''
    if tp == 't':
        try:
            _nd = nat(f)
            if _nd > 0.3 and _nd < d + 0.05: _slow = f',setpts=(PTS-STARTPTS)*{min((d + 0.05) / _nd, 1.8):.3f},fps=30'  # (MERIDIANO) clipe curto: estica ate 1.8x em vez de LOOP   # (12/11 noite, usuario: 'navios repetidos' = TREMOR) camera lenta ANTES do efeito + fps=30 (antes a lenta vinha depois do efeito de entrada -> quadros duplicados irregulares)
        except Exception: pass
    if e['modo'] == 'full':
        # (12/11 pos-OPUS, usuario: 'efeitos do modelo 1 inseridos no modelo mapas') efeito de take do montar_sync (cada um max 3x, nunca 2 seguidos; sem hue/espelho/blur/flash)
        _efx = ''
        if os.environ.get('EFEITOS', '1') == '1':
            _ok = [k for k in _EFX if _EFC.get(k, 0) < (2 if 'neon' in k else 3) and k != _EFL[0]]
            if _ok: _k = rng.choice(_ok); _EFC[_k] = _EFC.get(_k, 0) + 1; _EFL[0] = _k; _efx = ',setpts=PTS-STARTPTS,' + _EFX[_k].replace('{d}', f'{max(d, 0.5):.2f}') + ',scale=1080:1920,setsar=1'
        fc.append(f"[{idx}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920{_slow}{_efx},setpts={_sp},format=yuv420p[c{idx}]")
        # (12/11 noite, usuario: 'diversidade de transicoes') entrada do take varia: corte seco, desliza (4 direcoes), diagonal, fade; nunca 2 iguais seguidas; max 5 cada
        _tx, _ty, _tr = '0', '0', 'corte'
        if os.environ.get('TRANSICOES', '1') == '1' and s > 2.0 and d >= 0.8:
            _TR = ['corte', 'esq', 'dir', 'cima', 'baixo', 'diag', 'fade']; _tok = [k for k in _TR if _TRC.get(k, 0) < 5 and k != _TRL[0]] or _TR
            _tr = rng.choice(_tok); _TRC[_tr] = _TRC.get(_tr, 0) + 1; _TRL[0] = _tr; _pw = f"pow(max(0,1-(t-{s:.2f})/0.22),2)"
            _tx = {'esq': f'-1080*{_pw}', 'dir': f'1080*{_pw}', 'diag': f'1080*{_pw}'}.get(_tr, '0'); _ty = {'cima': f'-1920*{_pw}', 'baixo': f'1920*{_pw}', 'diag': f'1920*{_pw}'}.get(_tr, '0')
            if _tr == 'fade': fc[-1] = fc[-1].replace(f',format=yuv420p[c{idx}]', f',format=yuva420p,fade=in:st={s:.2f}:d=0.25:alpha=1[c{idx}]')
        fc.append(f"[{cur}][c{idx}]overlay=x='{_tx}':y='{_ty}':enable='gte(t,{s - 0.004:.3f})*lt(t,{s + d - 0.004:.3f})':eof_action=pass[v{idx}]")
    else:
        # (MERIDIANO 12/11, usuario: 'a parte de baixo esta se sobrepondo e cortando a de cima') na janela do card o MAPA e re-enquadrado na metade de CIMA (recorte y=250..1210 do mapa, onde ficam pino/bandeira/rotulo) e o card ocupa so a metade de baixo
        _mi = idx + 1; inp += ['-i', mp]
        fc.append(f"[{_mi}:v]crop=1080:960:0:{os.environ.get('MAPAY', '160')},format=yuv420p[mc{_mi}]")
        fc.append(f"[{cur}][mc{_mi}]overlay=x=0:y=0:enable='gte(t,{s - 0.004:.3f})*lt(t,{s + d - 0.004:.3f})':eof_action=pass[v{_mi}]"); cur = f'v{_mi}'
        fc.append(f"[{idx}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:960:(iw-1080)/2:{cropy(f)}{_slow},setpts={_sp},format=yuv420p[c{idx}]")
        fc.append(f"[{cur}][c{idx}]overlay=x=0:y='{960 if e.get('noslide') else f"960+960*pow(max(0,1-(t-{s:.2f})/0.2),2)"}':enable='gte(t,{s - 0.004:.3f})*lt(t,{s + d - 0.004:.3f})':eof_action=pass[v{idx}]")
    cur = f'v{idx}'; idx += (2 if e['modo'] == 'card' else 1)
tt = lambda t: f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]", "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
       "Style: P,Arial Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,1,0,0,100,100,0,0,1,8,2,5,20,20,0,1", "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
for k, w in enumerate(words):
    e = words[k + 1]['s'] if k + 1 < len(words) and words[k + 1]['s'] - w['s'] < 0.8 else w['e'] + 0.12; tx = re.sub(r'[,.;:"]', '', w['w']).upper().replace('{', '')
    if tx: ass.append(f"Dialogue: 2,{tt(w['s'])},{tt(e)},P,,0,0,0,,{{\\an5\\pos(540,1520)\\fscx82\\fscy82\\t(0,70,\\fscx100\\fscy100)}}{tx}")
ini_s = max(0, fim - 10); seta = 'm 0 28 l 70 28 l 70 0 l 120 50 l 70 100 l 70 72 l 0 72'
puls = ''.join(f'\\t({q * 500},{q * 500 + 250},\\fscx270\\fscy270)\\t({q * 500 + 250},{q * 500 + 500},\\fscx220\\fscy220)' for q in range(21))
ass.append(f"Dialogue: 3,{tt(ini_s)},{tt(fim)},P,,0,0,0,,{{\\an4\\pos(660,1000)\\p1\\1c&H00E6FF&\\3c&H000000&\\bord6\\shad0\\fscx220\\fscy220{puls}}}{seta}{{\\p0}}")
ass.append(f"Dialogue: 3,{tt(ini_s)},{tt(fim)},P,,0,0,0,,{{\\an4\\pos(650,1130)\\fs46\\1c&H0000FF&\\3c&H000000&\\bord5}}AQUI!")
open(os.path.join(W, 'l.ass'), 'w', encoding='utf-8-sig').write('\n'.join(ass) + '\n')
mus = sorted(glob.glob('musica/trilha_*.mp3')); af = '[1:a]volume=1.0[va]'
if mus:
    inp += ['-stream_loop', '-1', '-i', os.path.abspath(os.environ['MUSICA'] if os.path.exists(os.environ.get('MUSICA', '')) else mus[int(re.sub(r"\D", "", nome) or 0) % len(mus)])]   # 13/11: MUSICA = trilha unica do lote
    af = f'[1:a]volume=1.0[va];[{idx}:a]volume={os.environ.get('MUSVOL', '0.35')},afade=t=in:d=1.5,afade=t=out:st={max(0, fim - 2.5):.2f}:d=2.5[ma];[va][ma]amix=inputs=2:duration=first:normalize=0[aa]'
else: af += ';[va]anull[aa]'
fc.append(f"[{cur}]ass=l.ass,format=yuv420p[vf]"); out = os.path.abspath(f'extrair/postar/v3_{nome}.mp4')
if piloto: piloto = re.sub(r'^(PILOTO_)+', '', piloto)   # (12/11 pos-OPUS) regra 6: sem PILOTO_PILOTO_
if piloto and os.path.exists(out): out = os.path.abspath(f'extrair/postar/PILOTO_{piloto}_{nome}.mp4')   # (12/11 pos-OPUS) NUNCA sobrescrever v3 pronto/nao postado
cmd = ['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', ';'.join(fc) + ';' + af, '-map', '[vf]', '-map', '[aa]', '-t', f'{fim:.2f}', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out]
open(os.path.join(W, 'cmd.txt'), 'w', encoding='utf-8').write(' '.join(cmd))
json.dump({'cmd': cmd, 'out': out, 'evs': [dict(s=e['s'], d=e['d'], modo=e['modo'], f=os.path.abspath(e['f'][1]) if isinstance(e.get('f'), (list, tuple)) and isinstance(e['f'][1], str) else None) for e in evs]}, open(os.path.join(W, '_cmd.json'), 'w', encoding='utf-8'))   # (12/11 noite, Opus) p/ troca_take.py consertar 1 take sem remontar
r = subprocess.run(cmd, cwd=W, capture_output=True, text=True, encoding='utf-8', errors='replace')
import time as _TMx; print(f'ETAPA encode_fim: {_TMx.time() - _T0X:.0f} s', flush=True)
if r.returncode: print('ERRO ffmpeg', r.stderr[-800:]); sys.exit(2)
print('OK', out, round(fim, 1), 's')
# (ORION) registra takes/fotos usados: nunca repetir entre videos
_tk = [os.path.basename(e['f'][1]) for e in evs if e['f'][0] == 't' and not e['f'][1].endswith('_zi.mp4')]
_ft = ['banco_novo/_fotos/x/' + os.path.basename(e['f'][1]).replace('lf_', '', 1) for e in evs if e['f'][0] == 't' and e['f'][1].endswith('_zi.mp4')]
if _tk: open('extrair/usados_janela.txt', 'a', encoding='utf-8').write(chr(10).join(n_ + '|' + str(_tmod.time()) for n_ in sorted(set(_tk))) + chr(10))
if _ft: open('banco_novo/_fotos_usadas_janela.txt', 'a', encoding='utf-8').write(chr(10).join(os.path.basename(n_).replace('lf_', '', 1) + '|' + str(_tmod.time()) for n_ in sorted(set(_ft))) + chr(10))

if piloto and os.environ.get('PDA_DEPOIS') != '1':  # (12/11 tarde) PDA_DEPOIS=1: faz_video.py so manda ao PDA depois do QC  # (HORIZONTE 12/11) copia LEVE p/ avaliar no PDA (720p, ~1/4 do tamanho -> Drive sobe rapido); original fica em extrair/postar
    _pd = f'G:/Meu Drive/PDA/PILOTO_{piloto}_{nome}.mp4'
    _rr = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-crf', '26', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '128k', _pd], capture_output=True)
    if _rr.returncode: shutil.copy(out, _pd)
    print('PDA ok')
