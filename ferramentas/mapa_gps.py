r"""MAPA GPS (modelo M5 do MODELOS_REFERENCIA, usuario 15/11): mapa de SATELITE estilo GPS que PERCORRE os lugares conforme a fala.
Falou 'Penha' -> a camera voa ate a Penha, contorna o bairro em neon e poe a etiqueta; falou 'Praca Seca' -> voa pra la.
Uso: ferramentas\.venv-imagem\Scripts\python.exe ferramentas\mapa_gps.py <audio_ou_video> <nome> ["Cidade"]   (padrao: Rio de Janeiro)
Env: SO_PLANO=1 (so transcreve e detecta os lugares) | REFAZ_PLANO=1 (detecta de novo, mantendo 'fix') | DUR=65 (corta o audio em N s)
Plano em extrair\_trabalho\mapa_gps\<nome>_plano.json: {"fix": {"pena": "Penha"}, "eventos": [{"t": 3.2, "nome": "Penha"}, ...]}.
  O Code pode editar: tirar evento errado, acrescentar lugar fora da lista de bairros (favela, praca, rua: busca no OpenStreetMap pelo nome),
  "tipo": "ponto" (alfinete), "cor": [r,g,b], "rotulo": "TEXTO DA ETIQUETA" (ex.: nome da faccao), "busca": "texto exato p/ o OpenStreetMap".
Dados: dados_mapa\bairros_<cidade>.json (limites do OpenStreetMap, baixa 1x) e dados_mapa\tiles_esri (satelite Esri, cache em disco).
Sai: extrair\_trabalho\mapa_gps\<nome>.mp4 + folha_<nome>.jpg."""
import os, sys, json, re, math, io, subprocess, time, unicodedata, urllib.request, urllib.parse
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = r'C:\Users\namor\videos-geopolitica'
PASTA = os.path.join(R, 'extrair', '_trabalho', 'mapa_gps')
DADOS = os.path.join(R, 'dados_mapa')
TILES = os.path.join(DADOS, 'tiles_esri')
WHISPER = os.path.join(R, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
W, H, FPS = 1080, 1920, 30
ZMAX = 18
UA = {'User-Agent': 'videos-geopolitica-mapa/1.0 (uso local)'}
CORES = [(255, 214, 0), (0, 229, 255), (255, 82, 170), (118, 255, 3), (255, 145, 0), (190, 130, 255)]
NAVY = (8, 12, 22)
IMPACT, SEGOE = r'C:\Windows\Fonts\impact.ttf', r'C:\Windows\Fonts\segoeuib.ttf'
# nomes de bairro que tambem sao palavra comum: so entram se o Code puser no plano
STOP = {'centro', 'saude', 'colegio', 'tanque', 'lagoa', 'gloria', 'rocha', 'paciencia', 'encantado', 'piedade', 'freguesia',
        'cosmos', 'anil', 'ribeira', 'zumbi', 'caju', 'leme', 'pilares', 'abolicao', 'cacuia'}


def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')


def http(url, data=None, tent=3):
    for k in range(tent):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, data=data, headers=UA), timeout=200).read()
        except Exception as e:
            err = e; time.sleep(2 + 4 * k)
    raise err


def merc(lon, lat):
    return (lon + 180) / 360, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2


def merc_inv(x, y):
    return x * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y))))


# ---------------------------------------------------------------- limites (OpenStreetMap)
def juntar_aneis(ways):
    """Os limites do OSM vem em trechos soltos: junta ponta com ponta ate fechar cada anel."""
    segs = [list(map(tuple, w)) for w in ways if len(w) > 1]; out = []
    while segs:
        ring = segs.pop(0)
        while ring[0] != ring[-1]:
            for i, s in enumerate(segs):
                if s[0] == ring[-1]: ring += s[1:]; segs.pop(i); break
                if s[-1] == ring[-1]: ring += s[-2::-1]; segs.pop(i); break
                if s[-1] == ring[0]: ring = s[:-1] + ring; segs.pop(i); break
                if s[0] == ring[0]: ring = s[:0:-1] + ring; segs.pop(i); break
            else:
                break
        if len(ring) > 3: out.append(ring)
    return out


def lugar_de_aneis(nome, aneis, nivel):
    aneis = sorted(aneis, key=lambda a: -len(a))
    xs = [p[0] for a in aneis for p in a]; ys = [p[1] for a in aneis for p in a]
    a0 = aneis[0]
    return {'nome': nome, 'nivel': nivel, 'aneis': [[[round(x, 6), round(y, 6)] for x, y in a] for a in aneis],
            'bbox': [min(xs), min(ys), max(xs), max(ys)], 'centro': [sum(p[0] for p in a0) / len(a0), sum(p[1] for p in a0) / len(a0)]}


def gazetteer(cidade):
    """Todos os bairros (admin_level 10) e regioes (9) da cidade, com contorno. Baixa do Overpass 1 vez e guarda."""
    os.makedirs(DADOS, exist_ok=True)
    arq = os.path.join(DADOS, 'bairros_' + norm(cidade).replace(' ', '_') + '.json')
    if os.path.exists(arq): return json.load(open(arq, encoding='utf-8'))
    q = (f'[out:json][timeout:170];area["name"="{cidade}"]["admin_level"="8"]["boundary"="administrative"]->.a;'
         f'relation["boundary"="administrative"]["admin_level"~"^(9|10)$"](area.a);out geom;')
    for srv in ('https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'):
        try:
            d = json.loads(http(srv, urllib.parse.urlencode({'data': q}).encode())); break
        except Exception as e:
            print('overpass falhou', srv, e)
    else:
        sys.exit('sem limites: Overpass fora do ar')
    out, vistos = [], set()
    for rel in sorted(d['elements'], key=lambda r: -int(r['tags'].get('admin_level', 10))):   # bairro (10) ganha de regiao (9)
        nome = rel['tags'].get('name'); nv = int(rel['tags'].get('admin_level', 10))
        if not nome or norm(nome) in vistos: continue
        ways = [[(p['lon'], p['lat']) for p in m['geometry']] for m in rel.get('members', []) if m['type'] == 'way' and m.get('role') != 'inner' and 'geometry' in m]
        an = juntar_aneis(ways)
        if not an: continue
        vistos.add(norm(nome)); out.append(lugar_de_aneis(nome, an, nv))
    json.dump(out, open(arq, 'w', encoding='utf-8'), ensure_ascii=False)
    print('limites baixados:', len(out), '->', arq)
    return out


