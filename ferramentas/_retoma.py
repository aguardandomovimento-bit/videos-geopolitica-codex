import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c, postar_tiktok as P
perfil, titulo, jobs, y0 = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8')), int(sys.argv[4])
pid = c.PERFIS[perfil]
def abrir_pasta_sem_curtinhos():
    c.clicar(*P.HOME, espera_mudar=False); time.sleep(1.2)
    P.toca('icone_drive', 20); time.sleep(4); c.estavel(20)
    return y0          # y da linha 'curtinhos' virtual: linha 2 = 1o arquivo
P.abrir_pasta = abrir_pasta_sem_curtinhos
c.ULTIMA_ACAO[0] = time.time(); P.vigia(pid)
try:
    for j in jobs:
        c.frente(titulo); P.postar(j)
except c.Parar as e:
    c.salvar('ERRO_final'); P.log('PARADO (celular CONTINUA LIGADO): ' + str(e)); print('PARADO', e); sys.exit(3)
c.desligar(pid); P.log('celular desligado'); print('OK')
