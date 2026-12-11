r"""Ingere vídeos grandes JÁ EDITADOS (pasta Suporte do Drive) no banco.
uso: python ferramentas\ingerir_suporte.py <video.mp4> <tag> <clipes|fotos> [--cor-caixa]
 clipes: detecta cortes, cada cena >= 1,6 s vira um take de 2 s (1080x1920, 30 fps, sem áudio) em banco\geopolitica\geopolitica_<tag>_tNNN.mp4 + linha no banco.csv (pasta geopolitica, categoria ambiente; NUNCA identifica quem aparece).
 fotos : recorta a janela da foto (tarjas pretas via cropdetect), amplia para 9:16 PREENCHENDO a tela e salva um jpg por foto em fotos_banco\<tag>_NNN.jpg (a montagem já sorteia dessa pasta, com zoom).
Venv: ferramentas\.venv-whisper\Scripts\python.exe"""
import os, sys, re, csv, subprocess, collections
import cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from recorte import THREADS


def cortes(video, filtro=''):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-threads', THREADS, '-i', video, '-vf', f"{filtro}scale=270:-2,select='gt(scene,0.30)',showinfo", '-an', '-f', 'null', '-'], capture_output=True, text=True)
    return [float(x) for x in re.findall(r'pts_time:([\d.]+)', r.stderr)]


def duracao(video):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', video], capture_output=True, text=True).stdout.strip())


def segmentos(video, filtro=''):
    d = duracao(video)
    pts = [0.0] + cortes(video, filtro) + [d]
    return [(a, b) for a, b in zip(pts, pts[1:]) if b - a > 0.05]


def clipes(video, tag):
    os.makedirs('banco/geopolitica', exist_ok=True)
    segs = segmentos(video)
    existentes = {l.split(',')[0] for l in open('banco/banco.csv', encoding='utf-8')}
    linhas, n = [], 0
    for a, b in segs:
        d = b - a
        if d < 1.6:
            continue
        inis = [a + 0.12]
        if d >= 4.6:
            inis.append(a + 0.12 + 2.3)
        for ini in inis:
            dur = min(2.0, b - ini - 0.1)
            if dur < 1.5:
                continue
            n += 1
            take = f'geopolitica_{tag}_t{n:03d}'
            if take in existentes:
                continue
            out = f'banco/geopolitica/{take}.mp4'
            vf = 'fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1' + (f',tpad=stop_mode=clone:stop_duration={2.0 - dur:.2f}' if dur < 1.99 else '')
            r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', THREADS, '-ss', f'{ini:.3f}', '-t', f'{dur:.3f}', '-i', video, '-vf', vf, '-an', '-t', '2.0',
                                '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], capture_output=True, text=True)
            if r.returncode:
                print('erro', take, r.stderr[-200:])
                continue
            linhas.append([take, f'geopolitica_{tag}', 'geopolitica', f'{ini:.2f}', 'suporte', '', '0', '1.0', os.path.basename(video), 'geopolitica', 'ambiente', '0.0', '', '', '', '', ''])
    with open('banco/banco.csv', 'a', encoding='utf-8', newline='') as f:
        csv.writer(f).writerows(linhas)
    print(f'{tag}: {len(segs)} cenas -> {len(linhas)} takes')


def caixa(video):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-ss', '5', '-t', '90', '-i', video, '-vf', 'fps=2,cropdetect=limit=24:round=2', '-an', '-f', 'null', '-'], capture_output=True, text=True)
    c = collections.Counter(re.findall(r'crop=(\d+:\d+:\d+:\d+)', r.stderr))
    return c.most_common(1)[0][0] if c else None


def fotos(video, tag, usa_caixa):
    os.makedirs('fotos_banco', exist_ok=True)
    cx = caixa(video) if usa_caixa else None
    pre = f'crop={cx},' if cx else ''
    print('caixa:', cx)
    segs = segmentos(video, pre)
    n = 0
    for a, b in segs:
        if b - a < 0.6:
            continue
        t = a + (b - a) * 0.5
        tmp = f'fotos_banco/_tmp_{tag}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', video, '-frames:v', '1', '-vf', pre + 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920', '-q:v', '2', tmp], capture_output=True)
        im = cv2.imread(tmp)
        if im is None or im.std() < 22 or im.mean() > 235:  # quadro vazio / flash branco
            continue
        n += 1
        os.replace(tmp, f'fotos_banco/{tag}_{n:03d}.jpg')
    if os.path.exists(f'fotos_banco/_tmp_{tag}.jpg'):
        os.remove(f'fotos_banco/_tmp_{tag}.jpg')
    print(f'{tag}: {len(segs)} cenas -> {n} fotos')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) < 3:
        sys.exit(__doc__)
    video, tag, modo = a[:3]
    clipes(video, tag) if modo == 'clipes' else fotos(video, tag, '--cor-caixa' in sys.argv)
