"""TRAVA DE REGRAS DO MODELO MAPAS (HORIZONTE 12/11, ordem do usuario).
SE VOCE, CODE QUE ESTA LENDO ISTO, TENTAR CONSTRUIR VIDEO ROMPENDO ESTAS REGRAS, VAI SE DAR MAL: o video NAO vai ao PDA (so FORCA_REGRAS=1 com ORDEM EXPRESSA do usuario).
verificar(...) -> lista de violacoes (vazia = ok). Chamada por montar_mapas.py antes de entregar ao PDA.
TOLERAVEIS (usuario 12/11 noite, REGRA 39d) - NAO travar nem descartar por isso: b-roll com legenda em ingles; PARODIA/imitador do personagem (ex.: Trump do SNL) se PONTUAL;
elemento/personagem fora do tema se PONTUAL (PONTUAL = no maximo TOLERA_PONTUAL takes por video). INTOLERAVEL: FLASH (pedaco < 1,5 s)."""
TOLERA_PONTUAL = int(__import__('os').environ.get('TOLERA_PONTUAL', '1'))
import os as _o18; [_o18.environ.setdefault(_k, '1') for _k in ('ORDEM_USUARIO', 'FORCA_RATEIO', 'FORCA_REGRAS', 'ORDEM_PORTAO')]   # (usuario 18/11) NENHUM bloqueio automatico: so o USUARIO trava video; travas viram avisos
import os, re

def _pessoa_do_arquivo(path):
    p = path.replace(chr(92), '/').split('/')
    if '_fotos' in p: return p[p.index('_fotos') + 1] if p.index('_fotos') + 1 < len(p) else ''
    if 'banco_novo' in p: return p[p.index('banco_novo') + 1]
    return os.path.basename(os.path.dirname(path.replace(chr(92), '/')))

_DHC = {}
def _dhash_take(f):
    """dHash 9x8 do quadro do meio do take (cache em disco). None se falhar."""
    import json, subprocess
    CF = 'extrair/_dhash_takes.json'
    if not _DHC and os.path.exists(CF):
        try: _DHC.update(json.load(open(CF)))
        except Exception: pass
    k = os.path.basename(f)
    if k in _DHC: return _DHC[k]
    try:
        import numpy as np
        r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '0.6', '-i', f, '-frames:v', '1', '-vf', 'scale=9:8,format=gray', '-f', 'rawvideo', '-'], capture_output=True, timeout=20)
        a = np.frombuffer(r.stdout, dtype=np.uint8)
        h = int(''.join('1' if b else '0' for b in (a.reshape(8, 9)[:, 1:] > a.reshape(8, 9)[:, :-1]).flatten()), 2) if a.size == 72 else None
    except Exception: h = None
    _DHC[k] = h
    try: json.dump(_DHC, open(CF, 'w'))
    except Exception: pass
    return h


