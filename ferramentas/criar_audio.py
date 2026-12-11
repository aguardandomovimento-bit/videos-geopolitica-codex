r"""Audio PROPRIO (modelo personagem unico): parte MECANICA do fluxo (o texto quem escreve e o Code, sem chave de API: decisao do usuario 13/11).
  python ferramentas\criar_audio.py pesquisa            -> baixa titulos/resumos dos portais (RSS) para extrair\_noticias_hoje.txt (Code le e escreve textos\realN.txt)
  python ferramentas\criar_audio.py valida realN        -> confere regras do texto (sem numeros, sem sensiveis, tamanho, CTA nao repetido)
  python ferramentas\criar_audio.py voz realN [voz]     -> valida + voz_edge.py (62 s) + confere >= 61 s; voz padrao varia por numero
  python ferramentas\criar_audio.py escolhe            -> melhor materia (personagem com material, sem sensivel, nao usada, personagem nao usado HOJE) + proximo realN
  python ferramentas\criar_audio.py tudo realN [PESSOA|auto] -> voz + montar_personagem + finaliza (trilha) + registra personagem do dia/materia
Regras: .claude\skills\producao-video + PASSAGEM_DA_FAIXA\22_DIRETRIZES_AUDIO_PROPRIO.md"""
import os, sys, re, subprocess, urllib.request, xml.etree.ElementTree as ET, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
FEEDS = {'Gazeta do Povo': 'https://www.gazetadopovo.com.br/feed/rss/', 'Revista Oeste': 'https://revistaoeste.com/feed/', 'Poder360': 'https://www.poder360.com.br/feed/',
         'Agencia Brasil': 'https://agenciabrasil.ebc.com.br/rss/ultimasnoticias/feed.xml', 'Veja': 'https://veja.abril.com.br/feed/', 'Crusoe/O Antagonista': 'https://crusoe.com.br/feed/',
         'Congresso em Foco': 'https://congressoemfoco.uol.com.br/feed/', 'Claudio Dantas': 'https://www.claudiodantas.com.br/feed/'}
SENS_FB = r'bombardei\w*|bombardear\w*|nuclear\w*|at[oô]mic\w*|\bbombas?\b|m[ií]ss[eé]is|m[ií]ssil|ataques? a[eé]re\w*|explos[aãõo]\w*|massacre\w*|genoc[ií]d\w*|atentado\w*|\bmortos?\b|\bmatar\b|armas? qu[ií]mica\w*|guerra\w*|fac[cç][aã]o|facc?[oõ]es'   # (usuario 13/11) palavras que NAO bloqueiam o video, mas o tornam SO-FACEBOOK (TikTok derruba)
SENS = r'elei[cç][aã]o|elei[cç][oõ]es|\btse\b|fraude|\bpreso\b|\bpresa\b|\bditador\w*|oposi[cç][aã]o|golpe|terroris\w*|estupro|assassin\w*|suic[ií]d\w*'
from ranking_banco import NOMES
def pesquisa(dias=3):
    import email.utils, datetime, glob
    sys.path.insert(0, 'ferramentas'); from ranking_banco import ranking
    mat = {p: t for p, t, f in ranking()}; lim = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=dias); itens = []; falhas = []
    for nome, u in FEEDS.items():
        try:
            d = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read().decode('utf-8', 'replace')
            for it in re.findall(r'<item[ >].*?</item>', d, re.S)[:25]:   # regex: RSS quebrado nao derruba
                g = lambda tag: re.sub(r'<!\[CDATA\[|\]\]>', '', (re.search(rf'<{tag}[^>]*>(.*?)</{tag}>', it, re.S) or [None, ''])[1])
                try: dt = email.utils.parsedate_to_datetime(g('pubDate').strip())
                except Exception: continue
                if dt.tzinfo is None: dt = dt.replace(tzinfo=datetime.timezone.utc)
                if dt < lim: continue
                t = html.unescape(g('title')).strip(); ds = re.sub(r'<[^>]+>', '', html.unescape(g('description')))[:240].strip(); itens.append((dt, nome, t, ds))
        except Exception as e: falhas.append(f'{nome} ({str(e)[:40]})')
    itens.sort(key=lambda x: -x[0].timestamp()); out = [f'# Noticias dos ultimos {dias} dias, MAIS RECENTES primeiro (nao citar o veiculo na narracao; evitar [SENSIVEL])']
    for dt, nome, t, ds in itens:
        tx = norm_txt(t + ' ' + ds); ps = [p for p, rx in NOMES.items() if re.search(rx, tx)]; sens = ' [SENSIVEL]' if re.search(SENS, tx, re.I) else ''
        pp = ' | PERSONAGEM: ' + ', '.join(f'{p}({mat.get(p, 0)} takes)' for p in ps) if ps else ''
        out.append(f"- {dt.astimezone().strftime('%d/%m %H:%M')} [{nome}]{sens}{pp} :: {t} | {ds}")
    if falhas: out.append('\nFALHARAM: ' + '; '.join(falhas))
    open('extrair/_noticias_hoje.txt', 'w', encoding='utf-8').write('\n'.join(out)); print('\n'.join(out)[:1800]); print(f'\n{len(itens)} materias; salvo em extrair/_noticias_hoje.txt')
