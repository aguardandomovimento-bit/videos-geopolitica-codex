r"""Refaz realN buscando sincronia alta (sync30>=80) e SEMPRE com foto de dedo do meio na abertura. uso: python _lote_sync.py N [N...]
Tenta sementes, guarda a melhor em extrair\postar\v3_realN.mp4 e registra os takes dela em usados_sync.txt."""
import os, sys, subprocess, glob, random, json, re, ast, shutil, unicodedata
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PY = os.path.join('ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
ms = open('ferramentas/montar_sync.py', encoding='utf-8-sig').read()
PES = eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', ms, re.S).group(1).replace('\n', ' '))
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
for n in map(int, sys.argv[1:]):
    nome = f'real{n}'; words = json.load(open(f'extrair/_audio/{nome}_orig.json', encoding='utf-8'))['words']
    txt = ' '.join(norm(w['w']) + ' ' for w in words)
    pos = sorted((m.start(), p) for rx, p in PES for m in [re.search(rx, txt)] if m and m.start() < 700)  # so quem aparece nos ~30 s iniciais
    ordem = []
    for _, p in pos:
        if p not in ordem: ordem.append(p)
    ini = next((p for p in ordem if len(glob.glob(f'banco_novo/{p}/*.mp4')) >= 5), 'trump')  # so pessoa com takes no banco (evita 'xi' falso)
    foto = None
    for p in ordem[:6] + [ini]:
        fts = sorted(glob.glob(f'banco_novo/_dedo/{p}/*.png'))
        if fts: foto = random.Random(n).choice(fts); break
    if not foto: foto = 'banco_novo/_dedo/emoji_dedo.png'
    best = None
    for seed in ('5', '7', '9', '11', '13'):
        env = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'ESTILO': 'novo', 'FX': '1', 'MODELO_FX': '1', 'MINSLOT': '1.5', 'TMAX': '0.30', 'FMAX': '6', 'BMAX': '0.30', 'SYNC_MIN': '70', 'SYNC_FLOOR': '0.85', 'WORKERS': '2', 'FOTOMODE': '1', 'NOVO_MIX': '1', 'TEXTO_LIMPO': '1', 'NOREG': '1', 'MUSICA': f'musica/trilha_{1 + n % 4}.mp3'}
        r = subprocess.run([PY, 'ferramentas/montar_sync.py', nome, ini, foto, seed], capture_output=True, text=True, env=env)
        src = f'extrair/postar/{nome}_v2.mp4'
        if not os.path.exists(src): print(nome, seed, 'FALHOU', flush=True); continue
        ls_ = [l for l in r.stdout.strip().splitlines() if l.startswith('{')]
        if not ls_: print(nome, seed, 'sem relatorio', (r.stdout + r.stderr)[-150:].replace(chr(10), ' '), flush=True); continue
        rel = ast.literal_eval(ls_[-1]); sc = (rel['sync30'] >= 80 and rel['sync'] >= 70, rel['sync30'] + rel['sync'] * 0.5, -abs(rel['dur'] - 62.5))
        print(nome, 'ini', ini, 'foto', os.path.basename(foto), 'seed', seed, 'dur', rel['dur'], 'sync30', rel['sync30'], 'sync', rel['sync'], 'mencoes', rel['mencoes'], flush=True)
        if rel['dur'] > 65.5 or rel['dur'] < 61: os.remove(src); continue
        if best is None or sc > best[0]:
            best = (sc, seed, rel); shutil.copy(src, f'extrair/_trabalho/best_{nome}.mp4'); shutil.copy(f'extrair/_trabalho/{nome}_log.txt', f'extrair/_trabalho/best_{nome}_log.txt')
        os.remove(src)
        if (rel['sync30'] >= 85 and rel['sync'] >= 80) or (rel['sync30'] == 0 and rel['sync'] >= 70): break  # sync30=0 => sem pessoa citada nos 30 s
    if best:
        shutil.copy(f'extrair/_trabalho/best_{nome}.mp4', f'extrair/postar/v3_{nome}.mp4')
        L = open(f'extrair/_trabalho/best_{nome}_log.txt', encoding='utf-8').read().splitlines()[1:]
        open('extrair/usados_sync.txt', 'a', encoding='utf-8').write('\n'.join(l.split()[-1] for l in L if not l.split()[-1].endswith('_zi.mp4')) + '\n')
        print('FINAL', nome, 'seed', best[1], 'sync30', best[2]['sync30'], 'sync', best[2]['sync'], 'dur', best[2]['dur'], 'foto', os.path.basename(foto), flush=True)
    else: print('FINAL', nome, 'SEM RESULTADO', flush=True)
