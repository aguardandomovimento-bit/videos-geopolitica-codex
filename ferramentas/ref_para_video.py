r"""(usuario 16/11) TODO video que o usuario mandou como MODELO vira, ao longo do tempo, um VIDEO NOSSO feito com base nele (copiando o estilo) e com o AUDIO DELE extraido.
REGISTRO UNICO: extrair\_trabalho\refs16\MODELOS_TRANSFORMADOS.csv  (ref;link;modelo;audio;video_feito;data) + nome do arquivo SEMPRE com o ref: ref_r67_<modelo>_<tema>.mp4
(tambem anotar no 04 e no REGISTRO do PDA). PRIORIDADE do usuario: os de MAPA (GPS r67, E SE/mapa alternativo r47-r56, mapa cartoes+selos @fatoscomfativa).
uso (venv-whisper):
  python ferramentas\ref_para_video.py lista                 -> mostra o que falta (sem audio / sem video), mapas primeiro
  python ferramentas\ref_para_video.py audio r67 [modelo]    -> baixa o video (se faltar), extrai audio p/ audios\ref_r67.mp3, transcreve, folha modelo_criativo, registra
  python ferramentas\ref_para_video.py feito r67 <arquivo.mp4> -> marca o video feito (o arquivo deve ter 'ref_r67' no nome)"""
import os, sys, re, csv, glob, time, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
RD = 'extrair/_trabalho/refs16'; LK = f'{RD}/LINKS_REFERENCIA.txt'; REG = f'{RD}/MODELOS_TRANSFORMADOS.csv'; PY = sys.executable
MAPA = ('gps', 'mapa', 'e se', 'e_se', 'alternativo', 'linha do tempo')
def links():
    out = {}
    for l in open(LK, encoding='utf-8', errors='replace'):
        m = re.search(r'\b(r\d{2,3})\b.*?(https?://\S+)', l)
        if m: out.setdefault(m.group(1), (m.group(2), l.strip()))
    return out
def reg():
    if not os.path.exists(REG): return {}
    return {r['ref']: r for r in csv.DictReader(open(REG, encoding='utf-8'), delimiter=';')}
def salva(d):
    with open(REG, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, ['ref', 'link', 'modelo', 'audio', 'video_feito', 'data'], delimiter=';'); w.writeheader(); [w.writerow(v) for _, v in sorted(d.items())]
cmd = sys.argv[1] if len(sys.argv) > 1 else 'lista'; L = links(); G = reg()
if cmd == 'lista':
    pend = [(r, L[r]) for r in L if not (G.get(r, {}).get('video_feito'))]
    pend.sort(key=lambda x: (not any(k in x[1][1].lower() for k in MAPA), x[0]))
    for r, (u, l) in pend: print(f"{r} audio={'sim' if G.get(r, {}).get('audio') else 'NAO'} | {l[:150]}")
    print(f'{len(pend)} modelos ainda sem video nosso ({sum(1 for r in G.values() if r.get("video_feito"))} feitos)')
elif cmd == 'audio':
    r = sys.argv[2]; u = L[r][0]; pasta = f'{RD}/{r}'; os.makedirs(pasta, exist_ok=True)
    v = next(iter(glob.glob(f'{pasta}/{r}.mp4') + glob.glob(f'{RD}/*/{r}.mp4')), None)
    if not v:
        subprocess.run([PY, '-m', 'yt_dlp', '-q', '-o', f'{pasta}/{r}.%(ext)s', '-f', 'mp4/best', u], check=True); v = f'{pasta}/{r}.mp4'
    a = f'audios/ref_{r}.mp3'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-vn', '-c:a', 'libmp3lame', '-q:a', '2', a], check=True)
    subprocess.run([PY, 'ferramentas/transcrever.py', a]); subprocess.run([PY, 'ferramentas/modelo_criativo.py', v])
    G[r] = {**G.get(r, {}), 'ref': r, 'link': u, 'modelo': (sys.argv[3] if len(sys.argv) > 3 else G.get(r, {}).get('modelo', '')), 'audio': a, 'data': time.strftime('%d/%m')}; salva(G)
    print('AUDIO OK', a, '| folha extrair/_trabalho/modelo_criativo_' + r + '.jpg | nome do video: ref_' + r + '_<modelo>_<tema>.mp4')
elif cmd == 'feito':
    r, arq = sys.argv[2], sys.argv[3]
    if f'ref_{r}' not in os.path.basename(arq): sys.exit(f'o nome do video tem que conter ref_{r}')
    G[r] = {**G.get(r, {'ref': r, 'link': L.get(r, ('',))[0]}), 'video_feito': arq, 'data': time.strftime('%d/%m')}; salva(G); print('REGISTRADO', r, arq)
