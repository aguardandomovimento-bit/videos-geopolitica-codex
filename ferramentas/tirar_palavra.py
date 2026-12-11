r"""TIRA PALAVRA PROIBIDA DO AUDIO (ALBA 10/11, pedido do usuario): corta a(s) palavra(s) do audio e COLA o resto (crossfade curto), atualiza o json de palavras (tempos deslocados).
uso (venv-whisper): python ferramentas\tirar_palavra.py realN palavra [palavra2 ...]   -> opera em audios\realN_orig.mp3 + extrair\_audio\realN_orig.json (e copia p/ audios\realN.mp3).
Backup: audios\realN_orig_COM_PALAVRA.mp3 / json. Rodar ANTES de completar_voz/montar (depois de bloco_prep). Confere por frase: imprime o trecho antes/depois."""
import os, sys, re, json, shutil, subprocess, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
nome = sys.argv[1]; alvos = {re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', a.lower()).encode('ascii', 'ignore').decode()) for a in sys.argv[2:]}
norm = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
mp3 = f'audios/{nome}_orig.mp3'; js = f'extrair/_audio/{nome}_orig.json'
if not os.path.exists(f'audios/{nome}_orig_COM_PALAVRA.mp3'): shutil.copy(mp3, f'audios/{nome}_orig_COM_PALAVRA.mp3'); shutil.copy(js, f'extrair/_audio/{nome}_orig_COM_PALAVRA.json')
d = json.load(open(f'extrair/_audio/{nome}_orig_COM_PALAVRA.json', encoding='utf-8')); words = d['words']
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'audios/{nome}_orig_COM_PALAVRA.mp3'], capture_output=True, text=True).stdout)
cortes = []; keep = []
for i, w in enumerate(words):
    if norm(w['w']) in alvos:
        a = max(0.0, w['s'] - 0.03); b = min(dur, w['e'] + 0.04)
        if i + 1 < len(words): b = min(b, words[i + 1]['s'] - 0.005)  # nao come a proxima palavra
        if i > 0: a = max(a, words[i - 1]['e'] - 0.005)  # nem a anterior
        if b > a: cortes.append((a, b, i))
if not cortes: print('palavra nao encontrada:', alvos); sys.exit(1)
for a, b, i in cortes: print(f'cortando "{words[i]["w"]}" {a:.2f}-{b:.2f} | ...{" ".join(x["w"] for x in words[max(0, i - 4):i])} [X] {" ".join(x["w"] for x in words[i + 1:i + 5])}')
seg = []; p = 0.0
for a, b, _i in cortes: seg.append((p, a)); p = b
seg.append((p, dur))
seg = [(x, y) for x, y in seg if y - x > 0.05]
fc = ''.join(f'[0:a]atrim={x:.3f}:end={y:.3f},asetpts=PTS-STARTPTS[s{k}];' for k, (x, y) in enumerate(seg)); cur = 's0'
for k in range(1, len(seg)):
    lab = 'out' if k == len(seg) - 1 else f'x{k}'; fc += f'[{cur}][s{k}]acrossfade=d=0.025:c1=tri:c2=tri[{lab}];'; cur = lab
fc_final = (fc + '[s0]anull[out]') if len(seg) == 1 else fc.rstrip(';')
r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'audios/{nome}_orig_COM_PALAVRA.mp3', '-filter_complex', fc_final, '-map', '[out]', '-c:a', 'libmp3lame', '-b:a', '160k', mp3], capture_output=True, text=True)
if r.returncode: print('ERRO ffmpeg', r.stderr[-400:]); sys.exit(2)
# json: remove as palavras cortadas e desloca o resto
nw = []; rem = [(a, b) for a, b, _ in cortes]
for w in words:
    if norm(w['w']) in alvos: continue
    sh = sum(b - a - 0.025 for a, b in rem if b <= w['s'] + 1e-6)
    nw.append({**w, 's': round(w['s'] - sh, 3), 'e': round(w['e'] - sh, 3)})
d['words'] = nw; json.dump(d, open(js, 'w', encoding='utf-8'), ensure_ascii=False)
if os.path.exists(f'audios/{nome}.mp3'): shutil.copy(mp3, f'audios/{nome}.mp3')
print('OK', nome, f'{dur:.1f}s -> {float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3], capture_output=True, text=True).stdout):.1f}s;', len(cortes), 'corte(s)')
