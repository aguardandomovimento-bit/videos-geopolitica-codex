import sys, os, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import celular as c, postar_tiktok as P
perfil, titulo, job = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
pid = c.PERFIS[perfil]; studio = job['modo'] == 'studio'
c.ULTIMA_ACAO[0] = time.time(); P.vigia(pid)
try:
    c.clicar(*P.ENVIAR_COPIA, espera_mudar=False); P.log('enviar copia (coord fixa)')
    P.toca('studio' if studio else 'tiktok', 45)
    P.toca('btn_video', 150)
    P.continuar(job)
except c.Parar as e:
    c.salvar('ERRO_final'); P.log('PARADO (celular CONTINUA LIGADO): ' + str(e)); print('PARADO', e); sys.exit(3)
print('OK job')
