r"""(usuario 23/11) CONFERENCIA AO VIVO (prints/logs chegam ATRASADOS: nao decidir por eles). Uso: python ferramentas/confere_aovivo.py <perfil> [--fica]
Liga o celular, clica 'Tentar novamente' (queda do MoreLogin) se houver, abre Perfil, salva print e le por OCR o topo da grade. Horario = relogio da maquina (Brasilia).
Se aparecer REMOCAO/violacao/restricao: DESLIGA e grava CHAMADO_FRENTE 'DECISAO DO USUARIO' (automacao nao decide; Frente aguarda o usuario). Sem --fica, desliga no fim."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.dirname(os.path.abspath(__file__)))
import celular as c, rajada as r
p = sys.argv[1]; pid = c.PERFIS[p]; T = os.path.join('..', 'extrair', '_trabalho')
def h(): return time.strftime('%H:%M:%S')
c.ligar(pid); print(h(), 'AOVIVO ligado', p, flush=True); time.sleep(20)
for _ in range(8):
    it = r.ocr(); tx = ' '.join(t for t, x, y in it)
    b = r.achar('Tentar novamente', it)
    if b: c.clicar(b[0], b[1], espera_mudar=False); print(h(), 'AOVIVO clicou Tentar novamente', flush=True); time.sleep(15); continue
    pos = r.achar('Perfil', it)
    if pos: c.clicar(pos[0], pos[1], espera_mudar=False); time.sleep(8); break
    c.clicar(1046, 1100, espera_mudar=False); time.sleep(4)   # voltar ate a barra inferior
png = c.salvar('AOVIVO_' + p + '_' + time.strftime('%H%M%S')); tx = ' | '.join(t for t, x, y in r.ocr())
al = [k for k in ('removido', 'violou', 'diretrizes', 'restrito', 'infrac', 'suspens', 'banid') if k in tx.lower()]
print(h(), 'AOVIVO perfil', p, 'print=', png, '| ocr:', tx[:300], flush=True)
if al:
    c.desligar(pid); msg = f'{h()} DECISAO DO USUARIO: {p} alerta {al} no perfil -> celular DESLIGADO; Frente aguarda o usuario (nao repostar)'
    open(os.path.join(T, 'CHAMADO_FRENTE.txt'), 'a', encoding='utf-8').write(msg + '\n'); print(msg, flush=True); sys.exit(2)
if '--fica' not in sys.argv: c.desligar(pid); print(h(), 'AOVIVO desligado', p, flush=True)
