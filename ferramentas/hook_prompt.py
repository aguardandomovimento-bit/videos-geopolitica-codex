"""HOOK UserPromptSubmit (24/11 usuario): mensagem do usuario = PRIORIDADE MAXIMA. Injeta hora de Brasilia + regra."""
import sys, os, json, time, re
# (25/11 usuario) PALAVRA-CHAVE ATIVIDADE: mensagem com "atividade" liga o modo (flag); "fim atividade" desliga. O hook Stop (hook_celular_stop.py) impede parar enquanto houver "- [ ]" em extrair\_trabalho\ATIVIDADE_TAREFAS.txt.
# (usuario 25/11 23:45) USUARIO ASSUMIU O CELULAR: frases como "estou mexendo", "to mexendo", "assumi o celular" criam USUARIO_ASSUMIU.txt (hooks de celular deixam de valer); "devolvo", "pode retomar", "terminei no celular", "parei minha atividade" removem.
try:
    _in0 = json.load(sys.stdin); _p0 = (_in0.get('prompt') or '').lower()
    _fa = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', '_trabalho', 'USUARIO_ASSUMIU.txt')
    if re.search(r'devolv|pode retomar|terminei no celular|parei minha atividade|soltei o celular', _p0):
        if os.path.exists(_fa): os.remove(_fa)
    elif re.search(r'(estou|to|tô|ta|tá) mexendo|assum(i|o) o celular|eu assumo|deixa que eu mexo', _p0):
        open(_fa, 'w').write(time.strftime('%H:%M:%S'))
except Exception: _in0 = None
try:
    _in = _in0 if _in0 is not None else json.load(sys.stdin); _p = (_in.get('prompt') or '').lower()
    _fl = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'extrair', '_trabalho', 'ATIVIDADE.flag')
    if re.search(r'fim (da )?atividade|parar atividade|atividade off', _p):
        if os.path.exists(_fl): os.remove(_fl)
    elif re.search(r'atividade', _p):
        open(_fl, 'w').write('0')
except Exception: pass
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import hooklib as H
    try: on = H.ligados()
    except Exception: on = '?'
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': f'[HOOK] Hora de Brasilia agora {H.hora()}. Celulares ligados (API): {on}. REGRAS DO USUARIO: (1) a mensagem dele e PRIORIDADE: pare o que faz e responda ja; (2) resposta de 1 a 3 linhas, sem textao; (3) nunca decidir por log: ver tela (print+OCR) ou perguntar ao usuario; (4) prints so ao usuario em: erro/preso, post constatado, desligamento final (MoreLogin sem celular ligado); (5) nunca ligar 2 celulares.'}}, ensure_ascii=False))
except Exception: pass
