r"""Voz + legenda em um vídeo JÁ PRONTO (sem remontar; o vídeo original não é alterado).
uso: python ferramentas\narrar_pronto.py <video.mp4> <nome_do_texto> [--voice ID] [--refazer-voz]
  textos\<nome>.txt -> voz ElevenLabs -> legenda ASS -> extrair\postar\<nome>.mp4 (vídeo recodificado só pela legenda; áudio da voz entra por cima)."""
import os, sys, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
os.chdir(ROOT)
import voz, legenda
from recorte import THREADS


# efeito de entrada do primeiro quadro (regra fixa): zoom de 1,16x -> 1,0x em 0,5s + fade-in de 0,2s; sem mexer em cor
ENTRADA = "scale=w='1080*(1+0.16*max(0,1-t/0.5))':h=-2:eval=frame,crop=1080:1920,"


def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())


def narrar(video, nome, voice_id=None, refazer=False):
    mp3, js, novo = voz.gera_voz(nome, voice_id, refazer)
    words = json.load(open(js, encoding='utf-8'))['words']
    dv, da = dur(video), dur(mp3)
    os.makedirs('extrair/postar', exist_ok=True)
    ass = os.path.abspath(f'extrair/_audio/{nome}.ass')
    legenda.gera_ass(words, ass)
    out = os.path.abspath(f'extrair/postar/{nome}.mp4')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', THREADS, '-filter_threads', THREADS, '-i', os.path.abspath(video), '-i', mp3,
                        '-vf', ENTRADA + f'ass={os.path.basename(ass)}' + (f',tpad=stop_mode=clone:stop_duration={da - dv + 0.3:.2f}' if da > dv - 0.05 else ''), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-t', f'{max(dv, da + 0.1):.3f}', '-movflags', '+faststart', out],
                       cwd=os.path.dirname(ass), capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError('ffmpeg: ' + r.stderr[-400:])
    return out, dv, da, words, novo


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    voice = sys.argv[sys.argv.index('--voice') + 1] if '--voice' in sys.argv else None
    if voice in a:
        a.remove(voice)
    if len(a) < 2:
        sys.exit(__doc__)
    try:
        out, dv, da, words, novo = narrar(a[0], a[1], voice, '--refazer-voz' in sys.argv)
        print(f'OK {out} | video {dv:.1f}s, voz {da:.1f}s {"(CORTADA no fim)" if da > dv + 0.1 else ""} | voz {"gerada" if novo else "reaproveitada"}')
    except voz.VozErro as e:
        print('ERRO voz:', e)
        sys.exit(1)