def norm_txt(s):
    import unicodedata; return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
def valida(n):
    f = f'textos/{n}.txt'
    if not os.path.exists(f): sys.exit(f'FALTA {f} (o Code escreve o texto)')
    t = open(f, encoding='utf-8').read().strip(); erros = []
    if re.search(r'\d', t): erros.append('tem NUMERO (escrever por extenso ou tirar)')
    # (Opus 14/11, usuario: "melhorar o gancho, resultado ainda esta fraco") GANCHO: 1a frase curta e sem abrir descrevendo cargo/perfil (PASSAGEM_DA_FAIXA\22, secao GANCHO)
    f1 = re.split(r'(?<=[.!?])\s', t, 1)[0]; _pf = len(f1.split())
    if _pf > 14: erros.append(f'GANCHO FRACO: 1a frase com {_pf} palavras (max 14): curta, com nome + conflito/surpresa/pergunta')
    if re.match(r'^(O|A|Os|As)\s+(ex-)?(ministr[oa]|governador[a]?|senador[a]?|deputad[oa]|vice-presidente|presidente|primeira-dama|ex-presidente)\b', f1, re.I) or \
       re.search(r'\b(tem um (estilo|jeito|perfil)|e um dos nomes|é um dos nomes|é uma das|e uma das|virou uma das vozes|virou uma figura|continua sendo um nome)\b', f1, re.I):
        erros.append('GANCHO FRACO: 1a frase descreve cargo/perfil (proibido); abrir com conflito, surpresa ou consequencia')
    m = re.findall(SENS, t, re.I)
    if m: erros.append('palavra sensivel: ' + ', '.join(sorted(set(x if isinstance(x, str) else '' for x in m))))
    fb = sorted({x.lower() for x in re.findall(SENS_FB, t, re.I)})
    if fb: print('AVISO SO-FACEBOOK: palavras que o TikTok derruba:', ', '.join(fb), flush=True); open(f'extrair/_fb_palavras_{n}.txt', 'w', encoding='utf-8').write(','.join(fb))
    if len(t) < 900: erros.append(f'curto ({len(t)} chars; ~940-1000 cobre 62 s)')
    if len(t) > 1250: erros.append(f'longo ({len(t)} chars)')
    ult = t.split('.')[-2:] if '.' in t else [t]; cta = ' '.join(ult).strip()[-160:]; cu = 'ferramentas/cta_usados.txt'
    if os.path.exists(cu) and any(cta.lower()[:60] and cta.lower()[:60] in l.lower() for l in open(cu, encoding='utf-8', errors='ignore').read().split('\n') if l.strip()): erros.append('CTA REPETIDO (ver cta_usados.txt)')
    if erros: print('TEXTO REPROVADO:', *erros, sep='\n - '); sys.exit(2)
    print(f'texto ok ({len(t)} chars)'); return cta
def folga(n, s=0.5):   # (Opus 14/11) 0,5 s de silencio no fim do mp3: video nao termina colado na ultima silaba (A2 falhou em 244/251)
    a = f'audios/{n}.mp3'; t = a[:-4] + '_pad.mp3'
    if subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', a, '-af', f'apad=pad_dur={s}', '-c:a', 'libmp3lame', '-q:a', '2', t]).returncode == 0: os.replace(t, a)
