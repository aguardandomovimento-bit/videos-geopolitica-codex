r"""CHECKLIST DE PRODUCAO POR VIDEO (13/11, ordem do usuario: sistematizar as reclamacoes do 18_RECLAMACOES em checklist conferido em CADA video).
uso: python ferramentas\checklist_video.py --pre realN [...]   -> ANTES de montar: pessoas do titulo/texto tem video+foto no banco? (exit 13 = abastecer antes)
     python ferramentas\checklist_video.py realN [realM ...]
  -> mede o video final (extrair\postar\*realN.mp4) + a lista de takes (mapas: _cmd.json | inicial: realN_log.txt)
  -> grava extrair\_trabalho\checklist_realN.md: itens AUTO (OK/FALHA/ALERTA + evidencia) e itens MANUAIS '[ ]' que o Code marca olhando a folha qc_realN.jpg
  -> o portao_pda.py le esse arquivo: FALHA auto, '[ ]' manual ou 'FALHA' manual = BLOQUEADO.
Pessoa do TITULO: extrair\_trabalho\titulos_lote.csv (video,pessoas separadas por ;). Sem linha = 1a pessoa citada no texto.
Cada item tem o numero da reclamacao (18_RECLAMACOES secao C) que o originou. Nao apagar itens; acrescentar."""
import sys, os, re, json, glob, csv, subprocess, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
TR = 'extrair/_trabalho'
# ---------- limites (calibrados nos 15 videos de 13/11 contra o feedback do usuario) ----------
TITULO_MIN_TAKES, TITULO_MIN_PCT = 4, 15      # Flavio (209) 2 takes/6% e Motta (214) 0 -> "nao aparece"
PERS_MIN_TAKES, PERS_MIN_PCT = 8, 18          # CHECKLIST_FOLHA item 12
BROLL_MAX_PCT = 45                            # "excesso de b-roll" (204/207/209/210/215)
JORNAL_MAX = 2                                # "videos ruins de jornal"
FREEZE_MAX = 2.0                              # animacao parada (208)
TRILHA_JANELA = 14                            # trilha nao repete nos ultimos 14 videos (215 "trilha repetida")

def sem_acento(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower()
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)

# ---------- pessoas ----------
_ms = open('ferramentas/montar_sync.py', encoding='utf-8').read()
PESSOAS = eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', _ms, re.S).group(1).replace('\n', ' '))
try:
    for rx, p in json.load(open('banco_novo/_pessoas_extra.json', encoding='utf-8')).items(): PESSOAS.append((rx, p if isinstance(p, str) else rx.split('|')[0]))
except Exception: pass
FOTO_PESSOA = {}   # id da foto -> pessoa
for f in glob.glob('banco_novo/_fotos/*/*_zi.mp4') + glob.glob('banco/_fotos/*/*_zi.mp4'):
    FOTO_PESSOA[os.path.basename(f).split('_')[0]] = os.path.basename(os.path.dirname(f))
try:
    for r in csv.DictReader(open('fotos.csv', encoding='utf-8')):
        p = r['arquivo'].replace('/', '\\').split('\\')
        if len(p) >= 2: FOTO_PESSOA.setdefault(p[-1].split('_')[0], p[-2])
except Exception: pass
CHAVES = {p for _, p in PESSOAS} | set(FOTO_PESSOA.values())
PASTA = {}         # nome do arquivo -> pasta do banco (para classificar takes do modelo inicial)
for base in ('banco_novo', 'banco', 'broll'):
    for d in os.scandir(base) if os.path.isdir(base) else []:
        if d.is_dir() and not d.name.startswith('_'):
            for f in os.scandir(d.path):
                PASTA.setdefault(f.name, d.name)

def classifica(nome, caminho=''):
    """-> (tipo, pessoa). tipo: pessoa (video de personagem) | foto | jornal | broll"""
    b = os.path.basename(nome); m = re.match(r'(?:lf_)?(\d+)_zi\.mp4$', b)
    if m: return 'foto', FOTO_PESSOA.get(m.group(1))
    partes = caminho.replace('/', '\\').split('\\')
    pasta = partes[-2] if len(partes) >= 2 and caminho else PASTA.get(b, '')
    if b.split('_')[0] in CHAVES and not b.startswith(('cidades_', 'multidao_')): pasta = pasta if pasta in CHAVES else b.split('_')[0]
    if pasta in CHAVES: return 'pessoa', pasta
    if pasta == 'jornais' or b.startswith('jornais_'): return 'jornal', None
    return 'broll', None

