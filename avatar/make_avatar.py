#!/usr/bin/env python3
"""Flat 2D cartoon avatar of the presenter, as an SVG whose group ids follow Adobe Character Animator naming
(spaces encoded as _x20_, '+' as _x2B_, which Illustrator decodes on import).
Usage: make_avatar.py out.svg [--show VISEME] [--blink] [--preview]  (--preview hides non-shown visemes/blinks)"""
import sys, math, random

SKIN, SKIN_SH, SKIN_HI = '#e6b4a0', '#cc9884', '#f0c4b2'
HAIR, HAIR_HI = '#141210', '#34302c'
LIP, MOUTH_IN, TEETH, TONGUE = '#6a3a2a', '#2a0f0f', '#f4f1ec', '#c25b5b'
POLO, POLO_SH, POLO_HI = '#131416', '#0a0a0b', '#24262a'
EYE_W, IRIS = '#f7f4ef', '#2a1a12'

def nid(s):
    return s.replace(' ', '_x20_').replace('+', '_x2B_')

def g(name, *children, extra=''):
    return f'<g id="{nid(name)}"{extra}>' + ''.join(children) + '</g>'

def path(d, fill, extra=''):
    return f'<path d="{d}" fill="{fill}"{extra}/>'

def ell(cx, cy, rx, ry, fill, extra=''):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}"{extra}/>'

def circ(cx, cy, r, fill):
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}"/>'

# ------------------------------------------------------------------ mouths (centred at 500,708)
MX, MY = 500, 708
def m_closed(w=70, curve=6, thick=7):
    return path(f'M{MX-w/2},{MY} Q{MX},{MY+curve} {MX+w/2},{MY}', 'none', f' stroke="{LIP}" stroke-width="{thick}" stroke-linecap="round"')
def m_open(w, h, teeth_top=True, teeth_bot=False, tongue=False, round_=False):
    rx, ry = w / 2, h / 2; out = []
    shape = (f'M{MX-rx},{MY} C{MX-rx},{MY-ry*0.9} {MX+rx},{MY-ry*0.9} {MX+rx},{MY} C{MX+rx},{MY+ry*1.3} {MX-rx},{MY+ry*1.3} {MX-rx},{MY}Z'
             if not round_ else None)
    out.append(path(shape, MOUTH_IN, f' stroke="{LIP}" stroke-width="6"') if shape else ell(MX, MY + 4, rx, ry, MOUTH_IN, f' stroke="{LIP}" stroke-width="6"'))
    if tongue: out.append(ell(MX, MY + ry * 0.75, rx * 0.55, ry * 0.4, TONGUE))
    if teeth_top: out.append(f'<rect x="{MX-rx*0.7:.1f}" y="{MY-ry*0.62:.1f}" width="{rx*1.4:.1f}" height="{max(6, ry*0.36):.1f}" rx="4" fill="{TEETH}"/>')
    if teeth_bot: out.append(f'<rect x="{MX-rx*0.6:.1f}" y="{MY+ry*0.55:.1f}" width="{rx*1.2:.1f}" height="{max(5, ry*0.28):.1f}" rx="4" fill="{TEETH}"/>')
    return ''.join(out)
VISEMES = {
    'Neutral': m_closed(66, 8), 'M': m_closed(58, 0, 9),
    'Ah': m_open(78, 62, tongue=True), 'D': m_open(70, 34, teeth_bot=True), 'Ee': m_open(92, 26, teeth_bot=True),
    'F': m_open(70, 24) + path(f'M{MX-34},{MY+8} Q{MX},{MY+20} {MX+34},{MY+8}', 'none', f' stroke="{LIP}" stroke-width="8" stroke-linecap="round"'),
    'L': m_open(66, 40, tongue=True), 'Oh': m_open(52, 52, teeth_top=False, round_=True),
    'R': m_open(56, 30), 'S': m_open(86, 18, teeth_bot=True), 'Uh': m_open(66, 40),
    'W-Oo': m_open(34, 34, teeth_top=False, round_=True),
    'Smile': path(f'M{MX-50},{MY-6} Q{MX},{MY+40} {MX+50},{MY-6} Q{MX},{MY+16} {MX-50},{MY-6}Z', TEETH, f' stroke="{LIP}" stroke-width="6" stroke-linejoin="round"'),
    'Surprised': m_open(50, 64, teeth_top=False, round_=True),
}

def hair_curls(seed=7):
    """Tousled, swept-up wavy hair with a few strands falling on the forehead."""
    random.seed(seed); parts = []
    top = 'M298,520 C288,420 300,330 360,280 '
    tufts = [(392, 228), (430, 262), (452, 206), (492, 246), (520, 196), (556, 240), (590, 206), (618, 250), (652, 236), (676, 290)]
    x0, y0 = 360, 280
    for (x, y) in tufts:
        top += f'Q{(x0 + x) / 2 + 6:.0f},{min(y0, y) - 26:.0f} {x},{y} '
        x0, y0 = x, y
    top += 'C708,330 712,420 702,520 C690,470 668,440 640,428 C600,400 560,420 530,402 C500,430 450,404 420,428 C380,420 336,450 298,520Z'
    parts.append(path(top, HAIR))
    for k in range(9):   # wave highlights
        cx, cy = random.uniform(380, 640), random.uniform(270, 380)
        parts.append(path(f'M{cx-26:.0f},{cy+8:.0f} q22,-30 52,-6', 'none', f' stroke="{HAIR_HI}" stroke-width="6" stroke-linecap="round"'))
    # fringe strands on the forehead
    parts.append(path('M440,410 C450,440 470,460 462,486 C480,462 478,430 470,408Z', HAIR))
    parts.append(path('M520,404 C528,436 548,452 544,474 C560,452 556,424 548,402Z', HAIR))
    return ''.join(parts)

