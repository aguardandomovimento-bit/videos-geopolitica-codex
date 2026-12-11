r"""COMENTARIOS GENERICOS (usuario 15/11 noite: 'futuramente vou incluir'; sugestao do Code): banco de comentarios variados + limite diario por conta. DESLIGADO por padrao (COMENTAR=1 liga) e
a caixa de comentario NAO esta calibrada (COMMENT_XY). Uso futuro: from comentarios import proximo; texto = proximo(conta) (None = limite do dia/desligado)."""
import os, json, random, time
ARQ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'extrair', '_trabalho', 'comentarios_usados.json')
BANCO = ['Isso precisa ser dito mesmo', 'Concordo totalmente', 'Muita gente nao quer ver isso', 'Verdade, boa analise', 'Compartilhei com os amigos', 'Esse assunto ainda vai render',
         'Ponto importante demais', 'Foi exatamente isso que eu pensei', 'Quem acompanha ja sabia', 'Bem explicado, parabens', 'Vamos ver o que acontece agora', 'Tem muita coisa por tras disso']
def proximo(conta, limite_dia=2):
    if os.environ.get('COMENTAR') != '1': return None
    d = json.load(open(ARQ, encoding='utf-8')) if os.path.exists(ARQ) else {}; hoje = time.strftime('%Y-%m-%d'); u = d.get(conta, {}).get(hoje, [])
    if len(u) >= limite_dia: return None
    livres = [t for t in BANCO if t not in u] or BANCO; t = random.choice(livres); d.setdefault(conta, {})[hoje] = u + [t]; json.dump(d, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False); return t
