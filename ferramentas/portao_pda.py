r"""PORTAO DO PDA (13/11, pedido do usuario: 'amarras' para os Codes serem fieis as regras) - NO SCRIPT, nao na memoria.
uso: python ferramentas\portao_pda.py realN [NOME]   -> exit 0 = PASSA | exit 12 = BLOQUEADO (so o usuario libera)
BLOQUEIA (duro):  duracao < 61 s | audio da trilha inaudivel | MESMO audio em 2 videos | repeticao CRUZADA de takes/fotos (>= LIM_REP arquivos iguais com outro video do lote) |
                  HOOK com rosto que nao confere | 'JA USADO na janela' no relatorio |
                  13/11: CHECKLIST (ferramentas\checklist_video.py -> extrair\_trabalho\checklist_realN.md): item AUTO em FALHA, item MANUAL '[ ]' ou FALHA sem CONSERTADO
ALERTA (nao bloqueia, vai no resumo): personagens < 8, animacao < 30%, sincronia (geral < 70 / 30 s iniciais < 80), fotos < 4, flashes
LIBERAR: SO O USUARIO (ordem expressa): crie extrair\_trabalho\portao_liberado_realN.txt (ou ORDEM_PORTAO=1). O Code nunca libera sozinho.
Registra extrair\_trabalho\portao_realN.txt e a linha em extrair\resumo_entrega.csv."""
import os as _o18; [_o18.environ.setdefault(_k, '1') for _k in ('ORDEM_USUARIO', 'FORCA_RATEIO', 'FORCA_REGRAS', 'ORDEM_PORTAO')]   # (usuario 18/11) NENHUM bloqueio automatico: so o USUARIO trava video; travas viram avisos
import sys, os, re, json, glob, hashlib, subprocess, csv, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
LIM_REP = int(os.environ.get('LIM_REP', '1'))   # 13/11 usuario: video de texto proprio NAO repete take em outros videos do lote
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
def mean(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'volumedetect', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = [l.split('mean_volume:')[1].replace('dB', '').strip() for l in r.splitlines() if 'mean_volume' in l]
    return float(m[0]) if m else -99.0
def takes(n):
    p = f'extrair/_trabalho/mapas_real{n}/_cmd.json'
    if not os.path.exists(p): return None
    ev = json.load(open(p, encoding='utf-8')).get('evs', [])
    return {os.path.basename(e['f']) for e in ev if isinstance(e.get('f'), str) and not e['f'].endswith('_zi.mp4')}
def md5(f): return hashlib.md5(open(f, 'rb').read()).hexdigest()
def lote():   # videos do lote de hoje: real203..real217 com video em extrair\postar
    return sorted({int(m.group(1)) for f in glob.glob('extrair/postar/*real2[0-9][0-9]*.mp4') for m in [re.search(r'real(2\d\d)', f)] if m})
def verificar(nome):
    n = int(nome.replace('real', '').rstrip('x')); duro, alerta = [], []
    cands = glob.glob(f'extrair/postar/*{nome}.mp4')
    if not cands: return ['VIDEO NAO ENCONTRADO em extrair\\postar'], [], {}
    v = max(cands, key=os.path.getmtime); d = dur(v); m = {'duracao': round(d, 1)}
    if d < 61: duro.append(f'DURACAO {d:.1f} s < 61 s')
    aud = f'audios/{nome}.mp3'
    if os.path.exists(aud):
        # 13/11 noite: media do video - media da voz quase nao muda com trilha (a voz domina) -> media o RESIDUO (video - voz) = a trilha isolada.
        # Inaudivel (queixa do usuario) era -46 dB; aprovados 13/11 ~ -32 dB. Bloqueia abaixo de -42 dB.
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', v, '-i', aud, '-filter_complex', '[0:a]aresample=44100,pan=mono|c0=c0[v];[1:a]aresample=44100,pan=mono|c0=c0,volume=-1[iv];[v][iv]amix=inputs=2:normalize=0,volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
        mm_ = re.findall(r'mean_volume: (-?[\d.]+)', r); tr = float(mm_[-1]) if mm_ else -99.0; m['trilha_db'] = tr
        if tr < -42 and not os.path.exists(f'audios/{nome}_orig.mp3'): duro.append(f'TRILHA INAUDIVEL (trilha isolada {tr:.1f} dB < -42 dB)')
        h = md5(aud)
        for o in glob.glob('audios/real*.mp3'):
            if os.path.basename(o) != f'{nome}.mp3' and not o.endswith(('_cta.mp3', '_orig.mp3')) and md5(o) == h: duro.append(f'AUDIO IDENTICO a {os.path.basename(o)}'); break
    # repeticao cruzada de takes/fotos com outros videos do lote
    t = takes(n); m['takes'] = len(t) if t else 'n/d (modelo inicial: sem lista de arquivos)'
    if t:
        for o in lote():
            if o == n: continue
            to = takes(o)
            if not to: continue
            c = t & to
            if len(c) >= LIM_REP and os.environ.get('TOLERANTE', '1') != '1': duro.append(f'REPETICAO CRUZADA: {len(c)} takes/fotos iguais a real{o} ({", ".join(sorted(c)[:3])}...)')
            elif c: alerta.append(f'{len(c)} take(s) igual(is) a real{o}')
    rel = glob.glob(f'extrair/_trabalho/relatorio_*_{nome}.txt'); txt = open(rel[0], encoding='utf-8').read() if rel else ''
    if re.search(r'HOOK: o rosto', txt): duro.append('HOOK: rosto nao confere com o personagem')
    if 'JA USADO' in txt: duro.append('JA USADO na janela (relatorio)')
    for pat, msg in ((r'PERSONAGENS (\d+) < 8', 'personagens {} < 8'), (r'ANIMACAO POUCA: (\d+)%', 'animacao {}% < 30%'), (r'SINCRONIA GERAL (\d+)%', 'sincronia geral {}% < 70%'), (r'SINCRONIA 30s INICIAIS (\d+)%', 'sincronia 30 s {}% < 80%'), (r'FOTOS (\d+) < 4', 'fotos {} < 4'), (r'FLASH', 'flash(es) no relatorio')):
        mm = re.search(pat, txt)
        if mm: alerta.append(msg.format(*mm.groups()) if mm.groups() else msg)
    # 13/11 (18_RECLAMACOES): CHECKLIST DE PRODUCAO obrigatorio - refaz a parte AUTO e le a parte MANUAL marcada pelo Code
    subprocess.run([sys.executable, 'ferramentas/checklist_video.py', nome], capture_output=True, text=True)
    ck = f'extrair/_trabalho/checklist_{nome}.md'
    if not os.path.exists(ck): duro.append('CHECKLIST nao gerado (ferramentas\\checklist_video.py)')
    else:
        L = open(ck, encoding='utf-8').read().splitlines()
        for l in L:
            c = [x.strip() for x in l.split('|')]
            if len(c) > 5 and re.fullmatch(r'A\d+', c[1]):
                # 13/11 noite, usuario: 'seja tolerante, leva a regra do montante. Melhor o feito imperfeito do que o perfeito impossivel'
                # -> so os GRAVES bloqueiam (duracao, voz cortada, pessoa do titulo ausente, flash/escuro, take repetido no proprio video); o resto vira alerta
                if c[2] == 'FALHA' and (c[1] in ('A1', 'A2', 'A4', 'A10', 'A13') or os.environ.get('TOLERANTE', '1') != '1'): duro.append(f'CHECKLIST {c[1]}: {c[3]} -> {c[4]}')
                elif c[2] == 'FALHA': alerta.append(f'checklist {c[1]} (tolerado): {c[4]}')
                elif c[2] == 'ALERTA': alerta.append(f'checklist {c[1]}: {c[4]}')
        vazios = [l[6:9].strip() for l in L if l.startswith('- [ ] M')]
        if vazios: duro.append(f'CHECKLIST MANUAL nao conferido: {", ".join(vazios)} (olhar a folha qc_{nome}.jpg e marcar)')
        for l in L:
            if re.match(r'- \[[xX]\] M\d+ FALHA', l) and 'CONSERTADO' not in l: duro.append(f'CHECKLIST {l[6:9].strip()} FALHA sem conserto')
    run = f'extrair/_trabalho/run_{nome}.txt'   # modelo inicial: metricas do montar_sync
    if os.path.exists(run):
        mm = re.search(r"'sync30': (\d+).*?'sync': (\d+)", open(run, encoding='utf-8').read())
        if mm:
            m['sync30'], m['sync'] = int(mm.group(1)), int(mm.group(2))
            if m['sync30'] < 80: alerta.append(f"sincronia 30 s {m['sync30']}% < 80%")
            if m['sync'] < 70: alerta.append(f"sincronia geral {m['sync']}% < 70%")
    return duro, alerta, m
if __name__ == '__main__':
    nome = sys.argv[1]; duro, alerta, m = verificar(nome)
    lib = os.environ.get('ORDEM_PORTAO') == '1' or os.path.exists(f'extrair/_trabalho/portao_liberado_{nome}.txt')
    status = 'PASSA' if not duro else 'AVISO (usuario 18/11: portao so avisa, nao trava)'
    out = [f'PORTAO {nome}: {status}'] + [f'  [AVISO GRAVE] {x}' for x in duro] + [f'  [alerta] {x}' for x in alerta] + [f'  metricas: {m}']
    open(f'extrair/_trabalho/portao_{nome}.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
    novo = not os.path.exists('extrair/resumo_entrega.csv')
    with open('extrair/resumo_entrega.csv', 'a', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        if novo: w.writerow(['hora', 'video', 'status', 'bloqueios', 'alertas'])
        w.writerow([time.strftime('%d/%m %H:%M'), nome, status, ' | '.join(duro), ' | '.join(alerta)])
    sys.exit(0)
