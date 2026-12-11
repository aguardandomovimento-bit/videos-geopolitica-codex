r"""Vídeo com áudio montado NA ORDEM DA FALA, no ritmo medido nos modelos.
uso: python ferramentas/montar_audio.py <arquivo | N | auto> [seed|auto] [nome_saida] [vocabulario.csv]
  arquivo = qualquer áudio ou vídeo (modelos\ ou audios\); N = modelos\modelo N.mp4; auto = melhor transcrição entre os modelos.
Passos: transcreve (ambiente Python 3.12, cache em extrair\_audio\<nome>.json) -> acha no texto as palavras do vocabulario.csv ->
  personagem citado = take dele; tema/país = b-roll (ou foto); sem referência = intercala personagens e b-roll neutro.
  Ritmo (medido nos 10 modelos, ver ESTILO.md): take médio ~1,16s, cortes em INÍCIO DE PALAVRA (73% nos modelos; só 7% caem em pausas),
  ~40% dos slots sem personagem (b-roll). Pausas e batidas também são pontos de corte. Sem repetir nada. O vídeo sai COM áudio.
Sem transcrição possível, cai para o ritmo só pela energia do áudio."""
import os, sys, json, csv, glob, random, subprocess, wave, unicodedata, re, shutil
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
import render as RD
from montar import coloca_overlays, TIPOS
from recorte import THREADS

STEP, SLOT_MIN, SLOT_MAX, SNAP = 1.16, 0.7, 1.8, 0.25  # média dos modelos: 1,16s por take; corte a +-0,25s do ritmo nominal
PRIMEIRO = 1.2        # o slot 1 é a tela dividida do gancho (nos modelos dura 1,0 a 1,3s)
ALVO_SEM_ROSTO = 0.46  # modelos: ~40% do tempo sem rosto (b-roll)
HOP, NFFT = 160, 400
VENV = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
TIPO_CHARS = TIPOS['politica']['chars']
NEUTRO = ['cidades', 'mapas', 'cidades', 'multidao', 'cidades', 'mapas', 'cidades', 'multidao', 'cidades', 'mapas']  # rodizio 50% cidades, 30% mapas, 20% multidao


def norm(w):
    w = unicodedata.normalize('NFD', w.lower())
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in w if unicodedata.category(c) != 'Mn'))


def le_vocabulario(path):
    voc = {}
    for linha in open(path, encoding='utf-8'):
        if not linha.strip() or linha.startswith('#') or linha.startswith('palavra,'):
            continue
        pal, tipo, dest = [x.strip() for x in linha.rstrip('\n').split(',', 2)]
        voc[norm(pal)] = (tipo, dest)
    return voc


def resolve(arq):
    if arq.isdigit():
        return os.path.join(ROOT, 'modelos', f'modelo {arq}.mp4')
    return arq if os.path.isabs(arq) else os.path.join(ROOT, arq)


def garante_transcricao(arq):
    stem = os.path.splitext(os.path.basename(arq))[0]
    js = os.path.join(ROOT, 'extrair', '_audio', stem + '.json')
    if not os.path.exists(js):
        if not os.path.exists(VENV):
            return None, 'ambiente .venv-whisper nao existe'
        r = subprocess.run([VENV, os.path.join(ROOT, 'ferramentas', 'transcrever.py'), arq], capture_output=True, text=True)
        if r.returncode or not os.path.exists(js):
            return None, 'transcricao falhou: ' + r.stderr[-300:]
    return json.load(open(js, encoding='utf-8')), None


