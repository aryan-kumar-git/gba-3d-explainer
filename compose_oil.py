#!/usr/bin/env python3
"""2D layer for the Oil Change explainer (time-driven, so stills / animatic / final share one code path).
  compose_oil.py stills [plates_dir]          -> frames/composite/Oxx.png at each scene's hero moment
  compose_oil.py animatic [plates_dir] [fps]  -> render/OilChange_animatic.mp4 (style stills + slow push + captions + voice)
  compose_oil.py video [t0 t1]                -> render/video_only.mp4 from rendered sequences frames/anim/Oxx/####.png
House style: Anton cards, Montserrat ExtraBold word-pop captions (active word orange), everything centred on x=540."""
import json, os, sys, math, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get('GBA_FONTS', os.path.join(HERE, 'assets', 'fonts'))
TMP = os.environ.get('GBA_TMP', os.path.join(HERE, 'tmp'))
W, H, FPS, DUR = 1080, 1920, 30, 74.81
ORANGE, WHITE, GREEN, RED, DARK = (255, 138, 61), (255, 255, 255), (0, 223, 162), (255, 0, 96), (14, 15, 17)
HANDLE = '@gear.badal.aryan'
_FC = {}
def F(name, size):
    k = (name, size)
    if k not in _FC: _FC[k] = ImageFont.truetype(os.path.join(FONTS, name), size)
    return _FC[k]

sys.path.insert(0, os.path.join(HERE, 'blender'))
TIMES = {'O01': (0.00, 5.45, 4.7), 'O02': (5.45, 11.00, 9.0), 'O03': (11.00, 13.45, 13.1), 'O04': (13.45, 19.50, 16.5),
         'O05': (19.50, 22.80, 22.0), 'O06': (22.80, 31.10, 27.0), 'O07': (31.10, 32.15, 31.4), 'O08': (32.15, 35.20, 34.5),
         'O09': (35.20, 40.55, 39.5), 'O10': (40.55, 45.35, 44.0), 'O11': (45.35, 50.05, 47.8), 'O12': (50.05, 55.95, 53.0),
         'O13': (55.95, 57.85, 57.2), 'O14': (57.85, 62.55, 60.0), 'O15': (62.55, 65.05, 64.0), 'O16': (65.05, 68.45, 67.0),
         'O17': (68.45, 74.81, 71.0)}
PLATE = {'O11': 'O01'}            # scenes that reuse another scene's 3D plate
CARDS = {
    'O01': [(0.0, '5,000 YA 10,000?'), (4.59, 'SAHI KAUN?')],
    'O02': [(5.45, 'KAB BADLEIN ENGINE OIL?')],
    'O03': [(11.0, 'OIL KAALA = BADLO?')],
    'O04': [(13.45, 'OIL KA KAAM: GANDAGI PAKADNA'), (17.66, 'DIESEL: KUCH DIN MEIN KAALA')],
    'O05': [(19.5, 'RANG DEKH KE NAHI'), (20.73, 'KM + TIME DEKH KE')],
    'O06': [(22.8, 'SAHI ANSWER: SERVICE BOOKLET'), (25.3, '10,000 KM YA 1 SAAL'), (28.88, 'KUCH TATA MODELS: 15,000 TAK')],
    'O08': [(32.15, 'SEVERE CONDITIONS')],
    'O09': [(35.2, 'SEVERE CONDITIONS ='), (38.65, 'NORMAL CITY DRIVING!')],
    'O10': [(40.55, 'INTERVAL AADHA'), (42.96, '5,000 – 7,500 KM')],
    'O11': [(45.35, 'PAPA KA 5,000 WALA RULE'), (48.61, 'BUT WAJAH GALAT THI')],
    'O12': [(50.05, 'GAADI KAM CHALTI HAI?'), (51.48, 'PHIR BHI SAAL MEIN 1 BAAR')],
    'O13': [(55.95, 'OIL + FILTER: HAMESHA SAATH')],
    'O17': [(68.45, 'AAP KITNE KM PE BADALTE HO?'), (70.48, 'COMMENT KARO')],
}
RULES = [('HIGHWAY ZYADA', 'BOOKLET WALA NUMBER', 59.45), ('CITY TRAFFIC ZYADA', 'USKA AADHA', 62.63), ('HAR MAHINE', 'DIPSTICK CHECK', 65.12)]
LABEL_TIMES = {'O09': {'TRAFFIC JAM': 35.28, 'CHHOTE TRIPS': 36.45, 'DHOOL': 37.37, 'GARMI': 38.0},
               'O10': {'BOOKLET': 40.7, 'CITY': 41.6}, 'O16': {'MAX': 66.63, 'MIN': 66.63}, 'O05': {},
               'O04': {'GANDAGI': 14.4}}

