r"""DESENHO v2 'CADEIRAS' (15/11 noite, usuario aprovou as variacoes). Render do Remotion 'Cadeiras' (animacoes\src\Cadeiras.tsx) + audio original.
uso: python ferramentas\desenho_cadeiras.py <audio_ou_video> <nome> [VAR]      VAR = 1..8 | todas | rand   (padrao: rand)
Variacoes (tema, layout, camera, legenda, confete): 1 noite/duas | 2 papel/tres | 3 neon/tres | 4 brasil/duas | 5 papel/duas/agitada/caixa/confete | 6 neon/tres/suave/caixa | 7 brasil/tres/agitada/confete | 8 noite/tres/agitada/caixa/confete.
ATENCAO: o ROTEIRO (tempos de cadeiras, nomes, numeros, Senado) esta em Cadeiras.tsx e e do audio STF/Lula/Senado (refs3\desenho.mp4). Outro audio = reescrever as listas
NOMES/DATAS/VERMS/NUMS/HEAD/CAM no .tsx (ou criar Cadeiras2.tsx). Saida: extrair\_trabalho\desenho\<nome>_<var>.mp4 + folha."""
import os, sys, json, random, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
ent, nome = sys.argv[1], sys.argv[2]; var = sys.argv[3] if len(sys.argv) > 3 else 'rand'
VARS = {1: ('noite', 'duas', 'normal', 'contorno', False), 2: ('papel', 'tres', 'normal', 'contorno', False), 3: ('neon', 'tres', 'normal', 'contorno', False), 4: ('brasil', 'duas', 'normal', 'contorno', False),
        5: ('papel', 'duas', 'agitada', 'caixa', True), 6: ('neon', 'tres', 'suave', 'caixa', False), 7: ('brasil', 'tres', 'agitada', 'contorno', True), 8: ('noite', 'tres', 'agitada', 'caixa', True)}
W = os.path.join('extrair', '_trabalho', 'desenho'); VPY = os.path.join('ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
stem = os.path.splitext(os.path.basename(ent))[0]; js = f'extrair/_audio/{stem}.json'
if not os.path.exists(js): subprocess.run([VPY, 'ferramentas/transcrever.py', ent], check=True)
T = json.load(open(js, encoding='utf-8')); DUR = T['q']['duracao']
FIXN = {'Cristianos': 'Cristiano', 'Amin,': 'Zanin,', 'Lewis': 'Luiz', 'Fuchs': 'Fux'}
Wd = []
for w in T['words']:
    x = w['w'].strip()
    if x: Wd.append({'w': FIXN.get(x, x).upper().rstrip('.,!'), 's': w['s'], 'e': w['e'], 'fim': x[-1:]})
G = []; cur = []
for i, w in enumerate(Wd):
    cur.append(w)
    if len(cur) == 3 or sum(len(q['w']) for q in cur) >= 14 or w['fim'] in '.?!' or i == len(Wd) - 1: G.append(cur); cur = []
L = [{'s': g[0]['s'], 'e': max(G[j + 1][0]['s'] if j + 1 < len(G) else DUR, g[0]['s'] + .2), 'p': [{'w': q['w'], 's': q['s'], 'e': q['e']} for q in g]} for j, g in enumerate(G)]
escolha = list(VARS) if var == 'todas' else [random.choice(list(VARS))] if var == 'rand' else [int(var)]
for n in escolha:
    tema, lay, cam, leg, conf = VARS[n]; tag = f'{nome}_v{n}'
    props = os.path.abspath(f'{W}/{tag}_props.json'); json.dump({'duracaoS': round(DUR + 0.1, 2), 'tema': tema, 'layout': lay, 'camera': cam, 'legenda': leg, 'confete': conf, 'legendas': L}, open(props, 'w', encoding='utf-8'), ensure_ascii=False)
    mudo = os.path.abspath(f'{W}/{tag}_mudo.mp4'); final = os.path.abspath(f'{W}/{tag}.mp4')
    subprocess.run(['node', r'node_modules\@remotion\cli\remotion-cli.js', 'render', 'src/index.ts', 'Cadeiras', mudo, f'--props={props}', '--log=error'], cwd='animacoes', check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mudo, '-i', ent, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', final], check=True)
    sel = '+'.join(f'lt(prev_pts*TB\,{x:.2f})*gte(pts*TB\,{x:.2f})' for x in [i * DUR / 40 + 0.5 for i in range(40)])
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', final, '-vf', f"select='{sel}',scale=216:384,tile=10x4", '-frames:v', '1', '-fps_mode', 'vfr', f'{W}/folha_{tag}.jpg'], check=True)
    os.remove(mudo); print('OK', final, flush=True)
