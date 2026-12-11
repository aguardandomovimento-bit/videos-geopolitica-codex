r"""FUNCIONARIOS (Aviaozinho/Contencao/Gerente na pratica; usuario 18/11): painel UNICO p/ Claude Code E Codex. Rodar ao nascer, apos cada postagem e (--loop) a cada 2 min durante postagem (lanca_bloco sobe o loop).
Mostra: celulares ligados, guarda de inatividade viva, PAUSA pendente, VISAO_PENDENTE, POS_POSTAGEM_PENDENTE (perguntas ao usuario) e processos de postagem. Sobe a guarda se faltar.
uso: python ferramentas\funcionarios.py [--loop]   (loop sai sozinho 10 min depois de acabar a postagem)"""
import os, sys, subprocess, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0, 'ferramentas')
T = os.path.join(R, 'extrair', '_trabalho')
CMD = "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'bloco_run|lanca_bloco|gerente_vigia|guarda_inativo|rajada' -and $_.CommandLine -notmatch 'Get-CimInstance|funcionarios' } | ForEach-Object { ($_.CommandLine -split ' ' | Select-Object -Last 2) -join ' ' }"
def painel():
    ps = subprocess.run(['powershell', '-NoProfile', '-Command', CMD], capture_output=True, text=True).stdout
    guarda = 'guarda_inativo' in ps
    if not guarda: subprocess.Popen([sys.executable, os.path.join('ferramentas', 'guarda_inativo.py')], creationflags=0x08000000); print('GUARDA: estava parada -> subi agora')
    n_post = len([l for l in ps.split('\n') if l.strip() and 'guarda_inativo' not in l])
    try:
        import celular as c
        lig = [n for n, p in c.PERFIS.items() if c.status(p) == 4]
        print(time.strftime('%H:%M:%S'), 'CELULARES LIGADOS:', ', '.join(lig) or 'nenhum')
        _pj = os.path.join(c.VIGIA, 'PAUSA.json')
        print('PAUSA PENDENTE:', 'SIM (responder em <1 min: pausa_code.py retomar)' if os.path.exists(_pj) and time.time() - os.path.getmtime(_pj) < 300 else 'nao')
    except Exception as e: print('aviso MoreLogin:', e)
    print('GUARDA 3 min:', 'viva' if guarda else 'subida agora')
    for nome, msg in (('VISAO_PENDENTE.txt', 'VISAO: celular foi desligado pela guarda -> rodar protocolo VISAO e seguir cronograma'), ('POS_POSTAGEM_PENDENTE.txt', 'POS-POSTAGEM: perguntar ao usuario (apagar Drive/PDA? Facebook? views/flag)')):
        f = os.path.join(T, nome)
        if os.path.exists(f) and os.path.getsize(f): print(msg + ':\n  ' + open(f, encoding='utf-8').read().strip().replace('\n', '\n  ')[-900:])
    try: print(subprocess.run([sys.executable, os.path.join('ferramentas', 'confirma_postagem.py')], capture_output=True, text=True).stdout.strip())
    except Exception: pass
    print('PROCESSOS DE POSTAGEM:', n_post, flush=True)
    return n_post
if '--loop' in sys.argv:
    vazio = 0
    while vazio < 5:   # 5 ciclos sem postagem (10 min) = encerra
        n = painel(); vazio = vazio + 1 if n == 0 else 0; time.sleep(120)
else: painel()
