#!/usr/bin/env python3
"""Remove copper that connects nothing: vias with no trace on them (signal vias: fewer than two
things on them) and traces with a loose end.

usage: python3 tools/cleanup.py built.circuit.json board-data

A via with no trace end on it, or a trace run with an end that touches no pad, via or other run,
is a candidate. A candidate is removed only if every pad of its net stays connected to the
others without it (pads, runs, vias and the saved pour pieces all conduct). Repeats until
nothing more can go. Pours are left as they are: regenerate them afterwards (they then also fill
the space the removed copper leaves).
"""
import json, os, re, sys, collections
from shapely.geometry import Point, LineString, box, Polygon
from shapely.strtree import STRtree

CJ, BD = sys.argv[1:3]
LAY = ['top', 'inner1', 'inner2', 'bottom']
PLANE_NETS = {'GND', 'V3V3', 'GPU_3V3'}


def load_ts(fn):
    s = open(fn).read()
    return json.loads(json.loads(re.match(r'export default JSON.parse\((.*)\)\n?$', s, re.S).group(1)))


def files(p):
    return sorted((f for f in os.listdir(BD) if re.match(p + r'-\d+\.ts$', f)), key=lambda f: int(f.split('-')[1].split('.')[0]))


traces = [t for f in files('traces') for t in load_ts(os.path.join(BD, f))]
vias = [v for f in files('vias') for v in load_ts(os.path.join(BD, f))]
pours = [p for f in files('pours') for p in load_ts(os.path.join(BD, f))]

cj = json.load(open(CJ))
parent = {}


def find(x):
    while parent.setdefault(x, x) != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


for st in (e for e in cj if e['type'] == 'source_trace'):
    ids = st.get('connected_source_port_ids', []) + st.get('connected_source_net_ids', [])
    for i in ids[1:]:
        parent[find(i)] = find(ids[0])
grp = {find(n['source_net_id']): n['name'] for n in cj if n['type'] == 'source_net'}
psrc = {p['pcb_port_id']: p['source_port_id'] for p in cj if p['type'] == 'pcb_port'}
sport = {p['source_port_id']: p for p in cj if p['type'] == 'source_port'}

# nodes: (net, layers, geom, kind, index)
nodes = []
for e in cj:
    if e['type'] == 'pcb_smtpad':
        sid = psrc.get(e.get('pcb_port_id'))
        n = grp.get(find(sid)) if sid else None
        if n is None and sid and '_internal' in (sport[sid].get('name') or ''):
            n = 'GND'
        if n is None:
            continue
        if e['shape'] == 'polygon':
            g = Polygon([(q['x'], q['y']) for q in e['points']])
        elif e['shape'] == 'circle':
            g = Point(e['x'], e['y']).buffer(e['radius'])
        else:
            g = box(e['x'] - e['width'] / 2, e['y'] - e['height'] / 2, e['x'] + e['width'] / 2, e['y'] + e['height'] / 2)
        nodes.append((n, [e['layer']], g, 'pad', None))
    elif e['type'] == 'pcb_plated_hole':
        sid = psrc.get(e.get('pcb_port_id'))
        n = grp.get(find(sid)) if sid else None
        if n:
            nodes.append((n, LAY, Point(e['x'], e['y']).buffer(e['outer_diameter'] / 2), 'pad', None))
run_node, via_node = {}, {}
for k, t in enumerate(traces):
    r = t['route']
    g = LineString([(p['x'], p['y']) for p in r]) if len({(p['x'], p['y']) for p in r}) > 1 else Point(r[0]['x'], r[0]['y'])
    run_node[k] = len(nodes)
    nodes.append((t['net'], [r[0]['layer']], g.buffer(max(p.get('width', 0.1) for p in r) / 2), 'run', k))
for k, v in enumerate(vias):
    via_node[k] = len(nodes)
    nodes.append((v['net'], LAY, Point(v['x'], v['y']).buffer(v['d'] / 2), 'via', k))
for k, q in enumerate(pours):
    nodes.append((q['net'], [q['layer']], Polygon([(p['x'], p['y']) for p in q['outline']]).buffer(0), 'pour', k))

adj = collections.defaultdict(set)
byl = collections.defaultdict(list)
for i, nd in enumerate(nodes):
    for L in nd[1]:
        byl[(nd[0], L)].append(i)
for key, idx in byl.items():
    gs = [nodes[i][2] for i in idx]
    tr = STRtree(gs)
    for a, i in enumerate(idx):
        for b in tr.query(gs[a].buffer(1e-3)):
            j = idx[b]
            if j != i and gs[a].distance(gs[b]) < 1e-3:
                adj[i].add(j)
                adj[j].add(i)
net_nodes = collections.defaultdict(list)
for i, nd in enumerate(nodes):
    net_nodes[nd[0]].append(i)
