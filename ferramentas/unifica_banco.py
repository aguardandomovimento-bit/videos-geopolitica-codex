"""Unifica TODAS as midias em banco_unico\<origem>\ por HARDLINK (zero espaco extra, nada movido/apagado). Uso: python unifica_banco.py (usuario 20/11)"""
import os, csv, time
R = r'C:\Users\namor\videos-geopolitica'; D = os.path.join(R, 'banco_unico')
ORIG = ['banco_novo', 'banco', 'clipes_originais', 'fotos_banco', 'fotos', 'animacoes', 'broll', 'sfx', 'musica']
EXT = ('.mp4', '.mov', '.mkv', '.webm', '.jpg', '.jpeg', '.png', '.webp', '.gif', '.mp3', '.wav', '.m4a', '.aac')
n = erro = 0; idx = open(os.path.join(R, 'banco_unico_indice.csv'), 'w', newline='', encoding='utf-8'); w = csv.writer(idx, delimiter=';'); w.writerow(['origem', 'relativo', 'bytes'])
for o in ORIG:
    base = os.path.join(R, o)
    for d, ds, fs in os.walk(base):
        ds[:] = [x for x in ds if x.lower() not in ('_lixo', '_backup', 'node_modules')]
        for f in fs:
            if not f.lower().endswith(EXT): continue
            s = os.path.join(d, f); rel = os.path.relpath(s, base); t = os.path.join(D, o, rel)
            try:
                os.makedirs(os.path.dirname(t), exist_ok=True)
                if not os.path.exists(t): os.link(s, t)
                n += 1; w.writerow([o, rel, os.path.getsize(s)])
            except Exception as e:
                erro += 1
        if n % 2000 == 0: print(o, n, flush=True)
    print('FIM', o, n, 'erros', erro, flush=True)
print('TOTAL', n, 'erros', erro, time.strftime('%H:%M'))
