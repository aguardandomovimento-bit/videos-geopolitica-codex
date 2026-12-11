r"""MODELO PERSONAGEM UNICO (usuario 13/11 noite): fenofuturo (legenda 1 palavra, setinha, whooshes, cortes ~2 s) + ANIMACOES (Remotion) de cena.
Distribuicao FIXA por video (32 slots): 15 videos do personagem + 7 animacoes (estilos sempre variados) + 5 fotos do personagem + 5 b-rolls (tema do que o audio fala).
1 video por personagem por DIA => SEM filtros de repeticao (dh4/cena/lote_excl/janela). Variedade vem de SEQUENCIA MATEMATICA: passo coprimo ~ razao aurea (0,618*N) sobre os
arquivos do banco, com cursor persistente (extrair\seq_personagem.json): percorre o banco INTEIRO antes de repetir qualquer take.
uso (venv-whisper): python ferramentas\montar_personagem.py realN PESSOA     (PESSOA = pasta em banco_novo\, ex.: trump, lula, bolsonaro)
precisa: audios\realN.mp3 + extrair\_audio\realN.json. Saida: extrair\postar\v3_realN.mp4 (depois: finaliza.py N -> checklist -> entrega)."""
import os as _o18; [_o18.environ.setdefault(_k, '1') for _k in ('ORDEM_USUARIO', 'FORCA_RATEIO', 'FORCA_REGRAS', 'ORDEM_PORTAO')]   # (usuario 18/11) NENHUM bloqueio automatico: so o USUARIO trava video; travas viram avisos
import os, sys, re, json, glob, math, random, shutil, subprocess, unicodedata, urllib.request, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, 'ferramentas')
import polir as PL
from enquadra import crop_rosto   # (usuario 14/11) split enquadrado pelo ROSTO (antes y fixo cortava a cabeca)
nome, pessoa = sys.argv[1], sys.argv[2]
if pessoa == 'auto':   # PRIORIDADE (usuario 13/11): quem tem MAIS material no banco (ver ranking_banco.py)
    from ranking_banco import ranking; pessoa = ranking()[0][0]; print('auto ->', pessoa, flush=True)
NV, NA, NF, NB = (6, 3, 2, 3) if os.environ.get('CURTO') == '1' else (15, 7, 5, 5); NS = NV + NA + NF + NB   # 32 slots (CURTO=1: 14 slots p/ ~30 s, ~2 s por take; usuario 13/11 curtinho Facebook)
TD = 0.18; FPS = 30
if os.path.exists(f'extrair/postar/v3_{nome}.mp4') and os.environ.get('FORCE') != '1': sys.exit(f'RECUSADO: v3_{nome}.mp4 ja existe (nao sobrescrever master; use um realN NOVO ou FORCE=1)')
seed = int(re.sub(r'\D', '', nome) or 1) + int(os.environ.get('SEEDOFF', '0')); rng = random.Random(seed)
W = os.path.join('extrair', '_trabalho', 'pers_' + nome); shutil.rmtree(W, ignore_errors=True); os.makedirs(W)
open(os.path.join('extrair', '_trabalho', f'pessoa_{nome}.txt'), 'w', encoding='utf-8').write(pessoa)   # (16/11) finaliza.py le p/ o hook_fx (foto do dedo do personagem)
def norm(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
def ff(*a): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '2', *a], check=True, timeout=300)   # (Opus 14/11) real255 travou 30 min numa foto (png com nome .jpg): limite de 5 min

# ---------- audio ----------
AUD = os.path.abspath(f'audios/{nome}.mp3'); J = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))
words = J['words']; D = round(dur(AUD), 2); d = D / NS
print(f'audio {D}s  slot {d:.2f}s  slots {NS}', flush=True)
if D < 61 and os.environ.get('CURTO') != '1': print('AVISO: audio < 61 s (regra: video >= 61 s)', flush=True)

# ---------- SEQUENCIA MATEMATICA (cursor persistente) ----------
SF = 'extrair/seq_personagem.json'; ST = json.load(open(SF, encoding='utf-8')) if os.path.exists(SF) else {'cur': {}, 'run': {}}
def passo(N):
    if N <= 1: return 1
    s = max(1, round(N * 0.6180339887))
    while math.gcd(s, N) != 1: s += 1
    return s
def fonte(f):   # (usuario 13/11) id do VIDEO-FONTE do take: nome_<id>_<nn> -> id; nome_<id> sem sufixo -> o proprio arquivo
    b = os.path.splitext(os.path.basename(f))[0]; m = re.match(r'^(.+?)_(\d+)$', b)
    return m.group(1) if m and '_' in m.group(1) else b
LOC = {}; FUSADA = set(); NO_VIDEO = set()   # NO_VIDEO: arquivos ja usados NESTE video por QUALQUER chave (v:/h:/s:/o:/a: usam a mesma pasta; 280/290/293 repetiram take)
def _lote_usados():   # (Opus 14/11) A11: takes/fotos ja usados pelos OUTROS videos do lote (titulos_lote.csv + lote42) -> o montador nem escolhe (antes 18 de 19 videos davam A11)
    import csv as _csv; ns = set()
    try: ns |= {r[0].strip() for r in _csv.reader(open('extrair/_trabalho/titulos_lote.csv', encoding='utf-8')) if r and r[0].startswith('real')}
    except Exception: pass
    for lf in glob.glob('extrair/_trabalho/real*_log.txt'):
        m_ = re.match(r'real(\d+)_log', os.path.basename(lf))
        if m_ and abs(int(m_.group(1)) - int(re.sub(r'\D', '', nome) or 0)) <= 60: ns.add('real' + m_.group(1))
    ns.discard(nome); u = set()
    for v_ in ns:
        try: u |= set(re.findall(r'[\w\-.]+?\.(?:mp4|jpg|jpeg|png)', open(f'extrair/_trabalho/{v_}_log.txt', encoding='utf-8').read()))
        except Exception: pass
    return u
LOTE_USADOS = _lote_usados() if os.environ.get('LOTE_LIVRE') != '1' else set()
print(f'lote: {len(LOTE_USADOS)} takes/fotos de outros videos ficam fora', flush=True)
from usados24 import bloqueados as _b24, registra as _r24
U24 = _b24(nome); print(f'24h: {len(U24)} takes/fotos/b-rolls usados nas ultimas 24 h ficam fora (regra do usuario)', flush=True)
FALLBACK = sorted(glob.glob('broll/cidades/*.mp4') + glob.glob('broll/congresso/*.mp4') + glob.glob('broll/parliament/*.mp4')); random.Random(seed).shuffle(FALLBACK)
import vhash as _vh; VIS = []   # takes/fotos de pessoa ja escolhidos neste video (p/ o hash visual)
U24F = {fonte(x) for x in U24}   # (usuario 15/11 'nao e o mesmo take, e a mesma FONTE') nivel 0 tambem evita VIDEO-FONTE usado por outro video nas ultimas 24 h (cortes diferentes do mesmo video parecem repeticao); banco curto = nivel 1 aceita
# (usuario 15/11) ULTIMA OPCAO quando falta fonte da pessoa: personagens LIGADOS a ela (aliados, inimigos, mesmo assunto) compoem a cena. Ordem = preferencia.
REL = {'putin': ['zelensky', 'trump', 'xi', 'rubio', 'vance'], 'zelensky': ['putin', 'trump', 'vance', 'rubio'], 'xi': ['putin', 'trump', 'rubio'], 'trump': ['vance', 'rubio', 'putin', 'zelensky', 'xi'],
       'moro': ['lula', 'moraes', 'bolsonaro', 'flavio'], 'moraes': ['bolsonaro', 'mendonca', 'nunes_marques', 'lula'], 'mendonca': ['moraes', 'nunes_marques', 'bolsonaro'], 'nunes_marques': ['mendonca', 'moraes', 'bolsonaro'],
       'nikolas': ['motta', 'bolsonaro', 'flavio', 'lula'], 'motta': ['nikolas', 'davi', 'lula'], 'davi': ['motta', 'lula', 'nikolas'], 'flavio': ['bolsonaro', 'lula', 'nikolas', 'tarcisio'],
       'bolsonaro': ['flavio', 'lula', 'moraes', 'michele'], 'lula': ['bolsonaro', 'dilma', 'alckmin', 'moraes'], 'tarcisio': ['bolsonaro', 'flavio', 'lula'], 'michele': ['bolsonaro', 'flavio'], 'eduardo': ['bolsonaro', 'flavio', 'trump'], 'dilma': ['lula', 'alckmin']}
