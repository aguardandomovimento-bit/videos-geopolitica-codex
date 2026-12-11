r"""LEDGER DO DIA (usuario 18/11): planilha de postagens por conta, meia-noite a meia-noite (reinicia sozinha na virada; o dia anterior vai p/ REGISTRO_POSTADOS/historico). REGRAS: cada conta max 3 videos/dia (monetizada=longo; pre-monetizada=CURTINHO 20-35 s com CTA); cada CELULAR 1 hora entre postagens; ordem da lista Ronaldo -> Fagner e volta.
uso: python ferramentas\ledger_dia.py status | pode <conta> | proxima [curto|longo] | add <conta> <realN|curtoN> [HH:MM]"""
import os,sys,json,time,datetime
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F=os.path.join(R,'extrair','_trabalho','ledger_dia.json')
# (celular, conta, monetizada)
ORDEM=[('opina','Ronaldo Batista',1),('opina','Cassio Braga',1),('bolso','George Matias',1),('bolso','mario.dimas384',0),('brasil','Francisco Limeira',1),('brasil','flavio.bomtempo',1),('direita','Gustavo Malaco',1),('direita','luiz.arnaldo34',0),('fala','Joao Marcelo',1),('fala','marco.costaesilva',0),('fla','Luiz Monteiro',1),('fla','snia.tramonta',1),('luz','Daniel Calabresa',1),('luz','sergio.sacani82',0),('poder','Nando Nobre',1),('poder','paulo.guedes182',0),('patriota','Ricardo Machado Gomes',1),('patriota','mario.borges723',0),('rpi','Fagner Zema',1),('rpi','Leone Fagato',0)]
MAXD=3; GAP_CEL_MIN=60
def hoje(): return time.strftime('%Y-%m-%d')
def load():
    d=json.load(open(F,encoding='utf-8')) if os.path.exists(F) else {}
    if d.get('dia')!=hoje():
        if d.get('posts'):
            try: open(os.path.join(R,'extrair','_trabalho','ledger_historico.log'),'a',encoding='utf-8').write(json.dumps(d,ensure_ascii=False)+'\n')
            except Exception: pass
        d={'dia':hoje(),'posts':[]}
    return d
def save(d): json.dump(d,open(F,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
def info(n): return next(((c,a,m) for c,a,m in ORDEM if a.lower()==n.lower()),None)
def ts(h): 
    t=time.strptime(h,'%H:%M'); n=time.localtime(); return time.mktime((n.tm_year,n.tm_mon,n.tm_mday,t.tm_hour,t.tm_min,0,0,0,-1))
def pode(d,conta):
    i=info(conta)
    if not i: return False,'conta desconhecida'
    cel=i[0]; n=sum(1 for p in d['posts'] if p['conta'].lower()==conta.lower())
    if n>=MAXD: return False,f'{conta} ja tem {n}/{MAXD} hoje'
    ult=max((p['ts'] for p in d['posts'] if p['cel']==cel and p.get('ts')),default=0)
    esp=GAP_CEL_MIN*60-(time.time()-ult)
    if esp>0: return False,f'celular {cel} postou ha {int((time.time()-ult)/60)} min; faltam {int(esp/60)+1} min'
    return True,f'ok ({n}/{MAXD})'
a=sys.argv[1:] or ['status']; d=load()
if a[0]=='add':
    i=info(a[1]); assert i,'conta desconhecida'
    d['posts'].append({'conta':i[1],'cel':i[0],'video':a[2],'hora':a[3] if len(a)>3 else time.strftime('%H:%M'),'ts':ts(a[3]) if len(a)>3 else time.time()}); save(d); print('add',i[1],a[2])
elif a[0]=='pode': ok,m=pode(d,a[1]); print(('SIM ' if ok else 'NAO ')+m); sys.exit(0 if ok else 1)
elif a[0]=='proxima':
    tipo=a[1] if len(a)>1 else 'auto'; last=d['posts'][-1]['conta'] if d['posts'] else None
    nomes=[x[1] for x in ORDEM]; ini=(nomes.index(last)+1) if last in nomes else 0
    ach=False
    for t in (('longo','curto') if tipo=='auto' else (tipo,)):   # (usuario 18/11) SEMPRE prioriza as MONETIZADAS; curtinho so se nenhuma monetizada estiver liberada
        for k in range(len(ORDEM)):
            c,n,m=ORDEM[(ini+k)%len(ORDEM)]
            if (t=='longo')!=bool(m): continue
            ok,msg=pode(d,n)
            if ok: print(n,c,t,msg); ach=True; break
        if ach: break
    if not ach: print('NENHUMA conta liberada agora ('+tipo+')')
else:
    print('DIA',d['dia'],'| posts',len(d['posts']))
    for c,n,m in ORDEM:
        ps=[p for p in d['posts'] if p['conta']==n]; ok,msg=pode(d,n)
        print(f"{'M' if m else 'pre'} {c:8} {n:22} {len(ps)}/{MAXD} {','.join(p['video']+'@'+p['hora'] for p in ps)} | {'liberada' if ok else msg}")
