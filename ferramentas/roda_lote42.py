r"""(Sonnet 14/11) Roda o lote de textos pre-escritos: le extrair\_trabalho\lote42\b*.txt (blocos '### pessoa' + texto), cria textos\realN.txt e roda criar_audio.py tudo realN pessoa.
Pula blocos ja feitos (extrair\_trabalho\lote42\feitos.txt guarda o hash). Log: extrair\_trabalho\lote42\roda.log. uso (venv-whisper): python ferramentas\roda_lote42.py [maximo]"""
import os, sys, re, glob, hashlib, subprocess, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); sys.path.insert(0, 'ferramentas')
PY = os.path.join(ROOT, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe'); D = os.path.join('extrair', '_trabalho', 'lote42'); FE = os.path.join(D, 'feitos.txt')
E = {**os.environ, 'PYTHONIOENCODING': 'utf-8', 'FORCE': '1'}   # lote ja planejado proporcional ao banco (usuario: banco maior = mais videos)
mx = int(sys.argv[1]) if len(sys.argv) > 1 else 999
feitos = set(open(FE, encoding='utf-8').read().split()) if os.path.exists(FE) else set()
def proximo_n():
    ns = [int(m.group(1)) for f in glob.glob('audios/real*.mp3') for m in [re.match(r'.*real(\d+)', os.path.basename(f))] if m]
    ns += [int(m.group(1)) for f in glob.glob('extrair/postar/v3_real*.mp4') for m in [re.search(r'real(\d+)', f)] if m]
    ns += [int(m.group(1)) for f in glob.glob('textos/real*.txt*') for m in [re.match(r'.*real(\d+)', os.path.basename(f))] if m]
    return max(ns) + 1
n_ok = 0
for f in sorted(glob.glob(os.path.join(D, 'b*.txt'))):
    blocos = re.split(r'^### ', open(f, encoding='utf-8').read(), flags=re.M)[1:]
    for b in blocos:
        pessoa, txt = b.split('\n', 1); pessoa = pessoa.strip(); txt = txt.strip(); h = hashlib.md5(txt.encode()).hexdigest()[:10]
        if h in feitos: continue
        if n_ok >= mx: sys.exit(0)
        n = 'real%d' % proximo_n(); t0 = time.time()
        open('textos/%s.txt' % n, 'w', encoding='utf-8', newline='\n').write(txt)
        r = subprocess.run([PY, '-u', 'ferramentas/criar_audio.py', 'tudo', n, pessoa], env=E, capture_output=True, text=True, encoding='utf-8', errors='replace')
        out = (r.stdout + r.stderr)[-500:]
        open(os.path.join(D, 'roda.log'), 'a', encoding='utf-8').write('%s %s %s rc=%s %.0fs\n%s\n' % (time.strftime('%H:%M:%S'), n, pessoa, r.returncode, time.time() - t0, out))
        print(n, pessoa, 'rc', r.returncode, flush=True)
        if r.returncode == 0: open(FE, 'a', encoding='utf-8').write(h + '\n'); n_ok += 1
        else: os.replace('textos/%s.txt' % n, 'textos/%s.txt.falhou' % n)
