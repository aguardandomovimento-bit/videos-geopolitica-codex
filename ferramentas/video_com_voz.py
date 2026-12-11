r"""Texto -> voz (ElevenLabs) -> vídeo montado na ordem da fala -> áudio dentro -> legenda queimada.
uso: python ferramentas\video_com_voz.py <nome> [politica|geopolitica] [--voice ID] [--refazer-voz] [--seed N]
  textos\<nome>.txt = texto do vídeo. Saída: extrair\<nome>.mp4 (com áudio e legenda), extrair\<nome>_log.txt, extrair\<nome>_contato.jpg.
  voice_id: --voice, ou ferramentas\voz_config.json, ou ELEVENLABS_VOICE_ID. A voz é reaproveitada se texto/voz não mudaram (não gasta crédito).
  Sem lote: video_com_voz.py <nome1> <nome2> ... roda cada nome em sequência (um erro não derruba os outros)."""
import os, sys, json, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
os.chdir(ROOT)
import voz, legenda
from montar import TIPOS


def video_com_voz(nome, tipo='politica', voice_id=None, refazer=False, seed='auto'):
    mp3, js, novo = voz.gera_voz(nome, voice_id, refazer)
    import montar_audio as MA
    r = MA.monta_audio(mp3, seed, nome, None, None, tipo)
    words = json.load(open(js, encoding='utf-8'))['words']
    final = os.path.join(ROOT, 'extrair', nome + '.mp4')
    ass = os.path.join(ROOT, 'extrair', '_audio', nome + '.ass')
    tmp = os.path.join(ROOT, 'extrair', '_audio', nome + '_sem_legenda.mp4')
    shutil.move(final, tmp)
    try:
        legenda.gera_ass(words, ass)
        legenda.queima(tmp, ass, final)
    except Exception:
        shutil.move(tmp, final)  # legenda falhou: entrega o vídeo sem legenda em vez de perder o render
        raise
    os.remove(tmp)
    return r, novo


def main():
    args = sys.argv[1:]
    voice = refazer = False
    voice = None
    seed = 'auto'
    nomes, tipo = [], 'politica'
    i = 0
    while i < len(args):
        a = args[i]
        if a == '--voice':
            voice = args[i + 1]; i += 1
        elif a == '--seed':
            seed = args[i + 1]; i += 1
        elif a == '--refazer-voz':
            refazer = True
        elif a in TIPOS:
            tipo = a
        else:
            nomes.append(a)
        i += 1
    if not nomes:
        sys.exit(__doc__)
    for n in nomes:
        try:
            r, novo = video_com_voz(n, tipo, voice, refazer, seed)
            print(f'OK {n}: {r["slots"]} slots, {r["dur"]:.2f}s, seed {r["seed"]}, voz {"gerada" if novo else "reaproveitada"}')
        except voz.VozErro as e:
            print(f'ERRO {n} (voz): {e}')
        except Exception as e:
            print(f'ERRO {n}: {type(e).__name__}: {str(e)[:300]}')


if __name__ == '__main__':
    main()
