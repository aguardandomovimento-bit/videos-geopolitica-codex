r"""Voz GRATIS (Microsoft Edge neural, sem chave nem limite) com tempo por palavra, mesmo formato do voz.py.
uso: python ferramentas\voz_edge.py <nome> [voz] [alvo_s]   (texto em textos\<nome>.txt)
voz: piper-faber|piper-cadu|piper-jeff|piper-edresson (offline, gratis); pt-BR-AntonioNeural (padrao), pt-BR-FranciscaNeural, pt-BR-ThalitaMultilingualNeural, pt-PT-DuarteNeural, pt-PT-RaquelNeural.
alvo_s: duracao desejada (ex.: 62) -> ajusta a velocidade (rate) em ate 3 tentativas. Gera audios\<nome>.mp3 e extrair\_audio\<nome>.json."""
import os, sys, json, asyncio, subprocess, re
import edge_tts
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def segmentos(words):
    segs, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[.!?…]$', w['w']): segs.append(cur); cur = []
    if cur: segs.append(cur)
    return [{'s': g[0]['s'], 'e': g[-1]['e'], 't': ' '.join(x['w'] for x in g)} for g in segs]
async def gera(texto, voz, rate, mp3):
    com = edge_tts.Communicate(texto, voz, rate=rate, boundary='WordBoundary'); words = []
    with open(mp3, 'wb') as f:
        async for ch in com.stream():
            if ch['type'] == 'audio': f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                s = ch['offset'] / 1e7; words.append({'w': ch['text'], 's': round(s, 3), 'e': round(s + ch['duration'] / 1e7, 3), 'p': 1.0})
    return words
def dur(mp3): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3], capture_output=True, text=True).stdout.strip())
PIPER = {'piper-faber': 'pt_BR-faber-medium', 'piper-cadu': 'pt_BR-cadu-medium', 'piper-jeff': 'pt_BR-jeff-medium', 'piper-edresson': 'pt_BR-edresson-low'}
def realinha(js, mp3):   # (Opus 14/11, usuario: "a legenda nao ficou no tempo da fala") whisper no Piper encolhia os tempos: a ultima palavra acabava ate 2,6 s ANTES da fala (304, 256, 257)
    j = json.load(open(js, encoding='utf-8')); w = j['words']
    if not w: return
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', mp3, '-af', 'silencedetect=n=-35dB:d=0.3', '-f', 'null', '-'], capture_output=True, text=True).stderr
    ss = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r)]; se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r)]
    d = dur(mp3); fim = ss[-1] if ss and (len(ss) > len(se) or abs(se[-1] - d) < 0.05) else d   # fim real da fala
    ini = se[0] if ss and se and ss[0] < 0.05 else 0.0   # inicio real da fala
    a0, a1 = w[0]['s'], w[-1]['e']
    if a1 - a0 < 5 or abs((fim - a1)) <= 0.3: return
    k = (fim - ini) / (a1 - a0)
    for x in w: x['s'] = round(ini + (x['s'] - a0) * k, 3); x['e'] = round(ini + (x['e'] - a0) * k, 3)
    j['words'] = w; j['segs'] = segmentos(w); j.setdefault('q', {})['realinhado'] = f'x{k:.4f} (fim fala {fim:.2f} s; antes {a1:.2f} s)'
    json.dump(j, open(js, 'w', encoding='utf-8'), ensure_ascii=False); print(f'legenda REALINHADA x{k:.4f} (ultima palavra {a1:.2f} -> {fim:.2f} s)')
def main_piper(nome, voz, alvo=None):
    texto = open(os.path.join(ROOT, 'textos', nome + '.txt'), encoding='utf-8').read().strip()
    mp3 = os.path.join(ROOT, 'audios', nome + '.mp3'); wav = mp3[:-4] + '_piper.wav'; ls = 1.0
    for t in range(3):
        subprocess.run([sys.executable, '-m', 'piper', '-m', os.path.join(ROOT, 'ferramentas', 'piper_voices', PIPER[voz] + '.onnx'), '--length-scale', f'{ls:.3f}', '-f', wav], input=texto.encode('utf-8'), capture_output=True, check=True)
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', wav, '-ar', '44100', '-b:a', '128k', mp3], check=True); d = dur(mp3)
        if not alvo or abs(d - alvo) <= 0.6: break
        ls = max(0.7, min(1.5, ls * alvo / d))
    os.remove(wav); js = os.path.join(ROOT, 'extrair', '_audio', nome + '.json')
    if os.path.exists(js): os.remove(js)
    subprocess.run([sys.executable, os.path.join(ROOT, 'ferramentas', 'transcrever.py'), mp3], check=True, capture_output=True)
    realinha(js, mp3)
    print('ok', mp3, round(d, 2), 's', voz, f'length_scale {ls:.2f}', '(palavras via whisper)')
def main(nome, voz='pt-BR-AntonioNeural', alvo=None):
    if voz in PIPER: return main_piper(nome, voz, alvo)
    texto = open(os.path.join(ROOT, 'textos', nome + '.txt'), encoding='utf-8').read().strip()
    mp3 = os.path.join(ROOT, 'audios', nome + '.mp3'); js = os.path.join(ROOT, 'extrair', '_audio', nome + '.json')
    pct = 0
    for t in range(4):
        words = asyncio.run(gera(texto, voz, f'{pct:+d}%', mp3)); d = dur(mp3)
        if not alvo or abs(d - alvo) <= 0.6: break
        pct = max(-30, min(40, round(pct + (d / alvo - 1) * 100 * 0.95)))
    q = {'arquivo': mp3, 'duracao': round(d, 2), 'palavras': len(words), 'fala_s': round(sum(w['e'] - w['s'] for w in words), 1), 'prob_media': 1.0, 'logprob_medio': 0.0, 'fonte': 'edge-tts ' + voz + f' rate{pct:+d}%'}
    os.makedirs(os.path.dirname(js), exist_ok=True)
    json.dump({'q': q, 'words': words, 'segs': segmentos(words)}, open(js, 'w', encoding='utf-8'), ensure_ascii=False)
    print('ok', mp3, round(d, 2), 's', voz, f'rate{pct:+d}%', len(words), 'palavras')
if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1] if len(a) > 1 else 'pt-BR-AntonioNeural', float(a[2]) if len(a) > 2 else None)
