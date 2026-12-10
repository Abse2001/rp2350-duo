"""SVG of maze router output with conflict points (debug)."""
import json, sys
inp, out, conf, dest = sys.argv[1:5]
vx, vy, span = (float(v) for v in sys.argv[5:8]) if len(sys.argv) > 7 else (0, 0, 55)
S = 2200 / span
def X(x): return (x - (vx - span / 2)) * S
def Y(y): return ((vy + span * 1600 / 2200 / 2) - y) * S
el = [f'<svg xmlns="http://www.w3.org/2000/svg" width="2200" height="1600"><rect width="100%" height="100%" fill="#111"/>']
for ln in open(inp):
    t = ln.split()
    if t and t[0] == 'O':
        k, x, y, w, h, m = int(t[1]), float(t[2]), float(t[3]), float(t[4]), float(t[5]), int(t[6])
        col = '#a33' if m & 1 else ('#36a' if m & 8 else '#555')
        if m == 15: col = '#999'
        el.append(f'<rect x="{X(x-w/2):.1f}" y="{Y(y+h/2):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" fill="{col}" opacity="0.6"/>')
    if t and t[0] == 'S':
        ax, ay, bx, by, w, m = map(float, t[1:7])
        col = '#f66' if int(m) & 1 else ('#6af' if int(m) & 8 else '#fd5')
        el.append(f'<line x1="{X(ax):.1f}" y1="{Y(ay):.1f}" x2="{X(bx):.1f}" y2="{Y(by):.1f}" stroke="{col}" stroke-width="{w*S:.1f}"/>')
LC = {0: '#ff4040', 1: '#ffd040', 2: '#40a0ff', 3: '#40ff80'}
lines = open(out).read().split('\n'); i = 0
while i < len(lines):
    t = lines[i].split(); i += 1
    if not t or t[0] != 'NET': continue
    np_ = int(t[4])
    for _ in range(np_):
        h = lines[i].split(); i += 1; n = int(h[1]); pts = []
        for _ in range(n):
            r, x, y = lines[i].split(); i += 1; pts.append((int(r), float(x), float(y)))
        for a, b in zip(pts, pts[1:]):
            if a[0] == b[0]:
                el.append(f'<line x1="{X(a[1]):.1f}" y1="{Y(a[2]):.1f}" x2="{X(b[1]):.1f}" y2="{Y(b[2]):.1f}" stroke="{LC[a[0]]}" stroke-width="{0.127*S:.1f}" opacity="0.8"/>')
            else:
                el.append(f'<circle cx="{X(a[1]):.1f}" cy="{Y(a[2]):.1f}" r="{0.225*S:.1f}" fill="none" stroke="#fff" stroke-width="2"/>')
for ln in open(conf):
    t = ln.split()
    el.append(f'<circle cx="{X(float(t[2])):.1f}" cy="{Y(float(t[3])):.1f}" r="{max(3, 0.03*S):.1f}" fill="#0f0"/>')
el.append('</svg>')
open(dest, 'w').write('\n'.join(el))
