r"""REFAZ video ANTIGO no MODELO NOVO (VESPER 10/11): usa audios\realN.mp3 + extrair\_audio\realN.json ja prontos. uso (venv-whisper): python ferramentas\refaz_modelo_novo.py N [N ...]
Passos: antigo -> _lixo\refeitos_modelo_novo | montar_sync (ANIMFILL=3 NOVO30=1; retenta 2x) | pos_producao | banco extrair\postar\v3_realN.mp4 | hardlink em triagem_videos\3_REFEITOS_AGUARDANDO_OK. NAO envia ao Drive."""
import os, sys, re, json, glob, random, shutil, subprocess, unicodedata, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
ms = open('ferramentas/montar_sync.py', encoding='utf-8-sig').read(); PES = eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', ms, re.S).group(1).replace('\n', ' '))
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
for n in map(int, sys.argv[1:]):
    nome = f'real{n}'; v = f'extrair/postar/v3_{nome}.mp4'; words = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']
    txt = ' '.join(norm(w['w']) + ' ' for w in words[:60]); ini = 'trump'
    for rx, p in PES:
        if re.search(rx, txt): ini = p; break
    try:  # 13/11 noite: HOOK = pessoa do TITULO (titulos_lote.csv), nao a 1a da lista fixa (real220 saiu com Jair no video do Flavio; Carlos -> Jair)
        import csv as _csv
        _t = [r[1].split(';')[0].strip() for r in _csv.reader(open('extrair/_trabalho/titulos_lote.csv', encoding='utf-8')) if r and r[0] == nome and len(r) > 1 and r[1].strip()]
        if _t and (glob.glob(f'banco_novo/{_t[0]}/*.mp4') or glob.glob(f'banco_novo/_fotos/{_t[0]}/*_zi.mp4') or glob.glob(f'banco/{_t[0]}/*.mp4')): ini = _t[0]
    except FileNotFoundError: pass
    print(nome, 'hook/inicial =', ini, flush=True)
    env = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'ESTILO': 'novo', 'FX': '1', 'MODELO_FX': '1', 'MINSLOT': '1.5', 'TMAX': '1.0', 'SYNC_MIN': '0', 'FMAX': '5', 'BMAX': '0.28', 'SYNC_FLOOR': '0.85', 'WORKERS': '2', 'FOTOMODE': '1', 'NOVO_MIX': '1', 'TEXTO_LIMPO': '1', 'MUSICA': os.environ.get('MUSICA') or f'musica/trilha_{1 + n % 4}.mp3', 'ANIMFILL': '3', 'NOVO30': '1'}
    env.pop('SEMFX30', None); env.pop('COMP', None)
    env.update(json.loads(os.environ.get('PILOTO_ENV', '{}')))  # (ALBA) pilotos de modelo: env extra (ex.: ESTILO vazio = ritmo rapido estilo Fe no Futuro)
    fts = sorted(glob.glob(f'banco_novo/_dedo/{ini}/*.png')); foto = random.Random(n).choice(fts) if fts else '-'
    if env.get('SEMFOTO') == '1': foto = '-'  # (ALBA) piloto ritmo rapido: sem animacao de abertura embaixo (cobria o take de cima)
    os.makedirs('triagem_videos/_versoes_anteriores', exist_ok=True)
    _ant = f'triagem_videos/_versoes_anteriores/v3_{nome}_antigo.mp4'; _ant = _ant if not os.path.exists(_ant) else _ant.replace('_antigo', '_antigo_' + time.strftime('%H%M%S'))
    if os.path.exists(v): shutil.move(v, _ant)
    ok = False; best = -1
    for t in range(1):  # UMA tentativa (usuario 10/11: nao gastar tokens/tempo repetindo)
        r = subprocess.run([PY, 'ferramentas/montar_sync.py', nome, ini, foto], capture_output=True, text=True, encoding='utf-8', errors='replace', env=env); txtr = r.stdout + r.stderr
        if r.returncode or not os.path.exists(f'extrair/postar/{nome}_v2.mp4'): continue
        mm = re.search(r"'sync30': (\d+)", txtr); sc = int(mm.group(1)) if mm else 0
        if sc > best:
            best = sc; shutil.copy(f'extrair/postar/{nome}_v2.mp4', f'extrair/_trabalho/{nome}_best.mp4'); open(f'extrair/_trabalho/run_{nome}.txt', 'w', encoding='utf-8').write(txtr); ok = True
        os.remove(f'extrair/postar/{nome}_v2.mp4')
        if best >= 80: break
    if ok: shutil.move(f'extrair/_trabalho/{nome}_best.mp4', f'extrair/postar/{nome}_v2.mp4')
    if not ok:
        shutil.move(_ant, v); print(nome, 'ERRO montar (antigo restaurado)'); continue
    os.replace(f'extrair/postar/{nome}_v2.mp4', v); r = subprocess.run([PY, 'ferramentas/pos_producao.py', nome], capture_output=True, text=True, encoding='utf-8', errors='replace', env=env)
    if r.returncode: print(nome, 'ERRO pos', r.stdout[-200:] + r.stderr[-200:]); continue
    shutil.move(f'extrair/postar/v3_{nome}_pos.mp4', v); os.makedirs('triagem_videos/3_REFEITOS_AGUARDANDO_OK', exist_ok=True)
    for pasta in ('2_FALTA_SEGUNDA_MAO', '1_APROVADOS_modelo_novo', '3_REFEITOS_AGUARDANDO_OK'):
        q = f'triagem_videos/{pasta}/v3_{nome}.mp4'
        if os.path.exists(q): os.remove(q)
    os.link(v, f'triagem_videos/3_REFEITOS_AGUARDANDO_OK/v3_{nome}.mp4')
    if os.environ.get('PILOTO_PDA'): shutil.copy(v, f"G:/Meu Drive/PDA/PILOTO_{os.environ['PILOTO_PDA']}_{nome}.mp4")
    m = re.search(r"'sync30': (\d+), 'dur': ([\d.]+).*?'sync': (\d+)", open(f'extrair/_trabalho/run_{nome}.txt', encoding='utf-8').read())
    print(f'{nome} OK (ENTREGAR NO PDA p/ avaliacao; nao descartar) ini={ini} sync30={m.group(1)} sync={m.group(3)} dur={m.group(2)}' if m else nome + ' OK')
