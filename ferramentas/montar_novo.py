r"""Vídeo novo a partir de um ÁUDIO (extraído de um vídeo do Facebook ou de um modelo), montado NA ORDEM DA FALA com o banco gigante (banco\banco.csv),
b-roll do Pixabay e fotos_banco\. O áudio já traz o texto: só alinhamos personagens/b-roll/fotos à fala.
uso: python ferramentas\montar_novo.py <fb N | modelo N> <nome_saida> [seed]
 - Áudio: FB = modelos\fb_audio_NN.m4a (corte seco numa pausa de fala entre 62s e 70s, fade-out curto); modelo = áudio de modelos\modelo N.mp4 (até 70s).
 - Saída: extrair\postar\<nome>.mp4 (1080x1920, com áudio, legenda 3 palavras/linha, efeito de entrada). Log: extrair\<nome>_log.txt.
 - Nada se repete entre os vídeos do lote: extrair\usados_novo.txt guarda takes, b-roll e fotos já usados."""
import os, sys, re, csv, json, glob, random, subprocess, unicodedata
from collections import defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
import render as RD
import montar_audio as MA
import legenda
from recorte import THREADS

MA.SLOT_MAX = 1.5      # os takes do banco novo têm 2,0s: slot (<=1,5s) + transição (<=0,4s) cabe
ENTRADA = "scale=w='1080*(1+0.16*max(0,1-t/0.5))':h=-2:eval=frame,crop=1080:1920,fade=t=in:st=0:d=0.2,"
PESSOAS = ['lula', 'flavio', 'bolsonaro', 'moraes', 'andre', 'davi', 'dilma', 'tarcisio', 'nikolas', 'cleitinho', 'sergio', 'vorcaro', 'trump', 'tabata', 'michele', 'teresa', 'damares']
GRUPOS = ['mulheres', 'sertanejos', 'famosinhos', 'stf', 'neymar']
AMBIENTES = ['geopolitica', 'mapas', 'multidao']
GEO = {'trump', 'eua', 'china', 'russia', 'putin', 'guerra', 'ucrania', 'israel', 'ira', 'otan', 'europa', 'mundo', 'mapa', 'missil', 'militar', 'venezuela', 'cuba'}
USADOS = os.path.join(ROOT, 'extrair', 'usados_novo.txt')
MAX_ALVO, ALVO_P, CORTE_MIN = 70.0, 62.0, 62.0


def asc(s):
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()


def usados_globais():
    return set(open(USADOS, encoding='utf-8').read().split('\n')) - {''} if os.path.exists(USADOS) else set()


def dur_arq(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())


def prepara_audio(tipo, n, nome):
    """Retorna (audio_path, palavras_ate_o_corte, duracao). FB: corta numa pausa de fala em 62-70s; modelo: inteiro (até 70s)."""
    if tipo == 'voz':  # voz já gerada (voz.py): audios\<nome>.mp3 + extrair\_audio\<nome>.json, sem corte
        words = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']
        return f'audios/{nome}.mp3', words, dur_arq(f'audios/{nome}.mp3')
    if tipo == 'fb':
        src = f'modelos/fb_audio_{int(n):02d}.m4a'
        js = f'extrair/_audio/fb_audio_{int(n):02d}.json'
    else:
        src = f'modelos/modelo {int(n)}.mp4'
        js = f'extrair/_audio/modelo {int(n)}.json'
    words = json.load(open(js, encoding='utf-8'))['words']
    dur = dur_arq(src)
    corte = None
    if dur > MAX_ALVO:
        gaps = [(words[i]['e'], words[i + 1]['s'] - words[i]['e']) for i in range(len(words) - 1)]
        ok = [(e, g) for e, g in gaps if CORTE_MIN <= e <= MAX_ALVO - 0.15 and g >= 0.18]
        if ok:
            corte = ok[0][0] + 0.1                       # primeira pausa de fala depois de 62s
        else:
            alt = [(g, e) for e, g in gaps if 55 <= e <= MAX_ALVO - 0.15]
            corte = (max(alt)[1] + min(0.1, max(alt)[0] / 2)) if alt else max(w['e'] for w in words if w['e'] <= MAX_ALVO - 0.15) + 0.05
    os.makedirs('audios', exist_ok=True)
    for velho in (f'extrair/_audio/{nome}.wav', f'extrair/_audio/{nome}.json'):
        if os.path.exists(velho):
            os.remove(velho)
    out = f'audios/{nome}.m4a'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn']
    if corte:
        cmd += ['-t', f'{corte:.3f}', '-af', f'afade=t=out:st={max(0, corte - 0.25):.3f}:d=0.25']
    subprocess.run(cmd + ['-c:a', 'aac', '-b:a', '192k', out], check=True)
    d = dur_arq(out)
    return out, [w for w in words if w['e'] <= d + 0.02], d