def voz(n, v=None):
    cta = valida(n); vozes = ['pt-BR-AntonioNeural', 'pt-BR-FranciscaNeural', 'pt-BR-ThalitaMultilingualNeural']   # SO portugues DO BRASIL (usuario 13/11: pt-PT no real234 foi erro)
    vozes += ['piper-faber', 'piper-cadu', 'piper-jeff', 'piper-edresson']   # (usuario 14/11) VARIAR narradores gratis p/ testar quais dao mais views (3 Edge + 4 Piper offline, todos pt-BR)
    v = v or vozes[int(re.sub(r'\D', '', n) or 0) % len(vozes)]; print('voz:', v, flush=True)
    open('extrair/voz_por_video.csv', 'a', encoding='utf-8').write(n + ';' + v + ';' + __import__('time').strftime('%d/%m/%Y') + chr(10))   # cruzar com views depois
    r = subprocess.run([PY, '-u', 'ferramentas/voz_edge.py', n, v, '62'], capture_output=True, text=True, encoding='utf-8', errors='replace'); print((r.stdout + r.stderr)[-400:])
    if r.returncode: sys.exit('voz_edge falhou')
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audios/{n}.mp3'], capture_output=True, text=True).stdout.strip() or 0)
    print(f'audio {d:.1f}s');
    for alvo in ('64', '66'):   # (Opus 14/11) calibracao da voz erra ~1 s (248: 60.5 s, 250: 61.0 s): refaz com alvo maior antes de reprovar
        if d >= 61.2: break
        r = subprocess.run([PY, '-u', 'ferramentas/voz_edge.py', n, v, alvo], capture_output=True, text=True, encoding='utf-8', errors='replace'); print((r.stdout + r.stderr)[-200:])
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audios/{n}.mp3'], capture_output=True, text=True).stdout.strip() or 0); print(f'audio (alvo {alvo}) {d:.1f}s')
    if d < 61: sys.exit(f'AUDIO CURTO ({d:.1f}s < 61): alongar o texto')
    folga(n)
    open('ferramentas/cta_usados.txt', 'a', encoding='utf-8').write('\n' + cta)
import json, datetime, glob
HOJE = datetime.date.today().isoformat(); REGD = 'extrair/personagens_do_dia.json'; REGN = 'extrair/noticias_usadas.txt'; ESC = 'extrair/_escolha_atual.json'
def _j(f, d):
    try: return json.load(open(f, encoding='utf-8'))
    except Exception: return d
def proximo_n():
    ns = [int(m.group(1)) for f in glob.glob('audios/real*.mp3') for m in [re.match(r'.*real(\d+)', os.path.basename(f))] if m]
    ns += [int(m.group(1)) for f in glob.glob('extrair/postar/v3_real*.mp4') for m in [re.search(r'real(\d+)', f)] if m]
    return max(ns) + 1
def cota(p):   # (usuario 14/11) cota diaria proporcional ao banco: 1 + takes//100 (trump 5, lula 4...)
    try:
        from ranking_banco import ranking
        return 1 + dict((a, b) for a, b, c in ranking()).get(p, 0) // 100
    except Exception: return 1