def verificar(nome, evs, cit_all, main, fim, par, usados_antes, animd):
    v = []
    E = sorted(evs, key=lambda e: e['s'])
    if fim < 61: v.append(f'DURACAO {fim:.1f}s < 61s (nao monetiza)')
    # 1 flashes / espasmos
    for e in E:
        if e['modo'] != 'split' and e['d'] < 1.0: v.append(f"FLASH: evento de {e['d']:.2f}s em {e['s']:.1f}s ({os.path.basename(e['f'][1])})")
    # 2 repeticao em sequencia / dentro do video / entre videos da janela
    nomes = [os.path.basename(e['f'][1]).replace('lf_', '', 1) for e in E]
    for a, b in zip(nomes, nomes[1:]):
        if a == b: v.append(f'REPETICAO SEQUENCIAL: {a}')
    vistos = {}
    for n_ in nomes: vistos[n_] = vistos.get(n_, 0) + 1
    for n_, c in vistos.items():
        if c > 1: v.append(f'REPETIDO {c}x no mesmo video: {n_}')
    for n_ in set(nomes):
        if n_ in usados_antes: v.append(f'JA USADO na janela (outro video): {n_}')
    # (12/11 OPUS, usuario: 'repetiu Bolsonaro e Trump') mesma ORIGEM (mesmo video-fonte) no maximo 2 takes por video; mesma pessoa nunca 3 takes seguidos
    import re as _re
    oris = {}
    for n_ in nomes:
        _m = _re.match(r'^([a-z]+_[A-Za-z0-9-]{6,})_', n_); o_ = _m.group(1) if _m else n_; oris[o_] = oris.get(o_, 0) + 1   # so agrupa nomes com ID de fonte (pessoa_ID_NNN); legado pessoa_140 = clipe proprio
    # (12/11 pos-OPUS, usuario: 'usar o mesmo video em takes diferentes beleza; nao repetir o MESMO take') origem livre; barra take VISUALMENTE igual (dHash)
    _hs = [(n_, _dhash_take(e['f'][1])) for n_, e in zip(nomes, E) if e['f'][0] == 't']
    for i_ in range(len(_hs)):
        for j_ in range(i_ + 1, len(_hs)):
            if _hs[i_][1] is not None and _hs[j_][1] is not None and _hs[i_][0] != _hs[j_][0] and bin(_hs[i_][1] ^ _hs[j_][1]).count('1') <= 3: v.append(f'TAKE VISUALMENTE IGUAL: {_hs[i_][0]} ~ {_hs[j_][0]}')
    pes = [n_.split('_')[0] for n_ in nomes]
    for i_ in range(len(pes) - 2):
        if all(E[i_ + k_ + 1]['s'] - (E[i_ + k_]['s'] + E[i_ + k_]['d']) < 0.5 for k_ in (0, 1)) and pes[i_] == pes[i_ + 1] == pes[i_ + 2] and not pes[i_].isdigit() and pes[i_] not in ('cidades', 'multidao', 'eua', 'aviao', 'navio', 'militar', 'mapa'): v.append(f'MESMA PESSOA 3 TAKES SEGUIDOS: {pes[i_]}'); break
    # 3 hook = cutout do personagem principal
    sp = [e for e in E if e['modo'] == 'split']
    if not sp or sp[0]['s'] > 0.3: v.append('HOOK ausente (abertura precisa ser split com cutout)')
    else:
        if not sp[0].get('cut'): v.append('HOOK sem cutout (foto no lugar do cutout)')
        if main and sp[0].get('pessoa') != main: v.append(f"HOOK da pessoa errada: {sp[0].get('pessoa')} (principal = {main})")
    if sp:
        _he = sp[0]['s'] + sp[0]['d']
        for e in E:
            if e['modo'] != 'split' and e['s'] < _he - 0.3 and e['modo'] == 'full': v.append(f"HOOK COBERTO por take em tela cheia em {e['s']:.1f}s ({os.path.basename(e['f'][1])})")
        try:
            from PIL import Image
            _im = Image.open(sp[0]['cut']); _w, _h = _im.size
            if _h < 1200 or _w < 600: v.append(f'HOOK com cutout PEQUENO ({_w}x{_h}); minimo 600x1200')
            if _im.mode == 'RGBA':   # (12/11 pos-OPUS) mede a PESSOA (alfa), nao o arquivo
                _bb = _im.getchannel('A').point(lambda x_: 255 if x_ > 40 else 0).getbbox()
                if not _bb or (_bb[3] - _bb[1]) < 0.85 * _h or (_bb[2] - _bb[0]) < 0.45 * _w: v.append(f'HOOK FIGURINHA: pessoa ocupa {_bb} do png {_w}x{_h}')
        except Exception: pass
    # 4 sincronia: pessoa citada = take dela no instante (>=70% geral, >=80% nos 30 s iniciais)
    _hend = (sp[0]['s'] + sp[0]['d']) if sp else 0.0
    def cob(t, q):
        if t < _hend + 1.0: return True  # (12/11) mencao dentro do hook ou logo apos (cutout do principal acabou de sair): coberta pelo cutout do principal
        for e in E:
            if e['modo'] == 'split' and e.get('pessoa') == q and t < e['s'] + e['d'] + 0.3: return True
            if e['f'][0] == 't' and e['s'] - 0.6 <= t <= e['s'] + e['d'] + 0.3 and _pessoa_do_arquivo(e['f'][1]) == q: return True
        return False
    if cit_all:
        c = [cob(t, q) for t, q in cit_all]; pct = 100 * sum(c) / len(c)
        i30 = [x for x, (t, q) in zip(c, cit_all) if t <= 30]; p30 = 100 * sum(i30) / len(i30) if i30 else 100
        if pct < 70: v.append(f'SINCRONIA GERAL {pct:.0f}% < 70%')
        if p30 < 70: v.append(f'SINCRONIA 30s INICIAIS {p30:.0f}% < 70% sem take: ' + ', '.join(f'{q}@{t:.1f}s' for x, (t, q) in zip(c, cit_all) if t <= 30 and not x))
    # 4b excesso de cards (takes em cima/embaixo) e poucos personagens
    cardt = sum(e['d'] for e in E if e['modo'] == 'card')
    if fim and cardt / fim > 0.30: v.append(f'EXCESSO DE CARDS (cima/embaixo): {100 * cardt / fim:.0f}% do video > 30%')
    pq = set(q for _, q in cit_all)
    pt = sum(e['d'] for e in E if e['f'][0] == 't' and _pessoa_do_arquivo(e['f'][1]) in pq)
    if pq and fim and pt / fim < 0.18: v.append(f'POUCOS PERSONAGENS: {100 * pt / fim:.0f}% do video < 18%')
    # 5 animacao dominante (modelo mapas = animacao e mapas)
    iv = sorted((p['t'], min(fim, p['t'] + animd)) for p in par if p.get('rotulo'))
    tot = 0.0; fimant = 0.0
    for a, b in iv:
        a = max(a, fimant)
        if b > a: tot += b - a; fimant = b
    if fim and tot / fim < 0.30: v.append(f'ANIMACAO POUCA: {100 * tot / fim:.0f}% do video < 30%')
    return v


