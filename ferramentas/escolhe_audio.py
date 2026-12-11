r"""REGRA 46 (usuario 12/11 noite, apos o Opus gastar ~10 min escolhendo audio): ESCOLHER AUDIO TEM TETO DE 2 MIN.
uso: ferramentas\.venv-whisper\Scripts\python.exe ferramentas\escolhe_audio.py
Varre audios\realN.mp3 livres (nao postados, nao no PDA/contas/standby/placar, >= 61,5 s, sem Saddam), roda o diagnostico de cota
(estoque_critico.py, sem baixar) e escolhe o 1o SEM PERSONAGEM CRITICO. Passou de 120 s ou nenhum serve ->
TEXTO PROPRIO: escrever textos\realN.txt (regras: sem numeros, sem fonte, sem palavras sensiveis, CTA variado, alvo 62 s),
voz_edge.py realN pt-BR-AntonioNeural 62 e montar com trilha (musica\, gerar_trilhas.py). Rodar ANTES de faz_video.py (relogio do video nao corre aqui)."""
import os, sys, re, glob, json, time, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
T0 = time.time(); TETO = 120; PY = sys.executable
resta = lambda: TETO - (time.time() - T0)
ms = open('ferramentas/montar_sync.py', encoding='utf-8-sig').read()
PES = {p[-1] for p in eval(re.search(r'PESSOAS = (\[.*?\])\nTEMAS', ms, re.S).group(1).replace('\n', ' '))}
try: PES |= {str(v) for v in json.load(open('banco_novo/_pessoas_extra.json', encoding='utf-8')).values()}
except Exception: pass
usado = ''
for f in ['PASSAGEM_DA_FAIXA/NOTAS_PILOTOS.csv', 'PASSAGEM_DA_FAIXA/REGISTRO_POSTADOS.csv', 'extrair/postagens_claude.txt', 'extrair/_placar_tempo.csv']:
    try: usado += open(f, encoding='utf-8', errors='ignore').read()
    except Exception: pass
usado += ' '.join(glob.glob('G:/Meu Drive/PDA/*') + glob.glob('G:/Meu Drive/contas/*/*') + glob.glob('extrair/standby/*') + glob.glob('extrair/postar/*') + glob.glob('extrair/_trabalho/rodadas_*'))
import unicodedata
norm = lambda x: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', x.lower()).encode('ascii', 'ignore').decode())
_mm = open('ferramentas/montar_mapas.py', encoding='utf-8-sig').read(); _ns = {}
exec(_mm[_mm.index('EU = ['):_mm.index(chr(10) + 'par = []')], _ns); LUG = _ns['L']   # (12/11 noite) lugares do modelo MAPAS: sem eles animacao = 0% e a trava reprova
def paradas(words):
    t = []
    for w in words:
        if norm(w.get('w', '')) in LUG and (not t or w['s'] - t[-1] >= 3.0): t.append(w['s'])
    return len(t)
dur = lambda f: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout or 0)
cands = sorted({m.group(1) for f in glob.glob('audios/real*.mp3') if (m := re.match(r'(real\d+x?)\.mp3$', os.path.basename(f)))}, key=lambda n: -int(re.sub(r'\D', '', n)))
for n in cands:
    if resta() <= 0: break
    if re.search(rf'{n}(?![0-9x])', usado): continue
    js = next((j for j in (f'extrair/_audio/{n}.json', f'extrair/_audio/{n}_orig.json') if os.path.exists(j)), None)
    if not js or dur(f'audios/{n}.mp3') < 61.5: continue
    txt = ' '.join(w.get('w', '') for w in json.load(open(js, encoding='utf-8'))['words']).lower()
    if 'saddam' in txt: continue
    _ws = json.load(open(js, encoding='utf-8'))['words']; _np = paradas(_ws); _min = int(0.30 * dur(f'audios/{n}.mp3') / 4.0 * 0.6) + 1   # ANIMD 4 s; ANIMGAP repete lugares (~0,6)
    if _np < _min: print(f'  {n} descartado: {_np} lugares p/ mapa (< {_min})', flush=True); continue
    alvo = os.path.basename(js)[:-5]
    try: o = subprocess.run([PY, 'ferramentas/estoque_critico.py', alvo], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=max(5, resta())).stdout
    except subprocess.TimeoutExpired: break
    lin = next((l for l in o.splitlines() if 'citado' in l), '')
    pes_cit = [e for e in re.findall(r'\| (\w+): citado', lin) if e in PES or os.path.isdir(f'banco_novo/_fotos/{e}')]
    crit_pes = [e for e in re.findall(r'\| (\w+): citado[^|]*CRITICO', lin) if e in PES or os.path.isdir(f'banco_novo/_fotos/{e}')]
    if pes_cit and not crit_pes:
        if not os.path.exists(f'extrair/_audio/{n}.json'): import shutil; shutil.copy(js, f'extrair/_audio/{n}.json')
        print(f'ESCOLHIDO {n} ({dur(f"audios/{n}.mp3"):.1f} s, {time.time() - T0:.0f} s) {lin[:250]}'); sys.exit(0)
    print(f'  {n} descartado: {"CRITICO " + ",".join(crit_pes) if crit_pes else "sem personagem no banco"}', flush=True)
print(f'NENHUM AUDIO EM {time.time() - T0:.0f} s -> REGRA 46: TEXTO PROPRIO (textos\\realN.txt + voz_edge.py realN pt-BR-AntonioNeural 62 + trilha). Nao gastar mais tempo procurando.'); sys.exit(3)
