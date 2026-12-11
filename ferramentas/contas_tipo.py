r"""(Opus 14/11, usuario: "tem que inserir no script qual conta recebe longo e curto") QUAL CONTA RECEBE O QUE.
LISTA OFICIAL (ORDENS_DO_USUARIO.md, 06/11): 13 contas MONETIZADAS = so LONGOS (>= 61 s). TODAS as outras (pre-monetizadas: mario.dimas384, marco.costaesilva,
paulo.guedes182, luiz.arnaldo34, sergio.sacani82, leone.fagato, mario.borges723, Figueiredo Sabrina...) = so CURTINHOS.
Usado por lanca_bloco.py (RECUSA o plano que misturar). Erro que originou: 14/11 o Code mandou longos para mario.dimas384 (292)."""
import os, re, subprocess, unicodedata
def _n(s): return re.sub(r'[^a-z0-9]', '', ''.join(c for c in unicodedata.normalize('NFD', str(s).lower()) if unicodedata.category(c) != 'Mn'))
MONETIZADAS = ['Ronaldo Batista', 'cassio.braga37', 'George Matias', 'Francisco Limeira', 'flavio.bomtempo', 'Gustavo Malaco', 'Joao Marcelo',
               'Luiz Monteiro', 'snia.tramonta', 'Daniel Calabresa', 'Nando Nobre', 'Ricardo Machado Gomes', 'Fagner Zema']
_ALIAS = {'cassiobraga': 'cassiobraga37', 'limeirafrancisco': 'franciscolimeira'}   # nomes que aparecem escritos de outro jeito
_MON = {_n(x) for x in MONETIZADAS}
def monetizada(conta): k = _n(conta); return _ALIAS.get(k, k) in _MON
def duracao(arq):
    try: return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', arq], capture_output=True, text=True).stdout.strip() or 0)
    except Exception: return 0.0
def curtinho(arq): return 0 < duracao(arq) < 61
# (Opus 14/11, usuario: "limeira e video de geopolitica... registrar no script a distribuicao certa para cada conta e cada nicho")
# NICHO DAS CONTAS MONETIZADAS (docs\arquivo_antigo\ORIENTACOES_EXAUSTIVAS_06-11.md + usuario 14/11). Longo SO vai para conta do MESMO nicho. Curtinho nao respeita nicho (ordem 09/11).
NICHO = {'Francisco Limeira': 'geo', 'flavio.bomtempo': 'geo', 'George Matias': 'geo', 'Joao Marcelo': 'geo',
         'Ronaldo Batista': 'politica', 'Gustavo Malaco': 'politica', 'Nando Nobre': 'politica', 'Ricardo Machado Gomes': 'politica',
         'Luiz Monteiro': 'personalidade', 'snia.tramonta': 'personalidade', 'cassio.braga37': 'personalidade', 'Fagner Zema': 'personalidade', 'Daniel Calabresa': 'personalidade'}
_NIC = {_n(k): v for k, v in NICHO.items()}
GEO = {'trump', 'rubio', 'vance', 'putin', 'xi', 'macron', 'bukele', 'milei', 'delcy', 'netanyahu', 'pezeshkian', 'maduro', 'zelensky', 'obama', 'biden', 'kim', 'khamenei', 'erdogan', 'modi'}   # personagem estrangeiro = video de GEOPOLITICA
def nicho_conta(conta): k = _n(conta); return _NIC.get(_ALIAS.get(k, k))
def pessoa_video(arq):
    m = re.search(r'real\d+', os.path.basename(arq)); nome = m.group(0) if m else ''
    try:
        import json; return json.loads(open(f'extrair/_trabalho/{nome}_log.txt', encoding='utf-8').readline()).get('pessoa', '')
    except Exception: return ''
def nicho_video(arq): p = pessoa_video(arq); return ('geo' if p in GEO else 'brasil') if p else None   # brasil = politica OU personalidade-politica
def confere(conta, arq):
    """-> None se ok, ou texto do erro"""
    c = curtinho(arq)
    if monetizada(conta) and c: return f'{conta} e MONETIZADA (so LONGO >= 61 s) e recebeu curtinho {os.path.basename(arq)}'
    if not monetizada(conta) and not c: return f'{conta} e PRE-MONETIZADA (so CURTINHO) e recebeu longo {os.path.basename(arq)}'
    if not c and os.path.basename(arq) in os.environ.get('NICHO_LIBERA', '').split(','): return None   # (16/11) usuario MANDOU no chat este video p/ esta conta (ordem expressa)
    if not c:
        nc, nv = nicho_conta(conta), nicho_video(arq)
        if nc is None: return f'{conta} SEM NICHO cadastrado em contas_tipo.NICHO'
        if nv is None: return f'nicho do video {os.path.basename(arq)} desconhecido (sem log do montador)'
        if nc == 'geo' and nv != 'geo': return None   # (usuario 19/11) canal de GEOPOLITICA PODE postar politica BR; o problema e politica postar fofoca/futebol (derruba RPM). Geo esta em fase de transicao p/ avatar/documentario/mapas.
        if (nc == 'geo') != (nv == 'geo'): return f'NICHO ERRADO: {conta} e {nc.upper()} e o video {os.path.basename(arq)} ({pessoa_video(arq)}) e {"GEOPOLITICA" if nv == "geo" else "politica BR"}'
    return None
