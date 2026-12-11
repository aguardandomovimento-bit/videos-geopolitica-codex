r"""Prevê, SEM gastar crédito, em que segundo cada personagem é falado e compara com o clipe dele no vídeo pronto.
uso: python ferramentas\prever_sync.py <texto.txt> <log_do_video.txt> [duracao_voz_alvo]
Ritmo da voz calibrado por regressão (caracteres x tempo) nas vozes já geradas em extrair\_audio\usavel*.json.
Também lista a linha do tempo (quem aparece em cada intervalo) para escrever o texto já encaixado."""
import os, sys, re, json, glob
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOMES = {'lula': ['Lula'], 'flavio': ['Flávio', 'Flavio'], 'bolsonaro': ['Bolsonaro'], 'moraes': ['Moraes'], 'andre': ['Mendonça'],
         'trump': ['Trump'], 'alcolumbre': ['Alcolumbre']}


def calibra():
    X, Y = [], []
    for f in glob.glob(os.path.join(ROOT, 'extrair', '_audio', 'usavel*.json')):
        w = json.load(open(f, encoding='utf-8'))['words']
        c = 0
        for x in w:
            X.append(c)
            Y.append(x['s'])
            c += len(x['w']) + 1
    a, b = np.polyfit(X, Y, 1)
    return a, b  # tempo = a*caracteres + b


def slots(log):
    t, out = 0.0, []
    for l in open(log, encoding='utf-8'):
        if not l.startswith('slot '):
            continue
        d = float(re.search(r'dur=([\d.]+)s', l).group(1))
        if 'ABERTURA' in l:
            for k in ('topo', 'base'):
                out.append((t, t + 1.2, re.search(k + r'=(\w+?)_\d+@', l).group(1), k))
        else:
            c = re.search(r'banco[\\/](\w+?)[\\/]', l)
            b = re.search(r'broll[\\/](\w+?)[\\/]', l)
            if c:
                out.append((t, t + d, c.group(1), ''))
            elif b:
                out.append((t, t + d, 'b:' + b.group(1), ''))
            elif ' FOTO ' in l:
                out.append((t, t + d, 'foto', ''))
        t += d
    return out


def main():
    txt = open(sys.argv[1], encoding='utf-8').read().strip() if os.path.exists(sys.argv[1]) else ''
    a, b = calibra()
    sl = slots(sys.argv[2])
    if '--linha' in sys.argv:
        print(' '.join('%d-%d:%s' % (round(s), round(e), c) for s, e, c, k in sl if k != 'base'))
        return
    total = a * len(txt) + b
    print(f'voz prevista: {total:.1f}s ({len(txt)} caracteres)')
    ruins = 0
    for m in re.finditer(r'\w+', txt):
        for ch, nomes in NOMES.items():
            if m.group() in nomes:
                t = a * m.start() + b
                ok = any(s - 0.8 <= t <= e + 0.3 for s, e, c, k in sl if c == ch)
                prox = min((abs(t - (s + e) / 2) for s, e, c, k in sl if c == ch), default=None)
                ruins += not ok
                msg = 'OK' if ok else ('FORA (sem clipe dele no vídeo)' if prox is None else f'FORA (clipe mais próximo a {prox:.1f}s)')
                print(f'  {m.group():10s} falado ~{t:5.1f}s  {msg}')
    print('fora de sincronia:', ruins)


if __name__ == "__main__":
    main()
