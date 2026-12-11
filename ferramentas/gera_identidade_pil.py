r"""Gerador local rapido (<1s) de logo quadrada e capa horizontal estilo broadcast em PIL.
Uso: python gera_identidade_pil.py "<NOME>" "<INICIAIS>" "<SUBTITULO>" [paleta_idx]
Salva em C:\Users\namor\Downloads\<PRIMEIRO>_logo_<INI>.png e <PRIMEIRO>_capa_<INI>.png
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

PALETAS = [
    ('#0A2540', '#00D4FF', '#FFFFFF'),  # azul-marinho / ciano
    ('#1E293B', '#F59E0B', '#FFFFFF'),  # ardosia / ambar
    ('#3B0764', '#E879F9', '#FFFFFF'),  # roxo / magenta
    ('#064E3B', '#34D399', '#FFFFFF'),  # floresta / menta
    ('#450A0A', '#F87171', '#FFFFFF'),  # vinho / coral
    ('#172554', '#FACC15', '#FFFFFF'),  # royal / ouro
]


def _font(size, bold=True):
    for p in (
        r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf',
        r'C:\Windows\Fonts\segoeui.ttf',
    ):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def gerar(nome, ini, sub='NOTÍCIAS 24H', idx=None):
    if idx is None:
        idx = sum(ord(c) for c in nome) % len(PALETAS)
    bg, acc, fg = PALETAS[idx % len(PALETAS)]
    out_dir = r'C:\Users\namor\Downloads'
    tag = nome.strip().split()[0].upper()

    # Logo 1080x1080
    im = Image.new('RGB', (1080, 1080), bg)
    d = ImageDraw.Draw(im)
    d.ellipse([110, 110, 970, 970], outline=acc, width=18)
    d.ellipse([155, 155, 925, 925], outline=fg, width=6)
    f_ini = _font(360)
    bbox = d.textbbox((0, 0), ini.upper(), font=f_ini)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((1080 - tw) // 2 - bbox[0], (1080 - th) // 2 - bbox[1]), ini.upper(), fill=fg, font=f_ini)
    p_logo = os.path.join(out_dir, f'{tag}_logo_{ini.upper()}.png')
    im.save(p_logo)

    # Capa 1920x1080 com margem segura (>= 18% em todos os lados)
    cv = Image.new('RGB', (1920, 1080), bg)
    dc = ImageDraw.Draw(cv)
    for x in range(0, 1920, 80):
        dc.line([(x, 0), (x, 1080)], fill='#FFFFFF10' if False else bg, width=1)
    dc.rectangle([280, 320, 1640, 760], outline=acc, width=4)
    f_tit = _font(96)
    tit = nome.upper()
    tb = dc.textbbox((0, 0), tit, font=f_tit)
    while (tb[2] - tb[0]) > 1220 and f_tit.size > 48:
        f_tit = _font(f_tit.size - 6)
        tb = dc.textbbox((0, 0), tit, font=f_tit)
    dc.text(((1920 - (tb[2] - tb[0])) // 2 - tb[0], 430), tit, fill=fg, font=f_tit)
    f_sub = _font(44)
    sb = dc.textbbox((0, 0), sub.upper(), font=f_sub)
    sw, sh = sb[2] - sb[0], sb[3] - sb[1]
    px, py = (1920 - sw) // 2, 565
    dc.rounded_rectangle([px - 36, py - 14, px + sw + 36, py + sh + 22], radius=26, fill=acc)
    dc.text((px - sb[0], py - sb[1]), sub.upper(), fill=bg, font=f_sub)
    p_capa = os.path.join(out_dir, f'{tag}_capa_{ini.upper()}.png')
    cv.save(p_capa)
    return p_logo, p_capa


if __name__ == '__main__':
    nome = sys.argv[1]
    ini = sys.argv[2]
    sub = sys.argv[3] if len(sys.argv) > 3 else 'NOTÍCIAS 24H'
    idx = int(sys.argv[4]) if len(sys.argv) > 4 else None
    print(*gerar(nome, ini, sub, idx), sep='\n')