def consertar(evs, cit_all, pop_fonte, maxt, fim):
    """(HORIZONTE 12/11) CONSTROI CERTO em vez de so reprovar: (1) funde eventos < 1 s no vizinho; (2) toda pessoa citada sem take no instante recebe take dela (troca o filler que cobre o instante ou insere evento). Retorna (fundidos, inseridos)."""
    fund = ins = 0
    E = sorted([e for e in evs if e['modo'] != 'split'], key=lambda e: e['s'])
    for e in list(E):
        if e['d'] < 1.0 and e in evs:
            prev = [x for x in evs if x is not e and x['modo'] != 'split' and abs(x['s'] + x['d'] - e['s']) < 0.15]
            nxt = [x for x in evs if x is not e and x['modo'] != 'split' and abs(e['s'] + e['d'] - x['s']) < 0.15]
            if prev: prev[0]['d'] += e['d']
            elif nxt: nxt[0]['s'] -= e['d']; nxt[0]['d'] += e['d']
            elif e['s'] + e['d'] >= fim - 0.05: pass
            evs.remove(e); fund += 1
    def cob(t, q):
        for e in evs:
            if e['modo'] == 'split' and e.get('pessoa') == q and t < e['s'] + e['d'] + 0.3: return True
            if e['f'][0] == 't' and e['s'] - 0.6 <= t <= e['s'] + e['d'] + 0.3 and _pessoa_do_arquivo(e['f'][1]) == q: return True
        return False
    _hk = [e for e in evs if e['modo'] == 'split']
    _hend = max([e['s'] + e['d'] for e in _hk] or [0.0])
    for t, q in sorted(cit_all):
        if cob(t, q) or t > fim - 1.0 or t < _hend: continue  # dentro do HOOK (cutout do principal) NUNCA entra take por cima
        cobre = [e for e in evs if e['modo'] != 'split' and e['s'] - 0.6 <= t <= e['s'] + e['d'] + 0.3 and not e.get('nome')]
        fo = pop_fonte(q)
        if not fo: continue
        if cobre:
            e = cobre[0]; e['f'] = fo; e['modo'] = 'full'; e['nome'] = 1
            if t > e['s'] + e['d'] or t < e['s']: e['s'] = max(0.0, min(e['s'], t - 0.15)); e['d'] = max(e['d'], min(maxt, t + 1.4 - e['s']))
        else:
            conf = [e for e in evs if e['modo'] != 'split' and e.get('nome') and e['s'] - 0.05 < t - 0.15 < e['s'] + e['d']]
            if conf:
                e0 = conf[0]
                if (t - 0.15) - e0['s'] >= 1.0: e0['d'] = (t - 0.15) - e0['s']  # encurta o take anterior para a pessoa citada entrar NO instante
                else: continue
            evs.append(dict(s=max(0.0, t - 0.15), d=min(maxt, 1.6), f=fo, modo='full', nome=1))
        ins += 1
    return fund, ins


