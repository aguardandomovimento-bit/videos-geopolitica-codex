"""Hook PreToolUse (usuario 13/11): o que exige ORDEM EXPRESSA do usuario passa por confirmacao NA TELA dele (permissionDecision=ask).
- gravar/mover/apagar em G:\\Meu Drive (exceto entrega_pda.py / faz_video.py --pda, que ja passam pelo portao)
- postar / ligar celular (lanca_bloco, rajada_tudo, morelogin, adb)
Ler/listar o Drive passa livre."""
import sys, json, re
try: d = json.load(sys.stdin)
except Exception: sys.exit(0)
ti = d.get('tool_input') or {}
c = ti.get('command', '') or ''
fp = (ti.get('file_path', '') or '').replace('\\', '/')
motivo = None
if d.get('tool_name') in ('Write', 'Edit', 'NotebookEdit') and 'meu drive' in fp.lower():
    motivo = f'gravar no Drive ({fp})'
elif c:
    if re.search(r'lanca_bloco|rajada_tudo|morelogin|\badb\b', c, re.I):
        motivo = 'POSTAR / ligar celular'
    elif re.search(r'meu drive', c, re.I) and not re.search(r'entrega_pda\.py|faz_video\.py[^\n]*--pda', c, re.I) \
            and re.search(r'\b(cp|mv|rm|del|move|copy|Copy-Item|Move-Item|Remove-Item|Rename-Item|Set-Content|Out-File|New-Item|ffmpeg|shutil|rclone|robocopy|xcopy)\b|>', c, re.I):
        motivo = 'gravar/mover/apagar no Drive'
if motivo:
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'ask',
        'permissionDecisionReason': f'ORDEM EXPRESSA necessaria: {motivo}. So aprove se VOCE mandou fazer isso.'}}))
sys.exit(0)
