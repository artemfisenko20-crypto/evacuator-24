# -*- coding: utf-8 -*-
"""make_decals.py - generate crisp Cyrillic vinyl lettering and Russian licence plate textures
for the Tripo tow-truck model (replaces the blurry baked text/numbers)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = r'D:\Projects\evacuator-24\model\tripo\decals'
os.makedirs(OUT, exist_ok=True)
F700 = r'D:\Projects\evacuator-24\assets-src\fonts-ttf\Oswald-700.ttf'
F600 = r'D:\Projects\evacuator-24\assets-src\fonts-ttf\Oswald-600.ttf'
F500 = r'D:\Projects\evacuator-24\assets-src\fonts-ttf\Oswald-500.ttf'
RED = (224, 38, 30)
DARK = (32, 40, 48)


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_text(draw, text, fpath, max_w, start_size, min_size=40):
    size = start_size
    while size > min_size:
        f = font(fpath, size)
        bb = draw.textbbox((0, 0), text, font=f)
        if bb[2] - bb[0] <= max_w:
            return f
        size -= 4
    return font(fpath, min_size)


def centered(draw, text, f, y, color, W):
    bb = draw.textbbox((0, 0), text, font=f)
    w = bb[2] - bb[0]
    draw.text(((W - w) / 2 - bb[0], y - bb[1]), text, font=f, fill=color)


def grad_bg(W, H, top, bot):
    im = Image.new('RGB', (W, H))
    dr = ImageDraw.Draw(im)
    for y in range(H):
        t = y / max(1, H - 1)
        c = tuple(int(round(top[i] * (1 - t) + bot[i] * t)) for i in range(3))
        dr.line([(0, y), (W, y)], fill=c)
    return im


def antialias(im, scale=2):
    """render at 2x for crisp edges then downsample"""
    return im.resize((im.width // scale, im.height // scale), Image.LANCZOS)


def make_door():
    W, H = 2048 * 2, 1318 * 2
    im = grad_bg(W, H, (206, 217, 226), (196, 208, 218))
    d = ImageDraw.Draw(im)
    centered(d, 'ЭВАКУАЦИЯ АВТО  •  24/7', fit_text(d, 'ЭВАКУАЦИЯ АВТО  •  24/7', F600, W - 420, 128), 160, DARK, W)
    centered(d, 'Эвакуатор 24', fit_text(d, 'Эвакуатор 24', F700, W - 420, 620), 390, RED, W)
    centered(d, '+7 983 623-33-69', fit_text(d, '+7 983 623-33-69', F700, W - 420, 540), 1100, RED, W)
    centered(d, 'КРУГЛОСУТОЧНО', fit_text(d, 'КРУГЛОСУТОЧНО', F600, W - 480, 200), 1920, RED, W)
    im = antialias(im)
    im.save(os.path.join(OUT, 'door.png'), optimize=True)
    print('door', im.size)


def make_hood():
    W, H = 2048 * 2, 720 * 2
    im = grad_bg(W, H, (188, 207, 224), (150, 176, 202))
    d = ImageDraw.Draw(im)
    centered(d, 'Эвакуатор 24', fit_text(d, 'Эвакуатор 24', F700, W - 460, 500), 120, RED, W)
    centered(d, '+7 983 623-33-69', fit_text(d, '+7 983 623-33-69', F700, W - 420, 620), 660, RED, W)
    im = antialias(im)
    im.save(os.path.join(OUT, 'hood.png'), optimize=True)
    print('hood', im.size)


def make_ws():
    W, H = 2048 * 2, 1024 * 2
    im = Image.new('RGB', (W, H), (245, 246, 248))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([18, 18, W - 18, H - 18], radius=65, outline=(205, 42, 34), width=42)
    centered(d, 'ЭВАКУАТОР 24', fit_text(d, 'ЭВАКУАТОР 24', F700, W - 260, 490), 150, RED, W)
    centered(d, '+7 983 623-33-69', fit_text(d, '+7 983 623-33-69', F700, W - 220, 440), 780, DARK, W)
    centered(d, 'КРУГЛОСУТОЧНО  •  ВЫЕЗД 24/7', fit_text(d, 'КРУГЛОСУТОЧНО  •  ВЫЕЗД 24/7', F600, W - 300, 210), 1480, RED, W)
    im = antialias(im)
    im.save(os.path.join(OUT, 'windshield.png'), optimize=True)
    print('windshield', im.size)


def make_plate():
    W, H = 1024 * 2, 221 * 2
    im = Image.new('RGB', (W, H), (248, 249, 250))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, W - 10, H - 10], radius=28, outline=(24, 26, 30), width=16)
    # left RUS flag band
    fx0, fy0, fw, fh = 88, 64, 156, 92
    d.rectangle([fx0, fy0, fx0 + fw // 3, fy0 + fh], fill=(255, 255, 255))
    d.rectangle([fx0 + fw // 3, fy0, fx0 + 2 * fw // 3, fy0 + fh], fill=(24, 78, 178))
    d.rectangle([fx0 + 2 * fw // 3, fy0, fx0 + fw, fy0 + fh], fill=(214, 40, 40))
    d.rectangle([fx0, fy0, fx0 + fw, fy0 + fh], outline=(60, 60, 60), width=3)
    centered(d, 'RUS', font(F600, 76), 186, (24, 26, 30), (fx0 + fw // 2) * 2 - fx0)
    # Russian plate: X974EM + region 55
    f = fit_text(d, 'Х974ЕМ', F600, 1340, 300)
    bb = d.textbbox((0, 0), 'Х974ЕМ', font=f)
    d.text((300 + (1400 - (bb[2] - bb[0])) / 2 - bb[0], (H - (bb[3] - bb[1])) / 2 - bb[1]), 'Х974ЕМ', font=f, fill=(20, 22, 26))
    # region box
    d.line([(1720, 30), (1720, H - 30)], fill=(24, 26, 30), width=10)
    cell_cx = (1720 + W) / 2
    f55 = fit_text(d, '55', F600, 240, 235)
    bb = d.textbbox((0, 0), '55', font=f55)
    d.text((cell_cx - (bb[2] - bb[0]) / 2 - bb[0], 48 - bb[1]), '55', font=f55, fill=(20, 22, 26))
    f_rus = font(F600, 66)
    bb = d.textbbox((0, 0), 'RUS', font=f_rus)
    d.text((cell_cx - (bb[2] - bb[0]) / 2 - bb[0], 296 - bb[1]), 'RUS', font=f_rus, fill=(20, 22, 26))
    im = antialias(im)
    im.save(os.path.join(OUT, 'plate.png'), optimize=True)
    print('plate', im.size)


make_door()
make_hood()
make_ws()
make_plate()
