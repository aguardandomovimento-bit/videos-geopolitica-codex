r"""Classifica os audios novos (extrair/_trabalho/audios78) por modelo de video e sugere trocas p/ Depuracao. Somente leitura.
Saidas: PASSAGEM_DA_FAIXA\RELATORIO_AUDIOS_POR_MODELO.csv / .md"""
import os, json, re, csv, unicodedata, collections
R = r'C:\Users\namor\videos-geopolitica'; os.chdir(R)
def n(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if unicodedata.category(c) != 'Mn')
PESS = {'lula':['lula','janja','alckmin','haddad','dilma'],'bolsonaro':['bolsonaro','michelle','eduardo','flavio bolsonaro','carlos bolsonaro'],'trump':['trump','donald'],'putin':['putin'],'maduro':['maduro'],'moraes':['moraes','xandao'],'davi':['davi alcolumbre','alcolumbre'],'motta':['hugo motta','hugo mota'],'tarcisio':['tarcisio'],'nikolas':['nikolas','nicolas ferreira'],'moro':['moro'],'cleitinho':['cleitinho'],'zema':['zema'],'ciro':['ciro'],'xi':['xi jinping'],'musk':['musk']}
MAPAKW = ['mapa','fronteira','territorio','quilometr','oceano','estreito','ilha','continente','porta-avioes','navios','exercito','otan','base militar','missil','portaaviao']
def classe(t, dur):
    tn = n(t)
    if 'onde voce vai nascer' in tn: return 'MAPA/NASCER (onde voce vai nascer)'
    if 'explicando todas as cidades' in tn or 'cidades de sao paulo' in tn: return 'MAPA/GPS (cidades)'
    mk = sum(tn.count(k) for k in MAPAKW)
    anos = len(set(re.findall(r'\b(19\d\d|20[0-3]\d)\b', tn)))
    pes = {k: sum(tn.count(x) for x in v) for k, v in PESS.items()}; pes = {k: v for k, v in pes.items() if v}
    if mk >= 6: return 'MAPAS/GEO'
    if anos >= 4: return 'LINHA DO TEMPO'
    if any(w in tn for w in ['documentario','a historia de ','era uma vez','ha seculos','imperio']): return 'DOCUMENTARIO'
    if any(w in tn for w in ['desenho','cartoon','animacao']): return 'DESENHO/CARTOON'
    if not pes: return 'OUTRO/SEM_PESSOA_POLITICA (cartoon/famosos?)'
    return 'PADRAO (personagem' + ('+adversario)' if len(pes) >= 2 else ')')
rows = []
for f in sorted(os.listdir('extrair/_trabalho/audios78')):
    b = os.path.splitext(f)[0]; j = f'extrair/_audio/{b}.json'
    if not os.path.exists(j): rows.append([b, '', 'AINDA_SEM_TRANSCRICAO', '', '', '']); continue
    d = json.load(open(j, encoding='utf-8')); t = ' '.join(w.get('w', '') for w in d.get('words', [])); tn = n(t)
    dur = d['words'][-1]['e'] if d.get('words') else 0
    pes = {k: sum(tn.count(x) for x in v) for k, v in PESS.items()}; pes = {k: v for k, v in sorted(pes.items(), key=lambda kv: -kv[1]) if v}
    rows.append([b, round(dur, 1), classe(t, dur), ','.join(list(pes)[:3]), len(d.get('words', [])), ' '.join(t.split())[:130]])
aud = {}
try:
    for r in csv.DictReader(open(r'PASSAGEM_DA_FAIXA\AUDITORIA_DEPURACAO_AUDIO_19-11.csv', encoding='utf-8-sig'), delimiter=';'): aud[r['realN']] = r
except Exception: pass
w = csv.writer(open(r'PASSAGEM_DA_FAIXA\RELATORIO_AUDIOS_POR_MODELO.csv', 'w', newline='', encoding='utf-8-sig'), delimiter=';')
w.writerow(['audio_hash', 'dur_s', 'modelo_sugerido', 'pessoas', 'palavras', 'inicio_fala']); w.writerows(rows)
cnt = collections.Counter(r[2] for r in rows)
# sugestoes de troca: videos Depuracao descasados x audios padrao novos pela pessoa
desc = [(i, a) for i, a in aud.items() if a['flag'].startswith('DESCASADO')]
livres = collections.defaultdict(list)
for r in rows:
    if r[2].startswith('PADRAO') and r[3]: livres[r[3].split(',')[0]].append(r[0])
md = ['# RELATORIO AUDIOS POR MODELO (19/11, nada movido/apagado)', '', '## Contagem por modelo sugerido (heuristica; revisar a olho)']
md += [f'- {k}: {v}' for k, v in cnt.most_common()]
md += ['', '## Audios novos (hash | dur | modelo | pessoas | inicio)'] + [f'- {r[0][:8]} | {r[1]} s | {r[2]} | {r[3]} | {r[5]}' for r in rows]
md += ['', '## Sugestao de troca (video padrao descasado da Depuracao -> audio novo padrao da mesma pessoa)']
usados = set()
for i, a in sorted(desc, key=lambda x: int(x[0])):
    p = a['pessoa_video']
    cand = [h for h in livres.get(p, []) if h not in usados]
    if cand: usados.add(cand[0]); md.append(f'- real{i} ({p}, audio atual: {a["inicio_fala"][:60]}) -> {cand[0][:8]}')
    else: md.append(f'- real{i} ({p}): sem audio novo da pessoa; audio atual vai p/ modelo: {a["flag"]}')
open(r'PASSAGEM_DA_FAIXA\RELATORIO_AUDIOS_POR_MODELO.md', 'w', encoding='utf-8').write('\n'.join(md))
print(cnt)