def le_banco():
    desc = RD.descartados_banco()
    B = defaultdict(list)
    for r in csv.DictReader(open('banco/banco.csv', encoding='utf-8-sig')):
        if r['take'] in desc or r['take'].endswith('_fx') or r.get('personagem') == 'fotos':
            continue
        p = asc(r['personagem'])
        arq = os.path.abspath(f"banco/{p}/{r['take']}.mp4")
        g = float(r['gancho']) if r.get('gancho') else 40.0
        B[p].append(dict(take=r['take'], clipe=r['clipe'], arq=arq, g=g, tol=r.get('categoria') == 'tolerante'))
    return B


class Ctx:
    def __init__(self, R, glob_used):
        self.R, self.gu = R, glob_used
        self.clip_used, self.take_used, self.broll_used, self.foto_used = set(), set(), set(), set()
        self.B = le_banco()
        self.fotos = [f for f in sorted(glob.glob('fotos_banco/*.jpg')) if 'contato' not in f] or sorted(glob.glob('fotos/geral/*.*'))
        self.uso, self.jan = RD.historico()
        self.janusadas = {}
        self.tags = RD.tags_broll()

    def take(self, pasta, estrito=True):
        pool = [t for t in self.B.get(pasta, []) if f"take:{t['take']}" not in self.gu and os.path.exists(t['arq']) and (not estrito or t['clipe'] not in self.clip_used)]
        if not pool:  # banco da pasta esgotado: recicla takes de vídeos antigos (repetição ocasional é tolerada), só sem repetir no mesmo vídeo
            pool = [t for t in self.B.get(pasta, []) if t['take'] not in self.take_used and os.path.exists(t['arq']) and (not estrito or t['clipe'] not in self.clip_used)]
        boa = [t for t in pool if not t['tol']]   # takes 'tolerantes' (2ª passada) só entram quando faltam takes de qualidade
        pool = boa or pool
        if not pool:
            return None
        t = self.R.choices(pool, [(t['g'] + 5) ** 2 for t in pool])[0]
        self.clip_used.add(t['clipe'])
        self.gu.add(f"take:{t['take']}")
        self.take_used.add(t['take'])
        return dict(t, ini=0)

    def broll(self, pasta, tags=''):
        fs = [f for f in RD.lista_broll([pasta])[pasta] if f"broll:{os.path.basename(f)}" not in self.gu and f not in self.broll_used]
        if tags:
            com = [f for f in fs if any(t in self.tags.get(os.path.basename(f), '') for t in tags.split(';'))]
            fs = com or fs
        if not fs:
            return None
        f = self.R.choice(fs)
        self.broll_used.add(f)
        self.gu.add(f"broll:{os.path.basename(f)}")
        return f

    def foto(self):
        fs = [f for f in self.fotos if f"foto:{os.path.basename(f)}" not in self.gu]
        if not fs:
            return None
        f = self.R.choice(fs)
        self.gu.add(f"foto:{os.path.basename(f)}")
        return os.path.abspath(f)


def abertura_nova(ab, L, out, R):
    """Tela dividida do gancho com takes do banco novo (1080x1920): topo e base 1080x960, sem linha, trocam juntos para o topo em tela cheia."""
    sp = RD.SPLIT_S if L - RD.SPLIT_S >= 0.2 else L
    ins, fcs = [], []
    for k, key in enumerate(('top', 'bottom')):
        ins += ['-t', f'{sp}', '-i', ab[key]['arq']]
        fcs.append(f"[{k}:v]crop=1080:960:0:210,scale=1404:1248,crop=1080:960,boxblur=enable='lt(t,0.25)':luma_radius=40:luma_power=3,fps=30,format=yuv420p[h{k}]")
    if sp < L:
        ins += ['-ss', f'{sp}', '-t', f'{L - sp}', '-i', ab['top']['arq']]
        fcs.append('[2:v]fps=30,format=yuv420p[cheia]')
        fcs.append('[h0][h1]vstack[div];[div][cheia]concat=n=2:v=1:a=0,format=yuv420p[v]')
    else:
        fcs.append('[h0][h1]vstack,format=yuv420p[v]')
    RD.run(ins + ['-filter_complex', ';'.join(fcs), '-map', '[v]'] + RD.ENC + [out])
    return f'ABERTURA DIVIDIDA topo={ab["top"]["take"]} base={ab["bottom"]["take"]}'


