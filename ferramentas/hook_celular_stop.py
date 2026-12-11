"""HOOK Stop (usuario 23/11): com celular virtual LIGADO e sem conferencia de TELA ha > 30 s, BLOQUEIA o fim da resposta e manda o Frente olhar a tela (prova_print.py) e agir. Nao mexe no script de postagem."""
import sys, os, json, time
_ASSUMIU = os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'extrair', '_trabalho', 'USUARIO_ASSUMIU.txt'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# (25/11 usuario: "cade o hook anti verborragia?") BREVIDADE PRIMEIRO: roda antes de fiscalizacao/atividade (antes nunca chegava nela). Bloqueia 1x por texto distinto (hash) p/ nao entrar em laco.
try:
    import hashlib as _hl
    _IN0 = json.load(sys.stdin); _tp0 = _IN0.get('transcript_path'); _tx0 = ''
    if _tp0 and os.path.exists(_tp0):
        for _l0 in reversed(open(_tp0, encoding='utf-8', errors='ignore').read().splitlines()[-80:]):
            try: _o0 = json.loads(_l0)
            except Exception: continue
            if _o0.get('type') == 'assistant':
                _t0 = ' '.join(b.get('text', '') for b in (_o0.get('message') or {}).get('content', []) if isinstance(b, dict) and b.get('type') == 'text').strip()
                if _t0: _tx0 = _t0; break
    _ln0 = [x for x in _tx0.splitlines() if x.strip()]
    if _tx0 and (len(_ln0) > 3 or len(_tx0) > 300):
        _hf0 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', '_trabalho', 'BREVIDADE_HASH.txt'); _h0 = _hl.md5(_tx0.encode('utf-8', 'ignore')).hexdigest()
        _ant0 = open(_hf0).read().strip() if os.path.exists(_hf0) else ''
        if _h0 != _ant0:
            open(_hf0, 'w').write(_h0)
            print(json.dumps({'decision': 'block', 'reason': 'BREVIDADE (ordem do usuario): sua ultima resposta tinha ' + str(len(_ln0)) + ' linhas/' + str(len(_tx0)) + ' caracteres. A PROXIMA resposta ao usuario: 1 UMA linha de ate 170 caracteres, sem tabela/lista. Reescreva agora e siga o trabalho.'})); sys.exit(0)
except SystemExit: raise
except Exception: pass
# (usuario 25/11 20:59) LIMPEZA E BANCO CONTINUOS: limpa_continuo.py precisa estar vivo (heartbeat < 5 min) e o banco precisa CRESCER todo dia (entrada BANCO no log de hoje apos 18h). Bloqueia no maximo 1x por hora.
try:
    import time as _t9
    _R9 = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); _hb = os.path.join(_R9, 'extrair', '_trabalho', 'limpa_continuo.hb'); _th = os.path.join(_R9, 'extrair', '_trabalho', 'LIMPA_HOOK_T.txt')
    _msg = ''
    _wh = os.path.join(_R9, 'extrair', '_trabalho', 'watchdog_celular.hb')
    if False: _msg = 'WATCHDOG DE CELULAR PARADO: reinicie ferramentas\watchdog_celular.py (desliga celular ligado > 22 min).'
    elif not os.path.exists(_hb) or _t9.time() - os.path.getmtime(_hb) > 300: _msg = 'LIMPEZA CONTINUA PARADA: reinicie ferramentas\limpa_continuo.py (video postado -> _lixo, audio usado -> _lixo, troca 1x1 do banco). Ordem do usuario 25/11.'
    else:
        _lg = os.path.join(_R9, 'extrair', '_trabalho', 'limpa_continuo.log'); _hoje = _t9.strftime('%H')
        if int(_hoje) >= 18 and not (os.path.exists(_lg) and ' BANCO ' in open(_lg, encoding='utf-8', errors='ignore').read() and _t9.strftime('%Y%m%d') == _t9.strftime('%Y%m%d', _t9.localtime(os.path.getmtime(_lg)))): _msg = 'BANCO NAO CRESCEU HOJE: baixe midia nova do Instagram por demanda (baixa_pasta.sh / madrugada_banco.py), mova ruins 1x1 e apague baixa qualidade. Ordem do usuario 25/11: banco aumenta todo dia.'
    if _msg and (not os.path.exists(_th) or _t9.time() - os.path.getmtime(_th) > 3600):
        open(_th, 'w').write(str(_t9.time())); print(json.dumps({'decision': 'block', 'reason': _msg})); sys.exit(0)
