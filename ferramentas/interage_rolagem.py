r"""INTERACAO DO FRENTE NA ROLAGEM (usuario 21/11): 3 likes + 1 salvamento + 1 comentario, espacados, so em video de NOTICIA. Pausa o script (CONGELA_FRENTE.flag), clica, marca o relogio (relogio.py) e solta.
Comentario: abre o painel e espera o Frente (COMENTARIO_FEITO.flag) com o script PAUSADO (max 110 s).
Coordenadas no referencial do SCRIPT (= tela + (942,229); janela do celular na tela em (20,101)-(358,841)): LIKE (330,566) | COMENTARIOS (330,616) | SALVAR (330,666) - ver MAPA_INTERACOES.md
Uso: python interage_rolagem.py <fim_hhmmss>"""
import os, sys, time, re, subprocess
R = r'C:\Users\namor\videos-geopolitica'; T = os.path.join(R, 'extrair', '_trabalho'); os.chdir(os.path.join(R, 'ferramentas')); sys.path.insert(0, os.getcwd())
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import celular as c
c.checa_stop = lambda: None   # helper pausa o SCRIPT pela flag; os cliques dele nao podem congelar
from PIL import ImageGrab
FLAG = os.path.join(T, 'CONGELA_FRENTE.flag'); ABERTO = os.path.join(T, 'COMENTARIO_ABERTO.flag'); FEITO = os.path.join(T, 'COMENTARIO_FEITO.flag')
LIKE, COM, SAVE = (1272, 795), (1272, 845), (1272, 895)   # coordenadas do SCRIPT = tela + (942,229) (celular._off); 21/11: com coordenadas de tela o clique caia fora da janela
PY = os.path.join(R, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
def marca(t): subprocess.run([PY, os.path.join(R, 'ferramentas', 'relogio.py'), 'marca', t], capture_output=True)
def tela():
    im = ImageGrab.grab(bbox=c._J(), all_screens=True); w, h = im.size
    tx = c.ler_texto(im.crop((0, int(h * .14), w, int(h * .86)))); return c._classifica_tela(tx), re.sub(r'\s+', ' ', tx)[:60]
def espera_news(ate):
    while time.time() < ate:
        try: cls, tx = tela()
        except Exception: cls, tx = 'neutro', ''
        if cls == 'news': return tx
        time.sleep(1.5)
    return None
def pausa(): open(FLAG, 'w').write('1'); time.sleep(2.8)
def solta():
    try: os.remove(FLAG)
    except OSError: pass
fim = time.mktime(time.strptime(time.strftime('%Y%m%d ') + sys.argv[1], '%Y%m%d %H%M%S')); passos = ['like', 'comentario', 'like+save', 'like']; ult = time.time() - 40
for p in passos:
    t_min = ult + 50
    while time.time() < t_min and time.time() < fim: time.sleep(1)
    tx = espera_news(fim)
    if not tx: print('sem video de noticia a tempo; pulou', p, flush=True); continue
    pausa()
    if tela()[0] != 'news': solta(); continue   # mudou de video enquanto congelava
    if p == 'comentario':
        c.clicar(*COM, espera_mudar=False); time.sleep(1.8); open(ABERTO, 'w').write(tx); print(time.strftime('%H:%M:%S'), 'COMENTARIO ABERTO (script pausado); video:', tx, flush=True)
        t0 = time.time()
        while not os.path.exists(FEITO) and time.time() - t0 < 110: time.sleep(0.5)
        try: os.remove(FEITO)
        except OSError: pass
        solta(); ult = time.time(); continue
    c.clicar(*LIKE, espera_mudar=False); marca('CURTIU | video: ' + tx)
    if 'save' in p: time.sleep(0.8); c.clicar(*SAVE, espera_mudar=False); marca('SALVOU | video: ' + tx)
    print(time.strftime('%H:%M:%S'), p, 'feito | video:', tx, flush=True); solta(); ult = time.time()
solta(); print('FIM interacoes', flush=True)