def buscar_osm(texto, cidade):
    """Lugar fora da lista (favela, praca, rua, predio): Nominatim. Devolve lugar com contorno, ou ponto."""
    cache_arq = os.path.join(DADOS, 'lugares_cache.json')
    cache = json.load(open(cache_arq, encoding='utf-8')) if os.path.exists(cache_arq) else {}
    k = norm(texto + '|' + cidade)
    if k not in cache:
        u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': f'{texto}, {cidade}, Brasil', 'format': 'json', 'polygon_geojson': 1, 'limit': 1})
        r = json.loads(http(u)); time.sleep(1.1)
        if not r: cache[k] = None
        else:
            g = r[0].get('geojson', {}); pol = None
            if g.get('type') == 'Polygon': pol = [g['coordinates'][0]]
            elif g.get('type') == 'MultiPolygon': pol = [p[0] for p in g['coordinates']]
            if pol: cache[k] = lugar_de_aneis(texto, pol, 11)
            else: cache[k] = {'nome': texto, 'nivel': 12, 'ponto': [float(r[0]['lon']), float(r[0]['lat'])]}
        json.dump(cache, open(cache_arq, 'w', encoding='utf-8'), ensure_ascii=False)
    return cache[k]


# ---------------------------------------------------------------- fala -> lugares
def transcrever(src):
    stem = os.path.splitext(os.path.basename(src))[0]
    js = os.path.join(R, 'extrair', '_audio', stem + '.json')
    if not os.path.exists(js):
        subprocess.run([WHISPER, os.path.join(R, 'ferramentas', 'transcrever.py'), src], check=True, cwd=R)
    d = json.load(open(js, encoding='utf-8'))
    return d['words'], d.get('q', {}).get('duracao') or d['words'][-1]['e']


def aplicar_fix(words, fix):
    fix = {norm(k): v for k, v in (fix or {}).items()}
    for w in words:
        m = re.match(r'^(\W*)(\w+)(\W*)$', w['w'].strip())
        if m and norm(m.group(2)) in fix: w['w'] = m.group(1) + fix[norm(m.group(2))] + m.group(3)


def detectar(words, gaz):
    """Acha nomes de bairro na fala. Nome maior ganha ('Vila da Penha' antes de 'Penha')."""
    toks = [norm(re.sub(r'[^\w]', '', w['w'])) for w in words]
    usados = [False] * len(toks); ev = []
    for g in sorted(gaz, key=lambda g: (-len(g['nome'].split()), g['nivel'] == 9)):
        alvo = [norm(x) for x in re.findall(r'\w+', g['nome'])]; n = len(alvo)
        if not alvo: continue
        for i in range(len(toks) - n + 1):
            if toks[i:i + n] == alvo and not any(usados[i:i + n]):
                if n == 1 and (alvo[0] in STOP or not words[i]['w'].strip()[:1].isupper()): continue
                for k in range(i, i + n): usados[k] = True
                ev.append({'t': round(words[i]['s'], 2), 'nome': g['nome'], 'i': i, 'n': n})
    return sorted(ev, key=lambda e: e['t'])


UNID = {'graus', 'mil', 'milhoes', 'milhao', 'bilhoes', 'bilhao', 'casas', 'moradores', 'pessoas', 'anos', 'metros', 'quilometros',
        'km', 'reais', 'habitantes', 'meninos', 'votos', 'mortos', 'presos', 'policiais', 'favelas', 'comunidades', 'bairros'}


def destaques(words):
    """Numeros da fala que viram manchete no alto (ano sozinho ou numero + unidade): '43,1 GRAUS', '1893', '209 MIL MORADORES'."""
    out, i = [], 0
    while i < len(words):
        t = words[i]['w'].strip(); m = re.match(r'^(\d+(?:[.,]\d+)?)([.,;:!?]?)$', t)
        if not m: i += 1; continue
        num, fim = m.group(1), bool(m.group(2)); j = i + 1
        if j < len(words) and re.match(r'^,\d+[.,;:!?]?$', words[j]['w'].strip()):      # whisper escreve "43 ,1"
            num += ',' + re.sub(r'\D', '', words[j]['w']); fim = words[j]['w'].strip()[-1] in '.;:!?'; j += 1
        partes = [num]
        while not fim and j < len(words) and len(partes) < 3:
            cru = re.sub(r'[^\w%]', '', words[j]['w'])
            if norm(cru) not in UNID: break
            partes.append(cru.upper()); fim = words[j]['w'].strip()[-1:] in '.,;:!?'; j += 1
        ano = len(partes) == 1 and re.fullmatch(r'\d{4}', num) and 1500 <= int(num) <= 2100
        if ano or len(partes) > 1: out.append((words[i]['s'], ' '.join(partes)))
        i = j
    return out


# ---------------------------------------------------------------- satelite (tiles Esri com cache)
_mem = OrderedDict()


def tile_arq(z, x, y): return os.path.join(TILES, str(z), str(x), f'{y}.jpg')


def baixar_tile(k):
    z, x, y = k; a = tile_arq(z, x, y)
    if os.path.exists(a): return
    os.makedirs(os.path.dirname(a), exist_ok=True)
    try:
        b = http(f'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}')
        open(a, 'wb').write(b)
    except Exception as e:
        print('tile falhou', k, e)


