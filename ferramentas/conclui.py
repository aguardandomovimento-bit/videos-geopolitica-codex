r"""CONCLUI A POSTAGEM A PARTIR DA TELA 'Mais opcoes' / publicacao (Frente, 18/11): usado quando o runner caiu na pausa de falha com tudo ja configurado (IA, pesquisa, HQ ligados; direitos desligado) e o Frente conferiu.
Fecha o sheet (voltar), confere por OCR a tela de publicacao, clica Publicar, ROLA 7-8 min (likes/salvar), abre o Perfil, confere a capa e registra. uso: python ferramentas\conclui.py <perfil> <realN> [palavra_da_capa]
NAO desliga o celular (o Frente desliga depois de ler a saida)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c, rajada
perfil, n = sys.argv[1], sys.argv[2]; capa = sys.argv[3].lower() if len(sys.argv) > 3 else ''
if rajada.achar('geradopor') or rajada.achar('Maisop') and not rajada.achar('Publicar'):
    c.clicar(1047, 1093, espera_mudar=False); time.sleep(3)   # voltar fecha o sheet
p = rajada.achar('Publicar')
if not p: print('ERRO: botao Publicar nao achado'); sys.exit(2)
c.clicar(p[0] + 10, p[1] + 4, espera_mudar=False); time.sleep(8); print('PUBLICAR clicado', time.strftime('%H:%M:%S'), flush=True)
os.environ['CHECKIN'] = '0'; rajada.PERFIL_ATUAL[0] = perfil; rajada.fase3()
it = rajada.ocr(); pf = rajada.achar('Perfil', it)
if pf: c.clicar(pf[0], pf[1], espera_mudar=False); time.sleep(5)
tx = ' | '.join(t for t, x, y in rajada.ocr()); print('PERFIL:', tx[:500])
ok = (capa and capa in rajada._n(tx)) if capa else None
print('CAPA NO PERFIL:', ok)
