"""Geometric copper verification of a routed circuit.json (independent of tscircuit's
connectivity metadata).

  * opens:   every net's pads must end up in one copper island (traces, vias, pours)
  * shorts:  no copper island may hold pads of two different nets
  * spacing: copper of different islands on the same layer must be >= CLR apart
  * via-in-pad: via copper must not overlap any SMD pad (except an allow-list)

Usage: python3 tools/verify.py route/routed.json [--clr 0.1] [--json out.json]
"""
import json, sys, argparse, collections
from shapely.geometry import Point, Polygon, LineString, box
from shapely.strtree import STRtree

ap = argparse.ArgumentParser()
ap.add_argument('cj')
ap.add_argument('--clr', type=float, default=0.1)
ap.add_argument('--json')
ap.add_argument('--allow-via-in-pad', default='U_ETH')
a = ap.parse_args()
cj = json.load(open(a.cj))
CLR = a.clr - 1e-3
LAYERS = ['top', 'inner1', 'inner2', 'bottom']

by = collections.defaultdict(list)
for e in cj:
    by[e['type']].append(e)

# ---------------------------------------------------------------- net of each port
parent = {}
def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(x, y):
    parent[find(x)] = find(y)

for st in by['source_trace']:
    ids = st.get('connected_source_port_ids', []) + st.get('connected_source_net_ids', [])
    for i in ids[1:]:
        union(ids[0], i)
for ic in by['source_component_internal_connection']:
    ids = ic.get('source_port_ids', [])
    for i in ids[1:]:
        union(ids[0], i)
net_name = {n['source_net_id']: n['name'] for n in by['source_net']}
port_src = {p['pcb_port_id']: p['source_port_id'] for p in by['pcb_port']}
comp_name = {c['source_component_id']: c['name'] for c in by['source_component']}
sport = {p['source_port_id']: p for p in by['source_port']}
def port_label(pid):
    sp = sport.get(port_src.get(pid))
    return f"{comp_name.get(sp['source_component_id'], '?')}.{sp['name']}" if sp else pid
group_label = {}
for nid, nm in net_name.items():
    group_label[find(nid)] = nm

# ---------------------------------------------------------------- copper items
items = []   # (layer, geom, kind, ref)
def add(layer, g, kind, ref):
    items.append((layer, g, kind, ref))

for p in by['pcb_smtpad']:
    if p['shape'] == 'circle':
        g = Point(p['x'], p['y']).buffer(p['radius'], 24)
    elif p['shape'] == 'pill':
        r = min(p['width'], p['height']) / 2
        if p['width'] >= p['height']:
            g = LineString([(p['x'] - p['width'] / 2 + r, p['y']), (p['x'] + p['width'] / 2 - r, p['y'])]).buffer(r, 16)
        else:
            g = LineString([(p['x'], p['y'] - p['height'] / 2 + r), (p['x'], p['y'] + p['height'] / 2 - r)]).buffer(r, 16)
    elif p['shape'] == 'polygon':
        g = Polygon([(q['x'], q['y']) for q in p['points']])
    else:
        g = box(p['x'] - p['width'] / 2, p['y'] - p['height'] / 2, p['x'] + p['width'] / 2, p['y'] + p['height'] / 2)
    add(p['layer'], g, 'pad', p)
for h in by['pcb_plated_hole']:
    g = Point(h['x'], h['y']).buffer(h['outer_diameter'] / 2, 32)
    for l in h['layers']:
        add(l, g, 'hole', h)
for v in by['pcb_via']:
    g = Point(v['x'], v['y']).buffer(v['outer_diameter'] / 2, 24)
    for l in v.get('layers', LAYERS):
        add(l, g, 'via', v)
for t in by['pcb_trace']:
    r = t['route']
    for p, q in zip(r, r[1:]):
        if p['route_type'] == 'wire' and q['route_type'] == 'wire' and p['layer'] == q['layer']:
            w = p.get('width', 0.127)
            if (p['x'], p['y']) == (q['x'], q['y']):
                g = Point(p['x'], p['y']).buffer(w / 2, 12)
            else:
                g = LineString([(p['x'], p['y']), (q['x'], q['y'])]).buffer(w / 2, 12)
            add(p['layer'], g, 'trace', t)
for cp in by['pcb_copper_pour']:
    b = cp['brep_shape']
    outer = [(v['x'], v['y']) for v in b['outer_ring']['vertices']]
    holes = [[(v['x'], v['y']) for v in ring['vertices']] for ring in b.get('inner_rings', [])]
    g = Polygon(outer, holes).buffer(0)
    add(cp['layer'], g, 'pour', cp)

# ---------------------------------------------------------------- islands
uf = list(range(len(items)))
def f2(i):
    while uf[i] != i:
        uf[i] = uf[uf[i]]
        i = uf[i]
    return i
same_obj = collections.defaultdict(list)
for i, (l, g, k, ref) in enumerate(items):
    if k in ('via', 'hole'):
        same_obj[id(ref)].append(i)
for lst in same_obj.values():
    for i in lst[1:]:
        uf[f2(i)] = f2(lst[0])
per_layer = collections.defaultdict(list)
for i, it in enumerate(items):
    per_layer[it[0]].append(i)