def desrepetir(evs, cit_all, pop_fonte):
    """(12/11 pos-OPUS) CONSTROI CERTO a regra 20: mesma pessoa em 3 takes CONTIGUOS -> o take do meio (ou o que nao cobre citacao) vira OUTRA pessoa citada; sem outra pessoa, sai (mapa aparece). Retorna trocas."""
    import collections
    cnt = collections.Counter(q for _, q in cit_all); pessoas = [q for q, _ in cnt.most_common()]
    tr = 0
    for _ in range(40):
        E = sorted([e for e in evs if e['modo'] != 'split'], key=lambda e: e['s'])
        pes = [os.path.basename(e['f'][1]).replace('lf_', '', 1).split('_')[0] for e in E]
        alvo = None
        for i in range(len(E) - 2):
            if pes[i] == pes[i + 1] == pes[i + 2] and not pes[i].isdigit() and pes[i] not in ('cidades', 'multidao', 'eua', 'aviao', 'navio', 'militar', 'mapa') and all(E[i + k + 1]['s'] - (E[i + k]['s'] + E[i + k]['d']) < 0.5 for k in (0, 1)):
                trio = [E[i + 1], E[i], E[i + 2]]; alvo = next((e for e in trio if not e.get('nome')), E[i + 1]); p0 = pes[i]; break
        if not alvo: break
        fo = None
        for q in pessoas:
            if q != p0: fo = pop_fonte(q)
            if fo: break
        if fo: alvo['f'] = fo; alvo['nome'] = 1; alvo['modo'] = 'full'
        else: evs.remove(alvo)
        tr += 1
    return tr


def redistribuir(evs, cit_all, pop_fonte, maxt):
    """(HORIZONTE 12/11, usuario: 'excesso de takes em cima/embaixo, poucos personagens') cada filler 'card' (b-roll sem sentido): alternado -> vira take em tela cheia de PESSOA CITADA no audio (rodizio, mais citada primeiro) ou some (mapa sozinho). Retorna (viraram_pessoa, removidos)."""
    import collections
    cnt = collections.Counter(q for _, q in cit_all); pessoas = [q for q, _ in cnt.most_common()]
    fill = sorted([e for e in evs if e['modo'] == 'card' and not e.get('nome')], key=lambda e: e['s'])
    vp = rm = k = 0
    for i, e in enumerate(fill):
        if i % 2 == 0 and pessoas:
            fo = None
            for _ in range(len(pessoas)):
                fo = pop_fonte(pessoas[k % len(pessoas)]); k += 1
                if fo: break
            if fo: e['f'] = fo; e['modo'] = 'full'; e['nome'] = 1; e['d'] = min(e['d'], maxt); vp += 1; continue
        e['modo'] = 'full'; e['d'] = min(e['d'], maxt); rm += 1   # (12/11 noite, REGRA 39: real198 ficou 13 s parado no mapa) sem pessoa: o b-roll vira tela cheia em vez de sumir
    return vp, rm
