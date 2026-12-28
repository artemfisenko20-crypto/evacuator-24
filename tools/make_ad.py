# -*- coding: utf-8 -*-
"""make_ad.py - render the vertical 1080x1920 beat-synced edit for 'Эвакуатор 24'
using the enhanced Tripo tow-truck renders and the 47.9-88.8 s segment of 500.mp3.
Layout: blurred backdrop + sharp rounded media card (whole truck visible) + kinetic captions.
Writes ad/ad.mp4, ad/poster.jpg, ad/caption.txt."""
import os, sys, math, json, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import numpy as np
import qrcode

ROOT = r'D:\Projects\evacuator-24'
AD = os.path.join(ROOT, 'ad')
RENDERS = os.path.join(ROOT, 'model', 'renders', 'tripo')
AUDIO = os.path.join(ROOT, 'assets-src', '500.mp3')
F700 = os.path.join(ROOT, 'assets-src', 'fonts-ttf', 'Oswald-700.ttf')
F600 = os.path.join(ROOT, 'assets-src', 'fonts-ttf', 'Oswald-600.ttf')
F500 = os.path.join(ROOT, 'assets-src', 'fonts-ttf', 'Oswald-500.ttf')
W, H, FPS = 1080, 1920, 30
SS = 2  # supersample for rounded shapes
BEATS = json.load(open(os.path.join(AD, 'beats.json'), encoding='utf-8'))
DUR = BEATS['duration']
NFRAMES = int(round(DUR * FPS))
PERIOD = BEATS['period']
OFFSET = BEATS['offset']

BG = (11, 15, 20)
AMBER = (255, 176, 32)
RED = (226, 55, 46)
STEEL = (199, 205, 212)
WHITE = (242, 245, 247)

FONT_H = ImageFont.truetype(F700, 118)
FONT_H2 = ImageFont.truetype(F700, 100)
FONT_H3 = ImageFont.truetype(F700, 74)
FONT_SUB = ImageFont.truetype(F600, 46)
FONT_SM = ImageFont.truetype(F600, 36)
FONT_PHONE = ImageFont.truetype(F700, 104)
FONT_TAG = ImageFont.truetype(F600, 40)
FONT_BRAND = ImageFont.truetype(F700, 42)

CARD_W = 1040          # media card max width
CARD_MAXH = 800        # media card max height
CARD_CY = 618          # vertical centre of the media card
CARD_R = 26
CARD_ZOOM_MARGIN = 1.12


def load_images():
    want = ['hero34', 'front34', 'side', 'rear34', 'door', 'plate', 'front', 'top34']
    ims = {}
    for n in want:
        p = os.path.join(RENDERS, n + '.png')
        if os.path.isfile(p):
            im = Image.open(p).convert('RGB')
            if n == 'plate':
                im = im.crop((0, 100, im.width, im.height))  # drop the hood-decal sliver at the top
            ims[n] = im
    if not ims:
        raise RuntimeError('No hero renders in ' + RENDERS)
    return ims


def cover_crop(im, tw, th):
    sc = max(tw / im.width, th / im.height)
    nw, nh = int(math.ceil(im.width * sc)), int(math.ceil(im.height * sc))
    r = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - tw) // 2
    y = (nh - th) // 2
    return r.crop((x, y, x + tw, y + th))


_BACK_CACHE = {}


