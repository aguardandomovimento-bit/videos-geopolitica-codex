import os,csv,json,subprocess,sys
base='clipes_originais'
map_path=os.path.join(base,'nomes_originais.csv')
done={}
if os.path.exists(map_path):
    for r in csv.reader(open(map_path,encoding='utf-8')):
        done[r[0]]=r[1]
rows=[['novo_nome','nome_original']]+[[k,v] for k,v in done.items() if k!='novo_nome']
info=[['clipe','pasta','duracao_s','largura','altura','tem_audio','problema']]
for p in sorted(os.listdir(base)):
    d=os.path.join(base,p)
    if not os.path.isdir(d): continue
    existing=[f for f in os.listdir(d) if f.startswith(p+'_')]
    n=len(existing)
    for f in sorted(os.listdir(d)):
        if f.startswith(p+'_'): continue
        n+=1
        new=f'{p}_{n:03d}'+os.path.splitext(f)[1].lower()
        os.rename(os.path.join(d,f),os.path.join(d,new))
        rows.append([new,f])
    for f in sorted(os.listdir(d)):
        fp=os.path.join(d,f); prob=''
        try:
            out=subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height:format=duration','-of','json',fp],capture_output=True,text=True)
            j=json.loads(out.stdout or '{}')
            v=[s for s in j.get('streams',[]) if s['codec_type']=='video']
            a=any(s['codec_type']=='audio' for s in j.get('streams',[]))
            dur=float(j.get('format',{}).get('duration',0) or 0)
            if not v: prob='sem video'; w=h=0
            else:
                w,h=v[0]['width'],v[0]['height']
                if dur<4: prob='muito curto (<4s)'
        except Exception as e:
            prob='corrompido: '+str(e)[:40]; dur=w=h=0;a=False
        info.append([f,p,round(dur,2),w,h,int(a),prob])
csv.writer(open(map_path,'w',newline='',encoding='utf-8')).writerows(rows)
csv.writer(open('clipes_info.csv','w',newline='',encoding='utf-8')).writerows(info)
from collections import Counter
print(Counter(r[1] for r in info[1:]))
print([r for r in info[1:] if r[6]])
vert=sum(1 for r in info[1:] if r[4]>r[3]); print('verticais',vert,'de',len(info)-1)
