"""Baixa b-roll do Pixabay por categoria, priorizando verticais e filtrando por tags (sem relação com o tema = descartado).
uso: python ferramentas/baixar_broll.py [categoria ...]   (padrão: bandeiras mapas cidades)
Salva em broll/<categoria>/<categoria>_<id>.mp4 e registra em broll/broll.csv. Respeita broll/descartados.txt."""
import time, os, sys, json, csv, urllib.request, urllib.parse

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
key = [l.split('=', 1)[1].strip() for l in open('.env') if l.startswith('PIXABAY_API_KEY')][0]
UA = {'User-Agent': 'videos-geopolitica/1.0 (uso pessoal; Pixabay API)'}

CATS = {
    'mansao': dict(
        alvo=12, por_busca=3,
        buscas=['luxury mansion', 'mansion exterior', 'luxury villa pool', 'luxury house aerial', 'miami mansion', 'luxury home'],
        deve=['mansion', 'villa', 'house', 'luxury', 'home', 'pool', 'estate', 'real'],
        ruim=['cartoon', 'toy', 'model', 'construction', 'interior design sketch', 'sport', 'football']),
    'bandeiras': dict(
        alvo=35, por_busca=4,
        buscas=['brazil flag', 'brazilian flag waving', 'usa flag waving', 'american flag', 'russia flag', 'china flag', 'ukraine flag',
                'european union flag', 'israel flag', 'iran flag', 'palestine flag', 'argentina flag', 'venezuela flag', 'cuba flag',
                'india flag', 'united kingdom flag', 'germany flag', 'france flag', 'turkey flag', 'north korea flag', 'flag waving'],
        deve=['flag', 'flags', 'bandeira'], ruim=['football', 'soccer', 'ball', 'sport', 'space', 'galaxy', 'balloon', 'cake', 'toy']),
    'mapas': dict(
        alvo=75, por_busca=6,
        buscas=['world map', 'world map animation', 'globe map', 'rotating globe', 'earth globe', 'map zoom', 'animated map', 'political map',
                'geography map', 'map countries', 'world map travel', 'map pin location', 'satellite map', 'globe spinning', 'earth rotation',
                'europe map', 'asia map', 'africa map', 'middle east map', 'global network map', 'world map dots', 'map route', 'continents map',
                'earth zoom in', 'google earth zoom'],
        deve=['map', 'maps', 'globe', 'world', 'geography', 'atlas', 'earth', 'countries', 'cartography', 'continents'],
        ruim=['old', 'antique', 'vintage', 'medieval', 'treasure', 'pirate', 'parchment', 'nuts', 'cashew', 'butterfly', 'flower', 'nature',
              'sky', 'clouds', 'galaxy', 'stars', 'universe', 'football', 'soccer', 'sport', 'cartoon', 'icon', 'wifi', 'greenscreen', 'green']),
    'cidades': dict(
        alvo=100, por_busca=6,
        buscas=['aerial city', 'city skyline aerial', 'drone city', 'aerial view city night', 'skyline', 'new york aerial', 'washington dc aerial',
                'brasilia', 'sao paulo aerial', 'rio de janeiro aerial', 'moscow aerial', 'beijing aerial', 'london aerial', 'tel aviv aerial',
                'cityscape drone', 'sao paulo skyline', 'rio de janeiro skyline', 'brazil city aerial', 'city traffic aerial', 'downtown drone',
                'metropolis aerial', 'urban skyline sunset', 'paris aerial', 'tokyo aerial', 'dubai aerial', 'shanghai skyline', 'berlin aerial',
                'kyiv city', 'city night lights aerial', 'financial district aerial'],
        deve=['city', 'aerial', 'skyline', 'drone', 'urban', 'cityscape', 'downtown', 'skyscrapers', 'buildings', 'metropolis'],
        ruim=['forest', 'mountain', 'beach', 'nature', 'sea', 'ocean', 'field', 'farm', 'space', 'galaxy', 'football', 'sport', 'park', 'lake']),
    'multidao': dict(
        alvo=25, por_busca=5,
        buscas=['crowd', 'protest crowd', 'people crowd street', 'demonstration', 'rally crowd', 'crowd aerial', 'people walking crowd', 'political rally'],
        deve=['crowd', 'protest', 'demonstration', 'rally', 'people', 'audience', 'protesters'],
        ruim=['football', 'soccer', 'sport', 'stadium', 'concert', 'festival', 'dance', 'party', 'wedding', 'beach', 'shopping', 'market', 'cartoon']),
    'congresso': dict(
        alvo=12, por_busca=4,
        buscas=['congress building', 'parliament building', 'capitol building', 'government building', 'senate', 'parliament aerial', 'legislature'],
        deve=['parliament', 'congress', 'capitol', 'government', 'senate', 'legislature'],
        ruim=['space', 'galaxy', 'cartoon', 'icon']),
    'tribunal': dict(
        alvo=12, por_busca=4,
        buscas=['supreme court building', 'courthouse', 'court building', 'justice', 'gavel judge', 'law court'],
        deve=['courthouse', 'supreme', 'gavel', 'justice', 'judge', 'lawyer', 'court'],
        ruim=['tennis', 'sport', 'padel', 'game', 'ball', 'basketball', 'football', 'badminton', 'volleyball', 'cartoon', 'icon']),
}


