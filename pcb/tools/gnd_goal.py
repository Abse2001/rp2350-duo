"""Grid cells where a new GND via would land inside the main GND pour (any layer).

Main pour pieces are those touching a via of a port in the main GND piece (verify.py).
Usage: python3 tools/gnd_goal.py out/routed.circuit.json out/verify.json route/fanout_paths.json route/gnd_goal.txt
"""
import json, sys
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.prepared import prep

cjf, verf, fanf, dest = sys.argv[1:5]
cj = json.load(open(cjf))
v = json.load(open(verf))
fan = json.load(open(fanf))
gnd = next(e for e in cj if e['type'] == 'source_net' and e['name'] == 'GND')
main_ports = set(next(ps for n, ps in v['open_ports'] if n == 'GND')[0])
main_vias = [Point(r['x'], r['y']) for f in fan if f.get('port') in main_ports for r in f['route'] if r['route_type'] == 'via']
polys = []
for e in cj:
    if e['type'] == 'pcb_copper_pour' and e.get('source_net_id') == gnd['source_net_id']:
        b = e['brep_shape']
        g = Polygon([(q['x'], q['y']) for q in b['outer_ring']['vertices']],
                    [[(q['x'], q['y']) for q in r['vertices']] for r in b.get('inner_rings', [])]).buffer(0)
        if any(g.intersects(p) for p in main_vias):
            polys.append(g.buffer(-0.35))     # the whole via pad must sit inside the pour
import numpy as np, shapely
area = unary_union(polys)
G, X0, Y0, NX, NY = 0.05, -27.5, -20.0, 1101, 801
I, J = np.meshgrid(np.arange(NX), np.arange(NY))
inside = shapely.contains_xy(area, X0 + I * G, Y0 + J * G)
cells = [f'{i} {j} 1' for i, j in zip(I[inside], J[inside])]
# pads of the main GND piece are goals too
for e in cj:
    if e['type'] == 'pcb_smtpad' and e.get('pcb_port_id') in main_ports and e['shape'] == 'rect':
        for i in range(int((e['x'] - e['width'] / 2 - X0) / G) + 1, int((e['x'] + e['width'] / 2 - X0) / G) + 1):
            for j in range(int((e['y'] - e['height'] / 2 - Y0) / G) + 1, int((e['y'] + e['height'] / 2 - Y0) / G) + 1):
                cells.append(f'{i} {j} 2')
# existing vias of the main GND piece are goals too (touching one connects to main ground)
for p in main_vias:
    cells.append(f'{int(round((p.x - X0) / G))} {int(round((p.y - Y0) / G))} 2')
open(dest, 'w').write('\n'.join(cells) + '\n')
print(len(polys), 'main GND pour pieces,', len(cells), 'goal cells')
