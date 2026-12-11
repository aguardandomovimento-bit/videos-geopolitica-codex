r"""(usuario 19/11) LOTE DE N VIDEOS no modelo PADRAO, um apos o outro, cada um entregue em G:\Meu Drive\Depuração (avaliacao do usuario no dia seguinte). Audio usado -> _lixo (+hash). Log: extrair\_trabalho\lote_dep\LOG.csv
uso (venv-whisper): python ferramentas\lote_depuracao.py [N=50]   (retoma sozinho: pula audio ja usado)"""
import os, sys, re, csv, json, glob, time, shutil, hashlib, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
N = int(sys.argv[1]) if len(sys.argv) > 1 else 50; PY = sys.executable; DEP = r'G:\Meu Drive\Depuração'; LD = 'extrair/_trabalho/lote_dep'; os.makedirs(LD, exist_ok=True); LOG = f'{LD}/LOG.csv'
ALIAS = {'lula': ['lula'], 'bolsonaro': ['bolsonaro', 'jair'], 'flavio': ['flávio', 'flavio'], 'trump': ['trump'], 'moraes': ['moraes'], 'tarcisio': ['tarcísio', 'tarcisio'], 'alckmin': ['alckmin', 'alcmin'], 'dilma': ['dilma'], 'putin': ['putin'], 'davi': ['alcolumbre', 'alcoumbre', 'davi'], 'moro': ['moro'], 'nikolas': ['nikolas'], 'michele': ['michelle', 'michele'], 'obama': ['obama'], 'maduro': ['maduro']}
DIREITA = {'bolsonaro', 'flavio', 'tarcisio', 'michele', 'nikolas', 'moro', 'davi'}
TIT = ['Atencao total|agora', 'Reviravolta|em Brasilia', 'O recado dele|foi claro', 'Ninguem esperava|esse lance', 'A virada|que mudou tudo', 'Bastidor quente|em Brasilia', 'Olha o que|ele disse', 'A decisao|que pegou geral', 'Isso muda|o jogo', 'Clima pesado|no Congresso', 'Surpresa total|na politica', 'O poder|esta em jogo']
def md5(f): return hashlib.md5(open(f, 'rb').read()).hexdigest()
def usados(): return {r['md5'] for r in csv.DictReader(open('PASSAGEM_DA_FAIXA/AUDIOS_USADOS_HASH.csv', encoding='utf-8'))}
def texto(n):
    try: return ' '.join(s['t'] for s in json.load(open(f'extrair/_audio/real{n}.json', encoding='utf-8'))['segs']).lower()
    except Exception: return ''
TOPICO = {'moraes': ['supremo', 'stf', 'ministro'], 'davi': ['senado', 'senador'], 'lula': ['governo', 'planalto', 'presidente', 'petista'], 'trump': ['estados unidos', 'americano', 'casa branca'], 'putin': ['russia', 'rússia', 'ucrânia'], 'maduro': ['venezuela'], 'tarcisio': ['são paulo'], 'bolsonaro': ['direita', 'oposição']}
def pessoa(t):
    c = {p: sum(t.count(a) for a in al) + 0.5 * sum(t.count(a) for a in TOPICO.get(p, [])) for p, al in ALIAS.items()}; p = max(c, key=c.get); mc = float(os.environ.get('MINC', '2')); return (p, c[p]) if c[p] >= mc else ((('lula', 0) if os.environ.get('FALLBACK') == '1' else (None, 0)))
def dur(f):
    try: return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())
    except Exception: return 0
def run(cmd, out, env=None):
    e = dict(os.environ); e.update(env or {})
    with open(out, 'w', encoding='utf-8') as fo: return subprocess.run(cmd, stdout=fo, stderr=subprocess.STDOUT, env=e).returncode
cands = []
for r in csv.DictReader(open('PASSAGEM_DA_FAIXA/BANCO_AUDIOS_LIVRES_19-11.csv', encoding='utf-8-sig'), delimiter=';'):
    if r['situacao'] == 'PRONTO': cands.append(r['realN'])
feitos = 0; k = 0
if not os.path.exists(LOG): open(LOG, 'w', encoding='utf-8').write('realN;pessoa;adversario;titulo;dur_s;minutos;flags;arquivo\n')
feitos = sum(1 for _ in open(LOG, encoding='utf-8')) - 1
FALHOS = {l.split(';')[0] for l in open(LOG, encoding='utf-8') if 'FALHOU_MONTAGEM' in l}
for n in cands:
    if feitos >= N: break
    f = f'audios/real{n}.mp3'
    if not os.path.exists(f) or md5(f) in usados() or n in FALHOS: continue
    t = texto(n); p, c = pessoa(t)
    if not p: continue
    adv = 'lula' if (p in DIREITA or p in ('trump', 'obama', 'maduro')) else 'bolsonaro'
    if p == 'putin': adv = 'trump'
    tit = TIT[k % len(TIT)]; k += 1; t0 = time.time(); fl = []
    run([PY, 'ferramentas/montar_personagem.py', f'real{n}', p], f'{LD}/m{n}.out', {'FORCE': '1', 'HOOK_TOPVID': '1', 'ANT_H': adv, 'CAPA_TITULO': tit})
    mo = open(f'{LD}/m{n}.out', encoding='utf-8', errors='ignore').read()
    if 'INTRO OK' not in mo: fl.append('SEM_INTRO')
    if 'SUJA' in mo: fl.append('PASTA_SUJA')
    v = f'extrair/postar/v3_real{n}.mp4'
    if not os.path.exists(v): print(n, 'sem video', fl, flush=True); open(LOG, 'a', encoding='utf-8').write(f'{n};{p};{adv};{tit};0;0;FALHOU_MONTAGEM {" ".join(fl)};\n'); continue
    run([PY, 'ferramentas/finaliza.py', str(n)], f'{LD}/f{n}.out'); run([PY, 'ferramentas/sfx_pos.py', f'real{n}'], f'{LD}/s{n}.out'); run([PY, 'ferramentas/checklist_video.py', f'real{n}'], f'{LD}/c{n}.out')
    co = open(f'{LD}/c{n}.out', encoding='utf-8', errors='ignore').read(); m = re.search(r'FALHA ([A-Z0-9,]+)', co)
    if m: fl.append('FALHA_' + m.group(1).replace(',', '+'))
    d = dur(v)
    if d < 61: fl.append('CURTO')
    nome = f'real{n}_{p}.mp4'
    try: os.makedirs(DEP, exist_ok=True); shutil.copy(v, os.path.join(DEP, nome))
    except Exception as e: fl.append('ERRO_COPIA'); print('erro copia', e, flush=True)
    open(LOG, 'a', encoding='utf-8').write(f'{n};{p};{adv};{tit.replace("|", " / ")};{d:.1f};{(time.time() - t0) / 60:.1f};{" ".join(fl) or "ok"};{nome}\n')
    h = md5(f); open('PASSAGEM_DA_FAIXA/AUDIOS_USADOS_HASH.csv', 'a', encoding='utf-8').write(f'{n},{h},usado,19/11\n')
    # (usuario 19/11 madrugada: 'nao apague nada'): audio/fonte NAO vao ao lixo; so o hash fica registrado p/ nao repetir
    feitos += 1; print(f'[{feitos}/{N}] real{n} {p} x {adv} {d:.1f}s {(time.time() - t0) / 60:.1f}min {" ".join(fl) or "ok"}', flush=True)
print('LOTE FIM', feitos, flush=True)
