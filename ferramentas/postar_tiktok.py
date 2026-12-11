r"""Posta vídeos no TikTok (app) ou TikTok Studio pelo celular virtual MoreLogin, numa ÚNICA ligada, com espera por imagem.
uso: python ferramentas\postar_tiktok.py <perfil> <TITULO_JANELA> <jobs.json>
jobs.json = [{"modo":"app"|"studio","arquivo":"00_x.mp4","linha":2,"legenda":"...","tags":"#a #b #c"}, ...]   (linha = posição na pasta do Drive: 1ª linha de arquivo = 485 ... ver LINHA_Y)
Regras: erro/tela inesperada => print em vigia\ERRO_*.png, powerOff e saída 2 (avisar o usuário). Sem prints no chat. Log em G:\Meu Drive\vigia\postar_log.txt"""
import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c

LINHA_Y = {1: 485, 2: 535, 3: 585, 4: 635}
HOME = (1131, 1100); VOLTAR = (1046, 1100)
COMPARTILHADO = (1172, 1042); PASTA = (1050, 523); MENU_X = 1276; ENVIAR_COPIA = (1054, 718)
DESCRICAO = (1070, 403); FECHAR_SHEET = (1276, 573); IA_APP = (1252, 730); IA_STUDIO = (1267, 889)
LOG = os.path.join(c.VIGIA, 'postar_log_' + time.strftime('%H%M%S') + '.txt')   # um log por execucao (evita arquivo travado)


def log(m):
    os.makedirs(c.VIGIA, exist_ok=True)
    open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + m + '\n')


def toca(nome, timeout=40, dx=0, dy=0):
    x, y = c.esperar_icone(nome, timeout)
    c.clicar(x + dx, y + dy, espera_mudar=False)


def abrir_pasta():
    """abre a pasta da conta no Drive e devolve o y (tela) da linha 'curtinhos' (referencia para as linhas dos arquivos).
    Dentro da pasta a linha 'curtinhos' SEMPRE existe; na previa de um video (erro) ela nao existe."""
    c.clicar(*HOME, espera_mudar=False); time.sleep(1.2)
    toca('icone_drive', 20); time.sleep(4); c.estavel(20)
    try:
        return c.achar_icone('linha_curtinhos', minimo=0.75)[1]
    except c.Parar:
        pass
    c.clicar(*COMPARTILHADO, espera_mudar=False); time.sleep(3.5)   # aba Compartilhado (a lista carrega em ~3 s)
    c.clicar(*PASTA, espera_mudar=False); time.sleep(3.5)          # uma unica vez (repetir clicaria em arquivo)
    return c.esperar_icone('linha_curtinhos', 10, 0.75)[1]


def liga_ia(studio):
    """acha a linha 'Conteudo gerado por IA' por imagem (a posicao varia por conta), rola o sheet se preciso e liga a chave"""
    sentidos = [(1000, 760), (1000, 760), (700, 1000), (700, 1000), (700, 1000), (1000, 760)]
    for k in range(6):
        try:
            x, y = c.achar_icone('icone_ia', minimo=0.68); break
        except c.Parar:
            c.arrastar(1131, *sentidos[k])
    else:
        raise c.Parar('linha Conteudo gerado por IA nao encontrada')
    tx, ty = x + 278, y
    if not c.toggle_ligado(tx, ty):
        c.clicar(tx, ty, espera_mudar=False); time.sleep(0.8)
    if not c.toggle_ligado(tx, ty):
        raise c.Parar('chave de IA nao ligou')
    log('IA ligada')


def postar(job):
    modo = job['modo']; studio = modo == 'studio'
    log(f"inicio {modo} {job['arquivo']}")
    yc = abrir_pasta()
    c.salvar('job_menu', (962, 330, 1300, 450))
    c.clicar(MENU_X, yc + 49 * (job['linha'] - 1), espera_mudar=False); time.sleep(2)
    c.confere_nome_menu(job['arquivo'])                    # OCR: so segue se o menu for do arquivo certo
    toca('item_enviar_copia', 12)                          # item do menu do Drive (posicao relativa varia por janela)
    toca('studio' if studio else 'tiktok', 45)           # a ordem dos icones muda: acha por imagem
    # UM clique so no icone do app (reclicar cancela o carregamento do dialogo - erro de 05/11)
    toca('btn_video', 150)                               # dialogo "Compartilhe no TikTok": pode levar > 1 min; NAO repetir (reinicia o carregamento)
    continuar(job)


