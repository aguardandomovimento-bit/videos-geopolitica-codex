import csv, re, os
# perfil -> (lado do corte, fração da altura). O recorte é um zoom com corte: remove a faixa e amplia para 9:16.
CORTES = {
    'abraaochavesdearaujo': ('top', 0.10),            # selo TikTok Lite + @ no topo-esquerda
    'assembleianosdevaloroficial': ('bottom', 0.11),  # logo redondo + @ embaixo
    'cspan': ('top', 0.08),                           # logo C-SPAN topo-direita
    'forumbrasileuropa': ('top', 0.11),               # logo FIBE topo-direita
    'slpng_giants_pt': ('top', 0.07),                 # ícone de punho topo-direita
    'supremotribunalfederal': ('top', 0.12),          # logo "37 anos" topo-esquerda
    'portavozdolulabr': ('top', 0.10),                # logo PORTA VOZ topo-direita
    'webterra_': ('bottom', 0.12),                    # logo "wt" embaixo-direita
    'whatify.studio': ('bottom', 0.13),               # marca d'água WHATIFY embaixo
}
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_perfil = {}
for r in list(csv.reader(open(os.path.join(_ROOT, 'clipes_originais', 'nomes_originais.csv'), encoding='utf-8')))[1:]:
    m = re.match(r'(.*?)_(\d{8})_', r[1])
    _perfil[r[0].replace('.mp4', '')] = m.group(1) if m else r[1].split('_')[0]


def perfil_de(clipe):
    return _perfil.get(clipe.replace('.mp4', ''), '')


def filtro_corte(clipe):
    """Filtro ffmpeg de zoom com corte para o clipe (string vazia se o perfil não tem corte)."""
    c = CORTES.get(perfil_de(clipe))
    if not c:
        return ''
    lado, f = c
    y = f'ih*{f}' if lado == 'top' else '0'
    return f'crop=iw*{1 - f}:ih*{1 - f}:(iw-ow)/2:{y},'

# Perfis com tarja política / legenda grande queimada: zoom do recorte maior (até 1,5x) para empurrar a tarja para fora do quadro
ZOOM_FORTE = {p: (1.4, 1.5) for p in [
    'direitoefato', 'filipedobrasil', 'radioetvjustica', 'instituto_iter', 'infomoney', 'forumbrasileuropa',
    'metropoles', 'renata.jbarreto', 'sbtnews', 'direitadodia', 'discurso_eficaz']}


def zoom_range(clipe):
    """(zmin, zmax) do recorte no rosto: 1,15 a 1,3x normal; 1,4 a 1,5x para perfis com tarja grande."""
    return ZOOM_FORTE.get(perfil_de(clipe), (1.15, 1.3))
