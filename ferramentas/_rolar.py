import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c
c.ULTIMA_ACAO[0] = time.time(); d = c.duracao_rolagem()
open('extrair/_trabalho/rolagem2.log', 'w').write('rolagem %d\n' % d); c.rolar(d)
open('extrair/_trabalho/rolagem2.log', 'a').write('ROLAGEM_FIM\n')
