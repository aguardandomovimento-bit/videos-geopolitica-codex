"""finaliza.py [--teste] [--sem-trilha] N [N ...]  -> intro pop no 1o take (0,8 s) + trilha audivel. Backup do original em extrair\_trabalho\_backup_pre_finaliza_13-11."""
import sys, os, subprocess, shutil, glob
ROOT = r'C:\Users\namor\videos-geopolitica'; os.chdir(ROOT)
BK = r'extrair\_trabalho\_backup_pre_finaliza_13-11'; os.makedirs(BK, exist_ok=True)
os.environ.setdefault('DEDO', '0')   # (usuario 18/11) a intro nova (HOOK_H) ja traz a foto do dedo + fogos embaixo: hook_fx nao pode por outra por cima
args = sys.argv[1:]; teste = '--teste' in args; sem_tri = ('--sem-trilha' in args) or os.environ.get('TRILHA') != '1'   # (usuario 19/11) NUNCA inserir trilha propria: so a trilha do proprio audio extraido
nums = [a for a in args if not a.startswith('--')]
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())
def mean(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'volumedetect', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return [l.split('mean_volume:')[1].strip() for l in r.splitlines() if 'mean_volume' in l][0]
IT, Z = 0.8, 0.22   # duracao e intensidade do pop de introducao   # (usuario 21/11) capa no 0: o pop so comeca em 0,1 s (gte(t,0.1) no scale); antes o quadro 0 saia ampliado e cortava a capa
REG = 'musica/_trilhas_usadas.csv'   # 13/11: trilha NAO repete no lote (real215 "trilha sonora repetida"); checklist_video.py A14 confere
def escolhe_trilha(n):
    import csv, re
    reg = list(csv.reader(open(REG, encoding='utf-8'))) if os.path.exists(REG) else []
    for r in reversed(reg):
        if r and r[0] == f'real{n}': return f'musica/{r[1]}'   # refazer o mesmo video mantem a trilha
    todas = sorted(glob.glob('musica/trilha_*.mp3'), key=lambda f: int(re.search(r'(\d+)', os.path.basename(f)).group(1)))
    recentes = [r[1] for r in reg[-(len(todas) - 1):]] if len(todas) > 1 else []
    livres = [f for f in todas if os.path.basename(f) not in recentes] or todas
    return livres[int(n) % len(livres)]
for n in nums:
    src = max(glob.glob(f'extrair/postar/*real{n}.mp4'), key=os.path.getmtime); d = dur(src)
    st = sem_tri or (os.path.exists(f'audios/real{n}_orig.mp3') and os.environ.get('TRILHA') != '1')   # (usuario 14/11 tarde) AUDIO DE TERCEIROS (bloco_prep cria realN_orig.mp3) = SEM MUSICA ('essa musica e pessima; quando extrair audio nao precisa inserir musica')
    tri = escolhe_trilha(n); tmp = src[:-4] + ('_TESTE.mp4' if teste else '_fin_tmp.mp4')
    vf = (f"[0:v]split[a][b];[a]trim=0:{IT},setpts=PTS-STARTPTS,scale=w='1080*(1+{Z}*pow(max(0,1-t/{IT}),2)*gte(t,0.04))':h=-2:eval=frame,crop=1080:1920,setsar=1[h];"
          f"[b]trim=start={IT},setpts=PTS-STARTPTS,setsar=1[t];[h][t]concat=n=2:v=1:a=0[v]")
    inp = ['-i', src]; af = ''
    if not st:
        inp += ['-stream_loop', '-1', '-i', tri]
        af = f";[1:a]volume=0.35,afade=t=in:d=1.5,afade=t=out:st={max(0, d - 2.5):.2f}:d=2.5[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]"
    amap = ['-map', '[a]'] if af else ['-map', '0:a']
    cmd = ['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', vf + af, '-map', '[v]'] + amap + ['-t', f'{d:.2f}', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', tmp]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode or abs(dur(tmp) - d) > 0.3: print(n, 'FALHOU', r.stderr[-400:]); continue
    if teste: print(f'real{n} TESTE ok {tmp} | media {mean(src)} -> {mean(tmp)}'); continue
    shutil.copy2(src, os.path.join(BK, os.path.basename(src))); os.replace(tmp, src)
    if not st and not any(l.startswith(f'real{n},') for l in (open(REG, encoding='utf-8') if os.path.exists(REG) else [])):
        open(REG, 'a', encoding='utf-8').write(f'real{n},{os.path.basename(tri)}\n')
    if os.environ.get('HFX', '1') != '0':   # (usuario 16/11) EFEITOS DO GANCHO que ele fazia no CapCut (Depuracao): ferramentas\hook_fx.py
        _pf = f'extrair/_trabalho/pessoa_real{n}.txt'; _ps = os.environ.get('HFX_PESSOA') or (open(_pf, encoding='utf-8').read().strip() if os.path.exists(_pf) else '')
        _hx = src[:-4] + '_hfx.mp4'; _r = subprocess.run([r'ferramentas\.venv-whisper\Scripts\python.exe', 'ferramentas/hook_fx.py', src, _hx, _ps, str(n)], capture_output=True, text=True, encoding='utf-8', errors='replace')
        if _r.returncode == 0 and os.path.exists(_hx) and abs(dur(_hx) - d) < 0.3: os.makedirs('extrair/_trabalho/_pre_hfx', exist_ok=True); shutil.copy2(src, 'extrair/_trabalho/_pre_hfx/' + os.path.basename(src)); os.replace(_hx, src)   # (16/11) guarda a versao SEM gancho p/ refazer so o hook_fx; print((_r.stdout or '').strip()[-300:])
        else: print('ALERTA_HFX', n, (_r.stderr or _r.stdout or '')[-300:])
    print(f'real{n}: {os.path.basename(src)} | media {mean(src)} | {d:.1f}s | intro+{"sem trilha extra" if st else os.path.basename(tri)}')
