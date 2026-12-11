r"""(15/11, usuario: 'monta um piloto com o audio desse video e joga num novo script: desenho') MODELO DESENHO = video 100% animado (cartoon + infografico),
estilo da referencia @narradex (https://vt.tiktok.com/ZSpqyhVVD/). Audio de terceiros DO JEITO QUE VEM.
uso: python ferramentas\desenho.py <audio_ou_video> <nome> [pessoa]
  1) transcreve (transcrever.py, palavras com tempo)  2) PLANO de cenas pelas palavras (tipo de cena por palavra-chave; numero/carimbo entram NA PALAVRA)
  3) render Remotion 'Desenho' (animacoes\src\Desenho.tsx)  4) junta o audio original  5) folha de quadros (folha_<nome>.jpg)
Saida: extrair\_trabalho\desenho\<nome>.mp4 (+ <nome>_plano.json para conferir/ajustar; PLANO=<json> usa um plano editado a mao).
Tipos de cena: palco (personagem no palco c/ telao), multidao (povo some = SUMIU), pix (celular), meta (barra de meta), grade (pontos = pessoas/votos),
predio (partido manda dinheiro p/ caixa), dinheiro, documento, casa (cidadao com duvida/celular/papel), planalto (personagem no governo), cta (enquete)."""
import os, sys, json, re, subprocess, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
ent, nome = sys.argv[1], sys.argv[2]; pessoa = sys.argv[3] if len(sys.argv) > 3 else ''
W = os.path.join('extrair', '_trabalho', 'desenho'); os.makedirs(W, exist_ok=True)
VPY = os.path.join('ferramentas', '.venv-whisper', 'Scripts', 'python.exe')

