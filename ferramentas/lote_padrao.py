r"""LOTE PADRAO RAPIDO (usuario 16/11): monta varios videos do modelo PADRAO em sequencia, sem o Code gastar tokens video a video.
Por video: montar_personagem.py (BANCO_ESTRITO=1) -> se o banco da pessoa acabar (FALTA_BANCO, saida 3) BAIXA fontes novas do YouTube
(baixa_pessoas_yt.py, nome completo + entrevista/discurso) e MONTA DE NOVO (ate 2x; depois monta tolerante) -> finaliza.py (hook_fx = efeitos do usuario no gancho)
-> folha_erros.py (folha p/ conferir). Takes NAO repetem no bloco: cursor do banco (seq_personagem.json) + janela 24 h (usados24) + hash visual.
uso (venv-whisper): python ferramentas\lote_padrao.py ferramentas\lote_atual.txt
   arquivo: uma linha por video:  realN|pessoa|ANTAG|TITULO LINHA 1|TITULO LINHA 2
Saida: extrair\postar\v3_realN.mp4 + log extrair\_trabalho\lote_padrao.log. NAO envia ao PDA (o Code envia com a ordem do usuario)."""
import os, sys, subprocess, re, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
PY = os.path.join(R, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
BUSCA = {'flavio': 'Flávio Bolsonaro', 'putin': 'Vladimir Putin', 'mendonca': 'André Mendonça ministro', 'nikolas': 'Nikolas Ferreira deputado', 'xi': 'Xi Jinping',
         'motta': 'Hugo Motta', 'davi': 'Davi Alcolumbre', 'moraes': 'Alexandre de Moraes', 'trump': 'Donald Trump', 'lula': 'Lula presidente', 'bolsonaro': 'Jair Bolsonaro',
         'zelensky': 'Zelensky', 'tarcisio': 'Tarcísio de Freitas', 'moro': 'Sergio Moro', 'michele': 'Michelle Bolsonaro', 'eduardo': 'Eduardo Bolsonaro', 'rubio': 'Marco Rubio',
         'dino': 'Flávio Dino', 'barroso': 'Luís Roberto Barroso', 'fux': 'Luiz Fux', 'gilmar': 'Gilmar Mendes', 'toffoli': 'Dias Toffoli', 'zanin': 'Cristiano Zanin'}
LOG = open('extrair/_trabalho/lote_padrao.log', 'a', encoding='utf-8')
def log(m): m = time.strftime('%H:%M:%S ') + m; print(m, flush=True); LOG.write(m + '\n'); LOG.flush()
def run(cmd, env=None, t=1500):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', env={**os.environ, 'PYTHONIOENCODING': 'utf-8', **(env or {})}, timeout=t)
    return r.returncode, (r.stdout or '') + (r.stderr or '')
for linha in open(sys.argv[1], encoding='utf-8'):
    if not linha.strip() or linha.startswith('#'): continue
    n, pessoa, antag, l1, l2 = [x.strip() for x in linha.split('|')]
    env = {'CAPA_TITULO': f'{l1}|{l2}', 'ANTAG': antag, 'FORCE': '1', 'BANCO_ESTRITO': '1'}
    for tent in range(4):
        if tent == 3: env['BANCO_ESTRITO'] = '0'   # baixou 2x e ainda falta: monta tolerante (avisa na folha) em vez de travar o lote
        log(f'{n} {pessoa} x {antag}: montando (tentativa {tent + 1}, estrito={env["BANCO_ESTRITO"]})')
        rc, out = run([PY, 'ferramentas/montar_personagem.py', n, pessoa], env)
        if rc == 0: break
        m = re.search(r'FALTA_BANCO \S+ (\w):(\w+)', out)
        if rc == 3 and m and tent < 2:
            quem = m.group(2); b = BUSCA.get(quem, quem)
            log(f'{n}: FALTA_BANCO de {quem} -> baixando do YouTube ({b})')
            rc2, o2 = run([PY, 'ferramentas/baixa_pessoas_yt.py', quem, f'{b} entrevista', f'{b} discurso'], {'NVID': '2', 'SEM_FOTOS': '1'}, 2400)
            log(f'{n}: download {quem} rc={rc2} ' + o2.strip()[-200:].replace('\n', ' | ')); continue
        if rc == 3: continue
        log(f'{n}: ERRO montagem rc={rc}: ' + out.strip()[-400:].replace('\n', ' | ')); break
    if rc != 0: continue
    rc, out = run([PY, 'ferramentas/finaliza.py', n.replace('real', '')])
    log(f'{n}: finaliza rc={rc} ' + out.strip()[-300:].replace('\n', ' | '))
    rc, out = run([PY, 'ferramentas/folha_erros.py', n])
    log(f'{n}: folha rc={rc} ' + out.strip()[-200:].replace('\n', ' | '))
log('LOTE FIM')
