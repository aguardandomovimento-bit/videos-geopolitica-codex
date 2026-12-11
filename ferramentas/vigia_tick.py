"""TICK de 30 s (usuario 23/11): enquanto o celular virtual estiver ligado, imprime 1 linha a cada 30 s (acorda o Frente para conferir a TELA); encerra apos 3 ciclos com celular desligado."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular_ligado as c
sys.stdout.reconfigure(encoding='utf-8', errors='replace'); off = 0; viu = False
while True:
    on = c.ligado(); viu = viu or on; off = 0 if on else off + 1
    if on: print(f'TICK {time.strftime("%H:%M:%S")} celular LIGADO: olhe a TELA (ultima conferencia ha {int(c.idade_conferencia())} s)', flush=True)
    if viu and off >= 3: print('TICK FIM: celular desligado', flush=True); break
    if not viu and off >= 40: print('TICK FIM: celular nunca ligou', flush=True); break
    time.sleep(30)