def sem_acento(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
def limpo(s): return re.sub(r'[^\w%$]', '', sem_acento(s))

# ---------------- 1) transcricao ----------------
stem = os.path.splitext(os.path.basename(ent))[0]; js = f'extrair/_audio/{stem}.json'
if not os.path.exists(js): subprocess.run([VPY, 'ferramentas/transcrever.py', ent], check=True)
T = json.load(open(js, encoding='utf-8')); DUR = T['q']['duracao']

# ---------------- normaliza palavras (erros tipicos do whisper) ----------------
FIX = {'piques': 'PIX', 'pics': 'PIX', 'pix': 'PIX', 'monday': 'mandei', 'mande': 'mandei'}
P = []
for w in T['words']:
    x = w['w'].strip()
    if not x: continue
    k = limpo(x); pont = x[-1] if x[-1] in '.,?!' else ''
    if k in FIX: x = FIX[k] + pont
    if P and P[-1]['w'] in ('R', 'R$') and x.startswith('$'): P[-1]['w'] = 'R$' + x[1:]; P[-1]['e'] = w['e']; continue
    if P and re.match(r'^[.,]\d', x) and re.search(r'\d', P[-1]['w']):   # ,00 / .300 juntam no numero anterior (sem repetir)
        frag = x.rstrip('.,?!');
        if not P[-1]['w'].rstrip('.,?!').endswith(frag): P[-1]['w'] = P[-1]['w'].rstrip('.,') + frag
        P[-1]['w'] = P[-1]['w'].rstrip('.,?!') + pont; P[-1]['e'] = w['e']; continue
    if P and x.startswith('%') and re.search(r'\d', P[-1]['w']): P[-1]['w'] = P[-1]['w'].rstrip('.,') + x; P[-1]['e'] = w['e']; continue
    P.append({'w': x, 's': w['s'], 'e': w['e']})
for p in P: p['k'] = limpo(p['w']); p['fim'] = p['w'][-1] if p['w'][-1] in '.?!,' else ''
TEXTO = ' '.join(p['k'] for p in P)

if not pessoa:
    cont = {n: TEXTO.count(n) for n in ('lula', 'bolsonaro', 'moraes', 'trump', 'nikolas')}; pessoa = max(cont, key=cont.get) if max(cont.values()) else 'politico'
COR = {'lula': '#d32f2f', 'bolsonaro': '#2e9e4f', 'nikolas': '#2e9e4f'}.get(pessoa, '#3f6fd8')
SIGLA = {'lula': 'PT', 'bolsonaro': 'PL', 'nikolas': 'PL'}.get(pessoa, pessoa.upper()[:8])
MASCOTE = 'vaca' if 'vaquinha' in TEXTO else ''

# ---------------- legendas (ate 3 palavras / 16 letras) ----------------
VERM = {'vaquinha', 'pix', 'exercito', 'sumiu', 'dividas', 'conta', 'nenhum', 'nem', 'imposto', 'fundo', 'caixa', 'proprio', 'meta', 'corrupcao', 'escandalo'}
def cor(p): return '#ffd400' if re.search(r'\d', p['w']) else ('#ff4d4d' if p['k'] in VERM else None)
LEG = []; cur = []
for i, p in enumerate(P):
    cur.append(p)
    if len(cur) == 3 or sum(len(q['w']) for q in cur) >= 14 or p['fim'] in ('.', '?', '!') or i == len(P) - 1: LEG.append(cur); cur = []
legendas = []
for j, g in enumerate(LEG):
    fim = LEG[j + 1][0]['s'] if j + 1 < len(LEG) else min(DUR, g[-1]['e'] + 0.6)
    legendas.append({'s': g[0]['s'], 'e': max(fim, g[0]['s'] + 0.2), 'p': [{'w': q['w'].upper().rstrip('.,!'), 'cor': cor(q)} for q in g]})

# ---------------- segmentos (frases; frase longa quebra na virgula) ----------------
frases = []; cur = []
for p in P:
    cur.append(p)
    if p['fim'] in ('.', '?', '!'): frases.append(cur); cur = []
if cur: frases.append(cur)
SEG = []
for f in frases:
    if f[-1]['e'] - f[0]['s'] <= 7: SEG.append(f); continue
    sub = []
    for p in f:
        sub.append(p)
        if p['fim'] == ',' and sub[-1]['e'] - sub[0]['s'] > 2.2: SEG.append(sub); sub = []
    if sub: SEG.append(sub)
GATILHO = {'vaquinha', 'pix', 'meta', 'exercito', 'povo', 'milhoes', 'dinheiro'}   # gancho curto: o palco do personagem vai so ate a 1a palavra-chave (>= 1,8 s)
if SEG and SEG[0][-1]['e'] - SEG[0][0]['s'] > 3.5:
    k = next((j for j, p in enumerate(SEG[0]) if p['k'] in GATILHO and p['s'] - SEG[0][0]['s'] >= 1.8), None)
    if k: k = k - 1 if k > 0 and SEG[0][k - 1]['k'] in ('fez', 'pediu', 'uma', 'um', 'de') else k; SEG[0:1] = [SEG[0][:k], SEG[0][k:]]

UNID = {'mil', 'milhao', 'milhoes', 'bilhao', 'bilhoes', 'trilhoes'}; NOMES = {'pessoas', 'votos', 'eleitores', 'reais', 'dolares'}
def numero(seg):
    for i, p in enumerate(seg):
        if re.search(r'\d', p['w']):
            txt = p['w'].rstrip('.,?!').replace('R$', 'R$ '); j = i + 1
            if i > 0 and seg[i - 1]['k'] in ('umas', 'uns', 'cerca', 'quase') and not (i + 1 < len(seg) and seg[i + 1]['k'] in UNID): txt = txt.replace('R$ ', '')   # whisper poe R$ em contagem
            while j < len(seg) and j <= i + 4:
                k = seg[j]['k']
                if k in UNID: txt += ' ' + seg[j]['w'].rstrip('.,?!')
                elif k == 'de' and j + 1 < len(seg) and seg[j + 1]['k'] in NOMES: txt += ' DE ' + seg[j + 1]['w'].rstrip('.,?!'); j += 1
                elif k in NOMES: txt += ' ' + seg[j]['w'].rstrip('.,?!')
                elif k == 'e' and j + 1 < len(seg) and re.search(r'\d', seg[j + 1]['w']): txt += ' E ' + seg[j + 1]['w'].rstrip('.,?!'); j += 1
                else: break
                j += 1
            return txt.upper(), p['s']
    return None, None
def tem(seg, *ks): return any(p['k'] in ks for p in seg)
def tipo(seg, ant):
    if tem(seg, 'comenta', 'comente'): return 'cta'
    if tem(seg, 'sumiu', 'sumiram', 'desapareceu') and (tem(seg, 'povo', 'exercito', 'eleitores', 'militancia', 'apoiadores') or ant == 'multidao'): return 'multidao'
    if tem(seg, 'pix', 'vaquinha', 'doacao', 'doar') and tem(seg, 'voce', 'seu'): return 'casa_cel'
    if tem(seg, 'administrar', 'governar', 'governo'): return 'planalto'
    if numero(seg)[0] and tem(seg, 'cada', 'votos'): return 'grade'
    if tem(seg, 'pix', 'vaquinha', 'doacao', 'doar', 'doacoes'): return 'casa_cel' if tem(seg, 'voce', 'seu') else 'pix'
    if tem(seg, 'meta') or any('%' in p['w'] for p in seg): return 'meta'
    if numero(seg)[0] and tem(seg, 'pessoas', 'eleitores', 'votos', 'cada'): return 'grade'
    if tem(seg, 'povo', 'exercito', 'eleitores', 'militantes', 'apoiadores', 'multidao'): return 'multidao'
    if tem(seg, 'caixa', 'direcao', 'diretorio', 'partido') and numero(seg)[0]: return 'predio'
    if tem(seg, 'milhoes', 'milhao', 'bilhoes', 'dinheiro', 'fundo', 'imposto', 'reais', 'verba'): return 'dinheiro'
    if tem(seg, 'dividas', 'levantamento', 'tse', 'dados', 'documento', 'relatorio', 'pesquisa'): return 'casa_papel' if seg[-1]['fim'] == '?' or tem(seg, 'segundo') else 'documento'
    if seg[-1]['fim'] == '?' or tem(seg, 'voce', 'pois', 'sabe'): return 'casa'
    if tem(seg, 'pais', 'governo', 'administrar', 'brasil', 'planalto'): return 'planalto'
    return 'palco'
FRACAS = {'que', 'seu', 'sua', 'a', 'o', 'as', 'os', 'de', 'da', 'do', 'e', 'era', 'para', 'la', 'um', 'uma', 'mas', 'com', 'no', 'na', 'ia', 'essa', 'esse', 'mesma', 'mesmo', 'ja', 'isso', 'e'}
CHAVE = {'exercito', 'meta', 'vaquinha', 'pix', 'conta', 'campanha', 'eleicao', 'dividas', 'fundo', 'caixa', 'imposto', 'governo', 'pais', 'votos', 'povo', 'eleitores'}
def tag(seg):
    perg = seg[-1]['fim'] == '?' and len(seg) <= 6
    if perg: return ' '.join(p['w'].rstrip('.,!') for p in seg).upper()
    for j, p in enumerate(seg):   # frase-chave: 'EXERCITO DE ELEITORES', 'FUNDO ELEITORAL'
        if p['k'] in CHAVE and p['k'] not in ('votos',):
            ws = [p['w']]
            if j + 2 < len(seg) and seg[j + 1]['k'] in ('de', 'da', 'do') and not re.search(r'\d', seg[j + 2]['w']): ws += [seg[j + 1]['w'], seg[j + 2]['w']]
            elif j + 1 < len(seg) and seg[j + 1]['k'] not in FRACAS and not re.search(r'\d', seg[j + 1]['w']) and len(seg[j + 1]['k']) > 3: ws.append(seg[j + 1]['w'])
            pre = []; i = j - 1   # verbo/preposicao antes: 'FAZ A CONTA', 'DEPOIS DA ELEICAO', 'ADMINISTRAR UM PAIS'
            while i >= 0 and len(pre) < 4 - len(ws) and not re.search(r'\d', seg[i]['w']) and (seg[i]['k'] in FRACAS or len(seg[i]['k']) > 2) and seg[i]['fim'] not in ('.', '?', '!', ','):
                pre.insert(0, seg[i]['w'])
                if seg[i]['k'] not in FRACAS: break
                i -= 1
            if pre and limpo(pre[0]) in FRACAS: pre = pre[-1:] if limpo(pre[-1]) in ('a', 'o') else []
            ws = pre + ws
            return ' '.join(w.rstrip('.,!?') for w in ws).upper()
    ws = []
    for p in seg:
        if re.search(r'\d', p['w']) or len(ws) == 4: break
        ws.append(p['w'].rstrip('.,!'))
    while len(ws) > 2 and limpo(ws[-1]) in FRACAS: ws.pop()
    return ' '.join(ws).upper().rstrip(',')

cenas = []
for i, seg in enumerate(SEG):
    tp = 'palco' if i == 0 else tipo(seg, cenas[-1]['tipo'] if cenas else '')
    n, tn = numero(seg); c = {'s': seg[0]['s'] if cenas else 0.0, 'tipo': tp, 'tag': tag(seg), 'pessoa': pessoa, 'para': SIGLA, 'mascote': MASCOTE}
    if tp == 'casa_cel': c['tipo'] = 'casa'; c['mascote'] = 'celular'
    if tp == 'casa_papel': c['tipo'] = 'casa'; c['mascote'] = 'papel'
    if n: c['numero'], c['tn'] = n, tn
    for j, p in enumerate(seg):
        if p['k'] in ('sumiu', 'sumiram', 'desapareceu'): c['carimbo'], c['tc'], c['sumiu'] = 'SUMIU', p['s'], p['s']
        if '%' in p['w']:
            v = float(re.sub(r'[^\d,]', '', p['w']).replace(',', '.') or 0); c['fracao'] = max(0.03, min(1, v / 100)); c['carimbo'], c['tc'] = p['w'].rstrip('.,') + ' DA META', p['s']; c['tn'] = c.get('tn', p['s'])
        if p['k'] == 'cada' and j >= 2 and seg[j - 2]['k'] in ('1', 'um') and j + 1 < len(seg):
            c['carimbo'] = ('1 A CADA ' + ' '.join(q['w'].rstrip('.,') for q in seg[j + 1:j + 3] if q['k'] in UNID or re.search(r'\d', q['w']))).upper(); c['tc'] = c['destaque1'] = p['s']
        if p['k'] == 'proprio' and j + 1 < len(seg): c['carimbo'], c['tc'] = ('O PRÓPRIO ' + seg[j + 1]['w'].rstrip('.,?!')).upper(), p['s']
        if p['k'] == 'dividas' and c['tipo'] == 'meta': c['carimbo'], c['tc'] = 'DÍVIDAS', p['s']
        if p['k'] == 'consegue' and j >= 1 and seg[j - 1]['k'] == 'nao': c['carimbo'], c['tc'] = 'NÃO CONSEGUE', p['s']
    if c['tipo'] == 'cta':
        k0 = next(j for j, p in enumerate(seg) if p['k'] in ('comenta', 'comente')); resto = seg[k0 + 1:]
        partes = [[]]
        for p in resto:
            if p['k'] == 'ou': partes.append([])
            else: partes[-1].append(p)
        partes = [x for x in partes if x][:2] or [[{'w': 'SIM', 's': seg[0]['s']}], [{'w': 'NÃO', 's': seg[0]['s'] + 0.5}]]
        c['botoes'] = [' '.join(p['w'].rstrip('.,?!') for p in x).upper() for x in partes]; c['tb'] = [x[0]['s'] for x in partes]
    prev = cenas[-1] if cenas else None
    if prev and prev['tipo'] == c['tipo'] and c['tipo'] not in ('cta',) and not (c.get('numero') and prev.get('numero')) and not (c.get('carimbo') and prev.get('carimbo')) and seg[-1]['e'] - prev['s'] < 10:
        for k in ('numero', 'tn', 'carimbo', 'tc', 'sumiu', 'fracao', 'destaque1'):
            if k in c and k not in prev: prev[k] = c[k]
        if c.get('mascote') in ('celular', 'papel'): prev['mascote'] = c['mascote']
        continue
    cenas.append(c)
for i, c in enumerate(cenas): c['e'] = cenas[i + 1]['s'] if i + 1 < len(cenas) else DUR + 0.1

plano = os.environ.get('PLANO') or f'{W}/{nome}_plano.json'
if os.environ.get('PLANO'): cenas = json.load(open(plano, encoding='utf-8'))['cenas']
else: json.dump({'cenas': cenas}, open(plano, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'{len(cenas)} cenas:', ' | '.join(f"{c['s']:.1f} {c['tipo']}{'/' + c['carimbo'] if c.get('carimbo') else ''}" for c in cenas), flush=True)

if os.environ.get('SO_PLANO') == '1': sys.exit(0)
# ---------------- render + audio ----------------
props = os.path.abspath(f'{W}/{nome}_props.json'); json.dump({'duracaoS': round(DUR + 0.1, 2), 'legendas': legendas, 'cenas': cenas, 'corPartido': COR}, open(props, 'w', encoding='utf-8'), ensure_ascii=False)
mudo = os.path.abspath(f'{W}/{nome}_mudo.mp4'); final = os.path.abspath(f'{W}/{nome}.mp4')
subprocess.run(['node', r'node_modules\@remotion\cli\remotion-cli.js', 'render', 'src/index.ts', 'Desenho', mudo, f'--props={props}', '--log=error'], cwd='animacoes', check=True, shell=False)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mudo, '-i', ent, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', final], check=True)
sel = '+'.join(f'lt(prev_pts*TB\\,{x:.2f})*gte(pts*TB\\,{x:.2f})' for x in [i * DUR / 40 + 0.5 for i in range(40)])
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', final, '-vf', f"select='{sel}',scale=216:384,tile=10x4", '-frames:v', '1', '-fps_mode', 'vfr', f'{W}/folha_{nome}.jpg'], check=True)
os.remove(mudo); print('OK', final, flush=True)
