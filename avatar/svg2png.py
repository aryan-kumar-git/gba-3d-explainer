"""Render SVGs to transparent PNGs with Chrome (Playwright).  svg2png.py a.svg [b.svg ...]  -> a.png ..."""
import sys, os
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': 1000, 'height': 1400})
    for s in sys.argv[1:]:
        svg = open(s).read()
        pg.set_content(f'<html><body style="margin:0;background:transparent">{svg[svg.index("<svg"):]}</body></html>')
        pg.screenshot(path=os.path.splitext(s)[0] + '.png', omit_background=True, clip={'x': 0, 'y': 0, 'width': 1000, 'height': 1400})
        print('png', s)
    b.close()
