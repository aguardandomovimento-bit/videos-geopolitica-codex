"""Video rapido, poucos tokens (06/11/2026). Uso (venv-whisper, na raiz do projeto):
  python ferramentas\fazer_video.py <nome> <assunto_inicial> [COMP=a,b,c] [IMG=banco_novo\_dedo\x\y.png] [--audio caminho.mp4|mp3]
Faz: (opcional) extrai mp3 do --audio -> transcreve se faltar -> checa audio REPETIDO -> monta (ESTILO=novo) -> confere duracao/ultima palavra/sync -> copia para G:\Meu Drive\PDA.
Imprime UMA linha de resultado. Nada de imagem. Falha = codigo != 0 com motivo curto."""
import sys, os, re, json, glob, random, shutil, subprocess, difflib

PY = sys.executable


def sh(*a, env=None, **k):
    return subprocess.run(a, capture_output=True, text=True, env={**os.environ, **(env or {})}, **k)


def texto(n):
    try:
        j = json.load(open(f'extrair/_audio/{n}.json', encoding='utf-8')); w = j['words']
        return re.sub(r'[^a-z ]', '', ' '.join(x['w'] for x in w).lower())
    except Exception:
        return ''


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        sys.exit(__doc__)
    nome, assunto = args[0], args[1]
    opt = {a.split('=', 1)[0]: a.split('=', 1)[1] for a in args[2:] if '=' in a and not a.startswith('--')}
    audio = args[args.index('--audio') + 1] if '--audio' in args else None
    if audio:
        mp3 = f'audios/{nome}.mp3'
        if audio.lower().endswith('.mp3'):
            shutil.copy(audio, mp3)
        else:
            sh('ffmpeg', '-v', 'error', '-y', '-i', audio, '-vn', '-q:a', '2', mp3)
    if not os.path.exists(f'extrair/_audio/{nome}.json'):
        r = sh(PY, 'ferramentas/transcrever.py', f'audios/{nome}.mp3')
        if not os.path.exists(f'extrair/_audio/{nome}.json'):
            sys.exit('ERRO transcricao: ' + r.stderr[-200:])
    t = texto(nome)
    for p in glob.glob('extrair/_audio/real*.json'):
        o = os.path.basename(p)[:-5]
        if o != nome and difflib.SequenceMatcher(None, t[:300], texto(o)[:300], autojunk=False).ratio() > 0.85:
            sys.exit(f'AUDIO REPETIDO de {o}: nao usar')
    img = opt.get('IMG')
    if not img:
        c = glob.glob('banco_novo/_dedo/*/*.png')
        img = random.choice(c) if c else '-'
    env = {'ESTILO': 'novo', 'TMAX': opt.get('TMAX', '0.30'), 'FMAX': opt.get('FMAX', '3')}
    if 'COMP' in opt:
        env['COMP'] = opt['COMP']
    out = ''
    r = None
    for tent in range(3):
        shutil.rmtree(f'extrair/_trabalho/sync_{nome}', ignore_errors=True)
        r = sh(PY, 'ferramentas/montar_sync.py', nome, assunto, img, env=env)
        out = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ''
        if os.path.exists(f'extrair/postar/{nome}_v2.mp4') and out.startswith('{'):
            break
    if not out.startswith('{'):
        sys.exit('ERRO montagem: ' + ((r.stderr[-300:] if r else '') or 'sem saida'))
    rel = eval(out)
    f = f'extrair/postar/{nome}_v2.mp4'
    dur = float(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f).stdout)
    w = json.load(open(f'extrair/_audio/{nome}.json', encoding='utf-8'))['words']
    dif = dur - w[-1]['e']
    ok = dur >= 60 and dif <= 0.8 and rel['sync'] >= 70
    if ok:
        os.makedirs(r'G:\Meu Drive\PDA', exist_ok=True)
        shutil.copy(f, rf'G:\Meu Drive\PDA\{nome}_v2.mp4')
    print(f"{'OK' if ok else 'REVISAR'} {nome}: {dur:.1f}s (voz termina {dif:+.1f}s), sync {rel['sync']}%, slots {rel['slots']}, img {os.path.basename(img)}{'' if ok else ' -> NAO copiado ao PDA'}")


main()
