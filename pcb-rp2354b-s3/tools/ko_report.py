#!/usr/bin/env python3
"""List copper/parts inside the antenna keep-out. usage: ko_report.py circuit.json [x0 y0 x1 y1]"""
import json, sys
from shapely.geometry import box, LineString, Point, Polygon
cj = json.load(open(sys.argv[1]))
KO = box(*(map(float, sys.argv[2:6]))) if len(sys.argv) > 5 else box(13.6, 5.4, 27.5, 9.85)
src = {e['source_component_id']: e['name'] for e in cj if e['type'] == 'source_component'}
comp = {e['pcb_component_id']: src.get(e['source_component_id']) for e in cj if e['type'] == 'pcb_component'}
st_net = {}
nets = {e['source_net_id']: e['name'] for e in cj if e['type'] == 'source_net'}
for e in cj:
    if e['type'] == 'source_trace' and e.get('connected_source_net_ids'):
        st_net[e['source_trace_id']] = nets.get(e['connected_source_net_ids'][0])
n = 0
for e in cj:
    t = e['type']
    if t == 'pcb_trace':
        r = e['route']
        for a, b in zip(r, r[1:]):
            if 'x' in a and 'x' in b and LineString([(a['x'], a['y']), (b['x'], b['y'])]).buffer(b.get('width', .1) / 2).intersects(KO):
                print('TRACE', e['pcb_trace_id'], st_net.get(e.get('source_trace_id'), e.get('source_trace_id')), b.get('layer'), (round(a['x'], 2), round(a['y'], 2)), (round(b['x'], 2), round(b['y'], 2)), b.get('width')); n += 1
    elif t == 'pcb_via' and Point(e['x'], e['y']).buffer(e['outer_diameter'] / 2).intersects(KO):
        print('VIA', e['x'], e['y'], e.get('net_name') or e.get('pcb_trace_id')); n += 1
    elif t == 'pcb_smtpad':
        w, h = e.get('width', .3), e.get('height', .3)
        if box(e['x'] - w / 2, e['y'] - h / 2, e['x'] + w / 2, e['y'] + h / 2).intersects(KO):
            print('PAD', comp.get(e.get('pcb_component_id')), e['layer'], e['x'], e['y']); n += 1
    elif t == 'pcb_copper_pour':
        b = e['brep_shape']
        p = Polygon([(v['x'], v['y']) for v in b['outer_ring']['vertices']], [[(v['x'], v['y']) for v in h['vertices']] for h in b.get('inner_rings', [])]).buffer(0)
        a = p.intersection(KO).area
        if a > 1e-3: print('POUR', e['layer'], round(a, 2)); n += 1
    elif t == 'pcb_component':
        c = e['center']
        if box(c['x'] - e['width'] / 2, c['y'] - e['height'] / 2, c['x'] + e['width'] / 2, c['y'] + e['height'] / 2).intersects(KO) and comp.get(e['pcb_component_id']) != 'U_WIFI':
            print('BODY', comp.get(e['pcb_component_id']), e.get('layer')); n += 1
print('TOTAL', n)
sys.exit(1 if n else 0)
