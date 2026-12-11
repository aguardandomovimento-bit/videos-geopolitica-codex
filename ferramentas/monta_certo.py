"""(HORIZONTE 12/11) UNICO jeito de montar piloto mapas: python ferramentas/monta_certo.py realN NOME_PILOTO
Fluxo: PREFLIGHT barato (sem renderizar) escalando recursos ate as regras de trava_regras.py passarem; so entao renderiza UMA vez.
Nada de montar para depois descobrir o erro. Se nenhuma tentativa passar, NAO renderiza e informa o motivo (banco insuficiente = ampliar banco)."""
import os as _o18; [_o18.environ.setdefault(_k, '1') for _k in ('ORDEM_USUARIO', 'FORCA_RATEIO', 'FORCA_REGRAS', 'ORDEM_PORTAO')]   # (usuario 18/11) NENHUM bloqueio automatico: so o USUARIO trava video; travas viram avisos
import os, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = sys.executable; nome, piloto = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else '')
base = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'ANIMD': os.environ.get('ANIMD', '4'), 'ANIMGAP': os.environ.get('ANIMGAP', '3.5'), 'MAXT': os.environ.get('MAXT', '2.0')}
niveis = [dict(LEGADO_MAX='3', ORIG_MAX='2', PESSOA_ORIG='1', PESSOA_DH='12'),   # (12/11 noite, Opus, ordem do usuario: Lula COP 3x no real77) 1 take por origem; cena parecida da mesma pessoa fora
           dict(LEGADO_MAX='5', ORIG_MAX='3', CUT_MIN='450', PESSOA_ORIG='3'), dict(LEGADO_MAX='8', ORIG_MAX='4', CUT_MIN='450', PESSOA_ORIG='4', PESSOA_DH='12'), dict(LEGADO_MAX='8', ORIG_MAX='4', CUT_MIN='350', PESSOA_ORIG='5', PESSOA_DH='10'), dict(LEGADO_MAX='8', ORIG_MAX='4', CUT_MIN='300', HOOK_RANK='1', SEEDOFF='7'), dict(LEGADO_MAX='8', ORIG_MAX='4', CUT_MIN='300', HOOK_RANK='2', SEEDOFF='13', JANELA_H='12')]
args = [PY, '-u', 'ferramentas/montar_mapas.py', nome] + ([piloto] if piloto else [])
ult = ''
if os.environ.get('PREFLIGHT_LOOP') != '1':   # REGRA 48: trava so avisa -> preflight duplicava a selecao (~80-170 s) a toa; monta UMA vez no nivel 0
    print(f'[{nome}] montando direto (regra 48: avisos vao p/ a folha)', flush=True); sys.exit(subprocess.run(args, env={**base, **niveis[0]}).returncode)
for i, n in enumerate(niveis):
    r = subprocess.run(args, env={**base, **n, 'PREFLIGHT': '1'}, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode == 0:
        print(f'[{nome}] preflight ok no nivel {i} {n}; renderizando...', flush=True)
        sys.exit(subprocess.run(args, env={**base, **n}).returncode)
    ult = r.stdout[r.stdout.find('BLOQUEADO'):] if 'BLOQUEADO' in r.stdout else (r.stdout + r.stderr)[-600:]
    open(f'extrair/_trabalho/preflight_{nome}_nivel{i}.log', 'w', encoding='utf-8').write(r.stdout + r.stderr)
    # (12/11 noite, REGRA 39 aplicada pelo Opus com ordem do usuario) FAIL-FAST: niveis so mexem em LEGADO/ORIG/CUT/PESSOA (falta de take);
    # bloqueio ESTRUTURAL (hook, animacao, cards) nao se resolve subindo nivel -> cada nivel custava ~80 s e real200/real202 estouraram 6:30 a toa.
    _estr = [l.strip() for l in ult.splitlines() if l.strip().startswith('- ') and any(k in l for k in ('HOOK', 'ANIMACAO POUCA', 'EXCESSO DE CARDS'))]
    if _estr: print(f'[{nome}] NAO RENDERIZADO (bloqueio ESTRUTURAL no nivel {i}; subir nivel nao resolve; o Code corrige a CAUSA - audio sem lugares p/ mapas = escolher outro audio ou texto proprio): ' + ' | '.join(_estr), flush=True); sys.exit(3)
    print(f'[{nome}] nivel {i} reprovado', flush=True)
print(f'[{nome}] NAO RENDERIZADO: nenhuma configuracao cumpre as regras. Motivos do ultimo nivel:\n{ult}', flush=True); sys.exit(3)
