r"""Rajadas curtas de postagem (07/11). Uso: python rajada.py <fase> <perfil> <titulo_janela> <pasta> <linha> <arquivo> <icone> [legenda]
fases: 1 = ligar>Drive>pasta>arquivo>Enviar copia>icone>Video>Avancar>legenda ; 2 = Mais opcoes>IA/HQ>Publicar ; 3 = rolar>perfil (conferir)"""
import os, sys, time, numpy as np
import celular as c, ocrpos
def ocr():
    r, _ = c._OCR[0](np.asarray(c.ImageGrab.grab(bbox=c._J(), all_screens=True).convert('RGB')))
    return [(t, int(b[0][0]) + 962, int(b[0][1]) + 330) for b, t, s in (r or [])]
def _n(t): return t.lower().replace(' ', '').replace('_', '')
def achar(txt, itens=None):
    """(18/11) exato primeiro; se nao achar e o termo tem >= 5 letras, busca APROXIMADA (OCR le 'Inicio' como 'Iniclo', 'paulo' como 'oined'): janela deslizante com razao >= 0,8."""
    itens = itens if itens is not None else ocr(); q = _n(txt)
    for t, x, y in itens:
        if q in _n(t): return x, y
    if len(q) >= 5:
        import difflib
        for t, x, y in itens:
            tt = _n(t)
            if len(tt) < len(q) - 1: continue
            for i in range(0, max(1, len(tt) - len(q) + 2)):
                if difflib.SequenceMatcher(None, q, tt[i:i + len(q)]).ratio() >= 0.8: return x, y
def fecha_aviso(itens):
    ok = {'depois', 'agoranao', 'agoranão', 'negar', 'naopermitir', 'nãopermitir', 'maistarde'}
    for t, x, y in itens:
        if t.lower().replace(' ', '').replace('_', '').strip('.') in ok:
            print('AVISO do TikTok fechado por:', t, flush=True); c.clicar(x, y, espera_mudar=False); time.sleep(2); return True
    return False
def esperar_txt(txt, timeout=60):
    t0 = time.time()
    while time.time() - t0 < timeout:
        c.checa_stop(); c.ULTIMA_ACAO[0] = time.time()
        _it = ocr(); p = achar(txt, _it)
        if p: return p
        fecha_aviso(_it)   # (usuario 13/11) aviso do TikTok (email/contatos/spam): clicar em DEPOIS/Agora nao/Negar; NUNCA Permitir (abre link externo)
        time.sleep(1)
    raise c.Parar('texto nao apareceu: ' + txt)
def garantir_publicar():
    """(08/11) Apos digitar hashtags a lista de sugestoes pode cobrir 'Mais opcoes' (causou falha e ~3 min parado). Maquina de estados por OCR: lista de sugestoes -> voltar 1x; editor de video -> Avancar; ate 'opcoes' aparecer."""
    _bk = 0   # (AUSTRAL 11/11) falha DIREITA/Gustavo: recuou ate o Drive; no maximo 2 recuos + log do texto lido a cada tentativa
    for k in range(5):
        c.ULTIMA_ACAO[0] = time.time()
        if achar('Maisop'): return
        try: open(r'C:\Users\namor\videos-geopolitica\extrair\_trabalho\garantir_log.txt', 'a', encoding='utf-8').write(time.strftime('%H:%M:%S') + ' k=%d bk=%d | ' % (k, _bk) + ' | '.join(t for t, x, y in ocr())[:600] + '\n')
        except Exception: pass
        if achar('Pesquisarno') or achar('Compartilhado'): raise c.Parar('saiu do TikTok (Drive na tela): nao clicar mais')
        if achar('publicac') and _bk < 2: _bk += 1; c.clicar(1046, 1100, espera_mudar=False); time.sleep(1.5); continue
        a = achar('Avancar')
        if a and (achar('Adicionarsom') or achar('Aa')): c.clicar(1212, a[1] + 3, espera_mudar=False); time.sleep(3); continue
        time.sleep(1.2)
    try:
        c.ImageGrab.grab(bbox=c._J(), all_screens=True).save(r'C:\Users\namor\videos-geopolitica\extrair\_trabalho\falha_publicar.png')
        open(r'C:\Users\namor\videos-geopolitica\extrair\_trabalho\falha_publicar.txt', 'w', encoding='utf-8').write(' | '.join(t for t, x, y in ocr()))
    except Exception: pass
    raise c.Parar('tela de publicar nao reconhecida')

# ---------- (usuario 14/11) HASHTAG DIGITADA + CLICAR NA SUGESTAO COM MAIS VISUALIZACOES; CAPA com texto generico ----------
import re, random
TRAB = r'C:\Users\namor\videos-geopolitica\extrair\_trabalho'
def _views(t):
    m = re.search(r'(\d[\d.,]*)\s*(mil|mi|bi|k|m)?\s*(?:de\s*)?(?:visualiza|views)', t.lower().replace('\u00a0', ' '))
    if not m: return None
    try:
        n = m.group(1)
        v = float(n.replace('.', '').replace(',', '.')) if (',' in n and '.' in n) else float(n.replace(',', '.'))
    except Exception: return None
    return v * {'mil': 1e3, 'k': 1e3, 'mi': 1e6, 'm': 1e6, 'bi': 1e9}.get(m.group(2) or '', 1)
