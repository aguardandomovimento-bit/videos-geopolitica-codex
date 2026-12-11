r"""Diretriz 07/11: cada video = 1 hashtag de PERSONAGEM citado + 1 de ESTADO do Brasil (nunca repete; depois capitais; depois cidades) + 1 da lista forte.
uso: python ferramentas\hashtags_bloco.py real15 real16 ...  -> grava textos\<nome>_postar.txt (linha1 legenda, linha2 hashtags). Estado persistente em textos\_geo_usados.txt"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import importlib.util
src = open(os.path.join(ROOT, 'ferramentas', 'preparar_postagem.py'), encoding='utf-8').read().split('for n in sys.argv')[0]
ns = {'__file__': os.path.join(ROOT, 'ferramentas', 'x.py')}; exec(src, ns)
PERS, LEG, norm = ns['PERS'], ns['LEGENDAS'], ns['norm']
LEG = [x for x in LEG if len(x.split()) >= 5] or LEG   # (usuario 18/11) legenda com poucas palavras = horrivel: minimo 5 palavras
ESTADOS = 'saopaulo riodejaneiro minasgerais bahia parana riograndedosul pernambuco ceara para santacatarina goias maranhao amazonas espiritosanto paraiba matogrosso riograndedonorte alagoas piaui distritofederal matogrossodosul sergipe rondonia tocantins acre amapa roraima'.split()
CAPITAIS = 'saopaulocapital riodejaneirocapital belohorizonte salvador curitiba portoalegre recife fortaleza belem florianopolis goiania saoluis manaus vitoria joaopessoa cuiaba natal maceio teresina campogrande aracaju portovelho palmas riobranco macapa boavista'.split()
CIDADES = 'campinas guarulhos santos osasco niteroi uberlandia londrina joinville ribeiraopreto sorocaba'.split()
LISTA = ['noticias', 'politica', 'bolsonaropresidente', 'brasil', 'direita', 'direitaconservadora', 'noticiastiktok', 'esquerda', 'senado']   # lista do usuario (06/11); SEM cidade/estado (usuario 14/11)
PF = os.path.join(ROOT, 'textos', '_pers_hash_usadas.txt')
pusadas = open(PF).read().split() if os.path.exists(PF) else []
for n in sys.argv[1:]:
    j = os.path.join(ROOT, 'extrair', '_audio', n + '.json')
    t = norm(' '.join(w['w'] for w in json.load(open(j, encoding='utf-8'))['words'])) if os.path.exists(j) else ''
    cont = sorted(((len(re.findall(r'\b(?:' + k + r')\w*', t)), h) for k, h in PERS), reverse=True)
    rank = []
    for c, h in cont:
        if c > 0 and h not in rank: rank.append(h)   # pessoas citadas, da MAIS falada para a menos
    # (usuario 14/11) ao inves da cidade: hashtag da pessoa mais falada AINDA NAO usada; se ja foi, vai para a 2a mais falada, e assim por diante
    pers = next((h for h in rank if h not in pusadas), None)
    if pers is None and rank:   # todas ja usadas: recomeca o ciclo com a mais falada
        pusadas = [h for h in pusadas if h not in rank]; pers = rank[0]
    if pers: pusadas.append(pers)
    i = sum(map(ord, n)); lst = [x for x in LISTA if x != pers]; l1 = lst[i % len(lst)]; l2 = lst[(i + 4) % len(lst)]
    if l2 == l1: l2 = lst[(i + 5) % len(lst)]
    tags = [pers or lst[(i + 7) % len(lst)], l1, l2]
    LU = os.path.join(ROOT, 'textos', '_legendas_usadas.txt'); lus = [l.strip() for l in open(LU, encoding='utf-8')] if os.path.exists(LU) else []   # (Opus 14/11) legenda NUNCA repete (256 e 292 sairam iguais)
    livres = [x for x in LEG if x not in lus]
    leg = livres[i % len(livres)] if livres else min(LEG, key=lambda x: max(k for k, l in enumerate(lus) if l == x))   # esgotou: a usada ha mais tempo
    _txt = open(LU, encoding='utf-8').read() if os.path.exists(LU) else ''
    open(LU, 'a', encoding='utf-8').write(('' if not _txt or _txt.endswith(chr(10)) else chr(10)) + leg + chr(10))
    open(os.path.join(ROOT, 'textos', n + '_postar.txt'), 'w', encoding='utf-8').write(leg + chr(10) + ' '.join('#' + x for x in tags) + chr(10))  # (ALBA 10/11, ordem do usuario) legenda generica + hashtags
    print(n, '|', leg, '|', ' '.join('#' + x for x in tags), '| ranking pessoas:', rank or '(nenhuma detectada)')
open(PF, 'w').write('\n'.join(pusadas))
