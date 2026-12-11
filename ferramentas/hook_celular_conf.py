"""HOOK PreToolUse Bash (usuario 25/11 21:16): celular LIGADO exige REGISTRO (registra_celular.py) e CONFERENCIA DE TELA a cada 35 s.
Sem sessao registrada ou conferencia vencida, so passam comandos de conferencia/registro/clique/desligar/leitura simples."""
import sys, os, json, re, time   # (27/11) BUG: faltava 'import time' -> idade sempre 9999 (conferencia nunca valia e travava todo comando)
if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'extrair', '_trabalho', 'USUARIO_ASSUMIU.txt')): sys.exit(0)   # (usuario 25/11 23:45) usuario assumiu o celular: hook nao vale, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    d = json.load(sys.stdin); cmd = (d.get('tool_input') or {}).get('command', '')
    ok = re.search(r'prova_print|registra_celular|desliga|SetCursorPos|mouse_event|FIM_CONFERIDO|PEDIDO_ACK|ALERTA_FRENTE|^\s*(cat|tail|ls|grep|head|echo)\b', cmd)
    import hooklib as H
    on = H.ligados()
    if on and not ok:
        R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'extrair', '_trabalho')
        ss = os.path.join(R, 'SESSAO_CELULAR.json'); uc = os.path.join(R, 'ULTIMA_CONFERENCIA.txt'); msg = ''
        sj = json.load(open(ss, encoding='utf-8')) if os.path.exists(ss) else None
        if not sj or set(sj.get('perfis', [])) != set(on):
            msg = 'CELULAR LIGADO ' + str(on) + ' SEM REGISTRO: rode ferramentas\\.venv-whisper\\Scripts\\python.exe ferramentas\\registra_celular.py e depois prova_print.py conf + Read.'
        else:
            try: idade = time.time() - float(open(uc).read().strip())
            except Exception: idade = 1e9
            if idade > 35: msg = 'CONFERENCIA DE TELA VENCIDA (' + str(int(min(idade, 9999))) + ' s) com celular ' + str(on) + ' ligado: rode prova_print.py conf e Read ANTES de qualquer outro comando (regra: a cada 30 s).'
        if msg: print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': '[HOOK ' + H.hora() + '] ' + msg}}, ensure_ascii=False))
except Exception: pass
