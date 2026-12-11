r"""Cliente enxuto para Google AI Studio (Gemini API + Video Omni Flash).
Lê GEMINI_API_KEY do ambiente ou do .env na raiz do projeto (nunca imprime a chave).
Uso:
  python ferramentas\gemini_studio.py status
  python ferramentas\gemini_studio.py texto "Resuma em 3 frases..." [gemini-3.5-flash-lite]
  .\ferramentas\.venv-whisper\Scripts\python.exe ferramentas\gemini_studio.py video "prompt..." --output saida.mp4 [--duration 10] [--aspect-ratio 9:16]
"""
import json, os, subprocess, sys, urllib.request, urllib.error

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OMNI_SCRIPT = os.path.join(
    os.path.expanduser('~'),
    r'.gemini\config\plugins\gemini-api\skills\gemini-omni-flash-api\scripts\video\generate_video.py',
)


def _get_key():
    key = os.environ.get('GEMINI_API_KEY', '').strip()
    if key:
        return key
    env_path = os.path.join(RAIZ, '.env')
    if os.path.exists(env_path):
        with open(env_path, encoding='utf-8', errors='ignore') as f:
            for line in f:
                s = line.strip()
                if s.startswith('GEMINI_API_KEY='):
                    return s.split('=', 1)[1].strip().strip('"').strip("'")
    return ''


def gerar_texto(prompt, modelo='gemini-3.5-flash-lite'):
    key = _get_key()
    if not key:
        raise RuntimeError('GEMINI_API_KEY ausente no .env. Crie em https://aistudio.google.com/apikey')
    url = f'https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent'
    body = json.dumps({'contents': [{'parts': [{'text': prompt}]}]}).encode('utf-8')
    req = urllib.request.Request(
        url, data=body, method='POST',
        headers={'Content-Type': 'application/json', 'x-goog-api-key': key},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'HTTP {e.code}: {e.read().decode("utf-8", "ignore")[:300]}')
    return data['candidates'][0]['content']['parts'][0]['text']


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    if cmd == 'status':
        print('GEMINI_API_KEY:', 'CONFIGURADA' if _get_key() else 'AUSENTE (.env)')
    elif cmd == 'texto':
        mod = sys.argv[3] if len(sys.argv) > 3 else 'gemini-3.5-flash-lite'
        print(gerar_texto(sys.argv[2], mod))
    elif cmd == 'video':
        key = _get_key()
        if not key:
            raise RuntimeError('GEMINI_API_KEY ausente no .env. Crie em https://aistudio.google.com/apikey')
        if not os.path.exists(OMNI_SCRIPT):
            raise FileNotFoundError(f'Script Omni nao encontrado: {OMNI_SCRIPT}')
        env = os.environ.copy()
        env['GEMINI_API_KEY'] = key
        venv_py = os.path.join(RAIZ, 'ferramentas', '.venv-whisper', 'Scripts', 'python.exe')
        py = venv_py if os.path.exists(venv_py) else sys.executable
        raise SystemExit(subprocess.call([py, OMNI_SCRIPT] + sys.argv[2:], env=env))
    else:
        print(__doc__.strip())
