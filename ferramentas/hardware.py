r"""HARDWARE (o Frente cuida da maquina: notebook sem placa NVIDIA; sobrecarga = esquenta, bateria de litio, trava). Nivel 'Frente' do HIERARQUIA_DO_FLUXO.md.
uso (venv-whisper):
  python ferramentas\hardware.py status     RAM/CPU/discos, maiores programas, e RECOMENDACAO de WORKERS para render (use antes de lotes: WORKERS=<n>)
  python ferramentas\hardware.py enxuga [--aplica]   temporarios de TODOS os videos (menos PDA/em producao/referencia) + bases de redub ao _lixo
  python ferramentas\hardware.py temp [dias=3] [--aplica]   RELATORIO (com --aplica apaga): pastas de trabalho temporarias (extrair\_trabalho\pers_real*, mapas_real*, cutx_*, intro_*, hook_*...) de videos ja finalizados e quanto liberam. NADA e apagado sem a liberacao do usuario.
Regras: WORKERS conforme RAM livre (>=14 GB: 4 | 9-14: 3 | 5-9: 2 | <5: 1); render pesado e postagem podem rodar juntos so com WORKERS<=2; bateria: manter na tomada em producao; plano de energia 'Equilibrado'."""
import os, sys, ctypes, shutil, glob, time, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)

class MS(ctypes.Structure):
    _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tot', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av2', ctypes.c_ulonglong), ('ex', ctypes.c_ulonglong)]

def ram():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.tot / 2**30, m.av / 2**30, m.load

def workers(livre):
    return 4 if livre >= 14 else 3 if livre >= 9 else 2 if livre >= 5 else 1

def status():
    t, l, load = ram()
    print(f'RAM: {t:.1f} GB total | {l:.1f} GB livre | {load}% em uso | CPU: {os.cpu_count()} nucleos')
    for d in ('C:\\', 'G:\\'):
        try: u = shutil.disk_usage(d); print(f'Disco {d} {u.used / 2**30:.0f} GB usados, {u.free / 2**30:.0f} GB livres')
        except Exception: pass
    ps = subprocess.run(['powershell', '-NoProfile', '-Command', "Get-Process | Group-Object ProcessName | ForEach-Object { '{0}|{1}|{2}' -f $_.Name,$_.Count,[int](($_.Group|Measure-Object WorkingSet64 -Sum).Sum/1MB) } | Sort-Object { [int]($_.Split('|')[2]) } -Descending | Select-Object -First 8"], capture_output=True, text=True).stdout.strip().split('\n')
    print('Maiores programas (nome|processos|MB): ' + ' ; '.join(x.strip() for x in ps))
    w = workers(l)
    print(f'RECOMENDACAO: WORKERS={w}' + (' (RAM apertada: fechar Edge/ChatGPT desktop nao usados antes de lote)' if l < 9 else ''))
    if l < 5: print('ALERTA: RAM critica: nao iniciar render/Remotion/whisper agora.')

def temp(dias, aplica=False):
    corte = time.time() - dias * 86400; tot = 0; n = 0; linhas = []
    for pat in ('pers_real*', 'mapas_real*', 'cutx_real*', 'intro_real*', 'hook_real*'):
        for d in glob.glob(f'extrair/_trabalho/{pat}'):
            if not os.path.isdir(d) or os.path.getmtime(d) > corte: continue
            nome = os.path.basename(d).split('_')[-1]
            if not os.path.exists(f'extrair/_trabalho/finalizado_{nome}.txt') and not os.path.exists(f'extrair/postar/v3_{nome}.mp4'): continue   # so de video ja finalizado
            sz = sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(d) for f in fs)
            tot += sz; n += 1; linhas.append((sz, d))
    linhas.sort(reverse=True)
    print(f'TEMP de videos finalizados (> {dias:g} dias): {n} pastas, {tot / 2**30:.1f} GB liberaveis (SO RELATORIO; apagar so com a liberacao do usuario).')
    for sz, d in linhas[:8]: print(f'  {sz / 2**20:.0f} MB  {d}')
    if aplica:   # (17/11, usuario: 'pode finalizar, sem medo') apaga SO essas pastas temporarias de videos ja finalizados (nunca banco\, banco_novo\ nem extrair\postar)
        for sz, d in linhas: shutil.rmtree(d, ignore_errors=True)
        print(f'APAGADAS {n} pastas temporarias ({tot / 2**30:.1f} GB liberados)')

