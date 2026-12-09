"""Flatten a SimpleRouteJson (after fanout) into the plain-text input of tools/maze.c.

Usage: python3 tools/maze_prep.py route/srj_fan.json route/fanout_paths.json route/maze_in.txt

Fanout copper is taken from the fanout paths (exact segments) instead of the SRJ's
bounding-box obstacles.

Layer masks: 1 top, 2 inner1, 4 inner2, 8 bottom.
Obstacle kinds: 0 rect, 1 circle (w = diameter).  pad=1 means a component pad/hole
(a via may never sit on it, whatever its net).
"""
import json, os, sys

srj = json.load(open(sys.argv[1]))
fan = json.load(open(sys.argv[2]))
dest = sys.argv[3]
LM = {'top': 1, 'inner1': 2, 'inner2': 4, 'bottom': 8}
conns = srj['connections']
net_id = {c['name']: i for i, c in enumerate(conns)}

lines = []
b = srj['bounds']
lines.append(f"BOUNDS {b['minX']} {b['minY']} {b['maxX']} {b['maxY']}")
as_net = set(x for x in os.environ.get('PLANE_AS_NET', '').split(',') if x)
extra = {}
for f in fan:
    if f['connection'] in as_net:
        for v in f['route']:
            if v['route_type'] == 'via':
                extra.setdefault(f['connection'], []).append(dict(x=v['x'], y=v['y'], layers=['top', 'inner1', 'inner2', 'bottom']))
conns = [dict(c, pointsToConnect=c['pointsToConnect'] + extra.get(c['name'], [])) for c in conns]
lines.append(f"NETS {len(conns)}")
for c in conns:
    pts = c['pointsToConnect']
    w = c.get('width', 0.127)
    w = 0.1 if w <= 0.127 else w      # signals at JLC's 0.1 mm; power nets keep their width
    lines.append(f"NET {c['name']} {w} {len(pts)}")
    for p in pts:
        layers = p.get('layers') or [p['layer']]
        m = 0
        for l in layers:
            m |= LM[l]
        lines.append(f"P {p['x']:.5f} {p['y']:.5f} {m}")

obs = []
forbid = []
for o in srj['obstacles']:
    m = 0
    for l in o['layers']:
        m |= LM[l]
    if 'circuitJsonMetadata' not in o and not o.get('isCopperPour'):
        continue  # fanout copper: added exactly below
    if o.get('isCopperPour'):
        if m & 4 and not os.environ.get('INNER2_OPEN'):
            forbid.append(o)
        continue
    net = -1
    for x in o.get('connectedTo', []):
        if x in net_id:
            net = net_id[x]
            break
    md = o.get('circuitJsonMetadata', {})
    pad = 1 if ('pcb_smtpad_id' in md or 'pcb_plated_hole_id' in md or 'pcb_hole_id' in md or o['type'] == 'oval') else 0
    kind = 0
    if o['type'] == 'oval' or o.get('shape') == 'circle':
        kind = 1 if abs(o['width'] - o['height']) < 1e-6 else 0
    obs.append(f"O {kind} {o['center']['x']:.5f} {o['center']['y']:.5f} {o['width']:.5f} {o['height']:.5f} {m} {net} {pad}")
segs = []
for f in fan:
    net = net_id.get(f['connection'], -1)
    r = f['route']
    for a, b in zip(r, r[1:]):
        if a['route_type'] == 'wire' and b['route_type'] == 'wire' and a['layer'] == b['layer']:
            segs.append(f"S {a['x']:.5f} {a['y']:.5f} {b['x']:.5f} {b['y']:.5f} {a['width']:.4f} {LM[a['layer']]} {net}")
    for v in r:
        if v['route_type'] == 'via':
            obs.append(f"O 1 {v['x']:.5f} {v['y']:.5f} 0.45 0.45 15 {net} 0")
lines.append(f"OBST {len(obs)}")
lines += obs
extra_f = []
if os.environ.get('NO_INNER1_BANDS'):
    # keep signals off the inner GND layer in the connector bands (the connectors' GND pins drop there)
    band = max(r[3] for r in srj['planes']['v3v3_rects'])
    for sgn in (1, -1):
        cy = sgn * (band + 20) / 2
        extra_f.append(f"F 0 {cy:.4f} 60 {20 - band:.4f} 2")
    for r in os.environ.get('NO_INNER1_RECTS', '').split(';'):
        if r:
            x0, x1, y0, y1 = map(float, r.split(','))
            extra_f.append(f"F {(x0 + x1) / 2:.4f} {(y0 + y1) / 2:.4f} {x1 - x0:.4f} {y1 - y0:.4f} 2")
lines.append(f"FORBID {len(forbid) + len(extra_f)}")
for o in forbid:
    lines.append(f"F {o['center']['x']:.5f} {o['center']['y']:.5f} {o['width']:.5f} {o['height']:.5f} 4")
lines += extra_f
lines.append(f"SEGS {len(segs)}")
lines += segs
pl = srj['planes']
b = srj['bounds']
plines = []
gi = pl['gpu_island']
for key, kind, rects in [x for x in (('gnd', 1, [[b['minX'], b['maxX'], b['minY'], b['maxY']]]), ('v3v3', 2, pl['v3v3_rects']), ('gpu3', 3, [gi])) if pl[x[0]] not in as_net]:
    if pl[key] in net_id:
        plines.append(f"PL {net_id[pl[key]]} {len(rects)}")
        plines += [f"R {r[0]} {r[2]} {r[1]} {r[3]}" for r in rects]
lines.append(f"PLANES {sum(1 for l in plines if l.startswith('PL'))}")
lines += plines
if os.environ.get('BODIES'):
    bcj = json.load(open(os.environ['BODIES']))
    bl = []
    for e in bcj:
        if e['type'] == 'pcb_component':
            w, h = e['width'], e['height']
            # pcb_component width/height are already in board orientation
            m = 8 if e.get('layer') == 'bottom' else 1
            bl.append(f"K {m} {e['center']['x'] - w / 2:.4f} {e['center']['y'] - h / 2:.4f} {e['center']['x'] + w / 2:.4f} {e['center']['y'] + h / 2:.4f}")
    lines.append(f"BODIES {len(bl)}")
    lines += bl
open(dest, 'w').write('\n'.join(lines) + '\n')
print(f"{len(conns)} nets, {sum(len(c['pointsToConnect']) for c in conns)} points, {len(obs)} obstacles, {len(forbid)} forbidden")
