r"""(usuario 27/11 16:03) POSTAGEM NO YOUTUBE SHORTS PELO CELULAR MoreLogin (mapeado pelo Frente 27/11 16:06-16:17 no celular fala/Joao Marcelo).
PADRAO = SIMULACAO: faz todo o caminho e PARA ANTES de 'Enviar Shorts' (descarta o rascunho). Postar de verdade so com ORDEM do usuario:
    POSTAR_YT=1 (e legenda+hashtags batidas com ele).
Uso:
    python ferramentas\youtube_celular.py "<Conta>" <realN> "<titulo + #hashtags>"
       -> corta SECO o video longo da conta p/ ~30 s (regra 27/11: YouTube = video longo recortado seco), copia p/ G:\Meu Drive\contas\<pasta>\yt_realN.mp4,
          espera o Drive (SYNC_ESPERA_S, padrao 300 s desde a copia) e faz o caminho no celular.
    ARQ=<nome no Drive> pula o corte (usa o arquivo que ja esta na pasta da conta).
Caminho mapeado (OCR):
    Home > Drive > aba Compartilhado ('Data do compartilhamento') > pasta da conta > (menu de 3 pontos do arquivo, x=1274) > 'Enviar copia'
    > folha de compartilhar: icone 'YouTube' (rotulo y~1033, icone ~28 px acima) > [pop-up 'PERMITIR' acesso a fotos/videos] > editor Shorts: 'Avancar'
    > 'Adicionar detalhes': campo 'Legende seu Shorts' (titulo; hashtags no titulo) > 'Selecionar publico' > 'Nao e conteudo para criancas' > seta voltar (976,365)
    > botao 'Enviar Shorts' (y~1036)  <- SIMULACAO para aqui; descarta: seta voltar (976,365) > 'Descartar'.
Telas extras vistas: 'Mostrar mais' abre Local, Video relacionado, Playlists, Promocao paga, Comunidade (comentarios/remix), Atributos (Uso de IA, Tags) - nao mexemos.
1 celular por vez; desliga no fim (KEEP=1 mantem). Conferencia de tela continua com o Frente (hook a cada 30 s)."""
import os, sys, time, json, subprocess, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c, rajada as r
R = r'C:\Users\namor\videos-geopolitica'; T = os.path.join(R, 'extrair', '_trabalho'); DRIVE = r'G:\Meu Drive'
LOG = os.path.join(T, 'youtube_celular.log')
def log(m):
    print(m, flush=True); open(LOG, 'a', encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S ') + m + '\n')
def clicar_txt(txt, dx=8, dy=5, timeout=60, espera=3):
    x, y = r.esperar_txt(txt, timeout); c.clicar(x + dx, y + dy, espera_mudar=False); time.sleep(espera); return x, y
def permitir_se_pedir():
    p = [(x, y) for t, x, y in r.ocr() if t.strip().upper() == 'PERMITIR']   # exato: 'NAO PERMITIR' fica embaixo e NAO se clica
    if p: c.clicar(p[0][0] + 4, p[0][1] + 4, espera_mudar=False); time.sleep(3); log('pop-up de permissao de midia: PERMITIR'); return True
    return False
def prepara(conta, n):
    """corte SECO de ~30 s do video longo (PDA ou _lixo de postados) -> Drive contas\<pasta>\yt_realN.mp4"""
    import glob
    cfg = json.load(open(os.path.join(R, 'ferramentas', 'contas_postagem.json'), encoding='utf-8'))[conta]
    src = [f for f in glob.glob(os.path.join(DRIVE, 'PDA', f'*real{n}*.mp4')) + glob.glob(os.path.join(DRIVE, 'contas', cfg['pasta'], f'real{n}.mp4')) + glob.glob(os.path.join(DRIVE, 'FACEBOOK_OPINA_PARA_POSTAR', f'*real{n}*.mp4'))]
    if not src: sys.exit(f'video longo de real{n} nao achado (PDA/contas/FACEBOOK_OPINA_PARA_POSTAR)')
    dst = os.path.join(DRIVE, 'contas', cfg['pasta'], f'yt_real{n}.mp4')
    tmp = os.path.join(T, f'yt_real{n}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src[0], '-t', os.environ.get('YT_S', '30'), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', tmp], check=True)
    shutil.copy2(tmp, dst); log(f'corte seco {os.environ.get("YT_S", "30")} s de {os.path.basename(src[0])} -> {dst}')
    return cfg, os.path.basename(dst)