def _foto_log(nome):
    try: c.ImageGrab.grab(bbox=c._J(), all_screens=True).save(os.path.join(TRAB, nome + '.png'))
    except Exception: pass
def escolher_sugestao(tag):
    """(usuario 14/11) Depois de digitar '#tag' a lista de sugestoes aparece ('#tag  3783 publicacoes'); a 1a linha e a hashtag digitada. MOVE O MOUSE e CLICA na 1a linha (OCR acha '#tag' abaixo dos botoes Hashtags/Mencionar; sem OCR, clica na posicao fixa da 1a linha, calibrada no print do teste do Ricardo)."""
    time.sleep(2.5); c.ULTIMA_ACAO[0] = time.time(); _it = ocr(); _foto_log('sug_' + tag.strip('#')[:12]); alvo = re.sub(r'[^a-z0-9]', '', tag.lower())
    cand = [(y, x, t) for t, x, y in _it if y > 575 and y < 900 and re.sub(r'[^a-z0-9]', '', t.lower()).startswith(alvo[:max(3, len(alvo) - 2)]) and 'hashtags' not in t.lower() and 'mencionar' not in t.lower()]
    if cand:
        y, x, t = min(cand); print('hashtag', tag, ': clicando 1a sugestao da lista (%s)' % t[:30], flush=True); c.clicar(1040, y + 8, espera_mudar=False)
    else:
        print('hashtag', tag, ': OCR nao achou a linha -> NAO clica (20/11: o clique fixo abriu perfil alheio e derrubou o post do real403); segue com a hashtag so digitada', flush=True)
    time.sleep(1.5); return True
CAPAS = ['O ASSUNTO DO MOMENTO', 'MAIS UM CAPITULO DESSA HISTORIA', 'O QUE ACONTECE POR AQUI', 'NOS BASTIDORES DA CONVERSA', 'UM DIA CHEIO DE NOVIDADES', 'O CENARIO MUDOU DE NOVO', 'ENTRE DISCURSO E REALIDADE', 'A HISTORIA POR TRAS DISSO', 'O TABULEIRO SEGUE EM MOVIMENTO', 'MAIS UM ATO DESSA PECA', 'TUDO MUDA MUITO RAPIDO', 'O ENREDO DE HOJE', 'A CONVERSA ESQUENTOU POR AQUI', 'O QUE NINGUEM ESTA DIZENDO', 'UM RESUMO DO QUE ROLOU', 'O DIA FOI MOVIMENTADO', 'AS PECAS MUDARAM DE LUGAR', 'A SEMANA COMECOU AGITADA', 'O PANO DE FUNDO DISSO', 'MAIS UMA NOVIDADE DO DIA', 'O ASSUNTO DA VEZ', 'ENTRE UMA NOTICIA E OUTRA', 'O ROTEIRO SEGUE SURPREENDENTE', 'UM CAPITULO A MAIS', 'O MOMENTO ESTA INTENSO', 'TUDO AO MESMO TEMPO AGORA', 'O JOGO SEGUE ABERTO', 'A HISTORIA SEGUE SENDO ESCRITA', 'O PALCO ESTA CHEIO', 'UM DIA DE MUITOS ASSUNTOS']   # (usuario 18/11) capa = frase GENERICA de 4 a 5 palavras, sem nome proprio e sem CTA
def escolhe_capa():
    """sorteia sem repetir as ultimas 15 capas usadas (estado: capas_usadas.json em _trabalho)."""
    import json
    f = os.path.join(TRAB, 'capas_usadas.json')
    try: usadas = json.load(open(f, encoding='utf-8'))
    except Exception: usadas = []
    _nomes = ('lula', 'bolsonaro', 'moraes', 'trump', 'flavio', 'putin', 'zelensky', 'tarcisio', 'nikolas', 'haddad', 'moro', 'alckmin', 'musk', 'xi ', 'motta', 'alcolumbre')   # (usuario 18/11) capa: PROIBIDO nome proprio, so frase generica
    _ok = [t for t in CAPAS if not any(n in t.lower() + ' ' for n in _nomes)]
    livres = [t for t in _ok if t not in usadas[-15:]] or _ok
    t = random.choice(livres); usadas.append(t)
    try: json.dump(usadas[-40:], open(f, 'w', encoding='utf-8'))
    except Exception: pass
    return t
def voltar_publicar():
    for _ in range(3):
        if achar('Maisop') or achar('descricao'): return
        c.clicar(1046, 1100, espera_mudar=False); time.sleep(2)
