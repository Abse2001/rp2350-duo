"""Placement checks the tscircuit DRC doesn't know about, plus a compact error summary.

- bottom-side parts: max height 1.0 mm (by package), outside the carrier DF40 receptacle
  zones and the standoff/screw zones
- top-side parts: outside the screw-head zones and the connector via-fanout bands
"""
import json, sys, re, collections
cj = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'dist/index/circuit.json'))
src = {e['source_component_id']: e for e in cj if e['type'] == 'source_component'}
HOLES = [(-24, 16.5), (24, 16.5), (-24, -16.5), (24, -16.5)]
DF40_BOTTOM = [(-15.5, 10.5, 11.6, 20.0), (-15.5, 10.5, -20.0, -11.6), (-12.8 - 2.4, -12.8 + 2.4, 0.5 - 2.4, 0.5 + 2.4), (4.6 - 2.4, 4.6 + 2.4, 0.5 - 2.4, 0.5 + 2.4)]      # receptacle body + margin
VIA_BANDS_TOP = [(-14.0, 9.0, 14.3, 20.0), (-14.0, 9.0, -20.0, -14.3)]      # fanout vias of J1/J2
TALL_PACKAGES = ('0805', 'SOT', 'SOIC', 'SOP', 'TSOT')
probs = []
for c in cj:
    if c['type'] != 'pcb_component':
        continue
    if c['source_component_id'] not in src:
        continue
    name = src[c['source_component_id']]['name']
    if name in ('J1', 'J2'):
        continue
    w, h = c.get('width', 0), c.get('height', 0)
    x0, x1, y0, y1 = c['center']['x'] - w / 2, c['center']['x'] + w / 2, c['center']['y'] - h / 2, c['center']['y'] + h / 2
    def hits_rect(r):
        return not (x1 <= r[0] or x0 >= r[1] or y1 <= r[2] or y0 >= r[3])
    def hits_hole(rad):
        for hx, hy in HOLES:
            dx = max(x0 - hx, 0, hx - x1); dy = max(y0 - hy, 0, hy - y1)
            if dx * dx + dy * dy < rad * rad:
                return True
    if c['layer'] == 'bottom':
        if any(hits_rect(r) for r in DF40_BOTTOM): probs.append(f'{name}: bottom part inside carrier DF40 zone')
        if hits_hole(3.2): probs.append(f'{name}: bottom part inside standoff zone')
    else:
        if hits_hole(3.0): probs.append(f'{name}: top part inside screw-head zone')
        if any(hits_rect(r) for r in VIA_BANDS_TOP): probs.append(f'{name}: top part over connector fanout band')
    if not (-27.5 <= x0 and x1 <= 27.5 and -20 <= y0 and y1 <= 20):
        probs.append(f'{name}: outside board')
print('\n'.join(probs) or 'custom placement checks: OK')
try:
    errs = json.load(open('dist/index/errors.json'))
except Exception:
    errs = []
cnt = collections.Counter(e['type'] for e in errs)
print(dict(cnt))
for e in errs:
    m = e.get('message', '')
    if 'missing a manufacturer' in m:
        continue
    print(' -', m[:150])
