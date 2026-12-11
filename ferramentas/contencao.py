r"""A CONTENCAO (nivel 4, PASSAGEM_DA_FAIXA\HIERARQUIA_DO_FLUXO.md): protege o conteudo contra queda nas redes e GERE O GIRO DO BANCO.
REGRA DE OURO: NAO trava a producao, NAO barra, NAO refaz video. So SINALIZA (flags enxutas), REGISTRA (extrair\_feedback_erros.csv, modelo 'contencao') e passa ao Code de plantao -> usuario.
uso (venv-whisper):
  python ferramentas\contencao.py video realN [realM ...]   flags de UM video: palavras sensiveis, saturacao do audio, transicoes distintas, distribuicao, repeticao de fonte com outros videos do mesmo personagem
  python ferramentas\contencao.py dia [horas=24]            giro do banco: atualiza extrair\_uso_banco.csv (video;pessoa;pasta;arquivo;tipo), mais/menos usados, concentracao de audios por personagem, ESGOTAMENTO, e o PEDIDO de audios ao usuario
Limites (env): CT_SAT=3 (audios com o mesmo conteudo p/ flag), CT_FONTE=3 (videos do mesmo personagem com a mesma fonte), CT_CONC=0.30 (fatia de um personagem no dia), CT_POUCOS=25 (takes inusitados p/ alerta de esgotamento)."""
import os, sys, re, json, csv, glob, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
SAT = int(os.environ.get('CT_SAT', '3')); FONTE = int(os.environ.get('CT_FONTE', '3')); CONC = float(os.environ.get('CT_CONC', '0.30')); POUCOS = int(os.environ.get('CT_POUCOS', '25'))
USO = 'extrair/_uso_banco.csv'
try:
    import importlib.util
    spec = importlib.util.spec_from_file_location('criar_audio_sens', 'ferramentas/criar_audio.py')
    _src = open('ferramentas/criar_audio.py', encoding='utf-8', errors='ignore').read()
    SENS = re.search(r"^SENS = r'(.*?)'", _src, re.M).group(1); SENS_FB = re.search(r"^SENS_FB = r'(.*?)'", _src, re.M).group(1)
except Exception:
    SENS = r'elei[cç][aã]o|elei[cç][oõ]es|\btse\b|fraude|golpe|terroris\w*'; SENS_FB = r'guerra\w*|fac[cç][aã]o|facc?[oõ]es'
EXT = r'[\w\-.]+?\.(?:mp4|jpg|jpeg|png)'

def log(nome):
    f = f'extrair/_trabalho/{nome}_log.txt'
    if not os.path.exists(f): return None, []
    L = open(f, encoding='utf-8', errors='ignore').read().split('\n')
    try: meta = json.loads(L[0])
    except Exception: meta = {}
    return meta, [l for l in L[1:] if l.strip()]

def arquivos(linhas):
    out = []
    for l in linhas:
        p = l.split(' ', 2)
        if len(p) < 3: continue
        for a in re.findall(EXT, p[2]):
            out.append((p[1], a))
    return out

def fonte(a):
    b = re.sub(r'^(ant_|_up-)', '', a); return re.sub(r'(_t\d+|_\d{2,4})?\.(mp4|jpg|jpeg|png)$', '', b)

def texto(nome):
    f = f'extrair/_audio/{nome}.json'
    if not os.path.exists(f): return ''
    try: d = json.load(open(f, encoding='utf-8')); return ' '.join(w.get('w', '') for w in d.get('words', []))
    except Exception: return ''

def chave_audio(nome):
    t = re.sub(r'[^a-z0-9 ]', '', texto(nome).lower()).split()
    return ' '.join(t[:14]) if len(t) >= 8 else None

