r"""NICHO DO VIDEO/AUDIO -> QUAIS CONTAS (usuario 17/11). O MoreLogin tem 3 NICHOS: POLITICA (ex.: Ronaldo Batista), GEOPOLITICA (George Matias, Francisco Limeira, Narudo Pereira/celular fisico) e PERSONALIDADE
(Fagner Zema: um famoso/cantor/personalidade envolvido em situacao politica). Quem sinaliza: o ESTICA no ingresso do audio (bloco_prep.py grava 'nicho' no plano), a CONTENCAO confere na revisao (contencao.py flag NICHO) e o GERENTE direciona para a conta.
uso (venv-whisper):
  python ferramentas\nicho.py realN [realM ...]      classifica pelo texto (extrair\_audio\realN.json): nicho, pontuacoes e contas candidatas (monetizadas do nicho)
  importavel: nicho.classifica(nome) -> (nicho, {geo, politica, personalidade}) ; nicho.contas(nicho) -> [contas]
So SINALIZA/sugere (nao trava): o usuario decide; a trava dura de nicho continua em contas_tipo.py (geo x brasil) e NICHO_LIBERA."""
import os, sys, re, json, unicodedata
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
def _n(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
GEO = r'trump|putin|xi jinping|rubio|vance|macron|bukele|milei|delcy|maduro|venezuela|netanyahu|israel|ira\b|ir[a]o|gaza|hamas|ucrania|russia|china|taiwan|eua\b|estados unidos|casa branca|otan|zelensky|obama|biden|khamenei|erdogan|modi|coreia|cuba|argentina|onu\b|cupula|europa|alemanha|franca|inglaterra|japao|india|mexico|canada|panama|groenlandia'
PERS = r'cantor|cantora|sertanej|famos[oa]|artista|ator\b|atriz|influenc|youtuber|humorista|apresentador|jogador|neymar|ratinho|gusttavo|zeze|jorge e mateus|jorge & mateus|ana castela|madonna|anitta|virginia|marcal|malafaia|pastor|show\b|musica|clipe|novela|bbb|celebridade|podcast'
POL = r'lula|bolsonaro|flavio|tarcisio|moraes|stf|senado|camara|congresso|moro|nikolas|motta|alcolumbre|davi|pt\b|pl\b|presidente|governador|ministro|deputad|senador|eleic|planalto|lindbergh|janja|dino|gilmar|mendonca|fux|zanin|barroso|valdemar|ciro|dilma|haddad|ibaneis|cleitinho|michele|eduardo|carlos bolsonaro'
NICHOS = {'geo': 'GEOPOLITICA', 'politica': 'POLITICA', 'personalidade': 'PERSONALIDADE'}
def texto(nome):
    f = f'extrair/_audio/{nome}.json'
    try: return _n(' '.join(w.get('w', '') for w in json.load(open(f, encoding='utf-8')).get('words', [])))
    except Exception: return ''
def classifica(nome):
    t = texto(nome)
    sc = {'geo': len(re.findall(GEO, t)), 'politica': len(re.findall(POL, t)), 'personalidade': len(re.findall(PERS, t)) * 2}   # personalidade pesa 2: so aparece quando o famoso e o centro
    # personagem estrangeiro como protagonista vence politica BR; personalidade so vence se superar os dois
    n = max(sc, key=lambda k: (sc[k], k == 'politica'))
    if sum(sc.values()) == 0: n = 'politica'
    return n, sc
def contas(nicho):
    """contas MONETIZADAS do nicho. Politica BR tambem aceita as de 'personalidade politica' (ex.: 331 Mendonca->Daniel, 332 Nikolas->Cassio, 327 Flavio->Fagner): vem como alternativas."""
    import contas_tipo
    por = lambda k: [c for c, v in contas_tipo.NICHO.items() if v == k]
    if nicho == 'geo': return por('geo') + ['Narudo Pereira (celular fisico)']
    if nicho == 'politica': return por('politica') + ['alternativas (personalidade politica): ' + ', '.join(por('personalidade'))]
    return por('personalidade')
if __name__ == '__main__':
    for nome in sys.argv[1:] or []:
        n, sc = classifica(nome)
        print(f'{nome}: {NICHOS[n]} {sc} -> contas: ' + ', '.join(contas(n)))
    if len(sys.argv) < 2: print(__doc__)
