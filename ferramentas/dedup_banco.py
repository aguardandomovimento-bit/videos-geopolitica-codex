r"""(15/11, ordem do usuario: 'banco tem muitas duplicatas, limpe e verifique') DEDUP DO BANCO por HASH VISUAL (ferramentas/vhash.py), SEM apagar: duplicata vai para
_lixo/banco_dup_<data>/<pasta>/ com manifesto (dedup_manifesto_<data>.csv: arquivo movido | original mantido | distancia) => reversivel (--desfaz).
uso (venv-whisper): python ferramentas/dedup_banco.py <pasta1> [<pasta2> ...] [--lim N] [--aplica]
 sem --aplica = SO RELATORIO (quantas duplicatas por pasta). --lim = distancia maxima do dHash p/ contar como duplicata (padrao 40 = quase identico; vhash.parecido usa 100 = 'mesma cena').
Mantem 1 por grupo: prefere take dos clipes do usuario (_up-), depois o MAIOR arquivo (melhor resolucao), depois o nome menor. Pastas _fotos etc. nao entram; so banco_novo/<pasta>/*.mp4 (sem _zi)."""
import os, sys, glob, csv, time, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vhash
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
a = sys.argv[1:]; lim = int(a[a.index('--lim') + 1]) if '--lim' in a else 40
if '--lim' in a: del a[a.index('--lim'):a.index('--lim') + 2]
aplica = '--aplica' in a
if aplica and not os.path.exists('extrair/_trabalho/peneira_liberada_pelo_usuario.txt'):   # (usuario 16/11) NADA sai do banco sem ele ver o RELATORIO com o motivo de cada take e liberar
    sys.exit('BLOQUEADO: mande o relatorio (arquivo + motivo) ao usuario; so com a liberacao dele crie extrair/_trabalho/peneira_liberada_pelo_usuario.txt')
pastas = [x for x in a if not x.startswith('--')]
dia = time.strftime('%Y-%m-%d'); MAN = f'_lixo/banco_dup_{dia}/dedup_manifesto_{dia}.csv'
if '--desfaz' in sys.argv:   # devolve tudo que o manifesto do dia moveu
    n_ = 0
    for r_ in csv.DictReader(open(MAN, encoding='utf-8')):
        if os.path.exists(r_['movido_para']) and not os.path.exists(r_['movido_de']): shutil.move(r_['movido_para'], r_['movido_de']); n_ += 1
    print('devolvidos:', n_); sys.exit()
tot = 0
for p in pastas:
    fs = sorted(f for f in glob.glob(f'banco_novo/{p}/*.mp4') if '_zi' not in f)
    hs = []
    for f in fs:
        v = vhash.h(f)
        if v is not None: hs.append((f, v))
    vhash.salva()
    def qual(f): return (0 if '_up-' in os.path.basename(f) else 1, -os.path.getsize(f), os.path.basename(f))
    ordem = sorted(hs, key=lambda x: qual(x[0])); mantidos = []; dups = []
    for f, v in ordem:   # os melhores primeiro; cada um so entra se NAO for duplicata de um mantido
        hit = next(((m, bin(v ^ mv).count('1')) for m, mv in mantidos if bin(v ^ mv).count('1') <= lim), None)
        if hit: dups.append((f, hit[0], hit[1]))
        else: mantidos.append((f, v))
    print(f'{p}: {len(fs)} takes -> {len(dups)} duplicatas (lim {lim}); ficam {len(fs) - len(dups)}', flush=True); tot += len(dups)
    if aplica and dups:
        os.makedirs(os.path.dirname(MAN), exist_ok=True); novo = not os.path.exists(MAN)
        with open(MAN, 'a', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh)
            if novo: w.writerow(['movido_de', 'movido_para', 'original_mantido', 'distancia'])
            for f, orig, d in dups:
                dest = os.path.join(os.path.dirname(MAN), p); os.makedirs(dest, exist_ok=True); dst = os.path.join(dest, os.path.basename(f))
                shutil.move(f, dst); w.writerow([f.replace(chr(92), '/'), dst.replace(chr(92), '/'), orig.replace(chr(92), '/'), d])
print('TOTAL duplicatas:', tot, '(APLICADO: movidas p/ _lixo/banco_dup_' + dia + ')' if aplica else '(so relatorio; use --aplica)')
