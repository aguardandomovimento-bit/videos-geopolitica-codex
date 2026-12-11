r"""TESTE DE CURTIR/SALVAR antes do bloco (usuario 15/11 noite; so com o usuario supervisionando). Liga o celular, vai ao feed PARA VOCE, curte 1 video e SALVA, confere (coracao vermelho / bookmark amarelo)
e imprime se funcionou; ajuda a calibrar SAVE_XY/SAVE_REG (grava extrair\_trabalho\teste_salvar.png). NAO posta, NAO desliga (deixa ligado p/ o usuario/Code ajustar).
uso: python ferramentas\teste_curtir_salvar.py <perfil> <TITULO_JANELA>        (so rode com ordem do usuario)"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c
perfil, titulo = sys.argv[1], sys.argv[2]
os.environ.setdefault('PAUSA_CODE', '1'); c.ligar(c.PERFIS[perfil]); time.sleep(5); c.frente(titulo)
print('Abra o TikTok no feed PARA VOCE (ou deixe o script achar); o teste espera 20 s...', flush=True); time.sleep(20)
c._espera(5, 8); c.curtir_seguindo(0, 1, com_salvar=True)
from PIL import ImageGrab
ImageGrab.grab(bbox=c.JANELA, all_screens=True).save(r'C:\Users\namor\videos-geopolitica\extrair\_trabalho\teste_salvar.png')
print('RESULTADO curtido=%s salvo=%s (celular continua LIGADO)' % (c.curtido(), c.salvo()))