def editar_capa():
    """(usuario 14/11) Publicar > 'Editar capa' > tela com tira de quadros e estilos (Nenhum/Padrao/Vector/FALHA/Tint) > escolhe um quadro do take > estilo Falha > texto em CAIXA ALTA > Salvar. Layout visto no print do 1o teste (capa_1.png). Qualquer passo nao achado = Cancelar e a postagem segue."""
    if os.environ.get('CAPA', '0') == '0': return False   # (usuario 19/11: PADRAO CAPA=0, capa = quadro 0 do proprio video; CAPA=1 reativa) (usuario 16/11) CAPA VOLTOU: toca num quadro, digita legenda GENERICA no meio e salva (CAPA=0 desliga)
    try:
        p = achar('Editarcapa')
        if not p and c.MISSAO and c.pausa_para_code('capa: botao Editar capa nao achado (Code: abrir a capa ou RETOMAR p/ seguir sem)'): p = achar('Editarcapa')
        if not p: print('capa: botao Editar capa NAO achado -> segue sem capa', flush=True); return False
        c.clicar(p[0] + 20, p[1] + 4, espera_mudar=False); time.sleep(3.5); _foto_log('capa_1'); it = ocr()
        open(os.path.join(TRAB, 'capa_ocr.txt'), 'a', encoding='utf-8').write(time.strftime('%H:%M:%S') + ' 1: ' + ' | '.join('%s@%d,%d' % i for i in it) + '\n')
        fa = achar('Falha', it); sv = achar('Salvar', it); cn = achar('Cancelar', it)
        if not sv: print('capa: Salvar nao achado -> Cancelar e segue', flush=True); (c.clicar(cn[0] + 20, cn[1] + 4, espera_mudar=False) if cn else None); time.sleep(2); voltar_publicar(); return False
        c.clicar(962 + random.randint(90, 250), 937, espera_mudar=False); time.sleep(1.5)   # quadro do take: toca na tira de quadros (meio/fim do video)
        # (16/11) estilo Falha agora e clicado DEPOIS do texto (abaixo), igual o usuario fez
        _foto_log('capa_2')   # icone do estilo Falha (fica acima do rotulo)
        c.clicar(1131, 640, espera_mudar=False); time.sleep(1.5)   # foca a caixa de texto no meio da capa
        c.digitar(escolhe_capa()); time.sleep(1.5); _foto_log('capa_3')
        ok = achar('Concluido') or achar('Concluído') or achar('Concluir') or achar('Pronto')   # (14/11) print do teste: apos digitar, 'Concluido' no topo direito (338x740 -> tela 1253,376)
        c.clicar((ok[0] + 25) if ok else 1253, (ok[1] + 4) if ok else 376, espera_mudar=False); time.sleep(2.5); _foto_log('capa_3b')
        if os.environ.get('CAPA_ESTILO', '1') == '1':   # (usuario 16/11 OBRIGATORIO) sem estilo FALHA a legenda fica por cima do texto do video e a capa fica zoada: texto -> Concluido -> clica FALHA -> Salvar (como o usuario fez no Ricardo)
            fa2 = achar('Falha'); c.clicar((fa2[0] + 18) if fa2 else 1208, (fa2[1] - 30) if fa2 else 1003, espera_mudar=False); time.sleep(2.5); _foto_log('capa_falha')
            print('capa: estilo Falha', 'achado' if fa2 else 'posicao fixa', flush=True)
        s_ = achar('Salvar')
        if not s_: print('capa: Salvar nao apareceu apos Concluido -> usa posicao fixa', flush=True); s_ = (1245, 363)
        c.clicar(s_[0] + 10, s_[1] + 4, espera_mudar=False); time.sleep(3); _foto_log('capa_4'); print('capa: salva (estilo Falha)', flush=True); return True
    except Exception as e:
        print('capa: erro', e, '-> aborta e segue', flush=True); voltar_publicar(); return False
