r"""CONFERENCIA DO FRENTE (a cada 2 min durante um post; usuario 20/11). Uso: python ferramentas/confere_post.py
Mostra: processos de postagem vivos, celular(es) ligado(s), ultimas linhas do log do plano, A_CONFERIR, CHAMADO_FRENTE, pausa e o texto OCR (fim) da tela do celular ligado."""
import os, sys, glob, subprocess, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r'C:\Users\namor\videos-geopolitica'; T = os.path.join(R, 'extrair', '_trabalho'); sys.path.insert(0, os.path.join(R, 'ferramentas')); os.chdir(os.path.join(R, 'ferramentas'))
def cauda(f, n=3):
    try: return [l.strip()[:200] for l in open(f, encoding='utf-8', errors='ignore').read().split(chr(10)) if l.strip() and 'SyntaxWarning' not in l and "open('extrair" not in l][-n:]
    except OSError: return []
vivos = subprocess.run(['powershell', '-NoProfile', '-Command', "(Get-CimInstance Win32_Process | Where-Object {$_.CommandLine -match 'bloco_run|rajada_tudo'} | Measure-Object).Count"], capture_output=True, text=True).stdout.strip()
print('hora', time.strftime('%H:%M:%S'), '| processos de postagem vivos:', vivos)
logs = sorted(glob.glob(os.path.join(T, 'plano_*.log')), key=os.path.getmtime)
if logs: print('log', os.path.basename(logs[-1]), *cauda(logs[-1]), sep=chr(10) + '  ')
for nome in ('A_CONFERIR.txt', 'CHAMADO_FRENTE.txt'):
    f = os.path.join(T, nome)
    if os.path.exists(f) and time.time() - os.path.getmtime(f) < 1800: print(nome, '(<30 min):', *cauda(f, 2), sep=chr(10) + '  ')
p = r'G:\Meu Drive\vigia\PAUSA.json'
if os.path.exists(p): print('PAUSA ATIVA:', open(p, encoding='utf-8').read()[:250])
try:
    import celular as c; from PIL import ImageGrab
    lig = [k for k, v in c.PERFIS.items() if c.status(v) == 4]; print('celulares ligados:', lig or 'nenhum')
    if lig: print('tela (fim OCR):', c.ler_texto(ImageGrab.grab(bbox=c._J(), all_screens=True))[-350:])
except Exception as e: print('celular: erro', str(e)[:80])
