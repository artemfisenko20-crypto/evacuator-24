# -*- coding: utf-8 -*-
"""crops.py - clean crops from the client's photos (NO old phone 495-911, no selfie)."""
import os
from PIL import Image, ImageEnhance

SRC = r'D:\Projects\evacuator-24\assets-src'
OUT = r'D:\Projects\evacuator-24\site\assets\img'
os.makedirs(OUT, exist_ok=True)


def crop(name, src, box, width, enhance=1.0):
    im = Image.open(os.path.join(SRC, src)).convert('RGB')
    c = im.crop(box)
    h = round(c.height * width / c.width)
    c = c.resize((width, h), Image.LANCZOS)
    if enhance != 1.0:
        c = ImageEnhance.Contrast(c).enhance(enhance)
    c.save(os.path.join(OUT, name), quality=86, optimize=True, progressive=True)
    print(name, c.size)


# 1.jpg 1536x1024 night shot: rear half with blue shield & platform (old phone is on the cab/door to the left)
crop('work-night.jpg', '1.jpg', (985, 540, 1445, 950), 1080, 1.04)
# 2.jpg 1200x1500 day shot: BMW on the platform + blue shield, right of the door lettering
crop('work-loaded.jpg', '2.jpg', (690, 520, 1165, 985), 1080, 1.02)
# 2.jpg: low crop of the platform tail, rear wheels and ramp (below the door lettering)
crop('work-platform.jpg', '2.jpg', (690, 770, 1165, 1010), 1080, 1.02)
