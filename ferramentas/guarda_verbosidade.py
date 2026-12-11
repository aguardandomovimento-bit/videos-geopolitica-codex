"""Trava de verbosidade (usuario 11/11): Stop hook. Se a ultima resposta do assistente passar de LIM caracteres ou 9 linhas, bloqueia 1x e manda reescrever curto."""
import sys, json
LIM = 700
try: d = json.load(sys.stdin)
except Exception: sys.exit(0)
if d.get('stop_hook_active'): sys.exit(0)
t = ''
try:
    for l in open(d.get('transcript_path', ''), encoding='utf-8'):
        try: o = json.loads(l)
        except Exception: continue
        m = o.get('message') or {}
        if o.get('type') == 'assistant' or m.get('role') == 'assistant':
            c = m.get('content')
            txt = ''.join(b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text') if isinstance(c, list) else (c or '')
            if txt.strip(): t = txt
except Exception: sys.exit(0)
if len(t) > LIM or t.count('\n') > 9:
    print(json.dumps({'decision': 'block', 'reason': f'TRAVA DE VERBOSIDADE: sua resposta teve {len(t)} caracteres. O usuario exige respostas SUCINTAS (ate 3 linhas, so falha/decisao/fim). Reescreva agora a resposta final em no maximo 3 linhas, sem tabelas e sem listas longas.'}))
