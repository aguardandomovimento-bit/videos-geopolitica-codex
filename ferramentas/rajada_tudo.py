r"""(08/11) Postagem COMPLETA num so processo (OCR 1x). O script EXECUTA; o Code (Claude) SUPERVISIONA e decide.
uso: python rajada_tudo.py <perfil> <titulo_janela> <pasta> <arquivo> <icone tiktok|studio> "<hashtags>"
fase1 > garantir_publicar > fase2 (IA/HQ/Publicar) > [Studio: ACOMPANHA o upload em Gerenciar ate sumir o % e o post aparecer no topo]
> Inicio>Descobrir>rolagem > CONSTATA (Studio: Gerenciar; app: Perfil) > so entao DESLIGA.
TRAVA (usuario gostou, 08/11): nunca desliga durante upload; sem constatacao = exit 6 com celular LIGADO ('NAO CONSTATADO')."""
import sys, time, re, os
import rajada as r, celular as c
perfil, titulo, pasta, arq, icone, tags = sys.argv[1:7]
# (usuario 19/11) MESMO celular: desliga apos cada conta e espera 10 min antes de ligar de novo
try:
    _ud = float(open(f'extrair/_trabalho/ultimo_desligado_{perfil}.txt').read()); _w = int(os.environ.get('ESPERA_MESMO_CEL_S', '600')) - (time.time() - _ud)
    if _w > 0: print(f'espera {_w:.0f}s (10 min entre contas do mesmo celular)', flush=True); time.sleep(_w)
except (OSError, ValueError): pass
t0 = time.time()
UPK = ('enviando', 'carregando', 'publicando', 'processando', 'rascunho', 'somente')
def norm(t): import unicodedata as _u; return re.sub(r'[^a-z0-9%]', '', _u.normalize('NFKD', t.lower()).encode('ascii', 'ignore').decode())   # (23/11) tira ACENTO: legenda 'provocação' virava 'provocao' e o OCR le 'provocacao' -> falso NAO CONSTATADO (real10000)
def txt(): return ' | '.join(t for t, x, y in r.ocr())
def txt_top(): return ' | '.join(t for t, x, y in r.ocr() if y < 720)   # so os 1-2 primeiros posts (Somente para voce de posts ANTIGOS nao conta)
def subindo(n): return bool(re.search(r'\d{1,3}%', n)) or any(k in n for k in UPK)
tag = norm(next(t for t in tags.split() if t.startswith('#'))); LEG = norm(' '.join(t for t in tags.split() if not t.startswith('#')))[:14]  # (ALBA) legenda vem antes das hashtags
def p(*a): print(*a, time.strftime('%H:%M:%S'), flush=True)
def studio_estado():
    """abre Gerenciar e le o topo: 'subindo' | 'postado' | 'nao_achei'"""
    g = r.achar('Gerenciar') or r.achar('Gerenclar')  # (ALBA) OCR le 'Gerenclar'
    if g: c.clicar(g[0] + 8, g[1] + 3, espera_mudar=False); time.sleep(3)
    for _ in range(2): c.arrastar(1131, 560, 1000); time.sleep(0.6)   # (12/11 OPUS) lista do Gerenciar pode abrir ROLADA: sobe ao topo (dava nao_achei com o post ja feito -> repostagem)
    global _UN
    n = norm(txt_top()); _UN = n; print('  [gerenciar]', n[:160], flush=True)
    if subindo(n): return 'subindo'
    return 'postado' if (tag in n and LEG in n) else 'nao_achei'   # (12/11) exige a LEGENDA unica + hashtag (post antigo com a mesma hashtag dava falso postado)
def descobrir(dur):
    c.clicar(994, 1045, espera_mudar=False); time.sleep(2)
    d = r.achar('Descobrir')
    if d: c.clicar(d[0] + 6, d[1] + 3, espera_mudar=False); time.sleep(2)
    c.rolar(dur)
