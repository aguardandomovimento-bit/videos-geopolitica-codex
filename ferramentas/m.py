r"""Controle manual curto (07/11): python m.py ocr | click X Y | drag X Y1 Y2 | tog X Y | pub | off <perfil>
Cada chamada = 1 acao + dump de TEXTO (sem imagem). Uso: eu comando a etapa Mais opcoes/IA/HQ."""
import sys, time
import celular as c, rajada as r
a = sys.argv[1:]
c.ler_texto(c.foto().convert('RGB')); c.ULTIMA_ACAO[0] = time.time()
def dump():
    print(' | '.join(f'{t}@{x},{y}' for t, x, y in r.ocr() if t.strip()))
if a[0] == 'click': c.clicar(int(a[1]), int(a[2]), espera_mudar=False); time.sleep(1.5)
elif a[0] == 'drag': c.arrastar(1131, int(a[1]), int(a[2])); time.sleep(1.2)
elif a[0] == 'tog': print('ligado' if c.toggle_ligado(int(a[1]), int(a[2])) else 'desligado'); sys.exit()
elif a[0] == 'pub':
    x, y = c.esperar_icone('btn_publicar', timeout=20); c.clicar(x, y, espera_mudar=False); print('publicar', time.strftime('%H:%M:%S')); sys.exit()
elif a[0] == 'off': c.desligar(c.PERFIS[a[1]]); print('off'); sys.exit()
dump()
