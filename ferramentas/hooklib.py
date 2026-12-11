"""(24/11 usuario) Base dos HOOKS do celular. Verdade = API do MoreLogin (status 4 = ligado) + relogio da maquina (Brasilia) + CRONOMETRO proprio. NUNCA log de script (atrasado/errado)."""
import os, sys, json, time, glob
R = r'C:\Users\namor\videos-geopolitica'; TRAB = os.path.join(R, 'extrair', '_trabalho'); CRON = os.path.join(TRAB, 'CRONOMETRO_CELULAR.json')
sys.path.insert(0, os.path.join(R, 'ferramentas'))
def ligados():
    # (usuario 26/11 12:52) LENTIDAO: 10 chamadas seguidas a API levavam ~19 s em CADA hook (4 hooks por comando). Agora em paralelo + cache de 8 s.
    import celular, concurrent.futures as cf
    _c = os.path.join(TRAB, 'LIGADOS_CACHE.json')
    try:
        d = json.load(open(_c, encoding='utf-8'))
        if time.time() - d['t'] < 8: return d['l']
    except Exception: pass
    def _s(kv):
        try: return kv[0] if celular.status(kv[1]) == 4 else None
        except Exception: return None
    with cf.ThreadPoolExecutor(10) as ex: r = [k for k in ex.map(_s, list(celular.PERFIS.items())) if k]
    try: json.dump({'t': time.time(), 'l': r}, open(_c, 'w', encoding='utf-8'))
    except Exception: pass
    return r
def hora(t=None): return time.strftime('%H:%M:%S', time.localtime(t or time.time()))
def cronometro(on):
    """grava a PRIMEIRA vez que o hook viu cada perfil ligado; limpa os desligados. Devolve {perfil: minutos}."""
    try: d = json.load(open(CRON, encoding='utf-8'))
    except Exception: d = {}
    now = time.time(); d = {k: v for k, v in d.items() if k in on}
    for k in on: d.setdefault(k, now)
    json.dump(d, open(CRON, 'w', encoding='utf-8')); return {k: (now - v, v) for k, v in d.items()}
def limpa_confs(manter=1):
    fs = sorted(glob.glob(os.path.join(TRAB, 'provas', '*_conf.png')))
    for f in fs[:-manter]:
        try: os.remove(f)
        except OSError: pass
def desliga_todos(motivo):
    import celular
    for k, v in celular.PERFIS.items():
        if celular.status(v) == 4:
            try: celular.desligar(v)
            except Exception: pass
    try: open(os.path.join(TRAB, 'HOOK_DESLIGOU.log'), 'a', encoding='utf-8').write(f'{time.strftime("%d/%m %H:%M:%S")} {motivo}\n')
    except Exception: pass

def pedidos():
    """(25/11 usuario) PEDIDOS DA AUTOMACAO: o script PAUSOU esperando o Frente (vigia\PAUSA.json) ou chamou (CHAMADO_FRENTE/A_CONFERIR mais novos que PEDIDO_ACK.txt). Devolve texto ('' se nada). Resposta = RETOMAR/DESLIGAR em G:\Meu Drive\vigia ou agir, e depois `touch extrair\_trabalho\PEDIDO_ACK.txt`."""
    out = []; ack = os.path.join(TRAB, 'PEDIDO_ACK.txt'); t_ack = os.path.getmtime(ack) if os.path.exists(ack) else 0
    pj = r'G:\Meu Driveigia\PAUSA.json'
    try:
        if os.path.exists(pj) and not os.path.exists(r'G:\Meu Driveigia\RETOMAR.txt'):
            out.append('SCRIPT PAUSADO ESPERANDO VOCE (PAUSA.json, ha %d s): %s' % (time.time() - os.path.getmtime(pj), open(pj, encoding='utf-8', errors='ignore').read()[:300].replace(chr(10), ' ')))
    except Exception: pass
    for nome in ('CHAMADO_FRENTE.txt', 'A_CONFERIR.txt', 'ALERTA_FRENTE.txt'):
        f = os.path.join(TRAB, nome)
        try:
            if os.path.exists(f) and os.path.getsize(f) > 0 and os.path.getmtime(f) > t_ack and time.time() - os.path.getmtime(f) < 6 * 3600:
                out.append(nome + ' (' + hora(os.path.getmtime(f)) + '): ' + open(f, encoding='utf-8', errors='ignore').read().strip().splitlines()[-1][:220])
        except Exception: pass
    return ' || '.join(out)

def pendente_confirmacao():
    """(usuario 25/11 23:18) Post que o script deixou NAO CONSTATADO (A_CONFERIR) exige PERFIL_CONFIRMADO_<N>.txt (ferramentas\confirma_post.py) feito por mim apos ver o video no perfil."""
    try:
        import glob, re, time as _t
        for lg in glob.glob(os.path.join(TRAB, 'plano_um_real*.log')):
            if _t.time() - os.path.getmtime(lg) > 8 * 3600: continue
            s = open(lg, encoding='utf-8', errors='ignore').read()
            if 'NAO CONSTATADO' not in s.replace('(tentativas', '') and 'A_CONFERIR real' not in s: continue
            if re.search(r'OK .* CONSTATADO em', s): continue
            n = re.search(r'real(\d+)', os.path.basename(lg)).group(1)
            mk = os.path.join(TRAB, f'PERFIL_CONFIRMADO_{n}.txt')
            if not os.path.exists(mk) or os.path.getmtime(mk) < os.path.getmtime(lg) - 60:
                return f'POST real{n} NAO CONSTATADO pelo script: veja o VIDEO no perfil (prova_print conf + Read), depois rode ferramentas\\.venv-whisper\\Scripts\\python.exe ferramentas\\confirma_post.py {n} <postado|nao_postado|desconhecido> "o que vi". Sem isso NAO diga postado.'
        return ''
    except Exception: return ''
def verifica_fim():
    """(25/11 usuario) CHECAGEM DE FIM: se um post foi dado como CONSTATADO/NAO CONSTATADO (linha em fila_posts.log ou plano_um_*.log) e ainda NAO ha prova de DESLIGADO depois dele (print *_desligado.png mais novo que a linha, com API sem celular ligado), devolve instrucao; '' se tudo certo."""
    try:
        import glob
        fl = os.path.join(TRAB, 'fila_posts.log')
        if not os.path.exists(fl): return ''
        ult = [l for l in open(fl, encoding='utf-8', errors='ignore').read().splitlines() if 'CONSTATADO' in l]
        if not ult: return ''
        t_fim = os.path.getmtime(fl)
        if ligados(): return ''
        provas = [f for f in glob.glob(os.path.join(TRAB, 'provas', '*_desligado.png')) if os.path.getmtime(f) >= t_fim - 60]
        marca = os.path.join(TRAB, 'FIM_CONFERIDO.txt')
        if provas or (os.path.exists(marca) and os.path.getmtime(marca) >= t_fim): return ''
        return 'POST ' + ult[-1][:120] + ': falta PROVA DE DESLIGAMENTO. Rode prova_print.py desligado (API sem celular ligado + MoreLogin tudo Partir), OLHE, e confira o perfil do post (tela/print) se foi NAO CONSTATADO; depois toque extrair\_trabalho\FIM_CONFERIDO.txt.'
    except Exception: return ''
