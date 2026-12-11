"""Monta um vídeo a partir de roteiros/<roteiro>.txt, sorteando takes do banco/.
uso: python ferramentas/montar.py <roteiro> [seed|auto] [nome_saida] [ate=N]
Formato do roteiro (duração por tipo de slot: personagem 2s, foto 1s, b-roll 1s; a soma tem que dar 64s):
  tipo: politica                      (ou geopolitica; padrão: politica)
  inicio: lula
  personagens: lula=7, flavio=6, bolsonaro=5, moraes=4, mendonca=4   (mendonca = pasta andre; opcional: sem a linha, sai do tipo)
  fotos: 2
  broll: 10 (temas: cidades=5, congresso=1, tribunal=1, multidao=2, bandeiras=1)   (opcional: sem os pesos, vem do tipo)
  paises: russia, china               (geopolitica: bandeiras só desses países)
  forcar: lula_007@16, trump_003@40   (opcional: trecho exato de um clipe)
Padrão: 26 clipes, 2 fotos, 10 b-roll (2x26 + 2 + 10 = 64s). Regras (ver CLAUDE.md): >= 5 personagens do tipo (ou todos, se menos de 5),
nunca 2 takes seguidos do mesmo personagem, anti-repetição, molduras raras (0 a 2 por vídeo, metade dos vídeos sem)."""
import os, sys, re, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
import render as RD

ALIAS = {'mendonca': 'andre', 'andre_mendonca': 'andre'}
# tipos de vídeo. chars = personagens do tipo (só valem as pastas que existem em banco\); raros/ocasionais entram pouco.
TIPOS = {
    'politica': dict(chars=['lula', 'flavio', 'bolsonaro', 'moraes', 'andre'], raros=['trump'], pesos=[7, 6, 5, 4, 4],
                     broll={'cidades': 5, 'congresso': 1, 'tribunal': 1, 'multidao': 2, 'bandeiras': 1}, flag_tags=['brazil', 'brazilian', 'brasil']),
    'geopolitica': dict(chars=['trump', 'putin', 'xi', 'zelensky'], raros=['lula'], pesos=[4, 4, 4, 4],
                        broll={'cidades': 3, 'mapas': 5, 'bandeiras': 2}, flag_tags=None),
}
NEUTRO = {'cidades': 5, 'mapas': 3, 'multidao': 2}  # sem tipo/contexto: ~50% cidades, ~30% mapas, nenhuma bandeira sem contexto
GRUPOS = {'cidades': ['cidades'], 'mapas': ['mapas', 'map'], 'bandeiras': ['bandeiras', 'flag'], 'congresso': ['congresso', 'parliament'],
          'tribunal': ['tribunal', 'courthouse'], 'multidao': ['multidao']}
PAIS_TAGS = {'russia': ['russia', 'russian'], 'china': ['china', 'chinese'], 'ucrania': ['ukraine', 'ukrainian'], 'eua': ['usa', 'american', 'america'],
             'israel': ['israel', 'israeli'], 'ira': ['iran', 'iranian'], 'brasil': ['brazil', 'brazilian', 'brasil'], 'india': ['india', 'indian'],
             'venezuela': ['venezuela'], 'cuba': ['cuba'], 'turquia': ['turkey', 'turkish'], 'alemanha': ['germany', 'german'], 'franca': ['france', 'french']}


def distribui(total, pesos):
    """Reparte `total` proporcionalmente aos pesos (maiores restos), inteiros."""
    s = float(sum(pesos))
    q = [total * p / s for p in pesos]
    out = [int(x) for x in q]
    for i in sorted(range(len(q)), key=lambda i: -(q[i] - out[i]))[: total - sum(out)]:
        out[i] += 1
    return out


