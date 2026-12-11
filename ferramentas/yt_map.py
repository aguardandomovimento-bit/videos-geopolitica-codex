r"""(27/11) MAPEADOR do YouTube no celular MoreLogin (Frente): ajuda a descobrir as telas por OCR.
Uso: python ferramentas\yt_map.py ocr | clica X Y | home | volta | texto "abc" | acha "Texto"   (sempre imprime o OCR com coordenadas no fim)
NUNCA clicar em Enviar/Publicar/Postar com isto sem ordem do usuario."""
import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c, rajada as r
c.ler_texto(c.foto().convert('RGB'))
a = sys.argv[1:] or ['ocr']
if a[0] == 'clica': c.clicar(int(a[1]), int(a[2]), espera_mudar=False); time.sleep(float(a[3]) if len(a) > 3 else 3)
elif a[0] == 'home': c.clicar(1131, 1093, espera_mudar=False); time.sleep(3)
elif a[0] == 'volta': c.clicar(1046, 1100, espera_mudar=False); time.sleep(2)
elif a[0] == 'texto': c.digitar(a[1]); time.sleep(1)
elif a[0] == 'acha':
    p = r.achar(a[1]); print('ACHOU', a[1], p)
    if p and len(a) > 2 and a[2] == 'clica': c.clicar(p[0] + 8, p[1] + 5, espera_mudar=False); time.sleep(4)
for t, x, y in r.ocr(): print('%4d %4d  %s' % (x, y, t.encode('ascii', 'replace').decode()))