def eye(side, show_blink):
    cx = 500 + (-1 if side == 'Right' else 1) * 78; cy = 560   # character's Left = viewer's right
    white = path(f'M{cx-38},{cy} Q{cx},{cy-30} {cx+38},{cy} Q{cx},{cy+24} {cx-38},{cy}Z', EYE_W)
    pupil = circ(cx, cy - 1, 15, IRIS) + circ(cx + 5, cy - 6, 4.5, '#ffffff')
    blink = path(f'M{cx-40},{cy-2} Q{cx},{cy+16} {cx+40},{cy-2} Q{cx},{cy-30} {cx-40},{cy-2}Z', SKIN) + \
        path(f'M{cx-38},{cy+2} Q{cx},{cy+16} {cx+38},{cy+2}', 'none', f' stroke="{HAIR}" stroke-width="5" stroke-linecap="round"')
    hide = '' if show_blink else ' display="none"'
    return g(f'{side} Eye', g(f'{side} Pupil Range', white), g(f'{side} Pupil', pupil), g(f'{side} Blink', blink, extra=hide))

def brow(side):
    s = -1 if side == 'Right' else 1; cx = 500 + s * 80; cy = 508
    d = f'M{cx - s*50},{cy+4} Q{cx},{cy-10} {cx + s*50},{cy} L{cx + s*48},{cy+16} Q{cx},{cy+4} {cx - s*50},{cy+22}Z'
    return g(f'{side} Eyebrow', path(d, HAIR))

def build(show='Neutral', blink=False, preview=False):
    body = g('Body',
        # polo torso
        path('M150,1400 C150,1120 200,980 330,935 L420,905 L580,905 L670,935 C800,980 850,1120 850,1400Z', POLO),
        path('M640,960 C760,1000 800,1110 820,1400 L760,1400 C750,1180 720,1060 640,960Z', POLO_SH),
        # neck
        path('M430,780 L570,780 L575,915 Q500,950 425,915Z', SKIN_SH),
        # collar flaps + placket
        path('M420,905 L500,985 L455,1030 L370,935Z', POLO_HI), path('M580,905 L500,985 L545,1030 L630,935Z', POLO_HI),
        path('M488,985 L512,985 L512,1150 L488,1150Z', POLO_SH),
        circ(500, 1035, 7, '#3a3c40'), circ(500, 1100, 7, '#3a3c40'),
        # mic: silver stick + black foam windscreen, held in the right hand
        path('M556,1030 L600,1030 L640,1370 L590,1372Z', '#c9ccd0'), path('M575,1030 L600,1030 L640,1370 L615,1371Z', '#e6e8ea'),
        circ(560, 985, 62, '#0b0b0c'), circ(540, 965, 20, '#1b1b1d'), circ(584, 1000, 14, '#1b1b1d'),
        # hand around the stick
        path('M560,1180 C560,1150 640,1140 660,1170 L668,1260 C650,1290 575,1290 565,1262Z', SKIN),
        path('M566,1205 L650,1200 M568,1232 L654,1228', 'none', f' stroke="{SKIN_SH}" stroke-width="5" stroke-linecap="round"'),
    )
    mouths = ''.join(g(name, svg, extra=('' if (not preview or name == show) else ' display="none"')) for name, svg in VISEMES.items())
    head = g('+Head',
        g('Hair Back', path('M300,470 C300,560 318,600 330,610 L330,470Z', HAIR), path('M700,470 C700,560 682,600 670,610 L670,470Z', HAIR)),
        ell(300, 590, 34, 54, SKIN_SH), ell(700, 590, 34, 54, SKIN_SH),             # ears
        path('M300,470 C296,660 372,812 500,818 C628,812 704,660 700,470 C690,400 610,370 500,370 C390,370 310,400 300,470Z', SKIN),  # face
        path('M500,560 C492,600 478,628 486,640 C494,650 512,650 520,640', 'none', f' stroke="{SKIN_SH}" stroke-width="6" stroke-linecap="round"'),  # nose
        # beard: jaw stubble + chin, and moustache
        path('M322,600 C334,724 410,818 500,822 C590,818 666,724 678,600 C656,704 604,770 500,774 C396,770 344,704 322,600Z', HAIR, ' opacity="0.17"'),
        path('M455,748 C472,800 528,800 545,748 C528,772 472,772 455,748Z', HAIR, ' opacity="0.5"'),
        path('M446,686 C474,670 526,670 554,686 C528,684 472,684 446,686Z', HAIR, ' opacity="0.85"'),
        eye('Right', blink), eye('Left', blink), brow('Right'), brow('Left'),
        g('Mouth', mouths),
        g('Hair', hair_curls()),
    )
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1400" width="1000" height="1400">'
            + g('Aryan', body, head) + '</svg>')

if __name__ == '__main__':
    out = sys.argv[1]; a = sys.argv[2:]
    show = a[a.index('--show') + 1] if '--show' in a else 'Neutral'
    open(out, 'w').write(build(show, '--blink' in a, '--preview' in a)); print('wrote', out)