def le_roteiro(roteiro, R):
    path = roteiro if os.path.isfile(roteiro) else os.path.join(ROOT, 'roteiros', roteiro + '.txt')
    rot = open(path, encoding='utf-8').read()
    g = lambda pat: re.search(pat, rot)
    tipo = g(r'tipo:\s*(\w+)').group(1) if g(r'tipo:\s*(\w+)') else 'politica'
    if tipo not in TIPOS:
        raise ValueError(f'tipo desconhecido: {tipo} (use politica ou geopolitica)')
    cfg = TIPOS[tipo]
    nfotos = int(g(r'fotos:\s*(\d+)').group(1)) if g(r'fotos:\s*(\d+)') else 2
    nbroll = int(g(r'broll:\s*(\d+)').group(1)) if g(r'broll:\s*(\d+)') else 10
    existentes = set(RD.banco().keys())
    m = g(r'personagens:(.*)')
    if m:
        pers = [(ALIAS.get(a, a), int(b)) for a, b in re.findall(r'(\w+)=(\d+)', m.group(1))]
    else:  # padrão do tipo: mistura máxima entre os personagens do tipo que existem
        nclip = int((RD.TOTAL_S - nfotos - nbroll) // 2)
        chars = [c for c in cfg['chars'] if c in existentes]
        pers = list(zip(chars, distribui(nclip, cfg['pesos'][:len(chars)])))
        rar = [c for c in cfg['raros'] if c in existentes]
        if rar and R.random() < 0.25 and len(pers) > 1:  # raro: no máximo 1 take
            k = max(range(len(pers)), key=lambda i: pers[i][1])
            pers[k] = (pers[k][0], pers[k][1] - 1)
            pers.append((R.choice(rar), 1))
    ini = g(r'inicio:\s*(\w+)')
    ini_p = ALIAS.get(ini.group(1), ini.group(1)) if ini else pers[0][0]
    mt = re.search(r'temas:\s*([^)]*)', rot)
    if mt and '=' in mt.group(1):
        temas = {a: int(b) for a, b in re.findall(r'(\w+)\s*=\s*(\d+)', mt.group(1))}
    elif mt:
        nomes = [x.strip() for x in mt.group(1).split(',') if x.strip()]
        temas = {t: 0 for t in nomes}
        for k in range(nbroll):
            temas[nomes[k % len(nomes)]] += 1
    else:
        temas = dict(cfg['broll']) if g(r'tipo:\s*(\w+)') else dict(NEUTRO)  # sem tipo: b-roll neutro (50% cidades, 30% mapas, sem bandeira sem contexto)
        if sum(temas.values()) != nbroll:  # ajusta o total em cidades (b-roll neutro)
            temas['cidades'] = temas.get('cidades', 0) + nbroll - sum(temas.values())
    mp = g(r'paises:\s*(.*)')
    paises = [x.strip() for x in mp.group(1).split(',') if x.strip()] if mp else []
    flag_tags = [t for p_ in paises for t in PAIS_TAGS.get(p_, [p_])] if paises else cfg['flag_tags']
    if temas.get('bandeiras') and not flag_tags:  # bandeira sem contexto: não usa (troca por cidades)
        temas['cidades'] = temas.get('cidades', 0) + temas.pop('bandeiras')
    if tipo == 'politica' and temas.get('bandeiras', 0) > 1:  # bandeira do Brasil: no máximo 1 por vídeo
        temas['cidades'] = temas.get('cidades', 0) + temas['bandeiras'] - 1
        temas['bandeiras'] = 1
    forc = []
    mf = g(r'forcar:\s*(.*)')
    if mf:
        forc = [(a, float(b)) for a, b in re.findall(r'(\w+_\d+)@([\d.]+)', mf.group(1))]
    return dict(tipo=tipo, ini_p=ini_p, pers=pers, nfotos=nfotos, nbroll=nbroll, temas=temas, flag_tags=flag_tags, forc=forc)


def valida_mistura(cfg, existentes):
    """>= 5 personagens do tipo (ou todos, se há menos de 5) e nenhum com mais de metade dos takes (senão não dá para evitar 2 seguidos)."""
    pers = [(p, n) for p, n in cfg['pers'] if n > 0]
    tipo_chars = [c for c in TIPOS[cfg['tipo']]['chars'] if c in existentes]
    usados = {p for p, _ in pers}
    need = min(5, len(tipo_chars))
    if len(usados & set(tipo_chars)) < need:
        faltam = [c for c in TIPOS[cfg['tipo']]['chars'] if c not in existentes]
        raise RD.BancoInsuficiente(f'tipo {cfg["tipo"]}: o video usa {len(usados & set(tipo_chars))} personagens do tipo, preciso de {need}'
                                   + (f' (faltam pastas: {", ".join(faltam)})' if faltam else ''))
    n = sum(c for _, c in pers)
    if len(pers) > 1 and max(c for _, c in pers) > (n + 1) // 2:
        raise ValueError(f'mistura invalida: um personagem tem mais de metade dos {n} takes (nao da para evitar dois seguidos)')
    if len(pers) == 1:
        raise RD.BancoInsuficiente(f'tipo {cfg["tipo"]}: so ha 1 personagem disponivel; nao da para evitar takes seguidos do mesmo personagem'
                                   + (f' (faltam pastas: {", ".join(c for c in TIPOS[cfg["tipo"]]["chars"] if c not in existentes)})' if len(tipo_chars) < 5 else ''))


def ordena_chars(pers, ini_p, R):
    """Sequência de personagens sem dois iguais seguidos, começando por ini_p; guloso pelo que mais falta."""
    resta = {p: n for p, n in pers if n > 0}
    seq, ult = [], None
    total = sum(resta.values())
    for k in range(total):
        cand = [p for p in resta if resta[p] > 0 and p != ult]
        if k == 0 and ini_p in cand:
            cand = [ini_p]
        if not cand:
            raise ValueError('nao foi possivel evitar dois takes seguidos do mesmo personagem')
        m = max(resta[p] for p in cand)
        p = R.choice([x for x in cand if resta[x] == m])
        seq.append(p)
        resta[p] -= 1
        ult = p
    return seq


def intercala(chars, extras, R):
    """Coloca fotos/b-roll entre os takes de personagem sem agrupar mais de 2 seguidos e nunca no slot 1."""
    C, E = len(chars), len(extras)
    if E > 2 * C:
        raise RD.BancoInsuficiente(f'{E} fotos/b-roll para {C} takes de personagem: nao da para evitar mais de 2 seguidos')
    tam = [E // C] * C
    for k in R.sample(range(C), E % C):
        tam[k] += 1
    out, e = [], 0
    for k, c in enumerate(chars):
        out.append(c)
        out += extras[e:e + tam[k]]
        e += tam[k]
    return out


def coloca_overlays(slots, ordem, bco, R, uso, jan, usados_clip, dur_min=2.0):
    """Moldura branca (take de outro personagem sobreposto), só de vez em quando: 0 a 2 vezes por vídeo (metade dos vídeos sem nenhuma),
    nunca antes dos 12s, só em takes de personagem de ~2s, nunca em slots seguidos; canto e personagem do overlay variam a cada vez."""
    alvo = R.choices([0, 1, 2], [2, 1, 1])[0]
    if alvo == 0:
        return
    t, cand = 0.0, []
    for i, s in enumerate(slots):
        if s['tipo'] == 'banco' and t >= 12.0 and i > 0 and s['dur'] >= dur_min:
            cand.append(i)
        t += s['dur']
    R.shuffle(cand)
    esc = []
    for i in cand:
        if len(esc) >= alvo:
            break
        if all(abs(i - j) > 1 for j in esc):
            esc.append(i)
    esc.sort()
    cantos, ult_c, ult_p = ['tr', 'tl', 'br'], None, None
    for i in esc:
        c = R.choice([x for x in cantos if x != ult_c])
        base_p = os.path.basename(os.path.dirname(slots[i]['arq']))
        pp = R.choice([x for x in ordem if x != base_p and x != ult_p] or [x for x in ordem if x != base_p])
        tk = RD.escolhe_takes(bco[pp], 1, R, uso, jan, usados_clip, pp)[0]
        slots[i]['overlay'] = {'arq': tk['arq'], 'clipe': tk['clipe'], 'ini': tk['ini'], 'canto': c,
                               'inicio': round(R.uniform(0.3, 0.5), 2), 'dur': round(R.uniform(1.0, 1.5), 2)}
        ult_c, ult_p = c, pp


def planeja(R, cfg, reserva=None):
    """Planeja os slots. Retorna (slots, abertura, ordem, usados) — usados = itens a reservar no lote depois do render."""
    ini_p, pers, forc = cfg['ini_p'], cfg['pers'], cfg['forc']
    uso, jan = RD.historico()
    bco = RD.banco(reserva)
    valida_mistura(cfg, set(bco.keys()))
    usados_clip, usados_ini, usados_foto, usados_broll = set(), {}, set(), set()
    for c, ini in forc:
        usados_clip.add(c)
    # abertura: o take de cima (slot 1) e o de baixo são takes de GANCHO (banco/ganchos.csv; só os aprovados, ou 15% melhores)
    gan_top = RD.escolhe_gancho(bco[ini_p], ini_p, R, usados_clip, ini_p) if ini_p in bco else None
    if gan_top:
        usados_ini.setdefault(gan_top['clipe'], []).append(gan_top['ini'])
    fila = {}
    for p, n in pers:
        m = n - (1 if (p == ini_p and gan_top) else 0)
        fila[p] = RD.escolhe_takes(bco[p], m, R, uso, jan, usados_clip, p, usados_ini)
        if p == ini_p and gan_top:
            fila[p].insert(0, gan_top)
    for c, ini in forc:  # trecho forçado substitui um take do personagem
        p = c.split('_')[0]
        k = 1 if (p == ini_p and gan_top and len(fila[p]) > 1) else 0
        fila[p][k] = {'tipo': 'fonte', 'arq': os.path.join(ROOT, 'clipes_originais', p, c + '.mp4'), 'clipe': c, 'ini': ini}
    seqnomes = ordena_chars(pers, ini_p, R)  # nunca dois takes seguidos do mesmo personagem
    seq = [fila[p].pop(0) for p in seqnomes]
    ordem = [ini_p] + [p for p, _ in pers if p != ini_p]
    # abertura em tela dividida: topo = slot 1 (personagem do "inicio"), base = outro personagem do roteiro
    outro = next((p for p in ordem if p != ordem[0]), ordem[0])
    bot = RD.escolhe_gancho(bco[outro], outro, R, usados_clip, outro) or RD.escolhe_takes(bco[outro], 1, R, uso, jan, usados_clip, outro, usados_ini)[0]
    # fotos e b-roll
    fotos = RD.escolhe_fotos(cfg['nfotos'], R, uso, reserva, usados_foto)
    brolls = RD.escolhe_broll(cfg['temas'], cfg['nbroll'], R, uso, reserva, usados_broll, cfg['flag_tags'])
    extras = [('foto', f) for f in fotos] + [('broll', b) for b in brolls]
    R.shuffle(extras)
    usadas = {}
    ex_slots = []
    for tipo, x in extras:
        if tipo == 'foto':
            ex_slots.append({'tipo': 'foto', 'arq': x, 'clipe': os.path.basename(x), 'ini': 0})
        else:
            t, f = x
            ini = RD.janela_broll(f, 1.6, R, jan[os.path.basename(f)], usadas)
            ex_slots.append({'tipo': 'broll', 'arq': f, 'clipe': os.path.basename(f), 'ini': ini, 'tema': t})
    slots = intercala(seq, ex_slots, R)
    for s in slots:
        s['dur'] = RD.DUR[s['tipo']]
    coloca_overlays(slots, ordem, bco, R, uso, jan, usados_clip)
    abertura = {'top': {'clipe': slots[0]['clipe'], 'ini': slots[0]['ini']}, 'bottom': {'clipe': bot['clipe'], 'ini': bot['ini']}}
    usados = {'takes': {s['arq'] for s in slots if s['tipo'] == 'banco'} | {bot['arq']} | {s['overlay']['arq'] for s in slots if s.get('overlay')},
              'fotos': {s['arq'] for s in slots if s['tipo'] == 'foto'}, 'brolls': {s['arq'] for s in slots if s['tipo'] == 'broll'}}
    return slots, abertura, ordem, usados


def monta(roteiro, seed='auto', nome=None, ate=None, reserva=None):
    """Planeja e renderiza um vídeo. Se `reserva` (lote) for dado, nenhum take/foto/b-roll já reservado é usado e os novos são reservados."""
    os.chdir(ROOT)
    seed = int.from_bytes(os.urandom(4), 'big') if seed in (None, 'auto') else int(seed)
    stem = os.path.splitext(os.path.basename(roteiro))[0]
    nome = nome or stem
    R = random.Random(seed)
    cfg = le_roteiro(roteiro, R)
    soma = 2 * sum(n for _, n in cfg['pers']) + cfg['nfotos'] + cfg['nbroll']
    if ate is None and abs(soma - RD.TOTAL_S) > 0.01:
        raise ValueError(f'roteiro soma {soma:.0f}s (2s por personagem + 1s por foto + 1s por b-roll), esperado {RD.TOTAL_S:.0f}s')
    slots, abertura, ordem, usados = planeja(R, cfg, reserva)
    if ate:  # teste rápido: só os N primeiros slots
        slots = slots[:ate]
    cab = [f'roteiro={stem} tipo={cfg["tipo"]}', f'inicio={cfg["ini_p"]} personagens={cfg["pers"]}',
           f'composicao: {sum(n for _, n in cfg["pers"])} clipes, {cfg["nfotos"]} fotos, {cfg["nbroll"]} b-roll {cfg["temas"]} = {len(slots)} slots, {soma:.0f}s',
           f'forcados={cfg["forc"]}']
    tot = RD.render(slots, nome, seed, R, abertura=abertura, cabecalho=cab)
    if reserva is not None and not ate:
        reserva.takes |= usados['takes']
        reserva.fotos |= usados['fotos']
        reserva.brolls |= usados['brolls']
    return {'nome': nome, 'seed': seed, 'dur': tot, 'slots': len(slots)}


def main():
    ate = None
    for a in sys.argv[4:]:
        if a.startswith('ate='):
            ate = int(a[4:])
    r = monta(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'auto', sys.argv[3] if len(sys.argv) > 3 else None, ate)
    print('ok', r['nome'], 'seed', r['seed'], 'dur', round(r['dur'], 2), 'slots', r['slots'])


if __name__ == '__main__':
    main()
