import sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c, postar_tiktok as P
LOG = 'extrair/_trabalho/opina_studio.log'
def log(m): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + m + '\n'); print(m, flush=True)
legenda = 'Assista e tire suas conclusoes #bolsonaro #senado #direita '
try:
    c.ULTIMA_ACAO[0] = time.time(); c.frente('AMIGO.SECREOPINA')
    c.clicar(*P.HOME, espera_mudar=False); time.sleep(1.5)
    x, y = c.esperar_icone('icone_drive', 20); c.clicar(x, y, espera_mudar=False); time.sleep(4); c.estavel(20); log('drive aberto')
    c.clicar(1274, 533, espera_mudar=False); time.sleep(2.5); c.confere_nome_menu('00_rbo1b.mp4'); log('nome ok rbo1b')
    c.clicar(*P.ENVIAR_COPIA, espera_mudar=False); time.sleep(6)
    x, y = c.achar_icone('studio', minimo=0.6); c.clicar(x, y, espera_mudar=False); log('studio clicado 1x')
    x, y = c.esperar_icone('btn_video', 150); c.ULTIMA_ACAO[0] = time.time(); c.clicar(x, y, espera_mudar=False)
    x, y = c.esperar_icone('btn_avancar', 70); c.ULTIMA_ACAO[0] = time.time(); c.clicar(x, y, espera_mudar=False)
    c.esperar_icone('btn_publicar', 40); time.sleep(2); log('tela publicar')
    c.clicar(*P.DESCRICAO, espera_mudar=False); time.sleep(1.2); c.digitar(legenda, limpar=True); time.sleep(1)
    c.clicar(*P.VOLTAR, espera_mudar=False); time.sleep(1.5)
    x, y = c.esperar_icone('icone_mais_opcoes', 20); c.clicar(x + 60, y, espera_mudar=False); time.sleep(2.5); log('mais opcoes')
    for k in range(4):
        try: x, y = c.achar_icone('icone_ia', minimo=0.62); break
        except c.Parar: c.arrastar(1131, 1000, 760); time.sleep(1.2)
    else: raise c.Parar('linha IA nao encontrada')
    tx, ty = x + 278, y
    if not c.toggle_ligado(tx, ty): c.clicar(tx, ty, espera_mudar=False); time.sleep(1)
    if not c.toggle_ligado(tx, ty): raise c.Parar('IA nao ligou')
    log('IA ligada')
    c.clicar(1274, 574, espera_mudar=False); time.sleep(1.8)
    x, y = c.esperar_icone('btn_publicar', 20); c.clicar(x, y, espera_mudar=False); log('publicar clicado'); time.sleep(12)
    time.sleep(100); c.ULTIMA_ACAO[0] = time.time(); log('upload aguardado')
    c.clicar(994, 1045, espera_mudar=False); time.sleep(3); c.clicar(1160, 372, espera_mudar=False); time.sleep(3)
    d = c.duracao_rolagem(); log(f'rolagem {d:.0f}s'); c.rolar(d); log('FIM rolagem')
except c.Parar as e:
    c.salvar('ERRO_opina_studio'); log('PARADO (celular ligado): ' + str(e))
except Exception as e:
    c.salvar('ERRO_opina_studio'); log('ERRO: ' + repr(e))
