r"""Extrai o áudio de um vídeo modelo (1 a 10) e encaixa em um vídeo JÁ PRONTO (sem remontar), com legenda e efeito de entrada.
uso: python ferramentas\audio_modelo.py <N do modelo> <video.mp4> [nome_saida]
Usa a transcrição já feita em extrair\_audio\modelo N.json (palavras com tempo) para a legenda. Saída: extrair\postar\<nome>.mp4."""
import os, sys, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
os.chdir(ROOT)
import legenda
from narrar_pronto import ENTRADA, dur
from recorte import THREADS


def main():
    n, video = sys.argv[1], sys.argv[2]
    nome = sys.argv[3] if len(sys.argv) > 3 else f'teste_modelo{n}_' + os.path.splitext(os.path.basename(video))[0]
    modelo = os.path.join(ROOT, 'modelos', f'modelo {n}.mp4')
    wav = os.path.join(ROOT, 'extrair', '_audio', f'audio_modelo{n}.m4a')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', modelo, '-vn', '-c:a', 'aac', '-b:a', '192k', wav], check=True)  # extrai o áudio do modelo
    words = json.load(open(os.path.join(ROOT, 'extrair', '_audio', f'modelo {n}.json'), encoding='utf-8'))['words']
    dv, da = dur(video), dur(wav)
    ass = os.path.join(ROOT, 'extrair', '_audio', nome + '.ass')
    legenda.gera_ass(words, ass)
    os.makedirs(os.path.join(ROOT, 'extrair', 'postar'), exist_ok=True)
    out = os.path.join(ROOT, 'extrair', 'postar', nome + '.mp4')
    vf = ENTRADA + f'ass={os.path.basename(ass)}' + (f',tpad=stop_mode=clone:stop_duration={da - dv + 0.3:.2f}' if da > dv - 0.05 else '')
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', THREADS, '-filter_threads', THREADS, '-i', os.path.abspath(video), '-i', wav,
                        '-vf', vf, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-t', f'{max(dv, da + 0.1):.3f}', '-movflags', '+faststart', out],
                       cwd=os.path.dirname(ass), capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('ffmpeg: ' + r.stderr[-400:])
    print(f'OK {out} | video {dv:.1f}s, audio do modelo {n} {da:.1f}s')


if __name__ == '__main__':
    main()
