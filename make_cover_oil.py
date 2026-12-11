#!/usr/bin/env python3
"""Cover / thumbnail for the Oil Change explainer (IG Reel cover + YT Shorts thumbnail).
  make_cover_oil.py <outdir> [plate.png]  -> cover_1080x1920.jpg + grid_preview_3x4.jpg
All key text and faces sit inside the centred 3:4 grid crop (y 240-1680)."""
import os, sys
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from compose_oil import F, W, H, ORANGE, WHITE, GREEN, pill, load

def cover(plate):
    bg = Image.open(plate).convert('RGB').resize((W, H))
    z = 1.08; cw, ch = W / z, H / z; x0, y0 = (W - cw) / 2, (H - ch) / 2 + 60
    img = bg.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS).convert('RGBA')
    band = img.crop((0, 0, W, 820)).filter(ImageFilter.GaussianBlur(28)); img.paste(band, (0, 0))
    grad = Image.new('L', (1, H))
    for y in range(H): grad.putpixel((0, y), int(235 * min(1, max(0, (860 - y) / 200))))
    img.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 0)] * 3 + [grad.resize((W, H))]))
    d = ImageDraw.Draw(img)
    d.text((W / 2, 400), 'ENGINE OIL KAB BADLEIN?', font=F('Anton-Regular.ttf', 92), fill=WHITE, anchor='ms', stroke_width=5, stroke_fill=(0, 0, 0))
    f = F('Anton-Regular.ttf', 230); fs = F('Anton-Regular.ttf', 120)
    parts = [('5,000', f, WHITE), (' ya ', fs, ORANGE), ('10,000', f, WHITE)]
    tot = sum(d.textlength(t, font=ff) for t, ff, _ in parts)
    while tot > W - 70:
        f = F('Anton-Regular.ttf', f.size - 6); fs = F('Anton-Regular.ttf', int(f.size * 0.52))
        parts = [('5,000', f, WHITE), (' ya ', fs, ORANGE), ('10,000', f, WHITE)]; tot = sum(d.textlength(t, font=ff) for t, ff, _ in parts)
    x = (W - tot) / 2
    for t, ff, c in parts:
        d.text((x, 640), t, font=ff, fill=c, anchor='ls', stroke_width=7, stroke_fill=(0, 0, 0)); x += d.textlength(t, font=ff)
    el = pill('KM?  SAHI KAUN?', F('Anton-Regular.ttf', 74), fg=(0, 0, 0), bg=ORANGE + (255,), outline=None, padx=46, pady=14, r=26)
    img.alpha_composite(el, (int(W / 2 - el.width / 2), 680))
    # Papa card, left (face inside 3:4 crop)
    src = load('avatar/papa_point.png').crop((100, 250, 900, 1150)).resize((470, 529), Image.LANCZOS)
    card = Image.new('RGBA', (500, 560), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((8, 8, 492, 552), 38, fill=(232, 234, 238, 255))
    mask = Image.new('L', card.size, 0); ImageDraw.Draw(mask).rounded_rectangle((8, 8, 492, 552), 38, fill=255)
    lay = Image.new('RGBA', card.size, (0, 0, 0, 0)); lay.alpha_composite(src, (15, 25))
    card = Image.composite(lay, card, mask); ImageDraw.Draw(card).rounded_rectangle((8, 8, 492, 552), 38, outline=ORANGE + (255,), width=7)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 140), (54, 1000), card.split()[3]); img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    img.alpha_composite(card, (40, 980))
    img.alpha_composite(pill('PAPA', F('Anton-Regular.ttf', 60), fg=(0, 0, 0), bg=ORANGE + (255,), outline=None, padx=32, pady=10), (70, 940))
    vs = Image.new('RGBA', (240, 200), (0, 0, 0, 0))
    ImageDraw.Draw(vs).text((120, 100), 'VS', font=F('Anton-Regular.ttf', 150), fill=ORANGE + (255,), anchor='mm', stroke_width=7, stroke_fill=(0, 0, 0))
    img.alpha_composite(vs, (470, 1080))
    img.alpha_composite(pill('SERVICE BOOKLET', F('Anton-Regular.ttf', 52), fg=(0, 0, 0), bg=WHITE + (255,), outline=None, padx=28, pady=10), (640, 1560))
    return img.convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    plate = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'frames', 'style', 'O01.png')
    im = cover(plate)
    im.save(os.path.join(out, 'cover_1080x1920.jpg'), quality=95)
    im.crop((0, 240, 1080, 1680)).save(os.path.join(out, 'grid_preview_3x4.jpg'), quality=90)
    print('wrote cover')
