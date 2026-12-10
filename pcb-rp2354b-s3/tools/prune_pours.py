"""Remove copper pour pieces that touch no copper of their own net (dead islands).

Usage: python3 tools/prune_pours.py in.circuit.json out.circuit.json
"""
import json, sys
from shapely.geometry import Point, Polygon, LineString
from shapely.strtree import STRtree

cj = json.load(open(sys.argv[1]))
net_key = {e['source_net_id']: e.get('subcircuit_connectivity_map_key') for e in cj if e['type'] == 'source_net'}
gnd_key = next((e.get('subcircuit_connectivity_map_key') for e in cj if e['type'] == 'source_net' and e['name'] == 'GND'), None)

anchors = {}   # (layer, key) -> list of geoms
def add(layer, key, g):
    anchors.setdefault((layer, key), []).append(g)

for v in cj:
    if v['type'] == 'pcb_via' and v.get('subcircuit_connectivity_map_key'):
        g = Point(v['x'], v['y']).buffer(v['outer_diameter'] / 2, 16)
        for l in v.get('layers', ['top', 'inner1', 'inner2', 'bottom']):
            add(l, v['subcircuit_connectivity_map_key'], g)
    elif v['type'] == 'pcb_plated_hole':
        g = Point(v['x'], v['y']).buffer(v['outer_diameter'] / 2, 16)
        for l in v['layers']:
            add(l, gnd_key, g)
    elif v['type'] == 'pcb_trace' and v.get('subcircuit_connectivity_map_key'):
        r = v['route']
        for p, q in zip(r, r[1:]):
            if p['route_type'] == 'wire' and q['route_type'] == 'wire' and p['layer'] == q['layer'] and (p['x'], p['y']) != (q['x'], q['y']):
                add(p['layer'], v['subcircuit_connectivity_map_key'], LineString([(p['x'], p['y']), (q['x'], q['y'])]).buffer(p.get('width', 0.1) / 2, 8))

trees = {k: STRtree(gs) for k, gs in anchors.items()}
keep, dropped = [], 0
for e in cj:
    if e['type'] != 'pcb_copper_pour':
        keep.append(e)
        continue
    b = e['brep_shape']
    poly = Polygon([(v['x'], v['y']) for v in b['outer_ring']['vertices']],
                   [[(v['x'], v['y']) for v in r['vertices']] for r in b.get('inner_rings', [])]).buffer(0)
    t = trees.get((e['layer'], net_key.get(e.get('source_net_id'))))
    if t is not None and len(t.query(poly, predicate='intersects')):
        keep.append(e)
    else:
        dropped += 1
json.dump(keep, open(sys.argv[2], 'w'))
print(f'pours kept {sum(1 for e in keep if e["type"] == "pcb_copper_pour")}, dead islands removed {dropped}')
