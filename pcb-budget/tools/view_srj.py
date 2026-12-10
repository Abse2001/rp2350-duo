"""SVG of an SRJ region: pads (top red, bottom blue), new copper, connection points of one net."""
import json, sys
srj = json.load(open(sys.argv[1])); x0, x1, y0, y1 = map(float, sys.argv[2:6]); net = sys.argv[6] if len(sys.argv) > 6 else None
S = 60
W, H = (x1 - x0) * S, (y1 - y0) * S
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" style="background:#111">']
def X(x): return (x - x0) * S
def Y(y): return (y1 - y) * S
for o in srj['obstacles']:
    if o.get('isCopperPour'): continue
    cx, cy, w, h = o['center']['x'], o['center']['y'], o['width'], o['height']
    if cx + w / 2 < x0 or cx - w / 2 > x1 or cy + h / 2 < y0 or cy - h / 2 > y1: continue
    L = o['layers']
    col = '#c33' if L == ['top'] else '#36c' if L == ['bottom'] else '#ddd'
    hi = net and net in o.get('connectedTo', [])
    out.append(f'<rect x="{X(cx - w / 2):.1f}" y="{Y(cy + h / 2):.1f}" width="{w * S:.1f}" height="{h * S:.1f}" fill="{col}" '
               f'fill-opacity="{0.9 if hi else 0.45}" stroke="{"#ff0" if hi else "none"}" stroke-width="2"/>')
if net:
    for c in srj['connections']:
        if c['name'] == net:
            for p in c['pointsToConnect']:
                out.append(f'<circle cx="{X(p["x"]):.1f}" cy="{Y(p["y"]):.1f}" r="6" fill="#0f0"/>')
out.append('</svg>')
open(sys.argv[7] if len(sys.argv) > 7 else '/tmp/v.svg', 'w').write('\n'.join(out))
