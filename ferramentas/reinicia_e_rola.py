r"""REINICIA O CELULAR E CONTINUA A ROLAGEM (usuario 18/11): script preso (live, painel de loja...) e o Frente nao conseguiu resolver apos 2-3 alternativas -> DESLIGA, RELIGA o MESMO celular e retoma a etapa de rolagem (+ verificacao pos-post).
uso: python ferramentas\reinicia_e_rola.py <perfil> [segundos_de_rolagem=180]"""
import sys,time,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import celular as c, rajada as r
perfil=sys.argv[1]; seg=int(sys.argv[2]) if len(sys.argv)>2 else 180
pid=c.PERFIS[perfil]
print('desligando',perfil,flush=True); c.desligar(pid); time.sleep(12)
c.ligar(pid); time.sleep(25)
print('religado; tela:',' | '.join(t for t,x,y in r.ocr())[:250],flush=True)
r.PERFIL_ATUAL[0]=perfil
c.clicar(994,1045,espera_mudar=False); time.sleep(3)   # aba Inicio
c.rolar(seg)
r.verifica_pos_post()