_POL_BR = ['lula', 'flavio', 'bolsonaro', 'motta', 'davi', 'janones', 'nikolas', 'tarcisio', 'moraes', 'gilmar', 'dino', 'fux', 'mendonca', 'moro', 'nunes_marques', 'toffoli', 'zanin', 'barroso', 'messias', 'carmen', 'michele', 'eduardo', 'stf', 'senado', 'congresso']
_GEO = ['trump', 'putin', 'xi', 'zelensky', 'vance', 'rubio', 'netanyahu', 'macron']
def _elenco(pessoa_, n=5):
    """(usuario 21/11) ELENCO DE REFORCO: pessoa sem takes suficientes => encher com 3 a 5 PERSONAGENS do MESMO TEMA (politica BR / geopolitica), NUNCA b-roll de cidade (416 Fux saiu so com cidades). Ordem: ligados (REL) + tema."""
    base = _GEO if (pessoa_ in _GEO and pessoa_ not in _POL_BR) else _POL_BR
    ordem = [x for x in REL.get(pessoa_, []) + base if x != pessoa_]; vistos = []; out = []
    for x in ordem:
        if x in vistos: continue
        vistos.append(x)
        if len(glob.glob(f'banco_novo/{x}/*.mp4')) >= 3: out.append(x)
        if len(out) >= n: break
    return out
_ELE_USO = {}; _FB_USO = [0]
def _pega_elenco(pessoa_, k):
    """k takes de fontes novas rodando entre os personagens do elenco (round robin); respeita 24 h, NO_VIDEO, fonte usada e hash visual."""
    el = _elenco(pessoa_); out = []
    if not el: return out
    guard = 0
    while len(out) < k and guard < 400:
        guard += 1; _p = el[len(out) % len(el)] if guard < 2 else el[guard % len(el)]
        cand = [g for g in sorted(glob.glob(f'banco_novo/{_p}/*.mp4')) if '_zi' not in g and g not in NO_VIDEO and os.path.basename(g) not in U24 and os.path.basename(g) not in _QUEB and fonte(g) not in FUSADA and not any(_vh.parecido(g, h) for h in VIS)]
        if not cand: continue
        g = cand[(_ELE_USO.get(_p, 0) * 7) % len(cand)]; _ELE_USO[_p] = _ELE_USO.get(_p, 0) + 1
        out.append(g); FUSADA.add(fonte(g)); NO_VIDEO.add(g); VIS.append(g); print(f'ELENCO DE REFORCO ({pessoa_}): {_p}/{os.path.basename(g)}', flush=True)
    return out
def pega(chave, itens, n, maxnivel=3):
    itens = sorted(itens); N = len(itens)
    if not N: return []
    rk = f'{nome}|{chave}'; c0 = ST['run'].get(rk, ST['cur'].get(chave, 0)); s = passo(N)
    j0 = LOC.get(chave, 0); out = []; j = j0   # corrige: 2a chamada da mesma chave no MESMO video continuava do mesmo ponto (take repetido no proprio video)
    seq = [itens[((c0 + j0 + i) * s) % N] for i in range(N)]
    for nivel in range(maxnivel + 1):   # 0 estrito | 1 aceita repetir FONTE | 2 aceita take de outro video do lote (ALERTA) | 3 aceita repetir no proprio video (banco minusculo)
        if nivel == 3 and chave[:2] in ('v:', 's:', 'h:', 'o:', 'a:'):   # (usuario 14/11, 350 Ira: 'videos repetidos') banco curto: ANTES de repetir cena, usa b-roll de reserva (cidades/congresso/multidao)
            if os.environ.get('ELENCO', '1') == '1' and chave[:2] in ('v:', 's:', 'h:', 'o:'):   # (usuario 21/11) antes de b-roll de cidade: 3-5 personagens do tema
                _need = n - len(out)
                if _need > 0: out += _pega_elenco(pessoa, _need)
            for g in [x for x in FALLBACK if x not in NO_VIDEO and os.path.basename(x) not in U24 and os.path.basename(x) not in _QUEB]:
                if len(out) >= n or _FB_USO[0] >= int(os.environ.get('FALLBACK_MAX', '2')): break   # (usuario 21/11) NUNCA exceder b-roll: rateio
                _FB_USO[0] += 1
                out.append(g); NO_VIDEO.add(g); print(f'TROCA banco curto ({chave}): {os.path.basename(g)} no lugar de cena repetida', flush=True)
        for i, f in enumerate(seq):
            if len(out) >= n: break
            if f in out or (nivel < 3 and f in NO_VIDEO) or (nivel < 3 and os.path.basename(f) in U24) or (nivel < 2 and os.path.basename(f) in LOTE_USADOS) or (nivel < 2 and fonte(f) in FUSADA and not chave.startswith('b:')) or (nivel < 1 and fonte(f) in U24F): continue
            if nivel < 3 and not chave.startswith('b:') and any(_vh.parecido(f, g) for g in VIS): continue   # (usuario 14/11, 352: 'lula repetido') mesma CENA (hash visual) que outro take deste video = fora
            if nivel >= 1 and chave.startswith('v:') and fonte(f) in FUSADA:   # (usuario 15/11) ULTIMA OPCAO antes de repetir fonte: take de personagem LIGADO ao que falta (REL), de fonte nova
                _r = None
                for _p in REL.get(chave[2:], []):
                    _r = next((g for g in sorted(glob.glob(f'banco_novo/{_p}/*.mp4')) if '_zi' not in g and g not in NO_VIDEO and os.path.basename(g) not in U24 and os.path.basename(g) not in _QUEB and fonte(g) not in FUSADA and not any(_vh.parecido(g, h) for h in VIS)), None)
                    if _r: break
                if _r:
                    print(f'PERSONAGEM LIGADO ({chave}): {os.path.basename(_r)} no lugar de fonte repetida', flush=True)
                    out.append(_r); FUSADA.add(fonte(_r)); NO_VIDEO.add(_r); VIS.append(_r); continue
            if nivel >= 1 and not chave.startswith('b:') and fonte(f) in FUSADA:   # (usuario 15/11) em vez de errar calado: AVISA o Code (baixar mais fontes / estudar o banco)
                _msg = f'FALTA_BANCO {nome} {chave}: fonte repetida ({fonte(f)}); banco da pessoa tem so {N} itens / {len({fonte(x) for x in itens})} fontes. Baixar fontes novas (ig_busca.py) ou trocar o antagonista.'
                print(_msg, flush=True)
                try: open('extrair/_demanda_atacado.txt', 'a', encoding='utf-8').write(_msg + '\n')
                except Exception: pass
                if os.environ.get('BANCO_ESTRITO') == '1': sys.exit(3)   # BANCO_ESTRITO=1: para a montagem; o Code abastece e roda de novo
            out.append(f); FUSADA.add(fonte(f)); NO_VIDEO.add(f); j = max(j, j0 + i + 1)
            if not chave.startswith('b:'): VIS.append(f)
            if nivel >= 3 and os.path.basename(f) in U24: print(f'FALHA_24H: banco esgotado, repetiu {os.path.basename(f)} ({chave})', flush=True)
            if nivel >= 2: print(f'ALERTA repeticao nivel {nivel} ({chave}): {os.path.basename(f)}', flush=True)
        if len(out) >= n: break
    while maxnivel >= 3 and len(out) < n: out.append(seq[len(out) % N])
    LOC[chave] = j; ST['run'][rk] = c0; ST['cur'][chave] = c0 + j; return out
def salva():
    if os.environ.get('NOREG') != '1': json.dump(ST, open(SF, 'w', encoding='utf-8'))

# ---------- bancos do personagem ----------
BN = 'banco_novo'
vids = [f for f in glob.glob(f'{BN}/{pessoa}/*.mp4') if '_zi' not in f and '_descartados' not in f]
_RU = [l.split('#')[0].strip() for l in open(f'{BN}/_takes_ruins.txt', encoding='utf-8')] if os.path.exists(f'{BN}/_takes_ruins.txt') else []; _RU = tuple(x for x in _RU if x)   # (Opus 14/11) lista negra: legenda queimada etc.
if _RU: vids = [f for f in vids if not os.path.basename(f).startswith(_RU)]
_QUEB = set(l.split('#')[0].strip() for l in open('extrair/takes_quebrados.txt', encoding='utf-8')) if os.path.exists('extrair/takes_quebrados.txt') else set()   # (14/11 noite) takes ruins (crash ffmpeg, chroma, P&B - folha_erros grava); lista FORA do banco_novo (sagrado)
vids = [f for f in vids if os.path.basename(f) not in _QUEB]
if os.environ.get('TEXTO_LIMPO') == '1':   # (usuario 14/11 tarde: 'legenda de terceiros NAO e erro') filtro de texto queimado so com TEXTO_LIMPO=1
    _TQ = json.load(open('extrair/_trabalho/texto_queimado.json', encoding='utf-8')); _lim = [f for f in vids if not _TQ.get(f.replace(chr(92), '/'))]
    if len(_lim) >= 18: print(f'texto queimado: {len(vids) - len(_lim)} takes de {pessoa} fora', flush=True); vids = _lim
    else: print(f'ALERTA texto queimado: so {len(_lim)} takes limpos de {pessoa} (rode texto_queimado.py {pessoa} / baixe mais)', flush=True)
