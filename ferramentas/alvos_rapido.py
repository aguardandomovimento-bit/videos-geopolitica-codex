r"""(usuario 19/11) LISTA RAPIDA de alvos do lixo (SO IDENTIFICA, nao move): 1) FONTE_EXCESSO por nome (muitos takes do mesmo video-fonte; mantem 20% por sequencia aurea), 2) DUPLICATA exata (tamanho + hash de cabeca/cauda). Nao abre video. Saida: PASSAGEM_DA_FAIXA\LISTA_ALVOS_LIXO_<data>.csv (pasta;arquivo;motivo;detalhe) = mesmo formato do aplica_peneira.py."""
import os, re, csv, hashlib, time, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); D = time.strftime('%d-%m'); PCT = 20; MAXF = 6
rows = []; todos = []
def fonte(b):
    b = re.sub(r'^(ant_|_up-)', '', b)
    return re.sub(r'_t\d+\.mp4$', '', b) if re.search(r'_t\d+\.mp4$', b) else re.sub(r'_\d+\.mp4$', '', b)
for p in sorted(os.listdir('banco_novo')):
    pd = f'banco_novo/{p}'
    if p.startswith('_') or not os.path.isdir(pd): continue
    fs = sorted(f for f in os.listdir(pd) if f.lower().endswith('.mp4') and '_zi' not in f); todos += [(p, f) for f in fs]
    g = collections.defaultdict(list)
    for f in fs: g[fonte(f)].append(f)
    for fo, lst in g.items():
        n = len(lst)
        if n <= MAXF or fo == p or re.fullmatch(r'[^_]+(_\d+)?', fo) and not re.search(r'[A-Za-z]', fo.split('_', 1)[-1] if '_' in fo else ''): continue   # sem id de video-fonte (ex.: alckmin_021) = numeracao simples, nao agrupar
        lst.sort(key=lambda x: (not x.startswith('_up-') and '_up-' not in x, x)); k = max(2, -(-n * PCT // 100)); keep = set()
        for i in range(k):
            j = int(((i * 0.6180339887) % 1.0) * n)
            while j in keep: j = (j + 1) % n
            keep.add(j)
        for j, f in enumerate(lst):
            if j not in keep: rows.append((p, f, 'FONTE_EXCESSO', f'{n} takes do video-fonte {fo} (mantem {k})'))
ja = {(a, b) for a, b, _, _ in rows}; bysz = collections.defaultdict(list)
for p, f in todos:
    if (p, f) not in ja: bysz[os.path.getsize(f'banco_novo/{p}/{f}')].append((p, f))
def hh(path):
    sz = os.path.getsize(path); m = hashlib.md5(); m.update(str(sz).encode())
    with open(path, 'rb') as fh: m.update(fh.read(1 << 20)); fh.seek(max(0, sz - (1 << 20))); m.update(fh.read(1 << 20))
    return m.hexdigest()
for sz, lst in bysz.items():
    if len(lst) < 2: continue
    hs = collections.defaultdict(list)
    for p, f in lst: hs[hh(f'banco_novo/{p}/{f}')].append((p, f))
    for h, l2 in hs.items():
        for p, f in sorted(l2)[1:]: rows.append((p, f, 'DUPLICATA', f'igual a {sorted(l2)[0][0]}/{sorted(l2)[0][1]}'))
out = f'PASSAGEM_DA_FAIXA/LISTA_ALVOS_LIXO_{D}.csv'
with open(out, 'w', encoding='utf-8', newline='') as fh: w = csv.writer(fh, delimiter=';'); w.writerow(['pasta', 'arquivo', 'motivo', 'detalhe']); w.writerows(rows)
c = collections.Counter(r[2] for r in rows); pp = collections.Counter(r[0] for r in rows)
print(len(todos), 'takes analisados |', dict(c), '| arquivo', out); print('top pastas:', pp.most_common(8))
tam = sum(os.path.getsize(f'banco_novo/{r[0]}/{r[1]}') for r in rows if os.path.exists(f'banco_novo/{r[0]}/{r[1]}')); print('espaco a liberar: %.1f GB' % (tam / 1e9))