PERFIL_ATUAL = ['']
def conferir_antes(perfil, titulo, icone, arq):
    """(usuario 16/11, apos quase postar o Ricardo 2x) SESSAO CAIU durante uma possivel postagem (sentinela do bloco_run ficou) => ANTES de postar:
    liga, abre o app (TikTok: aba Perfil; Studio: Gerenciar), tira PRINT + texto e PAUSA sem prazo p/ o Code OLHAR o print.
    O Code NAO decide por log: se o print mostra o video no perfil e a automacao nao constatou, foi o USUARIO (ou outro) que postou -> NAO posta de novo.
    RETOMAR = print sem o video -> posta normal | DESLIGAR = ja esta postado -> sai com exit 8 (JA POSTADO, sem repostar)."""
    pid = c.PERFIS[perfil]; c.ligar(pid); c.frente(titulo); time.sleep(6)
    ap = achar('TikTokStudio' if icone == 'studio' else 'TikTok') or achar('TikTok')
    if ap: c.clicar(ap[0] + 8, ap[1] - 30, espera_mudar=False); time.sleep(12)   # rotulo do app fica abaixo do icone
    alvo = achar('Gerenciar') if icone == 'studio' else achar('Perfil')
    if alvo: c.clicar(alvo[0] + 8, alvo[1] + 3, espera_mudar=False); time.sleep(6)
    nm = os.path.join(TRAB, 'confere_%s_%s' % (perfil, os.path.splitext(arq)[0]))
    _foto_log(os.path.basename(nm)); open(nm + '.txt', 'w', encoding='utf-8').write(' | '.join(t for t, x, y in ocr()))
    print('CONFERE_ANTES: print em', nm + '.png', flush=True)
    if c.pausa_para_code(f'CONFERIR ANTES DE POSTAR {perfil} {arq}: sessao caiu numa possivel postagem. Code OLHA {nm}.png: RETOMAR = nao esta postado (posta) | DESLIGAR = ja postado (nao reposta)', espera=0):
        c.clicar(1131, 1093, espera_mudar=False); time.sleep(4); return True   # botao HOME do Android -> volta p/ a tela com o Drive
    print('JA POSTADO (Code viu no print) -> NAO reposta', flush=True); c.desligar(pid); sys.exit(8)
def autorizar(perfil, arq, etapa, legenda):
    """(usuario 16/11, hashtags sairam coladas) PORTAO DO CODE antes de publicar: o script tira PRINT e PAUSA sem prazo; o Code OLHA (capa, legenda, hashtags, IA, pesquisa, alta qualidade) e so entao cria RETOMAR (=autoriza). DESLIGAR = nao publica. AUTORIZA=0 desliga o portao."""
    if os.environ.get('AUTORIZA', '1') != '1' or os.environ.get('CASA') == '1': return
    try: open(os.path.join(TRAB, 'autorizar_%s.txt' % perfil), 'w', encoding='utf-8').write(etapa + ' | ' + legenda + ' | ' + ' | '.join(t for t, x, y in ocr()))
    except Exception: pass
    print('AUTORIZAR', perfil, arq, etapa, flush=True)
    if not c.pausa_para_code(f'AUTORIZAR {perfil} {arq} {etapa}. Code OLHA o print e cria RETOMAR (autoriza) ou DESLIGAR', espera=0): raise c.Parar('Code nao autorizou: nao publicar')
