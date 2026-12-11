r"""(usuario 25/11 20:51) LIMPEZA CONTINUA (processo permanente, 60 s):
 (1) video POSTADO (linha v3_realN em REGISTRO_POSTADOS.csv) some de extrair\postar, Drive das contas e pasta de trabalho -> _lixo (ferramentas\para_lixo.py), so com nenhum celular ligado. PDA/NUVEM_* nunca.
 (2) take NOVO do Instagram/TikTok (ig_*) em banco_novo\<pasta> -> pos_download.py <pasta> <n> (rosto + peneira + TROCA 1x1: 1 entra, 1 ruim sai p/ _lixo).
Log: extrair\_trabalho\limpa_continuo.log. Estado: extrair\_trabalho\limpa_continuo_estado.json"""
import os, re, sys, json, glob, time, subprocess
R = r'C:\Users\namor\videos-geopolitica'; os.chdir(R); sys.path.insert(0, R + r'\ferramentas'); import hooklib as H
PY = R + r'\ferramentas\.venv-whisper\Scripts\python.exe'; ES = 'extrair/_trabalho/limpa_continuo_estado.json'; LOG = 'extrair/_trabalho/limpa_continuo.log'
st = json.load(open(ES)) if os.path.exists(ES) else {'banco': None, 'feitos': []}
def log(m): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + m + '\n')
def snap(): return {os.path.basename(d): sorted(os.path.basename(f) for f in glob.glob(os.path.join(d, '*.mp4')) if '_zi' not in f) for d in glob.glob('banco_novo/*') if os.path.isdir(d)}
if st['banco'] is None: st['banco'] = snap(); json.dump(st, open(ES, 'w'))
while True:
    try:
        if not H.ligados():
            reg = open('PASSAGEM_DA_FAIXA/REGISTRO_POSTADOS.csv', encoding='utf-8', errors='ignore').read()
            for n in sorted(set(re.findall(r'v3_real(\d{5})\b', reg))):
                if n in st['feitos']: continue
                alvos = glob.glob(f'extrair/postar/*real{n}*.mp4') + glob.glob(f'G:/Meu Drive/contas/*/real{n}.mp4') + glob.glob(f'audios/real{n}*.mp3') + glob.glob(f'textos/real{n}*.txt')   # (usuario 25/11) audio usado tambem sai
                if alvos:
                    r = subprocess.run([PY, 'ferramentas/para_lixo.py'] + alvos, capture_output=True, text=True, encoding='utf-8', errors='replace')
                    log(f'POSTADO real{n}: {len(alvos)} arquivo(s) p/ _lixo: ' + (r.stdout + r.stderr)[-120:].replace('\n', ' '))
                st['feitos'].append(n); json.dump(st, open(ES, 'w'))
        atual = snap()
        for p, fs in atual.items():
            novos = [f for f in fs if f not in st['banco'].get(p, [])]
            if novos:
                open('banco_novo/_ig_ids.txt', 'a', encoding='utf-8').write(''.join(os.path.splitext(f)[0] + chr(10) for f in novos))
                r = subprocess.run([PY, 'ferramentas/pos_download.py', p, str(len(novos))], capture_output=True, text=True, encoding='utf-8', errors='replace')
                log(f'BANCO {p}: {len(novos)} novo(s) -> 1x1: ' + (r.stdout + r.stderr)[-200:].replace('\n', ' '))
                st['banco'][p] = snap().get(p, [])
        st['banco'] = {**atual, **{p: st['banco'].get(p, v) for p, v in atual.items() if p in st['banco']}}
        json.dump(st, open(ES, 'w'))
    except Exception as e: log('ERRO ' + repr(e)[:150])
    open('extrair/_trabalho/limpa_continuo.hb', 'w').write(str(time.time()))
    time.sleep(60)
