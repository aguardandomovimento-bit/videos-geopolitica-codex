r"""(15/11) MODELO "E SE..." (familia D3, refs eu.tutty r13-r18): desenho flat com formula fixa DIA 1..7. Audio de terceiros DO JEITO QUE VEM.
uso: python ferramentas\e_se.py <audio_ou_video> <nome>
  O Code ESCREVE o plano em extrair\_trabalho\e_se\<nome>_plano.json (ou PLANO=<json>) a partir da transcricao:
  {"fix": {"podas": "todas"}, "dias": [t_dia1, t_dia2, ...], "fimDias": t, "cenas": [{"s", "tipo", ...}]}
  Tipos: mapa (foco brasil|regiao|regiao_largo|sudeste_sul, focoDe, regiao [siglas], separado, sep, junta, bandeira, rotulos[{sigla,t}], povo, neve, familias, presidente),
  forma/pessoas/barras (a, b = {nome, regiao|pais(nome ingles world-atlas), valor, n, h}, tb), moedas (n, destaque, badge), cozinha/natal (itens[{nome,icone,t}]),
  inverno, briga (itens), surpresa (tp), pergunta (itens), final (clique, tp, texto2). Em qualquer cena: titulo/tt, sub/ts, numero/tn, carimbo/tc, fundo (verde|azul|vermelho|roxo|laranja).
  SO_PLANO=1: so transcreve e mostra o texto com tempos (p/ o Code escrever o plano).
Saida: extrair\_trabalho\e_se\<nome>.mp4 + folha_<nome>.jpg"""
import os, sys, json, re, subprocess, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
ent, nome = sys.argv[1], sys.argv[2]
W = os.path.join('extrair', '_trabalho', 'e_se'); os.makedirs(W, exist_ok=True)
VPY = os.path.join('ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
def sem_acento(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
def limpo(s): return re.sub(r'[^\w%$]', '', sem_acento(s))

stem = os.path.splitext(os.path.basename(ent))[0]; js = f'extrair/_audio/{stem}.json'
if not os.path.exists(js): subprocess.run([VPY, 'ferramentas/transcrever.py', ent], check=True)
T = json.load(open(js, encoding='utf-8')); DUR = T['q']['duracao']
if os.environ.get('SO_PLANO') == '1':
    print(' '.join(f"{w['w'].strip()}@{w['s']:.1f}" for w in T['words'])); print('DUR', DUR); sys.exit(0)

plano = os.environ.get('PLANO') or f'{W}/{nome}_plano.json'
PL = json.load(open(plano, encoding='utf-8-sig')); FIX = {sem_acento(k): v for k, v in PL.get('fix', {}).items()}
P = []
for w in T['words']:
    x = w['w'].strip()
    if not x: continue
    k = limpo(x); pont = x[-1] if x[-1] in '.,?!' else ''
    if k in FIX: x = FIX[k] + pont
    P.append({'w': x, 's': w['s'], 'e': w['e'], 'k': limpo(x), 'fim': pont})
DEST = set(sem_acento(x) for x in PL.get('destaques', []))
VERM = set(sem_acento(x) for x in PL.get('vermelhas', []))
def cor(p): return '#ffd400' if re.search(r'\d', p['w']) or p['k'] in DEST else ('#ff4d4d' if p['k'] in VERM else None)
LEG = []; cur = []
for i, p in enumerate(P):
    cur.append(p)
    if len(cur) == 3 or sum(len(q['w']) for q in cur) >= 15 or p['fim'] in ('.', '?', '!', ',') or i == len(P) - 1: LEG.append(cur); cur = []
legendas = []
for j, g in enumerate(LEG):
    fim = LEG[j + 1][0]['s'] if j + 1 < len(LEG) else min(DUR, g[-1]['e'] + 0.6)
    legendas.append({'s': g[0]['s'], 'e': max(fim, g[0]['s'] + 0.2), 'p': [{'w': q['w'].upper().rstrip('.,!'), 'cor': cor(q)} for q in g]})

cenas = sorted(PL['cenas'], key=lambda c: c['s'])
for i, c in enumerate(cenas): c['e'] = cenas[i + 1]['s'] if i + 1 < len(cenas) else DUR + 0.1
print(f'{len(cenas)} cenas:', ' | '.join(f"{c['s']:.1f} {c['tipo']}" for c in cenas), flush=True)
props = os.path.abspath(f'{W}/{nome}_props.json')
json.dump({'duracaoS': round(DUR + 0.1, 2), 'legendas': legendas, 'cenas': cenas, 'dias': PL.get('dias', []), 'fimDias': PL.get('fimDias')}, open(props, 'w', encoding='utf-8'), ensure_ascii=False)
mudo = os.path.abspath(f'{W}/{nome}_mudo.mp4'); final = os.path.abspath(f'{W}/{nome}.mp4')
extra = ['--frames=' + os.environ['FRAMES']] if os.environ.get('FRAMES') else []
subprocess.run(['node', r'node_modules\@remotion\cli\remotion-cli.js', 'render', 'src/index.ts', 'ESe', mudo, f'--props={props}', '--log=error'] + extra, cwd='animacoes', check=True)
if extra: print('OK parcial', mudo); sys.exit(0)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mudo, '-i', ent, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '23', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', '-shortest', final], check=True)
sel = '+'.join(f'lt(prev_pts*TB\\,{x:.2f})*gte(pts*TB\\,{x:.2f})' for x in [i * DUR / 40 + 0.5 for i in range(40)])
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', final, '-vf', f"select='{sel}',scale=216:384,tile=10x4", '-frames:v', '1', '-fps_mode', 'vfr', f'{W}/folha_{nome}.jpg'], check=True)
os.remove(mudo); print('OK', final, flush=True)
