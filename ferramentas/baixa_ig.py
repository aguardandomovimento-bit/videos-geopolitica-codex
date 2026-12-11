r"""(Sonnet 14/11) Baixa videos do INSTAGRAM (conta descartavel do usuario; yt-dlp funciona SEM login/cookies em posts publicos) e recorta 1-2 takes de 2 s por video (PORVID) => banco com MUITOS videos diferentes por pessoa.
uso (venv-whisper): python ferramentas\baixa_ig.py <pasta_pessoa> <url1> [<url2> ...]   (ou  --arquivo urls.txt)
Identidade = a pagina/perfil de onde veio a URL (conferida por quem passou a lista), NUNCA o rosto. Brutos em banco_novo\_entrada\ig_<pasta>; nada e apagado."""
import os, sys, subprocess, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe'); E = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'PORVID': os.environ.get('PORVID', '1'), 'DEDUP': '1'}
a = sys.argv[1:]; pasta = a[0]; urls = a[1:]
if urls and urls[0] == '--arquivo': urls = [l.strip() for l in open(urls[1], encoding='utf-8') if l.strip().startswith('http')]
D = os.path.join('banco_novo', '_entrada', 'ig_' + pasta); os.makedirs(D, exist_ok=True); antes = set(glob.glob(os.path.join(D, '*.*')))
for u in urls:
    r = subprocess.run([PY, '-m', 'yt_dlp', '-q', '--no-warnings', '--no-playlist', '--max-filesize', '120M', '-f', 'bv*[height<=1080][ext=mp4]/b[ext=mp4]/b', '-o', os.path.join(D, '%(id)s.%(ext)s'), u], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode: print('sem video/erro:', u, (r.stderr or '')[-90:].strip(), flush=True)
novos = sorted(f for f in glob.glob(os.path.join(D, '*.*')) if f not in antes and f.lower().endswith(('.mp4', '.mov', '.webm')))
print(pasta, 'videos novos:', len(novos), flush=True)
if novos: subprocess.run([PY, 'ferramentas/recortar_pessoa.py', pasta] + novos + ['--max', str(len(novos) * int(E['PORVID']))], env=E)
