r"""O AVIAOZINHO (nivel 2 da hierarquia: PASSAGEM_DA_FAIXA\HIERARQUIA_DO_FLUXO.md): triagem de QUALIDADE + alimentacao do BANCO DE MIDIAS.
SO RELATORIO: nada e apagado/movido. O usuario aprova; o descarte e por para_lixo.py (banco\ e banco_novo\ sao sagrados).
uso (venv-whisper):
  python ferramentas\aviaozinho.py videos [pasta ...]   takes de banco_novo: duplicata, P&B, escura, curta, corrompida, BORRADA, fonte em excesso (chama peneira_banco.py)
  python ferramentas\aviaozinho.py fotos [dir ...]      fotos (jpg/png/webp): corrompida, pequena, escura, P&B, borrada, duplicata. Padrao: banco_novo\_fotos, _dedo, _adesivos, fotos, fotos_banco
  python ferramentas\aviaozinho.py modelos              estado de cada banco (takes/fotos/cutouts/cartoons/desenho/mapas/animacoes) e o que esta FRACO (onde alimentar)
saida: extrair\_trabalho\peneira\AVIAOZINHO_fotos_<data>.csv (dir;arquivo;motivo;detalhe) / MODELOS_<data>.txt
Limites por variavel: AV_NITIDEZ=25 (variancia do Laplaciano), AV_MIN_LADO=400, AV_DUP=4 (bits de diferenca no dHash 64)."""
import os, sys, glob, time, subprocess, numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
OUT = 'extrair/_trabalho/peneira'; os.makedirs(OUT, exist_ok=True); D = time.strftime('%Y-%m-%d')
NIT = float(os.environ.get('AV_NITIDEZ', '25')); MINL = int(os.environ.get('AV_MIN_LADO', '400')); DUP = int(os.environ.get('AV_DUP', '4'))
EXT = ('.jpg', '.jpeg', '.png', '.webp')

def le(f):
    try: return cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR)
    except Exception: return None

def dhash(g):
    p = cv2.resize(g, (9, 8), interpolation=cv2.INTER_AREA)
    return int(''.join('1' if x else '0' for x in (p[:, 1:] > p[:, :-1]).flatten()), 2)

def fotos(dirs):
    dirs = dirs or ['banco_novo/_fotos', 'banco_novo/_dedo', 'banco_novo/_adesivos', 'fotos', 'fotos_banco']
    linhas = []; tot = 0
    for d in dirs:
        fs = sorted(f for f in glob.glob(f'{d}/**/*', recursive=True) if f.lower().endswith(EXT))
        if not fs: continue
        ruins = {}; hs = []
        for f in fs:
            im = le(f)
            if im is None or im.size == 0: ruins[f] = ('CORROMPIDA', 'nao abre'); continue
            h, w = im.shape[:2]
            if min(h, w) < MINL and 'adesivos' not in d: ruins[f] = ('PEQUENA', f'{w}x{h}'); continue
            g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            if g.mean() < 30: ruins[f] = ('ESCURA', f'brilho {g.mean():.0f}'); continue
            a = im.astype(int)
            if (a.max(axis=2) - a.min(axis=2)).mean() < 10 and 'adesivos' not in d: ruins[f] = ('PRETO_E_BRANCO', 'proibido'); continue
            nt = cv2.Laplacian(cv2.resize(g, (360, int(360 * h / w))), cv2.CV_64F).var()
            if nt < NIT and 'adesivos' not in d: ruins[f] = ('BORRADA', f'nitidez {nt:.1f} < {NIT:g}'); continue
            hs.append((f, dhash(g), w * h))
        mant = []
        for f, v, area in sorted(hs, key=lambda x: -x[2]):   # mantem a de maior resolucao
            hit = next((m for m, mv in mant if bin(v ^ mv).count('1') <= DUP), None)
            if hit: ruins[f] = ('DUPLICATA', f'igual a {os.path.basename(hit)}')
            else: mant.append((f, v))
        for f, (m, det) in sorted(ruins.items()): linhas.append(f'{d};{os.path.relpath(f, d)};{m};{det}')
        tot += len(ruins)
        cont = {}
        for m, _ in ruins.values(): cont[m] = cont.get(m, 0) + 1
        print(f'{d}: {len(fs)} fotos -> sugere tirar {len(ruins)} ' + ' '.join(f'{k}={v}' for k, v in sorted(cont.items())), flush=True)
    csv = f'{OUT}/AVIAOZINHO_fotos_{D}.csv'
    open(csv, 'w', encoding='utf-8').write('dir;arquivo;motivo;detalhe\n' + '\n'.join(linhas) + '\n')
    print('AVIAOZINHO FOTOS FIM', tot, 'sugestoes ->', csv)

