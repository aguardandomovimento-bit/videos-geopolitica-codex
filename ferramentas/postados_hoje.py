r"""LISTA DE POSTADOS DO DIA (cruza REGISTRO_POSTADOS.csv + postagens_claude.txt + confirmacoes_postagem.log). Usar SEMPRE antes de responder 'o que ja foi postado'. uso: python ferramentas\postados_hoje.py [dd/mm]"""
import os,re,sys,time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d=sys.argv[1] if len(sys.argv)>1 else time.strftime('%d/%m')
ler=lambda f:open(f,encoding='utf-8',errors='replace').read() if os.path.exists(f) else ''
csv=ler(os.path.join(R,'PASSAGEM_DA_FAIXA','REGISTRO_POSTADOS.csv')); txt=ler(os.path.join(R,'extrair','postagens_claude.txt')); cf=ler(os.path.join(R,'extrair','_trabalho','confirmacoes_postagem.log'))
r={}
for l in csv.splitlines():
    c=l.split(';')
    if len(c)>3 and c[1].startswith(d): r.setdefault(c[0].split('real')[-1],[]).append('CSV:'+c[2])
for l in txt.splitlines():
    if l.startswith(d) and 'POSTADO' in l:
        for n in re.findall(r'real(\d+)',l): r.setdefault(n,[]).append('TXT')
for l in cf.splitlines():
    m=re.search(r'POSTOU-(\d+)-',l)
    if l.startswith(d) and m and 'NAOPOSTOU' not in l: r.setdefault(m.group(1),[]).append('CONF')
for n,v in sorted(r.items()): print('real'+n,'|',' '.join(dict.fromkeys(v)))
print(len(r),'videos em',d)
