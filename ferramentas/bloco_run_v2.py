r"""ORQUESTRADOR DE BLOCO (BOREAL 10/11): posta em sequencia, UM celular por vez, via rajada_tudo.py. Para NA PRIMEIRA falha (celular fica como esta; o Code assume).
uso (venv-whisper): python ferramentas\bloco_run.py <plano.json> [HH:MM inicio] [intervalo_min=10]
plano.json = [{"perfil":"opina","titulo":"AMIGO.SECREOPINA","pasta":"ronaldo","contas":[{"video":177,"icone":"tiktok","conta":"Ronaldo Batista"},{"video":178,"icone":"studio","conta":"cassio.braga37"}]}, ...]
Por video: hashtags_bloco.py (se faltar) -> copia p/ G:\Meu Drive\contas\<pasta>\realN.mp4 -> rajada_tudo (exit 0 = CONSTATADO) -> registra (REGISTRO_POSTADOS.csv + postagens_claude.txt) -> USADO=APAGADO (copias p/ _lixo\postados_<data>)."""
import sys, os, json, time, glob, shutil, subprocess, datetime

try: subprocess.Popen([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'guarda_inativo.py')], creationflags=0x08000000)   # (18/11) GUARDA: tela parada 3 min = desliga celular (instancia unica)
except Exception: pass
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe'); ENV = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
plano = json.load(open(sys.argv[1], encoding='utf-8-sig'))    # (MERIDIANO) tolera BOM
ini = sys.argv[2] if len(sys.argv) > 2 else None; INT = float(sys.argv[3]) if len(sys.argv) > 3 else 10
LOG = os.path.splitext(sys.argv[1])[0] + '.log'; DRIVE = r'G:\Meu Drive'; DIA = time.strftime('%d-%m')
def log(m):
    s = time.strftime('%H:%M:%S ') + m; open(LOG, 'a', encoding='utf-8').write(s + '\n'); print(s, flush=True)
if ini:
    h, m = map(int, ini.split(':')); alvo = datetime.datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)
    while datetime.datetime.now() < alvo: time.sleep(5)
sys.path.insert(0, os.path.join(ROOT, 'ferramentas')); import celular as C
for _f in (C.DESLIGAR, C.RETOMAR):   # (16/11) MISSAO: sinais velhos de outra missao nao valem
    try: os.remove(_f)
    except OSError: pass
_ATIVO = [time.time()]; _FILHO = [None]   # (usuario 14/11 tarde) VIGIA EXTERNO: celular ligado > 2 min sem script agindo (rajada_tudo terminou/morreu e o celular ficou ligado) = DESLIGA. Dentro do rajada_tudo vale o vigia de 120 s dele (rajada.vigia).
def _vigia_externo():
    import threading
    def run():
        while True:
            time.sleep(10)
            if _FILHO[0] is not None and _FILHO[0].poll() is None: _ATIVO[0] = time.time(); continue
            if os.environ.get('KEEP') == '1' or os.environ.get('CASA') == '1' or time.time() - _ATIVO[0] < 120: continue
            if C.MISSAO and not os.path.exists(C.DESLIGAR): continue   # (usuario 16/11) MISSAO: celular nunca desliga sozinho; so por decisao do Code (vigia DESLIGAR.txt)
            for _nm, _pid in C.PERFIS.items():
                try:
                    if C.status(_pid) == 4: C.desligar(_pid); log(f'VIGIA EXTERNO: {_nm} ligado > 2 min sem acao do script -> DESLIGADO')
                except Exception: pass
            _ATIVO[0] = time.time()
    threading.Thread(target=run, daemon=True).start()
_vigia_externo()
def hashtags(n):  # n = numero (realN) ou rotulo de texto proprio (ex.: esperanca_esq_lula)
    n = f'real{n}' if str(n).isdigit() else n; f = f'textos/{n}_postar.txt'
    if not os.path.exists(f): subprocess.run([PY, 'ferramentas/hashtags_bloco.py', n], env=ENV, capture_output=True)
    _l = [l.strip() for l in open(f, encoding='utf-8').read().split(chr(10)) if l.strip()]
    return (_l[0] + ' ' + _l[-1]) if len(_l) > 1 else _l[-1]  # (ALBA 10/11) legenda generica + hashtags (2 linhas)
