r"""Legenda queimada palavra por palavra (ASS + ffmpeg).
uso: python ferramentas\legenda.py <video.mp4> <palavras.json> [saida.mp4]
O estilo vem de ferramentas\legenda_estilo.json (fonte, tamanho, cores, posição, palavras por linha)."""
import os, sys, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'ferramentas'))
from recorte import THREADS

ESTILO = os.path.join(ROOT, 'ferramentas', 'legenda_estilo.json')


def bgr(hexa):
    h = hexa.lstrip('#')
    return f'&H00{h[4:6]}{h[2:4]}{h[0:2]}&'


def t(s):
    s = max(0.0, s)
    return f'{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}'


def esc(w):
    return w.replace('\\', '').replace('{', '(').replace('}', ')')


def gera_ass(words, saida, est=None):
    e = est or json.load(open(ESTILO, encoding='utf-8-sig'))
    n = e['palavras_por_linha']
    y = round(e['altura'] * e['posicao_y_pct'] / 100)
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {e['largura']}
PlayResY: {e['altura']}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pal,{e['fonte']},{e['tamanho_px']},{bgr(e['cor_texto'])},{bgr(e['cor_texto'])},{bgr(e['cor_contorno'])},&H80000000&,{-1 if e['negrito'] else 0},0,0,0,100,100,0,0,1,{e['contorno_px']},{e['sombra_px']},5,{e['margem_lateral_px']},{e['margem_lateral_px']},0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    txt = [esc(w['w'].upper() if e['maiusculas'] else w['w']) for w in words]
    linhas = []
    for g in range(0, len(words), n):
        idx = list(range(g, min(g + n, len(words))))
        prox = words[g + n]['s'] if g + n < len(words) else None
        for k, i in enumerate(idx):
            ini = words[i]['s']
            if k + 1 < len(idx):
                fim = words[idx[k + 1]]['s']
            else:  # última palavra da linha: segura até o fim da fala (ou a próxima linha, se vier logo em seguida)
                fim = words[i]['e'] + 0.05
                if prox is not None and prox - words[i]['e'] < 0.35:
                    fim = prox
            partes = [('{\\1c%s}%s{\\1c%s}' % (bgr(e['cor_palavra_ativa']), txt[j], bgr(e['cor_texto'])) if j == i else txt[j]) for j in idx]
            tot = len(' '.join(txt[j] for j in idx))
            fs = e['tamanho_px'] if tot <= 22 else max(48, int(e['tamanho_px'] * 22 / tot))  # linha longa: reduz a fonte para não quebrar em 3 linhas
            linhas.append(f"Dialogue: 0,{t(ini)},{t(max(fim, ini + 0.05))},Pal,,0,0,0,,{{\\pos({e['largura'] // 2},{y})\\fs{fs}}}{' '.join(partes)}")
    open(saida, 'w', encoding='utf-8-sig').write(cab + '\n'.join(linhas) + '\n')
    return len(linhas)


def queima(video, ass, saida):
    """Regrava o vídeo com a legenda; o áudio é copiado. Roda na pasta do .ass para o filtro não sofrer com 'C:' no caminho."""
    pasta, nome = os.path.split(os.path.abspath(ass))
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-threads', THREADS, '-filter_threads', THREADS, '-i', os.path.abspath(video),
                        '-vf', f'ass={nome}', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', os.path.abspath(saida)], cwd=pasta, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError('ffmpeg (legenda): ' + r.stderr[-400:])


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    v, j = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else os.path.splitext(v)[0] + '_leg.mp4'
    ass = os.path.splitext(out)[0] + '.ass'
    gera_ass(json.load(open(j, encoding='utf-8'))['words'], ass)
    queima(v, ass, out)
    print('ok', out)
