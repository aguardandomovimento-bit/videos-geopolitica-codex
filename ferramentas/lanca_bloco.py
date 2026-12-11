"""Lancador seguro de plano de postagem (MERIDIANO 11/11): valida o plano, confere que NENHUM celular esta ligado, lanca bloco_run em segundo plano e so diz OK depois de ver 'INICIO' no log.
Uso: python lanca_bloco.py <plano.json> [intervalo_min=8]"""
import sys, os, json, time, subprocess

try: subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guarda_inativo.py')], creationflags=0x08000000)   # (18/11) GUARDA: tela parada 3 min = desliga celular (instancia unica)
except Exception: pass
R = r'C:\Users\namor\videos-geopolitica'; os.chdir(R); sys.path.insert(0, os.path.join(R, 'ferramentas'))
_a = [a for a in sys.argv[1:] if not a.startswith('--modo')]; _m = next((a.split('=')[1] for a in sys.argv[1:] if a.startswith('--modo=')), os.environ.get('MODO', 'casa' if os.environ.get('CASA') == '1' else 'viagens'))   # (13/11) --modo=casa|viagens
# (usuario 14/11 noite) TRES MODOS:
#   casa  = script PARA na etapa da LEGENDA e do conteudo de IA; o USUARIO posta; depois o script ROLA o feed parando no CORACAO (curtidas)
#   teste = VIAGENS TESTE: usuario EM CASA SUPERVISIONANDO/operando junto -> script posta sozinho, mas NUNCA desliga o celular (KEEP=1: sem vigia, falha deixa ligado),
#           UMA tentativa so, sem 'dado como postado', e o Code NAO relanca/religa nada sem ordem. Serve p/ ajustar o script.
#   avera = VIAGENS AVERA: usuario DISTANTE (como 14/11 manha) -> todas as travas: vigia 2 min, falha desliga, 2 tentativas, 2 falhas = pula. ('viagens' = avera)
if _m == 'viagens': _m = 'avera'
if _m not in ('casa', 'teste', 'avera'): print('modo invalido:', _m, '(casa|teste|avera)'); sys.exit(2)
if _m == 'avera' and not os.path.exists(os.path.join(R, 'extrair', '_trabalho', 'viagens_liberado_pelo_usuario.txt')):   # (usuario 14/11 tarde) avera SO depois de muitos treinos supervisionados; o usuario cria o arquivo quando liberar
    print('AVERA BLOQUEADO: o usuario cria extrair\\_trabalho\\viagens_liberado_pelo_usuario.txt para liberar (use --modo=teste com ele presente).'); sys.exit(2)
if _m == 'teste': os.environ['KEEP'] = '1'; os.environ['TESTE'] = '1'
os.environ['MODO'] = 'viagens' if _m in ('teste', 'avera') else 'casa'; os.environ['MODO_REAL'] = _m; print('MODO:', _m)
pl = _a[0]; it = _a[1] if len(_a) > 1 else '8'
plano = json.load(open(pl, encoding='utf-8-sig')); erros = []
if sum(len(_c['contas']) for _c in plano) > 1 and os.environ.get('LOTE') != '1': print('LOTE ELIMINADO (usuario 20/11): so posts INDIVIDUAIS (1 video, 1 conta); use ferramentas/posta_um.py'); sys.exit(2)   # LOTE=1 reativa
import celular as c
_sf = set(open(os.path.join(R, 'extrair', '_so_facebook.txt')).read().split()) if os.path.exists(os.path.join(R, 'extrair', '_so_facebook.txt')) else set()   # (usuario 13/11) videos derrubados no TikTok: SO Facebook
for cel in plano:
    for ct in cel['contas']:
        if ('real' + str(ct.get('video')).replace('real', '')) in _sf: erros.append('video SO-FACEBOOK (derrubado no TikTok): ' + str(ct.get('video')))
for cel in plano:
    if cel['perfil'] not in c.PERFIS: erros.append('perfil desconhecido ' + cel['perfil'])
    for ct in cel['contas']:
        if not os.path.exists(ct['arq']): erros.append('arquivo nao existe: ' + ct['arq'])
        else:   # (Opus 14/11, usuario) conta MONETIZADA = so longo; demais = so curtinho (ferramentas\contas_tipo.py)
            from contas_tipo import confere as _ct_conf; _e = _ct_conf(ct['conta'], ct['arq'])
            if _e and os.environ.get('NICHO_LIVRE', '1') != '1': erros.append('CONTA ERRADA: ' + _e)   # (usuario 20/11) trava de nicho removida (NICHO_LIVRE=0 volta)
# (18/11) PRE-VOO antes de ligar qualquer celular: copia no Drive existe e esta sincronizada (>= 5 min), pasta da conta existe, nenhuma PAUSA velha
import shutil
for cel in plano:
    for ct in cel['contas']:
        _n = ct.get('video') or ct.get('rotulo'); _arqd = f'real{_n}.mp4' if str(_n).isdigit() else f'{_n}.mp4'
        _pd = os.path.join(r'G:\Meu Drive\contas', cel.get('pasta', '')); _dst = os.path.join(_pd, _arqd)
        if not os.path.isdir(_pd): erros.append('pasta do Drive nao existe: ' + _pd); continue
        if not os.path.exists(_dst):
            try: shutil.copy2(ct['arq'], _dst); erros.append(f'PRE-VOO: {_arqd} NAO estava no Drive; copiei agora -> espere >= 5 min p/ sincronizar e lance de novo')
            except Exception as e: erros.append('PRE-VOO: nao consegui copiar p/ o Drive: ' + str(e)[:80])
        elif time.time() - os.path.getmtime(_dst) < int(os.environ.get('SYNC_MIN_S', '0')): erros.append(f'PRE-VOO: {_arqd} no Drive ha menos de 5 min (sincronizando); espere')
try: os.remove(os.path.join(c.VIGIA, 'PAUSA.json')) if time.time() - os.path.getmtime(os.path.join(c.VIGIA, 'PAUSA.json')) > 300 else None
except OSError: pass
for n, p in c.PERFIS.items():
    if c.status(p) == 4: erros.append(f'celular {n} ja LIGADO')
if erros: print('PLANO RECUSADO:', *erros, sep='\n - '); sys.exit(2)
log = pl.replace('.json', '.log'); open(log, 'w').close()
try: subprocess.Popen([os.path.join(R, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe'), 'ferramentas/funcionarios.py', '--loop'], creationflags=0x08000000, stdout=open(os.path.join(R, 'extrair', '_trabalho', 'FUNCIONARIOS_STATUS.txt'), 'w'))   # (18/11) painel a cada 2 min
except Exception: pass
subprocess.Popen([os.path.join(R, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe'), '-u', 'ferramentas/bloco_run_v2.py' if os.path.exists(os.path.join(R, 'ferramentas', 'bloco_run_v2.py')) else 'ferramentas/bloco_run.py', pl, '', it], stdout=open(log, 'a', encoding='utf-8'), stderr=subprocess.STDOUT, env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}, creationflags=0x00000008 | 0x00000200)
for _ in range(45):
    time.sleep(2)
    if 'INICIO' in open(log, encoding='utf-8', errors='replace').read(): print('LANCADO e INICIADO:', log); sys.exit(0)
print('NAO INICIOU em 90 s; ver', log); sys.exit(3)
