r"""Envia vídeos para o Drive do Samuel (API) e compartilha a pasta da conta de destino.
uso (python do venv: ferramentas\.venv-whisper\Scripts\python.exe):
  drive.py login                         -> autoriza uma vez (abre o navegador; o usuário clica em permitir)
  drive.py enviar <arquivo.mp4> <conta>  -> sobe para Meu Drive\contas\<conta>\ e garante que a pasta está compartilhada com o e-mail da conta
  drive.py lixeira <conta> <nome.mp4>    -> manda o arquivo da pasta da conta para a LIXEIRA (nunca apaga de vez)
  drive.py listar [conta]                -> lista o que há nas pastas
Contas e e-mails: ferramentas\drive_contas.json. Credenciais em ferramentas\.drive\ (NUNCA imprimir, comitar ou copiar para backup)."""
import os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'ferramentas', '.drive')
SECRET = os.path.join(DIR, 'client_secret.json')
TOKEN = os.path.join(DIR, 'token.json')
CONTAS = os.path.join(ROOT, 'ferramentas', 'drive_contas.json')
SCOPES = ['https://www.googleapis.com/auth/drive']


def creds(login=False):
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    c = None
    if os.path.exists(TOKEN):
        c = Credentials.from_authorized_user_file(TOKEN, SCOPES)
    if c and c.expired and c.refresh_token:
        c.refresh(Request())
    if not c or not c.valid:
        if not login:
            sys.exit('Sem autorização válida: rode "drive.py login" (o usuário clica em permitir).')
        from google_auth_oauthlib.flow import InstalledAppFlow
        c = InstalledAppFlow.from_client_secrets_file(SECRET, SCOPES).run_local_server(port=0, prompt='consent')
    open(TOKEN, 'w').write(c.to_json())
    return c


def svc():
    from googleapiclient.discovery import build
    return build('drive', 'v3', credentials=creds(), cache_discovery=False)


def achar_pasta(s, nome, pai=None):
    q = f"mimeType='application/vnd.google-apps.folder' and name='{nome}' and trashed=false"
    q += f" and '{pai}' in parents" if pai else " and 'root' in parents"
    r = s.files().list(q=q, fields='files(id,name)', pageSize=5).execute().get('files', [])
    return r[0]['id'] if r else None


def pasta(s, nome, pai=None):
    i = achar_pasta(s, nome, pai)
    if i:
        return i
    meta = {'name': nome, 'mimeType': 'application/vnd.google-apps.folder'}
    meta['parents'] = [pai] if pai else ['root']
    return s.files().create(body=meta, fields='id').execute()['id']


def garante_compartilhada(s, pid, email):
    ps = s.permissions().list(fileId=pid, fields='permissions(emailAddress,role)').execute().get('permissions', [])
    if any((p.get('emailAddress') or '').lower() == email.lower() for p in ps):
        return False
    s.permissions().create(fileId=pid, body={'type': 'user', 'role': 'writer', 'emailAddress': email}, sendNotificationEmail=True, fields='id').execute()
    return True


def contas():
    return json.load(open(CONTAS, encoding='utf-8'))


def enviar(arq, conta, sub=None):
    from googleapiclient.http import MediaFileUpload
    cs = contas()
    if conta not in cs:
        sys.exit(f'conta desconhecida: {conta}. Disponíveis: {", ".join(cs)}')
    s = svc()
    pid = pasta(s, conta, pasta(s, 'contas'))
    novo = garante_compartilhada(s, pid, cs[conta])
    if sub:
        pid = pasta(s, sub, pid)
    nome = os.path.basename(arq)
    ja = s.files().list(q=f"name='{nome}' and '{pid}' in parents and trashed=false", fields='files(id)').execute().get('files', [])
    if ja:
        print(f'já existe em {conta}: {nome} (não reenviei)')
        return
    m = MediaFileUpload(arq, mimetype='video/mp4', resumable=True, chunksize=16 * 1024 * 1024)
    s.files().create(body={'name': nome, 'parents': [pid]}, media_body=m, fields='id').execute()
    print(f'OK {nome} -> contas/{conta}' + ('/' + sub if sub else '') + (' (pasta compartilhada agora com ' + cs[conta] + ')' if novo else ''))


def lixeira(conta, nome):
    s = svc()
    pid = achar_pasta(s, conta, achar_pasta(s, 'contas'))
    for f in s.files().list(q=f"name='{nome}' and '{pid}' in parents and trashed=false", fields='files(id)').execute().get('files', []):
        s.files().update(fileId=f['id'], body={'trashed': True}).execute()
        print('na lixeira:', nome)



PERMITIDAS = {'aprovados', 'curtinhos', 'vigia', 'PDA'}   # esvaziar: so estas pastas da raiz (NUNCA Suporte nem contas)


def esvaziar(nome, manter=()):
    if nome not in PERMITIDAS:
        sys.exit(f'pasta nao permitida: {nome} (permitidas: {", ".join(sorted(PERMITIDAS))})')
    s = svc(); pid = achar_pasta(s, nome)
    if not pid:
        sys.exit(f'pasta {nome} nao encontrada na raiz (o app so enxerga o que ele mesmo criou? conferir escopo)')
    n = 0; tok = None
    while True:
        r = s.files().list(q=f"'{pid}' in parents and trashed=false", fields='nextPageToken,files(id,name)', pageSize=200, pageToken=tok).execute()
        for f in r.get('files', []):
            if f['name'] in manter:
                continue
            s.files().update(fileId=f['id'], body={'trashed': True}).execute(); n += 1
        tok = r.get('nextPageToken')
        if not tok:
            break
    print(f'{nome}: {n} itens na lixeira (preservados: {", ".join(manter) or "nenhum"})')


def listar(conta=None):
    s = svc()
    raiz = achar_pasta(s, 'contas')
    for c in ([conta] if conta else contas()):
        pid = achar_pasta(s, c, raiz)
        fs = s.files().list(q=f"'{pid}' in parents and trashed=false", fields='files(name,size)').execute().get('files', []) if pid else []
        print(c + ':', ', '.join(f"{f['name']} ({int(f.get('size', 0)) // 1048576} MB)" for f in fs) or '(vazia)')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == 'login':
        creds(login=True)
        print('autorizado')
    elif a[0] == 'enviar' and len(a) in (3, 4):
        enviar(a[1], a[2], a[3] if len(a) == 4 else None)
    elif a[0] == 'lixeira' and len(a) == 3:
        lixeira(a[1], a[2])
    elif a[0] == 'esvaziar' and len(a) >= 2:
        esvaziar(a[1], tuple(a[2:]))
    elif a[0] == 'listar':
        listar(a[1] if len(a) > 1 else None)
    else:
        sys.exit(__doc__)

