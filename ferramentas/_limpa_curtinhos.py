import sys, os
sys.path.insert(0, 'ferramentas')
import drive as D
s = D.svc(); raiz = D.achar_pasta(s, 'contas'); n = 0
for c in D.contas():
    pid = D.achar_pasta(s, c, raiz); cur = D.achar_pasta(s, 'curtinhos', pid) if pid else None
    if not cur: continue
    for f in s.files().list(q=f"'{cur}' in parents and trashed=false", fields='files(id,name)').execute().get('files', []):
        s.files().update(fileId=f['id'], body={'trashed': True}).execute(); n += 1; print('lixeira', c, f['name'])
print('total', n)
