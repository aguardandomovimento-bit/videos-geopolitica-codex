r"""(ALBA 10/11) Baixa takes NOVOS de pessoas do YouTube e recorta (recortar_pessoa.py) + fotos (fotos_pessoa.py).
uso (venv-whisper): python ferramentas\baixa_pessoas_yt.py <pasta> "<busca1>" ["<busca2>" ...]   (3 videos/busca, <=15 min, 720p so video; max 20 takes/pessoa)
Identidade = busca (nome completo + entrevista/discurso); nada e apagado; brutos em banco_novo\_entrada\yt_<pasta>."""
import os, sys, subprocess, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe'); E = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
pasta, buscas = sys.argv[1], sys.argv[2:]; D = os.path.join('banco_novo', '_entrada', 'yt_' + pasta); os.makedirs(D, exist_ok=True)
_ANTES = set(glob.glob(os.path.join(D, '*.*')))   # (12/11 tarde) yt-dlp grava mtime do upload: comparar por lista, nao por data
for b in buscas:
    subprocess.run([PY, '-m', 'yt_dlp', '-q', '--no-warnings', '--no-playlist', '--match-filter', os.environ.get('YT_FILTRO', 'duration<7200'), '-f', 'bv*[height<=720][ext=mp4]/bv*[height<=720]', '--max-downloads', os.environ.get('NVID', '2'), '--download-sections', os.environ.get('SECAO', '*00:15-03:15'), '-o', os.path.join(D, '%(id)s.%(ext)s'), f'ytsearch{os.environ.get("NBUSCA", "14")}:{b}'], env=E)
vids = sorted(f for f in glob.glob(os.path.join(D, '*.*')) if f not in _ANTES or os.environ.get('TODOS') == '1')   # (12/11 tarde) so os brutos NOVOS: antes recortava de novo todos os antigos (415 s no real131)
print(pasta, 'videos brutos:', len(vids), flush=True)
if vids: subprocess.run([PY, 'ferramentas/recortar_pessoa.py', pasta] + vids + ['--max', os.environ.get('MAXT', '20')], env=E)
if os.environ.get('SEM_FOTOS') != '1' and len(glob.glob(f'banco_novo/_fotos/{pasta}/_raw/*.jpg')) < 30: subprocess.run([PY, 'ferramentas/fotos_pessoa.py', pasta, buscas[0].split(' discurso')[0].split(' entrevista')[0], '10'], env=E)
print(pasta, 'FIM', flush=True)
