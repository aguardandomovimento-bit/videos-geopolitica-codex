r"""(usuario 28/11 01:18) POSTAGEM NO FACEBOOK PELO CELULAR MoreLogin (mapeado pelo Frente 28/11 01:18-01:44 no celular brasil/Limeira, conta FB Debora Coelho).
Molde = youtube_celular.py. PADRAO = SIMULACAO: faz todo o caminho e PARA ANTES de 'Postar' (descarta o rascunho). Postar de verdade so com ORDEM do usuario:
    POSTAR_FB=1 (e legenda+hashtags batidas com ele).
Uso:
    python ferramentas\facebook_celular.py "<Conta>" <realN> "<legenda + #hashtags>"
       -> corta SECO o video longo da conta p/ 56 s (regra 27/11: Facebook = corte seco de 56 s do longo do TikTok), copia p/ G:\Meu Drive\contas\<pasta>\fb_realN.mp4,
          espera o Drive (SYNC_ESPERA_S, padrao 300 s) e faz o caminho no celular.
    ARQ=<nome no Drive> pula o corte (usa o arquivo que ja esta na pasta da conta / no Compartilhado).
Caminho mapeado (OCR, coordenadas de tela; celular x+962 y+330):
    Home > Drive > aba Compartilhado > pasta da conta > menu 3 pontos do arquivo (x=1274) > 'Enviar copia'
    > folha de compartilhar: 3 icones Facebook com sublegenda 'Feed' / 'Seu story' / 'Seus grupos' (y~1050; icone ~42 px acima) -> 'Feed'
    > (Drive baixa o video ~20-40 s) > 'Novo post': campo 'No que voce esta pensando?' (legenda+hashtags) > 'Avancar' (1222,1034)
    > tela final: 'Escolher o publico' (Amigos | Amigos Proximos | Publico, y~901) -> PUBLICO; 'Compartilhar tambem no...', 'Rotulo de IA'; botao 'Postar' (y~1041)
    <- SIMULACAO para aqui; descarta: voltar (1046,1100) ate 'Descartar alteracoes?' > 'DESCARTAR'.
Outras telas mapeadas (28/11): barra do topo: menu (977,362) | '+' (1175,362: Post, Story, Reel, Live, Nota) | pesquisa (1215,362);
    abas y=397: inicio 985, Reels 1040, Grupos 1150, menu 1205 (Criar Pagina do Facebook: 'Criar uma nova Pagina' > Avancar > 'Nome da Pagina').
    Reel pelo '+' pede acesso a fotos (Permitir > PERMITIR TUDO); a galeria do celular fica vazia -> por isso o caminho e pelo Drive.
    Conta nova: onboarding (foto perfil, cidade, escola, empresa, relacionamento, capa) = 'Pular' (1040,1038) ate 'Tudo pronto!'.
Pendente (orientacao do usuario): postar como PAGINA (trocar perfil -> pagina) e Business Suite.
1 celular por vez; desliga no fim (KEEP=1 mantem). Conferencia de tela continua com o Frente (hook a cada 30 s)."""
import os, sys, time, json, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c, rajada as r
R = r'C:\Users\namor\videos-geopolitica'; T = os.path.join(R, 'extrair', '_trabalho'); DRIVE = r'G:\Meu Drive'
LOG = os.path.join(T, 'facebook_celular.log')
def log(m):
    print(m, flush=True); open(LOG, 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S ') + m + '\n')
def clicar_txt(txt, dx=8, dy=5, timeout=60, espera=3):
    x, y = r.esperar_txt(txt, timeout); c.clicar(x + dx, y + dy, espera_mudar=False); time.sleep(espera); return x, y
def permitir_se_pedir():
    for t, x, y in r.ocr():
        if t.strip().upper() in ('PERMITIR', 'PERMITIR TUDO', 'PERMITIRTUDO'):   # exato: 'NAO PERMITIR' nunca
            c.clicar(x + 4, y + 4, espera_mudar=False); time.sleep(3); log('pop-up de permissao: ' + t); return True
    return False
def prepara(conta, n):
    r"""corte SECO de 56 s do video longo (PDA, contas ou FACEBOOK_OPINA_PARA_POSTAR) -> Drive contas\<pasta>\fb_realN.mp4"""
    import glob
    cfg = json.load(open(os.path.join(R, 'ferramentas', 'contas_postagem.json'), encoding='utf-8'))[conta]
    src = glob.glob(os.path.join(DRIVE, 'PDA', f'*real{n}*.mp4')) + glob.glob(os.path.join(DRIVE, 'contas', cfg['pasta'], f'real{n}.mp4')) + glob.glob(os.path.join(DRIVE, 'FACEBOOK_OPINA_PARA_POSTAR', f'*real{n}*.mp4'))
    if not src: sys.exit(f'video longo de real{n} nao achado (PDA/contas/FACEBOOK_OPINA_PARA_POSTAR)')
    dst = os.path.join(DRIVE, 'contas', cfg['pasta'], f'fb_real{n}.mp4'); tmp = os.path.join(T, f'fb_real{n}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src[0], '-t', os.environ.get('FB_S', '56'), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', tmp], check=True)
    shutil.copy2(tmp, dst); log(f'corte seco {os.environ.get("FB_S", "56")} s de {os.path.basename(src[0])} -> {dst}')
    return cfg, os.path.basename(dst)
