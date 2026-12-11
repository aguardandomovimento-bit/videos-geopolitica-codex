r"""SESSAO DE CALIBRACAO (usuario 21/11): liga UM celular (sem postar) para testar like/salvamento/comentario/aba Seguindo ao vivo. Uso: python ferramentas\calibra_liga.py <perfil>  (ex.: rpi)"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c
perfil = sys.argv[1] if len(sys.argv) > 1 else 'rpi'
pid = c.PERFIS[perfil]
print('ligando', perfil, time.strftime('%H:%M:%S'), flush=True)
c.ligar(pid); print('ligado', time.strftime('%H:%M:%S'), flush=True)
try: c.frente('AMIGO.SECRETO')
except Exception as e: print('frente erro', e)
time.sleep(15); print('pronto', time.strftime('%H:%M:%S'), flush=True)
