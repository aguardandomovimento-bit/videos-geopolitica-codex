"""HOOK PreToolUse (usuario 26/11 00:36): BARRA prints/imagens ao usuario. So 3 casos: ERRO/PRESO, POST CONSTATADO, DESLIGAMENTO FINAL.
Para liberar UM envio: `touch extrair\_trabalho\PRINT_AUTORIZADO.txt` (vale 120 s) e dizer o motivo (erro|post|desligamento).
- SendUserFile / SendToProject*: bloqueado sem a marca.
- Read de imagem fora de extrair\_trabalho\provas (conferencia da tela e interna): bloqueado sem a marca."""
import sys, os, json, time, re
try:
    d = json.load(sys.stdin); tn = d.get('tool_name', ''); ti = d.get('tool_input') or {}
    R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'extrair', '_trabalho')
    mk = os.path.join(R, 'PRINT_AUTORIZADO.txt')
    ok = os.path.exists(mk) and time.time() - os.path.getmtime(mk) < 120
    bloqueia = False
    if re.match(r'(SendUserFile|SendToProject)', tn): bloqueia = True
    elif tn == 'Read':
        p = (ti.get('file_path') or '').lower().replace('/', '\\')
        if re.search(r'\.(png|jpe?g|gif|webp|bmp)$', p): bloqueia = True   # (26/11 00:40) ate a conferencia interna: o usuario ve as imagens; usar o OCR que o hook PostToolUse entrega
    if bloqueia and not ok:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': '[HOOK PRINT] Print/imagem ao usuario so em ERRO/PRESO, POST CONSTATADO ou DESLIGAMENTO FINAL. Se for um desses, toque extrair\\_trabalho\\PRINT_AUTORIZADO.txt (vale 120 s) e tente de novo; senao NAO envie.'}}, ensure_ascii=False))
except Exception: pass
