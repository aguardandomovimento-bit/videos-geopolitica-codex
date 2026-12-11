r"""Audita Depuracao: audio x pessoa do video. Saida PASSAGEM_DA_FAIXA\AUDITORIA_DEPURACAO_AUDIO_19-11.csv (somente leitura, nao move nada)."""
import os, re, json, csv, unicodedata
R = r'C:\Users\namor\videos-geopolitica'; os.chdir(R)
def n(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
MAPA = ['mapa','fronteira','territorio','quilometr','km','area de','oceano','estreito','ilha','continente','pais ','paises','exercito','otan','ucrania','russia','china','taiwan','venezuela','groenlandia','canal','base militar','porta-avioes','missil']
DESENHO = ['desenho','cartoon','era uma vez','historia de','pequeno','criancas','lenda']
PESSOAS = {'lula':['lula'],'bolsonaro':['bolsonaro','jair','michelle','flavio','eduardo'],'trump':['trump','donald'],'putin':['putin','russia'],'maduro':['maduro','venezuela'],'moraes':['moraes','xandao','stf','supremo'],'flavio':['flavio'],'davi':['davi','alcolumbre'],'tarcisio':['tarcisio'],'obama':['obama'],'motta':['motta','hugo'],'michelle':['michelle']}
def texto(i):
    p = f'textos/real{i}.txt'
    if os.path.exists(p): return open(p, encoding='utf-8', errors='ignore').read(), 'narrado'
    j = f'extrair/_audio/real{i}.json'
    try:
        d = json.load(open(j, encoding='utf-8'))
        if isinstance(d, dict) and 'words' in d:
            t = ' '.join(w.get('w', '') for w in d['words'])
        elif isinstance(d, dict):
            t = d.get('text') or ' '.join(w.get('word', '') for w in d.get('words', []))
            if not t: t = ' '.join(s.get('text', '') for s in d.get('segments', []))
        else: t = ' '.join(x.get('word', x.get('text', '')) for x in d)
        return t, 'extraido'
    except Exception as e: return '', 'sem'
rows = []
for f in sorted(os.listdir(r'G:\Meu Drive\Depuração')):
    m = re.match(r'real(\d+)_(.+)\.mp4', f)
    if not m: continue
    i, pes = m.group(1), m.group(2); t, org = texto(i); tn = n(t)
    ap = sum(tn.count(k) for k in PESSOAS.get(pes, [pes]))
    mp = sum(tn.count(k) for k in MAPA); ds = sum(tn.count(k) for k in DESENHO)
    outros = {k: sum(tn.count(x) for x in v) for k, v in PESSOAS.items() if k != pes}
    top = max(outros, key=outros.get) if outros else ''
    if org == 'sem' or not t.strip(): flag = 'SEM_TRANSCRICAO'
    elif ap == 0 and mp >= 3: flag = 'DESCASADO_MAPA'
    elif ap == 0 and ds >= 2: flag = 'DESCASADO_DESENHO'
    elif ap == 0: flag = 'DESCASADO_PESSOA(' + top + ')'
    elif mp >= 6 and mp > ap * 2: flag = 'TALVEZ_MAPA'
    else: flag = 'OK'
    rows.append([i, pes, org, ap, mp, ds, flag, ' '.join(t.split())[:140]])
out = r'PASSAGEM_DA_FAIXA\AUDITORIA_DEPURACAO_AUDIO_19-11.csv'
w = csv.writer(open(out, 'w', newline='', encoding='utf-8-sig'), delimiter=';')
w.writerow(['realN', 'pessoa_video', 'origem_audio', 'cita_pessoa', 'termos_mapa', 'termos_desenho', 'flag', 'inicio_fala']); w.writerows(rows)
from collections import Counter
print(Counter(r[6].split('(')[0] for r in rows), len(rows))
