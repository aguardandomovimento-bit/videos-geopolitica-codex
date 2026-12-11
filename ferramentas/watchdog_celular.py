r"""(usuario 25/11 21:06) WATCHDOG INDEPENDENTE DO FRENTE: celular ligado ha > 22 min = DESLIGA todos (post normal leva ~12 min). opina ficou 14 min congelado sem eu perceber. Log: extrair\_trabalho\watchdog_celular.log. Roda permanente (30 s)."""
import os, sys, time
R = r'C:\Users\namor\videos-geopolitica'; os.chdir(R); sys.path.insert(0, R + r'\ferramentas'); import hooklib as H
t0 = {}
while True:
    try:
        on = H.ligados(); now = time.time()
        for k in list(t0):
            if k not in on: t0.pop(k)
        for k in on: t0.setdefault(k, now)
        if on and max(now - t0[k] for k in on) > 22 * 60:
            H.desliga_todos(f'WATCHDOG: {on} ligado(s) ha mais de 22 min')
            open('extrair/_trabalho/watchdog_celular.log', 'a').write(time.strftime('%H:%M:%S') + f' DESLIGOU {on} (>22 min)\n'); t0.clear()
    except Exception as e: open('extrair/_trabalho/watchdog_celular.log', 'a').write('ERRO ' + repr(e)[:120] + '\n')
    open('extrair/_trabalho/watchdog_celular.hb', 'w').write(str(time.time()))
    time.sleep(30)