try:
    r.PERFIL_ATUAL[0] = perfil
    MODO = os.environ.get('MODO', 'casa' if os.environ.get('CASA') == '1' else 'viagens'); os.environ['CASA'] = '1' if MODO == 'casa' else '0'   # (13/11 usuario) PADRAO: casa e viagens = mesmo script; so muda quem digita legenda/hashtag/IA
    c.PERFIL_CASA[0] = perfil if MODO == 'casa' else None
    c.ler_texto(c.foto().convert('RGB')); r.vigia(perfil)
    if os.environ.get('CONFERE_ANTES') == '1': r.conferir_antes(perfil, titulo, icone, arq)   # (usuario 16/11) sessao anterior caiu numa possivel postagem: print do perfil p/ o Code ANTES de postar
    r.fase1(perfil, titulo, pasta, 1, arq, icone, tags)
    CASA = os.environ.get('CASA') == '1'; EXTRA = 120 if CASA else 0   # REGRA 36 (usuario 12/11): protocolo CASA = script PARA na legenda; o usuario poe legenda/hashtags/IA/capa e CLICA EM POSTAR; o script detecta e assume a rolagem (+2 min por perfil)
    if CASA:
        p('AGUARDANDO_USUARIO (modo CASA: usuario posta; script espera e assume a rolagem)')
        _vis = False; _sem = 0; _ti = time.time()
        while True:
            c.ULTIMA_ACAO[0] = time.time()   # o usuario esta mexendo no celular: o vigia de 120 s nao pode desligar
            time.sleep(3); _n = norm(txt())
            _edit = ('publicar' in _n and any(k in _n for k in ('descric', 'hashtag', 'maisopc', 'legenda', 'capa')))
            if _edit: _vis = True; _sem = 0
            elif _vis: _sem += 1
            _nav = ('caixadeentrada' in _n) or ('amigos' in _n and 'perfil' in _n and ('inicio' in _n or 'iniclo' in _n or 'mensagens' in _n))   # (13/11) OCR leu 'Iniclo': a deteccao do post falhava em Cassio/Limeira/Joao   # (12/11) so conta como postou se aparece a barra do feed/perfil; sheet de IA/capa esconde 'Publicar' e antes disparava falso
            if _vis and _sem >= 2 and _nav: break   # saiu do editor para o feed/perfil = usuario clicou em Publicar
            if time.time() - _ti > 1200: raise c.Parar('modo CASA: usuario nao postou em 20 min')
        p('USUARIO POSTOU -> script assume (rolagem +%d s)' % EXTRA)
    elif os.environ.get('MANUAL_IA', '0') == '1':   # (13/11) viagens agora e AUTOMATICO (fase2: IA+Publicar pelo script); Code so assume com MANUAL_IA=1   # (12/11 usuario) Code ASSUME: liga 'Conteudo gerado por IA' e clica Publicar; script so espera e depois rola/constata
        FL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', '_trabalho', 'ia_flag_' + perfil + '.txt')
        open(FL, 'w').write('esperando'); p('AGUARDANDO_IA (Code assume: IA + Publicar)')
        _ti = time.time()
        while open(FL).read().strip() != 'publicado':
            time.sleep(0.5)   # o vigia (120 s) conta: o Code tem que agir rapido (ia_rapido.py ~20 s)
            if time.time() - _ti > 110: raise c.Parar('Code nao publicou em 110 s')
        p('PUBLICADO pelo Code -> script assume')
    else:
        r.fase2(True)
    ok = False; msg = ''
    if icone == 'studio' and os.environ.get('STUDIO_ROLAGEM_COMPLETA') == '1':
        p('PUBLICAR CLICADO (nao e postagem) -> Descobrir ja')
        descobrir(c.duracao_rolagem())
        if c.DESLIGAR_PEDIDO[0]:
            raise c.Parar('rolagem interrompida pelo Code')
        limite = time.monotonic() + 120
        est = studio_estado()
        while est != 'postado' and time.monotonic() < limite:
            c.checa_stop()
            time.sleep(8)
            est = studio_estado()
        if est != 'postado':
            print(f'NAO CONSTATADO (Studio/Gerenciar: {est}) -> celular LIGADO')
            sys.exit(6)
        ok = True
        msg = 'Studio/Gerenciar: post no topo sem upload'
        r.verifica_pos_post(studio=True)
    elif icone == 'studio':
        # ORDEM DO USUARIO 08/11: publicou -> IMEDIATAMENTE Inicio>Descobrir e rolar; de tempos em tempos olhar Gerenciar; so desliga com post CONSTATADO e >= 90 s de rolagem (08/11 noite)
        p('PUBLICAR CLICADO (nao e postagem) -> Descobrir ja')
        import random
        t1 = time.time(); rolado = 0; est = ''; teto = random.uniform(90, 108) + EXTRA; _tp = [None]; _alvo = random.uniform(60, 120) + EXTRA   # (AUSTRAL 11/11) rolagem pos-post: 60-120 s contados a partir de 'postado' em Gerenciar   # (08/11 noite, usuario) rolagem NUNCA acima de 2:30; depois so checa Gerenciar
        while time.time() - t1 < 660:
            c.ULTIMA_ACAO[0] = time.time()
            if rolado < teto: d = 35; descobrir(d); rolado += d
            else: descobrir(20)   # 09/11: nunca deixar o celular inativo (bug do laco)
            est = studio_estado(); p('estado:', est, 'rolado=%d teto=%d' % (rolado, teto))
            if est == 'subindo' and re.search(r'(?<![0-9])0%', _UN) and time.time() - t1 > 240:  # (ALBA 10/11) Studio travado em 0% por >4 min: desliga ja (economia) e sai com 7
                if c.MISSAO and c.pausa_para_code('Studio travado em 0% > 4 min (Code decide: RETOMAR = continua esperando; DESLIGAR = refaz com arquivo leve)', espera=0): t1 = time.time(); continue
                print('TRAVADO em 0% > 4 min -> celular DESLIGADO (refazer com arquivo leve)'); c.desligar(c.PERFIS[perfil]); sys.exit(7)
            if est == 'postado' and _tp[0] is None: _tp[0] = time.time()
            if est == 'postado' and time.time() - _tp[0] >= _alvo:
                ok = True; msg = 'Studio/Gerenciar: post no topo sem upload; rolagem total %d s (sem extra)' % rolado
                # (AUSTRAL 11/11, usuario: equiparar Studio ao app; teto 2:30) sem rolagem extra: sai assim que constatado e >= 90 s rolados
                break
        if not ok: print('NAO CONSTATADO (ultimo estado: %s) -> celular LIGADO; olhar a tela' % est); sys.exit(6)
    else:
        if not CASA: os.environ['LIKES'] = os.environ.get('LIKES', 'rand')   # (usuario 14/11) viagens: 3 likes espacados em perfis que ja segue (LIKES=0 desliga)
        _rol = r.fase3(c.duracao_rolagem() + EXTRA)
        if not _rol and not CASA: print('ROLAGEM SEM EFEITO (tela nao mudou) -> celular LIGADO; olhar a tela'); sys.exit(6)
        pf = r.achar('Perfil')
        for _esc in range(3):   # (Opus 14/11) rolagem caiu numa LIVE (sem barra de abas): fecha o X da live / botao voltar do Android e procura o Perfil de novo
            if pf: break
            c.clicar(*((1281, 349) if _esc == 0 else (1047, 1093)), espera_mudar=False); time.sleep(4); pf = r.achar('Perfil')
        if pf: c.clicar(pf[0] + 8, pf[1] + 3, espera_mudar=False); time.sleep(5)
        n = norm(' | '.join(t for t, x, y in r.ocr() if y < 1000 and 'somente' not in t.lower()))  # (ALBA) falso negativo: so topo da grade; 'Somente voce' de posts antigos nao conta
        if not pf: msg = 'aba Perfil nao encontrada'
        elif subindo(n): msg = 'perfil mostra Somente para voce/publicando/upload'
        else: ok = True; msg = 'perfil sem Somente para voce nem upload (conferir grade se duvida)'
        if not ok and CASA: ok = True; msg = '(CASA: o usuario posta e constata; script nao achou a prova: %s)' % msg   # (12/11) nao falha nem retenta: entrega ao usuario
    if ok and CASA:   # (12/11 usuario) CASA: terminou a rolagem -> app: volta ao FEED (Inicio); Studio: vai para INICIO; celular fica LIGADO e o usuario assume (comentarios/tramites)
        print('CONSTATADO (script):', msg, '-> CASA: celular LIGADO e entregue ao usuario'); time.sleep(1)
        ini = r.achar('Início') or r.achar('Inicio')
        if ini: c.clicar(ini[0] + 8, ini[1] + 3, espera_mudar=False)
        else: c.clicar(994, 1045, espera_mudar=False)
        time.sleep(2); c.ULTIMA_ACAO[0] = time.time(); p('ENTREGUE AO USUARIO (no %s; nao desliga)' % ('Inicio do Studio' if icone == 'studio' else 'feed'))
    elif ok and os.environ.get('NODESLIGA') == '1': print('CONSTATADO (script):', msg, '-> celular LIGADO: Code confere a tela e desliga'); p('AGUARDANDO CONFERENCIA')
    elif ok: print('CONSTATADO:', msg); open(f'extrair/_trabalho/ultimo_desligado_{perfil}.txt', 'w').write(str(time.time())); c.desligar(c.PERFIS[perfil]); p('DESLIGADO; minutos ligado ~%.1f' % ((time.time() - t0) / 60))
    else: print('NAO CONSTATADO:', msg, '-> celular LIGADO; NAO dizer postado; olhar a tela agora'); sys.exit(6)
except c.Parar as e:
    r.falha(perfil, e)
except SystemExit:
    raise
except Exception as e:
    r.falha(perfil, e)
