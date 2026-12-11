r"""SFX de transicao (usuario 18/11; sons do Codex em troca_frente_codex\entregas\sfx). uso: python sfx_pos.py realN [VOL=0.30]
Mistura whoosh/hit baixinhos no video JA finalizado: intro (0,2,4 s), entradas de ANIMACAO (layout do real log) e cutouts extras (log da montagem). Nao mexe na voz. Backup: extrair\_trabalho\_backup_pre_sfx\."""
import os, sys, re, json, glob, random, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
nome = sys.argv[1]; vol = float(sys.argv[2]) if len(sys.argv) > 2 else 0.30
src = max(glob.glob(f'extrair/postar/*{nome}.mp4'), key=os.path.getmtime)
D = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
S = 'troca_frente_codex/entregas/sfx/'; rng = random.Random(int(re.sub(r'\D', '', nome) or 1))
wh = sorted(glob.glob(S + 'whoosh_*.wav')); hi = sorted(glob.glob(S + 'hit_*.wav'))
if not wh or not hi: sys.exit('sem SFX em ' + S)
ev = [(0.0, hi[0]), (0.05, wh[0]), (2.0, wh[1 % len(wh)]), (4.0, hi[1 % len(hi)])]
lg = json.load(open(f'extrair/_trabalho/{nome}_log.txt', encoding='utf-8').readline()) if False else json.loads(open(f'extrair/_trabalho/{nome}_log.txt', encoding='utf-8').readline())
lay = lg.get('layout', ''); n = max(1, len(lay)); k = 0
for i, c in enumerate(lay):
    t = i * D / n
    if c == 'A' and t > 4.5: ev.append((t, wh[(k + 2) % len(wh)])); k += 1
txt = open(f'extrair/_trabalho/run_{nome}.txt', encoding='utf-8', errors='ignore').read() if os.path.exists(f'extrair/_trabalho/run_{nome}.txt') else ''
m = re.search(r'CUTOUT EXTRA OK \d+ passagens em ([\d.s, ]+)', txt)
for t in (re.findall(r'([\d.]+)s', m.group(1)) if m else []): ev.append((float(t), wh[4 % len(wh)])); ev.append((float(t) + 1.5, hi[2 % len(hi)]))
ev = [(t, f) for t, f in sorted(ev) if t < D - 0.5]
inp = ['-i', src]; fc = []
for i, (t, f) in enumerate(ev):
    inp += ['-i', f]; fc.append(f'[{i + 1}:a]volume={vol},adelay={int(t * 1000)}|{int(t * 1000)}[s{i}]')
mix = '[0:a]' + ''.join(f'[s{i}]' for i in range(len(ev))) + f'amix=inputs={len(ev) + 1}:duration=first:normalize=0[a]'
tmp = src[:-4] + '_sfx_tmp.mp4'
r = subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', ';'.join(fc) + ';' + mix, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-t', f'{D:.2f}', tmp], capture_output=True, text=True)
if r.returncode: sys.exit('ffmpeg: ' + r.stderr[-400:])
bk = 'extrair/_trabalho/_backup_pre_sfx'; os.makedirs(bk, exist_ok=True); shutil.copy2(src, os.path.join(bk, os.path.basename(src))); os.replace(tmp, src)
print(f'SFX OK {os.path.basename(src)}: {len(ev)} efeitos (intro, animacoes, cutouts) vol {vol}')