RD.abertura_dividida = abertura_nova


def planeja(words, dur, ctx, voc, R, geo):
    x = MA.carrega_wav(os.path.abspath(ctx.audio))
    db, flux = MA.analisa(x)
    refs_t = {round(w['s'], 2) for w in words if MA.norm(w['w']) in voc}
    bounds, tipos = MA.cortes(dur, MA.candidatos(db, flux, words, refs_t))
    N = len(bounds) - 1
    durs = [round(bounds[i + 1] - bounds[i], 3) for i in range(N)]
    textos = MA.refs_por_slot(words, bounds, voc)
    B = ctx.B
    pastas_ok = {p for p in B if B[p]}
    # 1) gatilhos da fala (na ordem), o excedente vai para o próximo slot livre
    kind, pend = [None] * N, []
    for i, (txt, rs) in enumerate(textos):
        rs = [r for r in rs if not (r[1] == 'personagem' and asc(r[2]) not in pastas_ok)]
        g = rs.pop(0) if rs else (pend.pop(0) if pend else None)
        pend += rs
        if g is None:
            continue
        if g[1] == 'personagem':
            kind[i] = ('p', asc(g[2]), g[0])
        elif g[1] == 'broll':
            pasta, _, tg = g[2].partition(':')
            kind[i] = ('b', pasta, tg, g[0])
        elif g[1] == 'foto':
            kind[i] = ('f', None, g[0])
    if kind[0] and kind[0][0] != 'p':
        kind[0] = None                                    # slot 1 = tela dividida (personagem)
    for i in range(1, N):                                  # nunca duas pessoas iguais seguidas
        if kind[i] and kind[i - 1] and kind[i][0] == 'p' and kind[i - 1][0] == 'p' and kind[i][1] == kind[i - 1][1]:
            kind[i] = None
    citados = []
    for k in kind:
        if k and k[0] == 'p' and k[1] in PESSOAS and k[1] not in citados:
            citados.append(k[1])
    pool = [p for p in PESSOAS if p in pastas_ok and p not in citados]
    R.shuffle(pool)
    if not geo:
        pool = [p for p in pool if p != 'trump'] + [p for p in pool if p == 'trump'][:0]
    if geo:                                                # geopolítica: só Trump/Lula entre as pessoas (fora disso, ambientes)
        pool = [p for p in pool if p in ('trump', 'lula')]
    rod = citados + pool
    if not geo:                                            # sincronia: só personagens citados no texto (completa até 3 se faltar)
        rod = citados if len(citados) >= 3 else citados + pool[:3 - len(citados)]
    rod = rod[:max(2 if geo else 6, len(citados))]                       # >= 5-6 personagens no vídeo
    # 2) ~40% dos slots sem personagem (ambientes, b-roll, fotos), com no máx. 2 seguidos
    def facial(k):
        return k and (k[0] in ('b', 'f') or (k[0] == 'p' and k[1] in AMBIENTES))
    livres = [i for i in range(1, N) if kind[i] is None]
    nface = sum(1 for k in kind if facial(k))
    falta = max(0, round((0.80 if geo else 0.40) * N) - nface)
    esc = [livres[int((q + 0.5) * len(livres) / falta)] for q in range(min(falta, len(livres)))] if falta and livres else []
    tema_ger = (['mapas_px', 'cidades', 'geo', 'mapas_px', 'cidades', 'mapas'] if (geo and os.environ.get('PIXABAY') == '1') else ['geo', 'mapas', 'cidades', 'geo', 'mapas'] if geo else ['cidades', 'multidao', 'congresso', 'tribunal', 'cidades', 'mapas', 'multidao_b', 'congresso'])
    ti = 0
    for i in esc:
        t = tema_ger[ti % len(tema_ger)]
        ti += 1
        kind[i] = ('b', {'geo': 'geopolitica', 'mapas_px': 'mapas'}.get(t, t), '', '')
        if t in ('geo', 'multidao_b'):
            kind[i] = ('p', 'geopolitica' if t == 'geo' else 'multidao', '')
        elif t == 'mapas':
            kind[i] = ('p', 'mapas', '')
        elif t == 'multidao':
            kind[i] = ('b', 'multidao', '', '')
    nf = sum(1 for k in kind if k and k[0] == 'f')
    cand_f = [i for i in esc if kind[i][0] == 'b'] or esc
    for j, i in enumerate(cand_f[:2 - nf] if nf < 2 else []):
        kind[i] = ('f', None, '')
    if sum(1 for k in kind if k and k[0] == 'f') < 2:      # garante 2 fotos
        for i in range(N // 3, N):
            if kind[i] is None or (kind[i][0] == 'b'):
                kind[i] = ('f', None, '')
                if sum(1 for k in kind if k and k[0] == 'f') >= 2:
                    break
    ri, ult = 0, None
    for i in range(N):
        if kind[i] is None:
            for _ in range(len(rod)):
                c = rod[ri % len(rod)]
                ri += 1
                if c != ult and (i == 0 or c != (kind[i - 1][1] if kind[i - 1] and kind[i - 1][0] == 'p' else None)):
                    kind[i] = ('p', c, '')
                    break
            else:
                kind[i] = ('p', rod[0], '')
        ult = kind[i][1] if kind[i][0] == 'p' else ult
    return bounds, tipos, durs, textos, kind


def monta(tipo, n, nome, seed='auto', glob_used=None):
    seed = int.from_bytes(os.urandom(4), 'big') if seed in (None, 'auto') else int(seed)
    R = random.Random(seed)
    gu = glob_used if glob_used is not None else usados_globais()
    gu0 = set(gu)
    audio, words, dur = prepara_audio(tipo, n, nome)
    ctx = Ctx(R, gu)
    ctx.audio = audio
    voc = MA.le_vocabulario(os.path.join(ROOT, 'ferramentas', 'vocabulario.csv'))
    palavras = {MA.norm(w['w']) for w in words}
    geo = len(GEO & palavras) >= 3 or os.environ.get('FORCE_GEO') == '1'
    bounds, tipos, durs, textos, kind = planeja(words, dur, ctx, voc, R, geo)
    cit_nomes = {k[1] for k in kind if k and k[0] == 'p' and len(k) > 2 and k[2]}
    N = len(durs)
    slots, notas = [], []
    # abertura: topo = pessoa do slot 1; base = outra pessoa diferente
    p0 = kind[0][1] if kind[0][0] == 'p' and kind[0][1] in PESSOAS + GRUPOS else None
    pessoas_ok = [p for p in PESSOAS if ctx.B.get(p) and (not geo or p in ('trump', 'lula'))]
    if p0 is None:
        p0 = R.choice(pessoas_ok)
        kind[0] = ('p', p0, '')
    top = ctx.take(p0) or ctx.take(p0, False)
    if not top:  # pessoa do slot 1 sem takes livres: troca por outra com takes
        alt = [p for p in pessoas_ok if p != p0]
        R.shuffle(alt)
        for pa in alt:
            top = ctx.take(pa) or ctx.take(pa, False)
            if top:
                p0 = pa
                kind[0] = ('p', p0, '')
                break
    outros = [p for p in pessoas_ok if p != p0]
    R.shuffle(outros)
    bot = None
    for pb in outros:
        bot = ctx.take(pb)
        if bot:
            break
    if top and not bot:  # modo geo sem takes livres de Trump/Lula: qualquer outra pessoa com take livre
        rest = [p for p in PESSOAS if p != p0 and p not in outros]
        R.shuffle(rest)
        for pb in rest:
            bot = ctx.take(pb)
            if bot:
                break
    if not top or not bot:
        raise RuntimeError(f'banco sem takes para a abertura (p0={p0}, top={bool(top)}, bot={bool(bot)}, outros={outros[:5]})')
    abertura = {'top': top, 'bottom': bot}
    slots.append({'tipo': 'banco', 'arq': top['arq'], 'clipe': top['clipe'], 'ini': 0, 'dur': durs[0],
                  'rot': f'{bounds[0]:.2f}-{bounds[1]:.2f}s "{textos[0][0]}" | ABERTURA {p0}/{bot["take"].split("_")[0]}'})
    for i in range(1, N):
        k = kind[i]
        s = None
        if k[0] == 'p':
            t = ctx.take(k[1]) or ctx.take(k[1], False)
            if t is None:   # sem takes livres dessa pasta: troca por outra pessoa/ambiente
                alts = [p for p in PESSOAS + AMBIENTES if p != k[1] and ctx.B.get(p)]
                R.shuffle(alts)
                for alt in alts:
                    t = ctx.take(alt)
                    if t:
                        notas.append(f'slot {i + 1}: {k[1]} sem takes livres -> {alt}')
                        break
            if t is None:
                f = ctx.broll('cidades')
                s = {'tipo': 'broll', 'arq': f, 'clipe': os.path.basename(f), 'ini': RD.janela_broll(f, 2.2, R, ctx.jan[os.path.basename(f)], ctx.janusadas)}
                alvo = os.path.basename(f)
            else:
                s = {'tipo': 'banco', 'arq': t['arq'], 'clipe': t['clipe'], 'ini': 0}
                alvo = f'{t["take"]}'
        elif k[0] == 'b':
            f = ctx.broll(k[1], k[2] if len(k) > 2 else '') or ctx.broll('cidades')
            if f is None:
                t = ctx.take('mapas') or ctx.take('geopolitica')
                s = {'tipo': 'banco', 'arq': t['arq'], 'clipe': t['clipe'], 'ini': 0}
                alvo = t['take']
            else:
                s = {'tipo': 'broll', 'arq': f, 'clipe': os.path.basename(f), 'ini': RD.janela_broll(f, 2.2, R, ctx.jan[os.path.basename(f)], ctx.janusadas)}
                alvo = os.path.basename(f)
        else:
            f = ctx.foto()
            s = {'tipo': 'foto', 'arq': f, 'clipe': os.path.basename(f), 'ini': 0}
            alvo = os.path.basename(f)
        s['dur'] = durs[i]
        g = k[-1] if k and isinstance(k[-1], str) and k[-1] else ''
        s['rot'] = f'{bounds[i]:.2f}-{bounds[i + 1]:.2f}s "{textos[i][0]}" | {"gatilho=" + g if g else "intercalado"} -> {alvo}'
        slots.append(s)
    pers = sorted({s['clipe'].split('_')[0] for s in slots if s['tipo'] == 'banco'})
    cab = [f'VIDEO NOVO: {tipo} {n} -> {nome}, audio {dur:.2f}s, {N} slots, geopolitica={geo}', 'NOTAS: ' + ('; '.join(notas) or 'nenhuma'), '']
    tot = RD.render(slots, nome, seed, R, audio=(os.path.abspath(audio), 0), abertura=abertura, cabecalho=cab)
    # legenda + efeito de entrada (primeiro quadro nunca abre seco)
    os.makedirs('extrair/postar', exist_ok=True)
    ass = os.path.abspath(f'extrair/_audio/{nome}.ass')
    legenda.gera_ass(words, ass)
    out = os.path.abspath(f'extrair/postar/{nome}.mp4')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', THREADS, '-filter_threads', THREADS, '-i', os.path.abspath(f'extrair/{nome}.mp4'),
                        '-vf', ENTRADA + f'ass={os.path.basename(ass)}', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', out], cwd=os.path.dirname(ass), capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError('legenda: ' + r.stderr[-400:])
    # registra o que foi usado neste vídeo (só se deu certo)
    novos = gu - gu0
    if 'teste' not in nome:
        with open(USADOS, 'a', encoding='utf-8') as f:
            for u in sorted(novos):
                f.write(u + '\n')
    nfaceless = sum(1 for s in slots if s['tipo'] != 'banco' or s['clipe'].split('_')[0] in AMBIENTES)
    return dict(nome=nome, dur=dur_arq(out), audio=dur, slots=N, pessoas=[p for p in pers if p in PESSOAS], semrosto=round(100 * nfaceless / N), sync=round(100 * sum('gatilho=' in x['rot'] for x in slots) / N), tema=round(100 * sum(('gatilho=' in x['rot']) or x['clipe'].split('_')[0] in cit_nomes for x in slots) / N), notas=notas, seed=seed)


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 3:
        sys.exit(__doc__)
    r = monta(a[0], a[1], a[2], a[3] if len(a) > 3 else 'auto')
    print(r)
