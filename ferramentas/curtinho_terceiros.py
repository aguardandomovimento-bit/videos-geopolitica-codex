r"""CURTINHO COM AUDIO DE TERCEIROS (usuario 15/11 noite): corta o audio do banco (audios\realN_orig) no fim de frase <= FIM s, monta no modelo PADRAO (montar_personagem, CURTO=1, capa) e poe a SETINHA movel.
uso (venv-whisper): python ferramentas\curtinho_terceiros.py N pessoa "TITULO A|TITULO B" [FIM_s] [antagonista]     Saida: extrair\postar\curtinho_realN.mp4 (NAO vai ao PDA/Drive/celular sem ordem)."""
import os, sys, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
n, pessoa, titulo = sys.argv[1], sys.argv[2], sys.argv[3]; fim = float(sys.argv[4]) if len(sys.argv) > 4 else 30.5; antag = sys.argv[5] if len(sys.argv) > 5 else ''
d = json.load(open(f'extrair/_audio/real{n}_orig.json', encoding='utf-8')); w = d['words']
ok = [x['e'] for x in w if x['w'].strip()[-1:] in '.?!' and x['e'] <= fim] or [w[-1]['e']]; corte = ok[-1] + 0.35
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'audios/real{n}_orig.mp3', '-t', f'{corte + 0.3:.2f}', '-af', f'afade=t=out:st={corte - 0.05:.2f}:d=0.3,apad=pad_dur=0.3', '-c:a', 'libmp3lame', '-b:a', '160k', f'audios/real{n}.mp3'], check=True)
for k in ('words', 'segs'): d[k] = [x for x in d[k] if x['s'] < corte]
d['q']['duracao'] = round(corte + 0.3, 2); json.dump(d, open(f'extrair/_audio/real{n}.json', 'w', encoding='utf-8'), ensure_ascii=False)
env = dict(os.environ, SETA='0', CURTO='1', MIN_TOTAL='0', CAPA_TITULO=titulo, FORCE='1', PYTHONIOENCODING='utf-8'); env['ANTAG'] = antag or env.get('ANTAG', '')
r = subprocess.run([sys.executable, 'ferramentas/montar_personagem.py', f'real{n}', pessoa], env=env, capture_output=True, text=True, encoding='utf-8', errors='replace'); print(r.stdout[-700:], r.stderr[-400:] if r.returncode else '')
v = f'extrair/postar/v3_real{n}.mp4'
if not os.path.exists(v): sys.exit('montagem falhou')
dv = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.strip() or 30)
subprocess.run([sys.executable, 'ferramentas/setinha.py', v, f'extrair/postar/curtinho_real{n}.mp4', f'{max(0.8, dv - 10):.2f}'], check=True, env=dict(os.environ, SX='690', SY='915'))
