r"""(13/11 noite) ENTREGA AO PDA de um video pronto e conferido: intro pop (finaliza.py --sem-trilha, 1x so) -> checklist_video + portao_pda -> copia 720p
para G:\Meu Drive\PDA\PILOTO_<NOME>_realN.mp4 (PDA = so VIDEOS). Serve aos DOIS modelos.
uso: python ferramentas\entrega_pda.py realN NOME [realM NOME ...]"""
import os as _o18; [_o18.environ.setdefault(_k, '1') for _k in ('ORDEM_USUARIO', 'FORCA_RATEIO', 'FORCA_REGRAS', 'ORDEM_PORTAO')]   # (usuario 18/11) NENHUM bloqueio automatico: so o USUARIO trava video; travas viram avisos
import os, sys, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = sys.executable; a = sys.argv[1:]
for nome, rot in zip(a[::2], a[1::2]):
    nome = nome if nome.startswith('real') else 'real' + nome; n = nome[4:]; flag = f'extrair/_trabalho/finalizado_{nome}.txt'
    if not os.path.exists(flag):
        subprocess.run([PY, 'ferramentas/reforca_trilha.py', n], capture_output=True, text=True)   # trilha 0,35 -> ~0,5 (nivel dos aprovados)
        r = subprocess.run([PY, 'ferramentas/finaliza.py', '--sem-trilha', n], capture_output=True, text=True)
        if 'FALHOU' in r.stdout or r.returncode: print(nome, 'FINALIZA FALHOU', r.stdout[-300:], r.stderr[-300:]); continue
        open(flag, 'w').write(r.stdout)
    g = subprocess.run([PY, 'ferramentas/portao_pda.py', nome], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if g.returncode: print(g.stdout); print(nome, 'BLOQUEADO PELO PORTAO (nao foi ao PDA)'); continue
    src = f'extrair/postar/v3_{nome}.mp4'; pd = f'G:/Meu Drive/PDA/PILOTO_{rot}_{nome}.mp4'
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-vf', 'scale=720:1280', '-c:v', 'libx264', '-crf', '26', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', pd], capture_output=True)
    print(nome, 'NO PDA ->', pd if not r.returncode and os.path.exists(pd) else 'FALHOU a copia')
    if not r.returncode and os.path.exists(pd): open('extrair/_trabalho/pda_pendentes.txt', 'a', encoding='utf-8').write(n + '\n')   # GARI (ferramentas\gari.py) limpa estes
    if not r.returncode and os.path.exists(pd):   # (usuario 15/11) VIDEO TERMINOU => SUGERIR 3 HASHTAGS pelas diretrizes (hashtags_bloco.py: pessoa mais citada ainda nao usada + 2 da lista do usuario; sem cidade). Grava textos\realN_postar.txt
        h = subprocess.run([PY, 'ferramentas/hashtags_bloco.py', nome], capture_output=True, text=True, encoding='utf-8', errors='replace')
        print('   HASHTAGS SUGERIDAS:', (h.stdout or h.stderr).strip()[-300:])
    if not r.returncode and os.path.exists(pd) and os.environ.get('REVISAO') != '1':   # REVISAO=1: foi ao PDA so p/ o usuario revisar (nao sai da maquina). (usuario 14/11 noite) FOI AO PDA APROVADO = SAI DA MAQUINA (master local + copias; audio-fonte do Drive). Fica so a copia do PDA.
        subprocess.run([PY, 'ferramentas/sai_da_maquina.py', n])
    al = [l.strip() for l in g.stdout.splitlines() if '[alerta]' in l]
    if al: print('   alertas:', ' | '.join(x.replace('[alerta] ', '') for x in al)[:600])
