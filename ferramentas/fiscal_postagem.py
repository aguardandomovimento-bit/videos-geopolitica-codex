r"""FISCAL DA POSTAGEM (usuario 18/11, modo SOMBRA): SO LE (nunca toca no celular/script). Confere cada postagem do dia contra as regras do usuario e grava extrair\_trabalho\FISCAL_POSTAGEM.md (placar + violacoes).
uso: python ferramentas\fiscal_postagem.py            -> 1 relatorio
     python ferramentas\fiscal_postagem.py --loop     -> a cada 10 min (--alerta: violacao GRAVE tambem vai p/ CHAMADO_FRENTE.txt)
Regras: rolagem 4-10 min (240-620 s); celular ligado <= 30 min por conta; mesmo celular 1 h entre contas; <=3 videos/conta/dia; legenda >=5 palavras sem CTA; hashtags sem #brasilia; falhas do dia."""
import os,re,sys,time,glob
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=os.path.join(R,'extrair','_trabalho'); os.chdir(R)
CTA=('comente','comenta','segue','siga','curta','curte','compartilh','assista','inscreva','marque','clique','link')
ler=lambda f:open(f,encoding='utf-8',errors='replace').read() if os.path.exists(f) else ''
def relatorio():
    dia=time.strftime('%d/%m'); viol=[]; graves=[]; linhas=[]
    for l in ler(os.path.join(T,'relatorio_rodadas.csv')).splitlines():
        c=l.split(';')
        if len(c)<9 or not c[0].startswith(dia): continue
        d=dict(x.split('=') for x in c[4:] if '=' in x); rs=int(d.get('rolagem_s',0)); lm=float(d.get('ligado_min',0))
        linhas.append(f'{c[0][6:]} {c[1]:8} {c[2]:22} {c[3]:9} rolagem {rs//60}:{rs%60:02d} likes {d.get("likes")} salvos {d.get("salvos")} ligado {lm:.0f} min')
        if rs<240 or rs>620: viol.append(f'{c[3]} {c[2]}: rolagem {rs} s fora de 240-620 s')
        if lm>30: viol.append(f'{c[3]} {c[2]}: celular ligado {lm:.0f} min (>30)')
    posts=[]   # (hh:mm, n, celular) via ledger
    try:
        import json; d=json.load(open(os.path.join(T,'ledger_dia.json'),encoding='utf-8'))
        por={}
        for p in d.get('posts',[]): por.setdefault(p['conta'],[]).append(p)
        for conta,ps in por.items():
            if len(ps)>3: graves.append(f'{conta}: {len(ps)} videos hoje (max 3)')
        bycel={}
        for p in sorted(d.get('posts',[]),key=lambda p:p.get('ts',0)): bycel.setdefault(p['cel'],[]).append(p)
        for cel,ps in bycel.items():
            for a,b in zip(ps,ps[1:]):
                if a.get('ts') and b.get('ts') and b['ts']-a['ts']<3300: graves.append(f'celular {cel}: {a["conta"]}@{a["hora"]} e {b["conta"]}@{b["hora"]} com menos de 1 h')
    except Exception as e: viol.append('ledger ilegivel: '+str(e)[:50])
    _hoje={re.sub(r'\D','',p['video']) for p in (d.get('posts',[]) if 'd' in dir() else [])}
    for f in glob.glob(os.path.join(R,'textos','real*_postar.txt')):
        if _hoje and re.search(r'real(\d+)',f).group(1) not in _hoje: continue
        L=ler(f).lstrip('﻿').split('\n'); leg=L[0].strip(); tg=L[1] if len(L)>1 else ''; n=re.search(r'real(\d+)',f).group(1)
        if len(leg.split())<5: viol.append(f'real{n}: legenda <5 palavras')
        if any(k in leg.lower() for k in CTA): viol.append(f'real{n}: legenda com CTA')
        if '#brasilia' in tg.lower(): graves.append(f'real{n}: #brasilia nas hashtags')
    fal=[l for l in ler(os.path.join(R,'extrair','falhas_rajada.txt')).splitlines() if l.startswith(dia)]
    out=[f'# FISCAL DA POSTAGEM {time.strftime("%d/%m %H:%M")} (modo sombra; so le)','',f'Postagens com rolagem registrada hoje: {len(linhas)}']+['- '+x for x in linhas]
    out+=['',f'Falhas do script hoje: {len(fal)}']+['- '+x[:140] for x in fal[-6:]]
    out+=['','GRAVES ('+str(len(graves))+'):']+['- '+x for x in graves]+['','ALERTAS ('+str(len(viol))+'):']+['- '+x for x in viol]
    open(os.path.join(T,'FISCAL_POSTAGEM.md'),'w',encoding='utf-8').write('\n'.join(out)+'\n'); return graves,viol,len(fal)
if __name__=='__main__':
    vistos=set()
    while True:
        g,v,nf=relatorio(); print(time.strftime('%H:%M'),'graves',len(g),'alertas',len(v),'falhas',nf,flush=True)
        if '--alerta' in sys.argv:
            for x in g:
                if x not in vistos: vistos.add(x); open(os.path.join(T,'CHAMADO_FRENTE.txt'),'w',encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S')+' FISCAL (grave): '+x+'\n')
        if '--loop' not in sys.argv: break
        time.sleep(600)