def get(u):
    for tent in range(4):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)
        except Exception:
            if tent == 3:
                raise
            time.sleep(2)


def descartados():
    f = 'broll/descartados.txt'
    if not os.path.exists(f):
        return set()
    return {os.path.basename(l.split('#')[0].strip()) for l in open(f, encoding='utf-8') if l.split('#')[0].strip()}


if __name__ == '__main__':
    cats = sys.argv[1:] or list(CATS)
    desc = descartados()
    rows = []
    for c in cats:
        cfg = CATS[c]
        os.makedirs(f'broll/{c}', exist_ok=True)
        achados = {}
        for q in cfg['buscas']:
            u = 'https://pixabay.com/api/videos/?' + urllib.parse.urlencode({'key': key, 'q': q, 'per_page': 50, 'safesearch': 'true'})
            try:
                hits = json.load(get(u))['hits']
            except Exception as e:
                print('falha na busca', q, e)
                continue
            time.sleep(0.7)
            n = 0
            for h in sorted(hits, key=lambda h: -(h['videos'].get('medium', {}).get('height', 0) > h['videos'].get('medium', {}).get('width', 0))):
                if n >= cfg['por_busca']:
                    break
                tags = h['tags'].lower()
                pal = {w for tg in tags.split(',') for w in tg.split()}
                if not any(m in pal for m in cfg['deve']) or any(b in pal for b in cfg['ruim']) or h['duration'] < 5 or h['id'] in achados:
                    continue
                v = h['videos']
                sel = v['medium'] if v.get('medium', {}).get('url') else v.get('small')
                if not sel or not sel['url']:
                    continue
                if f"{c}_{h['id']}.mp4" in desc:
                    continue
                achados[h['id']] = (sel['height'] > sel['width'], sel['width'] * sel['height'], h, sel)
                n += 1
        # verticais primeiro, depois maiores; para no alvo
        ordem = sorted(achados.values(), key=lambda a: (not a[0], -a[1]))[:cfg['alvo']]
        for vert, _, h, sel in ordem:
            fn = f"broll/{c}/{c}_{h['id']}.mp4"
            if not os.path.exists(fn):
                open(fn, 'wb').write(get(sel['url']).read())
                rows.append([fn, h['pageURL'], 'Pixabay License', h['tags'], 'vertical' if vert else 'horizontal'])
        print(c, len(ordem), 'baixados; verticais:', sum(1 for a in ordem if a[0]), '| candidatos filtrados:', len(achados), flush=True)
    novo = not os.path.exists('broll/broll.csv')
    with open('broll/broll.csv', 'a', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        if novo:
            w.writerow(['arquivo', 'pagina', 'licenca', 'tags', 'orientacao'])
        w.writerows(rows)
