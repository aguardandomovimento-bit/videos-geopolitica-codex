r"""(13/11 noite) Prepara a VOZ FINAL de audios de terceiros apos bloco_prep.py: CTA falado (voz_edge) + corte no fim de frase (completar_voz)
-> audios\realN.mp3 + extrair\_audio\realN.json (o que montar_mapas / refaz_modelo_novo usam). Mesmo passo de audio do lote_v6, sem montar.
uso (venv-whisper): python ferramentas\prep_voz_lote.py N [N ...]"""
import os, sys, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
PY = sys.executable; E = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}
plano = {p['n']: p for p in json.load(open('extrair/_trabalho/plano_prep.json', encoding='utf-8'))}
VOZES = ['pt-BR-AntonioNeural', 'pt-BR-FranciscaNeural', 'pt-BR-ThalitaNeural']
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip() or 0)
for n in map(int, sys.argv[1:]):
    nome = f'real{n}'; p = plano[n]
    if not p.get('cta'):   # (17/11) audio ja >= 62 s sem a cauda do TikTok: NAO poe CTA; so corta vinheta/nome da pagina
        r = subprocess.run([PY, 'ferramentas/audio_original.py', f"{n}@{p['corte'] - 0.05:.2f}"], capture_output=True, text=True, env=E); print(nome, (r.stdout + r.stderr).strip()[-120:], flush=True); continue
    if not os.path.exists(f'audios/{nome}_cta.mp3'):
        open(f'textos/{nome}_cta.txt', 'w', encoding='utf-8').write(p['cta'])
        r = subprocess.run([PY, 'ferramentas/voz_edge.py', nome + '_cta', VOZES[n % len(VOZES)]], capture_output=True, text=True, env=E)
        if r.returncode: print(nome, 'FALHA voz', (r.stdout + r.stderr)[-200:]); continue
    r = subprocess.run([PY, 'ferramentas/completar_voz.py', nome, str(p['corte'])], capture_output=True, text=True, env=E)
    if r.returncode: print(nome, 'FALHA completar', (r.stdout + r.stderr)[-200:]); continue
    d = dur(f'audios/{nome}.mp3'); print(f'{nome} voz final {d:.2f} s' + ('  <<< CURTA (< 61,5 s)' if d < 61.5 else ''), flush=True)