FOGUETE = os.environ.get('FOGUETINHO') == '1'   # (usuario 14/11 noite) FOGUETINHO: takes SEMPRE NOVOS (baixados do Instagram, PORVID=1) -> so take NUNCA usado em video nenhum e 1 take por VIDEO-FONTE
if FOGUETE:
    _ja = set()
    for _lf in glob.glob('extrair/_trabalho/real*_log.txt'):
        if os.path.basename(_lf) != f'{nome}_log.txt': _ja |= set(re.findall(r'[\w\-.]+?\.mp4', open(_lf, encoding='utf-8', errors='ignore').read()))
    _nv = [f for f in vids if os.path.basename(f) not in _ja]; _fn = {}
    for f in sorted(_nv, key=os.path.getmtime, reverse=True): _fn.setdefault(fonte(f), f)   # 1 por fonte (o mais novo)
    print(f'FOGUETINHO: {len(_fn)} takes ineditos de fontes diferentes (de {len(vids)}); minimo p/ o video: 18', flush=True)
    if len(_fn) < 18: sys.exit(f'FOGUETINHO SEM MATERIAL: so {len(_fn)} takes ineditos de {pessoa}. Baixe do Instagram (PORVID=1 python ferramentas\\baixa_ig.py {pessoa} --arquivo urls.txt) e rode de novo.')
    vids = list(_fn.values())
fotos = [f for f in glob.glob(f'{BN}/_fotos/{pessoa}/_raw/*.jpg') if os.path.getsize(f) > 5000 and os.path.basename(f) not in _QUEB]
def _foto_ok(f):   # (Opus 14/11) foto corrompida (real255: png com assinatura invalida travou o ffmpeg 30 min) fica fora
    try:
        from PIL import Image
        with Image.open(f) as im: im.load(); return getattr(im, 'n_frames', 1) == 1
    except Exception: return False
fotos = [f for f in fotos if _foto_ok(f)]
try:   # (Opus 14/11) FOTO tambem passa pelo rosto: 246 teve caricatura e carta/documento como foto do Moraes (sem rosto = fora)
    if os.environ.get('ROSTO', '1') != '0':
        from rosto_id import score as _rsc0, LIM as _RL0
        _fo = [f for f in fotos if (lambda s: s is None or s >= _RL0)(_rsc0(pessoa, f))]
        print(f'filtro rosto fotos {pessoa}: {len(fotos) - len(_fo)} fora', flush=True); fotos = _fo
except Exception as _e: print('filtro rosto fotos falhou:', _e, flush=True)
try:   # (Opus 14/11) IDENTIDADE POR ROSTO NO SCRIPT: pasta trump tinha jornalistas/apresentadores (real238/242). SFace vs fotos da pessoa; cache extrair\_rosto_cache.json
    if os.environ.get('ROSTO', '1') != '0':
        from rosto_id import score as _rsc, LIM as _RL
        _ok = [f for f in vids if (lambda s: s is None or s >= _RL)(_rsc(pessoa, f))]
        print(f'filtro rosto {pessoa}: {len(vids) - len(_ok)} takes fora (outra pessoa/sem rosto)', flush=True)
        if len(_ok) < 6 and len(vids) - len(_ok) > len(vids) // 2: sys.exit(f'PASTA {pessoa} SUJA: so {len(_ok)} takes batem com o rosto (ex.: pasta marcal = jornalistas). Alimentar/limpar a pasta antes')
        if len(_ok) >= 6: vids = _ok