# ------------------------------------------------------------------ helpers
def ease_out_back(x, s=1.7):
    x = max(0.0, min(1.0, x)) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def paste_scaled(img, el, cx, cy, sc, alpha=1.0):
    if sc <= 0.01 or alpha <= 0.01: return
    e = el if abs(sc - 1) < 1e-3 else el.resize((max(1, int(el.width * sc)), max(1, int(el.height * sc))), Image.LANCZOS)
    if alpha < 1:
        a = e.split()[3].point(lambda v: int(v * alpha)); e = e.copy(); e.putalpha(a)
    img.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))

def pop(img, el, cx, cy, t, t0, dur=0.28):
    if t < t0: return
    u = (t - t0) / dur
    paste_scaled(img, el, cx, cy, ease_out_back(u), min(1.0, u * 2.5))

def pill(text, font, fg=WHITE, bg=(12, 13, 15, 205), outline=(255, 255, 255, 50), padx=40, pady=22, r=None, width=2):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8)))
    tw = d.textlength(text, font=font); bb = font.getbbox('HXg')
    th = bb[3] - bb[1]
    w, h = int(tw + 2 * padx), int(th + 2 * pady)
    el = Image.new('RGBA', (w + 8, h + 8), (0, 0, 0, 0)); ed = ImageDraw.Draw(el)
    ed.rounded_rectangle((4, 4, w + 4, h + 4), r if r is not None else h // 2 - 4, fill=bg, outline=outline, width=width)
    ed.text((w / 2 + 4, h / 2 + 4), text, font=font, fill=fg, anchor='mm')
    return el

def tick(d, cx, cy, s, col, w=12):
    d.line([(cx - s, cy), (cx - s * 0.3, cy + s * 0.75), (cx + s * 1.1, cy - s * 0.9)], fill=col, width=w, joint='curve')
def cross(d, cx, cy, s, col, w=14):
    d.line([(cx - s, cy - s), (cx + s, cy + s)], fill=col, width=w); d.line([(cx - s, cy + s), (cx + s, cy - s)], fill=col, width=w)

def scene_at(t):
    for sid, (s, e, h) in TIMES.items():
        if s <= t < e: return sid
    return 'O17'

# ------------------------------------------------------------------ plates
_PL = {}
STILL_PLATES = ('O02', 'O07', 'O11', 'O17')   # no animated sequence: style plate (O11: O01's last frame) with a slow push
def _push(base, u, z0=0.0, z1=0.06):
    z = 1 + z0 + (z1 - z0) * u; bw, bh = int(W * z), int(H * z)
    return base.resize((bw, bh), Image.BILINEAR).crop(((bw - W) // 2, (bh - H) // 2, (bw - W) // 2 + W, (bh - H) // 2 + H))
def plate(sid, t, plates):
    s, e, h = TIMES[sid]; pid = PLATE.get(sid, sid); u = (t - s) / max(0.01, e - s)
    if plates is None:                                   # final video
        seq = os.path.join(HERE, 'frames', 'anim', pid)
        if sid not in STILL_PLATES:
            n = round((e - s) * FPS)
            p = os.path.join(seq, f'{min(max(1 + int((t - s) * FPS), 1), n):04d}.png')
            return Image.open(p).convert('RGBA')
        if sid == 'O11':
            key = 'O11'
            if key not in _PL:
                n = round((TIMES['O01'][1] - TIMES['O01'][0]) * FPS)
                _PL[key] = Image.open(os.path.join(seq, f'{n:04d}.png')).convert('RGBA')
            return _push(_PL[key], u, 0.0, 0.05)
        key = 'O06dark' if sid == 'O07' else pid
        if key not in _PL:
            if sid == 'O07':   # last O06 frame, darkened
                n = round((TIMES['O06'][1] - TIMES['O06'][0]) * FPS)
                b = Image.open(os.path.join(HERE, 'frames', 'anim', 'O06', f'{n:04d}.png')).convert('RGBA')
                b.alpha_composite(Image.new('RGBA', b.size, (0, 0, 0, 150))); _PL[key] = b
            else:
                _PL[key] = Image.open(os.path.join(HERE, 'frames', 'style', f'{pid}.png')).convert('RGBA')
        return _push(_PL[key], u)
    if pid not in _PL: _PL[pid] = Image.open(os.path.join(plates, f'{pid}.png')).convert('RGBA')
    return _push(_PL[pid], u)

# ------------------------------------------------------------------ elements
def top_card(img, sid, t):
    items = [c for c in CARDS.get(sid, []) if c[0] <= t]
    if not items: return
    t0, text = items[-1]
    f = F('Anton-Regular.ttf', 78)
    d = ImageDraw.Draw(img)
    while d.textlength(text, font=f) + 100 > W - 90: f = F('Anton-Regular.ttf', f.size - 4)
    el = pill(text, f, padx=46, pady=26, r=30)
    pop(img, el, W / 2, 290, t, t0)

def captions(img, t, chunks, y):
    cur = None
    for c in chunks:
        if c['s'] <= t < c['e']: cur = c
    if not cur: return
    d = ImageDraw.Draw(img); f = F('Montserrat-ExtraBold.ttf', 80)
    words = [w['w'] for w in cur['words']]
    def widths(f): return [d.textlength(w + ' ', font=f) for w in words], d.textlength(' ', font=f)
    ws, sp = widths(f); total = sum(ws) - sp
    while total > W - 120:
        f = F('Montserrat-ExtraBold.ttf', f.size - 4); ws, sp = widths(f); total = sum(ws) - sp
    x = (W - total) / 2
    for w, wd, wi in zip(words, ws, cur['words']):
        active = wi['s'] <= t < wi['e'] + 0.05
        d.text((x, y), w, font=f, fill=ORANGE if active else WHITE, stroke_width=8, stroke_fill=(0, 0, 0), anchor='ls')
        x += wd

_IMG = {}
def load(p):
    if p not in _IMG: _IMG[p] = Image.open(os.path.join(HERE, p)).convert('RGBA')
    return _IMG[p]

def papa_panel(img, t, t0, pose, sid):
    src = load(f'avatar/papa_{pose}.png').crop((100, 250, 900, 1150)).resize((440, 495), Image.LANCZOS)
    pw, ph = 460, 515
    el = Image.new('RGBA', (pw + 20, ph + 20), (0, 0, 0, 0)); ed = ImageDraw.Draw(el)
    ed.rounded_rectangle((10, 10, pw + 10, ph + 10), 36, fill=(232, 234, 238, 255))
    mask = Image.new('L', el.size, 0); ImageDraw.Draw(mask).rounded_rectangle((10, 10, pw + 10, ph + 10), 36, fill=255)
    lay = Image.new('RGBA', el.size, (0, 0, 0, 0)); lay.alpha_composite(src, (20, 30))
    el.alpha_composite(Image.composite(lay, Image.new('RGBA', el.size, (0, 0, 0, 0)), mask))
    ImageDraw.Draw(el).rounded_rectangle((10, 10, pw + 10, ph + 10), 36, outline=ORANGE + (255,), width=6)
    cx, cy = 290, 1040
    pop(img, el, cx, cy, t, t0, 0.35)
    if t >= t0 + 0.15:
        pop(img, pill('PAPA', F('Anton-Regular.ttf', 54), bg=ORANGE + (255,), outline=None, padx=30, pady=12), cx - 130, cy - ph / 2 - 6, t, t0 + 0.15)
    if sid == 'O11':
        badge = pill('CITY MEIN SAHI', F('Anton-Regular.ttf', 52), fg=(10, 30, 24), bg=GREEN + (255,), outline=None, padx=74, pady=14)
        bd = ImageDraw.Draw(badge); tick(bd, 48, badge.height / 2 - 4, 16, (10, 30, 24), 9)
        pop(img, badge, cx + 40, cy + ph / 2 + 4, t, 47.36)

import glob, random
_CA = sorted(glob.glob(os.path.join(HERE, 'avatar', 'export', '**', '*.png'), recursive=True))
random.seed(21); _BLINKS = []; _tb = 1.2
while _tb < DUR: _BLINKS.append(_tb); _tb += random.uniform(2.6, 4.8)
def avatar_img(t, sid):
    """Lip-synced Character Animator export if present (any size/fps), else preview visemes."""
    if _CA:
        fps = max(1, round(len(_CA) / DUR))
        ca = Image.open(_CA[min(len(_CA) - 1, int(t * fps))]).convert('RGBA')
        if ca.size == (1000, 1400):   # CA renders the puppet 96 px high: realign to the puppet layout, add blinks
            bb = ca.getbbox(); dy = 1400 - bb[3] if bb else 0
            out = Image.new('RGBA', ca.size, (0, 0, 0, 0)); out.alpha_composite(ca, (0, dy))
            if any(b <= t < b + 0.12 for b in _BLINKS):
                out.alpha_composite(load('avatar/prev_Blink.png').crop((372, 532, 628, 584)), (372, 532))
            return out
        base = load('avatar/prev_Neutral.png').copy()          # 1920x1080 scene export: hair is cropped, repair from the base
        ca = ca.crop((460, 0, 1460, 1080)); base.alpha_composite(ca, (0, 254)); return base
    vis = 'Smile' if sid == 'O17' and t > 71.4 else ('Ah' if int(t * 7) % 3 == 0 else 'Neutral')
    a = load(f'avatar/prev_{vis}.png')
    if any(b <= t < b + 0.12 for b in _BLINKS): a = load('avatar/prev_Blink.png')
    return a

def avatar(img, t, sid):
    a = avatar_img(t, sid); s = 0.6
    a2 = a.resize((int(a.width * s), int(a.height * s)), Image.LANCZOS)
    x = (W - a2.width) // 2; y = H - a2.height + 60
    st = TIMES[sid][0]; y += int(300 * (1 - smooth((t - st) / 0.35)))      # rises in
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 110), (x + 18, y + 24), a2.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(sh); img.alpha_composite(a2, (x, y))

def label(img, text, xy, t, t0, above=True, col=WHITE):
    if t < t0: return
    u = smooth((t - t0) / 0.25)
    x, y = xy; f = F('BarlowCondensed-Bold.ttf', 50)
    ly = y - 110 if above else y + 110
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.line((x, y, x, y + (ly - y) * u), fill=(255, 255, 255, 210), width=3)
    ld.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(255, 255, 255, 240))
    img.alpha_composite(lay)
    pop(img, pill(text, f, fg=col, padx=24, pady=10, r=16), x, ly, t, t0 + 0.12)

_LJ = {}
def label_pos(sid, t, plates):
    pid = PLATE.get(sid, sid)
    if plates is None:
        p = os.path.join(HERE, 'frames', 'anim', pid, 'labels.json')
        if os.path.exists(p):
            if p not in _LJ: _LJ[p] = json.load(open(p))
            seq = _LJ[p]; return seq[min(len(seq) - 1, max(0, int((t - TIMES[sid][0]) * FPS)))]
    p = os.path.join(plates or os.path.join(HERE, 'frames', 'style'), f'{pid}_labels.json')
    return json.load(open(p)) if os.path.exists(p) else {}

def labels(img, sid, t, plates):
    if sid not in LABEL_TIMES: return
    pos = label_pos(sid, t, plates)
    for k, t0 in LABEL_TIMES[sid].items():
        if k not in pos: continue
        x, y = pos[k]
        if sid == 'O09': label(img, k, (x, y - 40), t, t0, above=False)
        elif sid == 'O16': label(img, k, (x + 30, y), t, t0, above=True)
        elif sid == 'O04': label(img, k, (x - 140, y + 60), t, t0, above=False)
        else: label(img, k, (x, y), t, t0)

def myth_stamp(img, t, t0):
    if t < t0: return
    el = Image.new('RGBA', (620, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(el)
    d.rounded_rectangle((10, 10, 610, 250), 26, outline=RED + (255,), width=16)
    d.text((310, 130), 'MYTH', font=F('Anton-Regular.ttf', 170), fill=RED + (255,), anchor='mm')
    el = el.rotate(-12, expand=True, resample=Image.BICUBIC)
    u = (t - t0) / 0.22; sc = 1.6 - 0.6 * smooth(u)
    paste_scaled(img, el, W / 2, 980, sc, min(1, u * 3))

def but_card(img, t, t0):
    img.alpha_composite(Image.new('RGBA', img.size, (0, 0, 0, 170)))
    f = F('Anton-Regular.ttf', 300)
    el = Image.new('RGBA', (900, 420), (0, 0, 0, 0)); ImageDraw.Draw(el).text((450, 210), 'BUT……', font=f, fill=ORANGE + (255,), anchor='mm')
    u = (t - t0) / 0.3
    paste_scaled(img, el, W / 2, H / 2 - 80, 1.25 - 0.25 * smooth(u), min(1, u * 3))

def o05_marks(img, t, plates):
    pos = label_pos('O05', t, plates)
    if not pos: return
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if t >= 19.67 and 'RANG' in pos:
        x, y = pos['RANG']; u = smooth((t - 19.67) / 0.2); cross(d, x, y - 120, 110 * u, RED + (255,), 22)
    img.alpha_composite(lay)
    if t >= 20.9 and 'KM' in pos:
        x, y = pos['KM']; b = pill('KM', F('Anton-Regular.ttf', 56), fg=(10, 30, 24), bg=GREEN + (255,), outline=None, padx=70, pady=10)
        tick(ImageDraw.Draw(b), 44, b.height / 2 - 4, 15, (10, 30, 24), 9); pop(img, b, x, y + 170, t, 20.9)
    if t >= 21.5 and 'TIME' in pos:
        x, y = pos['TIME']; b = pill('TIME', F('Anton-Regular.ttf', 56), fg=(10, 30, 24), bg=GREEN + (255,), outline=None, padx=70, pady=10)
        tick(ImageDraw.Draw(b), 44, b.height / 2 - 4, 15, (10, 30, 24), 9); pop(img, b, x, y - 260, t, 21.5)

def rules(img, t):
    f1, f2 = F('BarlowCondensed-Bold.ttf', 50), F('Anton-Regular.ttf', 64)
    y0 = 230
    pop(img, pill('SIMPLE RULE', F('Anton-Regular.ttf', 70), bg=ORANGE + (255,), outline=None, padx=44, pady=16, r=26), W / 2, y0 + 50, t, 57.95)
    for i, (a, b, t0) in enumerate(RULES):
        if t < t0: continue
        active = (i == max(k for k, r in enumerate(RULES) if r[2] <= t))
        el = Image.new('RGBA', (920, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(el)
        d.rounded_rectangle((4, 4, 916, 146), 30, fill=(14, 15, 17, 225 if active else 175),
                            outline=(ORANGE + (255,)) if active else (255, 255, 255, 60), width=5 if active else 2)
        d.text((44, 48), a, font=f1, fill=(200, 203, 208) if active else (150, 152, 156), anchor='lm')
        d.text((44, 104), '→  ' + b, font=f2, fill=WHITE if active else (170, 172, 176), anchor='lm')
        pop(img, el, W / 2, y0 + 190 + i * 170, t, t0)

def end_card(img, t, t0):
    if t < t0: return
    u = smooth((t - t0) / 0.3)
    img.alpha_composite(Image.new('RGBA', img.size, (0, 0, 0, int(150 * u))))
    el = Image.new('RGBA', (960, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(el)
    d.rounded_rectangle((6, 6, 954, 554), 44, fill=(14, 15, 17, 235), outline=ORANGE + (255,), width=6)
    for k, (txt, tt) in enumerate((('DRIVE SAFE', 71.49), ('SEAT BELT PAHNIYE', 72.42), ('JAI HIND', 73.45))):
        if t >= tt: d.text((480, 110 + k * 120), txt, font=F('Anton-Regular.ttf', 96), fill=WHITE if k < 2 else ORANGE, anchor='mm')
    d.text((480, 480), HANDLE, font=F('Montserrat-ExtraBold.ttf', 46), fill=(200, 203, 208), anchor='mm')
    pop(img, el, W / 2, 620, t, t0, 0.35)

def comment_arrow(img, t, t0):
    if t < t0 or t >= 71.49: return
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bob = 18 * math.sin((t - t0) * 7)
    x, y = W - 120, 1330 + bob
    d.line((x, y - 60, x, y + 40), fill=ORANGE + (255,), width=16)
    d.polygon([(x - 44, y + 20), (x + 44, y + 20), (x, y + 80)], fill=ORANGE + (255,))
    img.alpha_composite(lay)

# ------------------------------------------------------------------ frame
def frame(t, chunks, plates=None):
    sid = scene_at(t); s, e, h = TIMES[sid]
    img = plate(sid, t, plates).copy()
    cap_y = 1440
    if sid in ('O01', 'O11'):
        vs = Image.new('RGBA', (200, 170), (0, 0, 0, 0))
        ImageDraw.Draw(vs).text((100, 85), 'VS', font=F('Anton-Regular.ttf', 130), fill=ORANGE + (255,), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0))
        pop(img, vs, W / 2, 470, t, s + 0.4)
        papa_panel(img, t, s + 0.15, 'point' if sid == 'O01' else 'proud', sid)
        if sid == 'O11' and t >= 48.61:
            b = pill("'KAALA = BADLO'", F('Anton-Regular.ttf', 54), fg=WHITE, bg=RED + (235,), outline=None, padx=40, pady=12)
            pop(img, b, W / 2 + 190, 860, t, 48.61)   # clear space right of the Papa card, off the VS numbers
            lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); cross(ImageDraw.Draw(lay), W / 2 + 190 + b.width / 2 + 40, 860, 28, RED + (255,), 12)
            if t >= 48.8: img.alpha_composite(lay)
    if sid == 'O03': myth_stamp(img, t, 12.96)
    if sid == 'O05': o05_marks(img, t, plates)
    if sid == 'O06' and t >= 27.93:
        pop(img, pill('jo pehle ho jaaye', F('Montserrat-ExtraBold.ttf', 50), padx=34, pady=14), W / 2, 420, t, 27.93)
    if sid == 'O07': but_card(img, t, 31.2)
    labels(img, sid, t, plates)
    if sid in ('O14', 'O15', 'O16'): rules(img, t)
    else: top_card(img, sid, t)
    if sid in ('O02', 'O17'):
        avatar(img, t, sid); cap_y = 1200
        if sid == 'O17':
            comment_arrow(img, t, 70.48); end_card(img, t, 71.49)
    if sid != 'O07': captions(img, t, chunks, cap_y)
    return img

def chunks():
    return json.load(open(os.path.join(HERE, 'script', 'captions_chunks.json')))

def stills(plates):
    ch = chunks(); out = os.path.join(HERE, 'frames', 'composite'); os.makedirs(out, exist_ok=True)
    for sid, (s, e, h) in TIMES.items():
        frame(h, ch, plates).convert('RGB').save(os.path.join(out, f'{sid}.png')); print('composite', sid, flush=True)

def animatic(plates, fps=15):
    ch = chunks(); tmp = os.path.join(TMP, 'animatic')
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    n = int(DUR * fps)
    for i in range(n):
        frame(i / fps, ch, plates).convert('RGB').save(os.path.join(tmp, f'{i:05d}.jpg'), quality=88)
        if i % 150 == 0: print('frame', i, '/', n, flush=True)
    audio = os.path.join(HERE, 'audio', 'vo_v3_75s_clean.wav')
    out = os.path.join(tmp, 'animatic.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', os.path.join(tmp, '%05d.jpg'), '-i', audio,
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    print('wrote', out)

def video(t0=0.0, t1=DUR, out=None):
    ch = chunks(); tmp = os.path.join(TMP, 'video'); os.makedirs(tmp, exist_ok=True)
    f0, f1 = int(round(t0 * FPS)), int(round(t1 * FPS))
    for i in range(f0, f1):
        p = os.path.join(tmp, f'{i:05d}.jpg')
        if os.path.exists(p): continue
        frame(i / FPS, ch, None).convert('RGB').save(p, quality=95)
        if i % 150 == 0: print('frame', i, '/', f1, flush=True)
    out = out or os.path.join(tmp, 'video_only.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-start_number', str(f0), '-i', os.path.join(tmp, '%05d.jpg'),
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', str(FPS), out], check=True)
    print('wrote', out)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills': stills(sys.argv[2] if len(sys.argv) > 2 else None)
    elif mode == 'animatic': animatic(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 15)
    elif mode == 'video': video(*(float(x) for x in sys.argv[2:4])) if len(sys.argv) > 3 else video()
    elif mode == 'one':   # compose_oil.py one <plates> <t> <out.png>
        frame(float(sys.argv[3]), chunks(), sys.argv[2]).convert('RGB').save(sys.argv[4])
