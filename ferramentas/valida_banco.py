r"""Valida os arquivos do banco (ffprobe): remove do disco e do banco.csv os takes/clipes incompletos (ex.: processo interrompido durante a gravação).
uso: python ferramentas\valida_banco.py"""
import os, sys, csv, subprocess
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def asc(s):
    import unicodedata
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()


def caminho(r):
    if r.get('pasta') == 'fotos':
        return f"fotos_banco/{r['take']}.mp4"
    return f"banco/{asc(r['personagem'])}/{r['take']}.mp4"


def ok(f):
    if not os.path.exists(f):
        return False
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip()
    try:
        return float(o) > 0.5
    except ValueError:
        return False


rows = list(csv.reader(open('banco/banco.csv', encoding='utf-8-sig')))
cab, dados = rows[0], rows[1:]
d = [dict(zip(cab, r)) for r in dados]
with ThreadPoolExecutor(10) as ex:
    res = list(ex.map(lambda r: ok(caminho(r)), d))
ruins = [r for r, o in zip(d, res) if not o]
print(f'{len(d)} linhas, {len(ruins)} com arquivo ausente/incompleto')
if '--apaga' in sys.argv or True:
    for r in ruins:
        f = caminho(r)
        if os.path.exists(f):
            os.remove(f)
    manter = [r for r, o in zip(dados, res) if o]
    with open('banco/banco.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(cab)
        w.writerows(manter)
    print('removidos do banco.csv:', len(ruins), '| ex.:', [r['take'] for r in ruins[:5]])