def takes(n):
    """lista de (ini, dur, arquivo, tipo, pessoa, modo) + modelo"""
    p = f'{TR}/mapas_real{n}/_cmd.json'
    if os.path.exists(p):
        out = []
        for e in json.load(open(p, encoding='utf-8')).get('evs', []):
            f = e.get('f')
            if not isinstance(f, str): continue
            b = os.path.basename(f)
            if b.endswith('_zi.mp4') and not b.startswith('lf_') and os.path.dirname(f).endswith(f'mapas_real{n}'): continue
            t, pe = classifica(b, f); out.append((e['s'], e['d'], b, t, pe, e.get('modo', '')))
        return out, 'mapas'
    p = f'{TR}/real{n}_log.txt'
    if os.path.exists(p):
        out = []
        for l in open(p, encoding='utf-8'):
            m = re.match(r'([\d.]+)-([\d.]+) (\S+) (\S+)', l.strip())
            if m:
                a, z = float(m.group(1)), float(m.group(2)); t, pe = classifica(m.group(4))
                # (Opus 14/11) modelo personagem: log diz o modo. animacao NAO e b-roll; .jpg do personagem e FOTO (antes tudo virava b-roll: 242 dava 53% com b-roll real de 16%)
                if m.group(3) == 'anim': t, pe = 'anim', None
                elif m.group(4).lower().endswith(('.jpg', '.jpeg', '.png')) and m.group(3) in CHAVES: t, pe = 'foto', m.group(3)
                out.append((a, z - a, m.group(4), t, pe, m.group(3)))
        return out, 'inicial'
    return [], '?'

def nomes_citados(texto):
    t = ' ' + re.sub(r'[^a-z ]', ' ', sem_acento(texto)) + ' '; achados = []
    for rx, p in PESSOAS:
        if re.search(r'(?:^| )(?:' + rx + r')(?: |$)', t) and p not in achados: achados.append(p)
    # nomes proprios em par ("Hugo Motta", "Sidonio Palmeira") fora da lista de PESSOAS
    fora = []
    for a, b in re.findall(r'\b([A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+) ([A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+)\b', texto):
        k = sem_acento(b)
        if k in ('unidos', 'branca', 'federal', 'paulo', 'janeiro', 'gerais', 'sul', 'norte', 'popular', 'nacional', 'familia', 'social', 'liberal', 'republicanos') or sem_acento(a) in ('casa', 'estados', 'sao', 'rio', 'santa', 'nova', 'supremo', 'camara', 'senado', 'policia', 'partido', 'banco', 'minas', 'coreia', 'faixa'): continue
        if not any(re.search(rx, sem_acento(a + ' ' + b)) for rx, _ in PESSOAS) and k not in fora: fora.append(k)
    return achados, fora

def pessoas_titulo(nome, texto):
    try:
        for r in csv.reader(open(f'{TR}/titulos_lote.csv', encoding='utf-8')):
            if r and r[0].strip() == nome: return [x.strip() for x in r[1].split(';') if x.strip()]
    except FileNotFoundError: pass
    a, f = nomes_citados(texto.split('.')[0])
    return (a or f)[:1]

def trilha_de(n):
    try:
        reg = list(csv.reader(open('musica/_trilhas_usadas.csv', encoding='utf-8')))
        for r in reversed(reg):
            if r and r[0] == f'real{n}': return r[1]
    except FileNotFoundError: pass
    return f'trilha_{1 + n % 4}.mp3'   # regra antiga do finaliza.py (videos ate 13/11)

def lote(n):
    """videos do LOTE ATUAL = os listados em titulos_lote.csv (o Code reescreve esse arquivo ao comecar um lote novo)"""
    try: return sorted({int(re.sub(r'\D', '', r[0])) for r in csv.reader(open(f'{TR}/titulos_lote.csv', encoding='utf-8')) if r and r[0].startswith('real')} - {n})
    except FileNotFoundError: return []

