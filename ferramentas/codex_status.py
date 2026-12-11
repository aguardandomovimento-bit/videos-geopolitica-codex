r"""STATUS DO CODEX (o Frente consulta para o usuario): modelo, esforco, uso das janelas de 5 h e semanal, plano, creditos. Fonte: ~/.codex/config.toml e o ultimo evento rate_limits dos logs de sessao (~/.codex/sessions). Nao imprime segredos.
uso: python ferramentas\codex_status.py
Mudar modelo/esforco: editar `model` e `model_reasoning_effort` em ~/.codex/config.toml (FORA do app do Codex aberto em sessao ativa) ou `codex exec -m <modelo> -c model_reasoning_effort=\"high\"` por chamada. Modelos: gpt-6.2-astra (mais capaz) | gpt-6.2-sol (padrao dia a dia) | gpt-6-luna (rapido/barato) ; esforco: low|medium|high|xhigh|max."""
import os, glob, json, time, tomllib
H = os.path.expanduser('~/.codex')
c = tomllib.load(open(f'{H}/config.toml', 'rb'))
print('modelo:', c.get('model'), '| esforco:', c.get('model_reasoning_effort'))
best = None
for fn in sorted(glob.glob(f'{H}/sessions/**/*.jsonl', recursive=True), key=os.path.getmtime, reverse=True)[:60]:
    for l in open(fn, encoding='utf-8', errors='ignore'):
        if 'rate_limits' not in l: continue
        try: d = json.loads(l)
        except Exception: continue
        p = d.get('payload', {}); rl = p.get('rate_limits') or (p.get('info') or {}).get('rate_limits')
        if rl and (best is None or d.get('timestamp', '') > best[0]): best = (d.get('timestamp', ''), rl)
if not best: print('sem dados de limite nos logs (rodar uma chamada ao Codex antes)'); raise SystemExit
ts, rl = best
def j(x): return time.strftime('%d/%m %H:%M', time.localtime(x['resets_at'])) if x and x.get('resets_at') else '?'
pr, se = rl.get('primary') or {}, rl.get('secondary') or {}
print(f"plano: {rl.get('plan_type')} | leitura de {ts[:16]}Z")
print(f"janela 5 h: {pr.get('used_percent')}% usado (renova {j(pr)}) | semanal: {se.get('used_percent')}% usado (renova {j(se)})")
cr = rl.get('credits') or {}
print(f"creditos extras: {cr.get('balance')} (ilimitado={cr.get('unlimited')}) | limite atingido: {rl.get('rate_limit_reached_type')}")
