r"""LIMPA POSTADO (PRISMA 13/11, ordem do usuario: video postado sai da maquina E do Drive). Move (reversivel) para _lixo\postados_<dd-mm>:
master extrair\postar\v3_realN.mp4, copias em G:\Meu Drive\{aprovados,PDA,contas\*}, copias 720p do projeto. NAO mexe em arquivos FACEBOOK_* nem em clipes/bancos.
uso: python ferramentas\limpa_postado.py 220 221 [--facebook-ok]   (so os numeros que o usuario confirmou como postados)"""
import os, sys, glob, re, time, shutil
R = r'C:\Users\namor\videos-geopolitica'; os.chdir(R); D = r'G:\Meu Drive'; dia = time.strftime('%d-%m'); dst = os.path.join('_lixo', 'postados_' + dia); os.makedirs(dst, exist_ok=True)
for n in [a for a in sys.argv[1:] if a.isdigit()]:
    pad = re.compile(rf'(^|[_\-]){'real'}{n}([_.]|$)')
    cand = [f'extrair/postar/v3_real{n}.mp4'] + glob.glob(f'extrair/postar/_pda_720p_aprovados/*real{n}[_.]*') + glob.glob(f'extrair/postar/*real{n}.mp4')
    for sub in ('aprovados', 'PDA', 'aprovados/_pda_720p') + tuple('contas/' + os.path.basename(c) for c in glob.glob(D + '/contas/*')): cand += glob.glob(f'{D}/{sub}/*real{n}[_.]*')
    feitos = []
    for f in dict.fromkeys(cand):
        b = os.path.basename(f)
        if b.upper().startswith('FACEBOOK_') or not os.path.isfile(f): continue
        d = os.path.join(dst, os.path.basename(os.path.dirname(f)) + '__' + b)
        try: shutil.move(f, d); feitos.append(os.path.relpath(f, R) if not f.startswith(D) else f.replace(D, 'Drive'))
        except Exception as e: print('aviso', f, e)
    print(f'real{n}: movidos {len(feitos)}:', ' | '.join(feitos) or '(nada encontrado)')