def continuar(job):
    studio = job['modo'] == 'studio'
    toca('btn_avancar', 70, dy=0); time.sleep(1.5)       # editor -> avancar
    c.esperar_icone('btn_publicar', 40)
    c.clicar(*DESCRICAO, espera_mudar=False); time.sleep(1.2)
    c.digitar(job['legenda'] + ' ' + job['tags'] + ' ', limpar=True); time.sleep(0.8)
    c.clicar(*VOLTAR, espera_mudar=False); time.sleep(1.0)  # fecha teclado/sugestoes sem trocar hashtag
    toca('icone_mais_opcoes', 20, dx=60); time.sleep(1.8)
    liga_ia(studio)
    time.sleep(0.8); c.salvar('job_toggles', (962, 330, 1300, 1070))
    c.clicar(*FECHAR_SHEET, espera_mudar=False); time.sleep(1.0)
    toca('btn_publicar', 20); log('publicado'); time.sleep(10); c.estavel(20)
    if studio:
        c.clicar(1276, 838, espera_mudar=False); time.sleep(25)       # fecha pedido de avaliacao; espera upload
        c.salvar('job_gerenciar')
        c.clicar(994, 1045, espera_mudar=False); time.sleep(3); c.arrastar(1131, 900, 500, 18); time.sleep(2)   # Inicio -> Descobrir
    d = c.duracao_rolagem(); log(f'rolagem {d:.0f}s'); c.rolar(d)
    c.clicar(1266, 1045, espera_mudar=False); time.sleep(3)           # Perfil (app) / Gerenciar (studio)
    c.salvar('job_final'); log('fim ' + job['arquivo'])


def vigia(pid, limite=170):
    """Se nenhuma acao (clique/arrasto/digitacao) ocorrer por 'limite' s, DESLIGA o celular sozinho (regra do usuario: travado > ~2 min = desligar)
    e encerra com codigo 4, deixando o estado no log. Evita celular parado gastando dolar quando ninguem esta olhando."""
    import threading
    def run():
        while True:
            time.sleep(5)
            if time.time() - c.ULTIMA_ACAO[0] > limite:
                try:
                    c.salvar('ERRO_vigia'); log(f'VIGIA: {limite}s sem acao: celular DESLIGADO automaticamente')
                    c.desligar(pid)
                finally:
                    os._exit(4)
    threading.Thread(target=run, daemon=True).start()


if __name__ == '__main__':
    perfil, titulo, jobs = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8'))
    pid = c.PERFIS[perfil]
    os.environ.setdefault('PAUSA_CODE', '1'); os.environ.setdefault('PAUSA_S', '300' if os.environ.get('MODO') == 'teste' else '90')   # (usuario 15/11) tela inesperada = PAUSA p/ o Code resolver (pausa_code.py); estourou o limite = Parar como antes
    c.ULTIMA_ACAO[0] = time.time() + 120   # margem: o boot do celular nao conta
    vigia(pid)
    try:
        c.ligar(pid); time.sleep(5)
        c.frente(titulo); c.clicar(*HOME, espera_mudar=False); time.sleep(1.5); c.esperar_icone('icone_drive', 180); c.estavel(30); log('celular ligado (tela inicial)')
        for j in jobs:
            c.frente(titulo); postar(j)
    except c.Parar as e:
        c.salvar('ERRO_final'); log('PARADO (celular CONTINUA LIGADO p/ corrigir sem religar): ' + str(e)); print('PARADO, celular ligado:', e); sys.exit(3)
    c.desligar(pid); log('celular desligado'); print('OK')
