"""REFAZ UM VIDEO no padrao do piloto aprovado (07/11). UM POR VEZ. Uso (na raiz, venv-whisper):
  python ferramentas\refazer_v3.py <nome> <assunto_inicial> <imagem_dedo.png> <COMP,separado,por,virgula>
ex.: python ferramentas\refazer_v3.py real19 flavio banco_novo\_dedo\lula\lula_dedo.png tarcisio,flavio,bolsonaro,nikolas
Faz: audio do original (modelos\audios_novos\<nome>.mp4) em 44,1 kHz + adeclip + loudnorm -> corta no FIM DE FRASE perto de 1:02 (tira o somzinho do TikTok) -> CTA falada (copia real30_cta se nao houver; para CTA nova: textos\<nome>_cta.txt + voz.py) -> montar_sync (FX=1, MINSLOT=1,3, sync>=80) -> copia para G:\Meu Drive\PDA\v3_<nome>.mp4. NAO apaga nada. (escrito no fim de 07/11; usado na mao com sucesso nos reais 15-18, o script em si ainda NAO foi testado de ponta a ponta)"""
import os, sys, json, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
n, ini, img, comp = sys.argv[1:5]; PY = sys.executable
def sh(*a, env=None): return subprocess.run(a, capture_output=True, text=True, env={**os.environ, **(env or {})})
os.makedirs('audios/_antes_fix', exist_ok=True)
if os.path.exists(f'audios/{n}.mp3') and not os.path.exists(f'audios/_antes_fix/{n}.mp3'): shutil.copy(f'audios/{n}.mp3', f'audios/_antes_fix/{n}.mp3')
if not os.path.exists(f'extrair/_audio/{n}_orig.json'): shutil.copy(f'extrair/_audio/{n}.json', f'extrair/_audio/{n}_orig.json')
src = f'modelos/audios_novos/{n}.mp4'
r = sh('ffmpeg', '-y', '-v', 'error', '-i', src, '-vn', '-ac', '1', '-ar', '44100', '-af', 'volume=-8dB,adeclip=threshold=25:window=55:overlap=75,loudnorm=I=-17:TP=-2:LRA=9', '-c:a', 'libmp3lame', '-b:a', '160k', f'audios/{n}_orig.mp3')
if r.returncode: sys.exit('ERRO audio: ' + r.stderr[-200:])
w = json.load(open(f'extrair/_audio/{n}_orig.json', encoding='utf-8'))['words']
ends = [x['e'] for x in w if x['w'][-1] in '.!?']
ok = [e for e in ends if 58.0 <= e <= 62.3] or [e for e in ends if 50 <= e <= 62.3]
if ok: corte = max(ok) + 0.05
elif w[-1]['e'] <= 62.3: corte = w[-1]['e'] + 0.05
else: sys.exit('SEM fim de frase entre 50 e 62,3 s: escolher o corte a mao e rodar completar_voz.py')
if not os.path.exists(f'audios/{n}_cta.mp3'):
    shutil.copy('audios/real30_cta.mp3', f'audios/{n}_cta.mp3'); shutil.copy('extrair/_audio/real30_cta.json', f'extrair/_audio/{n}_cta.json')
r = sh(PY, 'ferramentas/completar_voz.py', n, f'{corte:.2f}'); print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:])
env = {'ESTILO': 'novo', 'FX': '1', 'MINSLOT': '1.3', 'TMAX': '0.30', 'FMAX': '5', 'BMAX': '0.28', 'SYNC_MIN': '80', 'SYNC_FLOOR': '0.85', 'COMP': comp}
for t in range(3):
    shutil.rmtree(f'extrair/_trabalho/sync_{n}', ignore_errors=True)
    if os.path.exists(f'extrair/_trabalho/{n}.mp4'): os.remove(f'extrair/_trabalho/{n}.mp4')
    r = sh(PY, 'ferramentas/montar_sync.py', n, ini, img, env=env)
    lin = [x for x in r.stdout.splitlines() if x.startswith('{')]
    if lin: break
if not lin: sys.exit('ERRO montagem: ' + (r.stdout + r.stderr)[-300:])
f = f'extrair/postar/{n}_v2.mp4'; os.makedirs(r'G:\Meu Drive\PDA', exist_ok=True); shutil.copy(f, rf'G:\Meu Drive\PDA\v3_{n}.mp4')
print('OK', n, lin[-1][:260])
