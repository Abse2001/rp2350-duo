"""Assemble rp2350-duo-pinmap.html from CSS + body + script + generated data."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
r = lambda f: open(os.path.join(D, f)).read()
j = lambda f: json.dumps(json.load(open(os.path.join(D, f))), separators=(',', ':')).replace('</', '<\\/')
head = ('<title>RP2350 Duo Pin Map</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;600;800&display=swap" rel="stylesheet">\n')
script = r('review.script.js').replace('__PINMAP__', j('pinmap.json')).replace('__CHIPMAP__', j('chipmap.json'))
open(os.path.join(D, 'rp2350-duo-pinmap.html'), 'w').write(head + r('review.css') + '\n' + r('review.body.html') + '\n<script>\n' + script + '</script>\n')