trees = {}
for l, idx in per_layer.items():
    geoms = [items[i][1] for i in idx]
    tree = STRtree(geoms)
    trees[l] = (tree, idx)
    for j, i in enumerate(idx):
        for k in tree.query(items[i][1], predicate='intersects'):
            uf[f2(i)] = f2(idx[k])

island_nets = collections.defaultdict(set)
island_ports = collections.defaultdict(list)
for i, (l, g, k, ref) in enumerate(items):
    if k == 'pad' and ref.get('pcb_port_id') in port_src:
        grp = find(port_src[ref['pcb_port_id']])
        island_nets[f2(i)].add(grp)
        island_ports[f2(i)].append(ref['pcb_port_id'])
for i, (l, g, k, ref) in enumerate(items):
    if k == 'pour' and ref.get('source_net_id'):
        island_nets[f2(i)].add(find(ref['source_net_id']))
    if k == 'hole':
        island_nets[f2(i)].add(find(next(n for n, nm in net_name.items() if nm == 'GND')))

shorts = []
for isl, nets in island_nets.items():
    if len(nets) > 1:
        shorts.append(sorted(group_label.get(n, n) for n in nets))

# opens: islands per net group
group_islands = collections.defaultdict(set)
group_ports = collections.defaultdict(list)
for i, (l, g, k, ref) in enumerate(items):
    if k == 'pad' and ref.get('pcb_port_id') in port_src:
        grp = find(port_src[ref['pcb_port_id']])
        group_islands[grp].add(f2(i))
        group_ports[grp].append((f2(i), ref['pcb_port_id']))
opens = []
open_ports = []
for grp, isls in group_islands.items():
    if len(isls) > 1 and len(group_ports[grp]) > 1:
        # describe the pieces
        pieces = collections.defaultdict(list)
        for isl, pid in group_ports[grp]:
            pieces[isl].append(port_label(pid))
        opens.append((group_label.get(grp, grp), sorted(pieces.values(), key=len, reverse=True)))
        pp = collections.defaultdict(list)
        for isl, pid in group_ports[grp]:
            pp[isl].append(pid)
        open_ports.append((group_label.get(grp, grp), sorted(pp.values(), key=len, reverse=True)))

# ---------------------------------------------------------------- spacing between islands
key_group = {}
for e in by['source_net'] + by['source_trace']:
    k = e.get('subcircuit_connectivity_map_key')
    if k:
        key_group[k] = find(e.get('source_net_id') or e['source_trace_id'])
def net_of(i):
    l, g, k, ref = items[i]
    if k == 'pad':
        return find(port_src[ref['pcb_port_id']]) if ref.get('pcb_port_id') in port_src else None
    if k == 'pour':
        return find(ref['source_net_id']) if ref.get('source_net_id') else None
    return key_group.get(ref.get('subcircuit_connectivity_map_key'))
def label(i):
    l, g, k, ref = items[i]
    if k == 'pad':
        return 'pad ' + port_label(ref.get('pcb_port_id'))
    if k == 'trace':
        return ref['pcb_trace_id']
    if k == 'via':
        return f"via {ref['pcb_via_id']} {ref.get('pcb_trace_id', '')}"
    return k
spacing = []
for l, (tree, idx) in trees.items():
    for i in idx:
        gi = items[i][1]
        for k in tree.query(gi.buffer(CLR), predicate='intersects'):
            j = idx[k]
            if j <= i or f2(i) == f2(j):
                continue
            if items[i][2] == 'pour' and items[j][2] == 'pour':
                continue
            ni, nj = net_of(i), net_of(j)
            if ni is not None and ni == nj:
                continue
            d = gi.distance(items[j][1])
            if d < CLR:
                c = gi.centroid if items[i][2] != 'pour' else items[j][1].centroid
                spacing.append((l, round(d, 3), items[i][2], items[j][2], round(c.x, 2), round(c.y, 2), label(i), label(j)))

# ---------------------------------------------------------------- via in pad
vip = []
allow = set(a.allow_via_in_pad.split(',')) if a.allow_via_in_pad else set()
pcomp = {c['pcb_component_id']: comp_name.get(c['source_component_id']) for c in by['pcb_component']}
for l, (tree, idx) in trees.items():
    for i in idx:
        if items[i][2] != 'via':
            continue
        for k in tree.query(items[i][1], predicate='intersects'):
            j = idx[k]
            if items[j][2] == 'pad':
                cn = pcomp.get(items[j][3].get('pcb_component_id'))
                if cn in allow:
                    continue
                vip.append((cn, items[i][3]['x'], items[i][3]['y']))

print(f"items {len(items)}  islands {len(set(f2(i) for i in range(len(items))))}")
print(f"SHORTS: {len(shorts)}")
for s in shorts[:20]:
    print('   ', s)
print(f"OPEN NETS: {len(opens)}")
for nm, pcs in opens[:40]:
    print('   ', nm, ' | '.join(','.join(p[:6]) + ('…' if len(p) > 6 else '') for p in pcs[:4]))
print(f"SPACING < {a.clr}: {len(spacing)}")
for s in spacing[:20]:
    print('   ', s)
print(f"VIA IN PAD: {len(vip)}")
for s in vip[:10]:
    print('   ', s)
if a.json:
    json.dump(dict(shorts=shorts, opens=opens, open_ports=open_ports, spacing=spacing, via_in_pad=vip), open(a.json, 'w'), indent=1)
