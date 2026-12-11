r"""(12/11 noite, Opus, ordem do usuario) CONSERTO NA FOLHA SEM REMONTAR: troca 1+ takes do video e refaz SO o encode (~30 s) + QC.
uso: ferramentas\.venv-whisper\Scripts\python.exe ferramentas\troca_take.py realN T1[=arquivo] [T2[=arquivo] ...]
  T = segundo do take na folha (ex.: 10.7). Sem '=arquivo': escolhe AUTOMATICO outro take da MESMA pasta, nao usado no video
  nem na janela (usados_janela), de outra origem. Precisa extrair\_trabalho\mapas_realN\_cmd.json (gerado pelo montar_mapas.py).
Nao conta como rodada (regra 40): e o conserto da folha (regra 48)."""
import os as _o18; [_o18.environ.setdefault(_k, '1') for _k in ('ORDEM_USUARIO', 'FORCA_RATEIO', 'FORCA_REGRAS', 'ORDEM_PORTAO')]   # (usuario 18/11) NENHUM bloqueio automatico: so o USUARIO trava video; travas viram avisos
import os, sys, re, json, glob, random, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
nome = sys.argv[1]; W = os.path.abspath(f'extrair/_trabalho/mapas_{nome}')
J = json.load(open(os.path.join(W, '_cmd.json'), encoding='utf-8')); cmd, evs = J['cmd'], J['evs']
usados = {os.path.basename(e['f']) for e in evs if e['f']}
try: usados |= {l.split('|')[0] for l in open('extrair/usados_janela.txt', encoding='utf-8', errors='ignore').read().split(chr(10)) if '|' in l}
except Exception: pass
orig = lambda f: (re.match(r'^(.*?)_([A-Za-z0-9\-]{6,})_\d+(?:_zi)?\.mp4$', os.path.basename(f)) or [None, None, os.path.basename(f)[:-9]])[2]
_ou = {orig(e['f']) for e in evs if e['f']}
rng = random.Random(); import time
# REGRA 49 (usuario 12/11 noite): o Code MOSTRA a lista de erros da folha e ESPERA 3 MIN o usuario confirmar o que e erro; sem resposta, conserta o que julgar erro
_CF = f'extrair/_trabalho/confirmar_{nome}.txt'
if os.path.exists(_CF) and os.environ.get('ORDEM_USUARIO') != '1':
    _rest = float(open(_CF).read().split()[0]) - time.time()
    if _rest > 0: print(f'BLOQUEADO (REGRA 49): faltam {_rest:.0f} s do prazo de 3 min p/ o usuario confirmar os erros da folha. Usuario confirmou? rode com ORDEM_USUARIO=1'); sys.exit(9)
# (usuario 12/11 noite) ao apresentar a folha e AJUSTAR: +3 MIN ADICIONAIS alem do prazo de confirmacao; passou = registra estouro
if os.path.exists(_CF):
    _lim = float(open(_CF).read().split()[0]) + 180
    if time.time() > _lim: print(f'[AJUSTE] ESTOUROU os 3 min adicionais de ajuste da folha em {time.time() - _lim:.0f} s'); open('extrair/_placar_tempo.csv', 'a', encoding='utf-8').write(f"{time.strftime('%d/%m/%Y %H:%M')},{nome},ajuste,+{time.time() - _lim:.0f}s,AJUSTE_ESTOUROU,,N" + chr(10))
    else: print(f'[AJUSTE] dentro dos 3 min adicionais (restam {_lim - time.time():.0f} s)')
