"""Motor de render: recebe uma lista de slots já planejada e gera o MP4 (com ou sem áudio), log, folha de contato e histórico de uso."""
import os, sys, csv, glob, random, subprocess, shutil
from collections import Counter, defaultdict
import cv2, numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from recorte import probe, regiao, acha_rosto, caixa, filtro, THREADS
from cortes import zoom_range

W, H = 1080, 1920
HIST = os.path.join(ROOT, 'extrair', 'historico_uso.csv')
TR = ['fade', 'dissolve', 'slideleft', 'slideright', 'circleopen', 'zoomin', 'pixelize', 'fadewhite', 'wipeleft']
ZOOMS = ['zoom', 'zoomlento']  # zoom no gancho (no máx. 1 em cada 4 takes com efeito)
OUTROS = ['giro', 'tremida', 'flash', 'speed']  # so efeitos de movimento (sem mexer em cor/pelicula: nada de rgb, vinheta, p&b, contraste, saturacao), nos 15s do gancho
POS = ['zoomlento', 'punch', 'whip']  # depois dos 15s: só zoom/movimento
GANCHO_S = 15.0
DUR = {'banco': 2.0, 'fonte': 2.0, 'foto': 1.0, 'broll': 1.0}  # duração por tipo de slot (v5)
TOTAL_S = 64.0
CANTOS = {'tr': (1080 - 492 - 40, 120), 'tl': (40, 120), 'br': (1080 - 492 - 40, 1920 - 866 - 120)}  # moldura branca 492x866
SPLIT_S = 1.1  # duração da tela dividida (mediana medida nos modelos 1 a 10: 1,0 a 1,3s)
ENC = ['-an', '-r', '30', '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p']


def run(args):
    # limite de CPU: ffmpeg com -threads THREADS (4 por padrão; 8 só em 02/11/2026) no codificador e nos filtros
    a = list(args)
    a[-1:-1] = ['-threads', THREADS]
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-filter_threads', THREADS, '-filter_complex_threads', THREADS] + a, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError('ffmpeg falhou: ' + r.stderr[-600:])


def historico():
    """(uso por clipe, janelas usadas por clipe) a partir de extrair/historico_uso.csv"""
    uso, jan = Counter(), defaultdict(list)
    if os.path.exists(HIST):
        for r in csv.DictReader(open(HIST, encoding='utf-8')):
            uso[r['clipe']] += 1
            jan[r['clipe']].append(float(r['inicio_s']))
    return uso, jan


def comp_foto(vertical):
    if vertical:
        return f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1'
    return (f'split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:5[bg];'
            f'[b]scale={W}:-2:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1')


COVER = f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1'  # b-roll: corte central, sem fundo desfocado


def efeito(nm, L=2.0):
    if nm == 'zoom':
        return "scale=1404:2496,crop=1080:1920,boxblur=enable='lt(t,0.25)':luma_radius=40:luma_power=3"
    if nm == 'zoomlento':
        return "scale=w='1080*(1+0.12*t/2)':h=-2:eval=frame,crop=1080:1920"
    if nm == 'punch':  # punch-in: 1,0x -> 1,2x em 0,2s e segura
        return "scale=w='1080*if(lt(t,0.2),1+t,1.2)':h=-2:eval=frame,crop=1080:1920"
    if nm == 'whip':  # whip: o quadro entra deslizando da direita com borrão horizontal em 0,2s
        return "scale=1296:2304,crop=1080:1920:'if(lt(t,0.2),216*(1-t/0.2),0)':192,gblur=sigma=14:sigmaV=0:enable='lt(t,0.2)'"
    if nm == 'giro':
        return "scale=1296:2304,rotate='0.105*max(0,1-t/0.5)':ow=iw:oh=ih:c=black,crop=1080:1920"
    if nm == 'tremida':
        return "scale=1200:2133,crop=1080:1920:'60+10*sin(t*60)':'106+10*cos(t*53)'"
    if nm == 'flash':
        return "eq=brightness='if(lt(t,0.12),0.85,0)':eval=frame"
    if nm == 'rgb':
        return "rgbashift=rh=-18:bh=18:gv=6:enable='lt(t,0.3)'"
    if nm == 'vinheta':
        return "vignette=angle=0.45"
    if nm == 'pb':
        return "hue=s=0:enable='between(t,0.3,0.9)'"
    if nm == 'contraste':
        return "eq=contrast=1.6:brightness=-0.04:saturation=1.15"
    if nm == 'saturacao':
        return "eq=saturation=2.2:contrast=1.08"
    if nm == 'speed':
        k = (L - 0.5) / (L - 1)  # 0,5s de fonte em 1s (lento), resto acelerado; o slot continua com L
        return f"setpts='(if(lt(T-STARTT,0.5),2*(T-STARTT),1+(T-STARTT-0.5)/{k:.4f}))/TB'"
    return ''