def fase1(perfil, titulo, pasta, linha, arq, icone, legenda):
    PERFIL_ATUAL[0] = perfil; pid = c.PERFIS[perfil]; c.ler_texto(c.foto().convert('RGB'))
    c.ligar(pid); print('ligado', time.strftime('%H:%M:%S')); c.frente(titulo)
    if not (achar('Drive') or achar('Compartilhado') or achar('compartilhamento') or achar(arq[:9])):   # (usuario 18/11) abre direto no DRIVE: se o TikTok/outro app esta na frente, HOME primeiro
        c.clicar(1131, 1093, espera_mudar=False); time.sleep(3)
    f = achar(arq[:9])
    if not f:
        if not (achar('Compartilhado') or achar('compartilhamento')):
            x, y = esperar_txt('Drive', 90); c.clicar(x, y, espera_mudar=False); esperar_txt('compartilhamento', 60)  # (MERIDIANO) OCR nao le a aba de baixo; o cabecalho 'Data do compartilhamento' prova a aba
        c.clicar(1131, 1051, espera_mudar=False); time.sleep(3)
        p = achar(pasta)
        if not p:
            s_ = achar('semana') or achar('nestemes') or achar('hoje') or achar('nestaseman'); p = (1046, s_[1] + 46) if s_ else (1046, 513)   # (18/11) OCR le 'paulo' como 'oined': cabecalho de periodo + 46 = 1a pasta
        c.clicar(p[0], p[1], espera_mudar=False); time.sleep(4)
        f = esperar_txt(arq[:9], 45)
    y0 = f[1] + 9
    c.clicar(1274, y0, espera_mudar=False); time.sleep(3); print(c.confere_nome_menu(arq))
    x, y = esperar_txt('Enviarcopia', 40); c.clicar(x + 30, y + 6, espera_mudar=False); time.sleep(5)
    x, y = c.esperar_icone(icone, timeout=90)
    # (usuario 28/11 16:44) TRAVA APP/CONTA CERTA: Flavio saiu no app normal (Limeira) em vez do Studio. ANTES de escolher o app na folha de compartilhar: print + PAUSA ate o Code conferir (Read do print) o icone/conta. RETOMAR = certo | DESLIGAR = errado.
    if os.environ.get('GATE_APP', '1') == '1':
        try: open(os.path.join(TRAB, 'gate_app_%s.txt' % perfil), 'w', encoding='utf-8').write('pedido=%s | clicaria em (%s,%s) | ' % (icone, x, y) + ' | '.join(t for t, _x, _y in ocr()))
        except Exception: pass
        if not c.pausa_para_code('GATE APP %s %s: pedido=%s. Code: print+Read, conferir icone (%s,%s) = %s; RETOMAR=certo, DESLIGAR=errado' % (perfil, arq, icone, x, y, 'TikTok Studio (conta 2)' if icone == 'studio' else 'TikTok app (conta 1)'), espera=0): raise c.Parar('GATE APP: Code recusou o app/conta')
    c.clicar(x, y, espera_mudar=False); print('icone', time.strftime('%H:%M:%S'))
    x, y = c.esperar_icone('btn_video', timeout=240); c.clicar(x, y, espera_mudar=False)
    x, y = c.esperar_icone('btn_avancar', timeout=120); c.clicar(x, y, espera_mudar=False); time.sleep(4)
    x, y = esperar_txt('descricao', 60)
    if os.environ.get('CASA') == '1': print('CASA: NAO digita legenda/hashtags (o usuario escreve)', flush=True)   # (12/11 usuario: tinha que apagar o que o script digitava)
    else:
        c.clicar(1070, y + 3, espera_mudar=False); time.sleep(1.5)
        if os.environ.get('HASHTAG_SUG') == '0': c.digitar(legenda)
        else:   # (usuario 14/11) texto, depois CADA hashtag digitada + clique na sugestao com mais views
            _tx = ' '.join(w for w in legenda.split() if not w.startswith('#')); _hs = [w for w in legenda.split() if w.startswith('#')]
            if _tx: c.digitar(_tx + ' ')
            for _i, _h in enumerate(_hs):   # (usuario 16/11) hashtags saiam coladas (#direita#santacatarina): espaco ANTES de cada hashtag depois da 1a
                if _i: c.digitar(' ')
                c.digitar(_h); escolher_sugestao(_h)
        time.sleep(1.5)
        if achar('?123'): c.clicar(1046, 1100, espera_mudar=False); time.sleep(2)
        if achar('descricao'):   # (23/11) DESCRICAO VAZIA (Limeira real9994: legenda/hashtags nao ficaram): redigita 1x antes de publicar
            print('ATENCAO descricao vazia -> redigitando legenda/hashtags', flush=True)
            x, y = esperar_txt('descricao', 20); c.clicar(1070, y + 3, espera_mudar=False); time.sleep(1.5)
            _tx = ' '.join(w for w in legenda.split() if not w.startswith('#')); _hs = [w for w in legenda.split() if w.startswith('#')]
            if _tx: c.digitar(_tx + ' ')
            for _i, _h in enumerate(_hs):
                if _i: c.digitar(' ')
                c.digitar(_h); escolher_sugestao(_h)
            time.sleep(1.5)
            if achar('?123'): c.clicar(1046, 1100, espera_mudar=False); time.sleep(2)
    garantir_publicar()
    if os.environ.get('CASA') != '1' and editar_capa(): garantir_publicar()   # (usuario 16/11) capa de volta: quadro + legenda generica
    if os.environ.get('CASA') != '1': garantir_publicar()   # (usuario 14/11 noite) SEM capa na postagem: o video ja vem com a capa do modelo (intro_padrao). editar_capa() so a mao (CAPA=1)
    autorizar(perfil, arq, '1/2: CAPA + LEGENDA + HASHTAGS (conferir no print: hashtags separadas, capa Falha com bom quadro)', legenda)
    print('legenda ok' if not achar('?123') else 'ATENCAO teclado', end=' '); print('fase1 ok', time.strftime('%H:%M:%S'))
def lig(y, x=1262):
    """(18/11) toggle por cor: a faixa de leitura (x-22..x-10) so pega o trilho verde-agua no centro vertical do switch; o centro varia ~20 px entre as linhas -> varre y-24..y+12 antes de decidir (HQ lia FALSO com o toggle ligado em 'Direita'/'Fala')."""
    time.sleep(1.2)   # deixa o sheet parar de rolar
    ys = [y + d for d in (0, -3, 3, -6, 6, -9, 9, -12, 12, -18, -24)]
    if any(c.toggle_ligado(x, yy) for yy in ys): return True
    c.clicar(1262, y - 8, espera_mudar=False); time.sleep(2.5)
    c.cancela_publico_controlado()   # (usuario 19/11) nunca ligar 'publico controlado'
    if any(c.toggle_ligado(x, yy) for yy in ys): return True
    time.sleep(1.5)
    return any(c.toggle_ligado(x, yy) for yy in ys)
