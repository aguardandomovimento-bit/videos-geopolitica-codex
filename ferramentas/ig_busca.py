r"""BUSCA DO INSTAGRAM POR PALAVRA-CHAVE (dica do usuario 15/11; vale p/ QUALQUER personagem, com ou sem perfil oficial).
Ideia: instagram.com/explore/search/keyword/?q=<nome + palavra> mostra reels/posts sobre a pessoa; CADA palavra nova (STF, palestra, entrevista, tse...) traz videos NOVOS.
Passos (Code com Chrome logado na conta descartavel):
  1) python ferramentas\ig_busca.py urls <pessoa> [n=8]   -> lista as URLs de busca (nome + sufixos de banco_novo\_ig_palavras.json); abrir uma por vez no Chrome (esperar ~8 s carregar)
  2) python ferramentas\ig_busca.py js                    -> trecho JS p/ rodar na aba (javascript_tool): rola e devolve os IDs (/p/ ou /reel/)
  3) python ferramentas\ig_busca.py baixar <pessoa> <id1> <id2> ...   (ou --arquivo ids.txt)  -> tira IDs ja baixados (banco_novo\_ig_ids.txt), monta URLs e roda baixa_ig.py (PORVID=1: 1 take/fonte, dedup)
  4) python ferramentas\ig_busca.py status <pessoa>       -> takes e fontes distintas da pasta
Regras: identidade = a BUSCA (conferir miniaturas: se vier outra pessoa misturada, trocar a palavra, ex. 'kassio nunes marques' em vez de 'nunes marques stf'; depois de baixar, olhar quadros e tirar o que nao for ela, com para_lixo/ordem do usuario). banco_novo = sagrado. Sem login/senha; yt-dlp em posts publicos. Pasta ruim? Ver _ig_palavras.json (obs)."""
import os, sys, json, re, glob, subprocess, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
CFG = json.load(open('banco_novo/_ig_palavras.json', encoding='utf-8')); LED = 'banco_novo/_ig_ids.txt'
JS = '''const s=new Set();for(let i=0;i<25;i++){document.querySelectorAll('a[href*="/reel/"],a[href*="/p/"]').forEach(a=>{const t=a.href.split('?')[0].split('/');const k=Math.max(t.indexOf('p'),t.indexOf('reel'));if(k>0)s.add(t[k+1])});window.scrollTo(0,document.body.scrollHeight);await new Promise(r=>setTimeout(r,900));}[...s].slice(0,80).join(' ')'''
def feitos(): return set(open(LED, encoding='utf-8').read().split()) if os.path.exists(LED) else set()
def termos(p):
    c = CFG['pessoas'].get(p) or {'nome': p.replace('_', ' '), 'tema': 'politico_br'}
    suf = CFG['_sufixos_por_tema'].get(c['tema'], []) + [x for x in CFG['_sufixos_gerais'] if x not in CFG['_sufixos_por_tema'].get(c['tema'], [])]
    return [(c['nome'] + ' ' + x).strip() for x in suf], c
a = sys.argv[1:]
if not a or a[0] not in ('urls', 'js', 'baixar', 'status'): print(__doc__); sys.exit()
if a[0] == 'js': print(JS)
elif a[0] == 'urls':
    t, c = termos(a[1]); n = int(a[2]) if len(a) > 2 else 8
    if c.get('obs'): print('OBS:', c['obs'])
    for q in t[:n]: print('https://www.instagram.com/explore/search/keyword/?q=' + urllib.parse.quote(q))
elif a[0] == 'baixar':
    p = a[1]; ids = a[2:]
    if ids and ids[0] == '--arquivo': ids = open(ids[1], encoding='utf-8').read().split()
    ids = [re.sub(r'.*/(?:p|reel)/([^/?]+).*', r'\1', i) for i in ids]; ja = feitos(); novos = [i for i in dict.fromkeys(ids) if i not in ja]
    print(f'{len(ids)} ids, {len(ids) - len(novos)} ja baixados, {len(novos)} novos')
    if novos:
        os.makedirs('extrair/_trabalho/ig', exist_ok=True); arq = f'extrair/_trabalho/ig/{p}_busca_{len(ja)}.txt'
        open(arq, 'w', encoding='utf-8').write('\n'.join(f'https://www.instagram.com/p/{i}/' for i in novos) + '\n')
        open(LED, 'a', encoding='utf-8').write('\n'.join(novos) + '\n')
        py = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
        subprocess.run([py, 'ferramentas/baixa_ig.py', p, '--arquivo', arq], env={**os.environ, 'PORVID': '1', 'PYTHONIOENCODING': 'utf-8'})
elif a[0] == 'status':
    fs = [f for f in glob.glob(f'banco_novo/{a[1]}/*.mp4') if '_zi' not in f]
    print(a[1], len(fs), 'takes', len({re.sub(r'_\d+\.mp4$', '', os.path.basename(f)) for f in fs}), 'fontes')
