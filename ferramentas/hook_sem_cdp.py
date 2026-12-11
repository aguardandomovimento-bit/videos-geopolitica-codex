"""HOOK PreToolUse (usuario 01/12): PROIBIDO controlar navegadores PhoneGrid/MoreLogin/Chrome por DEPURACAO (CDP / remote-debugging-port).
Deixa rastro e derrubou as contas para verificacao em 01/12. Sem excecao: so o usuario pode alterar este hook."""
import sys, json, re
try:
    d = json.load(sys.stdin); ti = d.get('tool_input') or {}
    c = ' '.join(str(v) for v in ti.values() if isinstance(v, str))
    pad = r'remote-debugging|debugging-port|webSocketDebuggerUrl|127\.0\.0\.1:\d+/json|localhost:\d+/json|/json/(new|list|version|activate)|Runtime\.evaluate|Input\.(dispatch|insertText)|Page\.captureScreenshot|DevTools|devtools/page|\bcdp2?\.mjs|clkxy\.mjs|shot\.mjs|dlg\.mjs|criapag\.sh|puppeteer|playwright|chrome-remote-interface|PhoneGrid.{0,40}(env-kit|debug)'
    if re.search(pad, c, re.I):
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny', 'permissionDecisionReason': '[HOOK SEM CDP] PROIBIDO controlar navegador PhoneGrid/MoreLogin por depuracao (CDP/porta de debug): deixa rastro e derrubou as contas em 01/12. Use so mouse real com o usuario liberando, ou o usuario faz.'}}, ensure_ascii=False))
except Exception: pass