except SystemExit: raise
except Exception: pass
# (usuario 25/11 23:18) CONFIRMACAO DO POST NO PERFIL: post NAO CONSTATADO bloqueia o fim da resposta ate eu rodar confirma_post.py depois de VER o video no perfil.
try:
    import hooklib as _H3; _pc = _H3.pendente_confirmacao()
    if _pc: print(json.dumps({'decision': 'block', 'reason': 'CONFIRMACAO DO POST: ' + _pc})); sys.exit(0)
except SystemExit: raise
except Exception: pass
# (25/11 usuario) FISCALIZACAO CONTINUA: enquanto houver celular LIGADO, o Stop NUNCA libera (vale ate com stop_hook_active e antes da brevidade): forca conferir a TELA (prova_print conf) e OLHAR a cada ciclo (~30 s). Detecta TELA PARADA (mesmo hash da area do celular por >= 90 s) e manda ASSUMIR (nao esperar o script). Teto 400 ciclos por ligada; zera quando desliga.
try:
    import hooklib as _H1; _vf = _H1.verifica_fim()
    if _vf: print(json.dumps({'decision': 'block', 'reason': 'CHECAGEM DE FIM: ' + _vf})); sys.exit(0)
except SystemExit: raise
except Exception: pass
try:
    import celular_ligado as _c0, hashlib, glob, time as _tm, hooklib as H0
    _T0 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', '_trabalho'); _cnt = os.path.join(_T0, 'FISCAL_CICLOS.txt'); _hs = os.path.join(_T0, 'FISCAL_HASH.txt')
    _pd = H0.pedidos() if 'H0' in globals() else ''
    if not _ASSUMIU and (_c0.ligado() or H0.ligados()):   # (25/11 21:10) API tambem conta: opina ficou ligado 14 min sem a checagem disparar
        _n = int(open(_cnt).read().strip() or 0) if os.path.exists(_cnt) else 0
        if _n < 400:
            open(_cnt, 'w').write(str(_n + 1)); _extra = ''
            try:
                from PIL import Image
                _fs = sorted(glob.glob(os.path.join(_T0, 'provas', '*_conf.png')))
                if _fs:
                    _h = hashlib.md5(Image.open(_fs[-1]).convert('L').crop((10, 50, 210, 450)).resize((50, 100)).tobytes()).hexdigest(); _ant = open(_hs).read().split() if os.path.exists(_hs) else []
                    if _ant and _ant[0] == _h and _tm.time() - float(_ant[1]) >= 90: _extra = ' TELA PARADA ha ' + str(int(_tm.time() - float(_ant[1]))) + ' s (mesma imagem): ASSUMA AGORA o processo (veja o passo, aja pelo celular/OCR; se sem solucao em 3 min, DESLIGUE) - nao espere o script.'
                    else: open(_hs, 'w').write(_h + ' ' + (_ant[1] if _ant and _ant[0] == _h else str(_tm.time())))
            except Exception: pass
            _extra += (' PEDIDO DA AUTOMACAO PENDENTE: ' + _pd + ' (responda: RETOMAR/DESLIGAR em G:\\Meu Drive\\vigia ou aja; depois toque PEDIDO_ACK.txt).') if _pd else ''
            if not _extra.strip() and not _pd:   # (usuario 26/11 12:55) CHEGA DE 'ok' A CADA PASSO: sem problema o hook confere sozinho e NAO me faz responder
                import subprocess as _sp0
                try: _sp0.run([os.path.join(os.path.dirname(os.path.abspath(__file__)), '.venv-whisper', 'Scripts', 'python.exe'), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prova_print.py'), 'conf'], capture_output=True, timeout=60, creationflags=0x08000000)
                except Exception: pass
                sys.exit(0)
            print(json.dumps({'decision': 'block', 'reason': 'FISCALIZACAO CONTINUA (celular LIGADO, ciclo ' + str(_n + 1) + '): rode AGORA ferramentas\.venv-whisper\Scripts\python.exe ferramentas\prova_print_ocr.py conf (imprime o texto da tela; NAO use Read de imagem); aja se parado/erro (voce assume, nunca espere o script); depois repita a cada 30 s ate desligar. Resposta ao usuario: SOMENTE a palavra ok (sem resumo do passo, sem repetir o que a tela mostra); so escreva de verdade se houver ERRO/preso, post constatado ou desligamento final.' + _extra})); sys.exit(0)
    elif os.path.exists(_cnt): os.remove(_cnt)
except SystemExit: raise
except Exception: pass
# (24/11 usuario) BREVIDADE: resposta final com mais de 3 linhas = bloqueia UMA vez (stop_hook_active evita laco) e manda resumir (ideal 1 linha)
try:
    _in = json.load(sys.stdin)
    if not _in.get('stop_hook_active'):
        _tp = _in.get('transcript_path'); _txt = ''
        if _tp and os.path.exists(_tp):
            for _l in reversed(open(_tp, encoding='utf-8', errors='ignore').read().splitlines()[-60:]):
                try: _o = json.loads(_l)
                except Exception: continue
                if _o.get('type') == 'assistant':
                    _t = ' '.join(b.get('text', '') for b in (_o.get('message') or {}).get('content', []) if isinstance(b, dict) and b.get('type') == 'text').strip()
                    if _t: _txt = _t; break
        _ln = [x for x in _txt.splitlines() if x.strip()]
        if len(_ln) > 1 or len(_txt) > 170:
            print(json.dumps({'decision': 'block', 'reason': 'BREVIDADE (ordem do usuario): sua resposta tem ' + str(len(_ln)) + ' linhas/' + str(len(_txt)) + ' caracteres. Reescreva em 1 UMA linha de ate 170 caracteres, sem tabela/lista/explicacao. Prints so em erro/preso, post constatado, desligamento final.'})); sys.exit(0)
except SystemExit: raise
except Exception: pass
# (25/11 usuario) MODO ATIVIDADE: flag ligada + tarefa pendente ("- [ ]") = NAO PARAR. Teto 60 bloqueios (contador no flag) p/ nao travar para sempre.
try:
    _T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', '_trabalho'); _fl = os.path.join(_T, 'ATIVIDADE.flag'); _tf = os.path.join(_T, 'ATIVIDADE_TAREFAS.txt')
    if os.path.exists(_fl) and os.path.exists(_tf):
        _pend = [x.strip() for x in open(_tf, encoding='utf-8', errors='ignore').read().splitlines() if x.strip().startswith('- [ ]')]
        _n = int(open(_fl).read().strip() or 0)
        if _pend and _n < 60:
            open(_fl, 'w').write(str(_n + 1))
            print(json.dumps({'decision': 'block', 'reason': 'MODO ATIVIDADE ligado: ainda ha ' + str(len(_pend)) + ' tarefa(s) pendente(s) em extrair\_trabalho\ATIVIDADE_TAREFAS.txt. Proxima: ' + _pend[0][:150] + '. EXECUTE agora (Bash/montar; se aguardar job use ScheduleWakeup/Monitor), marque [x] ao concluir. So pare se a lista zerar, erro grave, celular indevido ou mensagem do usuario.'})); sys.exit(0)
except SystemExit: raise
except Exception: pass
try:
    import celular_ligado as c
    _af = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', '_trabalho', 'ALERTA_FRENTE.txt')
    if os.path.exists(_af) and os.path.getsize(_af) > 0 and time.time() - os.path.getmtime(_af) > 1800:
        try: os.remove(_af)   # (usuario 26/11 11:52) alerta velho (>30 min) nao bloqueia mais: some sozinho
        except Exception: pass
    if os.path.exists(_af) and os.path.getsize(_af) > 0:   # (23/11) fiscal gravou falha/tela parada: Frente tem que ler e AGIR, depois apagar o arquivo
        _t = open(_af, encoding='utf-8', errors='ignore').read().strip().splitlines()[-1][:200]
        print(json.dumps({'decision': 'block', 'reason': 'ALERTA DO FISCAL (' + _t + '). Veja extrair\_trabalho\A_CONFERIR.txt e o log do plano, confira o celular AO VIVO (OCR), aja (nunca relancar no escuro) e depois apague extrair\_trabalho\ALERTA_FRENTE.txt.'})); sys.exit(0)
    if c.ligado() and c.idade_conferencia() > 30 and not _ASSUMIU:   # (usuario 26/11) silencioso: o proprio hook confere; so bloqueia nos casos acima (alerta/parada)
        import subprocess as _sp1
        try: _sp1.run([os.path.join(os.path.dirname(os.path.abspath(__file__)), '.venv-whisper', 'Scripts', 'python.exe'), os.path.join(os.path.dirname(os.path.abspath(__file__)), 'prova_print.py'), 'conf'], capture_output=True, timeout=60, creationflags=0x08000000)
        except Exception: pass
    if False and c.ligado() and c.idade_conferencia() > 30:
        print(json.dumps({'decision': 'block', 'reason': 'CELULAR VIRTUAL LIGADO e sem conferencia da TELA ha mais de 30 s (regra do usuario). Rode agora: ferramentas\.venv-whisper\Scripts\python.exe ferramentas\prova_print_ocr.py conf (texto OCR da tela; NAO use Read de imagem); aja se estiver parado/erro; nao se baseie em log/vigia. Resposta ao usuario: SOMENTE a palavra ok (sem resumo do passo, sem repetir o que a tela mostra); so escreva de verdade se houver ERRO/preso, post constatado ou desligamento final.'}))
except Exception:
    pass
