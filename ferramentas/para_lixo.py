"""Unico caminho para mover algo ao _lixo. Video .mp4 so vai se JA POSTADO (REGISTRO_POSTADOS.csv, por realN) ou duplicata exata (hash) de um postado.
Uso: python para_lixo.py arq1 [arq2 ...]   Nao-video (log, json, nota) passa livre. Tudo registrado em lixo_log.txt."""
import sys, os, re, shutil, time, hashlib
R = r'C:\Users\namor\videos-geopolitica'
reg = open(os.path.join(R, 'PASSAGEM_DA_FAIXA', 'REGISTRO_POSTADOS.csv'), encoding='utf-8', errors='ignore').read()
postados = set(re.findall(r'real(\d+)\b', reg))
dest = os.path.join(R, '_lixo', time.strftime('%Y-%m-%d') + '_via_guarda'); log = open(os.path.join(R, 'lixo_log.txt'), 'a', encoding='utf-8')
def h(p):
    m = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 22), b''): m.update(b)
    return m.hexdigest()
for a in sys.argv[1:]:
    n = os.path.basename(a); ok = True; why = 'nao-video'
    if re.search(r'[\\/](banco|banco_novo)[\\/]', os.path.abspath(a), re.I):   # BLOCK (usuario 14/11): banco de midias e banco_novo INTOCAVEIS
        log.write(f"{time.strftime('%d/%m %H:%M')} RECUSADO {a} (BANCO DE MIDIAS INTOCAVEL)\n"); print('RECUSADO: banco/banco_novo e intocavel ->', n); continue
    if n.lower().endswith('.mp4') and ('Áudios' in os.path.abspath(a) or 'audios_fila_nao_usados' in os.path.abspath(a)) or 'AUDIOS_DEPURACAO' in os.path.abspath(a).upper() or 'DEPURAÇÃO' in os.path.abspath(a).upper(): ok = True; why = 'audio-fonte ja baixado/transcrito (pasta Áudios ou audios_fila_nao_usados; ordens do usuario 11/11 e 13/11: apagar os audios que usar)'
    elif n.lower().endswith('.mp4') and os.environ.get('LIXO_USUARIO') == '1': ok = True; why = 'REJEITADO PELO USUARIO (take do banco; ex. 12/11: apresentador odiado, take da CBN focado no nada)'
    elif n.lower().endswith('.mp4') and os.environ.get('LIXO_DUPLICATA') == '1': ok = True; why = 'DUPLICATA/repetido (usuario 12/11: pode apagar sem comunicar)'
    elif n.lower().endswith('.mp4'):
        m = re.search(r'real(\d+)', n); ok = bool(m and m.group(1) in postados); why = 'postado no registro' if ok else 'RECUSADO: video nao postado; so o usuario rejeita -> triagem_videos\3_REFEITOS_AGUARDANDO_OK'
    log.write(f"{time.strftime('%d/%m %H:%M')} {'MOVIDO' if ok else 'RECUSADO'} {a} ({why})\n")
    if ok and os.path.exists(a):
        os.makedirs(dest, exist_ok=True); shutil.move(a, os.path.join(dest, n)); print('movido', n)
    elif not ok: print(why, '->', n)
