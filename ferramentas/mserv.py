r"""Servidor persistente (07/11): carrega OCR/celular UMA vez; le comandos de _cmd.txt e responde em _out.txt.
Comandos: ocr | click X Y | drag Y1 Y2 | tog X Y | pub | off <perfil> | quit. Cliente: bash ferramentas/mc.sh <comando>"""
import os, sys, time
import celular as c, rajada as r
D = os.path.dirname(os.path.abspath(__file__)); CMD = os.path.join(D, '_cmd.txt'); OUT = os.path.join(D, '_out.txt')
c.ler_texto(c.foto().convert('RGB')); print('pronto', flush=True)
while True:
    if not os.path.exists(CMD): time.sleep(0.1); continue
    a = open(CMD).read().split(); os.remove(CMD); c.ULTIMA_ACAO[0] = time.time(); o = ''
    try:
        if a[0] == 'click': c.clicar(int(a[1]), int(a[2]), espera_mudar=False); time.sleep(0.8); o = 'ok'
        elif a[0] == 'drag': c.arrastar(1131, int(a[1]), int(a[2])); time.sleep(0.8); o = 'ok'
        elif a[0] == 'tog': o = 'ligado' if c.toggle_ligado(int(a[1]), int(a[2])) else 'desligado'
        elif a[0] == 'pub': x, y = c.esperar_icone('btn_publicar', timeout=15); c.clicar(x, y, espera_mudar=False); o = 'publicar ' + time.strftime('%H:%M:%S')
        elif a[0] == 'off': c.desligar(c.PERFIS[a[1]]); o = 'off'
        elif a[0] == 'quit': open(OUT, 'w').write('bye'); break
        if a[0] in ('ocr', 'click', 'drag'): o += ' | ' + ' | '.join(f'{t}@{x},{y}' for t, x, y in r.ocr() if t.strip())
    except Exception as e: o = 'ERRO ' + str(e)
    open(OUT, 'w', encoding='utf-8').write(o)
