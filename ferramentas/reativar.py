r"""REATIVAR O SCRIPT (usuario 18/11): o Frente (Claude) resolveu o problema que a ESCALADA apontou e manda o script voltar. Pode ser rodado com o celular LIGADO (nao desliga nada).
uso: python ferramentas\reativar.py [plano.json] [intervalo=8]   (sem plano: usa o plano_*.json mais recente que tem .log)
O que faz: 1) mata runner/vigia/Codex da escalada antigos (nunca o celular); 2) limpa PARADA/PAUSA/RETOMAR/ESCALADA/CHAMADO; 3) sobe a guarda; 4) relanca bloco_run_v2 no mesmo plano (celular ligado e permitido); 5) sobe o gerente_vigia no log do plano."""
import os, sys, glob, time, json, subprocess, shutil
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
T = os.path.join(R, 'extrair', '_trabalho'); PY = os.path.join(R, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
pl = args[0] if args else max((f for f in glob.glob(os.path.join(T, 'plano_*.json')) if os.path.exists(f.replace('.json', '.log'))), key=os.path.getmtime)
it = args[1] if len(args) > 1 else '8'
ps = ("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'bloco_run|gerente_vigia|codex\\.exe.* exec -s' -and $_.CommandLine -notmatch 'Get-CimInstance|reativar' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; $_.ProcessId }")
mortos = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True).stdout.split()
VIG = r'G:\Meu Drive\vigia'
for f in (os.path.join(T, 'fila_postagem.PARADA'), os.path.join(VIG, 'PAUSA.json'), os.path.join(VIG, 'RETOMAR.txt'), os.path.join(VIG, 'DESLIGAR.txt'), os.path.join(T, 'ESCALADA.json')):
    try: os.remove(f)
    except OSError: pass
ch = os.path.join(T, 'CHAMADO_FRENTE.txt')
if os.path.exists(ch): shutil.move(ch, os.path.join(T, 'CHAMADO_FRENTE_' + time.strftime('%H%M%S') + '.old'))
subprocess.Popen([PY, 'ferramentas/guarda_inativo.py'], creationflags=0x08000000)
log = pl.replace('.json', '.log')
open(log, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + 'REATIVADO pelo Frente (escalada resolvida); relancando o plano\n')
subprocess.Popen([PY, '-u', 'ferramentas/bloco_run_v2.py', pl, '', it], stdout=open(log, 'a', encoding='utf-8'), stderr=subprocess.STDOUT, env={**os.environ, 'PYTHONIOENCODING': 'utf-8', 'MODO': 'viagens', 'MODO_REAL': 'avera'}, creationflags=0x00000008 | 0x00000200)
subprocess.Popen([PY, 'ferramentas/gerente_vigia.py', log], stdout=open(os.path.join(T, 'vigia_reativado.out'), 'w'), stderr=subprocess.STDOUT, creationflags=0x08000000)
print(f'REATIVADO: {len(mortos)} processos antigos encerrados; plano {os.path.basename(pl)} relancado (celular ligado permitido)')
