r"""O FRENTE PAUSA O SCRIPT NA HORA (usuario 21/11): pausa automatica perde horas; o Frente confere a cada 30 s (fiscal30), PAUSA aqui, assume as tarefas dele (likes, salvamento, comentarios) e SOLTA.
Uso: python ferramentas\pausa_frente.py pausar | soltar | estado   (o script congela na proxima acao do celular, ate 900 s)"""
import os, sys
F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'extrair', '_trabalho', 'CONGELA_FRENTE.flag'); a = sys.argv[1] if len(sys.argv) > 1 else 'estado'
if a == 'pausar': open(F, 'w').write('1'); print('script PAUSADO (congela na proxima acao)')
elif a == 'soltar':
    if os.path.exists(F): os.remove(F)
    print('script LIBERADO')
else: print('pausado' if os.path.exists(F) else 'livre')
