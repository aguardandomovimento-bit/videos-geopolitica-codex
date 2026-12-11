"""(12/11 OPUS, ordem do usuario) Code ASSUME apos a legenda: abre 'Mais opcoes', liga 'Conteudo gerado por IA', fecha e clica Publicar; libera o rajada_tudo (flag).
uso (venv-whisper, dentro de ferramentas\\): python ia_rapido.py <perfil>
Sai 0 = publicado e flag liberada; sai 2 = parou SEM publicar (Code olha a tela: scratchpad ia_<perfil>.png)."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rajada as r, celular as c
perfil = sys.argv[1]; t0 = time.time()
FL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', '_trabalho', 'ia_flag_' + perfil + '.txt')
SHOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', '_trabalho', 'ia_' + perfil + '.png')
def fim(cod, m):
    c.foto().save(SHOT); print(m, '+%.0fs' % (time.time() - t0), flush=True); sys.exit(cod)
if c.status(c.PERFIS[perfil]) != 4: fim(2, 'celular NAO ligado')
c.ler_texto(c.foto().convert('RGB'))
x, y = r.esperar_txt('opcoes', 15); c.clicar(1062, y + 5, espera_mudar=False); time.sleep(2)
ia = None
for k in range(4):
    ia = r.achar('geradopor')
    if ia and 450 < ia[1] < 1060: break
    ia = None; c.arrastar(1131, 1000, 820); time.sleep(0.8)   # SO para cima (arrastar para baixo no topo fecha o sheet)
if not ia: fim(2, 'IA nao achada no sheet')
ok = False
for xx in (1248, 1262, 1270):
    if any(c.toggle_ligado(xx, ia[1] + d) for d in (0, 3, 6, -3)): ok = True; break
if not ok:
    c.clicar(1248, ia[1] + 5, espera_mudar=False); time.sleep(1.2)
    c.cancela_publico_controlado()   # (usuario 19/11)
    ok = any(c.toggle_ligado(xx, ia[1] + d) for xx in (1248, 1262, 1270) for d in (0, 3, 6, -3, 9))
c.foto().save(SHOT)
if not ok: fim(2, 'IA clicada mas NAO confirmada ligada (ver ' + SHOT + ')')
print('IA LIGADA +%.0fs' % (time.time() - t0), flush=True)
c.clicar(1274, 573, espera_mudar=False); time.sleep(1.2)   # fecha o sheet no X
try: x, y = c.esperar_icone('btn_publicar', timeout=8)
except c.Parar:
    c.clicar(1046, 1100, espera_mudar=False); time.sleep(1.2); x, y = c.esperar_icone('btn_publicar', timeout=8)
c.clicar(x, y, espera_mudar=False); open(FL, 'w').write('publicado')
print('PUBLICAR CLICADO +%.0fs' % (time.time() - t0), flush=True)
