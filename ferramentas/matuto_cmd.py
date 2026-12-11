r"""COMANDOS FECHADOS DO MATUTO (usuario 18/11): o Matuto NAO improvisa; so usa estes comandos.
  python ferramentas\matuto_cmd.py estado                      -> resumo de 5 linhas (celulares, pausa, ultimo log do plano, ledger, trilha)
  python ferramentas\matuto_cmd.py retomar                     -> libera a pausa pendente (so apos conferir por OCR as regras)
  python ferramentas\matuto_cmd.py refazer <plano.json>        -> TikTok travado/fora da trilha: mata SO o runner do plano, DESLIGA o celular, confere, e relanca o plano (celular religa e refaz Drive->TikTok)
  python ferramentas\matuto_cmd.py chamar_frente "<3 linhas>"  -> escreve CHAMADO_FRENTE.txt (Frente decide)
Proibido: abrir Arquivos/Configuracoes/Relogio, matar piloto_auto, mexer no banco, postar fora do plano, usar o ledger_dia sem 'pode'."""
import os,sys,time,subprocess,glob,json
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); sys.path.insert(0,'ferramentas'); T=os.path.join(R,'extrair','_trabalho')
PY=os.path.join(R,'ferramentas','.venv-whisper','Scripts','python.exe')
a=sys.argv[1:] or ['estado']
if a[0]=='estado':
    import celular as c
    lig=[n for n,p in c.PERFIS.items() if c.status(p)==4]; print('celulares ligados:',lig or 'nenhum')
    print('PAUSA pendente:',os.path.exists(c.PAUSA))
    lg=max(glob.glob(os.path.join(T,'plano_*.log')),key=os.path.getmtime); print('ultimo log:',os.path.basename(lg),'|',open(lg,encoding='utf-8',errors='replace').read().strip().split('\n')[-1][:150])
    print(subprocess.run([PY,'ferramentas/ledger_dia.py','proxima'],capture_output=True,text=True).stdout.strip())
    try:
        import trilha; f=trilha.fora_da_trilha(); print('trilha:','FORA '+','.join(f) if f else 'ok')
    except Exception as e: print('trilha: erro',str(e)[:60])
elif a[0]=='retomar':
    import celular as c; open(c.RETOMAR,'w').write('matuto'); print('retomar criado')
elif a[0]=='refazer':
    plano=a[1]
    subprocess.run(['powershell','-NoProfile','-Command',"Get-CimInstance Win32_Process | ?{$_.CommandLine -match 'bloco_run_v2|rajada_tudo' -and $_.CommandLine -notmatch 'Get-CimInstance'} | %{Stop-Process -Id $_.ProcessId -Force}"])
    import celular as c
    for n,p in c.PERFIS.items():
        if c.status(p)==4: c.desligar(p); print('desligando',n)
    time.sleep(15)
    print('ligados apos powerOff:',[n for n,p in c.PERFIS.items() if c.status(p)==4] or 'nenhum')
    subprocess.Popen([PY,'-u','ferramentas/lanca_bloco.py',plano,'8','--modo=avera'],creationflags=0x08000000); print('plano relancado')
elif a[0]=='chamar_frente':
    open(os.path.join(T,'CHAMADO_FRENTE.txt'),'w',encoding='utf-8').write(time.strftime('%d/%m %H:%M:%S')+' MATUTO: '+' '.join(a[1:])+'\n'); print('chamado enviado')
