r"""(usuario 14/11 noite) LIMPEZA DE VIDEO USADO. NUNCA toca banco\ nem banco_nov\ (SAGRADOS).
- Sem --pda (chamado pelo entrega_pda.py ao ir ao PDA): master extrair\postar\v3_realN.mp4 + copias 720p + testes locais -> _lixo\pda_<dd-mm>; video-fonte do audio (Drive Audios/Depuracao) via para_lixo.
- Com --pda (VIDEO APROVADO pelo usuario: 'apos aprovado essa limpeza tem que acontecer'): tudo acima + a copia do PDA (G:\Meu Drive\PDA\*realN*).
uso: python ferramentas\sai_da_maquina.py N [N ...] [--pda]"""
import os, sys, glob, shutil, subprocess, time
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R); D = r'G:\Meu Drive'; PDA = '--pda' in sys.argv
dst = os.path.join('_lixo', 'pda_' + time.strftime('%d-%m')); os.makedirs(dst, exist_ok=True)
def dur(f):
    try: return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip())
    except Exception: return None
for n in [a for a in sys.argv[1:] if a.isdigit()]:
    cand = [f'extrair/postar/v3_real{n}.mp4'] + glob.glob(f'extrair/postar/_pda_720p_aprovados/*real{n}[_.]*') + glob.glob(f'extrair/_trabalho/TESTE_*real{n}.mp4')
    if PDA: cand += glob.glob(D + f'\\PDA\\*real{n}.mp4') + glob.glob(D + f'\\PDA\\*real{n}_*.mp4')
    feitos = []
    for f in dict.fromkeys(cand):
        if os.path.isfile(f) and 'banco' not in os.path.normpath(f).split(os.sep)[:2]:
            try: shutil.move(f, os.path.join(dst, os.path.basename(os.path.dirname(f)) + '__' + os.path.basename(f))); feitos.append(os.path.basename(f))
            except Exception as e: print('aviso', f, e)
    o = f'audios/real{n}_orig.mp3'; d0 = dur(o) if os.path.exists(o) else None; fonte = []
    if d0:
        for f in glob.glob(D + '\\\u00c1udios\\*.mp4') + glob.glob(D + '\\Depura\u00e7\u00e3o\\*.mp4'):
            d = dur(f)
            if d and abs(d - d0) < 0.03: fonte.append(f)
        if fonte: subprocess.run([sys.executable, 'ferramentas/para_lixo.py', *fonte])
    print(f'real{n}: saiu {len(feitos)} arquivo(s){" (com PDA)" if PDA else ""}: {", ".join(feitos) or "-"}; audio-fonte {len(fonte)}')
