r"""Aprende com os modelos: para cada vídeo (modelos\modelo N.mp4, ou qualquer mp4 com transcrição em extrair\_audio\<nome>.json)
detecta os cortes de cena, cruza com a transcrição e mede: duração média por take, % de cortes em pausas, proporção de b-roll (trechos sem
rosto; só DETECTA rosto, não identifica ninguém), personagens CITADOS na fala (pelo vocabulário), e que tipo de palavra aparece em cada troca.
uso: python ferramentas\analisa_modelos.py [arquivo.mp4 ...]   -> extrair\_modelos_analise.json e tabela no terminal"""
import os, sys, re, json, glob, subprocess, unicodedata
import cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
os.chdir(ROOT)
from recorte import THREADS
from montar_audio import le_vocabulario, norm

CLUSTER = 0.25  # cortes a menos de 0,25s um do outro (quadros de transição) contam como um só
JANELA_PAUSA = 0.15


def cortes_de_cena(mp4, th=0.3):
    o = subprocess.run(['ffmpeg', '-threads', THREADS, '-i', mp4, '-vf', f"select='gt(scene,{th})',showinfo", '-an', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    ts = [float(x) for x in re.findall(r'pts_time:([\d.]+)', o)]
    out = []
    for t in ts:
        if t > 0.3 and (not out or t - out[-1] > CLUSTER):
            out.append(t)
    return out


def cortes_do_log(mp4):
    """Vídeos montados por nós: fronteiras reais dos slots (somando a duração de cada slot do log), pois transições suaves escapam da detecção de cena."""
    log = os.path.splitext(mp4)[0] + '_log.txt'
    if not os.path.exists(log):
        return None
    t, out = 0.0, []
    for l in open(log, encoding='utf-8'):
        m = re.match(r'slot \d+ .*?\| dur=([\d.]+)s', l) if l.startswith('slot ') else None
        if m:
            t += float(m.group(1))
            out.append(round(t, 3))
    return out[:-1] or None


def tem_rosto(cap, t, casc):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, fr = cap.read()
    if not ok:
        return False
    g = cv2.cvtColor(cv2.resize(fr, (360, int(360 * fr.shape[0] / fr.shape[1]))), cv2.COLOR_BGR2GRAY)
    return len(casc.detectMultiScale(g, 1.1, 5, minSize=(24, 24))) > 0


def analisa(mp4, voc):
    stem = os.path.splitext(os.path.basename(mp4))[0]
    js = json.load(open(f'extrair/_audio/{stem}.json', encoding='utf-8'))
    words = js['words']
    cap = cv2.VideoCapture(mp4)
    dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
    cs = cortes_do_log(mp4) or cortes_de_cena(mp4)
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    lim = [0.0] + cs + [dur]
    segs = [(lim[i], lim[i + 1]) for i in range(len(lim) - 1)]
    face = [tem_rosto(cap, (a + b) / 2, casc) for a, b in segs]
    tempo_sem_rosto = sum(b - a for (a, b), f in zip(segs, face) if not f)
    # pausas da fala (lacuna entre palavras >= 0,12s) e inícios de palavra
    pausas = [(a['e'] + b['s']) / 2 for a, b in zip(words, words[1:]) if b['s'] - a['e'] >= 0.12]
    inicios = [w['s'] for w in words]
    em_pausa = sum(1 for t in cs if any(abs(t - p) <= JANELA_PAUSA for p in pausas))
    em_inicio = sum(1 for t in cs if any(abs(t - s) <= JANELA_PAUSA for s in inicios))
    # acaso: fração da linha do tempo a <= 0,15s de uma pausa (se os cortes fossem aleatórios)
    grade = np.arange(0, dur, 0.05)
    acaso = float(np.mean([any(abs(g - p) <= JANELA_PAUSA for p in pausas) for g in grade])) if pausas else 0.0
    # palavra de cada troca: a que começa entre -0,15s e +0,35s do corte (ou a mais próxima antes)
    tipos = {'personagem': 0, 'broll/foto': 0, 'maiuscula (nome proprio/inicio de frase)': 0, 'numero': 0, 'outra': 0, 'sem palavra': 0}
    tipos_rosto = {'personagem_com_rosto': 0, 'broll_sem_rosto': 0}
    lista_trigger = {}
    cit = set()
    for w in words:
        n = norm(w['w'])
        if n in voc and voc[n][0] == 'personagem':
            cit.add(voc[n][1])
    for t in cs:
        cand = [w for w in words if -0.15 <= w['s'] - t <= 0.35]
        w = cand[0] if cand else None
        if not w:
            tipos['sem palavra'] += 1
            continue
        n = norm(w['w'])
        lista_trigger[w['w'].strip(' .,;:!?')] = lista_trigger.get(w['w'].strip(' .,;:!?'), 0) + 1
        if n in voc and voc[n][0] == 'personagem':
            tipos['personagem'] += 1
        elif n in voc:
            tipos['broll/foto'] += 1
        elif re.search(r'\d', w['w']):
            tipos['numero'] += 1
        elif w['w'].strip()[:1].isupper():
            tipos['maiuscula (nome proprio/inicio de frase)'] += 1
        else:
            tipos['outra'] += 1
    n_cortes = len(cs)
    # depois do corte aparece rosto (troca de pessoa) ou não (b-roll)?
    for i in range(1, len(segs)):
        tipos_rosto['personagem_com_rosto' if face[i] else 'broll_sem_rosto'] += 1
    return {
        'arquivo': mp4, 'duracao': round(dur, 2), 'cortes': n_cortes, 'duracao_media_take_s': round(dur / (n_cortes + 1), 2),
        'cortes_em_pausa_pct': round(100 * em_pausa / max(1, n_cortes), 1), 'cortes_em_inicio_de_palavra_pct': round(100 * em_inicio / max(1, n_cortes), 1),
        'acaso_pausa_pct': round(100 * acaso, 1),
        'broll_tempo_pct': round(100 * tempo_sem_rosto / dur, 1), 'trechos_sem_rosto_pct': round(100 * sum(1 for f in face if not f) / len(face), 1),
        'personagens_citados': sorted(cit), 'n_personagens_citados': len(cit),
        'palavra_na_troca': {k: round(100 * v / max(1, n_cortes), 1) for k, v in tipos.items()},
        'top_palavras_na_troca': sorted(lista_trigger.items(), key=lambda x: -x[1])[:8],
        'palavras_por_take': round(len(words) / (n_cortes + 1), 1),
    }


def main():
    voc = le_vocabulario(os.path.join(ROOT, 'ferramentas', 'vocabulario.csv'))
    arqs = sys.argv[1:] or [f'modelos/modelo {i}.mp4' for i in range(1, 11)]
    res = []
    for a in arqs:
        r = analisa(a, voc)
        res.append(r)
        print(f"{os.path.basename(a)}: {r['duracao']}s, {r['cortes']} cortes, take medio {r['duracao_media_take_s']}s, cortes em pausa {r['cortes_em_pausa_pct']}% "
              f"(acaso {r['acaso_pausa_pct']}%), sem rosto/b-roll {r['broll_tempo_pct']}% do tempo, citados {r['personagens_citados']}", flush=True)
    json.dump(res, open('extrair/_modelos_analise.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if len(res) > 1:
        med = lambda k: round(float(np.mean([r[k] for r in res])), 2)
        print('MEDIA:', {k: med(k) for k in ['duracao_media_take_s', 'cortes_em_pausa_pct', 'cortes_em_inicio_de_palavra_pct', 'acaso_pausa_pct',
                                                'broll_tempo_pct', 'n_personagens_citados', 'palavras_por_take']})
        tp = {k: round(float(np.mean([r['palavra_na_troca'][k] for r in res])), 1) for k in res[0]['palavra_na_troca']}
        print('PALAVRA NA TROCA (% dos cortes):', tp)


if __name__ == '__main__':
    main()
