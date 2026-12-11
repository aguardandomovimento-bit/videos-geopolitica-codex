r"""Fotos de PESSOA/TEMA do Wikimedia Commons (licenca livre) -> banco_novo\_fotos\<pasta>\<id>_zi.mp4 (1 s, 1080x1920, fundo desfocado + zoom lento) + registro em fotos.csv.
uso (venv-whisper): python ferramentas\fotos_pessoa.py <pasta> "<busca>" [n=6]"""
import os, sys, json, csv, subprocess, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
pasta, busca = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 6
OUT = os.path.join('banco_novo', '_fotos', pasta); RAW = os.path.join(OUT, '_raw'); os.makedirs(RAW, exist_ok=True)
UA = {'User-Agent': 'videos-geopolitica/1.0 (uso pessoal)'}
pgs = []   # (12/11 noite) busca repetida trazia sempre os mesmos 30 (todos ja baixados -> 0 fotos): pagina ate achar ineditas
for _off in range(0, 300, 50):
    u = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': busca + ' filetype:bitmap', 'gsrnamespace': 6, 'gsrlimit': 50, 'gsroffset': _off, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|size', 'iiurlwidth': 1400})
    try: d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
    except Exception: break
    _pp = sorted(d.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 0))
    pgs += [p for p in _pp if not os.path.exists(os.path.join(OUT, str(p['pageid']) + '_zi.mp4'))]
    if len(pgs) >= 3 * n or not _pp: break
feitos = 0
for p in pgs:
    ii = p['imageinfo'][0]
    if ii['width'] < 900 or ii['height'] < 700: continue
    lic = ii.get('extmetadata', {}).get('LicenseShortName', {}).get('value', '')
    if not lic or 'NC' in lic or 'ND' in lic: continue
    pid = str(p['pageid']); jpg = os.path.join(RAW, pid + '.jpg'); mp4 = os.path.join(OUT, pid + '_zi.mp4')
    if os.path.exists(mp4): continue
    try: open(jpg, 'wb').write(urllib.request.urlopen(urllib.request.Request(ii['thumburl'], headers=UA), timeout=40).read())
    except Exception: continue
    if os.path.getsize(jpg) < 5000: os.remove(jpg); continue
    vf = "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5[bg];[b]scale=1080:-2:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,scale=w='1080*(1+0.10*t)':h=-2:eval=frame,crop=1080:1920,format=yuv420p"
    try: r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', '1', '-i', jpg, '-filter_complex', vf, '-r', '30', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', mp4], capture_output=True, timeout=60)
    except subprocess.TimeoutExpired: continue
    if r.returncode: continue
    new = not os.path.exists('fotos.csv')
    with open('fotos.csv', 'a', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        if new: w.writerow(['arquivo', 'fonte', 'link', 'licenca'])
        w.writerow([mp4, 'Wikimedia Commons', ii.get('descriptionurl', ''), lic])
    feitos += 1
    if feitos >= n: break
if feitos < n and os.environ.get('SO_COMMONS') != '1':   # (usuario 12/11 noite: 'pode ir em outros bancos sem ser o commons') reserva: busca de imagens DuckDuckGo (ddgs)
    import hashlib, random
    try:
        from ddgs import DDGS
        _q = random.choice(['', ' 2026', ' news', ' speech', ' press conference', ' portrait'])
        res = []
        for _bk in ('google', 'bing', 'duckduckgo'):   # (usuario 12/11 noite: 'todo mundo pega do Google') Google primeiro
            try: res += DDGS().images(busca + _q, max_results=60, backend=_bk)
            except Exception: pass
    except Exception as ex: res = []; print('ddgs falhou', ex)
    for x in res:
        try: w_, h_ = int(x.get('width', 0)), int(x.get('height', 0))
        except Exception: continue
        if w_ < 900 or h_ < 700: continue
        pid = 'd' + hashlib.md5(x['image'].encode()).hexdigest()[:10]; jpg = os.path.join(RAW, pid + '.jpg'); mp4 = os.path.join(OUT, pid + '_zi.mp4')
        if os.path.exists(mp4): continue
        try: open(jpg, 'wb').write(urllib.request.urlopen(urllib.request.Request(x['image'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=20).read())
        except Exception: continue
        if os.path.getsize(jpg) < 5000:   # (13/11) jpg quebrado de 388 bytes travou o ffmpeg 20 min
            os.remove(jpg); continue
        vf = "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5[bg];[b]scale=1080:-2:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,scale=w='1080*(1+0.10*t)':h=-2:eval=frame,crop=1080:1920,format=yuv420p"
        try: r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', '1', '-i', jpg, '-filter_complex', vf, '-r', '30', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', mp4], capture_output=True, timeout=60)
        except subprocess.TimeoutExpired:
            for _f in (jpg, mp4):
                try: os.remove(_f)
                except Exception: pass
            continue
        if r.returncode:
            try: os.remove(jpg)
            except Exception: pass
            continue
        with open('fotos.csv', 'a', newline='', encoding='utf-8') as f: csv.writer(f).writerow([mp4, 'DuckDuckGo', x.get('url', ''), '?'])
        feitos += 1
        if feitos >= n: break
print('OK', pasta, feitos, 'fotos')