removed = set()


def pads_ok(net):
    """True if the net's pads all lie in one connected group of the remaining copper"""
    pads = [i for i in net_nodes[net] if nodes[i][3] == 'pad']
    if len(pads) < 2:
        return True
    seen = {pads[0]}
    stack = [pads[0]]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen and y not in removed:
                seen.add(y)
                stack.append(y)
    return all(p in seen for p in pads)


baseline = {n: pads_ok(n) for n in net_nodes}
print('nets already split before cleanup:', [n for n, ok in baseline.items() if not ok])


def end_touch(k, q):
    """does run k's end q touch a pad, via or another run of its net (not counting pours)"""
    P = Point(q['x'], q['y'])
    me = run_node[k]
    for j in adj[me]:
        if j in removed or nodes[j][3] == 'pour':
            continue
        if nodes[j][2].distance(P) < 1e-3:
            return True
    return False


changed = True
n_runs = n_vias = 0
while changed:
    changed = False
    # vias with no live trace on them
    for k, v in enumerate(vias):
        i = via_node[k]
        if i in removed:
            continue
        live = [j for j in adj[i] if j not in removed and nodes[j][3] in ('run', 'pad')]
        # a ground / power via joins the inner plane, so one trace on it is enough; a signal via
        # that joins fewer than two things is a dead end
        need = 1 if v['net'] in PLANE_NETS else 2
        if len(live) >= need:
            continue
        removed.add(i)
        if baseline[v['net']] and not pads_ok(v['net']):
            removed.discard(i)
            continue
        n_vias += 1
        changed = True
    # runs with a loose end
    for k, t in enumerate(traces):
        i = run_node[k]
        if i in removed:
            continue
        r = t['route']
        if end_touch(k, r[0]) and end_touch(k, r[-1]):
            continue
        removed.add(i)
        if baseline[t['net']] and not pads_ok(t['net']):
            removed.discard(i)
            continue
        n_runs += 1
        changed = True
# ground / power trace + via chains that touch no pad (stitching leftovers): drop whole chains
uf = {}
def f2(x):
    while uf.setdefault(x, x) != x:
        uf[x] = uf[uf[x]]; x = uf[x]
    return x
chain_items = [i for i in range(len(nodes)) if i not in removed and nodes[i][0] in PLANE_NETS and nodes[i][3] in ('run', 'via')]
cset = set(chain_items)
for i in chain_items:
    for j in adj[i]:
        if j in cset:
            uf[f2(i)] = f2(j)
chains = collections.defaultdict(list)
for i in chain_items:
    chains[f2(i)].append(i)
n_chain = 0
for root, items in chains.items():
    if len(items) < 2:
        continue                      # a lone via with traces is handled above; a lone trace too
    if any(nodes[j][3] == 'pad' for i in items for j in adj[i] if j not in removed):
        continue
    net = nodes[items[0]][0]
    removed.update(items)
    if baseline[net] and not pads_ok(net):
        removed.difference_update(items)
        continue
    n_chain += 1
    for i in items:
        if nodes[i][3] == 'via':
            n_vias += 1
        else:
            n_runs += 1
print(f'pad-less ground/power chains removed: {n_chain}')
print(f'removed {n_vias} vias and {n_runs} trace runs')
by_net = collections.Counter(nodes[i][0] for i in removed)
print('by net:', dict(by_net.most_common(12)))

traces = [t for k, t in enumerate(traces) if run_node[k] not in removed]
vias = [v for k, v in enumerate(vias) if via_node[k] not in removed]
for fn in os.listdir(BD):
    if re.match(r'(traces|vias|pours)-\d+\.ts$', fn) or fn == 'index.ts':
        os.remove(os.path.join(BD, fn))


def chunks(name, its, per):
    names = []
    for k in range(0, max(len(its), 1), per):
        fn = f'{name}-{k // per}'
        open(os.path.join(BD, fn + '.ts'), 'w').write('export default JSON.parse(' + json.dumps(json.dumps(its[k:k + per])) + ')\n')
        names.append(fn)
    return names


tn, vn, pn = chunks('traces', traces, 120), chunks('vias', vias, 1000), chunks('pours', pours, 20)
idx = [f'import {n.replace("-", "_")} from "./{n}"' for n in tn + vn + pn]
idx.append(f'const traces = [{", ".join("..." + n.replace("-", "_") for n in tn)}]')
idx.append(f'const vias = [{", ".join("..." + n.replace("-", "_") for n in vn)}]')
idx.append(f'const pours = [{", ".join("..." + n.replace("-", "_") for n in pn)}]')
idx.append('export default { traces, vias, pours }')
open(os.path.join(BD, 'index.ts'), 'w').write('\n'.join(idx) + '\n')
print(f'wrote {len(traces)} runs, {len(vias)} vias')