def backdrop(name, im):
    """blurred, darkened, desaturated full-bleed cover of the render (cached)."""
    if name in _BACK_CACHE:
        return _BACK_CACHE[name]
    sm = cover_crop(im, W // 4, H // 4)
    sm = sm.filter(ImageFilter.GaussianBlur(4.5))
    bg = sm.resize((W, H), Image.BICUBIC)
    bg = ImageEnhance.Color(bg).enhance(0.72)
    bg = ImageEnhance.Brightness(bg).enhance(0.46)
    bg = Image.blend(bg, Image.new('RGB', (W, H), BG), 0.30)
    _BACK_CACHE[name] = bg
    return bg


def make_overlay():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx = (xx - W / 2) / (W / 2)
    ny = (yy - H / 2) / (H / 2)
    r = np.sqrt(nx * nx + ny * ny)
    vig = np.clip((r - 0.55) / 0.95, 0, 1) ** 1.8 * 110
    top = np.clip(1 - yy / 170, 0, 1) ** 1.5 * 150
    bot = np.clip((yy - 1010) / 520, 0, 1) ** 1.15 * 215
    a = np.clip(vig + top + bot, 0, 240).astype(np.uint8)
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[:, :, :3] = BG
    arr[:, :, 3] = a
    return Image.fromarray(arr, 'RGBA')


OVERLAY = make_overlay()


def make_qr(size=440):
    qr = qrcode.QRCode(version=2, error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=12, border=2)
    qr.add_data('tel:+79836233369')
    qr.make(fit=True)
    im = qr.make_image(fill_color=(18, 22, 28), back_color=(245, 246, 248)).convert('RGB')
    return im.resize((size, size), Image.NEAREST)


QR = make_qr(440)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def beat_phase(t):
    k = round((t - OFFSET) / PERIOD)
    bt = OFFSET + k * PERIOD
    return max(0.0, t - bt), k


def fit_font(dr, text, path, start, max_w, min_size=60):
    size = start
    while size > min_size:
        f = ImageFont.truetype(path, size)
        bb = dr.textbbox((0, 0), text, font=f)
        if bb[2] - bb[0] <= max_w:
            return f
        size -= 2
    return ImageFont.truetype(path, min_size)


def wrap2(dr, cap, path, start, max_w, min_size=68):
    """split into 1-2 balanced lines and shrink to fit max_w; returns (font, lines)."""
    if '\n' in cap:
        lines = [l.strip() for l in cap.split('\n') if l.strip()][:2]
        widest = max(lines, key=lambda s: dr.textbbox((0, 0), s, font=ImageFont.truetype(path, 100))[2])
        f = fit_font(dr, widest, path, start, max_w, min_size)
        return f, lines
    words = cap.split(' ')
    one = dr.textbbox((0, 0), cap, font=ImageFont.truetype(path, start))[2]
    if one <= max_w or len(words) < 2:
        return fit_font(dr, cap, path, start, max_w, min_size), [cap]
    best = None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        wa = dr.textbbox((0, 0), a, font=ImageFont.truetype(path, start))[2]
        wb = dr.textbbox((0, 0), b, font=ImageFont.truetype(path, start))[2]
        score = max(wa, wb) + abs(wa - wb) * 0.12
        if best is None or score < best[0]:
            best = (score, [a, b], max(wa, wb))
    lines = best[1]
    widest = max(lines, key=lambda s: dr.textbbox((0, 0), s, font=ImageFont.truetype(path, start))[2])
    f = fit_font(dr, widest, path, start, max_w, min_size)
    return f, lines


def text(dr, xy, s, f, fill, anchor='mm', shadow=True, stroke=0, alpha=255):
    x, y = xy
    if alpha < 255:
        fill = tuple(fill[:3]) + (alpha,)
    if shadow:
        sh = (0, 0, 0, int(190 * alpha / 255))
        dr.text((x + 4, y + 7), s, font=f, fill=sh, anchor=anchor,
                stroke_width=max(stroke, 1), stroke_fill=sh)
    dr.text((x, y), s, font=f, fill=fill, anchor=anchor,
            stroke_width=stroke, stroke_fill=fill)


def strip(dr, y, text_s, bg=AMBER, fg=BG, font=FONT_TAG, pad_x=34, height=74, alpha=255):
    bb = dr.textbbox((0, 0), text_s, font=font)
    tw = bb[2] - bb[0]
    tw_total = tw + pad_x * 2
    x0 = W / 2 - tw_total / 2
    dr.rounded_rectangle([x0, y - height / 2, x0 + tw_total, y + height / 2], radius=8,
                         fill=tuple(bg[:3]) + (alpha,))
    dr.text((W / 2, y - 2), text_s, font=font, fill=tuple(fg[:3]) + (alpha,), anchor='mm')


def header(dr, alpha=255):
    y = 94
    dr.rounded_rectangle([58, y - 34, 72, y + 34], radius=3, fill=RED + (alpha,))
    dr.text((92, y), 'ЭВАКУАТОР 24', font=FONT_BRAND, fill=WHITE + (alpha,), anchor='lm')
    dr.rounded_rectangle([W - 184, y - 30, W - 58, y + 30], radius=9, fill=AMBER + (alpha,))
    dr.text((W - 121, y), '24/7', font=ImageFont.truetype(F700, 38), fill=BG + (alpha,), anchor='mm')
    dr.line([58, 148, W - 58, 148], fill=(199, 205, 212, int(38 * alpha / 255)), width=2)


def phone_pill(dr, y, color=WHITE, bg=RED, font=FONT_PHONE, pad_x=44, pad_y=18, alpha=255):
    s = '+7 983 623 3369'
    bb = dr.textbbox((0, 0), s, font=font)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    h = th + pad_y * 2 + 4
    x0 = W / 2 - (tw + pad_x * 2) / 2
    dr.rounded_rectangle([x0, y - h / 2 + 6, x0 + tw + pad_x * 2, y + h / 2 + 6], radius=18,
                         fill=(0, 0, 0, int(110 * alpha / 255)))
    dr.rounded_rectangle([x0, y - h / 2, x0 + tw + pad_x * 2, y + h / 2], radius=18,
                         fill=bg + (alpha,))
    dr.text((W / 2, y - 4), s, font=font, fill=color + (alpha,), anchor='mm')


# ------------------------------------------------------------------ media card
_CARD_CACHE = {}


def card_assets(name, im):
    """returns dict with big (supersampled for zoom/pan), cw, ch, mask, shadow, border."""
    if name in _CARD_CACHE:
        return _CARD_CACHE[name]
    sc = min(CARD_W / im.width, CARD_MAXH / im.height)
    cw, ch = int(round(im.width * sc)), int(round(im.height * sc))
    big = im.resize((int(round(cw * CARD_ZOOM_MARGIN)), int(round(ch * CARD_ZOOM_MARGIN))), Image.LANCZOS)
    # rounded mask at 2x supersampling
    m = Image.new('L', (cw * SS, ch * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, cw * SS - 1, ch * SS - 1], radius=CARD_R * SS, fill=255)
    mask = m.resize((cw, ch), Image.LANCZOS)
    # shadow (blurred dark rounded rect)
    pad = 70
    sh = Image.new('RGBA', (cw + pad * 2, ch + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad - 6, pad + 14, pad + cw + 6, pad + ch + 30], radius=CARD_R + 8,
                                         fill=(0, 0, 0, 175))
    sh = sh.filter(ImageFilter.GaussianBlur(24))
    # border overlay
    bd = Image.new('RGBA', (cw * SS, ch * SS), (0, 0, 0, 0))
    ImageDraw.Draw(bd).rounded_rectangle([SS, SS, cw * SS - SS - 1, ch * SS - SS - 1], radius=CARD_R * SS,
                                         outline=(255, 255, 255, 42), width=2 * SS)
    border = bd.resize((cw, ch), Image.LANCZOS)
    # top gloss line
    _CARD_CACHE[name] = dict(big=big, cw=cw, ch=ch, mask=mask, shadow=sh, pad=pad, border=border)
    return _CARD_CACHE[name]


def render_card(name, im, zoom, px=0.0, py=0.0):
    """crop the supersampled card image and return RGB card at base size."""
    a = card_assets(name, im)
    big, cw, ch = a['big'], a['cw'], a['ch']
    bw, bh = big.size
    mw, mh = cw / zoom, ch / zoom           # crop size in base-res pixels
    sx, sy = bw / cw, bh / ch               # big pixels per base pixel
    mw_b, mh_b = mw * sx, mh * sy
    cx = bw / 2 + px * (bw - mw_b) / 2
    cy = bh / 2 + py * (bh - mh_b) / 2
    x0 = max(0, min(bw - mw_b, cx - mw_b / 2))
    y0 = max(0, min(bh - mh_b, cy - mh_b / 2))
    crop = big.crop((int(round(x0)), int(round(y0)), int(round(x0 + mw_b)), int(round(y0 + mh_b))))
    return crop.resize((cw, ch), Image.LANCZOS)


def paste_card(frame, name, im, zoom=1.0, px=0.0, py=0.0, punch=1.0, bright=1.0, cy=CARD_CY,
               fade=1.0, alpha=255):
    a = card_assets(name, im)
    cw, ch = a['cw'], a['ch']
    card = render_card(name, im, zoom, px, py)
    if bright > 1.005:
        card = ImageEnhance.Brightness(card).enhance(bright)
    card = Image.composite(card, Image.new('RGB', (cw, ch), BG), a['mask'])
    card = card.convert('RGBA')
    card = Image.alpha_composite(card, a['border'])
    x = (W - cw) // 2
    y = int(round(cy - ch / 2))
    # shadow
    sh = a['shadow']
    sh_x = x - a['pad']
    sh_y = y - a['pad']
    if fade < 1.0:
        am = card.getchannel('A').point(lambda v: int(v * fade))
        card.putalpha(am)
    if abs(punch - 1.0) > 0.002:
        nw, nh = max(1, int(round(cw * punch))), max(1, int(round(ch * punch)))
        card = card.resize((nw, nh), Image.BICUBIC)
        nx = int(round(W / 2 - nw / 2))
        ny = int(round(cy - nh / 2))
        # paste shadow scaled around centre
        sh2 = sh.resize((int(sh.width * punch), int(sh.height * punch)), Image.BILINEAR)
        frame.paste(sh2, (int(round(W / 2 - sh2.width / 2)), int(round(cy - sh2.height / 2))), sh2)
        frame.paste(card, (nx, ny), card)
    else:
        frame.paste(sh, (sh_x, sh_y), sh)
        frame.paste(card, (x, y), card)
    return cw, ch


# shot: (t0, t1, image, zoom0, zoom1, caption, sub, style)
# styles: hero | claim | phone | plate | break | end
SHOTS = [
    (0.00, 1.66, 'hero34', 1.004, 1.050, 'ЭВАКУАТОР 24', 'ЭВАКУАЦИЯ АВТО • 24/7', 'hero'),
    (1.66, 3.32, 'front', 1.004, 1.050, 'ПРИЕДЕМ БЫСТРО', 'ОДИН ЗВОНОК — И МЫ В ПУТИ', 'claim'),
    (3.32, 4.98, 'side', 1.004, 1.050, 'БЕРЕЖНАЯ\nПОГРУЗКА', 'ПЛАТФОРМА • ЛЕБЁДКА • СТРОПЫ', 'claim'),
    (4.98, 6.64, 'door', 1.004, 1.050, 'ЗВОНИ СЕЙЧАС', 'КРУГЛОСУТОЧНО • БЕЗ ВЫХОДНЫХ', 'phone'),
    (6.64, 8.30, 'rear34', 1.004, 1.050, 'РАБОТАЕМ НОЧЬЮ', 'ВЫЕЗД В ЛЮБОЕ ВРЕМЯ', 'claim'),
    (8.30, 9.97, 'hero34', 1.050, 1.006, 'НЕ ОСТАВИМ\nНА ДОРОГЕ', 'ЭВАКУАЦИЯ С МЕСТА ДТП', 'claim'),
    (9.97, 11.63, 'plate', 1.040, 1.006, 'Х974ЕМ 55', 'ЭВАКУАТОР 24 • 24/7', 'plate'),
    (11.63, 13.29, 'front34', 1.004, 1.050, 'ПОЛНЫЙ\nКОМПЛЕКТ', 'ЛЕБЁДКА • СТРОПЫ • ФИКСАЦИЯ', 'claim'),
    (13.29, 14.95, 'top34', 1.004, 1.050, 'ВЕЗЁМ БЕРЕЖНО', 'АВТО НА ПЛАТФОРМЕ', 'claim'),
    (14.95, 16.61, 'door', 1.004, 1.050, 'ОДИН ЗВОНОК', 'ЭВАКУАЦИЯ • 24/7', 'phone'),
    (16.61, 18.10, 'side', 1.050, 1.006, 'ЭВАКУАТОР 24', 'ВСЕГДА НА СВЯЗИ', 'hero'),
    # BREAK 18.1 - 22.1: slow, moody
    (18.10, 22.10, 'door', 1.006, 1.060, 'НУЖНА ЭВАКУАЦИЯ?', 'ОДИН ЗВОНОК — И МЫ В ПУТИ', 'break'),
    # DROP 2
    (22.10, 23.76, 'hero34', 1.004, 1.050, 'ЭВАКУАТОР 24', 'КРУГЛОСУТОЧНО', 'hero'),
    (23.76, 25.43, 'front34', 1.050, 1.006, 'ВЫЕЗД 24/7', 'ДНЁМ И НОЧЬЮ', 'claim'),
    (25.43, 27.09, 'plate', 1.040, 1.006, 'Х974ЕМ 55', 'ЧИСТО • БЕРЕЖНО • БЫСТРО', 'plate'),
    (27.09, 28.75, 'side', 1.004, 1.050, 'ЛЮБОЙ АВТОМОБИЛЬ', 'ЛЕГКОВОЙ • КРОССОВЕР • СЕДАН', 'claim'),
    (28.75, 30.41, 'rear34', 1.050, 1.006, 'ПОСЛЕ ДТП', 'ЗАБЕРЁМ С МЕСТА АВАРИИ', 'claim'),
    (30.41, 32.07, 'door', 1.004, 1.050, 'НЕ ЗАВОДИТСЯ?', 'ПОГРУЗИМ ДАЖЕ НЕ НА ХОДУ', 'phone'),
    (32.07, 33.74, 'hero34', 1.050, 1.006, 'ЭВАКУАТОР 24', '24 ЧАСА • 7 ДНЕЙ', 'hero'),
    (33.74, 35.40, 'top34', 1.050, 1.006, 'ЗАГЛОХ ИЛИ ЗАСТРЯЛ?', 'ЛЕБЁДКА • СТРОПЫ • ФИКСАЦИЯ', 'claim'),
    (35.40, 40.90, 'hero34', 1.004, 1.050, 'ВЫЗОВ ЭВАКУАТОРА', '+7 983 623 3369', 'end'),
]

# fine layout
STRIP_Y = 1128
PHONE_Y = 1612


def draw_marks(dr, flash):
    """beat-reactive top / bottom accent bars."""
    if flash > 0.04:
        a = int(200 * flash)
        dr.rectangle([0, 0, W, 10], fill=AMBER + (a,))
        dr.rectangle([0, H - 12, W, H], fill=RED + (a,))
    else:
        dr.rectangle([0, H - 12, W, H], fill=AMBER + (210,))


def render_frame(t, ims):
    shot = SHOTS[-1]
    for s in SHOTS:
        if s[0] <= t < s[1]:
            shot = s
            break
    t0, t1, name, z0, z1, cap, sub, style = shot
    if name not in ims:
        name = next(iter(ims.keys()))
    im = ims[name]
    u = (t - t0) / max(0.001, t1 - t0)
    age = t - t0
    bdt, bk = beat_phase(t)
    flash = max(0.0, 1.0 - bdt / 0.13) ** 2

    # ---- backdrop
    frame = backdrop(name, im).copy()
    if style == 'break':
        frame = Image.blend(frame, Image.new('RGB', (W, H), BG), 0.34)
    elif style == 'end':
        frame = Image.blend(frame, Image.new('RGB', (W, H), BG), 0.50)
    elif style in ('claim', 'phone', 'plate', 'hero'):
        frame = Image.blend(frame, Image.new('RGB', (W, H), BG), 0.14)
    frame = Image.alpha_composite(frame.convert('RGBA'), OVERLAY).convert('RGB')
    dr = ImageDraw.Draw(frame, 'RGBA')
    draw_marks(dr, flash)

    # ---- header
    header(dr, 255 if style != 'end' else 235)

    # ---- media card
    if style == 'end':
        # end card: strip + headline + QR + phone + truck card
        qa = ease_out((age - 0.20) / 0.45)
        punch = 1.0 + 0.06 * math.exp(-age / 0.16)
        strip(dr, 212, 'ЭВАКУАТОР 24', bg=RED, fg=WHITE, font=ImageFont.truetype(F700, 56), height=92, pad_x=44)
        f_h = fit_font(dr, cap, F700, 84, W - 100)
        text(dr, (W / 2, 312), cap, f_h, WHITE, stroke=1)
        # QR panel
        qs = 440
        padq = 16
        if qa > 0:
            qsize = int(round((qs + padq * 2) * (0.92 + 0.08 * qa)))
            qx = (W - qsize) // 2
            qy = 384 + (qs + padq * 2 - qsize) // 2
            dr.rounded_rectangle([qx - 4, qy - 2, qx + qsize + 4, qy + qsize + 8], radius=26,
                                 fill=(0, 0, 0, int(120 * qa)))
            dr.rounded_rectangle([qx, qy, qx + qsize, qy + qsize], radius=22,
                                 fill=(245, 246, 248, int(255 * qa)))
            qimg = QR if qsize == qs + padq * 2 else QR.resize((qsize - padq * 2, qsize - padq * 2), Image.NEAREST)
            if qa >= 0.98:
                frame.paste(qimg, ((W - qs) // 2, 384 + padq))
            else:
                qr_rgba = qimg.convert('RGBA')
                qr_rgba.putalpha(int(255 * qa))
                frame.paste(qr_rgba, ((W - qsize) // 2 + padq, 384 + (qs + padq * 2 - qsize) // 2 + padq), qr_rgba)
            dr = ImageDraw.Draw(frame, 'RGBA')
        text(dr, (W / 2, 902), 'НАВЕДИ КАМЕРУ И ПОЗВОНИ', FONT_SUB, STEEL)
        phone_pill(dr, 1052, WHITE, RED, alpha=int(255 * min(1.0, qa + 0.15)) if age < 0.4 else 255)
        paste_card(frame, name, im, zoom=1.004 + 0.046 * ease_in_out(u), punch=1.0,
                   bright=1 + 0.14 * flash, cy=1470)
        dr = ImageDraw.Draw(frame, 'RGBA')
        text(dr, (W / 2, 1822), 'КРУГЛОСУТОЧНО • 24/7 • БЕЗ ВЫХОДНЫХ', ImageFont.truetype(F600, 36), AMBER)
        return frame

    # regular shots: card with punch-in + gentle KB zoom
    zoom = z0 + (z1 - z0) * ease_out(min(1.0, u * 1.15))
    px = math.sin((t0 + t) * 1.35 + 0.6) * 0.35
    py = math.cos((t0 + t) * 0.95) * 0.25
    if style == 'break':
        punch = 1.0
        bright = 1 + 0.10 * flash
        cy = CARD_CY - 8 * ease_in_out(u)
    else:
        punch = 1.0 + 0.055 * math.exp(-age / 0.11)
        bright = 1 + 0.20 * flash
        cy = CARD_CY
    paste_card(frame, name, im, zoom=zoom, px=px, py=py, punch=punch, bright=bright, cy=cy)
    dr = ImageDraw.Draw(frame, 'RGBA')
    # soft dark gradient behind caption block
    grad_top = 1040
    for y in range(grad_top, H, 8):
        a = int(min(215, max(0, (y - grad_top) / 420) * 215))
        dr.rectangle([0, y, W, y + 8], fill=BG + (a,))

    if style == 'break':
        strip(dr, STRIP_Y, 'КРУГЛОСУТОЧНО', bg=AMBER, fg=BG, font=FONT_TAG, height=74)
        f = fit_font(dr, cap, F700, 112, W - 90)
        text(dr, (W / 2, 1262), cap, f, WHITE, stroke=1)
        phone_pill(dr, 1452, WHITE, RED)
        text(dr, (W / 2, 1614), sub, FONT_SUB, STEEL)
    elif style == 'phone':
        strip(dr, STRIP_Y, cap, bg=RED, fg=WHITE, font=ImageFont.truetype(F600, 44), height=84, pad_x=44)
        phone_pill(dr, 1296, WHITE, RED, font=ImageFont.truetype(F700, 110))
        text(dr, (W / 2, 1486), 'ЭВАКУАЦИЯ • 24/7', FONT_H3, AMBER)
        text(dr, (W / 2, 1582), sub, FONT_SUB, STEEL)
    elif style == 'hero':
        strip(dr, STRIP_Y, sub, bg=AMBER, fg=BG, font=ImageFont.truetype(F600, 42), height=74, pad_x=40)
        f = fit_font(dr, cap, F700, int(136 * punch), W - 80)
        text(dr, (W / 2, 1268), cap, f, WHITE, stroke=2)
        phone_pill(dr, PHONE_Y, WHITE, RED)
        text(dr, (W / 2, 1764), 'КРУГЛОСУТОЧНО • БЕЗ ВЫХОДНЫХ', ImageFont.truetype(F600, 36), STEEL)
    elif style == 'plate':
        strip(dr, STRIP_Y - 20, sub, bg=RED, fg=WHITE, font=ImageFont.truetype(F600, 42), height=74, pad_x=40)
        f = fit_font(dr, cap, F700, int(146 * punch), W - 100)
        text(dr, (W / 2, 1250), cap, f, WHITE, stroke=2)
        text(dr, (W / 2, 1392), 'ЭВАКУАТОР 24', FONT_H3, AMBER)
        phone_pill(dr, PHONE_Y, WHITE, RED)
    else:  # claim
        strip(dr, STRIP_Y, sub, bg=(255, 176, 32, 235), fg=BG, font=ImageFont.truetype(F600, 38), height=68, pad_x=38)
        f, lines = wrap2(dr, cap, F700, int(122 * punch), W - 90, min_size=66)
        if len(lines) == 1:
            text(dr, (W / 2, 1256), lines[0], f, WHITE, stroke=2)
        else:
            text(dr, (W / 2, 1196), lines[0], f, WHITE, stroke=2)
            text(dr, (W / 2, 1196 + int(f.size * 1.04)), lines[1], f, WHITE, stroke=2)
        phone_pill(dr, PHONE_Y, WHITE, RED)
    return frame


def main():
    ims = load_images()
    print('IMAGES', len(ims), 'dur', DUR, 'frames', NFRAMES)
    raw = subprocess.Popen(
        ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
         '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-',
         '-ss', str(BEATS['clip_start']), '-i', AUDIO,
         '-t', '%.3f' % DUR, '-map', '0:v', '-map', '1:a',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '192k',
         '-af', 'afade=t=in:st=0:d=0.15,afade=t=out:st=%.2f:d=0.5' % (DUR - 0.5),
         '-movflags', '+faststart', os.path.join(AD, 'ad.mp4')],
        stdin=subprocess.PIPE)
    poster_t = 1.3
    for i in range(NFRAMES):
        t = i / FPS
        fr = render_frame(t, ims)
        raw.stdin.write(fr.tobytes())
        if i % 150 == 0:
            print('FRAME', i, '/', NFRAMES, round(t, 1), 's', flush=True)
        if i == int(poster_t * FPS):
            fr.save(os.path.join(AD, 'poster.jpg'), quality=92)
    raw.stdin.close()
    rc = raw.wait()
    print('FFMPEG', rc, 'size', os.path.getsize(os.path.join(AD, 'ad.mp4')))
    open(os.path.join(AD, 'caption.txt'), 'w', encoding='utf-8').write(
        'Эвакуатор 24 — круглосуточная эвакуация автомобилей.\n'
        'Один звонок — и эвакуатор в пути: после ДТП, при поломке, если машина заглохла или застряла.\n'
        'Бережная погрузка на платформу: лебёдка, стропы и надёжная фиксация.\n'
        'Звоните круглосуточно: +7 983 623 3369 (в редакторе: +79836233369).\n'
        'Эвакуатор Х974ЕМ 55. 24/7, без выходных.\n'
        'Сайт: https://artemfisenko20-crypto.github.io/evacuator-24/ (зеркало: https://evacuator-24.surge.sh/).\n'
        '#эвакуатор #эвакуацияавто #эвакуатор24 #помощьнадороге #дтп')
    print('AD_DONE')


if __name__ == '__main__':
    main()
