r"""(12/11 ~11h20, ORDEM EXPRESSA do usuario: 'zerar o banco... limpar em relacao aos videos LONGOS (nao os que montam videos)... recomecar do zero a partir do Ronaldo')
MOVE (nao apaga) todo .mp4 de video longo pronto para _lixo\zerados_longos_<data>\<origem>\... ; registra em lixo_log.txt.
NAO toca: banco_novo (takes/fotos), clipes_originais, audios, extrair\_audio, curtinhos, Suporte, contas\pereira, Fotos, Audios, Modelos, H:\."""
import os, shutil, time, glob
R = r'C:\Users\namor\videos-geopolitica'; os.chdir(R)
LOCS = ['refinamento', r'extrair\postar', 'videos_pra_postar', 'triagem_videos', 'banco_aprovados_modelo', 'aprovados_maquina',
        r'G:\Meu Drive\PDA', r'G:\Meu Drive\postar', r'G:\Meu Drive\banco_prontos', r'G:\Meu Drive\refinamento', r'G:\Meu Drive\reservados', r'G:\Meu Drive\aprovados', r'G:\Meu Drive\PILOTOS_MAPAS_12-11']
LOCS += [d for d in glob.glob(r'G:\Meu Drive\contas\*') if os.path.isdir(d) and os.path.basename(d).lower() != 'pereira']
DST = os.path.join(R, '_lixo', 'zerados_longos_' + time.strftime('%Y-%m-%d'))
log = open(os.path.join(R, 'lixo_log.txt'), 'a', encoding='utf-8'); n = 0; fal = 0
arqs = [(loc, os.path.join(dp, f)) for loc in LOCS if os.path.isdir(loc) for dp, _, fs in os.walk(loc) for f in fs if f.lower().endswith('.mp4')]
arqs += [(r'extrair\_trabalho', f) for f in glob.glob(r'extrair\_trabalho\leve_*.mp4')]
for loc, f in arqs:
    rel = os.path.relpath(f, loc); tag = loc.replace('G:\\Meu Drive\\', 'DRIVE_').replace('\\', '_').replace(':', '')
    d = os.path.join(DST, tag, rel); os.makedirs(os.path.dirname(d), exist_ok=True)
    try: shutil.move(f, d); n += 1; log.write(f"{time.strftime('%d/%m %H:%M')} ZERAR_LONGOS (ordem usuario) {f} -> {d}\n")
    except Exception as e: fal += 1; print('falha', f, e)
print(f'movidos {n}, falhas {fal} -> {DST}')
