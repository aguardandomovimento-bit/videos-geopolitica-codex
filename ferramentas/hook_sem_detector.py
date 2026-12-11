"""HOOK PreToolUse (usuario 06/12 00:01): PROIBIDO DETECTOR AUTOMATICO / LOOP DE ESPERA.
Motivo: em 05/12 um detector automatico (loop esperando o botao do ChatGPT mudar) falhou e ficou 2,5 min parado
enquanto o GPT ja tinha terminado em 40 s. REGRA: TODA deteccao e feita pelo AGENTE DE IA olhando a tela
(1 print + Read, ou 1 OCR) a cada passo, nunca por loop/polling/until/sleep longo dentro de comando ou script.
Bloqueia: while/for/until com sleep, sleep >= 10 s, time.sleep(>=10), Start-Sleep >= 10, e scripts .py/.ps1/.sh
chamados no comando que contenham loop com sleep. So o usuario pode alterar este hook."""
import sys, json, re, os

LOOP = re.compile(r'(^|;|&&|\bdo\b|:)\s*(while\b|until\b|for\b[^\n]*\b(in|range|seq)\b[^\n]*(:|;\s*do\b))', re.I)  # so laco de verdade (comando/instrucao), nao list comprehension
SLEEP = re.compile(r'(time\.sleep|\bsleep\b|Start-Sleep|Thread\.sleep|setTimeout|wait_for|esperar_txt|esperar_icone|espera_fim)', re.I)
LONGO = re.compile(r'(\bsleep\s+([1-9]\d+)|time\.sleep\(\s*([1-9]\d+)|Start-Sleep\s+(-s(econds)?\s+)?([1-9]\d+)|Start-Sleep\s+-m(illiseconds)?\s+(\d{5,}))', re.I)


def tem_loop_espera(txt):
    # loop cujo corpo (mesma linha ou ate 6 linhas abaixo) tem sleep/espera
    linhas = txt.splitlines() or [txt]
    for i, l in enumerate(linhas):
        if LOOP.search(l):
            bloco = '\n'.join(linhas[i:i + 7])
            # detector = laco que espera E confere algo (tela, clipboard, tempo, arquivo, status, grep)
            if SLEEP.search(bloco) and re.search(r'grab|ocr|clipboard|time\.time|isfile|exists|status|grep|curl|until|\bbreak\b|if\s', bloco, re.I):
                return True
    return False


def scripts_citados(c):
    out = []
    for m in re.finditer(r'([A-Za-z]:[\\/][^\s"\']+\.(?:py|ps1|sh)|(?:\.{0,2}[\\/])?[\w\-\\/\.]+\.(?:py|ps1|sh))', c):
        p = m.group(1).replace('/c/', 'C:/', 1) if m.group(1).startswith('/c/') else m.group(1)
        for base in ('', os.getcwd(), r'C:\Users\namor\videos-geopolitica', r'C:\Users\namor\videos-geopolitica\extrair\_trabalho'):
            q = os.path.join(base, p) if base else p
            if os.path.isfile(q):
                out.append(q); break
    return out


try:
    d = json.load(sys.stdin)
    ti = d.get('tool_input') or {}
    c = '\n'.join(str(v) for v in ti.values() if isinstance(v, str))
    motivo = None
    if d.get('tool_name') == 'Monitor':
        motivo = 'Monitor/until-loop = detector automatico'
    elif LONGO.search(c):
        motivo = 'sleep/espera >= 10 s no comando'
    elif tem_loop_espera(c):
        motivo = 'loop com sleep/espera no comando'
    else:
        for s in scripts_citados(c):
            # so scripts AVULSOS do agente (scratchpad/Temp/extrair\_trabalho); ferramentas\ do projeto (posta_um, celular...) nao sao bloqueadas
            if 'ferramentas' in s.replace('/', '\\').lower().split('\\')[:-1] and '_trabalho' not in s.lower():
                continue
            try:
                txt = open(s, encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            if LONGO.search(txt) or tem_loop_espera(txt):
                motivo = 'script %s tem loop/espera automatica' % os.path.basename(s)
                break
    if motivo:
        print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
            'permissionDecisionReason': '[HOOK SEM DETECTOR] ' + motivo + '. ORDEM DO USUARIO (06/12): toda deteccao e feita pelo AGENTE DE IA: faca 1 acao, tire 1 print (PRINT_AUTORIZADO + Read) ou 1 OCR e decida voce; nada de loop/polling/until/sleep longo.'}}, ensure_ascii=False))
except Exception:
    pass