def caminho(cfg, arq, legenda):
    pid = c.PERFIS[cfg['perfil']]; c.ler_texto(c.foto().convert('RGB'))
    c.ligar(pid); log('ligado ' + cfg['perfil']); c.frente(cfg['titulo']); time.sleep(5)
    if not (r.achar('compartilhamento') or r.achar(arq[:10])):
        c.clicar(1131, 1093, espera_mudar=False); time.sleep(3)   # HOME
        x, y = r.esperar_txt('Drive', 90); c.clicar(x + 8, y - 25, espera_mudar=False); time.sleep(6)   # rotulo do app fica abaixo do icone
    f = r.achar(arq[:10])
    if not f:
        if not r.achar('compartilhamento'): clicar_txt('Compartilhado', espera=4)
        f = r.achar(arq[:10])
        if not f:
            p = r.achar(cfg['pasta'])
            if not p: raise c.Parar('pasta %s nao achada no Drive' % cfg['pasta'])
            c.clicar(p[0] + 8, p[1] + 4, espera_mudar=False); time.sleep(4)
            f = r.esperar_txt(arq[:10], 45)
    c.clicar(1274, f[1] + 9, espera_mudar=False); time.sleep(3); log('menu do arquivo ' + arq)
    clicar_txt('Enviarcopia', dx=30, dy=6, timeout=40, espera=6)
    t0 = time.time()
    while True:   # folha de compartilhar: sublegenda 'Feed' embaixo do icone Facebook
        fd = [(x, y) for t, x, y in r.ocr() if t.strip().lower() == 'feed' and y > 900]
        if fd: break
        if time.time() - t0 > 60: raise c.Parar("Facebook 'Feed' nao apareceu na folha de compartilhar")
        time.sleep(1.5)
    c.clicar(fd[0][0] + 4, fd[0][1] - 42, espera_mudar=False); log('Facebook Feed escolhido na folha')
    t0 = time.time()
    while not r.achar('Novopost'):   # Drive baixa o video antes de abrir o Facebook
        permitir_se_pedir()
        if time.time() - t0 > 180: raise c.Parar("tela 'Novo post' do Facebook nao abriu")
        time.sleep(4)
    x, y = r.esperar_txt('pensando', 30); c.clicar(x + 20, y + 4, espera_mudar=False); time.sleep(2)
    c.digitar(legenda + ' '); time.sleep(1.5)
    c.clicar(1046, 1100, espera_mudar=False); time.sleep(2)   # fecha o teclado (voltar do Android)
    log('legenda digitada: ' + legenda)
    clicar_txt('Avancar', dx=8, dy=3, timeout=30, espera=4)
    r.esperar_txt('Escolheropublico', 30)
    p = [(x, y) for t, x, y in r.ocr() if t.lower().startswith('publi') and 850 < y < 950]
    if p: c.clicar(p[0][0] + 6, p[0][1] + 3, espera_mudar=False); time.sleep(2); log('publico: Publico')
    else: log('AVISO: botao Publico nao achado (fica o padrao)')
    e = r.esperar_txt('Postar', 20); log('PRONTO PARA POSTAR: legenda + publico ok; botao Postar em %s' % (e,))
    return pid, e
if __name__ == '__main__':
    conta, n, legenda = sys.argv[1], sys.argv[2].replace('real', ''), sys.argv[3]
    cfg = json.load(open(os.path.join(R, 'ferramentas', 'contas_postagem.json'), encoding='utf-8'))[conta]
    if os.environ.get('ARQ'): arq = os.environ['ARQ']
    else:
        cfg, arq = prepara(conta, n)
        falta = int(os.environ.get('SYNC_ESPERA_S', '300')); log(f'esperando o Drive sincronizar {falta} s'); time.sleep(falta)
    pid = None
    try:
        pid, e = caminho(cfg, arq, legenda)
        if os.environ.get('POSTAR_FB') == '1':
            c.clicar(e[0] + 8, e[1] + 4, espera_mudar=False); time.sleep(10); log(f'POSTAR clicado: {conta} {arq} | {legenda} (Frente CONSTATA no perfil antes de dizer postado)')
        else:
            log('SIMULACAO: NAO postou. Descartando o rascunho.')
            for _ in range(5):   # (28/11 teste) o dialogo 'Descartar alteracoes?' demora: checar ANTES de cada voltar (senao o voltar fecha o dialogo)
                d = next(((x, y) for t, x, y in r.ocr() if t.strip().upper() == 'DESCARTAR'), None)   # exato: 'Descartar alteracoes?' e o titulo, nao o botao
                if d: c.clicar(d[0] + 8, d[1] + 4, espera_mudar=False); time.sleep(3); log('rascunho descartado'); break
                c.clicar(1046, 1100, espera_mudar=False); time.sleep(4)
            if not r.achar('Drive'): log('AVISO: confirmar na tela que o rascunho foi descartado')
        log('OK facebook_celular ' + ('POSTAR' if os.environ.get('POSTAR_FB') == '1' else 'SIMULACAO') + f' {conta} {arq}')
    except Exception as ex:
        log(f'FALHA facebook_celular {conta} {arq}: {ex}'); raise
    finally:
        if pid and os.environ.get('KEEP') != '1': c.desligar(pid); log('DESLIGADO ' + cfg['perfil'])