def usado_apagado(n, pasta):
    nm = f'v3_real{n}' if str(n).isdigit() else n; arqd = f'real{n}.mp4' if str(n).isdigit() else n + '.mp4'
    dst = os.path.join('_lixo', 'postados_' + DIA); os.makedirs(dst, exist_ok=True)
    if os.environ.get('APAGA_POSTADO') != '1': return 'MANTIDO (usuario 17/11: pergunta antes se vai ao Facebook; so apaga se NAO)'   # pos-postagem: Gerente PERGUNTA 'vai usar no Facebook?'; GARI/para_lixo apaga depois
    cand = [f'extrair/postar/{nm}.mp4', f'refinamento/{nm}.mp4', f'banco_aprovados_modelo/{nm}.mp4'] + glob.glob(f'triagem_videos/*/{nm}.mp4') + glob.glob(f'{DRIVE}/PDA/*{nm.replace("v3_", "")}[_.]*') + [f'{DRIVE}/contas/{pasta}/{arqd}']
    mv = []
    for f in cand:
        if os.path.exists(f):
            d = os.path.join(dst, os.path.basename(os.path.dirname(f)) + '__' + os.path.basename(f))
            try: shutil.move(f, d); mv.append(os.path.basename(os.path.dirname(f)))
            except Exception as e: log(f'  aviso mover {f}: {e}')
    return '+'.join(mv)
