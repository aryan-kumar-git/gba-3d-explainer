#!/usr/bin/env python3
"""Storyboard PDF for the Oil Change explainer: style frame + time + voice + motion per scene, plus production notes.
  make_storyboard.py <thumbs_dir> <out.pdf>"""
import sys, json, os, html
HERE = os.path.dirname(os.path.abspath(__file__))
TH, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, HERE)
import ast, re
_src = open(os.path.join(HERE, 'compose_oil.py')).read()
TIMES = ast.literal_eval(re.search(r'TIMES = (\{.*?\})\n', _src, re.S).group(1))
phr = json.load(open(os.path.join(HERE, 'script', 'phrases.json')))

MOTION = {
    'O01': ('Versus', '"5,000" pops on PAPA, "10,000" on BOOKLET; Papa card slides in pointing; slow camera drift. Card flips to SAHI KAUN? on "sahi kaun hai".'),
    'O02': ('You (avatar)', 'Your lip-synced cartoon in front of a soft-focus engine on a plinth; slow push-in.'),
    'O03': ('Myth', 'Dipstick slides up out of the engine dripping black oil; red MYTH stamp slams in on "Nahi!".'),
    'O04': ('Oil\'s job', 'Macro oil drop: soot particles stream in and get trapped inside. On "Diesel…" the drop darkens amber → black.'),
    'O05': ('KM + time', 'Vials light → black get a red X on "rang"; odometer rolls up to 10,000 and the calendar flips on "kilometre aur time".'),
    'O06': ('The booklet', 'Booklet opens; orange highlight sweeps "10,000 km / or 12 months"; tag "jo pehle ho jaaye"; card "Kuch Tata models: 15,000".'),
    'O07': ('BUT……', 'Lights cut to near-black, "BUT……" slams in (signature tease beat).'),
    'O08': ('Severe page', 'Page flips to the red-tabbed SEVERE CONDITIONS page.'),
    'O09': ('City = severe', 'Four plinths pop up on each word: traffic jam, chhote trips, dhool, garmi. Card: NORMAL CITY DRIVING!'),
    'O10': ('Half interval', 'City tower grows to half the booklet tower; the 5,000–7,500 band glows.'),
    'O11': ('Papa was right', 'Back to the versus set: Papa gives a thumbs-up, green CITY MEIN SAHI badge; "Kaala = badlo" gets crossed out on "wajah galat thi".'),
    'O12': ('Low use', 'Car under a dust cover; calendar flips to 12 MAHINE.'),
    'O13': ('Oil + filter', 'Oil can and filter drop onto the plinth with a "+".'),
    'O14': ('Rule 1', 'Car cruising on the highway, speed lines. Rule board row 1: HIGHWAY → BOOKLET NUMBER.'),
    'O15': ('Rule 2', 'Top-down city traffic crawl. Row 2: CITY → AADHA.'),
    'O16': ('Rule 3', 'Clean dipstick, amber oil between MIN and MAX. Row 3: HAR MAHINE DIPSTICK CHECK.'),
    'O17': ('Outro', 'You (avatar) ask the comment question, arrow bobs toward comments; end card DRIVE SAFE • SEAT BELT • JAI HIND + handle.'),
}

def voice(s, e):
    return ' '.join(p['text'] for p in phr if p['s'] >= s - 0.05 and p['s'] < e - 0.05)

rows = []
for sid, (s, e, h) in TIMES.items():
    title, mot = MOTION[sid]
    rows.append(f'''<tr><td class="th"><img src="file://{TH}/{sid}.jpg"></td>
      <td><div class="sid">{sid} · {title}</div><div class="tm">{s:0.1f}–{e:0.1f} s</div>
      <div class="lab">Voice</div><div class="vo">{html.escape(voice(s, e))}</div>
      <div class="lab">Motion</div><div class="mo">{html.escape(mot)}</div></td></tr>''')

page = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: A4; margin: 14mm 13mm; }}
body {{ font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; color: #1b1c1f; font-size: 10.5pt; }}
h1 {{ font-size: 21pt; margin: 0 0 2mm; }} h2 {{ font-size: 13pt; margin: 6mm 0 2mm; color: #c4520f; }}
.sub {{ color: #666; margin-bottom: 4mm; }}
.box {{ background: #f6f3ee; border-left: 4px solid #ff8a3d; padding: 3mm 4mm; margin: 3mm 0; }}
table {{ width: 100%; border-collapse: collapse; }} tr {{ page-break-inside: avoid; }}
td {{ vertical-align: top; padding: 2.2mm 2mm; border-bottom: 1px solid #e4e0d8; }}
.th img {{ width: 34mm; border-radius: 2mm; display: block; }} .th {{ width: 36mm; }}
.sid {{ font-weight: 800; font-size: 12pt; }} .tm {{ color: #888; font-size: 9pt; margin-bottom: 1.5mm; }}
.lab {{ font-size: 8pt; text-transform: uppercase; letter-spacing: .06em; color: #c4520f; font-weight: 700; margin-top: 1.2mm; }}
.vo {{ font-style: italic; }} ul {{ margin: 1mm 0 0 5mm; padding: 0; }} li {{ margin: .8mm 0; }}
.papa img {{ width: 80mm; border-radius: 2mm; }}
</style></head><body>
<h1>Engine oil kab badlein? Storyboard v1</h1>
<div class="sub">Gear Badal Aryan · 3D explainer · 74.8 s · 1080×1920 · 11 Dec 2026 · voice: approved take 2 (strong de-echo)</div>
<div class="box"><b>Concept: Papa vs Service Booklet.</b> A versus match. Papa says 5,000, the booklet says 10,000. The booklet's own
"severe conditions" page turns out to describe normal city driving, so Papa was right in the city, for the wrong reason
("kaala = badlo"). Ends on a 3-row simple rule board.</div>
<h2>New character: Papa</h2>
<div class="papa"><img src="file://{TH}/papa.jpg"></div>
<div>A generic Indian dad (not a real person), drawn in the same flat style as your avatar: grey side-part, moustache, specs, checked half-sleeve shirt with a pen.
Two poses: pointing ("5,000!") in the hook, thumbs-up when he's proved right. He doesn't speak, so no lip-sync is needed for him.</div>
<h2>Scenes</h2>
<table>{''.join(rows)}</table>
<h2>Production plan after you approve</h2>
<ul>
<li><b>3D animation render</b> (Blender, overnight): about 1,850 animated frames at final quality, roughly 8–9 hours on the Mac. Scenes behind your avatar (O02, O17) use a still plate with a slow push to save time.</li>
<li><b>Your 5 minutes:</b> lip-sync your avatar in Character Animator (same steps as NAvsTurbo, with this video's voice file). I'll send the exact steps.</li>
<li><b>Sound:</b> your cleaned voice + the CC0 music bed (ducked under the voice) + SFX on the pops, stamp, page flip and "BUT……"; final at −14 LUFS.</li>
<li><b>Then:</b> the Instagram + YouTube upload package (title, description, hashtags, keywords, thumbnail, best upload time).</li>
</ul>
<h2>Please check</h2>
<ul>
<li>Is Papa's look right (or should he be different: kurta, cap, no specs)?</li>
<li>Card text says "KUCH TATA MODELS: 15,000 TAK" because you say it in the voice. OK to show the brand name on screen?</li>
<li>Anything to change in a scene? Reply with the scene number (e.g. "O09: …").</li>
</ul>
</body></html>'''
tmp = os.path.join(TH, 'storyboard.html'); open(tmp, 'w').write(page)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_page()
    pg.goto('file://' + tmp); pg.wait_for_timeout(400)
    pg.pdf(path=OUT, format='A4', print_background=True)
    b.close()
print('wrote', OUT)
