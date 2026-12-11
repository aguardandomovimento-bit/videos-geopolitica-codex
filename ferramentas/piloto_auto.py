r"""PILOTO AUTOMATICO DAS PAUSAS (usuario 18/11: 'voce esta enchendo a janela de contexto'): responde sozinho as PAUSAS do runner quando as regras passam por OCR; so escreve CHAMADO_FRENTE.txt quando uma regra FALHA (ou ha FALHA/tela inesperada).
Regras: CONFERIR ANTES -> libera se nao ha POSTOU-<n> no confirmacoes_postagem.log | AUTORIZAR 1/2 -> legenda (textos\real<n>_postar.txt) e hashtags aparecem na tela, sem #brasilia, sem palavra de CTA | AUTORIZAR 2/2 -> alta qualidade/pesquisa ligadas e direitos DESLIGADO quando visiveis (IA/HQ ja verificados pelo script) | CHECKIN rolagem -> sem live/novela/anuncio/foto | FALHA/outros -> chamado.
uso: python ferramentas\piloto_auto.py   (instancia unica; sai sozinho apos 40 min sem pausa e sem runner)"""
import os, sys, re, json, time, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
import celular as c, rajada
T = os.path.join(R, 'extrair', '_trabalho'); LOG = os.path.join(T, 'piloto_auto.log')
CTA = ('comente', 'comenta', 'segue', 'siga', 'curta', 'curte', 'compartilh', 'assista', 'veja ate', 'inscreva', 'marque', 'clique', 'link')
def log(m): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + m + '\n')
def chamado(m):
    open(os.path.join(T, 'CHAMADO_FRENTE.txt'), 'w', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S') + ' PILOTO_AUTO: ' + m + '\n'); log('CHAMADO ' + m)
def tela(): return ' | '.join(t for t, x, y in rajada.ocr())
def N(s): return re.sub(r'[^a-z0-9#]', '', s.lower())
def retomar(): open(os.path.join(c.VIGIA, 'RETOMAR.txt'), 'w').write('piloto_auto')
vistos = set(); ocioso = time.time(); _ult_tr = 0; _fora = 0
log('piloto iniciado')
while time.time() - ocioso < 2400:
    try:
        pj = c.PAUSA
        if not os.path.exists(pj):
            if time.time() - _ult_tr > 30:   # (usuario 18/11) TRILHA UNICA: celular ligado e script sem pausa -> confere por OCR se esta fora da trilha (Arquivos/Configuracoes/Relogio...); 2 leituras seguidas = CHAMADO
                _ult_tr = time.time()
                try:
                    if any(c.status(_p) == 4 for _p in c.PERFIS.values()):
                        import trilha; _f = trilha.fora_da_trilha()
                        _fora = _fora + 1 if _f else 0
                        if _fora == 2: chamado('FORA DA TRILHA (' + ','.join(_f) + '): voltar a trilha Drive->TikTok ou desligar/religar o celular (reinicia_e_rola.py) e refazer o caminho')
                    else: _fora = 0
                except Exception as e: log('trilha erro ' + str(e)[:80])
            time.sleep(3); continue
        d = json.load(open(pj, encoding='utf-8')); chave = (d.get('ts'), d.get('motivo', '')[:40])
        if chave in vistos: time.sleep(3); continue
        vistos.add(chave); ocioso = time.time(); mo = d.get('motivo', ''); m = re.search(r'real(\d+)', mo); n = m.group(1) if m else ''
        tx = tela(); nt = N(tx)
        if mo.startswith('CONFERIR ANTES'):
            conf = open(os.path.join(T, 'confirmacoes_postagem.log'), encoding='utf-8', errors='replace').read() if os.path.exists(os.path.join(T, 'confirmacoes_postagem.log')) else ''
            if re.search(r'POSTOU-%s-' % n, conf): chamado(f'real{n} JA tem POSTOU no registro: nao repostar (DESLIGAR?)')
            else: retomar(); log(f'CONFERIR ANTES real{n}: sem POSTOU -> retomar')
        elif 'AUTORIZAR' in mo and '1/2' in mo:
            f = os.path.join(R, 'textos', f'real{n}_postar.txt'); L = open(f, encoding='utf-8-sig').read().split('\n') if os.path.exists(f) else ['', '']
            leg, tags = L[0].strip(), (L[1] if len(L) > 1 else '')
            falt = [w for w in re.findall(r'#\w+', tags) if N(w) not in nt]
            pal = [w for w in leg.split() if len(w) > 3]; ach = sum(1 for w in pal if N(w) in nt)
            erros = []
            if len(leg.split()) < 5: erros.append('legenda < 5 palavras')
            if any(k in leg.lower() for k in CTA): erros.append('legenda com CTA')
            if '#brasilia' in nt: erros.append('#brasilia na tela')
            if pal and ach < max(1, len(pal) // 2): erros.append('legenda nao aparece na tela')
            if falt: erros.append('hashtags nao vistas: ' + ' '.join(falt))
            if erros: chamado(f'AUTORIZAR 1/2 real{n}: ' + '; '.join(erros))
            else: retomar(); log(f'AUTORIZAR 1/2 real{n} ok -> retomar')
        elif 'AUTORIZAR' in mo and '2/2' in mo:
            ons = {}
            for nome, chaves in (('HQ', ('altaqualidade', 'carregamentosdealta')), ('PESQUISA', ('pesquisavisual', 'pesquisa visual'))):
                a = next(((x, y) for t, x, y in rajada.ocr() if any(k in N(t) for k in chaves)), None)
                if a: ons[nome] = any(c.toggle_ligado(1262, a[1] + d_) for d_ in (0, -3, 3, -6, 6, -9, 9, -12, 12, -18, -24))
            dr = next(((x, y) for t, x, y in rajada.ocr() if 'direitosautorais' in N(t)), None)
            if dr and any(c.toggle_ligado(1262, dr[1] + d_) for d_ in (0, -3, 3, -6, 6, -9, 9, -12, 12)): ons['DIREITOS_LIGADO'] = True
            if 'disclosure' in nt or 'adauthorization' in nt or 'divulgacaodeconteudo' in nt and 'maisopcoes' not in nt: chamado('2/2: tela de anuncios/disclosure aberta')
            elif any(v is False for k, v in ons.items() if k != 'DIREITOS_LIGADO') or ons.get('DIREITOS_LIGADO'): chamado(f'2/2 real{n}: toggles {ons}')
            else: retomar(); log(f'AUTORIZAR 2/2 real{n} ok {ons} -> retomar')
        elif 'CHECKIN' in mo:
            import trilha
            if trilha.fora_da_trilha(): chamado('CHECKIN: FORA DA TRILHA (' + ','.join(trilha.fora_da_trilha()) + ')')
            elif any(k in nt for k in ('aovivo', 'live', 'novela', 'patrocinado', 'sponsored', 'episodio')): chamado('CHECKIN: live/novela/anuncio na tela')
            else: retomar(); log('CHECKIN ok -> retomar')
        else: chamado('pausa nao prevista: ' + mo[:160])
    except Exception as e: log('erro ' + str(e)[:120])
    time.sleep(3)
log('piloto encerrado (ocioso)')
