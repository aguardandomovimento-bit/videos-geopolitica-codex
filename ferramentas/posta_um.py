r"""POSTA UM VIDEO, INDIVIDUAL (usuario 20/11: acabou o post em lote/bloco/cronograma).
Uso (venv-whisper): python ferramentas/posta_um.py "<Conta>" <video.mp4> "<legenda generica>" "<#hash1 #hash2 #hash3>"
Ex.: python ferramentas\posta_um.py "Nando Nobre" "G:\Meu Drive\PDA\x.mp4" "O dia segue agitado" "#noticias #lula #direita"
Copia o video p/ a pasta da conta no Drive, cria textos\realN_postar.txt (2 linhas) e lanca UM job via lanca_bloco (--modo=teste). O realN vem do nome do arquivo (realNNN)."""
import sys, os, re, json, shutil, subprocess
R = r'C:\Users\namor\videos-geopolitica'; os.chdir(R)
conta, arq, legenda, tags = sys.argv[1:5]
m = json.load(open(os.path.join(R, 'ferramentas', 'contas_postagem.json'), encoding='utf-8'))
if conta not in m: sys.exit('conta desconhecida: ' + conta + ' | contas: ' + ', '.join(m))
n = re.search(r'real(\d+)', os.path.basename(arq)); n = int(n.group(1)) if n else sys.exit('o nome do arquivo precisa ter realN')
# (usuario 25/11 19:06) LEGENDA/HASHTAG SEMPRE BATIDA COM O USUARIO: so posta se realN estiver em extrair/_trabalho/LEGENDAS_APROVADAS.txt (1 por linha, "realN|legenda|hashtags"; a legenda postada deve ser a aprovada). Pode prejudicar o desempenho se o Frente escolher sozinho.
_ap = {}
try:
    for _l in open(R + r'\extrair\_trabalho\LEGENDAS_APROVADAS.txt', encoding='utf-8'):
        _p = _l.rstrip('\n').split('|')
        if len(_p) >= 3: _ap[_p[0].strip().lower().replace('real', '')] = (_p[1].strip(), _p[2].strip())
except Exception: pass
if str(n) not in _ap: sys.exit(f'BLOQUEADO (usuario 25/11): legenda/hashtags de real{n} NAO aprovadas pelo usuario. Mande a lista ao usuario e grave em LEGENDAS_APROVADAS.txt so o que ele aprovar.')
legenda, tags = _ap[str(n)]
# (usuario 27/11 11:52) ORDEM DO BLOCO: nao pula conta. extrair/_trabalho/ORDEM_BLOCO.txt ("Conta|realN" na ordem Ronaldo->Fagner); so posta se TODOS os anteriores estiverem POSTADOS
# (PERFIL_CONFIRMADO_<n>.txt com 'postado' ou REGISTRO_POSTADOS.csv com v3_real<n>). PULAR_ORDEM=1 so com ordem expressa do usuario.
import os as _o, sys as _s
if _o.path.exists(r'C:\Users\namor\videos-geopolitica\extrair\_trabalho\MODO_MANUAL.txt') and _o.environ.get('FORCA_SCRIPT') != '1': _s.exit('MODO_MANUAL.txt existe: houve falha; o Frente assume TUDO MANUAL (sem script). Apague o arquivo so com ordem do usuario.')   # (usuario 28/11 19:10)
try:
    _ord = [l.strip().split('|') for l in open(R + r'\extrair\_trabalho\ORDEM_BLOCO.txt', encoding='utf-8') if '|' in l]
    _contas = [x[0] for x in _ord]
    if conta in _contas and os.environ.get('PULAR_ORDEM') != '1':
        _reg = open(R + r'\PASSAGEM_DA_FAIXA\REGISTRO_POSTADOS.csv', encoding='utf-8', errors='ignore').read()
        def _postado(k):
            f = R + rf'\extrair\_trabalho\PERFIL_CONFIRMADO_{k}.txt'
            if os.path.exists(f):
                t = open(f, encoding='utf-8', errors='ignore').read().lower()
                if ' postado' in t and 'nao_postado' not in t: return True
            return f'v3_real{k};' in _reg
        _falta = [f'{c_}(real{k_})' for c_, k_ in _ord[:_contas.index(conta)] if not _postado(k_)]
        if _falta: sys.exit('BLOQUEADO (usuario 27/11): ordem do bloco; antes poste/confirme: ' + ', '.join(_falta))
