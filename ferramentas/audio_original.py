r"""(usuario 14/11 tarde) AUDIO DE TERCEIROS DO JEITO QUE VEM: sem corte em fim de frase e sem CTA nosso. So tira o final depois da ultima palavra
(+0,4 s; vinheta/logo do TikTok). Gera audios\realN.mp3 + extrair\_audio\realN.json a partir do _orig (bloco_prep).
uso (venv-whisper): python ferramentas\audio_original.py N [N ...]"""
import os, sys, json, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
for arg in sys.argv[1:]:   # N ou N@fim_s (17/11: corta a CAUDA do TikTok: vinheta 'pururu' + nome da pagina)
    n, _, _f = arg.partition('@')
    j = json.load(open(f'extrair/_audio/real{n}_orig.json', encoding='utf-8'))
    if _f: j['words'] = [x for x in j['words'] if x['e'] <= float(_f) + 0.02]
    _teto = float(os.environ.get('TETO_S', '64'))   # (usuario 21/11) TEMPO DE OURO 1:02-1:04: audio longo e cortado no FIM DE FRASE mais proximo (ultima palavra com . ! ?) tal que a voz+0,4 s fique em ~62-64 s; TETO_S=0 desliga (audio inteiro)
    if _teto and not _f and j['words'][-1]['e'] + 0.4 > _teto + 0.5:
        _c = [x for x in j['words'] if x['w'][-1:] in '.!?' and x['e'] + 0.4 <= _teto]
        if _c: j['words'] = [x for x in j['words'] if x['e'] <= _c[-1]['e'] + 0.02]; print(f'  real{n}: audio cortado no fim de frase em {_c[-1]["e"]:.1f} s (teto {_teto:.0f} s)')
        else: print(f'  real{n}: ALERTA sem fim de frase antes de {_teto:.0f} s; audio inteiro')
    fim = j['words'][-1]['e'] + 0.4
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'audios/real{n}_orig.mp3', '-t', f'{fim + 0.3:.2f}', '-af', f'afade=t=out:st={fim - 0.3:.2f}:d=0.3,apad=pad_dur=0.3', '-c:a', 'libmp3lame', '-b:a', '160k', f'audios/real{n}.mp3'], check=True)   # (14/11 noite) +0,3 s de silencio: portao A2 exige video >= fim da fala + 0,1 s
    json.dump(j, open(f'extrair/_audio/real{n}.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'real{n}: audio original {fim:.1f} s' + ('  <<< CURTO (< 61 s)' if fim < 61 else ''))