def conta(d, ext):
    return sum(1 for f in glob.glob(f'{d}/**/*', recursive=True) if f.lower().endswith(ext))

def modelos():
    L = []
    pastas = {}
    for p in glob.glob('banco_novo/*/'):
        n = os.path.basename(p.rstrip('/\\'))
        if n.startswith('_'): continue
        pastas[n] = sum(1 for f in glob.glob(p + '*.mp4') if '_zi' not in f)
    fracas = sorted((c, n) for n, c in pastas.items() if c < 15)
    L.append(f'PADRAO/TAKES: {len(pastas)} pastas, {sum(pastas.values())} takes. FRACAS (<15 takes; alimentar via Instagram): ' + ', '.join(f'{n}({c})' for c, n in fracas[:40]))
    fj = {}
    for f in glob.glob('banco_novo/_fotos/**/*.*', recursive=True):
        if f.lower().endswith(EXT): fj[os.path.basename(os.path.dirname(f))] = fj.get(os.path.basename(os.path.dirname(f)), 0) + 1
    L.append(f'FOTOS (_fotos): {sum(fj.values())} jpg/png em {len(fj)} pastas. Fracas (<5): ' + ', '.join(f'{k}({v})' for k, v in sorted(fj.items(), key=lambda x: x[1]) if v < 5)[:600])
    L.append(f'CUTOUT GIGANTE: usa as fotos acima (recorte rembg na hora). Ja usados: {sum(1 for _ in open("banco_novo/_cutouts_usados.txt", encoding="utf-8", errors="ignore")) if os.path.exists("banco_novo/_cutouts_usados.txt") else 0}. Fotos com 1 rosto = candidatas.')
    L.append(f'GANCHO (_dedo): {conta("banco_novo/_dedo", EXT)} fotos de dedo/choro | adesivos: {conta("banco_novo/_adesivos", EXT)} | figurinhas gigantes: {conta("banco_novo/_figurinhas_gigantes", ".mp4")}')
    cart = sum(conta(d, EXT) for d in glob.glob('extrair/_trabalho/cartoons*_img'))
    L.append(f'CARTOONS (imagens IA locais, gerar_imagem.py): {cart} imagens guardadas em extrair\\_trabalho\\cartoons*_img' + (' -> BANCO VAZIO: gerar por tema/personagem quando o modelo for usado.' if cart < 50 else ''))
    L.append(f'DESENHO (desenho2d.py/desenho_cadeiras.py): procedural (Remotion), sem banco de arquivos; depende das FOTOS com rosto conferido (rosto_id) e de objetos/cenas em animacoes\\src. Roteiros prontos: {len(glob.glob("extrair/_trabalho/desenho/*_plano.json"))}.')
    L.append(f'MAPAS (GPS/E SE/linha do tempo): dados em dados_mapa ({len(glob.glob("dados_mapa/*.json"))} json de bairros/lugares + tiles_esri) e animacoes\\src\\dados (estados). Planos prontos: GPS {len(glob.glob("extrair/_trabalho/mapa_gps/*_plano.json"))}, E SE {len(glob.glob("extrair/_trabalho/e_se/*_plano.json"))}. Para NOVO local/regiao: baixar geojson e fotos do lugar.')
    an = 0
    for f in glob.glob('animacoes/src/Cenas*.tsx'):
        if 'bak' in f: continue
        an += open(f, encoding='utf-8', errors='ignore').read().count('id="')
    L.append(f'ANIMACOES (Remotion): composicoes em animacoes\\src (CenasNovas, CenasGeradas, CenasGeradas2). Regra: 10 animacoes ineditas por video.')
    txt = '\n'.join(L)
    open(f'{OUT}/MODELOS_{D}.txt', 'w', encoding='utf-8').write(txt + '\n')
    print(txt)

if __name__ == '__main__':
    modo = sys.argv[1] if len(sys.argv) > 1 else ''
    if modo == 'videos':
        r = subprocess.run([sys.executable, 'ferramentas/peneira_banco.py'] + sys.argv[2:]); sys.exit(r.returncode)
    elif modo == 'fotos': fotos(sys.argv[2:])
    elif modo == 'modelos': modelos()
    else: print(__doc__)
