r"""Transcreve qualquer arquivo de áudio ou vídeo com faster-whisper (modelo small, int8, pt, cpu_threads=4) e salva
extrair/_audio/<nome do arquivo>.json (palavras com timestamps) e extrair/_audio/<nome>.wav. Com cache: não refaz se o JSON já existe.
Roda pelo ambiente do Python 3.12:
  ferramentas\.venv-whisper\Scripts\python.exe ferramentas\transcrever.py <arquivo ou N> [...]
  N = número do modelo (modelos\modelo N.mp4). Sem argumentos: modelos 1 a 10."""
import os, sys, json, subprocess, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
os.environ.setdefault('HF_HUB_DISABLE_SYMLINKS_WARNING', '1')
from faster_whisper import WhisperModel

os.makedirs('extrair/_audio', exist_ok=True)
alvos = []
for a in sys.argv[1:] or [str(i) for i in range(1, 11)]:
    alvos.append(f'modelos/modelo {a}.mp4' if a.isdigit() else a)
m = None
for arq in alvos:
    stem = os.path.splitext(os.path.basename(arq))[0]
    js = f'extrair/_audio/{stem}.json'
    if os.path.exists(js):
        print('cache', js, flush=True)
        continue
    if m is None:
        m = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4)
    wav = f'extrair/_audio/{stem}.wav'
    if not os.path.exists(wav):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', '4', '-i', arq, '-vn', '-ac', '1', '-ar', '16000', wav], check=True)
    w = wave.open(wav)  # array direto (16 kHz mono): evita a decodificação via PyAV
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    segs, info = m.transcribe(x, language='pt', word_timestamps=True, beam_size=5)
    segs = list(segs)
    words = [{'w': t.word.strip(), 's': round(t.start, 2), 'e': round(t.end, 2), 'p': round(t.probability, 3)} for s in segs for t in (s.words or [])]
    fala = sum(t['e'] - t['s'] for t in words)
    q = {'arquivo': arq, 'duracao': round(info.duration, 2), 'palavras': len(words), 'fala_s': round(float(fala), 1),
         'prob_media': round(float(sum(t['p'] for t in words) / max(1, len(words))), 3),
         'logprob_medio': round(float(sum(s.avg_logprob for s in segs) / max(1, len(segs))), 3)}
    json.dump({'q': q, 'words': words, 'segs': [{'s': round(s.start, 2), 'e': round(s.end, 2), 't': s.text.strip()} for s in segs]},
              open(js, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(q, flush=True)