def fim_da_fala(a):
    """instante em que a narracao termina (ignora o silencio do fim do mp3)"""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', a, '-af', 'silencedetect=n=-40dB:d=0.25', '-f', 'null', '-'], capture_output=True, text=True).stderr
    d = dur(a); s = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r)]; e = re.findall(r'silence_end: ([\d.]+)', r)
    return s[-1] if s and (len(s) > len(e) or abs(float(e[-1]) - d) < 0.05) else d

def video_metricas(v):
    # congelado: so a parte de cima (sem a legenda, que muda a cada palavra); escuro: quadro inteiro
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', v, '-filter_complex', f'[0:v]split[a][b];[a]crop=1080:1400:0:0,freezedetect=n=0.004:d={FREEZE_MAX},nullsink;[b]blackdetect=d=0.15:pix_th=0.08,nullsink', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
    fz = [float(x) for x in re.findall(r'freeze_duration: ([\d.]+)', r)]; fs = [float(x) for x in re.findall(r'freeze_start: ([\d.]+)', r)]
    bk = re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', r)
    return list(zip(fs, fz)), [(float(a), float(b)) for a, b in bk]

def folha(v, nome):
    out = f'{TR}/qc_{nome}.jpg'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', v, '-vf', "fps=1/2,scale=160:-1,drawtext=fontfile='C\\:/Windows/Fonts/arial.ttf':text='%{pts\\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:borderw=2,tile=8x4", '-frames:v', '1', out], capture_output=True)
    return out if os.path.exists(out) else None

MANUAIS = [
    ('M1', 'HOOK: rosto do cutout = pessoa do titulo (sem jornalista/2 pessoas/caricatura) e o 1o take COBRE A TELA TODA (nada de figurinha) e e VIDEO, NUNCA FOTO (226: "introducao com foto... pessimo")', 'C8 (204 Davi, 207 Tarcisio) + usuario 13/11 noite'),
    ('M2', 'Nenhum take ruim: fora de enquadramento, jornalista/apresentador, "focado no nada"', 'C5 (204, 205, 215)'),
    ('M3', 'B-roll casa com a fala do momento (nada "que nao tem nada a ver")', 'C2 (205, 215)'),
    ('M4', 'Animacao nunca cortada pela foto embaixo, nunca parada, nunca REPETIDA nem acabando rapido (232)', 'C7 (208, 210)'),
    ('M5', 'Fatos do texto atualizados (cargos, quem e ministro/presidente hoje) - conferido ANTES da voz', 'C12 (203 Fazenda/Durigan)'),
    ('M6', 'Efeitos esteticos e TRANSICOES VARIADAS (230/228: "mais efeitos e transicoes diferentes"); sem flash, escurecer, espelho; tremor so rapido', 'C10'),
    ('M7', 'Pessoa citada aparece NO INSTANTE em que e citada (olhar a folha nos tempos das mencoes)', 'C1'),
    ('M8', 'Legenda queimada sem tarja, setinha, CTA no fim, voz e takes terminam juntos', 'FOLHA 14'),
]

def verificar(nome):
    n = int(re.sub(r'\D', '', nome)); itens = []   # (cod, status, texto, evidencia, origem)
    def add(c, ok, txt, ev, orig, alerta=False): itens.append((c, 'OK' if ok else ('ALERTA' if alerta else 'FALHA'), txt, str(ev).replace('|', '/'), orig))
    cands = glob.glob(f'extrair/postar/*{nome}.mp4')
    if not cands: return None, [('A0', 'FALHA', 'video final em extrair\\postar', 'NAO ENCONTRADO', '-')], {}
    v = max(cands, key=os.path.getmtime); D = dur(v); texto = texto_de(nome)
    tk, modelo = takes(n); info = {'video': v, 'modelo': modelo, 'dur': round(D, 2)}
    # A1/A2 duracao e voz inteira
    _curto = os.path.exists(f'{TR}/lote42/curtinhos_lista.txt') and nome in open(f'{TR}/lote42/curtinhos_lista.txt', encoding='utf-8').read().split()   # (Opus 14/11) CURTINHO encomendado pelo usuario (~30 s, Facebook/TikTok)
    add('A1', D >= (28 if _curto else 61), 'Duracao >= 61 s' + (' (CURTINHO: >= 28 s)' if _curto else ''), f'{D:.2f} s', 'C11 (211)')
    aud = f'audios/{nome}.mp3'
    if os.path.exists(aud):
        da = fim_da_fala(aud); add('A2', D >= da + 0.1, 'Voz inteira (video nao corta a narracao)', f'fala termina {da:.2f} s / video {D:.2f} s', 'C11 (211)')
    if not tk:
        add('A3', False, 'Lista de takes do video', 'SEM LISTA (_cmd.json ou realN_log.txt) - nada de takes medido', 'C13'); return v, itens, info
    tot = sum(t[1] for t in tk) or 1
    def pct(tipo=None, pessoa=None): return 100 * sum(t[1] for t in tk if (tipo is None or t[3] == tipo) and (pessoa is None or t[4] == pessoa)) / D
    # A4 pessoa do titulo
    tit = pessoas_titulo(nome, texto); info['titulo'] = tit
    for p in tit:
        k = [t for t in tk if t[4] == p]; pv = sum(1 for t in k if t[3] == 'pessoa'); pc = pct(pessoa=p)
        tem_banco = any(os.path.isdir(f'{b}/{p}') for b in ('banco_novo', 'banco', 'banco_novo/_fotos'))
        add('A4', len(k) >= TITULO_MIN_TAKES and pc >= TITULO_MIN_PCT and pv >= 1, f'Pessoa do TITULO "{p}" aparece (>= {TITULO_MIN_TAKES} takes, >= {TITULO_MIN_PCT}% do tempo, >= 1 video dela)',
            f'{len(k)} takes ({pv} video, {len(k) - pv} foto), {pc:.0f}% do tempo' + ('' if tem_banco else ' | SEM PASTA NO BANCO: abastecer em atacado ANTES'), 'C1 (209 Flavio, 214 Motta, 217 Sidonio)')
    # A5 pessoas citadas sem take
    cit, fora = nomes_citados(texto); sem = [p for p in cit if not any(t[4] == p for t in tk)]
    add('A5', not sem and not fora, 'Toda pessoa citada no texto tem take/foto', ('sem take: ' + ', '.join(sem) if sem else '') + (' | nomes fora da lista PESSOAS (o montador nem sincroniza): ' + ', '.join(fora) if fora else '') or 'todas cobertas', 'C1', alerta=True)
    # A6 personagens
    pv = [t for t in tk if t[3] == 'pessoa']; pp = pct('pessoa')
    if len(pv) < 3 or pp < 8: add('A6', False, 'Videos de personagens >= 3 takes e >= 8% (piso; alvo 8 takes / 18%)', f'{len(pv)} takes, {pp:.0f}%', 'C3 (209 = 2, 210 = 1)')
    else: add('A6', len(pv) >= PERS_MIN_TAKES and pp >= PERS_MIN_PCT, f'Videos de personagens: alvo >= {PERS_MIN_TAKES} takes e >= {PERS_MIN_PCT}%', f'{len(pv)} takes, {pp:.0f}%', 'C3 (206, 214, 215)', alerta=True)
    # A7 b-roll / jornal
    pb = pct('broll'); nj = sum(1 for t in tk if t[3] == 'jornal')
    add('A7', pb <= BROLL_MAX_PCT, f'B-roll <= {BROLL_MAX_PCT}% do tempo', f'{pb:.0f}% ({sum(1 for t in tk if t[3] == "broll")} takes)', 'C2 (204, 207, 209, 210, 215)')
    add('A8', nj <= JORNAL_MAX, f'Takes de jornal/TV <= {JORNAL_MAX}', f'{nj}', 'C2/C5', alerta=True)
    # A9 distribuicao: video de pessoa em cada terco; fotos nao concentradas
    tercos = [sum(1 for t in pv if D * i / 3 <= t[0] < D * (i + 1) / 3) for i in range(3)]
    fotos = [t for t in tk if t[3] == 'foto']; ft = [sum(1 for t in fotos if D * i / 3 <= t[0] < D * (i + 1) / 3) for i in range(3)]
    conc_v = len(pv) >= 5 and max(tercos) > 0.6 * len(pv); conc_f = len(fotos) >= 4 and max(ft) > 0.6 * len(fotos)
    if conc_v or conc_f: add('A9', False, 'Distribuicao: videos de pessoa e fotos espalhados (nenhum terco com > 60%)', f'videos por terco {tercos} / fotos por terco {ft}', 'C4 (211, 214, 215, 217: videos so no fim)')
    else: add('A9', min(tercos) >= 1, 'Distribuicao: >= 1 video de pessoa em cada terco', f'videos por terco {tercos} / fotos por terco {ft}', 'C4', alerta=True)
    # A10 repeticao dentro do video e no lote
    cont = {}
    for t in tk: cont[t[2]] = cont.get(t[2], 0) + 1
    rep = [f'{k} x{c}' for k, c in cont.items() if c > 1]
    add('A10', not rep, 'Nenhum take repetido no proprio video', ', '.join(rep[:4]) or 'nenhum', 'C6')
    meus = {t[2] for t in tk if t[3] != 'anim'}; cruz = []   # (Opus 14/11) animacao = MODELO renderizado com texto/mapa do proprio video; repeticao de estilo nao e take repetido
    for o in lote(n):
        to, _ = takes(o); c = meus & {t[2] for t in to if t[3] != 'anim'}
        if c: cruz.append(f'real{o}: {", ".join(sorted(c)[:3])}' + ('...' if len(c) > 3 else ''))
    _mx = max([len(meus & {t[2] for t in takes(o)[0] if t[3] != 'anim'}) for o in lote(n)] or [0])   # (Opus 14/11) REGRAS_DE_OURO 4: >= 3 iguais bloqueia, 1-2 = alerta
    add('A11', not cruz, 'Nenhum take/foto igual a outro video do lote (+-14)', ' | '.join(cruz[:4]) or 'nenhum', 'C6 (cidades_326677 em 204/206/209/210)', alerta=False)   # (usuario 13/11: LIM_REP=1 no portao) qualquer take repetido no lote = FALHA
    # A12/A13 imagem: congelado, escuro, flash
    fz, bk = video_metricas(v)
    add('A12', not fz, f'Nada congelado >= {FREEZE_MAX} s (conferir na folha; animacao parada so se ve a olho - M4)', ', '.join(f'{a:.1f}s por {d:.1f}s' for a, d in fz[:4]) or 'nenhum', 'C7 (208)', alerta=True)
    ext = ''; run = f'{TR}/run_{nome}.txt'
    if os.path.exists(run):
        m = re.search(r"extras: \[(.*?)\]", open(run, encoding='utf-8', errors='ignore').read()); ext = m.group(1).replace("'", '') if m else ''
    add('A13', not bk and 'flash' not in ext, 'Sem tela escura e sem efeito flash', (', '.join(f'escuro {a:.1f}-{b:.1f}s' for a, b in bk[:3]) or 'sem escuro') + (f' | efeitos: {ext}' if ext else ''), 'C10 (proibido flash/escuro)')
    # A14 trilha variada
    tri = trilha_de(n); outros = [o for o in lote(n) if abs(o - n) < TRILHA_JANELA and trilha_de(o) == tri]   # (Opus 14/11) janela de 14 (TRILHA_JANELA): 14 trilhas nao cobrem lote de 49
    add('A14', not outros, 'Trilha diferente dos outros videos do lote', f'{tri}' + (f' tambem em real{", real".join(map(str, outros[:5]))}' if outros else ''), 'C9 (215 "trilha repetida")')
    # A16/A17 (feedback 13/11 noite: 224/219 'fotos tomam o video'; 221 'flashs, videos rapidos piscando')
    pf = pct('foto'); add('A16', pf <= 45, 'Fotos <= 45% do tempo (220 melhor = 39%; 224 ruim = 57%)', f'{pf:.0f}% ({len(fotos)} fotos)', 'G (224, 219)')
    curtos = [t for t in tk if t[1] < 1.2]; add('A17', len(curtos) <= 2, 'Sem flash: takes < 1,2 s <= 2', f'{len(curtos)} curtos' + (' em ' + ', '.join(f'{t[0]:.1f}s' for t in curtos[:5]) if curtos else ''), 'G (221, 232)')
    # A15 hook (relatorio do mapas)
    rel = glob.glob(f'{TR}/relatorio_*_{nome}.txt'); txt = open(rel[0], encoding='utf-8').read() if rel else ''
    if txt: add('A15', not re.search(r'HOOK: o rosto', txt) and 'JA USADO' not in txt, 'Relatorio do montador sem HOOK errado e sem JA USADO', 'limpo' if not re.search(r'HOOK: o rosto|JA USADO', txt) else re.findall(r'(HOOK: o rosto[^|]*|JA USADO[^|]*)', txt)[0][:120], 'C8/C6')
    info.update(takes=len(tk), pessoa_pct=round(pp), broll_pct=round(pb), fotos=len(fotos), efeitos=ext)
    return v, itens, info

def escrever(nome, v, itens, info):
    p = f'{TR}/checklist_{nome}.md'; antigos = {}
    if os.path.exists(p):   # preserva o que o Code ja marcou nos itens manuais
        for l in open(p, encoding='utf-8'):
            m = re.match(r'- \[(x|X| )\] (M\d+)', l)
            if m: antigos[m.group(2)] = l.rstrip('\n')
    q = folha(v, nome) if v else None
    L = [f'# CHECKLIST {nome} ({info.get("modelo", "?")}) - gerado por ferramentas\\checklist_video.py', f'Video: {v} | {info.get("dur")} s | titulo: {", ".join(info.get("titulo", [])) or "?"} | folha: {q}', '',
         '## AUTO (medido; FALHA bloqueia o portao, ALERTA o Code confere e anota)', '| item | status | o que | evidencia | origem (18_RECLAMACOES) |', '|---|---|---|---|---|']
    L += [f'| {c} | {s} | {t} | {e} | {o} |' for c, s, t, e, o in itens]
    L += ['', '## MANUAL (o Code olha a folha qc e marca: "- [x] M1 OK: <evidencia>" ou "- [x] M1 FALHA: <o que> -> CONSERTADO: <como>")', '(item com [ ] ou FALHA sem CONSERTADO = portao BLOQUEIA)']
    L += [antigos.get(c, f'- [ ] {c} {t}  ({o})') for c, t, o in MANUAIS]
    open(p, 'w', encoding='utf-8').write('\n'.join(L) + '\n'); return p

def texto_de(nome):
    """texto proprio (textos/realN.txt) ou transcricao do audio de terceiros (extrair/_audio/realN.json / _orig.json)"""
    if os.path.exists(f'textos/{nome}.txt'): return open(f'textos/{nome}.txt', encoding='utf-8').read()
    for f in (f'extrair/_audio/{nome}.json', f'extrair/_audio/{nome}_orig.json'):
        if os.path.exists(f): return ' '.join(w['w'] for w in json.load(open(f, encoding='utf-8'))['words'])
    return ''

def pre(nome):
    """ANTES de montar (texto pronto, video ainda nao): pessoa do titulo/citadas tem material no banco?"""
    texto = texto_de(nome); tit = pessoas_titulo(nome, texto); cit, fora = nomes_citados(texto); falta = []
    for p in dict.fromkeys(tit + cit + fora):
        nv = sum(len(os.listdir(f'{b}/{p}')) for b in ('banco_novo', 'banco') if os.path.isdir(f'{b}/{p}'))
        nf = sum(1 for v in FOTO_PESSOA.values() if v == p)
        st = 'OK' if nv >= 6 and nf >= 2 else 'FALTA'
        if st == 'FALTA': falta.append(p)
        print(f'  {nome} {p:12s} {"(TITULO)" if p in tit else "        "} videos {nv:4d} | fotos {nf:3d} -> {st}')
    if falta:
        open('extrair/_demanda_atacado.txt', 'a', encoding='utf-8').write(f'{nome}: abastecer {", ".join(falta)} (checklist_video --pre)\n')
        print(f'  {nome}: PRE FALHA -> abastecer em atacado ANTES de montar: {", ".join(falta)} (anotado em extrair\\_demanda_atacado.txt)')
    print(f'  {nome}: lembrete M5 -> conferir fatos/cargos do texto ANTES de gerar a voz')
    return not falta

if __name__ == '__main__':
    if '--pre' in sys.argv:
        ok = [pre(a if a.startswith('real') else f'real{a}') for a in sys.argv[1:] if not a.startswith('--')]
        sys.exit(0 if all(ok) else 13)
    for a in [x for x in sys.argv[1:] if not x.startswith('--')]:
        nome = a if a.startswith('real') else f'real{a}'
        v, itens, info = verificar(nome); p = escrever(nome, v, itens, info)
        f = [c for c, s, *_ in itens if s == 'FALHA']; al = [c for c, s, *_ in itens if s == 'ALERTA']
        print(f'{nome}: {"FALHA " + ",".join(f) if f else "AUTO OK"}' + (f' | alerta {",".join(al)}' if al else '') + f' | {p}')
