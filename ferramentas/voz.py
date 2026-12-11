r"""Voz do ElevenLabs com tempo de cada palavra.
uso: python ferramentas\voz.py <nome> [voice_id] [--refazer]     (texto em textos\<nome>.txt)
Gera audios\<nome>.mp3 e extrair\_audio\<nome>.json (mesmo formato do transcrever.py: words [{w,s,e,p}], segs, q), usando o endpoint
/with-timestamps (tempo por caractere -> tempo por palavra). A chave ELEVENLABS_API_KEY vem do .env e nunca é impressa nem gravada.
Erros (sem crédito, limite, voz inválida, rede) viram VozErro com mensagem curta; quem chama (lote) segue para o próximo vídeo."""
import os, sys, re, json, time, base64, subprocess, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, 'ferramentas', 'voz_config.json')


class VozErro(Exception):
    pass


def chave():
    for linha in open(os.path.join(ROOT, '.env'), encoding='utf-8'):
        if linha.strip().startswith('ELEVENLABS_API_KEY'):
            v = linha.split('=', 1)[1].strip().strip('"').strip("'")
            if v:
                return v
    raise VozErro('ELEVENLABS_API_KEY ausente ou vazia no .env')


def config():
    return json.load(open(CFG, encoding='utf-8-sig'))


def palavras_dos_caracteres(al):
    """alignment por caractere -> [{w,s,e,p}] (palavra = trecho sem espaço)."""
    ch, st, en = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    out, cur = [], None
    for c, s, e in zip(ch, st, en):
        if c.isspace():
            if cur:
                out.append(cur); cur = None
        elif cur is None:
            cur = {'w': c, 's': round(s, 3), 'e': round(e, 3), 'p': 1.0}
        else:
            cur['w'] += c; cur['e'] = round(e, 3)
    if cur:
        out.append(cur)
    return out


def segmentos(words):
    segs, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[.!?…]$', w['w']):
            segs.append(cur); cur = []
    if cur:
        segs.append(cur)
    return [{'s': g[0]['s'], 'e': g[-1]['e'], 't': ' '.join(x['w'] for x in g)} for g in segs]


def chama_api(texto, voice_id, cfg):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps?output_format={cfg['formato']}"
    corpo = json.dumps({'text': texto, 'model_id': cfg['model_id'],
                        'voice_settings': {'stability': cfg['stability'], 'similarity_boost': cfg['similarity_boost'], 'speed': cfg.get('velocidades', {}).get(voice_id, cfg.get('speed', 1.0)), 'style': cfg.get('style', 0.0)}}).encode('utf-8')
    k = chave()
    for t in range(1, cfg['tentativas_limite'] + 1):
        req = urllib.request.Request(url, corpo, {'xi-api-key': k, 'Content-Type': 'application/json', 'Accept': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            try:
                det = json.loads(e.read().decode('utf-8', 'replace')).get('detail', {})
            except Exception:
                det = {}
            status = det.get('status', '') if isinstance(det, dict) else ''
            msg = (det.get('message', '') if isinstance(det, dict) else str(det))[:160]
            if e.code == 429 and t < cfg['tentativas_limite']:  # limite de requisicoes / concorrencia: espera e tenta de novo
                time.sleep(cfg['espera_limite_s'] * t); continue
            if e.code == 401:
                raise VozErro('chave do ElevenLabs recusada (401)')
            if status in ('quota_exceeded',) or e.code == 402:
                raise VozErro('sem creditos no ElevenLabs (' + (msg or str(e.code)) + ')')
            if e.code == 429:
                raise VozErro('limite do ElevenLabs (429) apos %d tentativas' % cfg['tentativas_limite'])
            if e.code in (400, 404, 422):
                raise VozErro(f'ElevenLabs recusou o pedido ({e.code}): {msg or status} - confira o voice_id')
            if e.code >= 500 and t < cfg['tentativas_limite']:
                time.sleep(5 * t); continue
            raise VozErro(f'ElevenLabs erro {e.code}: {msg}')
        except (urllib.error.URLError, TimeoutError) as e:
            if t < cfg['tentativas_limite']:
                time.sleep(5 * t); continue
            raise VozErro('sem conexao com o ElevenLabs: ' + str(getattr(e, 'reason', e))[:100])


def gera_voz(nome, voice_id=None, refazer=False):
    """Devolve (mp3, json). Reaproveita o que já existe (não gasta crédito) a menos que refazer=True."""
    cfg = config()
    voice_id = voice_id or cfg.get('voice_id') or os.environ.get('ELEVENLABS_VOICE_ID')
    txt = os.path.join(ROOT, 'textos', nome + '.txt')
    mp3 = os.path.join(ROOT, 'audios', nome + '.mp3')
    js = os.path.join(ROOT, 'extrair', '_audio', nome + '.json')
    texto = open(txt, encoding='utf-8').read().strip() if os.path.exists(txt) else ''
    if not texto:
        raise VozErro(f'texto vazio ou ausente: textos\\{nome}.txt')
    meta = js + '.meta'
    assinatura = f'{voice_id}|{cfg["model_id"]}|{cfg.get("speed", 1.0)}|{cfg.get("style", 0)}|{cfg["stability"]}|{hash_txt(texto)}'
    if not refazer and os.path.exists(mp3) and os.path.exists(js) and os.path.exists(meta) and open(meta).read() == assinatura:
        return mp3, js, False
    if not voice_id:
        raise VozErro('voice_id nao informado (argumento, ferramentas\\voz_config.json ou ELEVENLABS_VOICE_ID)')
    r = chama_api(texto, voice_id, cfg)
    os.makedirs(os.path.dirname(mp3), exist_ok=True)
    os.makedirs(os.path.dirname(js), exist_ok=True)
    open(mp3, 'wb').write(base64.b64decode(r['audio_base64']))
    words = palavras_dos_caracteres(r.get('alignment') or r.get('normalized_alignment'))
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3], capture_output=True, text=True).stdout.strip())
    fala = sum(w['e'] - w['s'] for w in words)
    q = {'arquivo': mp3, 'duracao': round(dur, 2), 'palavras': len(words), 'fala_s': round(fala, 1), 'prob_media': 1.0, 'logprob_medio': 0.0,
         'fonte': 'elevenlabs with-timestamps'}
    json.dump({'q': q, 'words': words, 'segs': segmentos(words)}, open(js, 'w', encoding='utf-8'), ensure_ascii=False)
    open(meta, 'w').write(assinatura)
    return mp3, js, True


def hash_txt(t):
    import hashlib
    return hashlib.md5(t.encode('utf-8')).hexdigest()


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if not a:
        sys.exit(__doc__)
    try:
        mp3, js, novo = gera_voz(a[0], a[1] if len(a) > 1 else None, '--refazer' in sys.argv)
        print('ok', mp3, '(gerada agora)' if novo else '(reaproveitada)')
    except VozErro as e:
        print('ERRO voz:', e)
        sys.exit(1)