except Exception as _e: print('filtro rosto falhou:', _e, flush=True)
print(f'banco {pessoa}: {len(vids)} takes, {len(fotos)} fotos', flush=True)
if len(vids) < 6: sys.exit(f'BANCO POUCO: {pessoa} tem {len(vids)} takes (precisa de ~15+); alimentar a pasta')
NVV = NV + (0 if fotos else NF); V = pega('v:' + pessoa, vids, NVV)
if len(V) < NVV: V = (V * NVV)[:NVV]
UPQ = float(os.environ.get('UP_PCT', '0.25'))   # (usuario 15/11) 20-30% dos takes do video vem dos clipes EDITADOS A MAO pelo usuario (clipes_originais -> importa_originais.py -> banco_novo/<pessoa>/up_*). UP_PCT=0 desliga.
_ups = [f for f in vids if ('_up-' in os.path.basename(f))]
if _ups and UPQ > 0:
    _ja_up = sum(('_up-' in os.path.basename(f)) for f in V); _need = max(0, -(-int(UPQ * len(V) * 100) // 100) - _ja_up)
    _add = pega('u:' + pessoa, _ups, _need, maxnivel=1) if _need else []
    _pos = [i for i in range(len(V) - 1, 1, -1) if not ('_up-' in os.path.basename(V[i]))]
    print(f'UP debug: ups={len(_ups)} need={_need} add={len(_add)} pos={len(_pos)}', flush=True)
    for i_, f_ in zip(_pos, _add): V[i_] = f_
    print(f'UP (clipes do usuario): {sum('_up-' in os.path.basename(f) for f in V)}/{len(V)} takes (meta {int(UPQ*100)}%)', flush=True)
elif UPQ > 0: print(f'ALERTA UP: {pessoa} sem takes up_ (rode ferramentas/importa_originais.py {pessoa}); sem a cota de clipes do usuario', flush=True)
INTRO = os.environ.get('INTRO', '1') == '1'   # (usuario 14/11 tarde) INTRODUCAO PADRAO: cutout gigante atravessando -> split com efeito -> animacao top -> cenas (ferramentas\intro_padrao.py). INTRO=0 volta aos hooks antigos.
HOOK = 'intro' if INTRO else (os.environ.get('HOOK') or ('cutout' if int(re.sub(r'\D', '', nome) or 0) % 2 == 0 else 'split'))   # (usuario 13/11) hooks INTERCALADOS: par = cutout grande; impar = tela dividida (video em cima + video embaixo)
HV = pega('h:' + pessoa, vids, 2) if HOOK == 'split' else []
print('HOOK:', HOOK, flush=True)
F = pega('f:' + pessoa, fotos, NF, maxnivel=1) if fotos else []   # (Opus 14/11) foto NUNCA repete (lote nem video): esgotou = slot vira take de video
if not F: print('AVISO: sem fotos de ' + pessoa + ' -> slots de foto viram take', flush=True)

# ---------- layout dos 32 slots: especiais espalhados com intercalacao proporcional ----------
tipos = sorted([(('A', i), (i + .5) / NA) for i in range(NA)] + [(('B', i), (i + .5) / NB) for i in range(NB)] + [(('F', i), (i + .5) / NF) for i in range(NF)], key=lambda x: x[1])
esp = {}; m = len(tipos)
for k, (tp, _) in enumerate(tipos): esp[2 + round(k * (NS - 3 - 1) / (m - 1))] = tp   # indices 2..NS-2 (hook = so personagem; fim = personagem)
slots = [esp.get(k, ('V', 0)) for k in range(NS)]
_fx = [k for k, s_ in enumerate(slots) if s_[0] == 'F' and s_[1] >= len(F)] if fotos else []
for k in _fx: slots[k] = ('V', 0)
if _fx: V += pega('v:' + pessoa, vids, len(_fx)); print(f'fotos esgotadas: {len(_fx)} slots de foto viram take de video', flush=True)
print('layout:', ''.join(s[0] for s in slots), flush=True)
# ---------- ACESSORIOS (usuario 13/11: "o script nao pode ser regido"): personagens citados no audio entram em slots de VIDEO perto da fala; o principal fica com >= 10 dos 15; hook sempre principal ----------
def _n(t): return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(c) != 'Mn')
from ranking_banco import NOMES
_txt = ''; _pos = []   # (offset do caractere, tempo)
for w in words: _pos.append((len(_txt), w['s'])); _txt += _n(re.sub(r'[^\w]', '', w['w'])) + ' '
def _tempo(off):
    t = 0.0
    for o, tm in _pos:
        if o <= off: t = tm
    return t
mencoes = []   # (tempo, pasta)
for pst, rx in NOMES.items():
    if pst == pessoa: continue
    if len([f for f in glob.glob(f'{BN}/{pst}/*.mp4') if '_zi' not in f]) < 3: continue
    for mt in re.finditer(rx, _txt): mencoes.append((_tempo(mt.start()), pst))
mencoes.sort(); SEC = {}; usados_sec = {}
vslots = [k for k, s in enumerate(slots) if s[0] == 'V' and k >= 2]
for tm, pst in mencoes:
    if len(SEC) >= NV - 10: break
    cand = [k for k in vslots if k not in SEC and k * d - 0.4 <= tm <= (k + 1) * d + 0.6]
    if not cand: continue
    k = min(cand, key=lambda x: abs((x + .5) * d - tm)); tk = [f for f in glob.glob(f'{BN}/{pst}/*.mp4') if '_zi' not in f and os.path.basename(f) not in _QUEB and f not in SEC.values()]
    try:   # (14/11 noite, 340: citou Flavio/Bolsonaro e entrou locutor da CBN, ancora da CNN, foto do Vorcaro) take de PESSOA CITADA tem que ter o ROSTO dela (sem rosto/outro rosto = fora)
        from rosto_id import score as _rsm, LIM as _RLm
        tk = [f for f in tk if (lambda s: s is not None and s >= _RLm)(_rsm(pst, f))]
    except Exception as _e: print('filtro rosto citado falhou:', _e, flush=True)
    if not tk: continue   # (14/11 noite) sem take novo dessa pessoa: nao repete
    SEC[k] = pega('a:' + pst, tk, 1)[0]
# (usuario 14/11 noite) ANTAGONISTA: dos slots de VIDEO (fotos NAO entram), 70% personagem principal / 30% o INIMIGO dele (aparece mesmo sem ser citado), BEM DISTRIBUIDO na timeline. ANTAG=<pasta> forca; ANTAG=0 desliga.
ANT = {'lula': 'bolsonaro', 'bolsonaro': 'lula', 'flavio': 'lula', 'moro': 'lula', 'nikolas': 'lula', 'tarcisio': 'lula', 'michele': 'lula', 'eduardo': 'lula', 'moraes': 'bolsonaro',
       'trump': 'lula', 'pezeshkian': 'trump', 'khamenei': 'trump', 'putin': 'zelensky', 'zelensky': 'putin', 'maduro': 'trump', 'delcy': 'trump', 'xi': 'trump', 'janja': 'michele',
       'alckmin': 'bolsonaro', 'dilma': 'bolsonaro', 'gilmar': 'bolsonaro', 'davi': 'bolsonaro', 'tebet': 'bolsonaro', 'marina': 'bolsonaro', 'haddad': 'bolsonaro', 'janones': 'nikolas', 'deltan': 'lula'}
ANTAG = os.environ.get('ANTAG') or ANT.get(pessoa, '')
if ANTAG and ANTAG != '0' and ANTAG != pessoa and glob.glob(f'{BN}/{ANTAG}/*.mp4'):
    os.environ.setdefault('CAPA_PESSOA2', ANTAG)   # capa: embaixo = antagonista
    alvo_a = int(0.30 * NV + 0.5); ja_a = [k for k, v in SEC.items() if f'/{ANTAG}/' in v.replace(chr(92), '/')]
    livres_a = [k for k in vslots if k not in SEC and k * d >= 7.5]   # depois da intro
    falta = max(0, alvo_a - len(ja_a))
    if falta and livres_a:
        passo_a = len(livres_a) / falta; esc = sorted({livres_a[min(len(livres_a) - 1, int(passo_a * (i + 0.5)))] for i in range(falta)})   # espalhado por igual na timeline
        tka = [f for f in glob.glob(f'{BN}/{ANTAG}/*.mp4') if '_zi' not in f and os.path.basename(f) not in _QUEB and f not in SEC.values()]
        try:   # (14/11 noite, 311: pasta davi com senhor e mulher aleatorios) antagonista passa pelo ROSTO: rosto de OUTRA pessoa = fora (sem rosto passa: contexto)
            from rosto_id import score as _rsa, LIM as _RLa
            _oka = [f for f in tka if (lambda s: s is None or s >= _RLa)(_rsa(ANTAG, f))]; print(f'filtro rosto antagonista {ANTAG}: {len(tka) - len(_oka)} fora', flush=True)
            if _oka: tka = _oka
        except Exception as _e: print('filtro rosto antagonista falhou:', _e, flush=True)
        if not tka: esc = []
        if len(esc) > len(tka): esc = [esc[int(i * len(esc) / len(tka))] for i in range(len(tka))]   # (14/11 noite, 351) antagonista com poucos takes: nunca repetir take
        # (usuario 15/11) cota UP: de preferencia o ANTAGONISTA vem dos clipes editados a mao (up_*), ate UP_ANT (padrao 100% dos slots, se houver)
        _upa = [f for f in tka if ('_up-' in os.path.basename(f))]; _nu = min(len(esc), len(_upa)) if float(os.environ.get('UP_PCT', '0.25')) > 0 else 0
        _fa = pega('a:' + ANTAG + ':up', _upa, _nu, maxnivel=1) if _nu else []
        _resto = [f for f in tka if f not in _fa]; _fb = pega('a:' + ANTAG, _resto, len(esc) - len(_fa)) if len(esc) > len(_fa) else []
        for k, f in zip(esc, _fa + _fb): SEC[k] = f
        print(f'UP antagonista {ANTAG}: {len(_fa)}/{len(esc)} slots de clipes do usuario', flush=True)
    print(f'ANTAGONISTA {ANTAG}: {sum(1 for v in SEC.values() if "/" + ANTAG + "/" in v.replace(chr(92), "/"))} slots de {NV} de VIDEO de personagem (alvo 30% so dos videos; fotos fora)', flush=True)
print('acessorios:', {k: os.path.basename(v) for k, v in SEC.items()} or 'nenhum', flush=True)
VIDX = {}; _c = 0
for k, s_ in enumerate(slots):
    if (s_[0] == 'V' or (s_[0] == 'F' and not F)) and k not in SEC: VIDX[k] = _c; _c += 1


# ---------- INSERCOES SPLIT (usuario 13/11: 3-4 ao longo da timeline, cima/baixo; o script informa o TEMPO de cada uma) ----------
NI = 2 if os.environ.get('CURTO') == '1' else 4; INS = {}
_cand = [k for k in vslots if k not in SEC and 3 <= k <= NS - 3]
for i in range(NI):
    if not _cand: break
    alvo = (i + 0.5) * NS / NI; k = min(_cand, key=lambda x: abs(x - alvo)); _cand = [x for x in _cand if abs(x - k) >= 3]
    _usd = set(V) | {b for _, b in INS.values()} | set(SEC.values())   # (14/11 noite, 351) split nunca repete take ja usado no video
    INS[k] = (V[VIDX[k]], pega('s:' + pessoa, [f for f in vids if f not in _usd] or vids, 1)[0])
# ---------- BOLINHA (usuario 14/11, 'bolinha do Cleitinho'): take do personagem num CIRCULO com aro, recortado no ROSTO, sobre outro take (PiP bem enquadrado). 1a logo apos o hook (introducao) + 1 perto do fim ----------
BOL = {}; _ocup = set(INS) | set(SEC)
BOLA = os.environ.get('BOLA', '1' if int(re.sub(r'\D', '', nome) or 0) % 3 == 1 else '0') == '1'   # (usuario 14/11) facecam so DE VEZ EM QUANDO: 1 video a cada 3 (BOLA=1 forca, BOLA=0 desliga); 1 bolinha por video
for alvo_ in ((round(NS * 0.55),) if BOLA else ()):
    c_ = [k for k in vslots if k not in _ocup and all(abs(k - o) >= 2 for o in INS) and abs(k - alvo_) <= 3]
    if c_:
        k = min(c_, key=lambda x: abs(x - alvo_)); BOL[k] = (pega('o:' + pessoa, vids, 1)[0], 'tr' if len(BOL) % 2 == 0 else 'tl'); _ocup.add(k)
print('BOLINHAS (tempo s):', {f'{k * d:.1f}-{(k + 1) * d:.1f}': os.path.basename(v[0]) for k, v in sorted(BOL.items())}, flush=True)
def rosto_quadrado(f):   # YuNet num quadro do meio -> (lado, x, y) do quadrado centrado no rosto; falha = topo centralizado
    try:
        import cv2; cap = cv2.VideoCapture(f); n = int(cap.get(7)); cap.set(1, max(0, n // 3)); ok, im = cap.read(); cap.release()
        h, w = im.shape[:2]; lado = min(w, h); det = cv2.FaceDetectorYN.create('ferramentas/ia/yunet.onnx', '', (w, h), 0.6, 0.3, 5); _, fs = det.detect(im)
        if fs is not None and len(fs):
            x0, y0, fw, fh = max(fs, key=lambda r: r[2] * r[3])[:4]; cs = int(min(lado, max(fw, fh) * 2.6)); cx = int(min(max(x0 + fw / 2 - cs / 2, 0), w - cs)); cy = int(min(max(y0 + fh / 2 - cs / 2, 0), h - cs)); return cs, cx, cy
        return lado, (w - lado) // 2, 0
    except Exception: return 0, 0, 0
RING = os.path.join(W, 'aro.png')
import cv2 as _cv; _a = np.zeros((448, 448, 4), np.uint8); _cv.circle(_a, (224, 224), 220, (255, 255, 255, 255), 7, _cv.LINE_AA); _cv.imwrite(RING, _a)
print('INSERCOES SPLIT (tempo s):', {f'{k * d:.1f}-{(k + 1) * d:.1f}': os.path.basename(v[0]) + '+' + os.path.basename(v[1]) for k, v in sorted(INS.items())}, flush=True)

# ---------- B-roll por tema do audio ----------
voc = json.load(open(f'{BN}/_vocab_broll.json', encoding='utf-8')); temas = {}
_MIL = {'porto_estreito', 'porta_avioes', 'caca', 'anfibio', 'destroier_fragata', 'submarino', 'helicoptero', 'bombardeiro', 'lancador_missil', 'tropas', 'base_militar', 'artilharia', 'radar', 'nuclear', 'armas'}
_ESTRANG = {'trump', 'rubio', 'vance', 'putin', 'xi', 'macron', 'bukele', 'milei', 'delcy', 'netanyahu', 'pezeshkian', 'maduro', 'zelensky', 'obama', 'biden', 'kim'}
_TEMA_FORA = {'show', 'policia', 'relogio'}   # (14/11 noite, 311) policia = desenho de policial/sirene e carros aleatorios; relogio (315: 'horas' virou 5 b-rolls de despertador/engrenagem): fora ate curar   # (Opus 14/11) pasta show = gatos/hamster de desenho e anime (279 Obama): tema desligado ate curar a pasta
_QUEB = set(l.split('#')[0].strip() for l in open('extrair/takes_quebrados.txt', encoding='utf-8')) if os.path.exists('extrair/takes_quebrados.txt') else set()   # (14/11 noite) takes que crasham o ffmpeg; lista FORA do banco_novo (sagrado)
for t, v in voc.items():
    if t in _TEMA_FORA: continue
    tk =[f for f in glob.glob(f'{BN}/{t}/*.mp4') if '_zi' not in f and os.path.basename(f) not in _QUEB]
    if t in _MIL and pessoa not in _ESTRANG: continue   # (Opus 14/11) 245: 'base' (de apoiadores) virou guerra de drone e desenho animado num video do Flavio -> politico BR nunca recebe b-roll militar
    rx_ = v['rx'] if t != 'base_militar' else 'quarteis|quartel'   # 'base' em politica = eleitorado, nao base militar
    if tk: temas[t] = (re.compile(r'\b(?:' + rx_ + r')\b'), sorted(tk))
hits = []   # (tempo, tema)
for w in words:
    wn = norm(re.sub(r'[^\w]', '', w['w']))
    for t, (rx, _) in temas.items():
        if rx.fullmatch(wn): hits.append((w['s'], t))
print('temas ouvidos:', sorted({t for _, t in hits}), flush=True)
usado_t = {}; B = {}
# reserva SEM multidao (242: comicio do PT num video do Trump) , SEM tribunal (256: juiza aleatoria) e SEM mansao (247: casa mal-assombrada para 'aliados')
_GEN = sorted(f for d_ in (('broll/cidades', 'broll/congresso') if pessoa in _ESTRANG else ('banco_novo/congresso', 'banco_novo/brasil', 'banco_novo/senado', 'banco_novo/bandeiras')) for f in glob.glob(f'{d_}/*.mp4') if '_zi' not in f and os.path.basename(f) not in _QUEB)
if _GEN: temas['generico'] = (None, _GEN)
def _livres(t): return [f for f in temas[t][1] if os.path.basename(f) not in LOTE_USADOS and os.path.basename(f) not in U24 and f not in NO_VIDEO] if t in temas else []
bslots = [k for k, s in enumerate(slots) if s[0] == 'B']
for k in bslots:
    t0, t1 = k * d, (k + 1) * d; viz = sorted(hits, key=lambda h: (0 if t0 - 0.5 <= h[0] <= t1 + 0.5 else 1, abs(h[0] - (t0 + t1) / 2)))
    viz = [h for h in viz if _livres(h[1])]   # (Opus 14/11) tema com o banco esgotado no lote (dinheiro/mercado/justica) -> nao escolhe; sem tema livre = reserva GENERICA
    viz = [h for h in viz if usado_t.get(h[1], 0) < 2] or viz
    tema = viz[0][1] if viz else ('generico' if _livres('generico') else rng.choice(sorted(temas)))
    if tema == 'generico' and pessoa not in _ESTRANG:   # (14/11 noite, 315: b-roll generico = congresso filipino, bandeira da Croacia, multidao P&B) politico BR: slot generico vira MAIS VARIACAO do personagem/antagonista
        _ja = set(V) | set(SEC.values()) | {b for _, b in INS.values()} | {v[1] for v in B.values()}
        _pool = [f for f in vids + ([f for f in glob.glob(f'{BN}/{ANTAG}/*.mp4') if '_zi' not in f and os.path.basename(f) not in _QUEB] if ANTAG and ANTAG != '0' else []) if f not in _ja and os.path.basename(f) not in U24]
        try:   # (340: variacao do antagonista trouxe locutor da CBN) take do antagonista passa pelo rosto (rosto de outra pessoa = fora)
            from rosto_id import score as _rsv, LIM as _RLv
            _pool = [f for f in _pool if f in vids or (lambda s: s is None or s >= _RLv)(_rsv(ANTAG, f))]
        except Exception: pass
        if _pool: B[k] = ('variacao', rng.choice(_pool)); usado_t['variacao'] = usado_t.get('variacao', 0) + 1; continue
    usado_t[tema] = usado_t.get(tema, 0) + 1; B[k] = (tema, pega('b:' + tema, temas[tema][1], 1)[0])
print('b-rolls:', [(k, B[k][0]) for k in bslots], flush=True)

# ---------- ANIMACOES: 1 render Remotion; cada slot 'A' recebe um ESTILO diferente + variante nunca usada ----------
PAIS = {'trump': 'eua', 'rubio': 'eua', 'vance': 'eua', 'putin': 'russia', 'xi': 'china', 'macron': 'franca', 'bukele': 'salvador', 'milei': 'argentina', 'delcy': 'venezuela', 'netanyahu': 'israel', 'pezeshkian': 'ira', 'khamenei': 'ira', 'zelensky': 'ucrania', 'maduro': 'venezuela'}
LUG = {'eua': ('EUA', -98, 39, 2.6, ['United States of America'], 'us'), 'russia': ('RÚSSIA', 95, 62, 2.1, ['Russia'], 'ru'), 'china': ('CHINA', 104, 35, 2.8, ['China'], 'cn'),
       'franca': ('FRANÇA', 2.5, 46.5, 5.5, ['France'], 'fr'), 'salvador': ('EL SALVADOR', -88.9, 13.7, 9, ['El Salvador'], 'sv'), 'argentina': ('ARGENTINA', -64, -35, 3.2, ['Argentina'], 'ar'),
       'venezuela': ('VENEZUELA', -66, 7, 5, ['Venezuela'], 've'), 'israel': ('ISRAEL', 35, 31.5, 8, ['Israel'], 'il'), 'brasil': ('BRASIL', -52, -12, 3, ['Brazil'], 'br'), 'ira': ('IRÃ', 53, 32, 4, ['Iran'], 'ir'), 'ucrania': ('UCRÂNIA', 31, 49, 5, ['Ukraine'], 'ua')}
rot, lo, la, z0, dest, flag = LUG[PAIS.get(pessoa, 'brasil')]
FL = os.path.join('animacoes', 'public', 'flags'); os.makedirs(FL, exist_ok=True)
if not os.path.exists(f'{FL}/{flag}.png'):
    try: urllib.request.urlretrieve(f'https://flagcdn.com/w320/{flag}.png', f'{FL}/{flag}.png')
    except Exception as e: print('sem bandeira', flag, e); flag = ''
CENAS = ['globo3d', 'radar', 'satelite', 'jornal', 'relevo', 'silhueta', 'bandeirafull', 'manchete', 'alerta', 'misseis', 'holofote', 'sismo', 'neon', 'cortina',
         'plenario', 'tabuleiro', 'balanca', 'lupa', 'pulso', 'tinta', 'carimbo', 'domino', 'cabo', 'teia']   # (15/11) +10 cenas de tipo novo
for _arq, _pre in (('CenasGeradas.tsx', 'g'), ('CenasGeradas2.tsx', 'h')):   # (15/11) g_ = 1000 (lote 1); h_ = +1500 (30 objetos novos x 5 movimentos x 10 cenarios)
  try:
    _cg = open(os.path.join('animacoes', 'src', _arq), encoding='utf-8').read()
    _objs = re.findall(r"(\w+): \['[^']*', '#", _cg.split('export const OBJETOS')[1].split('};')[0])
    _movs = re.findall(r"'(\w+)'", re.search(r'MOVIMENTOS = \[([^\]]*)\]', _cg).group(1)); _cens = re.findall(r"'(\w+)'", re.search(r'CENARIOS = \[([^\]]*)\]', _cg).group(1))
    CENAS += [f'{_pre}_{o}_{m}_{c}' for o in _objs for m in _movs for c in _cens]
  except Exception as _e: print('cenas geradas fora:', _arq, _e, flush=True)
if not flag: CENAS.remove('bandeirafull')
cur_e = ST['cur'].get('anim_estilos', 0); ordem = [c for c in CENAS if c != 'neon' and (c != 'misseis' or pessoa in _ESTRANG)];   # (14/11 noite, 351) neon = tela escura vazia; misseis (guerra) so p/ estrangeiro
random.Random(0).shuffle(ordem)   # ordem fixa embaralhada + cursor global: o proximo video continua de onde parou
est = []; _j = cur_e; _objv = set()   # (15/11) nunca 2 cenas do MESMO objeto/tipo no video (g_martelo_zoom e g_martelo_queda = mesmo objeto)
while len(est) < NA and _j < cur_e + len(ordem):
    _c = ordem[_j % len(ordem)]; _ob = _c.split('_')[1] if _c[:2] in ('g_', 'h_') else _c; _j += 1
    if _ob not in _objv: est.append(_c); _objv.add(_ob)
if len(est) < NA: est = (est + CENAS)[:NA]
NA_PULO = _j - cur_e
ST['cur']['anim_estilos'] = cur_e + NA_PULO if os.environ.get('NOREG') != '1' else cur_e
VF = 'extrair/animacao_variantes_usadas.txt'; vu = set(int(x) for x in open(VF).read().split()) if os.path.exists(VF) else set()
aslots = [k for k, s in enumerate(slots) if s[0] == 'A']; par = [dict(t=0.15, t0=0.15, lon=lo, lat=la, z=z0 * 0.8, rotulo='', destaque=dest, flag='', forma=dest, estilo='radar', hist=[], v=1)]
for i, k in enumerate(aslots):
    v = rng.randrange(17280)
    while v in vu: v = (v + 2749) % 17280
    vu.add(v); par.append(dict(t=round(k * d, 2), t0=round(k * d, 2), lon=lo + 2.5 * (i % 2 * 2 - 1), lat=la + 1.5, z=z0 * (1.0 + 0.05 * (i % 3)), rotulo=rot, destaque=dest, flag=flag, forma=dest, estilo=est[i], hist=[], v=v))
fim_a = round(min(D, aslots[-1] * d + d + 3.0), 2) if aslots else 3
if os.environ.get('NOREG') != '1': open(VF, 'a').write(' '.join(str(p['v']) for p in par) + ' ')
pj = os.path.abspath(os.path.join(W, 'props.json')); mp = os.path.abspath(os.path.join(W, 'mapa.mp4'))
json.dump({'duracaoS': fim_a, 'paradas': par, 'globo': False}, open(pj, 'w', encoding='utf-8'))
NODE = os.path.join(os.environ.get('ProgramFiles', 'C:' + os.sep + 'Program Files'), 'nodejs', 'node.exe'); env = {**os.environ, 'PATH': r'C:\Program Files\nodejs' + os.pathsep + os.environ['PATH']}
print('animacoes:', est, flush=True)
if BOLA and 'bandeirafull' in est:   # (usuario) bolinha integrada a animacao de BANDEIRA: troca a bolinha avulsa por uma sobre o slot da bandeira
    _kf = aslots[est.index('bandeirafull')]; _o = BOL[min(BOL)][0] if BOL else pega('o:' + pessoa, vids, 1)[0]; BOL.clear(); BOL[_kf] = (_o, 'tr'); print('BOLINHA sobre a bandeira, slot', _kf, f'{_kf * d:.1f}s', flush=True)
r = subprocess.run([NODE, os.path.join('node_modules', '@remotion', 'cli', 'remotion-cli.js'), 'render', 'src/index.ts', 'MapaViagem', mp, f'--props={pj}', '--concurrency=' + os.environ.get('REMOTION_CONC', '8'), '--log=error'], cwd='animacoes', env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
if r.returncode or not os.path.exists(mp): sys.exit('ERRO remotion: ' + (r.stdout + r.stderr)[-600:])

# ---------- render dos slots ----------
SRC = {}
def efx(k, need, foto=False):   # (usuario 14/11: 'senti falta de diversidade de efeitos'; 'fotos sem animacao') efeito DIFERENTE por slot, ciclo embaralhado (nunca o mesmo seguido). Sem flash/P&B/espelho/tremor.
    n_ = f'{need:.2f}'
    E_ = {'zin': f"scale=w='1080*(1+{0.22 if foto else 0.10}*t/{n_})':h=-2:eval=frame,crop=1080:1920",
          'zout': f"scale=w='1080*(1+{0.22 if foto else 0.10}*(1-t/{n_}))':h=-2:eval=frame,crop=1080:1920",
          'punch': f"scale=w='1080*(1+0.14*max(0\\,1-t/0.3))':h=-2:eval=frame,crop=1080:1920",
          'panlr': f"scale=1296:-2,crop=1080:1920:x='(iw-1080)*t/{n_}':y=(ih-1920)/2",
          'panrl': f"scale=1296:-2,crop=1080:1920:x='(iw-1080)*(1-t/{n_})':y=(ih-1920)/2",
          'tilt': f"rotate='0.045*(1-t/{n_})':fillcolor=black@0,scale=1188:-2,crop=1080:1920",
          'nada': 'null',
          # (usuario 14/11 noite) FOTO NUNCA PARADA: so efeitos que se mexem do 1o ao ultimo quadro (punch saiu: parava apos 0,3 s)
          'zinlr': f"scale=w='1188*(1+0.18*t/{n_})':h=-2:eval=frame,crop=1080:1920:x='(iw-1080)*t/{n_}':y='(ih-1920)/2'",
          'zoutrl': f"scale=w='1188*(1+0.18*(1-t/{n_}))':h=-2:eval=frame,crop=1080:1920:x='(iw-1080)*(1-t/{n_})':y='(ih-1920)/2'",
          'subida': f"scale=1188:-2,crop=1080:1920:x=(iw-1080)/2:y='(ih-1920)*(1-t/{n_})'",
          'giro': f"rotate='-0.05+0.10*t/{n_}':fillcolor=black@0,scale=w='1250*(1+0.08*t/{n_})':h=-2:eval=frame,crop=1080:1920"}
    ks = (['zin', 'zinlr', 'zout', 'panlr', 'subida', 'zoutrl', 'tilt', 'panrl', 'giro'] if foto else ['nada', 'zin', 'punch', 'zout', 'panlr', 'tilt', 'nada', 'panrl'])
    return E_[ks[(k * 5 + seed) % len(ks)]]
def render(k):
    tp = slots[k][0]; o = os.path.join(W, f'{k:04d}.mp4'); need = d + (TD if k < NS - 1 else 0); fr = round(need * FPS)
    if tp == 'F' and F:
        jpg = F[slots[k][1]]; SRC[k] = os.path.basename(jpg)
        fcf = (f"[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5[bg];[b]scale=1080:-2:force_original_aspect_ratio=decrease[fg];"
               f"[bg][fg]overlay=(W-w)/2:(H-h)/2,{efx(k, need, True)},unsharp=5:5:0.8:5:5:0.0,fps={FPS},format=yuv420p[o]")
        try: ff('-loop', '1', '-t', f'{need + 0.2:.2f}', '-i', jpg, '-filter_complex', fcf, '-map', '[o]', '-frames:v', str(fr), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', o); return o
        except subprocess.CalledProcessError:   # (15/11) ffmpeg quebra (0xC0000005) com unsharp+zoom em algumas fotos (trump/_raw/d2fa3137df2.jpg; 127 e 325 caiam): refaz sem o unsharp
            ff('-loop', '1', '-t', f'{need + 0.2:.2f}', '-i', jpg, '-filter_complex', fcf.replace(',unsharp=5:5:0.8:5:5:0.0', ''), '-map', '[o]', '-frames:v', str(fr), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', o); return o
    if tp == 'A' and k not in BOL:
        SRC[k] = 'animacao_' + est[aslots.index(k)]
        ff('-ss', f'{k * d:.2f}', '-i', mp, '-vf', f'scale=1080:1920,fps={FPS},format=yuv420p', '-frames:v', str(fr), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', o); return o
    if HOOK == 'split' and k in (0, 1):   # topo = take do personagem; baixo = outro take do personagem (1080x960 cada)
        top = V[0]; bot = HV[k]; top = V[0] if k == 0 else V[1]; SRC[k] = os.path.basename(top) + '+' + os.path.basename(bot)
        fcs = (f"[0:v]{crop_rosto(top, 1080, 960)}[t];[1:v]{crop_rosto(bot, 1080, 960)}[b];"
               f"[t][b]vstack,drawbox=x=0:y=952:w=1080:h=16:color=black@0.9:t=fill,unsharp=5:5:0.8:5:5:0.0,fps={FPS},format=yuv420p[o]")
        ff('-stream_loop', '1', '-i', top, '-stream_loop', '1', '-i', bot, '-filter_complex', fcs, '-map', '[o]', '-frames:v', str(fr), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', o); return o
    if k in BOL:
        ball, pos_ = BOL[k]; bg_ = mp if tp == 'A' else V[VIDX[k]]; SRC[k] = os.path.basename(bg_) + '+' + os.path.basename(ball) + ' [BOLINHA]'; cs, cx, cy = rosto_quadrado(ball)
        crop_ = f'crop={cs}:{cs}:{cx}:{cy},' if cs else 'crop=min(iw\\,ih):min(iw\\,ih),'; ox = 1080 - 448 - 36 if pos_ == 'tr' else 36
        fcb = (f"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,unsharp=5:5:0.8:5:5:0.0[bg];[1:v]{crop_}scale=448:448,format=yuva420p,"
               f"geq=lum='p(X,Y)':cb='p(X,Y)':cr='p(X,Y)':a='if(lte(hypot(X-224,Y-224),222),255,0)'[bl];[bg][bl]overlay={ox}:260[m];[m][2:v]overlay={ox}:260,fps={FPS},format=yuv420p[o]")
        ff(*(['-ss', f'{k * d:.2f}', '-i', mp] if tp == 'A' else ['-stream_loop', '1', '-i', bg_]), '-stream_loop', '1', '-i', ball, '-loop', '1', '-i', RING, '-filter_complex', fcb, '-map', '[o]', '-frames:v', str(fr), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', o); return o
    if k in INS:
        top, bot = INS[k]; SRC[k] = os.path.basename(top) + '+' + os.path.basename(bot) + ' [INSERCAO SPLIT]'
        fcs = (f"[0:v]{crop_rosto(top, 1080, 960)}[t];[1:v]{crop_rosto(bot, 1080, 960)}[b];"
               f"[t][b]vstack,drawbox=x=0:y=952:w=1080:h=16:color=black@0.9:t=fill,unsharp=5:5:0.8:5:5:0.0,fps={FPS},format=yuv420p[o]")
        ff('-stream_loop', '1', '-i', top, '-stream_loop', '1', '-i', bot, '-filter_complex', fcs, '-map', '[o]', '-frames:v', str(fr), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', o); return o
    src = B[k][1] if tp == 'B' else (SEC[k] if k in SEC else V[VIDX[k]])
    SRC[k] = os.path.basename(src); Dk = dur(src); vf = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920'
    if Dk and need > Dk - 0.05: vf = f'setpts=PTS*{min(need / Dk, 1.25) + 0.01:.3f},' + vf
    if k == 0 and HOOK == 'cutout': vf += f",scale=w='1080*(1+0.16*t/{need:.2f})':h=-2:eval=frame,crop=1080:1920"   # (usuario 13/11) INTRODUCAO: aproximacao suave (nao o zoom 2 do CapCut)
    else: vf += ',' + efx(k, need)
    try: ff('-stream_loop', '1', '-i', src, '-vf', vf + f',unsharp=5:5:0.8:5:5:0.0,fps={FPS},format=yuv420p', '-frames:v', str(fr), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', o)
    except subprocess.CalledProcessError:   # (14/11 noite) ffmpeg 9.0.2 crasha (0xC0000005) com unsharp apos zoom h=-2 (real351): unsharp ANTES do zoom
        ff('-stream_loop', '1', '-i', src, '-vf', 'unsharp=5:5:0.8:5:5:0.0,' + vf + f',fps={FPS},format=yuv420p', '-frames:v', str(fr), '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', o)
    return o
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(int(os.environ.get('WORKERS') or __import__('hardware').workers(__import__('hardware').ram()[1]))) as ex: jobs = list(ex.map(render, range(NS)))
print('slots renderizados', flush=True)

# (17/11 Frente) WORKERS automatico pela RAM livre (hardware.py); WORKERS=n manda
# ---------- xfade (transicoes variadas, nunca a mesma seguida) ----------
SAFE = ['slideleft', 'slideright', 'wipeleft', 'wiperight', 'smoothleft', 'smoothright', 'slideup', 'slidedown', 'circleopen', 'circleclose', 'vertopen', 'horzopen', 'diagtl', 'diagbr', 'diagtr', 'diagbl', 'radial', 'zoomin', 'squeezev', 'squeezeh', 'wipeup', 'wipedown',
        'smoothup', 'smoothdown', 'coverleft', 'coverright', 'coverup', 'coverdown', 'revealleft', 'revealright', 'revealup', 'revealdown', 'hlslice', 'hrslice', 'vuslice', 'vdslice', 'hlwind', 'hrwind', 'vuwind', 'vdwind', 'vertclose', 'horzclose']   # (usuario 14/11 noite) TODAS AS TRANSICOES DIFERENTES: 42 tipos > ~31 cortes por video => nenhuma repete no video   # (14/11) pixelize e dissolve fora (quadro pixelado / sobreposicao embaralhada no 352); quebra fora das animacoes (tela preta no 352): quadro pixelado parecia defeito (349)   # (usuario 13/11: transicao DIFERENTE por take) ciclo embaralhado: so repete depois de usar todas
tn = []; _cic = []
for _ in range(NS - 1):
    if not _cic:
        _cic = SAFE[:]; rng.shuffle(_cic)
        if tn and _cic[-1] == tn[-1]: _cic.reverse()
    tn.append(_cic.pop())
def xchain(files, lens, tds, names, out):
    if len(files) == 1: shutil.copy(files[0], out); return
    for tent in range(2):
        nm = names if tent == 0 else ['fade'] * len(names)
        inp = []; fc = []
        for f in files: inp += ['-i', f]
        cur = '0:v'; T = lens[0]
        for i in range(1, len(files)):
            off = T - tds[i - 1]; fc.append(f"[{cur}][{i}:v]xfade=transition={nm[i - 1]}:duration={tds[i - 1]:.3f}:offset={off:.3f}[x{i}]"); cur = f'x{i}'; T = off + lens[i]
        r_ = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '4', *inp, '-filter_complex', ';'.join(fc), '-map', f'[{cur}]', '-c:v', 'libx264', '-crf', '16', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-r', str(FPS), out], capture_output=True, text=True)
        if r_.returncode == 0: return
    raise SystemExit('XFADE ERRO: ' + r_.stderr[-400:])
lens = [d + (TD if k < NS - 1 else 0) for k in range(NS)]; BL = 8; blocos = []; blens = []; btd = []; bnm = []
for i0 in range(0, NS, BL):
    js = jobs[i0:i0 + BL]; ob = os.path.join(W, f'blk{i0 // BL:02d}.mp4')
    xchain(js, lens[i0:i0 + BL], [TD] * (len(js) - 1), tn[i0:i0 + len(js) - 1], ob); blocos.append(ob); blens.append(sum(lens[i0:i0 + len(js)]) - TD * (len(js) - 1))
    if i0 + BL < NS: btd.append(TD); bnm.append(tn[i0 + len(js) - 1])
base = os.path.join(W, 'base.mp4'); xchain(blocos, blens, btd, bnm, base)
print('xfade ok', flush=True)
if INTRO:
    open(os.path.join(W, 'vis.txt'), 'w', encoding='utf-8').write(chr(10).join(VIS)); _vh.salva()
    _bi = os.path.join(W, 'base_intro.mp4'); _r = subprocess.run([sys.executable, '-W', 'ignore', 'ferramentas/intro_padrao.py', base, pessoa, _bi, str(seed), nome], capture_output=True, text=True, encoding='utf-8', errors='replace', env={**os.environ, 'INTRO_VIS': os.path.join(W, 'vis.txt')})
    print((_r.stdout or '').strip()[-300:] or ('ALERTA_INTRO: ' + (_r.stderr or '')[-300:]), flush=True)
    if _r.returncode == 0 and os.path.exists(_bi): shutil.copy(base, os.path.join(W, 'base_sem_intro.mp4')); os.replace(_bi, base)
if os.environ.get('CUTX', '1') == '1':   # (usuario 14/11 noite) CUTOUT GIGANTE atravessando +2-3 vezes ao longo da timeline (ferramentas\cutout_extra.py); CUTX=0 desliga
    _ti = re.search(r'TINTRO=([\d.]+)', (_r.stdout if INTRO and '_r' in dir() else '') or ''); _cx = os.path.join(W, 'base_cutx.mp4')
    _rc = subprocess.run([sys.executable, '-W', 'ignore', 'ferramentas/cutout_extra.py', base, pessoa, _cx, nome, _ti.group(1) if _ti else '3.0', os.environ.get('CUTX_N', '3')], capture_output=True, text=True, encoding='utf-8', errors='replace', env={**os.environ, 'ANTAG': ANTAG or '', 'CUTX_EXCL': ','.join(re.findall(r'cutout (\S+\.jpg)', (_r.stdout if INTRO and '_r' in dir() else '') or ''))})
    print((_rc.stdout or '').strip()[-300:] or ('ALERTA_CUTX: ' + (_rc.stderr or '')[-300:]), flush=True)
    if _rc.returncode == 0 and os.path.exists(_cx): os.replace(_cx, base)

# ---------- legenda 1 palavra + setinha ----------
def tt(t): return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
fim = D
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
       "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
       "Style: P,Arial Black,92,&H0000E6FF,&H0000E6FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,9,2,5,20,20,0,1", "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
for k, w in enumerate(words):
    e = words[k + 1]['s'] if k + 1 < len(words) and words[k + 1]['s'] - w['s'] < 0.8 else w['e'] + 0.12
    tx = re.sub(r'[,.;:"]', '', w['w']).upper().replace('{', '')
    if tx: ass.append(f"Dialogue: 2,{tt(w['s'])},{tt(e)},P,,0,0,0,,{{\\an5\\pos(540,1200)\\fscx82\\fscy82\\t(0,70,\\fscx100\\fscy100)}}{tx}")
ass.insert(8, "Style: T,Arial Black,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,1,0,0,0,100,100,0,0,3,18,0,5,60,60,0,1")   # tarja informativa (caixa escura)
TARJAS = []
for fr_ in (() if os.environ.get('TARJAS') != '1' else (0.30, 0.62)):   # (usuario 15/11: 'legendas negras do script nao; so a legenda do audio') TARJAS desligadas; TARJAS=1 religa. (antes 13/11) tarja centralizada esporadica com trecho NARRADO
    i0 = min(range(len(words)), key=lambda q: abs(words[q]['s'] - fr_ * D)); tr = words[i0:i0 + 6]
    if len(tr) < 3: continue
    tx_ = ' '.join(re.sub(r'[{}\\]', '', w['w']) for w in tr).upper(); pt = tx_.split(' '); tx_ = ' '.join(pt[:3]) + '\\N' + ' '.join(pt[3:])
    t0_, t1_ = tr[0]['s'], min(tr[-1]['e'] + 0.3, tr[0]['s'] + 3.0); TARJAS.append((round(t0_, 1), tx_))
    ass.append(f"Dialogue: 4,{tt(t0_)},{tt(t1_)},T,,0,0,0,,{{\\an5\\pos(540,620)\\fad(120,120)}}{tx_}")
print('TARJAS (s):', TARJAS, flush=True)
ini_s = max(0, fim - 10); seta = 'm 0 28 l 70 28 l 70 0 l 120 50 l 70 100 l 70 72 l 0 72'
puls = ''.join(f'\\t({q * 500},{q * 500 + 250},\\fscx270\\fscy270)\\t({q * 500 + 250},{q * 500 + 500},\\fscx220\\fscy220)' for q in range(21))
# (usuario 14/11 tarde) SETINHA so no CURTINHO; LONGO sem seta (overlay igual em todo video pode pegar HASH VISUAL no TikTok). SETA=1/0 forca.
if os.environ.get("SETA", "1") == "1":   # (usuario 16/11: setinha estatica nao serve de nada) SETA MOVEL: da ESTOCADAS na direcao que aponta (vai 0,18 s, volta 0,32 s)
    # (usuario 18/11) SETINHA ANIMADA E VARIADA no modelo de producao: COR (8) e MOVIMENTO (estocada/pulso/quique) sorteados pelo nome do video (SETA_COR / SETA_MOV forcam)
    _h = sum(map(ord, str(nome))); CORES = ['00E6FF', '3C14DC', '00FF00', 'FF8C00', 'FF00FF', '00A5FF', 'FFFF00', '8B5CF6']   # BGR (ASS)
    _cor = os.environ.get('SETA_COR') or CORES[_h % len(CORES)]; _mov = os.environ.get('SETA_MOV') or ['estocada', 'pulso', 'quique'][(_h // 8) % 3]
    print('SETINHA:', _cor, _mov, flush=True)
    _st = rf"\p1\1c&H{_cor}&\3c&H000000&\bord6\shad0"
    _q = ini_s
    while _q < fim - 0.05:
        _a, _b = min(_q + 0.18, fim), min(_q + 0.5, fim)
        if _mov == 'pulso':
            _b = min(_q + 0.5, fim); ass.append(rf"Dialogue: 3,{tt(_q)},{tt(_b)},P,,0,0,0,,{{\an4\pos(660,1000){_st}\fscx220\fscy220\t(0,250,\fscx290\fscy290)\t(250,500,\fscx220\fscy220)}}{seta}{{\p0}}")
        elif _mov == 'quique':
            _b = min(_q + 0.5, fim); ass.append(rf"Dialogue: 3,{tt(_q)},{tt(_b)},P,,0,0,0,,{{\an4\move(660,1010,660,950,0,250){_st}\fscx230\fscy230}}{seta}{{\p0}}")
        else:
            ass.append(rf"Dialogue: 3,{tt(_q)},{tt(_a)},P,,0,0,0,,{{\an4\move(640,1000,730,1000){_st}\fscx230\fscy230}}{seta}{{\p0}}")
            if _b > _a: ass.append(rf"Dialogue: 3,{tt(_a)},{tt(_b)},P,,0,0,0,,{{\an4\move(730,1000,640,1000){_st}\fscx230\fscy230}}{seta}{{\p0}}")
        _q = _b
open(os.path.join(W, 'l.ass'), 'w', encoding='utf-8-sig').write('\n'.join(ass) + '\n')

# ---------- sons (whoosh em ~45% dos cortes, nunca o mesmo seguido) ----------
SR = PL.SR; r2 = np.random.default_rng(seed); tot = int((fim + 1) * SR); sf = np.zeros(tot); sons = [PL.whoosh_sobe, PL.whoosh_desce, PL.swish, PL.tique]; us = None
for k in range(1, NS):
    if rng.random() < 0.45:
        f_ = rng.choice([x for x in sons if x is not us]); us = f_; y = np.asarray(f_(r2), dtype=float); a0 = int(k * d * SR); y = y[:max(0, tot - a0)]; sf[a0:a0 + len(y)] += y * 0.28
wf = os.path.join(W, 's.wav')
with wave.open(wf, 'wb') as wv: wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((np.clip(sf, -1, 1) * 32767).astype(np.int16).tobytes())

# ---------- final ----------
os.makedirs('extrair/postar', exist_ok=True); saida = os.path.abspath(f'extrair/postar/v3_{nome}.mp4')
FIGF = 'banco_novo/_figurinhas_gigantes/moraes_chuta_musk_intro_2s.mp4'; FIGT = None   # FIGURINHA GIGANTE 'trem': desliza de ponta a ponta (a cada 3 videos; FIG=1 forca, FIG=0 desliga)
_nn = int(re.sub(r'\D', '', nome) or 0)
if os.path.exists(FIGF) and os.environ.get('FIG', '0') == '1' and D > 12:
    _oc = set(INS) | set(BOL); _kf2 = min([k for k in range(6, NS - 4) if not ({k - 1, k, k + 1} & _oc)] or [round(NS * 0.45)], key=lambda k: abs(k - NS * 0.45)); FIGT = round(_kf2 * d, 2); fb = os.path.abspath(os.path.join(W, 'fig.mp4'))
    ff('-i', FIGF, '-vf', f'crop=720:640:0:640,scale=1080:960,fps={FPS},format=yuv420p', '-an', '-c:v', 'libx264', '-crf', '18', '-preset', 'ultrafast', fb)
    print('FIGURINHA GIGANTE em', FIGT, 's (2 s)', flush=True)
# (usuario 15/11) ACABAMENTO LEVE: vinheta fraca + grain sutil + leve exposicao/contraste (aplicado ANTES da legenda; sem fade, sem flash). ACAB=0 desliga; ACAB=forte dobra.
_AC = os.environ.get('ACAB', '1')
ACAB = '' if _AC == '0' else ('vignette=angle=PI/6:mode=backward,noise=alls=8:allf=t+u,eq=contrast=1.05:saturation=1.05,' if _AC == 'forte' else 'vignette=angle=PI/9:mode=backward,noise=alls=4:allf=t+u,eq=contrast=1.02:saturation=1.03:brightness=0.005,')
fc = f"[0:v]{ACAB}ass=l.ass,format=yuv420p[vv];[1:a][2:a]amix=inputs=2:duration=first:normalize=0[aa]"
_ex = []
if FIGT is not None:
    fc = f"[0:v]{ACAB}ass=l.ass,format=yuv420p[v0];[3:v]setpts=PTS-STARTPTS+{FIGT}/TB[fg];[v0][fg]overlay=x='W-(W+w)*(t-{FIGT})/2.0':y=(H-h)/2:enable='between(t,{FIGT},{FIGT + 2.0})',format=yuv420p[vv];[1:a][2:a]amix=inputs=2:duration=first:normalize=0[aa]"; _ex = ['-i', fb]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '4', '-i', os.path.abspath(base), '-i', AUD, '-i', os.path.abspath(wf), *_ex, '-filter_complex', fc, '-map', '[vv]', '-map', '[aa]', '-t', f'{fim:.2f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', saida], check=True, cwd=W)
if HOOK == 'cutout':   # cutout GRANDE do personagem nos 3 s iniciais (ferramentas\hook_gigante.py); falhou = fica sem (avisa)
    _md = os.path.join('extrair', '_trabalho', 'mapas_' + nome); os.makedirs(_md, exist_ok=True); shutil.copy(os.path.join(W, 'l.ass'), os.path.join(_md, 'l.ass'))
    _tmp = saida[:-4] + '_hk.mp4'; _r = subprocess.run([sys.executable, 'ferramentas/hook_gigante.py', nome, pessoa, saida, _tmp, '3.0'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print((_r.stdout or '')[-300:], flush=True)
    if _r.returncode == 0 and os.path.exists(_tmp) and 'OK' in (_r.stdout or ''): os.replace(_tmp, saida)
    else: print('ALERTA_HOOK: cutout falhou ->', (_r.stdout + _r.stderr)[-300:], flush=True)
salva(); _vh.salva()
open(f'extrair/_trabalho/{nome}_log.txt', 'w', encoding='utf-8').write(json.dumps({'nome': nome, 'pessoa': pessoa, 'dur': D, 'layout': ''.join(s[0] for s in slots), 'hook': HOOK, 'bolinhas': {f'{k * d:.1f}': os.path.basename(v[0]) for k, v in sorted(BOL.items())}, 'insercoes_split': {f'{k * d:.1f}': os.path.basename(v[0]) + '+' + os.path.basename(v[1]) for k, v in sorted(INS.items())}, 'tarjas': TARJAS, 'figurinha_s': FIGT, 'estilos': est, 'transicoes': tn, 'brolls': {k: B[k][0] for k in bslots}}, ensure_ascii=False) + '\n' + '\n'.join(f"{k * d:.2f}-{(k + 1) * d:.2f} {pessoa if slots[k][0] in ('V', 'F') else ('anim' if slots[k][0] == 'A' else B[k][0])} {SRC.get(k, '')}" for k in range(NS)))
print('PRONTO', saida, f'{dur(saida):.1f}s', flush=True)
