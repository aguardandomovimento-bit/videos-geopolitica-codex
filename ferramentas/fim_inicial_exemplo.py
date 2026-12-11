import os, sys, subprocess, glob
ROOT = r'C:\Users\namor\videos-geopolitica'; os.chdir(ROOT)
S = r'C:\Users\namor\AppData\Local\Temp\claude\9519414f725d5b3e\e7ade9ee-add8-436a-9124-9a6ff03b9f04\scratchpad'
def mean(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'volumedetect', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float([l.split('mean_volume:')[1].replace('dB', '').strip() for l in r.splitlines() if 'mean_volume' in l][0])
for n in range(212, 218):
    src = f'extrair/postar/v3_real{n}.mp4'
    tem = mean(src) - mean(f'audios/real{n}.mp3') >= 0.12
    r = subprocess.run([sys.executable, '-W', 'ignore', '-I', os.path.join(ROOT, 'ferramentas', 'finaliza.py')] + (['--sem-trilha'] if tem else []) + [str(n)], capture_output=True, text=True)
    print(f'real{n} trilha_ja_audivel={tem}:', (r.stdout + r.stderr).strip()[-160:].replace('\n', ' '), flush=True)
    # refaz o hardlink da triagem (arquivo identico)
    tri = f'triagem_videos/3_REFEITOS_AGUARDANDO_OK/v3_real{n}.mp4'
    try:
        if os.path.exists(tri): os.remove(tri)
        os.link(src, tri)
    except Exception as e: print('link', e)
    g = subprocess.run([sys.executable, '-W', 'ignore', '-I', 'ferramentas/portao_pda.py', f'real{n}'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print('\n'.join(l for l in g.stdout.splitlines() if 'metricas' not in l), flush=True)
