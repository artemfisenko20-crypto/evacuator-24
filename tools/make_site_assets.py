# -*- coding: utf-8 -*-
"""make_site_assets.py - favicon.svg/png, apple-touch-icon, og.jpg, hero-fallback.jpg from Tripo renders."""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = r'D:\Projects\evacuator-24'
SITE = os.path.join(ROOT, 'site')
IMG = os.path.join(SITE, 'assets', 'img')
REN = os.path.join(ROOT, 'model', 'renders', 'tripo')
F700 = os.path.join(ROOT, 'assets-src', 'fonts-ttf', 'Oswald-700.ttf')
F600 = os.path.join(ROOT, 'assets-src', 'fonts-ttf', 'Oswald-600.ttf')
F500 = os.path.join(ROOT, 'assets-src', 'fonts-ttf', 'Oswald-500.ttf')
os.makedirs(IMG, exist_ok=True)

BG = (11, 15, 20)
AMBER = (255, 176, 32)
RED = (226, 55, 46)
STEEL = (199, 205, 212)
WHITE = (242, 245, 247)


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


# ------------------------------------------------------------------ icon (512 master)
def make_icon_master():
    S = 512
    ss = 2
    W = S * ss
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    r = int(W * 0.22)
    dr.rounded_rectangle([0, 0, W - 1, W - 1], radius=r, fill=BG)
    # subtle radial glow top
    glow = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i in range(30):
        rr = int(W * (0.75 - i * 0.02))
        a = int(6 + i * 1.6)
        gd.ellipse([W * 0.72 - rr, -rr * 0.55, W * 0.72 + rr, rr * 1.1], fill=(64, 105, 160, a))
    mask = Image.new('L', (W, W), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, W - 1], radius=r, fill=255)
    im = Image.composite(Image.alpha_composite(Image.new('RGBA', (W, W), BG + (255,)), glow), im, mask)
    dr = ImageDraw.Draw(im)

    # red vertical brand bar left
    dr.rounded_rectangle([int(W * 0.085), int(W * 0.12), int(W * 0.125), int(W * 0.52)], radius=int(W * 0.02), fill=RED)
    # big 24
    f = ImageFont.truetype(F700, int(W * 0.50))
    bb = dr.textbbox((0, 0), '24', font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = W / 2 + W * 0.035 - tw / 2 - bb[0]
    ty = W * 0.42 - th / 2 - bb[1]
    # glow under text
    gl = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(gl).text((tx, ty), '24', font=f, fill=AMBER + (140,))
    gl = gl.filter(ImageFilter.GaussianBlur(int(W * 0.018)))
    im = Image.alpha_composite(im, gl)
    dr = ImageDraw.Draw(im)
    dr.text((tx, ty), '24', font=f, fill=AMBER)

    # hazard stripe bottom
    bar = Image.new('RGBA', (W, int(W * 0.105)), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bar)
    bd.rectangle([0, 0, W, bar.height], fill=BG)
    step = int(W * 0.085)
    for x in range(-bar.height * 2, W + step, step * 2):
        bd.polygon([(x, bar.height), (x + step, bar.height), (x + step + bar.height, 0), (x + bar.height, 0)], fill=AMBER)
    clip = Image.new('L', (W, int(W * 0.105)), 0)
    ImageDraw.Draw(clip).rounded_rectangle([int(W * 0.085), 0, int(W * 0.915), bar.height], radius=int(W * 0.025), fill=255)
    im.paste(bar, (0, int(W * 0.83)), clip)

    im = im.resize((S, S), Image.LANCZOS)
    return im


icon = make_icon_master()
icon.save(os.path.join(IMG, 'apple-touch-icon.png'), optimize=True)
icon.resize((64, 64), Image.LANCZOS).save(os.path.join(IMG, 'favicon.png'), optimize=True)
# favicon.ico not needed; favicon.svg hand-written
icon.resize((32, 32), Image.LANCZOS).save(os.path.join(IMG, 'favicon-32.png'), optimize=True)
print('icons ok')

svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <defs>
    <clipPath id="c"><rect width="64" height="64" rx="14"/></clipPath>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#1C2632"/><stop offset="1" stop-color="#0B0F14"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#c)">
    <rect width="64" height="64" fill="url(#g)"/>
    <rect x="5" y="8" width="3" height="27" rx="1.5" fill="#E2372E"/>
    <text x="35" y="42" text-anchor="middle" font-family="Oswald, 'Arial Narrow', Arial, sans-serif" font-weight="700" font-size="34" fill="#FFB020">24</text>
    <g fill="#FFB020">
      <polygon points="5,55 11,55 8,51 2,51"/><polygon points="19,55 25,55 22,51 16,51"/>
      <polygon points="33,55 39,55 36,51 30,51"/><polygon points="47,55 53,55 50,51 44,51"/>
      <polygon points="61,55 67,55 64,51 58,51"/>
    </g>
  </g>
</svg>
'''
open(os.path.join(SITE, 'favicon.svg'), 'w', encoding='utf-8').write(svg)

# ------------------------------------------------------------------ hero fallback (1400x875)
src = Image.open(os.path.join(REN, 'hero34.png')).convert('RGB')
hw, hh = 1400, 875
sc = max(hw / src.width, hh / src.height)
fb = src.resize((int(src.width * sc + 0.5), int(src.height * sc + 0.5)), Image.LANCZOS)
cx, cy = (fb.width - hw) // 2, (fb.height - hh) // 2
fb = fb.crop((cx, cy, cx + hw, cy + hh))
fb.save(os.path.join(IMG, 'hero-fallback.jpg'), quality=86, optimize=True, progressive=True)
print('hero-fallback', os.path.getsize(os.path.join(IMG, 'hero-fallback.jpg')))

# ------------------------------------------------------------------ OG 1200x630
OW, OH = 1200, 630
hero = Image.open(os.path.join(REN, 'hero34.png')).convert('RGB')
# hero is 1600x1000; scale to cover 1200x630 and bias to the right so the truck stays visible
sc = max(OW / hero.width, OH / hero.height) * 1.02
hg = hero.resize((int(hero.width * sc + 0.5), int(hero.height * sc + 0.5)), Image.LANCZOS)
left = int((hg.width - OW) * 0.60)
top = int((hg.height - OH) * 0.50)
og = hg.crop((left, top, left + OW, top + OH))
og = ImageEnhance.Contrast(og).enhance(1.06)
og = ImageEnhance.Color(og).enhance(1.08)

# left + bottom gradient for text
ov = Image.new('RGBA', (OW, OH), (0, 0, 0, 0))
px = ov.load()
for x in range(OW):
    a = int(max(0.0, 1 - x / 860) ** 1.15 * 246)
    if a:
        for y in range(OH):
            r, g, b, _ = px[x, y]
            px[x, y] = (BG[0], BG[1], BG[2], a)
# bottom stripe
bot = Image.new('RGBA', (OW, OH), (0, 0, 0, 0))
bd = ImageDraw.Draw(bot)
for y in range(OH):
    a = int(max(0.0, (y - 430) / 200) ** 1.4 * 200)
    if a:
        bd.line([(0, y), (OW, y)], fill=BG + (a,))
ov = Image.alpha_composite(ov, bot)
og = Image.alpha_composite(og.convert('RGBA'), ov)

dr = ImageDraw.Draw(og)
# brand row
dr.rounded_rectangle([64, 52, 76, 108], radius=2, fill=RED)
f_brand = ImageFont.truetype(F700, 34)
dr.text((92, 80), 'ЭВАКУАТОР 24', font=f_brand, fill=WHITE, anchor='lm')
# 24/7 chip
f_chip = ImageFont.truetype(F700, 26)
bb = dr.textbbox((0, 0), '24/7', font=f_chip)
cw = bb[2] - bb[0] + 30
dr.rounded_rectangle([92 + 252 + 18, 62, 92 + 252 + 18 + cw, 100], radius=6, fill=AMBER)
dr.text((92 + 252 + 18 + cw / 2, 80), '24/7', font=f_chip, fill=BG, anchor='mm')

# headline
f_h1 = ImageFont.truetype(F700, 104)
f_h2 = ImageFont.truetype(F700, 58)
dr.text((62, 150), 'ЭВАКУАТОР', font=f_h1, fill=WHITE)
dr.text((62, 246), '24', font=f_h1, fill=AMBER)
# align second line "24" with a RED strip? keep big 24 amber, then sub
dr.text((62 + 128, 282), 'КРУГЛОСУТОЧНО', font=f_h2, fill=WHITE)
dr.text((62 + 128, 348), 'ВЫЕЗД 24/7', font=ImageFont.truetype(F600, 36), fill=AMBER)

# phone pill
f_ph = ImageFont.truetype(F700, 62)
ph = '+7 983 623-33-69'
bb = dr.textbbox((0, 0), ph, font=f_ph)
pw = bb[2] - bb[0] + 64
dr.rounded_rectangle([62, 478, 62 + pw, 478 + 92], radius=12, fill=RED)
dr.text((62 + pw / 2, 478 + 45), ph, font=f_ph, fill=WHITE, anchor='mm')

# hazard bottom strip
hz = 10
for x in range(-40, OW + 40, 44):
    dr.polygon([(x, OH), (x + 22, OH), (x + 22 + hz, OH - hz), (x + hz, OH - hz)], fill=AMBER + (235,))
dr.rectangle([0, OH - hz, OW, OH - hz + 1], fill=BG + (255,))

og = og.convert('RGB')
og.save(os.path.join(IMG, 'og.jpg'), quality=88, optimize=True, progressive=True)
print('og', os.path.getsize(os.path.join(IMG, 'og.jpg')))
og.save(os.path.join(ROOT, 'tools', '_og_preview.jpg'), quality=85)
print('SITE_ASSETS_DONE')
