r"""O VAPOR (nivel 3): FLUXO DA FOLHA (usuario 17/11). A folha com os erros que o montador achou NAO dispara remontagem. Vai ao USUARIO (enxuta); ele julga.
  - APROVADO (maioria das vezes): o video segue; os erros viram FEEDBACK para os PROXIMOS videos (nao se conserta o video pronto; esteira nao para).
  - REPROVADO: o Vapor REMONTA (so se o usuario reprovou).
uso (venv-whisper):
  python ferramentas\vapor_folha.py resumo realN [modelo]   gera/le a folha, imprime RESUMO ENXUTO (<= 6 linhas) + caminho da folha .jpg; registra PENDENTE em extrair\_feedback_erros.csv
  python ferramentas\vapor_folha.py aprovar realN           SO apos o usuario aprovar no chat: marca APROVADO_COM_ERROS e cria portao_liberado_realN.txt (a ordem do usuario e a liberacao)
  python ferramentas\vapor_folha.py reprovar realN [motivo] SO apos o usuario reprovar: marca REPROVADO (o Vapor remonta, UMA remontagem, sem laco)
  python ferramentas\vapor_folha.py licoes [modelo]         erros mais frequentes (aprovados + reprovados) = o que o PROXIMO video deve evitar (ler ANTES de montar)
Registro: extrair\_feedback_erros.csv (data;video;modelo;tipo;detalhe;status). Licoes: extrair\_licoes_vapor.md."""
import os, sys, re, csv, json, time, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
REG = 'extrair/_feedback_erros.csv'; LIC = 'extrair/_licoes_vapor.md'; COLS = ['data', 'video', 'modelo', 'tipo', 'detalhe', 'status']

def le():
    if not os.path.exists(REG): return []
    return list(csv.DictReader(open(REG, encoding='utf-8'), delimiter=';'))

def grava(rows):
    with open(REG, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, COLS, delimiter=';'); w.writeheader(); w.writerows(rows)

def tipo(e):
    m = re.match(r'^((?:[A-ZÇÃÕÁÉÍÓÚÂÊÔ]{2,}\s?){1,3})', e)
    return (m.group(1) if m else e[:20]).strip()

def resumo(nome, modelo):
    jf = f'extrair/_trabalho/folha_{nome}_erros.json'
    if not os.path.exists(jf) or os.environ.get('REFAZ_FOLHA') == '1':
        py = sys.executable
        subprocess.run([py, 'ferramentas/folha_erros.py', nome], capture_output=True)
    erros = json.load(open(jf, encoding='utf-8')) if os.path.exists(jf) else []
    rows = [r for r in le() if r['video'] != nome]
    rows += [dict(data=time.strftime('%Y-%m-%d'), video=nome, modelo=modelo, tipo=tipo(e), detalhe=e[:200], status='PENDENTE') for e in erros]
    grava(rows)
    cont = {}
    for e in erros: cont[tipo(e)] = cont.get(tipo(e), 0) + 1
    folha = f'extrair/_trabalho/folha_{nome}.jpg'
    print(f'{nome} [{modelo}] FOLHA: {os.path.abspath(folha)}')
    print('Erros que o montador listou: ' + ('nenhum' if not erros else '; '.join(f'{k} x{v}' for k, v in sorted(cont.items(), key=lambda x: -x[1]))))
    for e in erros[:4]: print(' -', e[:110])
    print('Decisao do usuario: APROVAR (erros viram licao p/ o proximo) ou REPROVAR (remonta). NAO remontar por conta propria.')

def marca(nome, status, motivo=''):
    rows = le(); n = 0
    for r in rows:
        if r['video'] == nome: r['status'] = status; n += 1
    if n == 0:
        rows.append(dict(data=time.strftime('%Y-%m-%d'), video=nome, modelo='', tipo='SEM_ERROS', detalhe=motivo, status=status))
    grava(rows)
    if status == 'APROVADO_COM_ERROS':
        open(f'extrair/_trabalho/portao_liberado_{nome}.txt', 'w', encoding='utf-8').write(f'aprovado pelo usuario em {time.strftime("%Y-%m-%d %H:%M")} (vapor_folha.py aprovar)\n')
    print(f'{nome}: {status} ({n} erros registrados)' + (' | portao liberado' if status == 'APROVADO_COM_ERROS' else ' | REMONTAR uma vez'))
    licoes('')

def licoes(modelo):
    rows = [r for r in le() if r['status'] in ('APROVADO_COM_ERROS', 'REPROVADO') and r['tipo'] != 'SEM_ERROS' and (not modelo or r['modelo'] == modelo)]
    c = {}
    for r in rows:
        k = (r['modelo'] or '?', r['tipo']); c.setdefault(k, [0, 0, ''])
        c[k][0 if r['status'] == 'REPROVADO' else 1] += 1; c[k][2] = r['detalhe']
    L = ['# LICOES DO VAPOR (geradas de extrair\\_feedback_erros.csv; ler ANTES de montar o proximo video)',
         'REPROVADO = erro grave (o usuario mandou refazer): evitar SEMPRE. APROVADO = erro tolerado: evitar se der, sem atrasar a esteira.']
    for (m, t), (rep, apr, ex) in sorted(c.items(), key=lambda x: (-x[1][0], -x[1][1])):
        L.append(f'- [{m}] {t}: reprovado {rep}x, tolerado {apr}x | ex.: {ex[:110]}')
    if len(L) == 2: L.append('(ainda sem registros julgados pelo usuario)')
    open(LIC, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('\n'.join(L[:12]))

if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == 'resumo': resumo(a[1], a[2] if len(a) > 2 else 'padrao')
    elif len(a) >= 2 and a[0] == 'aprovar': marca(a[1], 'APROVADO_COM_ERROS')
    elif len(a) >= 2 and a[0] == 'reprovar': marca(a[1], 'REPROVADO', ' '.join(a[2:]))
    elif a and a[0] == 'licoes': licoes(a[1] if len(a) > 1 else '')
    else: print(__doc__)
