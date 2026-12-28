# -*- coding: utf-8 -*-
"""overlay_grid.py - draw a metric grid on the diagnostic renders (reads grid.json)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

D = r'D:\Projects\evacuator-24\model\tripo\diag'
meta = json.load(open(os.path.join(D, 'grid.json')))
try:
    F = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 15)
except Exception:
    F = ImageFont.load_default()


def grid(name, hfn, vfn, hrange, vrange, step=0.5):
    m = meta[name]
    im = Image.open(os.path.join(D, name + '.png')).convert('RGB')
    dr = ImageDraw.Draw(im, 'RGBA')
    W, H = im.size
    h = hrange[0]
    while h <= hrange[1] + 1e-6:
        px = hfn(h, m)
        if 0 <= px < W:
            dr.line([(px, 0), (px, H)], fill=(255, 210, 0, 150), width=1)
            dr.text((px + 3, 4), ('%+.1f' % h), fill=(255, 235, 80, 255), font=F)
            dr.text((px + 3, H - 20), ('%+.1f' % h), fill=(255, 235, 80, 255), font=F)
        h = round(h + step, 3)
    v = vrange[0]
    while v <= vrange[1] + 1e-6:
        py = vfn(v, m)
        if 0 <= py < H:
            dr.line([(0, py), (W, py)], fill=(0, 220, 255, 150), width=1)
            dr.text((4, py + 2), ('%+.1f' % v), fill=(120, 240, 255, 255), font=F)
            dr.text((W - 48, py + 2), ('%+.1f' % v), fill=(120, 240, 255, 255), font=F)
        v = round(v + step, 3)
    im.save(os.path.join(D, name + '_grid.jpg'), quality=88)
    print('grid', name)


# right (from +X): X = W/2 + y*ppm ; Y = H/2 - (z - 0.9)*ppm
grid('right', lambda v, m: m['w'] / 2 + (v - m['cy']) * m['ppm'], lambda v, m: m['h'] / 2 - (v - m['cz']) * m['ppm'], (-3.5, 3.5), (-0.5, 2.5))
# left (from -X): X = W/2 - (y-cy)*ppm
grid('left', lambda v, m: m['w'] / 2 - (v - m['cy']) * m['ppm'], lambda v, m: m['h'] / 2 - (v - m['cz']) * m['ppm'], (-3.5, 3.5), (-0.5, 2.5))
# front: X = W/2 + (x-cx)*ppm
grid('front', lambda v, m: m['w'] / 2 + (v - m['cx']) * m['ppm'], lambda v, m: m['h'] / 2 - (v - m['cz']) * m['ppm'], (-1.6, 1.6), (0.0, 2.4), 0.25)
# rear: X = W/2 - (x-cx)*ppm
grid('rear', lambda v, m: m['w'] / 2 - (v - m['cx']) * m['ppm'], lambda v, m: m['h'] / 2 - (v - m['cz']) * m['ppm'], (-1.6, 1.6), (0.0, 2.4), 0.25)
# top: X = W/2 + (x-cx)*ppm ; Y = H/2 - (y-cy)*ppm
grid('top', lambda v, m: m['w'] / 2 + (v - m['cx']) * m['ppm'], lambda v, m: m['h'] / 2 - (v - m['cy']) * m['ppm'], (-3.5, 3.5), (-3.5, 3.5))