def caminho(cfg, arq, titulo):
    pid = c.PERFIS[cfg['perfil']]; c.ler_texto(c.foto().convert('RGB'))
    c.ligar(pid); log('ligado ' + cfg['perfil']); c.frente(cfg['titulo']); time.sleep(5)
    if not (r.achar('compartilhamento') or r.achar(arq[:10])):
        c.clicar(1131, 1093, espera_mudar=False); time.sleep(3)   # HOME
        x, y = r.esperar_txt('Drive', 90); c.clicar(x + 8, y - 25, espera_mudar=False); time.sleep(6)   # rotulo do app fica abaixo do icone
    f = r.achar(arq[:10])
    if not f:
        if not r.achar('compartilhamento'): clicar_txt('Compartilhado', espera=4)
        p = r.achar(cfg['pasta'])
        if not p: raise c.Parar('pasta %s nao achada no Drive' % cfg['pasta'])
        c.clicar(p[0] + 8, p[1] + 4, espera_mudar=False); time.sleep(4)
        f = r.esperar_txt(arq[:10], 45)
    c.clicar(1274, f[1] + 9, espera_mudar=False); time.sleep(3); log('menu do arquivo ' + arq)
    clicar_txt('Enviarcopia', dx=30, dy=6, timeout=40, espera=6)
    t0 = time.time()
    while True:   # folha de compartilhar: rotulo 'YouTube' (embaixo, y>900)
        yt = [(x, y) for t, x, y in r.ocr() if 'youtube' in t.lower().replace(' ', '') and y > 900]
        if yt: break
        if time.time() - t0 > 60: raise c.Parar('YouTube nao apareceu na folha de compartilhar')
        time.sleep(1.5)
    c.clicar(yt[0][0] + 8, yt[0][1] - 28, espera_mudar=False); log('YouTube escolhido na folha'); time.sleep(12)
    permitir_se_pedir()
    clicar_txt('Avancar', dx=8, dy=3, timeout=90, espera=6); permitir_se_pedir()
    x, y = r.esperar_txt('Legende', 60) if r.achar('Legende') else r.esperar_txt('Titulo', 30)
    c.clicar(1060, y + 3, espera_mudar=False); time.sleep(2)
    _tx = ' '.join(w for w in titulo.split() if not w.startswith('#')); _hs = [w for w in titulo.split() if w.startswith('#')]
    c.digitar((_tx + ' ' if _tx else '') + ' '.join(_hs) + ' '); time.sleep(1.5)
    c.clicar(1046, 1100, espera_mudar=False); time.sleep(2)   # fecha o teclado (botao voltar do Android)
    log('titulo digitado: ' + titulo)
    if not r.achar('Naoeconteudo'):
        clicar_txt('Selecionarpublico', dx=8, dy=3, timeout=20, espera=3)
        x, y = r.esperar_txt('Naoeconteudo', 20); c.clicar(985, y + 3, espera_mudar=False); time.sleep(2)
        c.clicar(976, 365, espera_mudar=False); time.sleep(3)   # seta voltar p/ 'Adicionar detalhes'
    if not r.achar('Naoeconteudo'): raise c.Parar('publico (nao e para criancas) nao ficou marcado')
    e = r.esperar_txt('EnviarShorts', 20); log('PRONTO PARA ENVIAR: titulo + publico ok; botao Enviar Shorts em %s' % (e,))
    return pid, e
if __name__ == '__main__':
    conta, n, titulo = sys.argv[1], sys.argv[2].replace('real', ''), sys.argv[3]
    cfg = json.load(open(os.path.join(R, 'ferramentas', 'contas_postagem.json'), encoding='utf-8'))[conta]
    if os.environ.get('ARQ'): arq = os.environ['ARQ']
    else:
        cfg, arq = prepara(conta, n)
        falta = int(os.environ.get('SYNC_ESPERA_S', '300')); log(f'esperando o Drive sincronizar {falta} s'); time.sleep(falta)
    pid = None
    try:
        pid, e = caminho(cfg, arq, titulo)
        if os.environ.get('POSTAR_YT') == '1':
            c.clicar(e[0] + 8, e[1] + 4, espera_mudar=False); time.sleep(10); log(f'ENVIAR SHORTS clicado: {conta} {arq} | {titulo} (Frente CONSTATA no canal antes de dizer postado)')
        else:
            log('SIMULACAO: NAO enviou. Descartando o rascunho.')
            c.clicar(976, 365, espera_mudar=False); time.sleep(3)
            d = r.achar('Descartar')
            if d: c.clicar(d[0] + 8, d[1] + 4, espera_mudar=False); time.sleep(3)
        log('OK youtube_celular ' + ('POSTAR' if os.environ.get('POSTAR_YT') == '1' else 'SIMULACAO') + f' {conta} {arq}')
    except Exception as ex:
        log(f'FALHA youtube_celular {conta} {arq}: {ex}'); raise
    finally:
        if pid and os.environ.get('KEEP') != '1': c.desligar(pid); log('DESLIGADO ' + cfg['perfil'])
