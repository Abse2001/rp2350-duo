"""Convert tools/maze output into SimpleRouteJson-style traces for tools/inject.ts.

Usage: python3 tools/maze_post.py route/maze_out.txt route/out_maze.json
"""
import json, sys

LAYER = {0: 'top', 1: 'inner2', 2: 'bottom', 3: 'inner1'}
src, dest = sys.argv[1], sys.argv[2]
# terminal layers (optional SRJ): an exact end stub is only valid on a layer the terminal has
import os
TERM_LAYERS = {}
if os.environ.get('SRJ'):
    RI = {'top': 0, 'inner2': 1, 'bottom': 2, 'inner1': 3}
    for c in json.load(open(os.environ['SRJ']))['connections']:
        for q in c['pointsToConnect']:
            ls = q.get('layers') or [q['layer']]
            TERM_LAYERS.setdefault((round(q['x'], 3), round(q['y'], 3)), set()).update(RI[l] for l in ls)
traces = []
unrouted = []
lines = open(src).read().split('\n')
i = 0


def simplify(pts):
    """drop interior points of straight runs (same layer, collinear)"""
    out = []
    for p in pts:
        if len(out) >= 2 and out[-1][2] == p[2] and out[-2][2] == p[2]:
            (ax, ay, _), (bx, by, _) = out[-2], out[-1]
            if abs((bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)) < 1e-6:
                out[-1] = p
                continue
        out.append(p)
    return out


while i < len(lines):
    ln = lines[i].split()
    i += 1
    if not ln or ln[0] != 'NET':
        continue
    name, ok, width, npaths = ln[1], int(ln[2]), float(ln[3]), int(ln[4])
    if not ok:
        unrouted.append(name)
        continue
    for _ in range(npaths):
        h = lines[i].split()
        i += 1
        n, hasS, sx, sy, hasE, ex, ey = int(h[1]), int(h[2]), float(h[3]), float(h[4]), int(h[5]), float(h[6]), float(h[7])
        pts = []
        for _ in range(n):
            r, x, y = lines[i].split()
            i += 1
            pts.append((float(x), float(y), int(r)))
        for a, b in zip(pts, pts[1:]):
            # router steps are one grid cell; a longer same-layer step is a 0R-jumper hop, which
            # needs a placed resistor: refuse it rather than turn it into a wire
            if a[2] == b[2] and abs(a[0] - b[0]) + abs(a[1] - b[1]) > 0.2:
                sys.exit(f'jumper hop in {name} at ({a[0]}, {a[1]}): not supported here')
        if hasS:
            pts.insert(0, (sx, sy, pts[0][2]))
        if hasE and not (TERM_LAYERS and pts[-1][2] not in TERM_LAYERS.get((round(ex, 3), round(ey, 3)), {pts[-1][2]})):
            pts.append((ex, ey, pts[-1][2]))
        pts = simplify(pts)
        route = []
        for k, (x, y, r) in enumerate(pts):
            if k and pts[k - 1][2] != r:
                route.append(dict(route_type='via', x=x, y=y, from_layer=LAYER[pts[k - 1][2]], to_layer=LAYER[r]))
            route.append(dict(route_type='wire', x=round(x, 4), y=round(y, 4), width=width, layer=LAYER[r]))
        traces.append(dict(connection_name=name, route=route))
# merge same-net vias closer than 0.55 mm (branches of one tree): move the later via onto
# the earlier one; short stubs inside the old via footprint keep both layers connected
import math as _m
seen = {}
merged = 0
for t in traces:
    net = t['connection_name']
    out_r = []
    for p in t['route']:
        if p['route_type'] == 'via':
            hit = None
            for (ax, ay) in seen.get(net, []):
                d = _m.hypot(p['x'] - ax, p['y'] - ay)
                if 1e-6 < d < 0.55:
                    hit = (ax, ay)
                    break
            if hit:
                w = out_r[-1]['width'] if out_r and out_r[-1]['route_type'] == 'wire' else 0.1
                out_r.append(dict(route_type='wire', x=hit[0], y=hit[1], width=w, layer=p['from_layer']))
                out_r.append(dict(p, x=hit[0], y=hit[1]))
                out_r.append(dict(route_type='wire', x=hit[0], y=hit[1], width=w, layer=p['to_layer']))
                out_r.append(dict(route_type='wire', x=p['x'], y=p['y'], width=w, layer=p['to_layer']))
                merged += 1
                continue
            seen.setdefault(net, []).append((p['x'], p['y']))
        out_r.append(p)
    t['route'] = out_r
print('merged close same-net vias:', merged)
json.dump(dict(traces=traces), open(dest, 'w'))
print(f'{len(traces)} traces; unrouted nets: {unrouted}')
