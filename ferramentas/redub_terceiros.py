r"""(14/11 tarde, ORDEM DO USUARIO) AUDIO DE TERCEIROS em VIDEO JA PRONTO: "vai ver qual melhor enquadra com seu estoque e vai apenas inserir o audio" + legenda nova.
Entrada: extrair\_bases_redub\base_realK.mp4 (montagem SEM legenda/sem audio de um video pronto nao postado) + audios\realN.mp3 / extrair\_audio\realN.json (bloco_prep + prep_voz_lote).
Faz: legenda 1 palavra + setinha + 2 tarjas (mesmo estilo do montar_personagem) -> extrair\postar\v3_realN.mp4 -> hook_gigante (pessoa) -> finaliza (trilha).
A base NAO e reaproveitada 2x (extrair\_bases_redub\_usadas.txt). Palavra sensivel (criar_audio.SENS) no trecho falado = RECUSA (exit 4).
uso (venv-whisper): python ferramentas\redub_terceiros.py N K pessoa"""
import os, sys, re, json, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
PY = sys.executable; E = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
N, K, pessoa = sys.argv[1], sys.argv[2], sys.argv[3]; nome = f'real{N}'
BASE = f'extrair/_bases_redub/base_real{K}.mp4'; AUD = os.path.abspath(f'audios/{nome}.mp3'); US = 'extrair/_bases_redub/_usadas.txt'
usadas = open(US, encoding='utf-8').read().split() if os.path.exists(US) else []
if f'real{K}' in usadas: sys.exit(f'base real{K} JA USADA')
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
words = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']
SENS = re.search(r"^SENS = r'(.*?)'\s*$", open('ferramentas/criar_audio.py', encoding='utf-8').read(), re.M).group(1)
txt = ' '.join(w['w'] for w in words); m = sorted(set(x.group(0).lower() for x in re.finditer(SENS, txt, re.I)))
if m and os.environ.get('SENS_OK') != '1': print('SENSIVEL:', m); sys.exit(4)
D = dur(AUD); DB = dur(BASE)
if D < 61: print(f'AUDIO CURTO {D:.1f}s (< 61)'); sys.exit(5)
W = os.path.abspath(f'extrair/_trabalho/redub_{nome}'); os.makedirs(W, exist_ok=True)
INTRO = os.environ.get('INTRO', '1') == '1'   # (usuario 14/11 tarde) introducao padrao (intro_padrao.py) na base, no lugar do hook_gigante
if INTRO:
    _bi = os.path.join(W, 'base_intro.mp4'); _r = subprocess.run([PY, '-W', 'ignore', 'ferramentas/intro_padrao.py', BASE, pessoa, _bi, N, nome], capture_output=True, text=True, encoding='utf-8', errors='replace', env=E)
    print((_r.stdout or '').strip()[-200:] or ('ALERTA_INTRO: ' + (_r.stderr or '')[-200:]))
    if _r.returncode == 0 and os.path.exists(_bi): BASE = _bi; DB = dur(BASE)
    else: INTRO = False
def tt(t): return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
       "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding",
       "Style: P,Arial Black,92,&H0000E6FF,&H0000E6FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,9,2,5,20,20,0,1",
       "Style: T,Arial Black,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB4000000,1,0,0,0,100,100,0,0,3,18,0,5,60,60,0,1", "", "[Events]", "Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text"]
for k, w in enumerate(words):
    e = words[k + 1]['s'] if k + 1 < len(words) and words[k + 1]['s'] - w['s'] < 0.8 else w['e'] + 0.12
    tx = re.sub(r'[,.;:"{}\\]', '', w['w']).upper()
    if tx: ass.append(f"Dialogue: 2,{tt(w['s'])},{tt(e)},P,,0,0,0,,{{\\an5\\pos(540,1200)\\fscx82\\fscy82\\t(0,70,\\fscx100\\fscy100)}}{tx}")
