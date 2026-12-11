r"""CONFIRMACAO DE POSTAGEM (usuario 18/11). O runner (bloco_run_v2) grava em extrair\_trabalho\confirmacoes_postagem.log uma PALAVRA MESTRE DE CONFIRMACAO unica ('POSTOU-<realN>-<codigo>') so quando CONSTATA a postagem na tela.
Quando um video INICIOU (log do plano) e NAO tem confirmacao (script acabou fora do normal, STOP, usuario assumiu, queda): o Frente/Codex PERGUNTA ao usuario 'o realN foi postado?'.
Resposta do usuario = palavra mestre: 'postou realN' / 'nao postou realN'.
uso: python ferramentas\confirma_postagem.py            -> lista os videos que precisam de pergunta
     python ferramentas\confirma_postagem.py --user 330 sim|nao   -> registra a resposta do usuario"""
import os, sys, re, glob, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = os.path.join(R, 'extrair', '_trabalho'); CF = os.path.join(T, 'confirmacoes_postagem.log')
def ler(f): return open(f, encoding='utf-8', errors='replace').read() if os.path.exists(f) else ''
if '--user' in sys.argv:
    n = sys.argv[sys.argv.index('--user') + 1]; r = sys.argv[sys.argv.index('--user') + 2].lower()
    cod = 'POSTOU' if r.startswith('s') else 'NAOPOSTOU'
    open(CF, 'a', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M:%S')} {cod}-{n}-USUARIO (resposta do usuario)\n")
    if cod == 'POSTOU':
        open(os.path.join(R, 'extrair', 'postagens_claude.txt'), 'a', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M')} real{n} POSTADO (confirmado pelo USUARIO; Frente nao constatou)\n")
        open(os.path.join(R, 'PASSAGEM_DA_FAIXA', 'REGISTRO_POSTADOS.csv'), 'a', encoding='utf-8').write(f"v3_real{n};{time.strftime('%d/%m/%Y')};(conta a conferir);POSTADO (confirmado pelo USUARIO);\n")
    print('registrado:', cod, n); sys.exit(0)
conf = ler(CF); pend = []
for lg in glob.glob(os.path.join(T, 'plano_*.log')):
    if time.time() - os.path.getmtime(lg) > 86400: continue
    for m in re.finditer(r'INICIO \S+ .*? (\d+) \[', ler(lg)):
        n = m.group(1)
        if not re.search(r'(POSTOU|NAOPOSTOU)-%s-' % n, conf) and n not in pend: pend.append(n)
if pend: print('PERGUNTAR AO USUARIO (script nao confirmou): o(s) video(s) real' + ', real'.join(pend) + ' foi/foram POSTADO(S)? Resposta = palavra mestre "postou realN" / "nao postou realN".')
else: print('todas as postagens iniciadas tem confirmacao')
