"""HOOK PreToolUse Bash (24/11 usuario): NUNCA ligar um 2o celular com outro ligado (gasta dolares do MoreLogin). Bloqueia comandos que ligam/lancam postagem se a API mostra algum celular ligado."""
import sys, os, json, re
if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'extrair', '_trabalho', 'USUARIO_ASSUMIU.txt')): sys.exit(0)   # (usuario 25/11 23:45) usuario assumiu o celular: hook nao vale
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    d = json.load(sys.stdin); cmd = (d.get('tool_input') or {}).get('command', '')
    if re.search(r'posta_um\.py|rajada_tudo\.py|lanca_bloco\.py|ia_rapido\.py|celular\.ligar|powerOn|\.ligar\(', cmd) and not re.search(r'^\s*(grep|cat|ls|tail|sed)\b', cmd):
        import hooklib as H
        on = H.ligados()
        if on:
            print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': f'[HOOK {H.hora()}] BLOQUEADO: celular(es) {on} JA LIGADO(S) pela API do MoreLogin. Ligar outro gasta os dolares do usuario. Desligue/confirme por print o que esta ligado (ou pergunte ao usuario: ele pode ter ligado) e so depois lance.'}}, ensure_ascii=False))
except Exception: pass
