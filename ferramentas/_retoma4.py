import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c, postar_tiktok as P
perfil, titulo, job = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]); y0 = int(sys.argv[4]); fx = (int(sys.argv[5]), int(sys.argv[6]))
pid = c.PERFIS[perfil]; studio = job['modo'] == 'studio'
c.ULTIMA_ACAO[0] = time.time(); P.vigia(pid)
try:
    c.frente(titulo)
    c.clicar(*P.HOME, espera_mudar=False); time.sleep(1.2)
    P.toca('icone_drive', 20); time.sleep(4); c.estavel(20)
    c.clicar(P.MENU_X, y0 + 49 * (job['linha'] - 1), espera_mudar=False); time.sleep(2)
    c.confere_nome_menu(job['arquivo']); P.log('nome conferido')
    c.clicar(*P.ENVIAR_COPIA, espera_mudar=False); time.sleep(4); P.log('enviar copia')
    try: x, y = c.achar_icone('studio' if studio else 'tiktok', minimo=0.6)
    except c.Parar: x, y = fx
    c.clicar(x, y, espera_mudar=False); P.log('icone app (1x)')
    P.toca('btn_video', 150)
    P.toca('btn_avancar', 70); time.sleep(1.5)
    c.esperar_icone('btn_publicar', 40)
    c.clicar(*P.DESCRICAO, espera_mudar=False); time.sleep(1.2)
    c.digitar(job['legenda'] + ' ' + job['tags'] + ' ', limpar=True); time.sleep(0.8)
    c.clicar(*P.VOLTAR, espera_mudar=False); time.sleep(1.0)
    P.toca('icone_mais_opcoes', 20, dx=60); time.sleep(2)
    c.salvar('sheet_mais_opcoes'); P.log('PAUSA: sheet Mais opcoes aberto (olhar a tela)')
except c.Parar as e:
    c.salvar('ERRO_final'); P.log('PARADO (celular CONTINUA LIGADO): ' + str(e)); print('PARADO', e); sys.exit(3)
