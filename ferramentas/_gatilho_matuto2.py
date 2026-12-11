import os,time,random,subprocess
R=r'C:\Users\namor\videos-geopolitica'; T=R+r'\extrair\_trabalho'
espera=random.uniform(300,600); open(T+r'\matuto_teste.log','a').write(time.strftime('%H:%M:%S')+f' gatilho2: intervalo {espera/60:.1f} min antes do Matuto postar Fagner 338\n')
t=time.time()
while time.time()-t<espera:
    if os.path.exists(T+r'\fila_postagem.PARADA') and time.time()-os.path.getmtime(T+r'\fila_postagem.PARADA')<30: raise SystemExit
    time.sleep(5)
open(T+r'\matuto_teste.log','a').write(time.strftime('%H:%M:%S')+' gatilho2: Matuto acionado p/ Fagner 338\n')
subprocess.Popen([r'C:\Users\namor\AppData\Local\Programs\OpenAI\Codex\bin\codex.exe','exec','-s','danger-full-access','--skip-git-repo-check','-m','gpt-6-luna','-c','model_reasoning_effort=high','-C',R,'-'],stdin=open(R+r'\ferramentas\prompt_matuto_postagem2.txt',encoding='utf-8'),stdout=open(T+r'\matuto_fagner.out','w'),stderr=open(T+r'\matuto_fagner.err','w'))
