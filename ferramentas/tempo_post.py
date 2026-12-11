r"""TEMPO DO POST (usuario 21/11): calcula quanto o celular ficou ligado (ancora: relogio da maquina = Brasilia, UTC-3) a partir de extrair\_trabalho\celular_estado.log
(LIGOU/DESLIGOU) + marcos do log do post. Imprime; o Frente conta ao usuario e depois roda com --apaga (remove essas 2 linhas de horario do log).
Uso: python ferramentas\tempo_post.py [--apaga]"""
import os, re, sys, datetime as dt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(R, 'extrair', '_trabalho', 'celular_estado.log')
L = open(F, encoding='utf-8').read().splitlines()
def t(s): return dt.datetime.strptime(s, '%H:%M:%S')
lig = [i for i, l in enumerate(L) if 'CELULAR LIGOU' in l]; des = [i for i, l in enumerate(L) if 'CELULAR DESLIGOU' in l]
if not lig or not des or des[-1] < lig[-1]: sys.exit('sem par LIGOU/DESLIGOU fechado no log')
a, b = L[lig[-1]], L[des[-1]]; ta, tb = t(a[:8]), t(b[:8]); d = (tb - ta).seconds
print(f'ligou {a[:8]} | desligou {b[:8]} (Brasilia, UTC-3) | celular ligado {d // 60} min {d % 60} s | {a[9:].split(":")[-1].strip()}')
if '--apaga' in sys.argv:
    L = [l for i, l in enumerate(L) if i not in (lig[-1], des[-1])]; open(F, 'w', encoding='utf-8').write('\n'.join(L) + '\n'); print('2 linhas de horario apagadas de celular_estado.log')
