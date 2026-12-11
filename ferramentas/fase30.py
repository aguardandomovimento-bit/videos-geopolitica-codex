r"""FASES DO POST PELA TELA (usuario 21/11): a cada 30 s olha a TELA do celular (OCR da janela, nao log) e imprime UMA linha so quando a fase MUDA, com o relogio da maquina (Brasilia).
O Frente marca relogio.py em cada fase e age (print, pausa_frente.py, likes/comentarios). Encerra sozinho depois de 3 ciclos sem celular depois de ter havido celular.
Uso: python -u ferramentas\fase30.py"""
import os, sys, time, re
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
R = r'C:\Users\namor\videos-geopolitica'; os.chdir(os.path.join(R, 'ferramentas')); sys.path.insert(0, os.getcwd())
import celular as c
from PIL import ImageGrab
def fase():
    try: im = ImageGrab.grab(bbox=c._J(), all_screens=True)
    except Exception: return 'SEM_CELULAR', ''
    try: tx = c.ler_texto(im)
    except Exception: return 'TELA_ILEGIVEL', ''
    n = re.sub(r'[^a-z0-9#% ]', '', tx.lower())
    if 'perfis' in n and 'proxy' in n and 'grupos' in n: return 'SEM_CELULAR', ''   # so o MoreLogin na tela = celular desligado
    if 'publicar' in n and ('hashtag' in n or 'legenda' in n or 'descri' in n or 'rascunhos' in n): return 'EDITOR_PUBLICAR', n[:70]
    if re.search(r'\d+ ?%', n) and ('envi' in n or 'upload' in n or 'public' in n): return 'UPLOAD', n[:70]
    if 'somente para voce' in n or 'processando' in n: return 'PUBLICADO_PROCESSANDO', n[:70]
    if 'seguidores' in n and 'curtidas' in n: return 'PERFIL', n[:70]
    if 'analises' in n and 'conteudo' in n and not any(k in n for k in ('real4', 'publicar', 'previsualiz', 'hashtag', '#')): return 'STUDIO_GERENCIAR', n[:70]
    if 'para voce' in n or 'seguindo' in n or 'amigos' in n: return 'FEED', n[:70]
    return 'OUTRA', n[:70]
ant = None; vazio = 0; visto = False
while True:
    f, t = fase()
    if f == 'SEM_CELULAR': vazio += 1
    else: vazio = 0; visto = True
    if f != ant and f in ('PERFIL', 'STUDIO_GERENCIAR') and not os.path.exists(os.path.join(R, 'extrair', '_trabalho', 'provas', 'POSTAGEM_' + f + '.flag')):
        try: ImageGrab.grab(bbox=c._J(), all_screens=True).save(os.path.join(R, 'extrair', '_trabalho', 'provas', time.strftime('%H%M%S_') + 'POSTAGEM_' + f + '.png')); print('  (print da postagem salvo em provas)', flush=True)
        except Exception: pass
    if f != ant: print(time.strftime('%H:%M:%S'), 'FASE', f, '|', t, flush=True); ant = f
    if visto and vazio >= 3: print(time.strftime('%H:%M:%S'), 'FIM celular desligado'); break
    time.sleep(30)