def carrega_wav(arq):
    stem = os.path.splitext(os.path.basename(arq))[0]
    wav = os.path.join(ROOT, 'extrair', '_audio', stem + '.wav')
    os.makedirs(os.path.dirname(wav), exist_ok=True)
    if not os.path.exists(wav):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', THREADS, '-i', arq, '-vn', '-ac', '1', '-ar', '16000', wav], check=True)
    w = wave.open(wav)
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def analisa(x):
    """Por quadro de 10 ms: nível em dB e fluxo espectral (batidas)."""
    win = np.hanning(NFFT)
    fr = np.array([np.abs(np.fft.rfft(x[i:i + NFFT] * win)) for i in range(0, len(x) - NFFT, HOP)])
    db = 10 * np.log10((fr ** 2).sum(axis=1) + 1e-12)
    flux = np.maximum(0, np.diff(np.log1p(50 * fr), axis=0)).sum(axis=1)
    flux = np.convolve(np.concatenate([[0], flux]), np.ones(3) / 3, mode='same')
    return db, flux


def candidatos(db, flux, words, refs_t):
    """Pontos de corte: [(tempo, peso, tipo)]. Início de palavra (peso 2; 3 se a palavra é do vocabulário), pausa (2) e batida (1)."""
    cand = []
    for w in words:
        cand.append((w['s'], 3.0 if round(w['s'], 2) in refs_t else (2.6 if w['w'].strip()[:1].isupper() else 2.0), 'palavra'))  # maiuscula (nome proprio/inicio de frase): modelos trocam mais nelas
    thr = np.percentile(db, 15) + 0.25 * (np.percentile(db, 90) - np.percentile(db, 15))
    i, n = 0, len(db)
    while i < n:
        if db[i] < thr:
            j = i
            while j < n and db[j] < thr:
                j += 1
            if (j - i) * 0.01 >= 0.12:
                cand.append(((i + j) / 2 * 0.01, 2.0, 'pausa'))
            i = j
        else:
            i += 1
    th, last = flux.mean() + flux.std(), -1.0
    for k in range(1, len(flux) - 1):
        t = k * 0.01
        if flux[k] > th and flux[k] >= flux[k - 1] and flux[k] >= flux[k + 1] and t - last > 0.3:
            cand.append((t, 1.0, 'batida')); last = t
    return cand


def cortes(dur, cand):
    """Fronteiras dos slots: ritmo nominal de STEP s (1º slot = gancho), cada corte puxado para o melhor ponto (palavra/pausa/batida) a +-SNAP s."""
    N = max(2, round(dur / STEP))
    bounds, tipos, prev = [0.0], [], 0.0
    for k in range(1, N):
        nom = prev + (PRIMEIRO if k == 1 else (dur - prev) / (N - k + 1))
        lo, hi = max(nom - SNAP, prev + SLOT_MIN), min(nom + SNAP, prev + SLOT_MAX)
        cs = [(sc - 2.5 * abs(t - nom), t, tp) for t, sc, tp in cand if lo <= t <= hi]
        if cs:
            _, b, tp = max(cs)
        else:
            b, tp = min(max(nom, prev + SLOT_MIN), prev + SLOT_MAX), 'nominal'
        bounds.append(round(b, 3)); tipos.append(tp); prev = b
    bounds.append(round(dur, 3))
    return bounds, tipos


def refs_por_slot(words, bounds, voc):
    """Referências do vocabulário em cada slot, na ordem da fala: [(palavra falada, tipo, destino)]."""
    out = []
    for i in range(len(bounds) - 1):
        ws = [w for w in words if bounds[i] - 0.05 <= w['s'] < bounds[i + 1] - 0.05]
        rs = []
        for j, w in enumerate(ws):
            n = norm(w['w'])
            if n in voc:
                if n == 'bolsonaro' and j > 0 and norm(ws[j - 1]['w']) in ('flavio', 'carlos', 'eduardo'):
                    continue  # "Flávio Bolsonaro" = flavio, não bolsonaro
                rs.append((w['w'].strip(' .,;:!?'), *voc[n]))
        out.append((' '.join(w['w'] for w in ws), rs))
    return out


