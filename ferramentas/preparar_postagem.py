r"""Separa legenda genérica + EXATAMENTE 3 hashtags (sem emoji) ANTES de abrir o celular.
uso: python ferramentas\preparar_postagem.py <nome> [<nome>...]   -> imprime e grava textos\<nome>_postar.txt (linha 1 legenda, linha 2 hashtags)
Hashtags: personagens citados (texto/transcrição) primeiro; completa com direita/neutras. Legenda sem acento e sem emoji."""
import sys, os, json, re, random, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PERS = [(r'tarcisio|tarsizio', 'tarcisiodefreitas'), (r'nikolas|nicolas', 'nikolasferreira'), (r'cleitinho', 'cleitinhoazevedo'), (r'flavio', 'flaviobolsonaro'),
        (r'trump', 'donaldtrump'), (r'mendonca', 'andremendonca'), (r'moraes|morais', 'alexandredemoraes'), (r'moro', 'sergiomoro'),
        (r'eduardo', 'eduardobolsonaro'), (r'michelle?', 'michellebolsonaro'), (r'bolsonaro', 'bolsonaro'), (r'lula', 'lula'), (r'alcolumbre|davi', 'senado'),
        (r'tebet|simone', 'simonetebet'), (r'alckmin', 'geraldoalckmin'), (r'dilma', 'dilmarousseff'), (r'tabata', 'tabataamaral'), (r'haddad', 'fernandohaddad'),
        (r'janja', 'janja'), (r'nunes marques', 'nunesmarques'), (r'ricardo nunes|\bnunes\b', 'ricardonunes'), (r'obama', 'barackobama'), (r'gusttavo', 'gusttavolima'), (r'zeze', 'zezedicamargo'), (r'marinho', 'rogeriomarinho')]
# HASHTAGS FORTES (lista do usuario, 06/11/2026): noticias politica bolsonaro bolsonaropresidente brasil direita direitaconservadora noticiastiktok lula lulapresidente esquerda senado brasilia donaldtrump trump geopolitica
PADRAO = ['politica', 'direita', 'brasil', 'bolsonaropresidente', 'direitaconservadora', 'senado', 'geopolitica']
NEWS = ['noticias', 'noticiastiktok']
LEGENDAS = ['Vale a pena assistir ate o final', 'Isso precisa ser visto', 'Assista e tire suas conclusoes', 'Olha so o que aconteceu', 'Mais um capitulo dessa historia',
            'Quem acompanha ja sabe', 'Mais uma do dia de hoje', 'O assunto do momento', 'Poucos estao falando disso', 'Presta atencao nesse detalhe', 'A situacao esta assim',
            'Veja como tudo comecou', 'O dia foi movimentado', 'Acompanhe os bastidores', 'O que ninguem te contou', 'Mais um dia, mais uma novidade', 'Tudo isso em um unico dia', 'Foi isso que rolou hoje',
            # (Opus 14/11) +48 legendas genericas: 18 acabavam em 1 bloco e a legenda NAO pode repetir
            'Fica ate o fim', 'Isso mudou o jogo', 'Repara nesse ponto', 'Ninguem esperava por essa', 'Vale o seu minuto', 'Comenta o que voce achou',
            'Isso vai dar o que falar', 'Guarda esse video', 'Manda para quem precisa ver', 'O cenario mudou', 'Entenda em um minuto', 'Os bastidores dessa semana',
            'Tem mais coisa por tras', 'Pensa nisso', 'O recado foi dado', 'A conversa esquentou', 'Veja o outro lado', 'Isso ficou claro agora',
            'Ponto de virada', 'Fique de olho nisso', 'O tabuleiro mexeu', 'Uma semana daquelas', 'Resumo do que importa', 'Por que isso importa',
            'De onde veio isso', 'Ate onde isso vai', 'O que vem por ai', 'Leitura rapida do momento', 'Cada detalhe conta', 'Muita gente nao percebeu',
            'O assunto voltou', 'Agora ficou interessante', 'Esse tema nao sai da pauta', 'Ouve com atencao', 'Faz sentido para voce', 'E agora',
            'O peso dessa decisao', 'Quem ganha com isso', 'Isso diz muito', 'Olha o tamanho disso', 'Assunto serio', 'Para refletir hoje',
            'Esse e o ponto', 'Nao passa batido', 'Analise do dia', 'O que esta em jogo', 'Movimento importante', 'Tudo o que voce precisa saber']
