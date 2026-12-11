r"""(usuario 14/11 tarde) REGRA 24 H: no mesmo periodo de 24 h NADA se repete entre videos: takes de personagem, b-rolls, fotos, animacoes, cutout gigante.
Fonte 1: extrair\_trabalho\realN_log.txt modificados nas ultimas 24 h (todo montador grava o que usou).
Fonte 2: extrair\_usados_24h.jsonl (cutouts, takes do split da intro, variantes de animacao, o que nao cai no log).
uso: from usados24 import bloqueados, registra
     bloqueados(nome_atual) -> set de NOMES DE ARQUIVO (basename) usados por OUTROS videos nas ultimas 24 h
     registra(nome, [arquivos], tipo)"""
import os, re, glob, json, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(R, 'extrair', '_usados_24h.jsonl'); JAN = 24 * 3600
RX = re.compile(r'[\w\-.]+?\.(?:mp4|jpg|jpeg|png|mov|webm)', re.I)
def bloqueados(nome=None):
    agora = time.time(); u = set()
    for lf in glob.glob(os.path.join(R, 'extrair', '_trabalho', 'real*_log.txt')):
        if agora - os.path.getmtime(lf) > JAN or (nome and os.path.basename(lf) == f'{nome}_log.txt'): continue
        try: u |= set(RX.findall(open(lf, encoding='utf-8', errors='ignore').read()))
        except Exception: pass
    if os.path.exists(REG):
        for l in open(REG, encoding='utf-8', errors='ignore'):
            try: d = json.loads(l)
            except Exception: continue
            if agora - d.get('ts', 0) <= JAN and d.get('video') != nome: u.add(os.path.basename(d.get('arq', '')))
    u.discard(''); return u
def registra(nome, arqs, tipo):
    with open(REG, 'a', encoding='utf-8') as fh:
        for a in arqs:
            if a: fh.write(json.dumps({'ts': time.time(), 'video': nome, 'tipo': tipo, 'arq': os.path.basename(str(a).replace(chr(92), '/'))}, ensure_ascii=False) + '\n')