pend = []
for k, cel in enumerate(plano):
    for j, ct in enumerate(cel['contas']):
        n = ct.get('video') or ct['rotulo']; src = ct.get('arq') or f'extrair/postar/v3_real{n}.mp4'; arqd = f'real{n}.mp4' if str(n).isdigit() else f'{n}.mp4'
        if not os.path.exists(src): log(f'PARAR: falta {src}'); sys.exit(2)
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout or 0)
        if dur < 60.0 and os.environ.get('DUR_BLOQUEIA', '0') == '1': log(f'PARAR: real{n} tem {dur:.1f} s (<60 s NAO monetiza). Trocar o video do plano.'); sys.exit(3)
        if dur < 61.0: log(f'AVISO: real{n} tem {dur:.1f} s (<61 s; regra 1:02-1:04); segue (usuario 21/11: sem travas; so o usuario rejeita)')   # (21/11 15:20 o post do real423 (60,7 s) foi PARADO por esta trava)
        if os.path.getsize(src) > 40e6:  # (ALBA 10/11) arquivo grande trava upload no Studio: usa copia leve (original intacto)
            lv = f'extrair/_trabalho/leve_{arqd}'
            if not os.path.exists(lv): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-c:v', 'libx264', '-crf', '25', '-preset', 'veryfast', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'copy', '-movflags', '+faststart', lv])
            src = lv
        tags = hashtags(n); pasta_dir = f"{DRIVE}/contas/{cel['pasta']}"; os.makedirs(pasta_dir, exist_ok=True)
        (os.path.exists(f'{pasta_dir}/{arqd}') and os.path.getsize(f'{pasta_dir}/{arqd}') == os.path.getsize(src)) or shutil.copy(src, f'{pasta_dir}/{arqd}'); log(f"INICIO {cel['perfil']} {ct['conta']} {n} [{ct['icone']}] {tags}")
        ok = False; _t0 = time.time(); publicou = False
        # (usuario 16/11) SENTINELA: criada ao iniciar, apagada so em fim CONHECIDO. Se ja existe = a sessao anterior CAIU (STOP, usuario desligou, crash) numa possivel postagem
        # -> rajada_tudo vai ANTES ao perfil, tira print e PAUSA p/ o Code olhar (nunca decidir por log). Exit 8 = ja estava postado (Code viu no print).
        os.makedirs('extrair/_trabalho/postando', exist_ok=True); _sen = f"extrair/_trabalho/postando/{cel['perfil']}__{n}.txt"
        _confere = os.path.exists(_sen); open(_sen, 'w', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M:%S')} {ct['conta']} real{n}\n")
        if _confere: log(f"  SENTINELA: sessao anterior de {ct['conta']} real{n} CAIU -> CONFERE_ANTES (print do perfil p/ o Code antes de postar)")
        _FJ = 'extrair/_trabalho/falhas_postagem.json'; _fk = f"{ct['conta']}|{n}"   # (usuario 14/11 tarde) contador de falhas por conta+video (soma entre rodadas)
        _fal = json.load(open(_FJ, encoding='utf-8')) if os.path.exists(_FJ) else {}
        _tents = [1] if os.environ.get('CASA') == '1' else [1, 2, 3] if os.environ.get('TESTE') == '1' else [1, 2]; _rt = 0
        for tent in _tents:   # TESTE (usuario supervisionando): 1 tentativa, ele ajusta   # (12/11) CASA: UMA tentativa so; viagens: SO 2 (usuario 14/11 tarde: 'o script so pode tentar duas vezes')
            # (12/11 pos-OPUS) rajada_tudo (MANUAL_IA=1) para em AGUARDANDO_IA -> roda ia_rapido.py NA HORA (liga IA + Publicar)
            _env = {**ENV, 'CONFIA': '1'} if cel['perfil'] == 'fla' and ct['icone'] == 'studio' else dict(ENV)
            if _confere: _env['CONFERE_ANTES'] = '1'
            _env['DESLIGA_FIM'] = '1' if j + 1 == len(cel['contas']) else '0'   # (usuario 19/11) celular so desliga depois da ULTIMA conta dele
            pr = subprocess.Popen([PY, '-u', 'ferramentas/rajada_tudo.py', cel['perfil'], cel['titulo'], cel['pasta'], arqd, ct['icone'], tags], env=_env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace'); _FILHO[0] = pr
            linhas = []
            for ln in pr.stdout:
                linhas.append(ln)
                if 'AGUARDANDO_IA' in ln:
                    ia = subprocess.run([PY, '-u', '-W', 'ignore', 'ia_rapido.py', cel['perfil']], cwd=os.path.join(ROOT, 'ferramentas'), env=ENV, capture_output=True, text=True, encoding='utf-8', errors='replace')
                    publicou = publicou or ('PUBLICAR CLICADO' in ia.stdout)
                    log(f"  ia_rapido exit={ia.returncode}: " + ' | '.join((ia.stdout + ia.stderr).strip().split(chr(10))[-2:])[:200])
            pr.wait(); out = ''.join(linhas)
            open(LOG.replace('.log', f'_real{n}_saida.txt'), 'w', encoding='utf-8').write(out[-8000:])
            try:
                import re as _re; _m = _re.findall(r'STATS (\{.*?\})', out)
                if _m: _st = json.loads(_m[-1]); open('extrair/_trabalho/relatorio_rodadas.csv', 'a', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M')};{cel['perfil']};{ct['conta']};real{n};likes={_st['likes']};salvos={_st['salvos']};politicos={_st['politicos']};longos={_st['longos']};rolagem_s={_st['rolagem_s']};ligado_min={(time.time()-_t0)/60:.1f}\n")
            except Exception: pass
            ok = pr.returncode == 0 and 'CONSTATADO' in out.upper().replace('NAO CONSTATADO', '')
            if ok: break
            if pr.returncode == 8:   # (usuario 16/11) Code viu no print que JA esta postado (usuario ou outro postou): NAO reposta, NAO registra como nosso
                log(f"JA POSTADO (visto no print, nao foi a automacao) {ct['conta']} real{n}: sem repostar"); open('extrair/postagens_claude.txt', 'a', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M')} {cel['perfil']} {ct['conta']} real{n} JA ESTAVA POSTADO (print do perfil; nao foi a automacao)\n")
                os.remove(_sen); publicou = True; break
            if pr.returncode in (3221225786, -1073741510, 15, -15) and 'Traceback' not in out and 'falha n' not in out:   # (usuario 16/11) processo MORTO de fora (usuario desligou/STOP/Ctrl+C): NAO retenta; sentinela fica
                log(f"SESSAO CAIU (exit {pr.returncode}) {ct['conta']} real{n}: NAO retenta; Code PERGUNTA ao usuario. Proxima rodada = CONFERE_ANTES (print do perfil)"); publicou = True; break
            if pr.returncode == 9 and 'rolagem fim' not in out.lower() and 'PUBLICAR CLICADO' not in out and _rt < 20:   # (usuario 16/11) MISSAO: o Code consertou e RETOMOU -> refaz o job com o celular LIGADO (nao conta tentativa)
                _rt += 1; log(f"RETOMADO pelo Code ({_rt}): refazendo {cel['perfil']} {ct['conta']} real{n} com o celular ligado"); _tents.append(tent); continue
            log(f"FALHA{tent} exit={pr.returncode} {cel['perfil']} {ct['conta']} real{n}: " + ' | '.join(out.strip().split(chr(10))[-2:])[:250])
            _fal[_fk] = _fal.get(_fk, 0) + 1; json.dump(_fal, open(_FJ, 'w', encoding='utf-8'), ensure_ascii=False)
            publicou = publicou or pr.returncode == 6 or 'rolagem fim' in out.lower()   # (Opus 14/11) viagens: exit 6 = ja publicou e rolou (304 Ronaldo: caiu numa LIVE); retentar = POST DUPLICADO
            if publicou: log(f"  PUBLICAR ja foi clicado em real{n}: SEM retentativa (risco de duplicar); Code confere Gerenciar/Perfil"); break
            if os.environ.get('TESTE') == '1' and not publicou:   # (usuario 15/11 noite) TESTE supervisionado: NAO desliga; PAUSA (vigia/PAUSA.json) p/ corrigir com o celular LIGADO; RETOMAR = o script volta (STOP = ferramentas\stop.py)
                if os.environ.get('SEM_PAUSA', '1') == '1':   # (usuario 20/11) SEM TRAVA: nao espera o Frente; registra, deixa o celular LIGADO e segue; o Frente confere a cada 2 min (confere_post.py)
                    open('extrair/_trabalho/MODO_MANUAL.txt', 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S') + f" 1a FALHA {ct['conta']} real{n}: Frente assume TUDO MANUAL, sem script (ordem usuario 28/11 19:10)\n")   # (usuario 28/11) 1 falha = modo manual
                    _msg = f"FALHA {cel['perfil']} {ct['conta']} real{n}: " + ' | '.join(out.strip().split(chr(10))[-2:])[:200]; log('A_CONFERIR (sem pausa) ' + _msg)
                    open('extrair/_trabalho/A_CONFERIR.txt', 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S ') + _msg + chr(10)); break
                if not C.pausa_para_code(f"FALHA {cel['perfil']} {ct['conta']} real{n}: " + ' | '.join(out.strip().split(chr(10))[-2:])[:200], espera=1800): break
            elif tent < 2: time.sleep(60)
        if not ok and not publicou and _fal.get(_fk, 0) >= 2 and os.environ.get('CASA') != '1' and os.environ.get('TESTE') != '1':   # (usuario 14/11 tarde) 2 tentativas falhas = da como postado e pula pro proximo
            log(f"DADO COMO POSTADO real{n} {ct['conta']}: falhou {_fal[_fk]}x (regra do usuario) -> pula pro proximo (NAO saiu de fato; nao vai ao REGISTRO_POSTADOS)")
            open('extrair/postagens_claude.txt', 'a', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M')} {cel['perfil']} {ct['conta']} real{n} PULADO apos {_fal[_fk]} falhas (regra >3; NAO postado de fato)\n")
            if j + 1 < len(cel['contas']): time.sleep(60)
            continue
        if not ok and C.MISSAO and C.status(C.PERFIS[cel['perfil']]) == 4:   # (usuario 16/11) MISSAO: celular ainda LIGADO -> o Code confere a tela antes do proximo celular (1 ligado por vez)
            if os.environ.get('SEM_PAUSA', '1') == '1':   # (usuario 20/11) SEM TRAVA: nao espera nem desliga; o Frente confere o perfil (nunca refazer sem conferir: duplicado do Limeira)
                log(f"A_CONFERIR real{n} {ct['conta']}: NAO CONSTATADO pelo script; celular LIGADO; Frente confere o perfil"); open('extrair/_trabalho/A_CONFERIR.txt', 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S ') + f"NAO CONSTATADO {cel['perfil']} {ct['conta']} real{n}" + chr(10)); continue
            if C.pausa_para_code(f"NAO CONSTATADO {cel['perfil']} {ct['conta']} real{n}: Code confere Perfil/Gerenciar; RETOMAR = da como postado; DESLIGAR = refaz no fim", espera=0): ok = True
            C.desligar(C.PERFIS[cel['perfil']])
        if not ok:
            log(f"FALHA FINAL real{n} {ct['conta']}: pulada, volta no fim da fila (celular DESLIGADO)"); pend.append((cel, ct)); continue
        try: os.remove(_sen)   # fim conhecido: postado e constatado
        except OSError: pass
        mov = usado_apagado(n, cel['pasta'])
        open('PASSAGEM_DA_FAIXA/REGISTRO_POSTADOS.csv', 'a', encoding='utf-8').write(f"v3_real{n};{time.strftime('%d/%m/%Y')};{ct['conta']};CONSTATADO na tela pelo rajada_tudo ({ct['icone']});{mov}\n")
        open('extrair/postagens_claude.txt', 'a', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M')} BOREAL {cel['perfil']} {ct['conta']} real{n} POSTADO e CONSTATADO ({tags}); copias movidas p/ _lixo\postados_{DIA}\n")
        open('extrair/_trabalho/POS_POSTAGEM_PENDENTE.txt', 'a', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M')} real{n} ({cel['perfil']} {ct['conta']}): FRENTE perguntar ao usuario: apagar do Drive/PDA sim/nao? vai ao Facebook sim/nao? conferir views+caixa de entrada\n")   # (18/11) pos-postagem
        import hashlib; _cod = hashlib.md5(f"{n}{time.time()}".encode()).hexdigest()[:4].upper()   # (usuario 18/11) PALAVRA MESTRE DE CONFIRMACAO unica por postagem constatada
        open('extrair/_trabalho/confirmacoes_postagem.log', 'a', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M:%S')} POSTOU-{n}-{_cod} ({cel['perfil']} {ct['conta']})\n"); log(f"CONFIRMACAO POSTOU-{n}-{_cod}")
        log(f"OK {cel['perfil']} {ct['conta']} real{n} CONSTATADO em {(time.time()-_t0)/60:.1f} min (tentativas: {tent})")
        if j + 1 < len(cel['contas']): time.sleep(__import__('random').uniform(150, 210))  # (usuario 19/11) MESMO celular: ~3 min entre contas (celular virtual, pressa)  # (usuario 15/11 noite, corrigido) MESMO celular: 30 min entre contas (entre celulares diferentes cai p/ 0). antes 7-10 min. [antes: INTERVALO DE POSTAGEM SOME (pacote simultaneo: celular ligado nao custa por minuto). antes 7-10 min entre contas do MESMO celular
    if k + 1 < len(plano): _r = os.environ.get('ENTRE_CELULARES_MIN', '5,10').split(','); _iv = __import__('random').uniform(float(_r[0]), float(_r[1])) if INT in (8, 10) else INT; log(f'intervalo {_iv:.1f} min'); time.sleep(_iv * 60)  # (usuario 15/11 noite) a rolagem de ~10 min JA e o intervalo: terminou, segue pro proximo celular na hora (ENTRE_CELULARES_MIN='10,15' volta ao antigo)
log('BLOCO COMPLETO; NAO CONSTATADOS (CONFERIR AO VIVO antes de refazer; pode ter postado): ' + ', '.join(f"{ct_['conta']} real{ct_.get('video')}" for _c, ct_ in pend) if pend else 'BLOCO COMPLETO; todos postados')
