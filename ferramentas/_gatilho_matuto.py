import os,re,time,subprocess
R=r'C:\Users\namor\videos-geopolitica'; T=R+r'\extrair\_trabalho'
lg=T+r'\plano_18-11_app4.log'
while True:
    s=open(lg,encoding='utf-8',errors='replace').read() if os.path.exists(lg) else ''
    if re.search(r'OK poder Nando Nobre real?386 CONSTATADO',s) or re.search(r'POSTOU-386',open(T+r'\confirmacoes_postagem.log',encoding='utf-8',errors='replace').read()): break
    if os.path.exists(T+r'\fila_postagem.PARADA') and time.time()-os.path.getmtime(T+r'\fila_postagem.PARADA')<60: raise SystemExit
    time.sleep(5)
subprocess.run(['powershell','-NoProfile','-Command',"Get-CimInstance Win32_Process | ?{$_.CommandLine -match 'bloco_run_v2.py extrair.*plano_18-11_app4'} | %{Stop-Process -Id $_.ProcessId -Force}"])
try: os.remove(T+r'\SEM_MATUTO.txt')
except Exception: pass
open(T+r'\matuto_teste.log','a').write(time.strftime('%H:%M:%S')+' gatilho: Nando constatado; runner app4 parado; Matuto acionado p/ Ricardo 364\n')
subprocess.Popen([r'C:\Users\namor\AppData\Local\Programs\OpenAI\Codex\bin\codex.exe','exec','-s','danger-full-access','--skip-git-repo-check','-m','gpt-6.2-sol','-c','model_reasoning_effort=high','-C',R,'-'],stdin=open(R+r'\ferramentas\prompt_matuto_postagem.txt',encoding='utf-8'),stdout=open(T+r'\matuto_ricardo.out','w'),stderr=open(T+r'\matuto_ricardo.err','w'))
