r"""ORQUESTRADOR DE BLOCO (BOREAL 10/11): posta em sequencia, UM celular por vez, via rajada_tudo.py. Para NA PRIMEIRA falha (celular fica como esta; o Code assume).
uso (venv-whisper): python ferramentas\bloco_run.py <plano.json> [HH:MM inicio] [intervalo_min=10]
plano.json = [{"perfil":"opina","titulo":"AMIGO.SECREOPINA","pasta":"ronaldo","contas":[{"video":177,"icone":"tiktok","conta":"Ronaldo Batista"},{"video":178,"icone":"studio","conta":"cassio.braga37"}]}, ...]
Por video: hashtags_bloco.py (se faltar) -> copia p/ G:\Meu Drive\contas\<pasta>\realN.mp4 -> rajada_tudo (exit 0 = CONSTATADO) -> registra (REGISTRO_POSTADOS.csv + postagens_claude.txt) -> USADO=APAGADO (copias p/ _lixo\postados_<data>)."""
import sys, os, json, time, glob, shutil, subprocess, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe'); ENV = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
plano = json.load(open(sys.argv[1], encoding='utf-8-sig'))    # (MERIDIANO) tolera BOM
ini = sys.argv[2] if len(sys.argv) > 2 else None; INT = float(sys.argv[3]) if len(sys.argv) > 3 else 10
LOG = os.path.splitext(sys.argv[1])[0] + '.log'; DRIVE = r'G:\Meu Drive'; DIA = time.strftime('%d-%m')
def log(m):
    s = time.strftime('%H:%M:%S ') + m; open(LOG, 'a', encoding='utf-8').write(s + '\n'); print(s, flush=True)
if ini:
    h, m = map(int, ini.split(':')); alvo = datetime.datetime.now().replace(hour=h, minute=m, second=0, microsecond=0)
    while datetime.datetime.now() < alvo: time.sleep(5)
def hashtags(n):  # n = numero (realN) ou rotulo de texto proprio (ex.: esperanca_esq_lula)
    n = f'real{n}' if str(n).isdigit() else n; f = f'textos/{n}_postar.txt'
    if not os.path.exists(f): subprocess.run([PY, 'ferramentas/hashtags_bloco.py', n], env=ENV, capture_output=True)
    _l = [l.strip() for l in open(f, encoding='utf-8').read().split(chr(10)) if l.strip()]
    return (_l[0] + ' ' + _l[-1]) if len(_l) > 1 else _l[-1]  # (ALBA 10/11) legenda generica + hashtags (2 linhas)
def usado_apagado(n, pasta):
    nm = f'v3_real{n}' if str(n).isdigit() else n; arqd = f'real{n}.mp4' if str(n).isdigit() else n + '.mp4'
    dst = os.path.join('_lixo', 'postados_' + DIA); os.makedirs(dst, exist_ok=True)
    cand = [f'extrair/postar/{nm}.mp4', f'refinamento/{nm}.mp4', f'banco_aprovados_modelo/{nm}.mp4'] + glob.glob(f'triagem_videos/*/{nm}.mp4') + glob.glob(f'{DRIVE}/PDA/*{nm.replace("v3_", "")}[_.]*') + [f'{DRIVE}/contas/{pasta}/{arqd}']
    mv = []
    for f in cand:
        if os.path.exists(f):
            d = os.path.join(dst, os.path.basename(os.path.dirname(f)) + '__' + os.path.basename(f))
            try: shutil.move(f, d); mv.append(os.path.basename(os.path.dirname(f)))
            except Exception as e: log(f'  aviso mover {f}: {e}')
    return '+'.join(mv)
for k, cel in enumerate(plano):
    for j, ct in enumerate(cel['contas']):
        n = ct.get('video') or ct['rotulo']; src = ct.get('arq') or f'extrair/postar/v3_real{n}.mp4'; arqd = f'real{n}.mp4' if str(n).isdigit() else f'{n}.mp4'
        if not os.path.exists(src): log(f'PARAR: falta {src}'); sys.exit(2)
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout or 0)
        if dur < 61.0: log(f'PARAR: real{n} tem {dur:.1f} s (<61 s: abaixo de 60 s NAO monetiza). Trocar o video do plano.'); sys.exit(3)
        if os.path.getsize(src) > 40e6:  # (ALBA 10/11) arquivo grande trava upload no Studio: usa copia leve (original intacto)
            lv = f'extrair/_trabalho/leve_{arqd}'
            if not os.path.exists(lv): subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-c:v', 'libx264', '-crf', '25', '-preset', 'veryfast', '-maxrate', '6M', '-bufsize', '12M', '-c:a', 'copy', '-movflags', '+faststart', lv])
            src = lv
        tags = hashtags(n); pasta_dir = f"{DRIVE}/contas/{cel['pasta']}"; os.makedirs(pasta_dir, exist_ok=True)
        (os.path.exists(f'{pasta_dir}/{arqd}') and os.path.getsize(f'{pasta_dir}/{arqd}') == os.path.getsize(src)) or shutil.copy(src, f'{pasta_dir}/{arqd}'); log(f"INICIO {cel['perfil']} {ct['conta']} {n} [{ct['icone']}] {tags}")
        r = subprocess.run([PY, 'ferramentas/rajada_tudo.py', cel['perfil'], cel['titulo'], cel['pasta'], arqd, ct['icone'], tags], env=({**ENV, 'CONFIA': '1'} if cel['perfil'] == 'fla' and ct['icone'] == 'studio' else ENV), capture_output=True, text=True, encoding='utf-8', errors='replace')
        open(LOG.replace('.log', f'_real{n}_saida.txt'), 'w', encoding='utf-8').write(r.stdout[-6000:] + r.stderr[-2000:])
        if r.returncode != 0 or 'CONSTATADO' not in r.stdout.upper().replace('NAO CONSTATADO', ''):
            log(f"FALHA exit={r.returncode} {cel['perfil']} {ct['conta']} real{n}: CELULAR PODE ESTAR LIGADO. Code assume. Ultimas linhas: " + ' | '.join(r.stdout.strip().split('\n')[-3:])[:300]); sys.exit(6)
        mov = usado_apagado(n, cel['pasta'])
        open('PASSAGEM_DA_FAIXA/REGISTRO_POSTADOS.csv', 'a', encoding='utf-8').write(f"v3_real{n};{time.strftime('%d/%m/%Y')};{ct['conta']};CONSTATADO na tela pelo rajada_tudo ({ct['icone']});{mov}\n")
        open('extrair/postagens_claude.txt', 'a', encoding='utf-8').write(f"{time.strftime('%d/%m %H:%M')} BOREAL {cel['perfil']} {ct['conta']} real{n} POSTADO e CONSTATADO ({tags}); copias movidas p/ _lixo\postados_{DIA}\n")
        log(f"OK {cel['perfil']} {ct['conta']} real{n} CONSTATADO")
        if j + 1 < len(cel['contas']): time.sleep(__import__('random').uniform(420, 600))  # (usuario 10/11 tarde) 7-10 min entre contas do MESMO celular
    if k + 1 < len(plano): _iv = __import__('random').uniform(20, 30) if INT == 10 else INT; log(f'intervalo {_iv:.0f} min'); time.sleep(_iv * 60)  # (usuario 10/11 tarde) celulares diferentes: 20-30 min
log('BLOCO COMPLETO')
