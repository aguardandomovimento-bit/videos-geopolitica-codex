r"""Lote de 20 vídeos: 10 com áudios do Facebook (os mais vistos da página, ver FB abaixo) + 10 com os áudios dos modelos 1 a 10.
uso: python ferramentas\lote20.py [--so fb|modelo]   (retoma: pula o que já existe em extrair\postar\; um erro não derruba os outros)
Saída: extrair\postar\fb_NN.mp4 e modelo_NN.mp4 + extrair\resumo_lote.txt"""
import os, sys, json, subprocess, time, traceback
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
import montar_novo as MN

# visualizações dos Reels (grid da página, 03/11/2026): 14=1 mi, 02=102 mil, 20=12 mil, 18=8,8 mil, 17=8,4 mil, 19=6,7 mil, 03=6 mil, 07=6 mil, 08=4,5 mil, 09=3 mil
FB = [14, 2, 20, 18, 17, 19, 3, 7, 8, 9]
MODELOS = list(range(1, 11))


def confere(f):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.split()
    return o


def main():
    so = sys.argv[sys.argv.index('--so') + 1] if '--so' in sys.argv else None
    tarefas = [('fb', n, f'fb_{n:02d}') for n in FB] + [('modelo', n, f'modelo_{n:02d}') for n in MODELOS]
    if so:
        tarefas = [t for t in tarefas if t[0] == so]
    res = open('extrair/resumo_lote.txt', 'a', encoding='utf-8')
    for tipo, n, nome in tarefas:
        if os.path.exists(f'extrair/postar/{nome}.mp4') and os.path.getsize(f'extrair/postar/{nome}.mp4') > 100000:
            continue
        t0 = time.time()
        try:
            r = MN.monta(tipo, n, nome)
            res.write(f"OK {nome} (audio {tipo} {n}): {r['dur']:.1f}s, {r['slots']} slots, pessoas {r['pessoas']}, sem rosto {r['semrosto']}%, seed {r['seed']}, "
                      f"notas {r['notas']} [{(time.time() - t0) / 60:.1f} min]\n")
        except Exception as e:
            res.write(f'ERRO {nome} (audio {tipo} {n}): {repr(e)[:300]}\n')
            traceback.print_exc()
        res.flush()
    res.write('FIM DO LOTE\n')
    res.close()


if __name__ == '__main__':
    main()
