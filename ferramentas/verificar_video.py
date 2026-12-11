r"""Confere um vídeo pronto antes de enviar/postar: duração > 61 s e áudio sem cauda muda no fim.
uso: python ferramentas\verificar_video.py <video.mp4> [--curto]   (sai com código 1 se reprovar)"""
import sys, re, subprocess
def run(a): return subprocess.run(a, capture_output=True, text=True)
v = sys.argv[1]; curto = '--curto' in sys.argv
dur = float(run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v]).stdout)
r = run(['ffmpeg','-hide_banner','-i',v,'-af','silencedetect=n=-45dB:d=0.8','-vn','-f','null','-']).stderr
ini = re.findall(r'silence_start: ([\d.]+)', r); fim = re.findall(r'silence_end: ([\d.]+)', r)
cauda = 0.0
if ini and len(ini) > len(fim): cauda = dur - float(ini[-1])
ok = True; msg = []
if not curto and dur < 61: ok = False; msg.append(f'curto demais ({dur:.1f}s < 61)')
if cauda > 0.8: ok = False; msg.append(f'cauda muda de {cauda:.1f}s no fim')
print(('OK ' if ok else 'REPROVADO ') + f'{v}: {dur:.1f}s, cauda muda {cauda:.1f}s ' + '; '.join(msg))
sys.exit(0 if ok else 1)