def video(nome):
    flags = []
    meta, linhas = log(nome)
    t = texto(nome)
    # 1 palavras sensiveis (pente fino; nao barra)
    s1 = sorted(set(m.group(0).lower() for m in re.finditer(SENS, t, re.I))); s2 = sorted(set(m.group(0).lower() for m in re.finditer(SENS_FB, t, re.I)))
    if s1: flags.append(('SENSIVEL TIKTOK', 'compensa deixar passar? palavras: ' + ', '.join(s1)))
    if s2: flags.append(('SENSIVEL SO_FACEBOOK', 'TikTok costuma derrubar: ' + ', '.join(s2)))
    # 1b CAUDA DO TIKTOK (usuario 17/11: INADMISSIVEL sair com a vinheta/'pururu' ou o nome da pagina no final): audio com mais de 1,0 s depois da ultima palavra
    try:
        import subprocess as _sp
        _d = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8')); _u = _d['words'][-1]['e']
        _dur = float(_sp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audios/{nome}.mp3'], capture_output=True, text=True).stdout.strip() or 0)
        if _dur - _u > 1.0: flags.append(('CAUDA TIKTOK', f'audio tem {_dur - _u:.1f} s depois da ultima palavra ({_u:.1f} s): vinheta/nome da pagina no final. Cortar (Estica: audio_original.py N@{_u:.2f})'))
        if re.search(r'@|acompanhe', ' '.join(w['w'] for w in _d['words'] if w['e'] >= _u - 4.5), re.I): flags.append(('CAUDA TIKTOK', 'nome de pagina/chamada de rival falada no fim do audio'))
    except Exception: pass
    # 2 saturacao do audio (mesmo conteudo em varios realN)
    k = chave_audio(nome)
    if k:
        n = sum(1 for f in glob.glob('extrair/_audio/real*.json') if not f.endswith('_orig.json') and not f.endswith('_cta.json') and chave_audio(os.path.basename(f)[:-5]) == k)
        if n >= SAT: flags.append(('SATURACAO AUDIO', f'mesmo conteudo em {n} audios/videos (limite {SAT})'))
    # 3 transicoes distintas
    tr = meta.get('transicoes')
    if tr is None: flags.append(('TRANSICOES', 'sem registro no log (video anterior a 17/11): conferir na folha'))
    else:
        if len(set(tr)) < len(tr): flags.append(('TRANSICOES', f'{len(tr)} cortes e so {len(set(tr))} transicoes diferentes (regra: todas diferentes)'))
        if any(a == b for a, b in zip(tr, tr[1:])): flags.append(('TRANSICOES', 'mesma transicao em sequencia'))
        if tr.count('fade') > 2: flags.append(('TRANSICOES', 'fade em excesso (fallback do xfade): ' + str(tr.count('fade'))))
    # 4 distribuicao
    lay = meta.get('layout', '')
    if lay:
        c = {x: lay.count(x) for x in 'VABF'}; n = max(1, len(lay))
        if c['V'] < 12: flags.append(('DISTRIBUICAO', f'poucos takes de personagem ({c["V"]} de {n}; alvo ~15)'))
        if c['F'] < 4: flags.append(('DISTRIBUICAO', f'poucas fotos ({c["F"]}; alvo 5)'))
        if c['B'] < 4: flags.append(('DISTRIBUICAO', f'pouco b-roll/variacao ({c["B"]}; alvo 5)'))
        if c['A'] < 4: flags.append(('DISTRIBUICAO', f'poucas animacoes ({c["A"]})'))
        if c['V'] / n > 0.65: flags.append(('DISTRIBUICAO', 'video quase todo de personagem (misturar mais)'))
    # 5 repeticao de FONTE com outros videos do mesmo personagem (ultimos 2 dias)
    if meta.get('pessoa'):
        minhas = {fonte(a) for _, a in arquivos(linhas) if re.search(r'\.(mp4)$', a)}
        outros = {}
        for lf in glob.glob('extrair/_trabalho/real*_log.txt'):
            n2 = os.path.basename(lf)[:-8]
            if n2 == nome or time.time() - os.path.getmtime(lf) > 48 * 3600: continue
            m2, l2 = log(n2)
            if m2.get('pessoa') != meta['pessoa']: continue
            for f in {fonte(a) for _, a in arquivos(l2) if a.endswith('.mp4')} & minhas: outros.setdefault(f, set()).add(n2)
        for f, vs in outros.items():
            if len(vs) + 1 >= FONTE: flags.append(('FONTE REPETIDA', f'{f} aparece em {len(vs) + 1} videos de {meta["pessoa"]} ({", ".join(sorted(vs))})'))
    try:
        import nicho as _nc; _n, _sc = _nc.classifica(nome)
        flags.append(('NICHO', f'{_nc.NICHOS[_n]} {_sc} -> conta: ' + ', '.join(_nc.contas(_n))))
    except Exception: pass
    flags.append(('MANUAL', 'seta do CTA, legenda, hook/split, sync e b-roll: olhar a folha (qc_/folha_)'))
    return flags

def registra(nome, flags):
    import vapor_folha as vf
    rows = [r for r in vf.le() if not (r['video'] == nome and r['modelo'] == 'contencao')]
    rows += [dict(data=time.strftime('%Y-%m-%d'), video=nome, modelo='contencao', tipo=t, detalhe=d[:200], status='PENDENTE') for t, d in flags if t != 'MANUAL']
    vf.grava(rows)

def banco_pastas():
    m = {}
    for raiz in ('banco_novo', 'banco'):
        for f in glob.glob(f'{raiz}/*/*.mp4') + glob.glob(f'{raiz}/*/*.jpg') + glob.glob(f'{raiz}/_fotos/*.jpg'):
            m.setdefault(os.path.basename(f), os.path.basename(os.path.dirname(f)))
    return m

def dia(horas):
    pas = banco_pastas()
    rows = []; vids = []
    for lf in sorted(glob.glob('extrair/_trabalho/real*_log.txt')):
        n = os.path.basename(lf)[:-8]; meta, ls = log(n)
        for tipo, a in arquivos(ls): rows.append((n, meta.get('pessoa', ''), pas.get(a, '?'), a, tipo))
        if time.time() - os.path.getmtime(lf) <= horas * 3600: vids.append((n, meta.get('pessoa', '?')))
    with open(USO, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';'); w.writerow(['video', 'pessoa', 'pasta', 'arquivo', 'tipo']); w.writerows(rows)
    L = [f'GIRO DO BANCO (ultimas {horas:g} h): {len(vids)} videos | registro de uso: {USO} ({len(rows)} usos)']
    por = {}
    for n, p in vids: por[p] = por.get(p, 0) + 1
    tot = max(1, len(vids))
    top = sorted(por.items(), key=lambda x: -x[1])
    L.append('MAIS USADOS: ' + ', '.join(f'{p} {c}' for p, c in top[:6]))
    for p, c in top:
        if c / tot >= CONC and c >= 4: L.append(f'FLAG CONCENTRACAO: {p} = {c} de {tot} videos ({100 * c // tot}%). Nao da para variar: traga audios de OUTROS personagens ou o Aviaozinho amplia o banco.')
    # esgotamento e personagens pouco usados: takes da pasta nunca usados
    usados = {a for _, _, _, a, _ in rows}
    pastas = {}
    for a, p in pas.items():
        if a.endswith('.mp4') and not p.startswith('_') and '_zi' not in a: pastas.setdefault(p, [0, 0]); pastas[p][0] += 1; pastas[p][1] += a in usados
    try:
        import ranking_banco; PERS = set(ranking_banco.PERSONAGENS)
    except Exception: PERS = set(por)
    esg = sorted((pastas[p][0] - pastas[p][1], p) for p in pastas if p in por and p in PERS)
    for livres, p in esg:
        if livres < POUCOS: L.append(f'FLAG ESGOTAMENTO: {p}: so {livres} takes ineditos de {pastas[p][0]}. Vou ter que repetir; mande audios de outros personagens ou amplie o banco.')
    folga = sorted(((pastas[p][0] - pastas[p][1]), p) for p in pastas if p in PERS and pastas[p][0] >= 40 and p not in por)[::-1]
    if folga: L.append('PEDIDO DE AUDIOS (personagens com banco GRANDE e pouco usado): ' + ', '.join(f'{p} ({c} ineditos)' for c, p in folga[:10]))
    txt = '\n'.join(L); open('extrair/_giro_banco.txt', 'w', encoding='utf-8').write(txt + '\n'); print(txt)

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'video':
        for n in a[1:]:
            fl = video(n); registra(n, fl)
            print(f'CONTENCAO {n}: ' + (f'{len(fl) - 1} flags' if len(fl) > 1 else 'sem flags automaticas'))
            for t, d in fl: print(f' - [{t}] {d}')
    elif a and a[0] == 'dia': dia(float(a[1]) if len(a) > 1 else 24)
    else: print(__doc__)
