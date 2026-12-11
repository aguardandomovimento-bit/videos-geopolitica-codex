import sys, json, re
d = json.load(sys.stdin); c = (d.get('tool_input') or {}).get('command', '')
if 'para_lixo.py' in c: sys.exit(0)
mv = re.search(r'(\bmv\b|Move-Item|\bmove\b|\bcp\b.*&&.*\brm\b).*_lixo', c, re.I | re.S)
rm = re.search(r'(\brm\b|Remove-Item|\bdel\b|\berase\b)[^|;&]*\.mp4', c, re.I)
if mv or rm:
    print(r'BLOQUEADO: video so vai ao lixo se ja POSTADO. Use: ferramentas\.venv-whisper\Scripts\python.exe ferramentas\para_lixo.py <arquivo> (recusa o nao postado). Rejeitado pelo usuario -> triagem_videos\3_REFEITOS_AGUARDANDO_OK e refinar.', file=sys.stderr); sys.exit(2)