def protegidos():
    """realN que NAO podem perder o temporario: videos no PDA, em producao (log mexido nas ultimas 12 h) e o real351 (referencia)."""
    import re
    P = {'351'}
    try:
        for f in os.listdir(r'G:\Meu Drive\PDA'): P |= set(re.findall(r'real(\d+)', f))
    except Exception: pass
    for lf in glob.glob('extrair/_trabalho/real*_log.txt') + glob.glob('extrair/_trabalho/montar_real*.log') + glob.glob('extrair/_trabalho/*real*_run*.txt'):
        if time.time() - os.path.getmtime(lf) < 12 * 3600:
            P |= set(re.findall(r'real(\d+)', os.path.basename(lf)))
    for d in glob.glob('extrair/_trabalho/*real*'):
        if os.path.isdir(d) and time.time() - os.path.getmtime(d) < 12 * 3600: P |= set(re.findall(r'real(\d+)', os.path.basename(d)))
    return P

def enxuga(aplica=False):
    """(usuario 17/11: 'pode tocar bala') apaga os TEMPORARIOS (pers_/intro_/cutx_/leve_/mapas_/hook_/v*_real) de TODOS os videos, menos os protegidos (PDA, em producao, referencia). Bases de redub vao ao _lixo (reversivel). Nunca banco\, banco_novo\, extrair\postar, audios."""
    import re
    P = protegidos(); tot = 0; n = 0; alvo = []
    for pat in ('pers_real*', 'mapas_real*', 'cutx_real*', 'intro_real*', 'hook_real*', 'leve_real*', 'v*_real*'):
        for d in glob.glob(f'extrair/_trabalho/{pat}'):
            if not os.path.isdir(d): continue
            m = re.search(r'real(\d+)', os.path.basename(d))
            if not m or m.group(1) in P: continue
            sz = sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(d) for f in fs); alvo.append((sz, d)); tot += sz; n += 1
    print(f'ENXUGAR temporarios: {n} pastas, {tot / 2**30:.1f} GB (protegidos: {len(P)} videos: {", ".join(sorted(P, key=int)[:20])})')
    br = 'extrair/_bases_redub'; bsz = sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(br) for f in fs) if os.path.isdir(br) else 0
    print(f'Bases de redub: {bsz / 2**30:.1f} GB -> _lixo/bases_redub_{time.strftime("%d-%m")} (reversivel)')
    if aplica:
        for sz, d in alvo: shutil.rmtree(d, ignore_errors=True)
        if os.path.isdir(br):
            dst = os.path.join('_lixo', 'bases_redub_' + time.strftime('%d-%m')); os.makedirs('_lixo', exist_ok=True); shutil.move(br, dst); os.makedirs(br, exist_ok=True)
        print(f'FEITO: {tot / 2**30:.1f} GB de temporarios apagados; bases de redub movidas ao _lixo ({bsz / 2**30:.1f} GB; esvaziar o _lixo libera de vez)')

def esvazia_lixo():
    """(usuario 17/11: 'o que ja esta na lixeira pode apagar') esvazia SO a pasta local _lixo (nunca Drive, banco\, banco_novo\, extrair\postar). Registra em lixo_log.txt."""
    tot = sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk('_lixo') for f in fs) if os.path.isdir('_lixo') else 0
    for e in os.listdir('_lixo'): shutil.rmtree(os.path.join('_lixo', e), ignore_errors=True)
    open('lixo_log.txt', 'a', encoding='utf-8').write(time.strftime('%Y-%m-%d %H:%M') + f' _lixo ESVAZIADO a pedido do usuario ({tot / 2**30:.1f} GB)' + chr(10))
    print(f'_lixo esvaziado: {tot / 2**30:.1f} GB liberados')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'status': status()
    elif a and a[0] == 'temp': temp(float(a[1]) if len(a) > 1 and a[1] != '--aplica' else 3, '--aplica' in a)
    elif a and a[0] == 'lixo' and '--aplica' in a: esvazia_lixo()
    elif a and a[0] == 'enxuga': enxuga('--aplica' in a)
    else: print(__doc__)
