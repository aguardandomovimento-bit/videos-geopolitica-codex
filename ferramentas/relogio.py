r"""RELOGIO DO POST (usuario 21/11): NAO usar logs (estao quase sempre errados). O Frente marca o relogio da maquina (= Brasilia, UTC-3) na hora em que VE cada fato e registra o que escreveu nos comentarios.
Uso: python ferramentas\relogio.py marca "<texto>"   (ex.: LANCADO | LIGOU | PUBLICOU | CURTIU | SALVOU | COMENTOU: <texto> | DESLIGOU)
     python ferramentas\relogio.py resumo             (imprime os registros + duracoes: ligado->desligado e total)
     python ferramentas\relogio.py apaga              (apaga o arquivo depois de contar ao usuario)"""
import os, sys, time, datetime as dt
F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'extrair', '_trabalho', 'relogio_post.txt')
a = sys.argv[1:]; cmd = a[0] if a else 'resumo'
if cmd == 'marca':
    open(F, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(a[1:]) + '\n'); print(time.strftime('%H:%M:%S'), ' '.join(a[1:]))
elif cmd == 'resumo':
    L = open(F, encoding='utf-8').read().splitlines() if os.path.exists(F) else []
    print('\n'.join(L))
    def t(s): return dt.datetime.strptime(s[:8], '%H:%M:%S')
    lig = [l for l in L if ' LIGOU' in l[8:10 + 6]]; des = [l for l in L if 'DESLIGOU' in l]; lan = [l for l in L if 'LANCADO' in l]
    if lig and des: d = (t(des[-1]) - t(lig[-1])).seconds; print(f'celular ligado: {d // 60} min {d % 60} s')
    if lan and des: d = (t(des[-1]) - t(lan[0])).seconds; print(f'total do lancamento ao desligamento: {d // 60} min {d % 60} s')
elif cmd == 'apaga':
    if os.path.exists(F): os.remove(F); print('registros de horario/comentarios apagados')