_FR = time.time() - 24 * 3600
fresco = lambda f: f and os.path.exists(f) and os.path.getmtime(f) >= _FR
_pasta = lambda f: os.path.basename(os.path.dirname(f))
for arg in sys.argv[2:]:
    t, _, novo = arg.partition('='); t = float(t)
    e = min((x for x in evs if x['f']), key=lambda x: abs(x['s'] - t))
    if abs(e['s'] - t) > 1.0: print(f'{t}: nenhum take perto'); continue
    velho = e['f']
    if not novo:
        cand = [f for f in glob.glob(os.path.join(os.path.dirname(velho), '*.mp4')) if os.path.basename(f) not in usados and orig(f) not in _ou]
        cand = [f for f in cand if f.endswith('_zi.mp4') == velho.endswith('_zi.mp4')] or cand
        if not cand: print(f'{t}: sem substituto na pasta {os.path.dirname(velho)}; passe =arquivo'); continue
        rng.shuffle(cand); _p = os.path.basename(os.path.dirname(velho))
        if os.path.isdir(f'banco_novo/_fotos/{_p}/_raw') and not velho.endswith('_zi.mp4'):   # pessoa: o substituto TEM que ser ela (rosto_id so aqui, no conserto; regra 47 tirou da montagem)
            sys.path.insert(0, 'ferramentas'); import rosto_id as _ri
            cand = [f for f in cand[:40] if _ri.e_a_pessoa(_p, f) and _ri.nitido(f)] or cand
        cand.sort(key=lambda f: not fresco(f))   # REGRA 42: prefere take NOVO (cota de novos nao cai no conserto)
        novo = cand[0]
    novo = os.path.abspath(novo); n = 0
    for i, a in enumerate(cmd):
        if a == velho and cmd[i - 1] == '-i': cmd[i] = novo; n += 1
    if _pasta(velho) != _pasta(novo) and os.path.isdir(f'banco_novo/_fotos/{_pasta(velho)}'): print(f'  AVISO sincronia: {t}s era {_pasta(velho)} e virou {_pasta(novo)}')
    e['f'] = novo; usados.add(os.path.basename(novo)); _ou.add(orig(novo))
    print(f'{t}: {os.path.basename(velho)} -> {os.path.basename(novo)} ({n} entrada)')
json.dump(J, open(os.path.join(W, '_cmd.json'), 'w', encoding='utf-8'))
r = subprocess.run(cmd, cwd=W, capture_output=True, text=True, encoding='utf-8', errors='replace')
if r.returncode: print('ENCODE FALHOU', r.stderr[-800:]); sys.exit(1)
print('OK', J['out'])
open('extrair/usados_janela.txt', 'a', encoding='utf-8').write(''.join(os.path.basename(e['f']) + '|' + str(__import__('time').time()) + chr(10) for e in evs if e['f']))   # novos takes entram na janela
q = subprocess.run([sys.executable, 'ferramentas/qc_video.py', J['out']], capture_output=True, text=True, encoding='utf-8', errors='replace'); print(q.stdout[-1500:])

# CHECKLIST DAS REGRAS APOS O AJUSTE DA FOLHA (usuario 12/11 noite: 'se certifique no ajuste da folha que as regras serao cumpridas')
_fs = [e['f'] for e in evs if e['f']]; _bn = [os.path.basename(f) for f in _fs]
_cat = lambda f: 'foto' if f.endswith('_zi.mp4') else ('pessoa' if os.path.isdir(f'banco_novo/_fotos/{_pasta(f)}') else 'broll')
_nv = {k: sum(1 for f in _fs if fresco(f) and _cat(f) == k) for k in ('pessoa', 'foto', 'broll')}
_op = [(_pasta(f), orig(f)) for f in _fs if _cat(f) == 'pessoa']
_cob = sorted((e['s'], e['s'] + e['d']) for e in evs if e['modo'] == 'full'); _vis = 0.0; _c0 = 0.0
for _a, _b in _cob:
    if _a > _c0: _vis += _a - _c0
    _c0 = max(_c0, _b)
_D = float(re.search(r'([0-9.]+)s,', q.stdout).group(1)) if re.search(r'([0-9.]+)s,', q.stdout) else 0
_vis += max(0.0, _D - _c0)
_fl = len(re.findall(r'FLASH', q.stdout))
_ck = [('DURACAO >= 61 s', _D >= 61, f'{_D:.1f} s'),
       ('NOVOS b-roll >= 2', _nv['broll'] >= 2, _nv['broll']), ('NOVOS fotos >= 2', _nv['foto'] >= 2, _nv['foto']), ('NOVOS personagens >= 4', _nv['pessoa'] >= 4, _nv['pessoa']),
       ('sem take repetido', len(_bn) == len(set(_bn)), len(_bn) - len(set(_bn))), ('1 take por origem (pessoa)', len(_op) == len(set(_op)), len(_op) - len(set(_op))),
       ('ANIMACAO visivel >= 30%', _D and _vis / _D >= 0.30, f'{100 * _vis / max(_D, 1):.0f}%'), ('sem FLASH', _fl == 0, _fl)]
print('CHECKLIST DAS REGRAS (pos-ajuste):'); [print(f"  [{'OK' if ok else 'FALHA'}] {k}: {v}") for k, ok, v in _ck]
if not all(ok for _, ok, _ in _ck): print('  -> FALHA: consertar de novo (troca_take) antes do PDA ou explicar ao usuario')
