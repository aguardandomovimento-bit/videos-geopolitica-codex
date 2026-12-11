r"""Gera trilhas ORIGINAIS (sintese propria, sem direitos autorais) em musica\trilha_N.mp3 (75 s, loop).  uso: python ferramentas\gerar_trilhas.py"""
import numpy as np, subprocess, os, wave
SR = 44100; os.makedirs('musica', exist_ok=True)
def nota(m): return 440 * 2 ** ((m - 69) / 12)
def tom(f, d, kind='tri'):
    t = np.arange(int(SR * d)) / SR
    if kind == 'tri': w = 2 / np.pi * np.arcsin(np.sin(2 * np.pi * f * t))
    elif kind == 'saw': w = 2 * ((f * t) % 1) - 1
    else: w = np.sin(2 * np.pi * f * t)
    return w
def trilha(i, bpm, raiz, prog, kind, arp, seed):
    rng = np.random.RandomState(seed); beat = 60 / bpm; bar = 4 * beat; total = 75; n = int(total / bar) + 1; out = np.zeros(int(SR * (n * bar + 2)))
    for b in range(n):
        acorde = prog[b % len(prog)]; t0 = int(b * bar * SR)
        for k, off in enumerate(acorde):  # pad
            w = tom(nota(raiz + off), bar + 0.6, kind) * 0.10
            env = np.minimum(1, np.arange(len(w)) / (SR * 0.5)) * np.minimum(1, (len(w) - np.arange(len(w))) / (SR * 0.5)); out[t0:t0 + len(w)] += w * env
        if arp:
            for s in range(8):  # arpejo em colcheias
                m = raiz + 12 + acorde[(s * 2 + b) % len(acorde)] + (12 if s % 4 == 3 else 0); w = tom(nota(m), beat * 0.9, 'sin') * 0.07; w *= np.exp(-np.arange(len(w)) / (SR * 0.25)); p = t0 + int(s * beat / 2 * SR); out[p:p + len(w)] += w
        for q in range(4):  # bumbo suave
            p = t0 + int(q * beat * SR); tt = np.arange(int(SR * 0.25)) / SR; w = np.sin(2 * np.pi * (110 * np.exp(-tt * 18) + 40) * tt) * np.exp(-tt * 12) * 0.35; out[p:p + len(w)] += w
        for q in range(8):  # chimbal
            p = t0 + int((q + 0.5) * beat / 2 * SR); w = rng.randn(int(SR * 0.04)) * np.exp(-np.arange(int(SR * 0.04)) / (SR * 0.01)) * 0.05; out[p:p + len(w)] += w
    out = out[:SR * total]; out /= max(1e-6, np.abs(out).max()) / 0.8
    wav = f'musica/_t{i}.wav'; w = wave.open(wav, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-af', 'lowpass=f=5000,aecho=0.6:0.5:120:0.25', '-b:a', '128k', f'musica/trilha_{i}.mp3'], check=True); os.remove(wav)
M = [0, 3, 7]; Mj = [0, 4, 7]
DEF = {1: (92, 57, [[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]], 'tri', True),       # menor, tensa leve
       2: (100, 60, [[0, 4, 7], [7, 11, 14], [9, 12, 16], [5, 9, 12]], 'sin', True),    # maior, esperanca
       3: (84, 55, [[0, 3, 7], [5, 8, 12], [3, 7, 10], [7, 10, 14]], 'saw', False),     # grave, noticia
       4: (108, 62, [[0, 4, 7], [5, 9, 12], [7, 11, 14], [0, 4, 7]], 'tri', True),      # animada
       # 13/11: usuario pediu VARIACAO ("e bom ter uma variacao"; real215 "trilha sonora repetida") -> 5..14, uma por video do lote
       5: (96, 59, [[0, 3, 7], [8, 12, 15], [3, 7, 10], [10, 14, 17]], 'sin', True),    # menor, suspense
       6: (112, 64, [[0, 4, 7], [9, 12, 16], [5, 9, 12], [7, 11, 14]], 'tri', True),    # pop, leve
       7: (88, 53, [[0, 3, 7], [3, 7, 10], [8, 12, 15], [7, 11, 14]], 'saw', True),     # dramatica
       8: (104, 61, [[0, 4, 7, 11], [5, 9, 12, 16], [2, 5, 9, 12], [7, 11, 14]], 'sin', True),  # jazz leve
       9: (90, 58, [[0, 3, 7], [-2, 2, 5], [-4, 0, 3], [-5, -1, 2]], 'tri', False),     # descendente, tensa
       10: (116, 63, [[0, 4, 7], [7, 11, 14], [5, 9, 12], [5, 8, 12]], 'tri', True),    # energica
       11: (80, 52, [[0, 3, 7], [0, 3, 8], [0, 3, 9], [0, 3, 8]], 'saw', True),         # misterio
       12: (98, 65, [[0, 4, 7], [4, 7, 11], [9, 12, 16], [5, 9, 12]], 'sin', True),     # esperanca 2
       13: (94, 56, [[0, 3, 7, 10], [5, 8, 12, 15], [7, 10, 14], [3, 7, 10]], 'tri', True),  # psicodelica (o clima que o usuario gostou)
       14: (106, 60, [[0, 5, 7], [-2, 3, 5], [3, 8, 10], [5, 10, 12]], 'sin', True)}    # suspensa, moderna
import sys
quais = [int(x) for x in sys.argv[1:]] or [k for k in DEF if not os.path.exists(f'musica/trilha_{k}.mp3')]   # padrao: so as que faltam (nao sobrescreve)
for k in quais: b, r, p, kind, arp = DEF[k]; trilha(k, b, r, p, kind, arp, k); print('gerada', f'musica/trilha_{k}.mp3')
print('ok')
