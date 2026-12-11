r"""Curto a partir de AUDIO VIRAL: corta numa pausa de fala (18-26 s), emenda um fecho proprio (CTA da setinha) em outra voz, monta e polia.
uso: python ferramentas\curto_viral.py <nome_novo> <audios\fonte.mp3> <voice_id> "<titulo do tema>"   (python do venv)
Gera extrair\postar\<nome>_v2.mp4 (setinha nos 10 s finais, legenda, tarja). Hashtags: preparar_postagem.py. Vozes: adam pNInz6obpgDQGcFmaJgB, brian nPczCjzI2devNBz1zQrb, josh TxGEqnHWrfWFTfGW9XjX, george JBFqnCBsd6RMkjVDRZzb, daniel onwK4e9ZLuTAKqWW03F9, bill pqHfZKP75CvOlQylNhV4."""
import sys, os, json, subprocess, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
nome, fonte, voz, titulo = sys.argv[1:5]; PY = sys.executable
env = dict(os.environ, MIN_TOTAL='0', TARJA='1', PYTHONIOENCODING='utf-8')
base = os.path.splitext(os.path.basename(fonte))[0]
w = json.load(open(f'extrair/_audio/{base}.json', encoding='utf-8'))['words']
cand = [(b['s'] - a['e'], a['e']) for a, b in zip(w, w[1:]) if 18 <= a['e'] <= 26 and b['s'] - a['e'] > 0.12]
pont = [x['e'] for x in w if 18 <= x['e'] <= 27 and x['w'][-1:] in '.!?']   # fim de frase tem prioridade
corte = pont[-1] if pont else (max(cand)[1] if cand else 22.0)
print('corte em', round(corte, 2))
cta = 'SE VOCÊ É PATRIOTA E QUER VER O SUCESSO DO NOSSO BRASIL, JÁ CLICA NO BOTÃO DA SETINHA AO LADO AGORA!'
open(f'textos/{nome}_cta.txt', 'w', encoding='utf-8').write(cta + '\n')
subprocess.run([PY, 'ferramentas/voz.py', nome + '_cta', voz], check=True, env=env)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', fonte, '-t', f'{corte + 0.1:.2f}', '-af', f'afade=t=out:st={corte - 0.1:.2f}:d=0.2', '-ar', '44100', '-ac', '2', f'audios/_{nome}_a.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'audios/{nome}_cta.mp3', '-ar', '44100', '-ac', '2', f'audios/_{nome}_b.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'audios/_{nome}_a.wav', '-i', f'audios/_{nome}_b.wav', '-filter_complex', '[0:a]loudnorm=I=-16:TP=-1.5[a];[1:a]loudnorm=I=-16:TP=-1.5[b];[a][b]concat=n=2:v=0:a=1', '-c:a', 'libmp3lame', '-b:a', '128k', f'audios/{nome}.mp3'], check=True)
open(f'textos/{nome}_postagem.txt', 'w', encoding='utf-8').write(f'Titulo\n{titulo}\n#direita #brasil #politica\nTAG: conteudo de opiniao\n')
for f in glob.glob(f'extrair/_audio/{nome}.*') + glob.glob(f'extrair/_audio/{nome}_v2.*') + glob.glob(f'extrair/_audio/{nome}_sfx.*') + [f'extrair/_trabalho/{nome}.mp4']:
    if os.path.exists(f): os.remove(f)
subprocess.run([PY, 'ferramentas/transcrever.py', f'audios/{nome}.mp3'], check=True, env=env, capture_output=True)
ruim = ('dilma', 'tabata', 'famos', 'mulher', 'sertan', 'hegseth', 'rubio')
for i in range(6):
    if os.path.exists(f'extrair/_trabalho/{nome}.mp4'): os.remove(f'extrair/_trabalho/{nome}.mp4')
    out = subprocess.run([PY, 'ferramentas/montar_novo.py', 'voz', '0', nome], env=env, capture_output=True, text=True).stdout
    linha = next((l for l in out.splitlines() if 'nome' in l), '')
    if not any(r in linha for r in ruim):
        break
print(linha)
print(subprocess.run([PY, 'ferramentas/polir.py', nome], env=env, capture_output=True, text=True).stdout.strip().splitlines()[-1])
subprocess.run([PY, 'ferramentas/verificar_video.py', f'extrair/postar/{nome}_v2.mp4', '--curto'])
