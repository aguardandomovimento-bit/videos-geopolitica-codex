r"""REGRA 41 (usuario 12/11 noite) - RELOGIO DO VIDEO, strikes e standby. Usado por faz_video.py.
 - Meta 5:00; TOLERANCIA ate 6:30 (390 s). Passou de 6:30 = o video PARA e vai para STANDBY (extrair\standby\<nome>\): fica aguardando o PROXIMO Code assumir (faz_video.py realN NOME --assumir) e finalizar.
 - 3 videos entregues na TOLERANCIA = 1 STRIKE. Strike: Code se justifica (faz_video.py --justificar "texto"); o USUARIO aceita ou recusa; recusada = Code APOSENTADO SUMARIAMENTE. Enquanto houver strike nao aceito, faz_video.py nao produz nada.
 - Estados do strike em extrair\strikes.json: PENDENTE -> AGUARDANDO_USUARIO -> ACEITO | RECUSADO. SO O USUARIO muda para ACEITO/RECUSADO (o Code NUNCA usa --aceitar-strike por conta propria)."""
import os, time, subprocess, shutil, csv, json
META, TOL = int(os.environ.get('META_S', 86400)), int(os.environ.get('TOL_S', 86400))   # 13/11 noite: usuario RETIROU relogio/standby/strikes ("retirar o excesso de travas"). So mede o tempo no placar.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLACAR = os.path.join(ROOT, 'extrair', '_placar_tempo.csv'); STRIKES = os.path.join(ROOT, 'extrair', 'strikes.json'); SB = os.path.join(ROOT, 'extrair', 'standby')

def fmt(s): return f'{int(s // 60)}:{int(s % 60):02d}'
def status(seg): return 'OK' if seg <= META else ('TOLERANCIA' if seg <= TOL else 'STANDBY')
def run_t(cmd, timeout, **kw):
    """subprocess com TIMEOUT que mata a arvore inteira (node/ffmpeg filhos). -> (returncode, stdout, stderr, estourou)"""
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace', **kw)
    try:
        o, e = p.communicate(timeout=max(5, timeout)); return p.returncode, o, e, False
    except subprocess.TimeoutExpired:
        subprocess.run(['taskkill', '/F', '/T', '/PID', str(p.pid)], capture_output=True)
        try: o, e = p.communicate(timeout=10)
        except Exception: o, e = '', ''
        return -9, o or '', e or '', True
def strikes():
    """extrair/strikes.json ={"limites": {...}, "strikes": [{n, data, videos, estado, justificativa, decisao_usuario}]}"""
    try: return json.load(open(STRIKES, encoding='utf-8'))['strikes']
    except Exception: return []
def salvar_strikes(lst):
    json.dump({'limites': {'meta_s': META, 'tolerancia_s': TOL, 'tolerancias_por_strike': 3}, 'estados': 'PENDENTE -> AGUARDANDO_USUARIO -> ACEITO | RECUSADO (recusado = Code aposentado sumariamente)', 'strikes': lst}, open(STRIKES, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def strike_aberto():
    return None   # 13/11 noite: strikes retirados pelo usuario
    return next((s for s in strikes() if s['estado'] in ('PENDENTE', 'AGUARDANDO_USUARIO', 'RECUSADO')), None)
def registrar(nome, seg, rodadas):
    """grava no placar; 3 tolerancias desde o ultimo strike => novo STRIKE PENDENTE. Retorna o status."""
    st = status(seg); novo = not os.path.exists(PLACAR)
    with open(PLACAR, 'a', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        if novo: w.writerow(['data', 'video', 'segundos', 'tempo', 'status', 'rodadas', 'contado_em_strike'])
        w.writerow([time.strftime('%d/%m/%Y %H:%M'), nome, int(seg), fmt(seg), st, rodadas, 'N'])
    if st == 'TOLERANCIA':
        linhas = list(csv.reader(open(PLACAR, encoding='utf-8')))
        idx = [i for i, l in enumerate(linhas) if i and l[4] == 'TOLERANCIA' and l[6] == 'N']
        if len(idx) >= 3:
            vids = [linhas[i][1] for i in idx[:3]]
            for i in idx[:3]: linhas[i][6] = 'S'
            csv.writer(open(PLACAR, 'w', newline='', encoding='utf-8')).writerows(linhas)
            n = len(strikes()) + 1
            open(STRIKES, 'a', encoding='utf-8').write(f'STRIKE|{n}|{time.strftime("%d/%m/%Y %H:%M")}|{",".join(vids)}|PENDENTE|\n')
            print(f'*** STRIKE {n}: 3 videos na tolerancia ({", ".join(vids)}). O Code deve se justificar: faz_video.py --justificar "texto". O usuario decide; recusada = APOSENTADORIA. ***', flush=True)
    return st
def standby(nome, piloto, seg, mp4, motivo):
    d = os.path.join(SB, nome); os.makedirs(d, exist_ok=True)
    if mp4 and os.path.exists(mp4): shutil.copy(mp4, d)
    open(os.path.join(d, 'STANDBY.txt'), 'w', encoding='utf-8').write(
        f'STANDBY {nome} ({piloto}) - {time.strftime("%d/%m/%Y %H:%M")}\nTempo: {fmt(seg)} (limite {fmt(TOL)}). Motivo: {motivo}\n'
        f'Logs: extrair\\_trabalho\\faz_{piloto}_{nome}.log | folha qc em extrair\\_trabalho\\qc_*{nome}*.jpg\n'
        f'O PROXIMO CODE assume com: python ferramentas\\faz_video.py {nome} {piloto} --assumir  (relogio reinicia; nao nasce no PDA sem ORDEM)\n')
    print(f'*** STANDBY: {nome} parou em {fmt(seg)} (> {fmt(TOL)}). Fica em extrair\\standby\\{nome}\\ aguardando o proximo Code. NAO vai ao PDA. ***', flush=True)

if __name__ == '__main__':   # uso manual: relogio_video.py standby|registrar realN NOME SEGUNDOS "motivo"
    import sys
    if sys.argv[1] == 'standby': standby(sys.argv[2], sys.argv[3], float(sys.argv[4]), None, sys.argv[5] if len(sys.argv) > 5 else 'estourou o tempo')
    if sys.argv[1] == 'registrar': print(registrar(sys.argv[2], float(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 1))
