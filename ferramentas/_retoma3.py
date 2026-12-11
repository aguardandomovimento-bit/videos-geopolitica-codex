import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c, postar_tiktok as P
perfil, x, y, job = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), json.loads(sys.argv[4])
pid = c.PERFIS[perfil]
c.ULTIMA_ACAO[0] = time.time(); P.vigia(pid)
try:
    c.clicar(x, y, espera_mudar=False); P.log('clique no icone do app (1x)')
    P.toca('btn_video', 150)
    P.continuar(job)
except c.Parar as e:
    c.salvar('ERRO_final'); P.log('PARADO (celular CONTINUA LIGADO): ' + str(e)); print('PARADO', e); sys.exit(3)
print('OK job')
