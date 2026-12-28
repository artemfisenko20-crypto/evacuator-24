# -*- coding: utf-8 -*-
"""ad_sheet.py - contact sheet of ad/check frames."""
import os, sys, glob
from PIL import Image, ImageDraw, ImageFont

AD = r'D:\Projects\evacuator-24\ad'
pat = 't*.jpg' if len(sys.argv) <= 1 else sys.argv[1]
if pat.startswith('t'):
    files = sorted(glob.glob(os.path.join(AD, 'check', pat)))
else:
    files = sorted(glob.glob(os.path.join(AD, 'check', pat)))
if len(sys.argv) > 2:
    files = [os.path.join(AD, 'check', 't%s.jpg' % t) for t in sys.argv[2:]]
cols = 6 if len(files) <= 18 else 7
tw, th = 270, 480
rows = (len(files) + cols - 1) // cols
sheet = Image.new('RGB', (cols * tw, rows * (th + 24)), (20, 20, 24))
dr = ImageDraw.Draw(sheet)
try:
    f = ImageFont.truetype(r'C:\Windows\Fonts\arialbd.ttf', 16)
except Exception:
    f = ImageFont.load_default()
for i, p in enumerate(files):
    im = Image.open(p).convert('RGB').resize((tw, th), Image.LANCZOS)
    x, y = (i % cols) * tw, (i // cols) * (th + 24)
    sheet.paste(im, (x, y + 24))
    dr.text((x + 6, y + 3), os.path.basename(p).replace('.jpg', '').replace('t', 't=') + 's', font=f, fill=(255, 220, 120))
out = os.path.join(AD, 'check', 'sheet_test.jpg' if pat.startswith('test') else 'sheet.jpg')
sheet.save(out, quality=88)
print('SHEET', out, sheet.size)
