r"""Corta o NOME DA CONTA RIVAL do final do audio (a partir da ultima palavra que comeca com a marca, ex. 'Acompanhe') e junta um fecho falado proprio (audios\<nome>_cta.mp3 + extrair\_audio\<nome>_cta.json), para audio e takes terminarem JUNTOS.
uso: python ferramentas\completar_voz.py <nome> [palavra_de_corte|-]   (backup: audios\<nome>_orig.mp3 e extrair\_audio\<nome>_orig.json). Depois: estender_cauda.py <nome> <audio+0.3> e polir.py"""
import os, sys, json, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
n = sys.argv[1]; marca = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else None
A = f'audios/{n}.mp3'; J = f'extrair/_audio/{n}.json'
if not os.path.exists(f'audios/{n}_orig.mp3'): shutil.copy(A, f'audios/{n}_orig.mp3'); shutil.copy(J, f'extrair/_audio/{n}_orig.json')
dur = lambda f: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())
orig = f'audios/{n}_orig.mp3'; cta = f'audios/{n}_cta.mp3'; gap = 0.15
a = json.load(open(f'extrair/_audio/{n}_orig.json', encoding='utf-8')); c = json.load(open(f'extrair/_audio/{n}_cta.json', encoding='utf-8'))
d0 = dur(orig)
try:
    _num = float(marca) if marca else None
except ValueError:
    _num = None
if _num:  # corte NUMERICO (segundos): fim de uma frase
    d0 = _num; a['words'] = [w for w in a['words'] if w['e'] <= d0 + 0.02]; print('cortado em', d0)
elif marca:
    idx = [i for i, w in enumerate(a['words']) if w['w'].lower().startswith(marca.lower())]
    if idx:
        d0 = a['words'][idx[-1]]['s'] - 0.05
        a['words'] = [w for w in a['words'] if w['e'] <= d0 + 0.02]
        print('cortado em', round(d0, 2), 's antes de', marca)
off = d0 + gap; ms = int(off * 1000)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-t', f'{d0:.3f}', '-i', orig, '-i', cta, '-filter_complex', f'[0:a]afade=t=out:st={max(d0 - 0.08, 0):.3f}:d=0.08[a0];[1:a]adelay={ms}|{ms}[b];[a0][b]amix=inputs=2:duration=longest:normalize=0[o]', '-map', '[o]', '-c:a', 'libmp3lame', '-q:a', '2', A], check=True)
for w in c['words']: a['words'].append({**w, 's': w['s'] + off, 'e': w['e'] + off, **({'p': w['p'] + off} if 'p' in w else {})})
json.dump(a, open(J, 'w', encoding='utf-8'), ensure_ascii=False)
print('OK', n, 'audio total', round(dur(A), 2))