def monta_audio(arq, seed='auto', nome='piloto_audio_v3', voc_path=None, reserva=None, tipo='politica'):
    global TIPO_CHARS
    TIPO_CHARS = TIPOS[tipo]['chars']
    os.chdir(ROOT)
    seed = int.from_bytes(os.urandom(4), 'big') if seed in (None, 'auto') else int(seed)
    R = random.Random(seed)
    voc = le_vocabulario(voc_path or os.path.join(ROOT, 'ferramentas', 'vocabulario.csv'))
    arq = resolve(arq)
    js, erro = garante_transcricao(arq)
    x = carrega_wav(arq)
    dur = len(x) / 16000
    db, flux = analisa(x)
    words = js['words'] if js else []
    refs_t = {round(w['s'], 2) for w in words if norm(w['w']) in voc}
    bounds, tipos = cortes(dur, candidatos(db, flux, words, refs_t))
    N = len(bounds) - 1
    durs = [round(bounds[i + 1] - bounds[i], 3) for i in range(N)]
    textos = refs_por_slot(words, bounds, voc) if js else [('', []) for _ in range(N)]
    uso, jan = RD.historico()
    bco = RD.banco(reserva)
    existentes = [c for c in TIPO_CHARS if c in bco]
    usados_clip, usados_ini, usados_foto, usados_broll = set(), {}, set(), set()
    # 1) gatilhos do vocabulário, NA ORDEM DA FALA (o que não coube no slot vai para o próximo livre)
    ment = []
    for _, rs in textos:
        for _, tp, dest in rs:
            if tp == 'personagem' and dest in bco and dest not in ment:
                ment.append(dest)
    pend, plano = [], []
    for i, (txt, rs) in enumerate(textos):
        rs = [r for r in rs if not (r[1] == 'personagem' and r[2] not in bco)]
        gat = rs.pop(0) if rs else (pend.pop(0) if pend else None)
        adiado = bool(gat) and not textos[i][1]
        pend += rs
        if i == 0 and gat and gat[1] != 'personagem':
            pend.insert(0, gat); gat = None; adiado = False  # o slot 1 é sempre personagem (tela dividida)
        plano.append([gat, adiado])
    kind = []
    for i in range(N):
        g = plano[i][0]
        if g and g[1] == 'personagem':
            kind.append(['char', g[2]])
        elif g and g[1] == 'broll':
            kind.append(['broll', g[2]])
        elif g and g[1] == 'foto':
            kind.append(['foto', None])
        else:
            kind.append(None)
    # nunca dois takes seguidos do mesmo personagem: citação repetida vira b-roll neutro (e é registrada)
    ult = None
    for i, k in enumerate(kind):
        if k and k[0] == 'char':
            if k[1] == ult:
                kind[i] = None; plano[i][0] = None; plano[i].append('repeticao de personagem evitada')
            else:
                ult = k[1]
    # 2) completa até ~38% de slots sem personagem e distribui personagens nos livres (>= 5 do tipo, sem repetir em sequência)
    livres = [i for i in range(N) if kind[i] is None]
    ja_extras = sum(1 for k in kind if k and k[0] != 'char')
    precisa = max(0, round(ALVO_SEM_ROSTO * N) - ja_extras)
    precisa = min(precisa, len(livres) - 1)
    esc = [livres[int((q + 0.5) * len(livres) / precisa)] for q in range(precisa)] if precisa else []
    for i in esc:
        if i > 0:
            kind[i] = ['broll', 'neutro']
    for i in range(1, N - 1):  # no máximo 2 slots seguidos sem personagem
        if all(kind[j] and kind[j][0] != 'char' for j in (i - 1, i, i + 1)) and plano[i][0] is None:
            kind[i] = None
    for i in range(N):
        if kind[i] is None:
            kind[i] = ['char', None]
    nfoto = 0
    for i in esc:  # 2 fotos entre os b-roll neutros
        if nfoto < 2 and kind[i][0] == 'broll' and kind[i][1] == 'neutro' and i > 0 and (nfoto == 0 or i > N // 2):
            kind[i] = ['foto', None]; nfoto += 1
    rod = ment + [c for c in existentes if c not in ment]
    ri, ult = 0, None
    for i in range(N):
        if kind[i][0] == 'char' and kind[i][1] is None:
            for _ in range(len(rod)):
                c = rod[ri % len(rod)]; ri += 1
                if c != ult:
                    kind[i][1] = c
                    break
            else:
                kind[i][1] = rod[0]
        if kind[i][0] == 'char':
            ult = kind[i][1]
    # 3) escolhe os takes (clipes distintos; 2º take do mesmo clipe só a >= 15s quando faltam clipes) e o b-roll
    cnt = {}
    for k, p in kind:
        if k == 'char':
            cnt[p] = cnt.get(p, 0) + 1
    p0 = kind[0][1]
    gan0 = RD.escolhe_gancho(bco[p0], p0, R, usados_clip, p0)
    if gan0:
        usados_ini.setdefault(gan0['clipe'], []).append(gan0['ini'])
    fila = {p: RD.escolhe_takes(bco[p], n - (1 if (p == p0 and gan0) else 0), R, uso, jan, usados_clip, p, usados_ini) for p, n in cnt.items()}
    if gan0:
        fila[p0].insert(0, gan0)
    tags = RD.tags_broll()
    n_neutro = sum(1 for k, p in kind if k == 'broll' and p == 'neutro')
    neutros = RD.escolhe_broll(NEUTRO, n_neutro, R, uso, reserva, usados_broll) if n_neutro else []
    n_foto = sum(1 for k, _ in kind if k == 'foto')
    fotos_livres = RD.escolhe_fotos(n_foto, R, uso, reserva, usados_foto)
    usadas, slots = {}, []
    for i, (k, p) in enumerate(kind):
        gat = plano[i][0]
        if k == 'char':
            s = dict(fila[p].pop(0))
            alvo = f'personagem:{p}'
        elif k == 'foto':
            f = fotos_livres.pop(0)
            s = {'tipo': 'foto', 'arq': f, 'clipe': os.path.basename(f), 'ini': 0}
            alvo = f'foto:{os.path.basename(f)}'
        else:
            if p == 'neutro':
                tema, f = neutros.pop(0)
            else:
                pasta, _, tg = p.partition(':')
                disp = RD.lista_broll([pasta], reserva)[pasta]
                cand = [f for f in disp if f not in usados_broll]
                if tg:
                    com = [f for f in cand if any(t in tags.get(os.path.basename(f), '') for t in tg.split(';'))]
                    cand = com or cand
                if not cand:  # pasta esgotada: b-roll neutro sem repetir
                    tema, f = RD.escolhe_broll(NEUTRO, 1, R, uso, reserva, usados_broll)[0]
                else:
                    f = R.choice(cand)
                    usados_broll.add(f)
            s = {'tipo': 'broll', 'arq': f, 'clipe': os.path.basename(f), 'ini': RD.janela_broll(f, 2.2, R, jan[os.path.basename(f)], usadas)}
            alvo = f'broll:{os.path.basename(f)}'
        s['dur'] = durs[i]
        if gat:
            gtxt = f'gatilho="{gat[0]}" ({gat[1]}->{gat[2]}){" adiado" if plano[i][1] else ""}'
        else:
            gtxt = 'sem referencia (intercalado)' + (' [' + plano[i][2] + ']' if len(plano[i]) > 2 else '')
        s['rot'] = f'{bounds[i]:.2f}-{bounds[i + 1]:.2f}s "{textos[i][0]}" | {gtxt} -> {alvo} | corte inicial: {"inicio" if i == 0 else tipos[i - 1]}'
        slots.append(s)
    ordem = [p0] + [c for c in rod if c != p0]
    coloca_overlays(slots, ordem, bco, R, uso, jan, usados_clip)
    bot = RD.escolhe_gancho(bco[ordem[1]], ordem[1], R, usados_clip, ordem[1]) or RD.escolhe_takes(bco[ordem[1]], 1, R, uso, jan, usados_clip, ordem[1], usados_ini)[0]
    abertura = {'top': {'clipe': slots[0]['clipe'], 'ini': slots[0]['ini']}, 'bottom': {'clipe': bot['clipe'], 'ini': bot['ini']}}
    cab = [f'VIDEO COM AUDIO NA ORDEM DA FALA: {os.path.basename(arq)}, {dur:.2f}s -> {N} slots (take medio {dur / N:.2f}s)',
           f'transcricao: {"faster-whisper small (int8, pt)" if js else "NAO DISPONIVEL (" + str(erro) + ") - so ritmo"}; vocabulario: ferramentas/vocabulario.csv ({len(voc)} palavras)',
           f'Cortes no ritmo dos modelos: nominal {STEP}s, ajustados a +-{SNAP}s para inicio de palavra (peso 2; 3 se palavra do vocabulario), pausa (2) e batida (1): '
           + ', '.join(f'{tipos.count(t)} {t}' for t in ('palavra', 'pausa', 'batida', 'nominal')),
           f'slots sem personagem (b-roll/foto): {sum(1 for k, _ in kind if k != "char")} de {N} ({100 * sum(1 for k, _ in kind if k != "char") / N:.0f}%)',
           '', 'TRANSCRICAO (timestamps):'] + ([f'[{g["s"]:.2f}-{g["e"]:.2f}] {g["t"]}' for g in js['segs']] if js else ['(nenhuma)']) + ['']
    tot = RD.render(slots, nome, seed, R, audio=(arq, 0), abertura=abertura, cabecalho=cab)
    if js:  # mesma fala: copia a transcrição para poder comparar a montagem com o modelo (analisa_modelos.py)
        o = os.path.join(ROOT, 'extrair', '_audio', os.path.splitext(os.path.basename(arq))[0] + '.json')
        d = os.path.join(ROOT, 'extrair', '_audio', nome + '.json')
        if os.path.abspath(o) != os.path.abspath(d):
            shutil.copy(o, d)
    if reserva is not None:
        reserva.takes |= {s['arq'] for s in slots if s['tipo'] == 'banco'} | {bot['arq']} | {s['overlay']['arq'] for s in slots if s.get('overlay')}
        reserva.fotos |= {s['arq'] for s in slots if s['tipo'] == 'foto'}
        reserva.brolls |= {s['arq'] for s in slots if s['tipo'] == 'broll'}
    return {'nome': nome, 'seed': seed, 'dur': tot, 'slots': N, 'gatilhos': sum(1 for g, *_ in plano if g)}


def melhor_modelo():
    """auto: entre as transcrições dos modelos, a de maior probabilidade média das palavras (fala em >=50% do tempo)."""
    js = {}
    for f in glob.glob(os.path.join(ROOT, 'extrair', '_audio', 'modelo *.json')):
        js[os.path.splitext(os.path.basename(f))[0]] = json.load(open(f, encoding='utf-8'))['q']
    ok = {k: q for k, q in js.items() if q['fala_s'] / q['duracao'] >= 0.5} or js
    if not ok:
        return '9'
    return max(ok, key=lambda k: (ok[k]['prob_media'], ok[k]['logprob_medio'])).split()[-1]


def main():
    arq = sys.argv[1] if len(sys.argv) > 1 else 'auto'
    if arq == 'auto':
        arq = melhor_modelo()
    r = monta_audio(arq, sys.argv[2] if len(sys.argv) > 2 else 'auto', sys.argv[3] if len(sys.argv) > 3 else 'piloto_audio_v3',
                    sys.argv[4] if len(sys.argv) > 4 else None)
    print('ok', r['nome'], 'seed', r['seed'], 'dur', round(r['dur'], 2), 'slots', r['slots'], 'gatilhos', r['gatilhos'])


if __name__ == '__main__':
    main()
