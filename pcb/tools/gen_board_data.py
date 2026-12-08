"""Write board-data/ (TSX-loadable routed copper) from the verified routed circuit.json.

traces -> <pcbtrace route source_trace_id>, vias -> <via connectsTo>, pours -> <copperpour outline>
Pour pieces with holes are turned into a single ring with zero-width keyhole bridges, so
the saved shape is used exactly (clearance 0 in index.tsx).

Usage: python3 tools/gen_board_data.py out/routed.circuit.json board-data
"""
import json, math, os, sys
from shapely.geometry import Polygon, LineString

src, dest = sys.argv[1], sys.argv[2]
cj = json.load(open(src))
key_net = {e.get('subcircuit_connectivity_map_key'): e['name'] for e in cj if e['type'] == 'source_net'}
id_net = {e['source_net_id']: e['name'] for e in cj if e['type'] == 'source_net'}
R = lambda v: round(v, 4)

traces, vias, pours = [], [], []
for e in cj:
    if e['type'] == 'pcb_trace':
        route = []
        for p in e['route']:
            if p['route_type'] == 'wire':
                route.append(dict(route_type='wire', x=R(p['x']), y=R(p['y']), width=p.get('width', 0.1), layer=p['layer']))
            else:
                route.append(dict(route_type='via', x=R(p['x']), y=R(p['y']), from_layer=p['from_layer'], to_layer=p['to_layer']))
        # one pcbtrace per same-layer run: vias come only from the explicit <via> list
        runs, cur = [], []
        for q in route:
            if q['route_type'] == 'via' or (cur and q['layer'] != cur[-1]['layer']):
                if len(cur) >= 2:
                    runs.append(cur)
                cur = [] if q['route_type'] == 'via' else [q]
                continue
            cur.append(q)
        if len(cur) >= 2:
            runs.append(cur)
        for run in runs:
            traces.append(dict(net=key_net[e['subcircuit_connectivity_map_key']], st=e.get('source_trace_id'), route=run))
    elif e['type'] == 'pcb_via':
        vias.append(dict(net=key_net[e['subcircuit_connectivity_map_key']], x=R(e['x']), y=R(e['y']), d=e['outer_diameter'], hole=e['hole_diameter']))


def keyhole(outer, holes):
    """Merge holes into the outer ring with zero-width bridges (nearest pairs whose bridge
    stays inside the copper)."""
    import numpy as np
    from shapely.prepared import prep
    poly = Polygon(outer, holes)
    inside = prep(poly.buffer(1e-6))
    ring = list(outer)
    pending = [list(h) for h in holes]
    while pending:
        R_ = np.array(ring)
        best = []
        for hi, h in enumerate(pending):
            H = np.array(h)
            d = ((H[:, None, :] - R_[None, :, :]) ** 2).sum(-1)
            flat = np.argsort(d, axis=None)[:40]
            for f in flat:
                a_i, b_i = divmod(int(f), len(ring))
                best.append((float(d.flat[f]), hi, a_i, b_i))
        best.sort()
        chosen = None
        for dd, hi, a_i, b_i in best:
            seg = LineString([pending[hi][a_i], ring[b_i]])
            if seg.length < 1e-9 or inside.contains(seg):
                chosen = (hi, a_i, b_i)
                break
        if chosen is None:
            chosen = best[0][1:]
        hi, a_i, b_i = chosen
        h = pending.pop(hi)
        h_rot = h[a_i:] + h[:a_i]
        ring = ring[:b_i + 1] + h_rot + [h_rot[0], ring[b_i]] + ring[b_i + 1:]
    return ring


for e in cj:
    if e['type'] != 'pcb_copper_pour':
        continue
    b = e['brep_shape']
    outer = [(v['x'], v['y']) for v in b['outer_ring']['vertices']]
    holes = [[(v['x'], v['y']) for v in r['vertices']] for r in b.get('inner_rings', [])]
    ring = keyhole(outer, holes) if holes else outer
    pours.append(dict(net=id_net[e['source_net_id']], layer=e['layer'], outline=[dict(x=R(x), y=R(y)) for x, y in ring]))

os.makedirs(dest, exist_ok=True)
for f in os.listdir(dest):
    os.remove(os.path.join(dest, f))


def write_chunks(name, items, per):
    names = []
    for k in range(0, max(len(items), 1), per):
        fn = f'{name}-{k // per}'
        open(os.path.join(dest, fn + '.ts'), 'w').write('export default JSON.parse(' + json.dumps(json.dumps(items[k:k + per])) + ')\n')
        names.append(fn)
    return names

tn = write_chunks('traces', traces, 120)
vn = write_chunks('vias', vias, 1000)
pn = write_chunks('pours', pours, 20)
idx = [f'import {n.replace("-", "_")} from "./{n}"' for n in tn + vn + pn]
idx.append(f'const traces = [{", ".join("..." + n.replace("-", "_") for n in tn)}]')
idx.append(f'const vias = [{", ".join("..." + n.replace("-", "_") for n in vn)}]')
idx.append(f'const pours = [{", ".join("..." + n.replace("-", "_") for n in pn)}]')
idx.append('export default { traces, vias, pours }')
open(os.path.join(dest, 'index.ts'), 'w').write('\n'.join(idx) + '\n')
print(f'{len(traces)} traces, {len(vias)} vias, {len(pours)} pours ({sum(len(p["outline"]) for p in pours)} outline points)')
