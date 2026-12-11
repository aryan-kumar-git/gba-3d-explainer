#!/usr/bin/env python3
"""'Papa' — generic Indian dad cartoon in the same flat style as the presenter avatar (not a real person).
Grey side-parted hair, thick grey moustache, specs, half-sleeve checked shirt with a pen in the pocket.
Poses:  point  = index finger raised, stern ("5,000 km!")
        proud  = smiling, thumbs up (Papa was right in the city)
  make_papa.py <outdir>   -> papa_point.svg, papa_proud.svg"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_avatar import path, ell, circ, g, SKIN, SKIN_SH, SKIN_HI, EYE_W, IRIS, LIP, TEETH

GREY, GREY_D, GREY_HI = '#b9bcc0', '#8e9196', '#dfe1e4'
SHIRT, SHIRT_SH, CHECK = '#5d7fa3', '#4a6888', '#7c9cbd'
FRAME = '#2a2522'

def eye(cx, cy):
    return (path(f'M{cx-36},{cy} Q{cx},{cy-26} {cx+36},{cy} Q{cx},{cy+22} {cx-36},{cy}Z', EYE_W)
            + circ(cx, cy - 1, 14, IRIS) + circ(cx + 5, cy - 6, 4, '#ffffff'))

def head(mood):
    brow_y = 498 if mood == 'point' else 492
    tilt = 8 if mood == 'point' else 0   # stern: inner ends of brows down
    brows = (path(f'M{422-48},{brow_y-6} Q422,{brow_y-18} {422+46},{brow_y+tilt} L{422+44},{brow_y+16+tilt} Q422,{brow_y-2} {422-48},{brow_y+12}Z', GREY_D)
             + path(f'M{578+48},{brow_y-6} Q578,{brow_y-18} {578-46},{brow_y+tilt} L{578-44},{brow_y+16+tilt} Q578,{brow_y-2} {578+48},{brow_y+12}Z', GREY_D))
    if mood == 'proud':
        mouth = path('M450,712 Q500,758 550,712 Q500,734 450,712Z', TEETH, f' stroke="{LIP}" stroke-width="6" stroke-linejoin="round"')
    else:
        mouth = path('M462,718 Q500,708 538,718', 'none', f' stroke="{LIP}" stroke-width="7" stroke-linecap="round"')
    specs = (f'<rect x="368" y="522" width="112" height="78" rx="22" fill="#ffffff" fill-opacity="0.12" stroke="{FRAME}" stroke-width="9"/>'
             f'<rect x="520" y="522" width="112" height="78" rx="22" fill="#ffffff" fill-opacity="0.12" stroke="{FRAME}" stroke-width="9"/>'
             + path('M480,552 Q500,540 520,552', 'none', f' stroke="{FRAME}" stroke-width="8"')
             + path('M368,548 L306,540 M632,548 L694,540', 'none', f' stroke="{FRAME}" stroke-width="8" stroke-linecap="round"'))
    hair = (path('M300,520 C292,430 320,372 400,346 C470,326 560,326 622,346 C684,368 708,420 700,520 '
                 'C690,470 676,446 652,430 C620,412 560,404 500,408 C452,412 404,404 372,420 C336,440 312,470 300,520Z', GREY)
            + path('M372,420 C420,372 520,360 600,378 C540,376 470,384 420,412Z', GREY_HI)          # side-part sweep
            + path('M300,520 C300,560 306,590 314,604 L318,500Z', GREY) + path('M700,520 C700,560 694,590 686,604 L682,500Z', GREY))
    stache = path('M432,690 C452,664 486,664 500,676 C514,664 548,664 568,690 C580,706 560,712 540,700 '
                  'C524,692 510,694 500,700 C490,694 476,692 460,700 C440,712 420,706 432,690Z', GREY_D)
    return g('Head',
             ell(300, 588, 33, 52, SKIN_SH), ell(700, 588, 33, 52, SKIN_SH),
             path('M300,470 C296,660 372,812 500,818 C628,812 704,660 700,470 C690,400 610,370 500,370 C390,370 310,400 300,470Z', SKIN),
             path('M392,456 Q430,450 460,458 M540,458 Q570,450 608,456', 'none', f' stroke="{SKIN_SH}" stroke-width="4" stroke-linecap="round" opacity="0.7"'),  # forehead lines
             path('M500,560 C492,600 476,632 486,646 C496,656 514,656 524,646', 'none', f' stroke="{SKIN_SH}" stroke-width="6" stroke-linecap="round"'),
             path('M420,770 Q500,800 580,770', 'none', f' stroke="{SKIN_SH}" stroke-width="4" opacity="0.5"'),
             eye(424, 562), eye(576, 562), brows, mouth, stache, specs, hair)

def body(pose):
    parts = [
        path('M150,1400 C150,1120 200,985 330,940 L420,910 L580,910 L670,940 C800,985 850,1120 850,1400Z', SHIRT),
        path('M640,965 C760,1005 800,1110 820,1400 L760,1400 C750,1180 720,1060 640,965Z', SHIRT_SH),
    ]
    TORSO = 'M150,1400 C150,1120 200,985 330,940 L420,910 L580,910 L670,940 C800,985 850,1120 850,1400Z'
    checks = ''.join(path(f'M{x},900 L{x},1400', 'none', f' stroke="{CHECK}" stroke-width="10" opacity="0.45"') for x in range(200, 830, 70))
    checks += ''.join(path(f'M140,{y} L860,{y}', 'none', f' stroke="{CHECK}" stroke-width="10" opacity="0.45"') for y in range(1000, 1400, 70))
    parts.append(f'<defs><clipPath id="torso"><path d="{TORSO}"/></clipPath></defs><g clip-path="url(#torso)">{checks}</g>')
    parts += [
        path('M430,780 L570,780 L575,918 Q500,952 425,918Z', SKIN_SH),
        path('M420,910 L500,990 L452,1036 L366,940Z', SHIRT_SH), path('M580,910 L500,990 L548,1036 L634,940Z', SHIRT_SH),
        path('M494,990 L506,990 L506,1400 L494,1400Z', SHIRT_SH),
        circ(500, 1060, 7, '#e8e8e8'), circ(500, 1150, 7, '#e8e8e8'), circ(500, 1240, 7, '#e8e8e8'),
        # pocket + pen
        '<rect x="560" y="1060" width="120" height="110" rx="8" fill="none" stroke="#3e5874" stroke-width="6"/>',
        '<rect x="590" y="1020" width="14" height="80" rx="6" fill="#1d3f8f"/>', circ(597, 1022, 8, '#c9a227'),
    ]
    if pose == 'point':   # right arm raised (viewer's left), index finger up
        parts += [
            path('M196,1060 C150,980 130,900 140,820 L214,812 C214,890 232,960 280,1010Z', SHIRT_SH),   # sleeve
            path('M148,830 C140,760 150,700 168,680 L214,684 C222,720 222,780 214,830Z', SKIN),             # forearm
            path('M140,700 C128,650 150,616 184,612 C222,610 236,640 230,684 C224,716 160,724 140,700Z', SKIN),  # fist
            path('M168,624 C162,560 166,510 178,494 C190,482 206,494 204,512 L202,622Z', SKIN),           # index finger
            path('M150,650 Q180,642 214,650 M148,676 Q180,668 218,676', 'none', f' stroke="{SKIN_SH}" stroke-width="5" stroke-linecap="round"'),
        ]
    else:                 # thumbs up at chest height
        parts += [
            path('M720,1180 C760,1100 760,1040 720,1000 L670,1040 C700,1080 700,1120 680,1180Z', SHIRT),
            path('M610,1060 C600,1010 640,990 680,996 C720,1002 730,1040 722,1080 C712,1110 640,1116 620,1096Z', SKIN),
            path('M640,1000 C632,950 640,910 656,902 C672,896 684,912 680,934 L676,1000Z', SKIN),   # thumb
            path('M626,1040 L716,1036 M626,1066 L714,1062', 'none', f' stroke="{SKIN_SH}" stroke-width="5" stroke-linecap="round"'),
        ]
    return g('Body', *parts)

def build(pose):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1400" width="1000" height="1400">'
            + g('Papa', body(pose), head(pose)) + '</svg>')

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for pose in ('point', 'proud'):
        open(os.path.join(out, f'papa_{pose}.svg'), 'w').write(build(pose)); print('wrote', pose)