except FileNotFoundError: pass
open(f'textos/real{n}_postar.txt', 'w', encoding='utf-8').write(legenda.strip() + '\n' + tags.replace(',', ' ').strip() + '\n')
a = m[conta]; dst = f"G:/Meu Drive/contas/{a['pasta']}"; os.makedirs(dst, exist_ok=True)
if not os.path.exists(f'{dst}/real{n}.mp4'): shutil.copy(arq, f'{dst}/real{n}.mp4')
plano = [{'perfil': a['perfil'], 'titulo': a['titulo'], 'pasta': a['pasta'], 'contas': [{'video': n, 'icone': a['icone'], 'conta': conta, 'arq': arq.replace(chr(92), '/')}]}]
pj = f'extrair/_trabalho/plano_um_real{n}.json'; json.dump(plano, open(pj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
env = dict(os.environ, KEEP='1', TESTE='1', ENTRE_CELULARES_MIN='0,0', ESPERA_MESMO_CEL_S='0', PYTHONIOENCODING='utf-8', POSTA_UM='1')
try: os.remove('extrair/_trabalho/fila_postagem.PARADA')
except OSError: pass
import time
_arqd = f'{dst}/real{n}.mp4'; _esp = int(os.environ.get('SYNC_ESPERA_S', '300')); _falta = max(0, _esp - (time.time() - os.path.getmtime(_arqd)))   # (usuario 21/11) da o intervalo p/ o video RENDERIZAR/sincronizar no Drive ANTES de ligar o celular (relogio real)
_cmd = [sys.executable, 'ferramentas/lanca_bloco.py', pj, '--modo=teste']
if _falta > 1:
    _w = "import time,subprocess,sys; time.sleep(%d); subprocess.Popen(%r, stdout=open(%r,'w'), stderr=subprocess.STDOUT, creationflags=0x08000000)" % (_falta, _cmd, f'extrair/_trabalho/posta_um_real{n}.log')
    subprocess.Popen([sys.executable, '-c', _w], env=env, creationflags=0x08000000)   # espera destacada; o celular so liga depois
    print(f'AGUARDANDO {int(_falta)} s (Drive renderiza) e depois liga o celular as ~{time.strftime("%H:%M:%S", time.localtime(time.time() + _falta))} (Brasilia)')
else: subprocess.Popen(_cmd, env=env, stdout=open(f'extrair/_trabalho/posta_um_real{n}.log', 'w'), stderr=subprocess.STDOUT, creationflags=0x08000000)
print(f'LANCADO individual: {conta} real{n}; log extrair/_trabalho/plano_um_real{n}.log')
# (23/11 usuario) VIGIA AUTOMATICO: o fiscal de 30 s (le a TELA, nao log) sobe junto com o post, sozinho, e grava alertas em extrair/_trabalho/VIGIA_real{n}.txt (o Frente monitora UM arquivo; so anomalias). Falha do vigia nao afeta o post.
try:
    _fv = os.path.join(R, 'ferramentas', 'fiscal30.py'); _py = sys.executable
    subprocess.Popen([_py, '-u', _fv], cwd=R, env=dict(os.environ, PYTHONIOENCODING='utf-8'), stdout=open(f'extrair/_trabalho/VIGIA_real{n}.txt', 'w', encoding='utf-8'), stderr=subprocess.DEVNULL, creationflags=0x08000000)
    print(f'VIGIA: extrair/_trabalho/VIGIA_real{n}.txt')
except Exception as _e: print('vigia nao subiu:', str(_e)[:80])
