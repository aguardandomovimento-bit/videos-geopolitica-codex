r"""Envia vídeo ao YouTube pela API oficial (YouTube Data API v3). SÓ RODAR COM ORDEM EXPRESSA DO USUÁRIO (publicar é ação pública).
uso (venv-whisper):
  youtube.py login                                   -> autoriza o canal (o usuário escolhe o canal e clica em permitir)
  youtube.py enviar <video.mp4> "<título>" "<descrição>" [--publico|--nao-listado]   -> padrão: PRIVADO (o usuário publica no YouTube Studio)
Credenciais: ferramentas\.drive\client_secret.json (mesmo projeto Google) e ferramentas\.drive\youtube_token.json (NUNCA imprimir, comitar ou copiar).
Pré-requisito (usuário, 1x): console.cloud.google.com > projeto videos-drive > APIs > ativar "YouTube Data API v3"; tela de consentimento: adicionar o e-mail do canal como usuário de teste.
Limites: cota padrão 10.000 unidades/dia e cada upload custa ~1.600 (cerca de 6 vídeos/dia). Projeto em modo teste/não verificado: vídeos enviados ficam PRIVADOS até o app passar por auditoria."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'ferramentas', '.drive')
SECRET = os.path.join(DIR, 'youtube_client_secret.json')
if not os.path.exists(SECRET):
    SECRET = os.path.join(DIR, 'client_secret.json')  # fallback: cliente do projeto do Drive
TOKEN = os.path.join(DIR, 'youtube_token.json')
SCOPES = ['https://www.googleapis.com/auth/youtube.upload']


def creds(login=False):
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    c = Credentials.from_authorized_user_file(TOKEN, SCOPES) if os.path.exists(TOKEN) else None
    if c and c.expired and c.refresh_token:
        c.refresh(Request())
    if not c or not c.valid:
        if not login:
            sys.exit('Sem autorização do YouTube: rode "youtube.py login".')
        from google_auth_oauthlib.flow import InstalledAppFlow
        c = InstalledAppFlow.from_client_secrets_file(SECRET, SCOPES).run_local_server(port=0, prompt='consent')
    open(TOKEN, 'w').write(c.to_json())
    return c


def enviar(arq, titulo, desc, privacidade='private'):
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    yt = build('youtube', 'v3', credentials=creds())
    corpo = {'snippet': {'title': titulo[:100], 'description': desc, 'categoryId': '25'}, 'status': {'privacyStatus': privacidade, 'selfDeclaredMadeForKids': False}}
    r = yt.videos().insert(part='snippet,status', body=corpo, media_body=MediaFileUpload(arq, mimetype='video/mp4', resumable=True, chunksize=16 * 1024 * 1024)).execute()
    print('OK https://youtu.be/' + r['id'], privacidade)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a:
        sys.exit(__doc__)
    if a[0] == 'login':
        creds(login=True); print('autorizado')
    elif a[0] == 'enviar' and len(a) >= 3:
        enviar(a[1], a[2], a[3] if len(a) > 3 else '', 'public' if '--publico' in sys.argv else 'unlisted' if '--nao-listado' in sys.argv else 'private')
    else:
        sys.exit(__doc__)