for fr_ in (0.30, 0.62):
    i0 = min(range(len(words)), key=lambda q: abs(words[q]['s'] - fr_ * D)); tr = words[i0:i0 + 6]
    if len(tr) < 3: continue
    pt = ' '.join(re.sub(r'[{}\\]', '', w['w']) for w in tr).upper().split(' ')
    ass.append(f"Dialogue: 4,{tt(tr[0]['s'])},{tt(min(tr[-1]['e'] + 0.3, tr[0]['s'] + 3.0))},T,,0,0,0,,{{\\an5\\pos(540,620)\\fad(120,120)}}{' '.join(pt[:3])}\\N{' '.join(pt[3:])}")
seta = 'm 0 28 l 70 28 l 70 0 l 120 50 l 70 100 l 70 72 l 0 72'
puls = ''.join(f'\\t({q * 500},{q * 500 + 250},\\fscx270\\fscy270)\\t({q * 500 + 250},{q * 500 + 500},\\fscx220\\fscy220)' for q in range(21))
if os.environ.get("SETA") == "1": ass.append(f"Dialogue: 3,{tt(max(0, D - 10))},{tt(D)},P,,0,0,0,,{{\\an4\\pos(660,1000)\\p1\\1c&H00E6FF&\\3c&H000000&\\bord6\\shad0\\fscx220\\fscy220{puls}}}{seta}{{\\p0}}")
open(os.path.join(W, 'l.ass'), 'w', encoding='utf-8-sig').write('\n'.join(ass) + '\n')
pad = f',tpad=stop_mode=clone:stop_duration={D - DB + 0.5:.2f}' if D > DB else ''   # base mais curta que a voz: segura o ultimo quadro (raro; base ~63 s)
saida = os.path.abspath(f'extrair/postar/v3_{nome}.mp4'); os.makedirs('extrair/postar', exist_ok=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '4', '-i', os.path.abspath(BASE), '-i', AUD, '-filter_complex', f'[0:v]ass=l.ass{pad},format=yuv420p[vv]',
                '-map', '[vv]', '-map', '1:a', '-t', f'{D:.2f}', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', saida], check=True, cwd=W)
_md = f'extrair/_trabalho/mapas_{nome}'; os.makedirs(_md, exist_ok=True); open(f'{_md}/l.ass', 'w', encoding='utf-8-sig').write('\n'.join(ass) + '\n')
tmp = saida[:-4] + '_hk.mp4'; r = subprocess.run(['cmd', '/c', 'exit', '1'], capture_output=True, text=True) if INTRO else subprocess.run([PY, 'ferramentas/hook_gigante.py', nome, pessoa, saida, tmp, '3.0'], capture_output=True, text=True, encoding='utf-8', errors='replace', env=E)
if r.returncode == 0 and os.path.exists(tmp) and 'OK' in (r.stdout or ''): os.replace(tmp, saida)
elif not INTRO: print('ALERTA_HOOK:', (r.stdout + r.stderr)[-200:])
r = subprocess.run([PY, 'ferramentas/finaliza.py', N], capture_output=True, text=True, encoding='utf-8', errors='replace', env=E)
if r.returncode: print('ALERTA_FINALIZA:', (r.stdout + r.stderr)[-200:])
open(US, 'a', encoding='utf-8').write(f'real{K}\n')
lk = f'extrair/_trabalho/real{K}_log.txt'
if os.path.exists(lk):   # takes da base passam a constar no log do novo video (A11 / LOTE_USADOS / auditoria cruzada)
    L = open(lk, encoding='utf-8').read().split('\n', 1); h = json.loads(L[0]); h.update({'nome': nome, 'pessoa': pessoa, 'dur': D, 'redub_de': f'real{K}', 'audio': 'terceiros'})
    open(f'extrair/_trabalho/{nome}_log.txt', 'w', encoding='utf-8').write(json.dumps(h, ensure_ascii=False) + '\n' + (L[1] if len(L) > 1 else ''))
print('PRONTO', saida, f'{dur(saida):.1f}s', 'base', f'real{K}', 'sensivel' if m else '')