def sorteia_efeitos(slots, R):
    """Efeitos só nos primeiros 15s (gancho), no máximo um por take; depois dos 15s só zoom lento / punch-in / whip.
    Zoom: no máximo 1 em cada 4 dos takes com efeito no gancho. Nunca o mesmo efeito em sequência."""
    N = len(slots)
    start, t = [], 0.0
    for s in slots:
        start.append(t)
        t += s['dur']
    elig = [i for i in range(N) if slots[i]['tipo'] in ('banco', 'fonte', 'broll')]
    A = [i for i in elig if start[i] < GANCHO_S]  # introducao: nenhum take seco, todos com efeito/zoom
    B = [i for i in elig if start[i] >= GANCHO_S and R.random() < 1 / 2]
    nz = max(1, len(A) // 4)
    ef = {}
    for _ in range(2000):
        zs = {0} | (set(R.sample(range(1, len(A)), min(nz - 1, len(A) - 1))) if len(A) > 1 and nz > 1 else set())
        ef = {}
        for k, i in enumerate(A):
            if k in zs:
                ef[i] = 'zoom' if i == 0 else R.choice(ZOOMS)
            else:
                ef[i] = R.choice([x for x in OUTROS if not (x == 'speed' and slots[i]['dur'] < 2)])
        for i in B:
            ef[i] = R.choice(POS)
        seq = [ef[i] for i in sorted(ef)]
        if all(a != b for a, b in zip(seq, seq[1:])):
            break
    return ef


def sorteia_transicoes(slots, R):
    """Variadas, nunca a mesma em sequência. Perto de slots de 1s: corte seco ou transição de até 0,25s."""
    N = len(slots)
    trans, ult, t0 = [], None, 0.0
    for i in range(N - 1):
        intro = t0 < GANCHO_S  # introducao (gancho): sem corte seco
        t0 += slots[i]['dur']
        curto = min(slots[i]['dur'], slots[i + 1]['dur']) < 2
        ops = [0.15, 0.2, 0.25] if curto else [0.15, 0.2, 0.25, 0.3, 0.4]
        while True:
            t = 'corte' if (R.random() < 0.35 and not intro) else R.choice(TR)
            if t != ult:
                break
        ult = t
        trans.append((t, 0.0 if t == 'corte' else R.choice(ops)))
    trans.append(('fim', 0.0))
    return trans


def juntar(itens, trs, saida, crf):
    ins, fc = [], []
    norm = 'fps=30,setsar=1,settb=AVTB,setpts=PTS-STARTPTS'
    for f, d in itens:
        ins += ['-i', f]
    fc.append(f'[0:v]{norm}[n0]')
    cur, ln = '[n0]', itens[0][1]
    for k in range(1, len(itens)):
        t, td = trs[k - 1]
        lab = f'[v{k}]'
        fc.append(f'[{k}:v]{norm}[n{k}]')
        if t == 'corte':
            fc.append(f'{cur}[n{k}]concat=n=2:v=1:a=0,settb=AVTB{lab}')
            ln += itens[k][1]
        else:
            fc.append(f'{cur}[n{k}]xfade=transition={t}:duration={td}:offset={ln - td:.3f},settb=AVTB{lab}')
            ln += itens[k][1] - td
        cur = lab
    ex = ['-movflags', '+faststart'] if crf == 18 else []
    if len(itens) == 1:
        shutil.copy(itens[0][0], saida)
        return ln
    run(ins + ['-filter_complex', ';'.join(fc), '-map', cur, '-an', '-r', '30', '-c:v', 'libx264', '-crf', str(crf),
               '-preset', 'veryfast', '-pix_fmt', 'yuv420p'] + ex + [saida])
    return ln


def abertura_dividida(ab, L, out, R):
    """Tela dividida do gancho (medida nos modelos): 2 takes de personagens diferentes, um em cada metade (1080x960), sem linha divisória,
    zoom borrado no início de cada metade, os dois trocam JUNTOS aos SPLIT_S segundos para o take de cima em tela cheia."""
    sp = SPLIT_S if L - SPLIT_S >= 0.2 else L  # slot curto (vídeo com áudio): a tela dividida ocupa o slot inteiro
    ins, fcs = [], []
    info = {}
    for k, key in enumerate(('top', 'bottom')):
        c = ab[key]
        p = c['clipe'].split('_')[0]
        src = os.path.join(ROOT, 'clipes_originais', p, c['clipe'] + '.mp4')
        d_, w, h = probe(src)
        reg = regiao(c['clipe'], w, h, src, d_)
        face = acha_rosto(src, c['ini'] + 0.9, reg)
        z = R.uniform(*zoom_range(c['clipe']))
        info[key] = (src, reg, face, z)
        ins += ['-ss', f'{c["ini"]}', '-t', f'{sp}', '-i', src]
        meia = filtro(caixa(reg, face, z, 1080 / 960), 1080, 960)
        fcs.append(f"[{k}:v]{meia},scale=1404:1248,crop=1080:960,boxblur=enable='lt(t,0.25)':luma_radius=40:luma_power=3,fps=30,format=yuv420p[h{k}]")
    if sp < L:
        src, reg, face, z = info['top']
        ins += ['-ss', f'{ab["top"]["ini"] + sp}', '-t', f'{L - sp}', '-i', src]
        fcs.append(f"[2:v]{filtro(caixa(reg, face, z))},fps=30,format=yuv420p[cheia]")
        fcs.append('[h0][h1]vstack[div];[div][cheia]concat=n=2:v=1:a=0,format=yuv420p[v]')
    else:
        fcs.append('[h0][h1]vstack,format=yuv420p[v]')
    run(ins + ['-filter_complex', ';'.join(fcs), '-map', '[v]'] + ENC + [out])
    return f'ABERTURA DIVIDIDA topo={ab["top"]["clipe"]}@{ab["top"]["ini"]}s base={ab["bottom"]["clipe"]}@{ab["bottom"]["ini"]}s (1080x960 cada, sem linha, {SPLIT_S}s, troca junta para o topo em tela cheia)'


def render(slots, nome, seed, R, audio=None, abertura=None, cabecalho=None, extra_log=None):
    """slots: lista de dicts {tipo: banco|fonte|foto|broll, arq, clipe, ini, dur, rot(opcional)}.
    abertura: {'top': {clipe, ini}, 'bottom': {clipe, ini}} para a tela dividida do slot 1. audio: (arquivo, inicio_s) ou None."""
    os.chdir(ROOT)
    N = len(slots)
    soma = sum(x['dur'] for x in slots)
    if audio is None and 'teste' not in nome and abs(soma - TOTAL_S) > 0.05:
        raise ValueError(f'soma das duracoes dos slots = {soma:.2f}s, esperado {TOTAL_S:.0f}s')
    tmp = 'extrair/_tmp'
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    trans = sorteia_transicoes(slots, R)
    efs = sorteia_efeitos(slots, R)
    log = list(cabecalho or []) + [f'video={nome} seed={seed} slots={N}', '']
    segs = []
    for i, s in enumerate(slots):
        d = round(s['dur'] + trans[i][1], 3)
        L = d
        out = f'{tmp}/seg_{i:03d}.mp4'
        ef = efs.get(i)
        fx = efeito(ef, L) if ef else ''
        tp = s['tipo']
        if i == 0 and abertura:
            desc = abertura_dividida(abertura, L, out, R)
        elif tp == 'foto':
            _, w, h = probe(s['arq'])
            zi = R.random() < 0.5
            rate = 0.0045 if s['dur'] < 1.5 else 0.0009  # foto de 1s: zoom rápido
            top = round(1 + rate * L * 30, 3) if s['dur'] < 1.5 else 1.14
            r30 = rate * 30  # zoom suave: scale por quadro (sem zoompan, que treme por arredondamento de pixel)
            z = f'min(1+{r30}*t,{top})' if zi else f'max({top}-{r30}*t,1)'
            fc = ('[0:v]' + comp_foto(h / w >= 1.7) + f",scale=2160:3840:flags=lanczos,scale=w='2*trunc(1080*({z})/2)':h='2*trunc(1920*({z})/2)':eval=frame:flags=bicubic,crop={W}:{H},fps=30,format=yuv420p[v]")
            run(['-loop', '1', '-framerate', '30', '-t', f'{L}', '-i', s['arq'], '-filter_complex', fc, '-map', '[v]'] + ENC + [out])
            desc = f'FOTO {s["arq"]} zoom={"in" if zi else "out"}'
        else:
            if tp == 'banco':
                pre, ss = '', []
                src = s['arq']
            elif tp == 'fonte':  # trecho forçado pelo roteiro: recorte inteligente na hora
                dur_, w, h = probe(s['arq'])
                reg = regiao(s['clipe'], w, h, s['arq'], dur_)
                face = acha_rosto(s['arq'], s['ini'] + L / 2, reg)
                pre = filtro(caixa(reg, face, R.uniform(*zoom_range(s['clipe']))))
                ss = ['-ss', f'{s["ini"]}']
                src = s['arq']
            else:  # broll: corte central + zoom, sem fundo desfocado
                pre = COVER
                ss = ['-ss', f'{s["ini"]}']
                src = s['arq']
            chain = ','.join(x for x in [pre, fx] if x)
            base = f'[0:v]{chain}' if chain else '[0:v]null'
            ov = s.get('overlay')
            if ov:  # moldura branca: take de outro personagem sobreposto ao take principal (dinamismo no meio do vídeo)
                x, y = CANTOS[ov['canto']]
                a0, a1 = ov['inicio'], ov['inicio'] + ov['dur']
                fc = (f'{base}[b];[1:v]scale=480:854,pad=492:866:6:6:white,setpts=PTS-STARTPTS+{a0}/TB[cam];'
                      f"[b][cam]overlay=x={x}:y={y}:enable='between(t,{a0},{a1})',format=yuv420p[v]")
                run(ss + ['-t', f'{L}', '-i', src, '-t', f'{ov["dur"]}', '-i', ov['arq'], '-filter_complex', fc, '-map', '[v]'] + ENC + [out])
            else:
                run(ss + ['-t', f'{L}', '-i', src, '-filter_complex', f'{base},format=yuv420p[v]', '-map', '[v]'] + ENC + [out])
            desc = f'{tp.upper()} {os.path.relpath(s["arq"], ROOT) if os.path.isabs(s["arq"]) else s["arq"]}'
            if tp != 'banco':
                desc += f' ini={s["ini"]}s'
            if ov:
                desc += f' | OVERLAY {os.path.basename(ov["arq"])} canto={ov["canto"]} {ov["inicio"]}s por {ov["dur"]}s'
        log.append(f'slot {i + 1:02d} {desc} efeito={ef} | dur={s["dur"]:.2f}s trans_seguinte={trans[i][0]} {trans[i][1]}s'
                   + (f' | {s["rot"]}' if s.get('rot') else ''))
        segs.append((out, d))
    # blocos de ~8 slots, unidos com a mesma regra (transição também nas junções)
    blk, bt = [], []
    for a in range(0, N, 8):
        ch = segs[a:a + 8]
        o = f'{tmp}/blk_{a // 8}.mp4'
        ln = juntar(ch, trans[a:a + len(ch) - 1], o, 14)
        blk.append((o, round(ln, 3)))
        if a + 8 < N:
            bt.append(trans[a + len(ch) - 1])
    final = f'extrair/{nome}.mp4'
    vid = f'{tmp}/video.mp4' if audio else final
    tot = juntar(blk, bt, vid, 18)
    if audio:
        run(['-i', vid, '-ss', f'{audio[1]}', '-i', audio[0], '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
             '-t', f'{tot:.3f}', '-movflags', '+faststart', final])
    log += ['', f'duracao calculada={tot:.2f}s', 'Transicoes: ' + ', '.join(f'{i + 1}->{i + 2}:{t}({d}s)' for i, (t, d) in enumerate(trans[:-1]))]
    log += list(extra_log or [])
    open(f'extrair/{nome}_log.txt', 'w', encoding='utf-8').write('\n'.join(log))
    # folha de contato: um frame por slot, no meio de cada slot
    cap = cv2.VideoCapture(final)
    cells, t0 = [], 0.0
    for i, s in enumerate(slots):
        cap.set(cv2.CAP_PROP_POS_MSEC, (t0 + s['dur'] / 2) * 1000)
        ok, fr = cap.read()
        t0 += s['dur']
        c = cv2.resize(fr, (216, 384)) if ok else np.zeros((384, 216, 3), np.uint8)
        cv2.putText(c, str(i + 1), (4, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA)
        cells.append(c)
    while len(cells) % 8:
        cells.append(np.zeros_like(cells[0]))
    cv2.imwrite(f'extrair/{nome}_contato.jpg', np.vstack([np.hstack(cells[k:k + 8]) for k in range(0, len(cells), 8)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    # histórico de uso (clipe, início da janela, vídeo)
    novo = not os.path.exists(HIST)
    if 'teste' in nome:
        shutil.rmtree(tmp, ignore_errors=True)
        return tot
    with open(HIST, 'a', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        if novo:
            w.writerow(['clipe', 'inicio_s', 'video'])
        for s in slots:
            if s['tipo'] in ('banco', 'fonte', 'broll', 'foto'):
                w.writerow([s.get('clipe') or os.path.basename(s['arq']), s.get('ini', 0), nome])
        if abertura:
            w.writerow([abertura['bottom']['clipe'], abertura['bottom']['ini'], nome])
        for sl in slots:
            if sl.get('overlay'):
                w.writerow([sl['overlay']['clipe'], sl['overlay']['ini'], nome])
    shutil.rmtree(tmp, ignore_errors=True)
    open('extrair/fotos_pendentes.txt', 'a').close()
    return tot


class BancoInsuficiente(Exception):
    """O banco não tem itens suficientes sem repetir (regras anti-repetição). Avisar o usuário em vez de repetir."""


class Reserva:
    """Itens já usados num lote: nenhum take, foto ou b-roll pode aparecer em dois vídeos do mesmo lote."""
    def __init__(self):
        self.takes, self.fotos, self.brolls = set(), set(), set()


def _lista(path):
    if not os.path.exists(path):
        return set()
    return {os.path.splitext(os.path.basename(l.split('#')[0].strip()))[0] for l in open(path, encoding='utf-8') if l.split('#')[0].strip()}


def descartados_banco():
    return _lista(os.path.join(ROOT, 'banco', 'descartados.txt'))


def descartados_broll():
    return _lista(os.path.join(ROOT, 'broll', 'descartados.txt'))


def banco(reserva=None):
    """{personagem: {clipe: [(arquivo_take, inicio_s)]}} de banco/banco.csv, sem os takes de banco/descartados.txt nem os já reservados no lote."""
    desc = descartados_banco()
    b = defaultdict(lambda: defaultdict(list))
    for r in csv.DictReader(open(os.path.join(ROOT, 'banco', 'banco.csv'), encoding='utf-8')):
        arq = os.path.join(ROOT, 'banco', r['personagem'], r['take'] + '.mp4')
        if r['take'] in desc or (reserva and arq in reserva.takes):
            continue
        b[r['personagem']][r['clipe']].append((arq, float(r['inicio_s'])))
    return b


def escolhe_takes(banco_p, n, R, uso, jan, usados_clip=None, nome_p='', usados_ini=None):
    """n takes de um personagem: preferencialmente clipes DISTINTOS (1 take por clipe de origem no vídeo, contando usados_clip), preferindo
    clipes e janelas menos usados. Personagem com poucos clipes: se faltarem clipes distintos, aceita um 2º take do mesmo clipe desde que
    os trechos fiquem a >= 15s (usados_ini = {clipe: [inícios já usados]}). Sem repetir além disso: levanta BancoInsuficiente."""
    usados_clip = usados_clip if usados_clip is not None else set()
    usados_ini = usados_ini if usados_ini is not None else {}
    pool = [c for c in banco_p if c not in usados_clip and banco_p[c]]
    out = []
    for _ in range(min(n, len(pool))):
        c = R.choices(pool, [1 / (1 + uso[x]) ** 1.5 for x in pool])[0]
        pool.remove(c)
        usados_clip.add(c)
        cand = banco_p[c]
        pesos = [1 / (1 + sum(1 for j in jan[c] if abs(j - ini_) < 2.8)) ** 2 for a_, ini_ in cand]
        a, ini = R.choices(cand, pesos)[0]
        usados_ini.setdefault(c, []).append(ini)
        out.append({'tipo': 'banco', 'arq': a, 'clipe': c, 'ini': ini})
    falta = n - len(out)
    while falta > 0:  # poucos clipes: 2º take do mesmo clipe, em outra parte (>= 15s de distância)
        cand = [(c, a, ini) for c, lst in banco_p.items() if len(usados_ini.get(c, [])) == 1 for a, ini in lst
                if all(abs(ini - u) >= 15 for u in usados_ini[c])]
        if not cand:
            raise BancoInsuficiente(f'{nome_p or "personagem"}: preciso de {n} takes, so ha {len(out)} com clipes distintos ou trechos a 15s+')
        c, a, ini = R.choice(cand)
        usados_ini[c].append(ini)
        out.append({'tipo': 'banco', 'arq': a, 'clipe': c, 'ini': ini})
        falta -= 1
    return out


def ganchos_pontuacao():
    """{take: pontuação de gancho} de banco/ganchos.csv (vazio se ainda não foi gerado)."""
    f = os.path.join(ROOT, 'banco', 'ganchos.csv')
    if not os.path.exists(f):
        return {}
    return {r['take']: float(r['pontuacao']) for r in csv.DictReader(open(f, encoding='utf-8'))}


def elegiveis_gancho(p):
    """Takes de `p` que podem abrir o vídeo: só os de banco/ganchos_aprovados.txt, se o arquivo existir;
    senão os 15% de maior pontuação do personagem. None se não há pontuação (usa sorteio normal)."""
    sc = ganchos_pontuacao()
    if not sc:
        return None
    apr = os.path.join(ROOT, 'banco', 'ganchos_aprovados.txt')
    if os.path.exists(apr):
        return {t for t in _lista(apr) if t.split('_')[0] == p}
    nomes = sorted((t for t in sc if t.split('_')[0] == p), key=lambda t: -sc[t])
    return set(nomes[:max(1, int(round(0.15 * len(nomes))))])


def escolhe_gancho(banco_p, p, R, usados_clip, nome_p=''):
    """Um take de gancho para a abertura (topo ou base da tela dividida), sem repetir clipe. None se não há pontuação."""
    el = elegiveis_gancho(p)
    if el is None:
        return None
    sc = ganchos_pontuacao()
    cand = [(c, a, ini) for c, lst in banco_p.items() if c not in usados_clip for a, ini in lst
            if os.path.splitext(os.path.basename(a))[0] in el]
    if not cand:
        raise BancoInsuficiente(f'gancho: nenhum take elegivel de {nome_p or p} (aprovados/15% melhores) livre')
    pesos = [max(0.01, sc.get(os.path.splitext(os.path.basename(a))[0], 0.01)) ** 2 for c, a, ini in cand]
    c, a, ini = R.choices(cand, pesos)[0]
    usados_clip.add(c)
    return {'tipo': 'banco', 'arq': a, 'clipe': c, 'ini': ini}


BROLL_GRUPOS = {'cidades': ['cidades'], 'mapas': ['mapas', 'map'], 'bandeiras': ['bandeiras', 'flag'], 'congresso': ['congresso', 'parliament'],
                'tribunal': ['tribunal', 'courthouse'], 'multidao': ['multidao']}


def tags_broll():
    """{arquivo: tags em minúsculas} de broll/broll.csv (colunas: arquivo, página, licença, tags, orientação)."""
    t = {}
    f = os.path.join(ROOT, 'broll', 'broll.csv')
    if os.path.exists(f):
        for r in csv.reader(open(f, encoding='utf-8')):
            if len(r) >= 4 and r[0].endswith('.mp4'):
                t[os.path.basename(r[0])] = r[3].lower()
    return t


def lista_broll(temas, reserva=None):
    """Arquivos de b-roll das pastas (ou grupos de pastas) pedidas, sem descartados nem os já usados no lote. {tema: [arquivos]}"""
    desc = descartados_broll()
    out = {}
    for t in temas:
        fs = []
        for pasta in BROLL_GRUPOS.get(t, [t]):
            fs += glob.glob(os.path.join(ROOT, 'broll', pasta, '*.mp4'))
        out[t] = [f for f in sorted(fs) if os.path.splitext(os.path.basename(f))[0] not in desc and not (reserva and f in reserva.brolls)]
    return out


def escolhe_broll(temas, n, R, uso, reserva=None, usados=None, flag_tags=None):
    """n arquivos de b-roll distintos. temas = {tema: quantidade} (ou lista em rodízio). Sem repetir no vídeo nem no lote, preferindo menos usados.
    Bandeira só com contexto (flag_tags = tags do país citado; sem isso não entra bandeira)."""
    usados = usados if usados is not None else set()
    if isinstance(temas, dict):
        lista = [t for t, c in temas.items() for _ in range(c)]
    else:
        lista = [temas[k % len(temas)] for k in range(n)]
    R.shuffle(lista)
    if len(lista) != n:
        raise ValueError(f'temas de b-roll somam {len(lista)}, esperado {n}')
    nomes = sorted(set(lista) | {'cidades', 'mapas'})
    disp = lista_broll(nomes, reserva)
    tags = tags_broll()
    out = []
    for t in lista:
        def livres(tema):
            c = [f for f in disp[tema] if f not in usados]
            if tema == 'bandeiras':
                c = [f for f in c if flag_tags and any(g in tags.get(os.path.basename(f), '') for g in flag_tags)]
            return c
        for tema in [t] + [x for x in lista if x != t and x != 'bandeiras'] + ['cidades', 'mapas']:
            cand = livres(tema)
            if cand:
                f = R.choices(cand, [1 / (1 + uso[os.path.basename(x)]) ** 1.5 for x in cand])[0]
                usados.add(f)
                out.append((tema, f))
                break
        else:
            raise BancoInsuficiente(f'b-roll: preciso de {n} arquivos distintos ({temas}), so ha {len(out)}')
    return out


def escolhe_fotos(n, R, uso, reserva=None, usados=None):
    usados = usados if usados is not None else set()
    cand = [f for f in sorted(glob.glob(os.path.join(ROOT, 'fotos', 'geral', '*.*'))) if f not in usados and not (reserva and f in reserva.fotos)]
    if len(cand) < n:
        raise BancoInsuficiente(f'fotos: preciso de {n} distintas, so ha {len(cand)} livres')
    out = []
    for _ in range(n):
        f = R.choices(cand, [1 / (1 + uso[os.path.basename(x)]) ** 1.5 for x in cand])[0]
        cand.remove(f)
        usados.add(f)
        out.append(f)
    return out


def janela_broll(arq, L, R, uso_j, usadas):
    dur, w, h = probe(arq)
    lo, hi = 1.0, dur - 1.0 - L
    if hi < lo:
        lo, hi = 0.0, max(0.0, dur - L)
    melhor = None
    for _ in range(8):
        ini = round(R.uniform(lo, hi), 2)
        if any(not (ini + L <= a or ini >= b) for a, b in usadas.get(arq, [])):
            continue
        pen = sum(1 for j in uso_j if abs(j - ini) < L)
        if melhor is None or pen < melhor[0]:
            melhor = (pen, ini)
    ini = melhor[1] if melhor else lo
    usadas.setdefault(arq, []).append((ini, ini + L))
    return ini