def cheio(lst): return {p for p in set(lst) if lst.count(p) >= cota(p)}
def escolhe(top=5):
    f = 'extrair/_noticias_hoje.txt'
    if not os.path.exists(f) or (datetime.datetime.now().timestamp() - os.path.getmtime(f)) > 7200: pesquisa()
    usadas = set(open(REGN, encoding='utf-8').read().split('\n')) if os.path.exists(REGN) else set(); do_dia = cheio(_j(REGD, {}).get(HOJE, []))
    sys.path.insert(0, 'ferramentas'); from ranking_banco import ranking
    mat = {p: t for p, t, fo in ranking()}; cand = []
    for k, l in enumerate(open(f, encoding='utf-8').read().split('\n')):
        if not l.startswith('- ') or '[SENSIVEL]' in l or 'PERSONAGEM:' not in l: continue
        tit = l.split(' :: ', 1)[1].split(' | ')[0].strip()
        if tit in usadas: continue
        ps = [x.split('(')[0] for x in re.findall(r'(\w+)\(\d+ takes\)', l.split('PERSONAGEM:')[1].split(' :: ')[0]) for x in [x]]
        ps = [x for x in re.findall(r'(\w+)\(\d+ takes\)', l.split('PERSONAGEM:')[1].split(' :: ')[0])]
        ps = [x for x in ps if x not in do_dia and mat.get(x, 0) >= 40]
        if not ps: continue
        pr = max(ps, key=lambda x: mat[x]); cand.append((mat[pr] - 2 * k, pr, tit, l))   # material alto + recencia (linhas do topo = mais recentes)
    cand.sort(key=lambda x: -x[0]); n = proximo_n()
    if not cand: sys.exit('SEM MATERIA elegivel (personagem com >= 40 takes, sem sensivel, nao usada, personagem nao usado hoje). Rode pesquisa de novo ou alimente as pastas.')
    for sc, pr, tit, l in cand[:top]: print(f'{pr} ({mat[pr]} takes) :: {tit}')
    json.dump({'n': n, 'pessoa': cand[0][1], 'titulo': cand[0][2], 'linha': cand[0][3]}, open(ESC, 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'\nESCOLHIDA: real{n} / {cand[0][1]} / {cand[0][2]}\n(Code: escrever textos/real{n}.txt sobre esta materia; depois: criar_audio.py tudo real{n} {cand[0][1]})')
def registra(n, pessoa):
    d = _j(REGD, {}); d.setdefault(HOJE, []); d[HOJE] = sorted(d[HOJE] + [pessoa]); json.dump(d, open(REGD, 'w', encoding='utf-8'))
    e = _j(ESC, {})
    if e.get('n') == int(re.sub(r'\D', '', n)) or e.get('pessoa') == pessoa: open(REGN, 'a', encoding='utf-8').write(e.get('titulo', '') + '\n')
def tudo(n, pessoa):
    if pessoa == 'auto': pessoa = _j(ESC, {}).get('pessoa') or sys.exit('PESSOA=auto precisa de escolhe antes')
    if pessoa in cheio(_j(REGD, {}).get(HOJE, [])) and os.environ.get('FORCE') != '1': sys.exit(f'{pessoa} ATINGIU A COTA DO DIA (proporcional ao banco); escolha outro ou FORCE=1')
    voz(n); r = subprocess.run([PY, '-u', 'ferramentas/montar_personagem.py', n, pessoa])
    if r.returncode: sys.exit(r.returncode)
    num = re.sub(r'\D', '', n); r = subprocess.run([PY, '-u', 'ferramentas/finaliza.py', num])   # intro pop + trilha sonora (nao repete no lote)
    if r.returncode: print('ALERTA: finaliza.py falhou (sem trilha); ver saida acima')
    _fbp = f'extrair/_fb_palavras_{n}.txt'
    if os.path.exists(_fbp):
        _w = open(_fbp, encoding='utf-8').read(); _sf = 'extrair/_so_facebook.txt'; _cur = open(_sf).read().split() if os.path.exists(_sf) else []
        if n not in _cur: open(_sf, 'a').write(n + chr(10))
        print(f'*** RESSALVA: {n} SO FACEBOOK (nao usar no TikTok). Palavras sensiveis: {_w}. Resumo: personagem {pessoa}; texto em textos/{n}.txt ***')
    registra(n, pessoa); print(f'VIDEO PRONTO: extrair/postar/v3_{n}.mp4 | personagem {pessoa} registrado hoje | proximo: checklist_video.py {n} + olhar qc + entrega_pda.py (so com ordem)')
a = sys.argv[1:]
if not a: sys.exit(__doc__)
if a[0] == 'pesquisa': pesquisa()
elif a[0] == 'escolhe': escolhe()
elif a[0] == 'valida': valida(a[1])
elif a[0] == 'voz': voz(a[1], a[2] if len(a) > 2 else None)
elif a[0] == 'tudo': tudo(a[1], a[2] if len(a) > 2 else 'auto')
