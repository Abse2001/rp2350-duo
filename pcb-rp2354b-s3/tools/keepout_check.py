#!/usr/bin/env python3
"""Antenna keep-out check: no copper (pads, traces, vias, pours, holes) on any layer inside the keep-out.
usage: KEEPOUT=x0,y0,x1,y1 python3 tools/keepout_check.py circuit.json"""
import json, os, sys
from shapely.geometry import box, Point, LineString, Polygon
ko = box(*map(float, os.environ.get('KEEPOUT', '-27.5,-7.7,-22.2,8.7').split(',')))
cj = json.load(open(sys.argv[1]))
bad = []
for e in cj:
    t = e['type']
    g = None
    if t == 'pcb_smtpad':
        g = Polygon([(q['x'], q['y']) for q in e['points']]) if e['shape'] == 'polygon' else (Point(e['x'], e['y']).buffer(e['radius']) if e['shape'] == 'circle' else box(e['x'] - e['width'] / 2, e['y'] - e['height'] / 2, e['x'] + e['width'] / 2, e['y'] + e['height'] / 2))
    elif t in ('pcb_via', 'pcb_plated_hole'):
        g = Point(e['x'], e['y']).buffer(e['outer_diameter'] / 2)
    elif t == 'pcb_hole':
        g = Point(e['x'], e['y']).buffer(e.get('hole_diameter', 0) / 2)
    elif t == 'pcb_trace':
        r = [p for p in e['route'] if p['route_type'] == 'wire']
        for a, b in zip(r, r[1:]):
            s = (LineString([(a['x'], a['y']), (b['x'], b['y'])]) if (a['x'], a['y']) != (b['x'], b['y']) else Point(a['x'], a['y'])).buffer(a.get('width', 0.1) / 2)
            if s.intersects(ko) and s.intersection(ko).area > 1e-6:
                bad.append((t, a['layer'], round(a['x'], 2), round(a['y'], 2)))
        continue
    elif t == 'pcb_copper_pour':
        b = e['brep_shape']
        g = Polygon([(v['x'], v['y']) for v in b['outer_ring']['vertices']], [[(v['x'], v['y']) for v in r['vertices']] for r in b.get('inner_rings', [])]).buffer(0)
    if g is not None and g.intersects(ko) and g.intersection(ko).area > 1e-6:
        bad.append((t, e.get('layer'), round(g.intersection(ko).area, 4)))
print('KEEP-OUT', [round(v, 2) for v in ko.bounds], 'violations:', len(bad))
for b in bad[:20]:
    print('   ', b)
sys.exit(1 if bad else 0)