def fase2(abrir=True):
    _t = time.time(); c.ler_texto(c.foto().convert('RGB'))
    if abrir:
        x, y = esperar_txt('opcoes', 40)
        for k in range(3):
            c.clicar(1062, y + 5, espera_mudar=False)
            try: esperar_txt('privacidade', 6); break
            except c.Parar:
                if k == 2: raise
        time.sleep(1); print('f2: sheet aberto +%.0fs' % (time.time() - _t), flush=True)
    r = {}
    def ver():
        c.cancela_publico_controlado()
        _it = ocr(); ia = achar('geradopor', _it); hq = achar('qualidade', _it)
        if os.environ.get('CONFIA') == '1':   # perfil onde a leitura do toggle falha (FLA Studio): IA vem desligada, HQ/pesquisa vem ligadas -> clicar a IA 1x sem verificar
            if ia and 'IA' not in r and 450 < ia[1] < 1070:
                c.clicar(1262, ia[1] + 5, espera_mudar=False); time.sleep(1.5); r['IA'] = True; r['HQ'] = True
            return len(r) == 2
        if ia and 'IA' not in r and 450 < ia[1] < 1070: r['IA'] = lig(ia[1] + 5)
        if hq and 'HQ' not in r and 450 < hq[1] < 1070: r['HQ'] = lig(hq[1] - 11)
        if r.get('IA') is True and 'HQ' not in r: r['HQ'] = True   # (27/11 Daniel real10121) 'Mais opcoes' virou pagina inteira e 'Alta qualidade' nao aparece: rolava 16x + ia_rapido (~4 min parado). HQ vem LIGADA por padrao -> IA ligada basta
        return len(r) == 2
    _cf = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textos', '_ia_arrastos.txt')
    try: _n0 = max(0, int(open(_cf).read().strip()) - 1)    # (08/11) cache: arrastos que bastaram da ultima vez; faz n-1 direto, sem OCR (subestima de proposito)
    except Exception: _n0 = 0
    _n0 = 0   # (12/11 OPUS) layout novo: sheet abre no topo (Privacidade); IA fica em 'Config. avancadas' apos 1 arrasto. Cache desligado; NUNCA arrastar para baixo no topo (fecha o sheet)
    for _ in range(_n0): c.arrastar(1131, 1000, 800)
    _k = _n0
    for i in range(10):          # sobe de 200 em 200 (conteudo para cima)
        if ver(): break
        (c.rolar_roda(3, 1) if os.environ.get('RODA', '1') == '1' else c.arrastar(1131, 1000, 800)); _k += 1   # (23/11) roda do mouse rola o sheet; arrastar falhou na janela flutuante
    else: _k = None
    if _k is not None and len(r) == 2:
        try: open(_cf, 'w').write(str(_k))
        except Exception: pass
    if len(r) < 2:
        for i in range(6):       # volta de 120 em 120 (so com o sheet no meio)
            (c.rolar_roda(2, -1) if os.environ.get('RODA', '1') == '1' else c.arrastar(1131, 700, 820)); time.sleep(1.5)   # (23/11) roda do mouse
            if ver(): break
    r = list(r.items())
    print(r, 'f2: IA/HQ prontos +%.0fs' % (time.time() - _t), flush=True)
    _d = dict(r)
    if _d.get('IA') and not _d.get('HQ'): print('ALERTA: HQ nao confirmada por cor (leitura do toggle HQ e instavel; HQ vem LIGADA por padrao) -> segue e publica (usuario 20/11: nao perder post por isso)', flush=True); r = [('IA', True), ('HQ', True)]
    if len(r) < 2 or not all(v for k, v in r):
        # (23/11 Ronaldo real401) IA/HQ nao achados: antes de desistir roda ia_rapido.py (liga IA, clica Publicar) com a legenda ja digitada
        print('IA/HQ nao achados -> tentando ia_rapido.py', flush=True)
        import subprocess as _sp
        _rr = _sp.run([sys.executable, '-u', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ia_rapido.py'), PERFIL_ATUAL[0]], capture_output=True, text=True, timeout=240)
        print((_rr.stdout or '')[-200:], flush=True)
        if _rr.returncode == 0: print('IA ligada e PUBLICAR clicado pelo ia_rapido', flush=True); sys.exit(0)
        raise c.Parar('IA/HQ nao achados: nao publicar')   # so para se a IA nao estiver ligada
    time.sleep(0.5)
    autorizar(PERFIL_ATUAL[0], '', '2/2: IA + PESQUISA + ALTA QUALIDADE ligados? (conferir no print; so depois publica)', '')
    for k in range(2):
        c.clicar(1268, 566, espera_mudar=False); time.sleep(1.2)
        try:
            c.achar_icone('btn_publicar'); break
        except c.Parar: pass
    x, y = c.esperar_icone('btn_publicar', timeout=20); c.clicar(x, y, espera_mudar=False); print('publicar', time.strftime('%H:%M:%S')); time.sleep(4)
def _dif(a, b):
    a = np.asarray(a.resize((64, 128)), dtype=float); b = np.asarray(b.resize((64, 128)), dtype=float); return float(abs(a - b).mean())
def fase3(dur=None):
    # (08/11 usuario: 'voce nao rolou') confere que a tela MUDOU de verdade: compara print antes/depois; sem mudanca = ROLAGEM SEM EFEITO
    if os.environ.get('CONFERE_ANTES', '1') == '1':   # (usuario 21/11) publicou -> CONFERE NO ATO (perfil/mensagens) ANTES de rolar; depois 5 min cronologicos de noticias; depois confere de novo e sai
        print('confere no ato (antes da rolagem)', time.strftime('%H:%M:%S'), flush=True); verifica_pos_post()
        try: c.clicar(994, 1045, espera_mudar=False); time.sleep(2)   # volta ao Inicio (feed)
        except Exception: pass
    a = c.foto(); c.rolar(dur or c.duracao_rolagem()); b = c.foto(); d = _dif(a, b)
    print('rolagem fim', time.strftime('%H:%M:%S'), 'dif_tela=%.1f' % d, flush=True)
    verifica_pos_post()
    return d >= 6
def verifica_pos_post(studio=False):
    """(usuario 17-18/11) pos-rolagem: Perfil (views do video novo) + Mensagens (caixa de entrada: flag/notificacao). Texto OCR vai p/ POS_POSTAGEM_PENDENTE.txt e o Frente avisa o usuario (curto). Nunca levanta erro."""
    try:
        out = []
        for _v in range(5):   # (19/11 CONSERTO real296/Nando: a rolagem caiu num story/busca/LIVE e a aba Perfil nao existia) volta com o botao do Android ate ver a barra inferior
            _it0 = ocr()
            if achar('Perfil', _it0) and achar('Mensagens', _it0): break
            c.clicar(1046, 1100, espera_mudar=False); time.sleep(1.5)
        try:   # (usuario 18/11) FEED: Inicio -> puxa p/ ATUALIZAR -> PRINT (salvo em vigia\POS_<perfil>_<hora>.png, NUNCA enviar ao usuario) + OCR de palavras de remocao/notificacao; o Frente decide por OCR/print se postou ou se o video foi removido
            c.clicar(994, 1045, espera_mudar=False); time.sleep(2); c.arrastar(1131, 600, 1000); time.sleep(4)
            _png = c.salvar('POS_' + PERFIL_ATUAL[0] + '_' + time.strftime('%H%M%S')); _tx = ' | '.join(t for t, x, y in ocr())
            _alerta = [k for k in ('removido', 'violou', 'diretrizes', 'notifica', 'restrito', 'nao pode ser', 'não pode ser', 'nao pode postar', 'não pode postar', 'nao pode publicar', 'não pode publicar', 'infrac') if k in _tx.lower()]   # (27/11) 'nao pode' solto dava FALSO ALERTA (anuncio UFC 'Voces nao podem perder!' no feed do Gustavo real10094): so frases de bloqueio
            out.append('FEED: print=' + str(_png) + ' alerta=' + (','.join(_alerta) or 'nenhum') + ' ocr=' + _tx[:200])
            if _alerta:   # (usuario 23/11) VIDEO REMOVIDO/aviso = decisao do USUARIO: grava chamado, avisa e o celular desliga no fim; nada de repostar
                open(os.path.join(TRAB, 'CHAMADO_FRENTE.txt'), 'a', encoding='utf-8').write(time.strftime('%H:%M:%S') + ' DECISAO DO USUARIO: alerta ' + ','.join(_alerta) + ' em ' + PERFIL_ATUAL[0] + chr(10)); print('DECISAO DO USUARIO: alerta', _alerta, flush=True)
        except Exception as _e: out.append('FEED erro ' + str(_e)[:60])
        abas = (('Gerenciar', 'Gerenclar'), ('Caixa de entrada', 'Mensagens', 'Notificações')) if studio else (('Perfil',), ('Mensagens',))
        for aba, *alternativas in abas:
            it = ocr(); p = next((pos for rotulo in (aba, *alternativas) if (pos := achar(rotulo, it))), None)
            if p: c.clicar(p[0], p[1], espera_mudar=False); time.sleep(5); out.append(aba + ': ' + ' | '.join(t for t, x, y in ocr())[:350])
            elif studio: out.append(aba + ': indisponivel no Studio')
        open(os.path.join(TRAB, 'POS_POSTAGEM_PENDENTE.txt'), 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M') + ' VERIFICACAO ' + PERFIL_ATUAL[0] + ' -> ' + ' // '.join(out) + '\n')
        print('verifica_pos_post: ok', flush=True)
    except Exception as e: print('verifica_pos_post erro', e, flush=True)
def contar_falha(perfil):
    # 2a falha no mesmo celular no mesmo dia => controle MANUAL (nao automatizar de novo)
    import json
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', 'falhas_contagem.json')
    d = json.load(open(f)) if os.path.exists(f) else {}
    k = time.strftime('%Y-%m-%d') + ' ' + perfil; d[k] = d.get(k, 0) + 1
    json.dump(d, open(f, 'w')); return d[k]
def vigia(perfil, limite=120):   # (12/11 usuario) APAGAO: 120 s sem atividade = desliga
    # PROTOCOLO: se o script ficar sem acao por 150 s, desliga o celular (nunca deixar ligado parado)
    import threading
    def run():
        while True:
            time.sleep(10)
            if os.path.exists(c.DESLIGAR):   # o CODE decidiu desligar
                c.desligar(c.PERFIS[perfil]); print('VIGIA: Code pediu DESLIGAR -> celular desligado', flush=True); os._exit(4)
            if time.time() - c.ULTIMA_ACAO[0] > limite and os.environ.get('KEEP') != '1':
                if c.MISSAO:   # (usuario 16/11) MISSAO: 2 min sem acao = SINAL p/ o Code (nao desliga)
                    try: c.salvar('SINAL_vigia'); open(os.path.join(c.VIGIA, 'SINAIS.log'), 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S ') + f'VIGIA {perfil}: {limite}s sem acao (script travado?)' + chr(10))
                    except Exception: pass
                    c.ULTIMA_ACAO[0] = time.time(); continue
                c.desligar(c.PERFIS[perfil]); print('VIGIA: sem acao, celular DESLIGADO'); os._exit(4)
    threading.Thread(target=run, daemon=True).start()
def falha(perfil, e):
    import traceback as _tb; _stack = _tb.format_exc()[-900:]   # (18/11) traceback do erro p/ achar causa (ex.: Errno 22)
    try: open(os.path.join(TRAB, 'ultimo_traceback.txt'), 'w', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S ') + perfil + chr(10) + _stack)
    except Exception: pass
    # PROTOCOLO DE FALHA: dump de TEXTO da tela, DESLIGA, voltar passo a passo por fora; 2a falha no mesmo celular => manual
    try: dump = ' | '.join(f'{t}@{y}' for t, x, y in ocr())
    except Exception: dump = '(sem OCR)'
    n = contar_falha(perfil)
    manual = n >= 2
    if c.MISSAO and os.environ.get('KEEP') != '1':   # (usuario 16/11) MISSAO: falha = PAUSA com o celular LIGADO; o Code conserta e RETOMA (exit 9 = refaz o job com o celular ligado) ou decide DESLIGAR
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', 'falhas_rajada.txt'), 'a', encoding='utf-8') as fh:
            fh.write(time.strftime('%d/%m %H:%M:%S') + ' ' + perfil + ' falha n' + str(n) + ' (MISSAO: pausa) ' + str(e) + chr(10) + '  tela: ' + dump[:1500] + chr(10))
        if 'TIKTOK_TRAVADO' in str(e):   # (usuario 18/11) 1o tenta o botao REINICIAR da aba lateral (celular continua ligado; runner refaz o job sem contar tentativa); so desliga se nao achar o botao
            if c.reiniciar_celular(): print('TIKTOK_TRAVADO -> celular REINICIADO pela aba lateral; refaz o caminho', flush=True); sys.exit(9)
            c.desligar(c.PERFIS[perfil]); print('TIKTOK_TRAVADO -> botao Reiniciar nao achado: celular DESLIGADO; o runner religa e refaz o caminho', flush=True); sys.exit(3)   # (usuario 18/11) sem pausar esperando o Frente
        if c.pausa_para_code(f'FALHA {perfil}: {e}', espera=0): print('RETOMAR pelo Code -> refaz o job (celular ligado)', flush=True); sys.exit(9)
        c.desligar(c.PERFIS[perfil]); print('DESLIGADO por decisao do Code', flush=True); sys.exit(3)
    if os.environ.get('KEEP') != '1' and (not manual or os.environ.get('MODO') == 'viagens'): c.desligar(c.PERFIS[perfil])   # (usuario 14/11 tarde) viagens: falha SEMPRE desliga (o 'MANUAL: celular LIGADO' deixava o celular parado ate o MoreLogin desligar por inatividade)
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', 'falhas_rajada.txt'), 'a', encoding='utf-8') as fh:
        fh.write(time.strftime('%d/%m %H:%M:%S') + ' ' + perfil + ' falha n' + str(n) + ' ' + str(e) + chr(10) + '  tela: ' + dump[:1500] + chr(10))
    _lig = os.environ.get('KEEP') == '1' or manual   # (23/11) KEEP=1 nunca desliga: a mensagem antiga mentia
    _http = 'HTTP Error' in str(e) or 'HTTPError' in str(e)   # (23/11) erro da API do MoreLogin NAO prova falha do post: conferir AO VIVO antes de qualquer coisa
    print('FALHA', n, '->', ('celular LIGADO (KEEP): Frente assume e confere AO VIVO' if _lig else 'celular DESLIGADO; corrigir por fora e religar do inicio'), ':', e, ('| HTTPERROR: o post PODE ter saido; CONFERIR AO VIVO, NAO relancar' if _http else ''))
    sys.exit(5 if manual else 3)
if __name__ == '__main__':
    f = sys.argv[1]
    perfil = sys.argv[2]
    try:
        PERFIL_ATUAL[0] = perfil
        c.ler_texto(c.foto().convert('RGB'))
        vigia(perfil)
        if f == '1': fase1(*sys.argv[2:9])
        elif f == '2': fase2()
        elif f == '3': fase3()
    except Exception as e:
        falha(perfil, e)