def tile(z, x, y):
    k = (z, x, y)
    if k in _mem: _mem.move_to_end(k); return _mem[k]
    try: im = Image.open(tile_arq(z, x, y)).convert('RGB')
    except Exception: im = Image.new('RGB', (256, 256), (20, 30, 40))
    _mem[k] = im
    if len(_mem) > 700: _mem.popitem(last=False)
    return im


def janela(cam):
    cx, cy, w = cam
    Z = math.log2(W / (256 * w)); zi = max(3, min(ZMAX, int(math.floor(Z + 0.5))))
    n = 256 * 2 ** zi; s = W / (w * n); vw, vh = W / s, H / s
    x0, y0 = cx * n - vw / 2, cy * n - vh / 2
    return zi, x0, y0, vw, vh, int(x0 // 256), int(y0 // 256), int((x0 + vw) // 256), int((y0 + vh) // 256)


_mos = {'k': None, 'im': None}


def base(cam):
    zi, x0, y0, vw, vh, tx0, ty0, tx1, ty1 = janela(cam)
    k = (zi, tx0, ty0, tx1, ty1)
    if _mos['k'] != k:
        m = Image.new('RGB', ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
        nt = 2 ** zi
        for tx in range(tx0, tx1 + 1):
            for ty in range(ty0, ty1 + 1):
                if 0 <= ty < nt: m.paste(tile(zi, tx % nt, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
        _mos['k'], _mos['im'] = k, m
    bx, by = x0 - tx0 * 256, y0 - ty0 * 256
    return _mos['im'].resize((W, H), Image.BILINEAR, box=(bx, by, bx + vw, by + vh))


# ---------------------------------------------------------------- camera (voo suave de van Wijk: afasta, cruza, mergulha)
def voo(c0, c1, t, rho=1.25):
    t = t * t * (3 - 2 * t)
    ux0, uy0, w0 = c0; ux1, uy1, w1 = c1
    dx, dy = ux1 - ux0, uy1 - uy0; d2 = dx * dx + dy * dy; d1 = math.sqrt(d2); r2 = rho * rho; r4 = r2 * r2
    if d1 < 1e-12:
        return ux0, uy0, w0 * math.exp(t * math.log(w1 / w0))
    b0 = (w1 * w1 - w0 * w0 + r4 * d2) / (2 * w0 * r2 * d1); b1 = (w1 * w1 - w0 * w0 - r4 * d2) / (2 * w1 * r2 * d1)
    r0 = math.log(math.sqrt(b0 * b0 + 1) - b0); r1 = math.log(math.sqrt(b1 * b1 + 1) - b1)
    s = t * (r1 - r0) / rho; ch = math.cosh(r0)
    u = w0 / (r2 * d1) * (ch * math.tanh(rho * s + r0) - math.sinh(r0))
    return ux0 + u * dx, uy0 + u * dy, w0 * ch / math.cosh(rho * s + r0)


def enquadrar(bbox_m, pontos=False):
    """camera (cx, cy, w) que enquadra um bbox em mercator; o lugar fica um pouco acima do meio (legenda embaixo)."""
    x0, y0, x1, y1 = bbox_m
    w = max((x1 - x0) / 0.60, (y1 - y0) / 0.44 * W / H, W / (256 * 2 ** (17.3 if pontos else 16.6)))
    w = min(w, W / (256 * 2 ** 9.5))
    return (x0 + x1) / 2, (y0 + y1) / 2 + (70 / H) * (w * H / W), w


def montar_camera(grupos, geral):
    voos = []

    def deriva(c, dt):
        """parado num lugar a camera nunca congela: aproxima 10%, respira e passeia devagar em volta do centro"""
        dt = max(dt, 0); r = min(1, dt / 3)
        w = c[2] * (1 - 0.10 * (1 - math.exp(-dt / 6))) * (1 + 0.035 * r * math.sin(2 * math.pi * dt / 11))
        return (c[0] + 0.05 * c[2] * r * math.sin(2 * math.pi * dt / 17),
                c[1] + 0.04 * c[2] * H / W * r * math.sin(2 * math.pi * dt / 23 + 1), w)

    def estado(t):
        if not voos or t < voos[0]['s']: return deriva(geral, t)
        for v in reversed(voos):
            if t >= v['e']: return deriva(v['para'], t - v['e'])
            if t >= v['s']: return voo(v['de'], v['para'], (t - v['s']) / (v['e'] - v['s']))
        return geral

    fim = -9.0
    for g in grupos:
        alvo = g['cam']; ant = voos[-1]['para'] if voos else geral
        dist = math.hypot(alvo[0] - ant[0], alvo[1] - ant[1]) / max(alvo[2], ant[2])
        if voos and dist < 0.10 and 0.8 < alvo[2] / ant[2] < 1.25: continue      # ja esta la: so pulsa
        d = min(2.6, max(1.1, 1.1 + 0.5 * math.log2(1 + dist)))
        a = g['t'] + 0.15; s = max(a - d, fim + 0.35, 0.0); e = max(a, s + 1.0)
        voos.append({'s': s, 'e': e, 'de': estado(s), 'para': alvo}); fim = e
    return estado, voos


# ---------------------------------------------------------------- texto
def fonte(arq, tam): return ImageFont.truetype(arq, tam)


def texto_img(txt, arq, tam, cor, contorno, larg_max=None):
    while True:
        f = fonte(arq, tam); l = ImageDraw.Draw(Image.new('L', (1, 1))).textlength(txt, font=f)
        if not larg_max or l <= larg_max or tam < 40: break
        tam -= 6
    im = Image.new('RGBA', (int(l) + 2 * contorno + 12, int(tam * 1.25) + 2 * contorno), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((contorno + 6, contorno), txt, font=f, fill=cor, stroke_width=contorno, stroke_fill=(0, 0, 0))
    return im


def etiqueta_img(txt, cor):
    f = fonte(SEGOE, 40); l = ImageDraw.Draw(Image.new('L', (1, 1))).textlength(txt, font=f)
    im = Image.new('RGBA', (int(l) + 44, 66), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 65), 10, fill=cor + (255,), outline=(0, 0, 0, 255), width=3)
    d.text((22, 33), txt, font=f, fill=(0, 0, 0), anchor='lm')
    return im


def legenda_img(pal):
    """pal = [(texto, cor)] -> linhas de ate 16 letras, Impact branco com contorno; nome de lugar na cor do lugar."""
    f = fonte(IMPACT, 92); dr = ImageDraw.Draw(Image.new('L', (1, 1))); esp = dr.textlength(' ', font=f)
    linhas, cur = [], []
    for t, c in pal:
        if cur and len(' '.join(x[0] for x in cur)) + 1 + len(t) > 16: linhas.append(cur); cur = []
        cur.append((t, c))
    if cur: linhas.append(cur)
    larg = [sum(dr.textlength(t, font=f) for t, _ in l) + esp * (len(l) - 1) for l in linhas]
    im = Image.new('RGBA', (int(max(larg)) + 40, 100 * len(linhas) + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for n, l in enumerate(linhas):
        x = (im.width - larg[n]) / 2
        for t, c in l:
            d.text((x, 10 + n * 100), t, font=f, fill=c, stroke_width=9, stroke_fill=(0, 0, 0)); x += dr.textlength(t, font=f) + esp
    return im


def colar(fr, im, cx, cy, esc=1.0):
    if abs(esc - 1) > 0.01: im = im.resize((max(1, int(im.width * esc)), max(1, int(im.height * esc))), Image.BICUBIC)
    fr.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def pop(dt, dur=0.3):
    if dt < 0: return 0.0
    p = min(1, dt / dur)
    return 0.6 + 0.4 * p + 0.14 * math.sin(p * math.pi)



# ---------------------------------------------------------------- ESTILO r67 (usuario 16/11: 'olha como e superior ao nosso, anos luz'; ref extrair\_trabalho\refs16\r67\r67.mp4)
# tela LIMPA (sem HUD/minimapa), TITULO CINETICO (letra a letra, inclinado, palavra final em serifa italica colorida), legenda pequena elegante,
# e GRAFICOS no plano ("graficos": [...]) sincronizados com a fala:
#   {"t":36,"fx":"contador","de":1949,"para":1952,"sub":"a obra do aterro"}   digitos rolando em caixas
#   {"t":60,"fx":"rosca","pct":0.7,"valor":"6 mi","sub":"de m2"}              grafico de rosca enchendo
#   {"t":64,"fx":"rotulos","itens":["FACULDADES","HOSPITAIS","LABORATORIOS"]}  etiquetas surgindo uma a uma
#   {"t":17,"fx":"sepia","ate":30}                                               tom de PASSADO (foto antiga)
#   {"t":85,"fx":"antes_hoje","ate":89}                                          cortina ANTES x HOJE varrendo a tela
#   {"t":23,"fx":"marcadores","n":8,"texto":"8 ILHAS"}                           bolinhas numeradas surgindo + numero grande
#   {"t":0,"fx":"titulo","texto":"VOCE SABIA QUE EXISTE UMA","italico":"ILHA ARTIFICIAL?"}   titulo cinetico livre
#   GPS_ESTILO=antigo volta ao visual de 15/11.
GEO_I = r'C:\Windows\Fonts\georgiai.ttf' if os.path.exists(r'C:\Windows\Fonts\georgiai.ttf') else SEGOE
EST = os.environ.get('GPS_ESTILO', 'r67')
def _ease(a): a = min(max(a, 0), 1); return 1 - (1 - a) ** 3
def titulo_cinetico(fr, txt, ital, cor, dt, y=300):
    if dt < 0: return
    fa, fb = fonte(SEGOE, 76), fonte(GEO_I, 92); k = int(dt / 0.04)
    a_, b_ = txt[:k], (ital or '')[:max(0, k - len(txt))]
    lay = Image.new('RGBA', (W, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((64, 54), a_, font=fa, fill=(0, 0, 0, 150)); d.text((60, 50), a_, font=fa, fill=(255, 255, 255, 255))
    if b_:
        d.text((64, 154), b_, font=fb, fill=(0, 0, 0, 150)); d.text((60, 150), b_, font=fb, fill=tuple(cor) + (255,))
    lay = lay.rotate(4, resample=Image.BICUBIC, center=(60, 120)); fr.paste(lay, (0, y - 120), lay)
def legenda_r67(pal):
    fa, fb = fonte(SEGOE, 50), fonte(GEO_I, 54); dr = ImageDraw.Draw(Image.new('L', (1, 1)))
    ws = [(t.capitalize() if c != (255, 255, 255) else t.lower(), c, fb if c != (255, 255, 255) else fa) for t, c in pal]
    larg = sum(dr.textlength(t + ' ', font=f) for t, _, f in ws); im = Image.new('RGBA', (int(larg) + 30, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 12
    for t, c, f in ws:
        d.text((x + 3, 23), t, font=f, fill=(0, 0, 0, 170)); d.text((x, 20), t, font=f, fill=tuple(c) + (255,)); x += dr.textlength(t + ' ', font=f)
    return im
def _sepia(fr, k=1.0):
    a = np.asarray(fr).astype(np.float32); M = np.array([[0.393, 0.769, 0.189], [0.349, 0.686, 0.168], [0.272, 0.534, 0.131]])
    s = np.clip(a @ M.T * 0.92, 0, 255); return Image.fromarray((a * (1 - k) + s * k).astype(np.uint8))
def graficos(fr, G, t):
    d = ImageDraw.Draw(fr, 'RGBA')
    for i, g in enumerate(G):
        fim = g.get('ate') or (G[i + 1]['t'] if i + 1 < len(G) else g['t'] + 4); dt = t - g['t']
        if not (g['t'] <= t < fim): continue
        fx = g['fx']
        if fx == 'sepia': fr.paste(_sepia(fr, min(1, dt / 0.4))); d = ImageDraw.Draw(fr, 'RGBA')
        elif fx == 'antes_hoje':
            L = fim - g['t']; x = int(W * (0.9 - 0.8 * _ease(dt / max(L * 0.8, 0.1)))); sp = _sepia(fr); fr.paste(sp.crop((0, 0, max(1, x), H)), (0, 0)); d = ImageDraw.Draw(fr, 'RGBA')
            d.line((x, 0, x, H), fill=(255, 255, 255, 255), width=5); d.ellipse((x - 22, 1100, x + 22, 1144), fill=(255, 255, 255, 255))
            ft = fonte(SEGOE, 34)
            for tx, xx, c in (('ANTES', max(10, x - 150), (40, 170, 230)), ('HOJE', min(W - 130, max(x + 30, 140)), (240, 190, 40))):
                d.rounded_rectangle((xx, 1300, xx + 120, 1350), 8, fill=c + (255,)); d.text((xx + 60, 1325), tx, font=ft, fill=(0, 0, 0), anchor='mm')
        elif fx == 'contador':
            de, ate = int(g['de']), int(g['para']); v = str(int(de + (ate - de) * _ease(dt / 1.6))); f = fonte(SEGOE, 110); x0 = W // 2 - len(v) * 50
            for j, ch in enumerate(v):
                d.rounded_rectangle((x0 + j * 100, 250, x0 + j * 100 + 90, 390), 12, fill=(10, 14, 24, 235)); d.text((x0 + j * 100 + 45, 320), ch, font=f, fill=(255, 255, 255) if j < len(v) - 1 else (240, 190, 40), anchor='mm')
            if g.get('sub'): d.text((W // 2, 430), g['sub'], font=fonte(GEO_I, 46), fill=(255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0))
        elif fx == 'rosca':
            cx, cy, r = W // 2, 400, 130; p = float(g.get('pct', 0.7)) * _ease(dt / 1.2)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(10, 14, 24, 220)); d.arc((cx - r, cy - r, cx + r, cy + r), -90, 270, fill=(240, 190, 40, 255), width=30)
            d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * p, fill=(40, 190, 240, 255), width=30)
            d.text((cx, cy - 8), g.get('valor', ''), font=fonte(SEGOE, 64), fill=(255, 255, 255), anchor='mm'); d.text((cx, cy + 46), g.get('sub', ''), font=fonte(SEGOE, 30), fill=(220, 220, 220), anchor='mm')
        elif fx == 'rotulos':
            f = fonte(SEGOE, 40)
            for j, it in enumerate(g['itens']):
                a = dt - j * 0.6
                if a < 0: continue
                e = pop(a); w_ = d.textlength(it.upper(), font=f) + 80; x, y = 110, 560 + j * 110
                d.rounded_rectangle((x, y, x + w_ * e, y + 76 * e), 14, fill=(12, 16, 30, 235), outline=(200, 160, 255, 255), width=3)
                if e > 0.9: d.rectangle((x + 16, y + 22, x + 48, y + 54), fill=(200, 160, 255, 255)); d.text((x + 62, y + 38), it.upper(), font=f, fill=(255, 255, 255), anchor='lm')
        elif fx == 'marcadores':
            n = int(g.get('n', 5)); f = fonte(SEGOE, 34)
            for j in range(n):
                a = dt - j * 0.18
                if a < 0: continue
                ang = math.pi * (0.2 + 1.6 * j / max(n - 1, 1)); x, y = W / 2 + 300 * math.cos(ang), 900 + 340 * math.sin(ang); r = 30 * pop(a)
                d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=3); d.text((x, y), str(j + 1), font=f, fill=(0, 0, 0), anchor='mm')
            if g.get('texto'): colar(fr, texto_img(g['texto'], SEGOE, 100, (255, 255, 255), 6), W / 2, 330, pop(dt))
        elif fx == 'titulo': titulo_cinetico(fr, g['texto'], g.get('italico'), tuple(g.get('cor', (90, 230, 210))), dt)

# ---------------------------------------------------------------- principal
def main():
    src, nome = sys.argv[1], sys.argv[2]; cidade = sys.argv[3] if len(sys.argv) > 3 else 'Rio de Janeiro'
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    os.makedirs(PASTA, exist_ok=True)
    gaz = gazetteer(cidade); por_nome = {norm(g['nome']): g for g in gaz}
    words, dur = transcrever(src)
    dur = min(dur, float(os.environ.get('DUR', 1e9)))
    words = [w for w in words if w['s'] < dur]
    arq_plano = os.environ.get('PLANO') or os.path.join(PASTA, f'{nome}_plano.json')
    antigo = json.load(open(arq_plano, encoding='utf-8-sig')) if os.path.exists(arq_plano) else None
    if antigo and os.environ.get('REFAZ_PLANO') != '1':
        plano = antigo; aplicar_fix(words, plano.get('fix'))
    else:
        fix = (antigo or {}).get('fix', {}); aplicar_fix(words, fix)
        plano = {'cidade': cidade, 'fix': fix, 'eventos': [{'t': e['t'], 'nome': e['nome']} for e in detectar(words, gaz)]}
        json.dump(plano, open(arq_plano, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    plano['eventos'] = [e for e in plano['eventos'] if e['t'] < dur]
    parte = os.environ.get('PARTE'); K = int(os.environ.get('PROC', '5'))     # render em K processos (1 so = ~5 quadros/s)
    if parte is None:
        print('TEXTO:', ' '.join(w['w'].strip() for w in words))
        print('LUGARES:', ' | '.join(f"{e['t']:.1f}s {e['nome']}" for e in plano['eventos']))
    if os.environ.get('SO_PLANO'): return

    # lugares do plano -> geometria
    lugares = {}   # nome normalizado -> dict
    for e in plano['eventos']:
        k = norm(e['nome'])
        if k in lugares: lugares[k]['mencoes'].append(e['t']); continue
        g = por_nome.get(k) if not e.get('busca') else None
        if g is None: g = buscar_osm(e.get('busca') or e['nome'], cidade)
        if g is None: print('NAO ACHEI no mapa:', e['nome']); continue
        L = {'nome': e['nome'], 'rotulo': (e.get('rotulo') or e['nome']).upper(), 'mencoes': [e['t']],
             'cor': tuple(e['cor']) if e.get('cor') else CORES[len(lugares) % len(CORES)]}
        if 'ponto' in g or e.get('tipo') == 'ponto':
            lon, lat = g.get('ponto') or g['centro']; x, y = merc(lon, lat)
            L.update(ponto=(x, y), bbox=(x, y, x, y), centro=(x, y))
        else:
            L['aneis'] = [np.array([merc(lon, lat) for lon, lat in a]) for a in g['aneis']]
            todos = np.vstack(L['aneis']); L['bbox'] = (todos[:, 0].min(), todos[:, 1].min(), todos[:, 0].max(), todos[:, 1].max())
            L['centro'] = tuple(L['aneis'][0].mean(axis=0))
        L['tag'] = etiqueta_img(L['rotulo'], L['cor']); L['titulo'] = texto_img(L['nome'].upper(), IMPACT, 128, L['cor'], 11, 960)
        lugares[k] = L
    evs = sorted([(t, k) for k, L in lugares.items() for t in L['mencoes']])
    if not evs: sys.exit('nenhum lugar reconhecido na fala: edite o plano')

    # grupos de mencoes coladas (< 1,6 s): a camera enquadra todos juntos
    grupos = []
    for t, k in evs:
        if grupos and t - grupos[-1]['ult'] < 1.6: grupos[-1]['ks'].append(k); grupos[-1]['ult'] = t
        else: grupos.append({'t': t, 'ult': t, 'ks': [k]})
    for g in grupos:
        bs = [lugares[k]['bbox'] for k in g['ks']]
        g['cam'] = enquadrar((min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)),
                             pontos=all('ponto' in lugares[k] for k in g['ks']))
    bairros = [g for g in gaz if g['nivel'] == 10] or gaz
    gx = [merc(g['bbox'][0], g['bbox'][3]) for g in bairros] + [merc(g['bbox'][2], g['bbox'][1]) for g in bairros]
    cb = (min(p[0] for p in gx), min(p[1] for p in gx), max(p[0] for p in gx), max(p[1] for p in gx))
    geral = ((cb[0] + cb[2]) / 2, (cb[1] + cb[3]) / 2, (cb[2] - cb[0]) / 0.92)
    cam, voos = montar_camera(grupos, geral)
    n = int(round(dur * FPS))

    # tiles: descobre todos os necessarios e baixa de uma vez
    falta = set()
    for f in range(n):
        zi, _, _, _, _, tx0, ty0, tx1, ty1 = janela(cam(f / FPS)); nt = 2 ** zi
        for tx in range(tx0, tx1 + 1):
            for ty in range(ty0, ty1 + 1):
                if 0 <= ty < nt and not os.path.exists(tile_arq(zi, tx % nt, ty)): falta.add((zi, tx % nt, ty))
    if falta and parte is None:
        print('baixando', len(falta), 'tiles de satelite...', flush=True)
        with ThreadPoolExecutor(8) as ex: list(ex.map(baixar_tile, sorted(falta)))
    out = os.path.join(PASTA, f'{nome}.mp4'); pdir = os.path.join(PASTA, '_partes'); os.makedirs(pdir, exist_ok=True)
    if parte is None:      # pai: dispara K filhos (cada um renderiza um trecho), junta os trechos e poe o audio
        t0 = time.time(); procs = []
        for i in range(K):
            env = dict(os.environ); env['PARTE'] = str(i)
            procs.append(subprocess.Popen([sys.executable, os.path.abspath(__file__)] + sys.argv[1:], env=env))
        if any([p.wait() for p in procs]): sys.exit('uma parte do render falhou')
        lista = os.path.join(pdir, f'{nome}_lista.txt')
        open(lista, 'w', encoding='utf-8').write(''.join(f"file '{nome}_{i}.mp4'\n" for i in range(K)))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-t', f'{dur:.3f}', '-i', src, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
        passo = 1 if dur <= 90 else 2 if dur <= 180 else 3; cols = 10; lin = math.ceil(dur / passo / cols)     # folha: 1 quadro a cada 'passo' s
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', f'fps=1/{passo},scale=216:384,tile={cols}x{lin}', '-frames:v', '1', os.path.join(PASTA, f'folha_{nome}.jpg')])
        print(f'OK {out}  ({n} quadros em {time.time() - t0:.0f}s)')
        return
    pi = int(parte); qa, qb = n * pi // K, n * (pi + 1) // K

    # minimapa da cidade (canto superior direito)
    MW, MH = 250, int(250 * (cb[3] - cb[1]) / (cb[2] - cb[0])) + 2
    def mm(x, y): return (x - cb[0]) / (cb[2] - cb[0]) * MW, (y - cb[1]) / (cb[2] - cb[0]) * MW
    mini = Image.new('RGBA', (MW + 24, MH + 24), (0, 0, 0, 0)); dm = ImageDraw.Draw(mini)
    dm.rounded_rectangle((0, 0, MW + 23, MH + 23), 12, fill=(6, 10, 20, 190), outline=(255, 255, 255, 90), width=2)
    for g in bairros:
        for a in g['aneis']:
            dm.polygon([(mm(*merc(lon, lat))[0] + 12, mm(*merc(lon, lat))[1] + 12) for lon, lat in a[::3]], fill=(38, 60, 104, 255), outline=(70, 100, 160, 255))
    MX, MY = W - 46 - mini.width, 150

    # legendas (nome de lugar na cor do lugar; nao quebra no meio do nome)
    cor_w = [(255, 255, 255)] * len(words); preso = [False] * len(words)
    toks = [norm(re.sub(r'[^\w]', '', w['w'])) for w in words]
    for k, L in lugares.items():
        alvo = [norm(x) for x in re.findall(r'\w+', L['nome'])]
        for i in range(len(toks) - len(alvo) + 1):
            if toks[i:i + len(alvo)] == alvo and any(abs(words[i]['s'] - t) < 0.06 for t in L['mencoes']):
                for j in range(i, i + len(alvo)): cor_w[j] = L['cor']; preso[j] = j < i + len(alvo) - 1
    legs, cur = [], []
    for i, w in enumerate(words):
        cur.append(i); txt = ' '.join(words[j]['w'].strip() for j in cur)
        if (len(cur) >= 3 or len(txt) >= 16 or w['w'].strip()[-1:] in '.,?!') and not preso[i]: legs.append(cur); cur = []
    if cur: legs.append(cur)
    LEG = []
    for q, c in enumerate(legs):
        s = words[c[0]]['s']; e = words[legs[q + 1][0]]['s'] if q + 1 < len(legs) and words[legs[q + 1][0]]['s'] - words[c[-1]]['e'] < 0.6 else words[c[-1]]['e'] + 0.15
        LEG.append((s, e, (legenda_r67 if EST == 'r67' else legenda_img)([(re.sub(r'[.,]$', '', words[j]['w'].strip()).upper(), cor_w[j]) for j in c])))

    NUM = [(s, texto_img(txt, IMPACT, 128, (255, 255, 255), 11, 960)) for s, txt in destaques(words)]
    f_hud, f_peq = fonte(SEGOE, 30), fonte(SEGOE, 22)
    escalas = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000]
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-maxrate', '5M', '-bufsize', '10M', '-pix_fmt', 'yuv420p', '-threads', '3',
                           os.path.join(pdir, f'{nome}_{pi}.mp4')], stdin=subprocess.PIPE)
    escuro = Image.new('RGB', (W, H), NAVY); t0 = time.time()
    for f in range(qa, qb):
        t = f / FPS; cx, cy, w = c = cam(t); sc = W / w
        sat = base(c)
        def tela(arr): return (arr - (cx, cy)) * sc + (W / 2, H / 2)
        vis = []
        for k, L in lugares.items():
            tr = L['mencoes'][0]
            if t < tr: continue
            b = L['bbox']; x0, y0 = (b[0] - cx) * sc + W / 2, (b[1] - cy) * sc + H / 2; x1, y1 = (b[2] - cx) * sc + W / 2, (b[3] - cy) * sc + H / 2
            if x1 < -200 or x0 > W + 200 or y1 < -200 or y0 > H + 200: continue
            vis.append((L, tr))
        # satelite escurecido; dentro dos lugares marcados fica claro (holofote)
        fr = Image.blend(sat, escuro, 0.40)
        pol = [(L, tr, [tela(a) for a in L['aneis']]) for L, tr in vis if 'aneis' in L]
        if pol:
            m = Image.new('L', (W, H), 0); dmk = ImageDraw.Draw(m)
            for L, tr, an in pol:
                p = min(1, (t - tr) / 0.6)
                for a in an: dmk.polygon(a.flatten().tolist(), fill=int(255 * p))
            fr = Image.composite(Image.blend(sat, escuro, 0.08), fr, m)
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); do = ImageDraw.Draw(ov)
            gl = Image.new('RGBA', (W // 2, H // 2), (0, 0, 0, 0)); dg = ImageDraw.Draw(gl)
            for L, tr, an in pol:
                p = min(1, (t - tr) / 0.7)
                puls = max([0] + [1 - (t - tm) / 0.8 for tm in L['mencoes'] if 0 <= t - tm < 0.8])
                for a in an:
                    do.polygon(a.flatten().tolist(), fill=L['cor'] + (int(40 * p + 70 * puls),))
                    q = max(2, int(len(a) * p)); lin = a[:q].flatten().tolist()
                    if p >= 1: lin += a[0].tolist()
                    dg.line([v / 2 for v in lin], fill=L['cor'] + (255,), width=7, joint='curve')
                    do.line(lin, fill=tuple(min(255, v + 70) for v in L['cor']) + (255,), width=5, joint='curve')
            gl = gl.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR)
            fr.paste(gl, (0, 0), gl); fr.paste(ov, (0, 0), ov)
        d = ImageDraw.Draw(fr, 'RGBA')
        perto = math.log2(W / (256 * w)) >= 15.2; ocup = []     # alfinete so mostra etiqueta com o mapa aproximado
        for L, tr in vis:
            px, py = (L['centro'][0] - cx) * sc + W / 2, (L['centro'][1] - cy) * sc + H / 2
            dt = t - tr
            if 0 <= dt < 0.9:   # anel de chegada
                r = 40 + 260 * dt / 0.9; d.ellipse((px - r, py - r, px + r, py + r), outline=L['cor'] + (int(230 * (1 - dt / 0.9)),), width=6)
            if 'ponto' in L:    # alfinete
                e = pop(dt) * (1.0 if perto else 0.5); hh = 70 * e
                d.polygon([(px, py), (px - 22 * e, py - hh * 0.62), (px + 22 * e, py - hh * 0.62)], fill=(230, 40, 40, 255))
                d.ellipse((px - 26 * e, py - hh - 6 * e, px + 26 * e, py - hh + 46 * e), fill=(230, 40, 40, 255), outline=(255, 255, 255, 255), width=3)
                d.ellipse((px - 9 * e, py - hh + 11 * e, px + 9 * e, py - hh + 29 * e), fill=(255, 255, 255, 255))
                py -= 120
                if not perto: continue
            if dt > 0.25 and -100 < px < W + 100 and 380 < py < 1380:
                tw, th = L['tag'].size
                for _ in range(5):          # etiquetas nao se cobrem: a de baixo desce
                    r = (px - tw / 2, py - th / 2, px + tw / 2, py + th / 2)
                    if not any(r[0] < o[2] and r[2] > o[0] and r[1] < o[3] and r[3] > o[1] for o in ocup): break
                    py += th + 8
                ocup.append(r); colar(fr, L['tag'], px, py, pop(dt - 0.25))
        d = ImageDraw.Draw(fr, 'RGBA')
        G = plano.get('graficos', []); gat = [g for g in G if g['t'] <= t < (g.get('ate') or g['t'] + 4)]
        if G: graficos(fr, G, t); d = ImageDraw.Draw(fr, 'RGBA')
        # titulo = ultimo lugar falado
        ult = [(tm, k) for tm, k in evs if tm <= t]; un = [(s, im) for s, im in NUM if s <= t < s + 2.2]
        if un and EST != 'r67' and (not ult or un[-1][0] >= ult[-1][0]):      # manchete: numero recem-falado (2,2 s) ou o ultimo lugar
            colar(fr, un[-1][1], W / 2, 420, pop(t - un[-1][0]))
        elif ult:
            tm, k = ult[-1]
            if EST == 'r67':
                if not any(g['fx'] in ('contador', 'rosca', 'titulo', 'marcadores') for g in gat): titulo_cinetico(fr, '', lugares[k]['nome'], lugares[k]['cor'], t - tm)
            else: colar(fr, lugares[k]['titulo'], W / 2, 420, pop(t - tm))
        # minimapa + retangulo da vista
        if EST != 'r67': fr.paste(mini, (MX, MY), mini)   # estilo r67: tela LIMPA, sem HUD
        for L, tr in ([] if EST == 'r67' else [(L, L['mencoes'][0]) for L in lugares.values() if t >= L['mencoes'][0]]):
            x, y = mm(*L['centro']); d.ellipse((MX + 12 + x - 6, MY + 12 + y - 6, MX + 12 + x + 6, MY + 12 + y + 6), fill=L['cor'] + (255,), outline=(0, 0, 0, 255))
        vx0, vy0 = mm(cx - w / 2, cy - w * H / W / 2); vx1, vy1 = mm(cx + w / 2, cy + w * H / W / 2)
        vx0, vy0, vx1, vy1 = max(0, vx0), max(0, vy0), min(MW, vx1), min(MH, vy1)
        if EST != 'r67' and vx1 - vx0 > 5 and vy1 - vy0 > 5: d.rectangle((MX + 12 + vx0, MY + 12 + vy0, MX + 12 + vx1, MY + 12 + vy1), outline=(255, 255, 255, 230), width=2)
        # HUD: cantos de mira, cidade, escala, coordenadas, credito
        for (x, y, sx, sy) in ([] if EST == 'r67' else [(36, 110, 1, 1), (W - 36, 110, -1, 1), (36, H - 150, 1, -1), (W - 36, H - 150, -1, -1)]):
            d.line([(x, y), (x + 64 * sx, y)], fill=(255, 255, 255, 235), width=4); d.line([(x, y), (x, y + 64 * sy)], fill=(255, 255, 255, 235), width=4)
        if EST != 'r67': d.text((58, 128), f'{cidade.upper()}', font=f_hud, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 255))
        lon, lat = merc_inv(cx, cy); mpp = 40075016.686 * math.cos(math.radians(lat)) * w / W
        Lm = next((e for e in escalas if e / mpp >= 110), escalas[-1]); pxl = Lm / mpp
        if EST != 'r67': d.line([(60, H - 232), (60 + pxl, H - 232)], fill=(255, 255, 255, 255), width=6)
        if EST != 'r67': d.line([(60, H - 244), (60, H - 220)], fill=(255, 255, 255, 255), width=4); d.line([(60 + pxl, H - 244), (60 + pxl, H - 220)], fill=(255, 255, 255, 255), width=4)
        if EST != 'r67': d.text((74 + pxl, H - 232), f'{Lm} m' if Lm < 1000 else f'{Lm // 1000} km', font=f_hud, fill=(255, 255, 255, 255), anchor='lm', stroke_width=3, stroke_fill=(0, 0, 0, 255))
        if EST != 'r67': d.text((60, H - 208), f"{abs(lat):.4f}°{'S' if lat < 0 else 'N'}  {abs(lon):.4f}°{'W' if lon < 0 else 'E'}", font=f_hud, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 255))
        if EST != 'r67': d.text((W - 60, H - 196), 'SATÉLITE: ESRI · LIMITES: OPENSTREETMAP', font=f_peq, fill=(225, 225, 225, 255), anchor='ra', stroke_width=2, stroke_fill=(0, 0, 0, 255))
        for s, e, lg in LEG:
            if s <= t < e: fr.paste(lg, ((W - lg.width) // 2, 1440 if EST != 'r67' else 1520), lg); break
        ff.stdin.write(fr.tobytes())
        if pi == 0 and (f - qa) % 150 == 0: print(f'parte 0: quadro {f - qa}/{qb - qa}  {time.time() - t0:.0f}s', flush=True)
    ff.stdin.close(); ff.wait()


if __name__ == '__main__':
    main()
