r"""(13/11 noite, usuario: "Usou o take num video desse lote? Nao usa nos outros videos do lote.")
Importado por montar_sync.py e montar_mapas.py: tira dos glob.glob de banco/broll os takes e fotos que OUTROS videos do LOTE ATUAL
(extrair\_trabalho\titulos_lote.csv) ja usaram. Le realN_log.txt (modelo inicial) e mapas_realN\_cmd.json (mapas).
Se o filtro zerar uma lista, devolve a lista original (o video nao trava; o checklist A11 acusa). Desligar: LOTE_EXCL=0."""
import os, re, csv, json, glob as _glob, sys
TR = 'extrair/_trabalho'
def usados_lote(atual):
    out = set()
    try: lote = [r[0].strip() for r in csv.reader(open(f'{TR}/titulos_lote.csv', encoding='utf-8')) if r and r[0].startswith('real')]
    except FileNotFoundError: return out
    for nome in lote:
        if nome == atual: continue
        n = re.sub(r'\D', '', nome)
        p = f'{TR}/real{n}_log.txt'
        if os.path.exists(p):
            for l in open(p, encoding='utf-8', errors='ignore'):
                m = re.match(r'[\d.]+-[\d.]+ \S+ (\S+\.mp4)', l.strip())
                if m: out.add(m.group(1))
        p = f'{TR}/mapas_real{n}/_cmd.json'
        if os.path.exists(p):
            for e in json.load(open(p, encoding='utf-8')).get('evs', []):
                if isinstance(e.get('f'), str): out.add(re.sub(r'^lf_', '', os.path.basename(e['f'])))
    return out
def ativar(atual):
    if os.environ.get('LOTE_EXCL', '1') != '1': return 0
    USADOS = usados_lote(atual) | set(filter(None, os.environ.get('EXCL_EXTRA', '').split(',')))   # EXCL_EXTRA=a.mp4,b.mp4: tira arquivos especificos (ex.: foto que repetiu no proprio video)
    if not USADOS: return 0
    g0 = _glob.glob
    def glob_lote(pat, *a, **k):
        r = g0(pat, *a, **k)
        p = str(pat).replace('\\', '/')
        if r and p.endswith('.mp4') and ('banco' in p or 'broll' in p):
            f = [x for x in r if os.path.basename(x) not in USADOS]
            return f if f else r
        return r
    _glob.glob = glob_lote
    return len(USADOS)