_USADAS = []


def norm(s):
    return unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode()


def texto(nome):
    p = os.path.join(ROOT, 'textos', nome + '.txt')
    if os.path.exists(p):
        return open(p, encoding='utf-8').read()
    j = os.path.join(ROOT, 'extrair', '_audio', nome + '.json')
    if os.path.exists(j):
        return ' '.join(w['w'] for w in json.load(open(j, encoding='utf-8'))['words'])
    return ''


def preparar(nome):
    t = norm(texto(nome)); tags = []
    cont = sorted(((len(re.findall(r'\b(?:' + k + r')\w*', t)), h) for k, h in PERS), reverse=True)
    for c, h in cont:
        if c > 0 and h not in tags and len(tags) < 2:
            tags.append(h)
    i = sum(map(ord, nome)) % 2
    if len(tags) == 2:
        tags.append(NEWS[i])
    elif len(tags) == 1:
        tags += NEWS
    else:
        tags += NEWS + [PADRAO[0]]
    leg = next((x for x in LEGENDAS if x not in _USADAS), LEGENDAS[len(_USADAS) % len(LEGENDAS)]); _USADAS.append(leg); linha = ' '.join('#' + h for h in tags[:3])
    open(os.path.join(ROOT, 'textos', nome + '_postar.txt'), 'w', encoding='utf-8').write(leg + '\n' + linha + '\n')
    print(f'{nome}: {leg} | {linha}')


LEGENDAS = ['Mais um dia entre bastidores e novidades', 'O assunto da vez segue rendendo por aqui', 'Entre o discurso e a realidade de hoje', 'Nos bastidores a conversa continua animada', 'E assim caminha o enredo desta semana', 'Um capitulo a mais nessa longa historia', 'O tabuleiro segue em constante movimento', 'O cenario muda mais rapido que o esperado', 'A conversa de hoje promete render bastante', 'Tudo se movimenta devagar e ao mesmo tempo', 'Mais uma pagina dessa historia sem fim', 'O dia correu movimentado como de costume', 'Nada como um dia depois do outro', 'Entre uma noticia e outra o tempo passa', 'A rotina segue agitada nos bastidores', 'O enredo segue cheio de reviravoltas', 'Assim caminha a conversa deste momento', 'O momento pede calma e um bom cafe', 'A historia segue sendo escrita aos poucos', 'Um dia comum com assuntos nada comuns', 'O vento sopra para varios lados hoje', 'Mais um episodio dessa grande novela', 'As pecas seguem mudando de lugar', 'O ritmo do dia nao deu tregua', 'Entre pausas e movimentos a vida segue', 'Cada dia traz uma novidade diferente', 'O pano de fundo segue em transformacao', 'A semana prometeu e entregou movimento', 'O dia terminou como comecou agitado', 'Tudo ao mesmo tempo agora por aqui', 'O assunto continua dando o que falar', 'Mais um dia de conversa e bastidor', 'A vida segue e o enredo tambem', 'O palco segue cheio de personagens', 'Um dia de muitos assuntos e poucas pausas', 'O tempo corre e a historia acompanha', 'Entre cenas e bastidores o dia passou', 'O roteiro de hoje foi cheio de surpresas', 'A agenda do dia veio bem recheada', 'Mais um ato dessa peca de todos os dias']   # (usuario 18/11) legenda GENERICA, frases de efeito leves que nao dizem nada, SEM CTA, >= 5 palavras
for n in sys.argv[1:]:
    preparar(n)
