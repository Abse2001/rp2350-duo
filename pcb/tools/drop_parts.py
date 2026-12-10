#!/usr/bin/env python3
"""Remove the copper of parts taken out of the design, then prune dead ends.

usage: python3 tools/drop_parts.py OLD.circuit.json NEW.circuit.json board-data
  OLD: build before the parts were removed (its pads tell where they were)
  NEW: build after (pads and nets as they are now; copper inside is ignored)

1. drops every saved trace run that ends on a pad of a part present in OLD but not in NEW;
2. drops all copper of nets that no longer reach any pad in NEW;
3. repeatedly drops signal-net runs with a free end and signal vias with < 2 connections
   (GND / V3V3 / GPU_3V3 copper is left alone, and an end inside a same-net pour counts as connected);
4. writes board-data/ back. Pours are kept as they are (a removed part leaves an empty area).
Check the result with tools/verify.py after a rebuild: it reports any net this split.
"""
import json, os, re, sys, collections
from shapely.geometry import Point, LineString, box, Polygon

OLD, NEW, BD = sys.argv[1:4]
PLANE = {'GND', 'V3V3', 'GPU_3V3'}


def load_ts(fn):
    s = open(fn).read()
    return json.loads(json.loads(re.match(r'export default JSON.parse\((.*)\)\n?$', s, re.S).group(1)))


def files(prefix):
    return sorted((f for f in os.listdir(BD) if re.match(prefix + r'-\d+\.ts$', f)), key=lambda f: int(f.split('-')[1].split('.')[0]))


traces = [t for f in files('traces') for t in load_ts(os.path.join(BD, f))]
vias = [v for f in files('vias') for v in load_ts(os.path.join(BD, f))]
pours = [p for f in files('pours') for p in load_ts(os.path.join(BD, f))]


def pads_of(path):
    cj = json.load(open(path))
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
    comp = {c['source_component_id']: c['name'] for c in cj if c['type'] == 'source_component'}
    pcomp = {c['pcb_component_id']: comp.get(c['source_component_id']) for c in cj if c['type'] == 'pcb_component'}
    out = []
    for e in cj:
        if e['type'] == 'pcb_smtpad':
            if e['shape'] == 'polygon':
                g = Polygon([(q['x'], q['y']) for q in e['points']])
            elif e['shape'] == 'circle':
                g = Point(e['x'], e['y']).buffer(e['radius'])
            else:
                g = box(e['x'] - e['width'] / 2, e['y'] - e['height'] / 2, e['x'] + e['width'] / 2, e['y'] + e['height'] / 2)
            layers = [e['layer']]
        elif e['type'] == 'pcb_plated_hole':
            g = Point(e['x'], e['y']).buffer(e['outer_diameter'] / 2)
            layers = e['layers']
        else:
            continue
        sp = psrc.get(e.get('pcb_port_id'))
        out.append(dict(comp=pcomp.get(e.get('pcb_component_id')), net=grp.get(find(sp)) if sp else None, g=g, layers=layers))
    return out


old_pads, new_pads = pads_of(OLD), pads_of(NEW)
gone = {p['comp'] for p in old_pads} - {p['comp'] for p in new_pads}
print('removed parts:', sorted(gone))
gone_pads = [p for p in old_pads if p['comp'] in gone]
live_nets = {p['net'] for p in new_pads if p['net']}


def on_gone(q):
    P = Point(q['x'], q['y'])
    return any(q['layer'] in p['layers'] and p['g'].buffer(1e-3).contains(P) for p in gone_pads)


n0t, n0v = len(traces), len(vias)
traces = [t for t in traces if t['net'] in live_nets and not (on_gone(t['route'][0]) or on_gone(t['route'][-1]))]
vias = [v for v in vias if v['net'] in live_nets]
print(f'step 1-2: removed {n0t - len(traces)} runs, {n0v - len(vias)} vias')

pour_geo = collections.defaultdict(list)
for q in pours:
    pour_geo[(q['net'], q['layer'])].append(Polygon([(p['x'], p['y']) for p in q['outline']]).buffer(0))
pads_by_net = collections.defaultdict(list)
for p in new_pads:
    pads_by_net[p['net']].append(p)


def end_ok(q, net, k, runs):
    x, y, L = q['x'], q['y'], q['layer']
    P = Point(x, y)
    if any(L in p['layers'] and p['g'].buffer(1e-3).contains(P) for p in pads_by_net[net]):
        return True
    if any((v['x'] - x) ** 2 + (v['y'] - y) ** 2 < (v['d'] / 2) ** 2 for v in vias if v['net'] == net):
        return True
    if any(g.contains(P) for g in pour_geo.get((net, L), [])):
        return True
    for j, t in runs:
        if j == k or t['route'][0]['layer'] != L:
            continue
        r = t['route']
        for a, b in zip(r, r[1:]):
            if LineString([(a['x'], a['y']), (b['x'], b['y'])]).distance(P) < 1e-3:
                return True
    return False


pr_t = pr_v = 0
changed = True
while changed:
    changed = False
    by_net = collections.defaultdict(list)
    for k, t in enumerate(traces):
        by_net[t['net']].append((k, t))
    drop = {k for k, t in enumerate(traces) if t['net'] not in PLANE and
            not (end_ok(t['route'][0], t['net'], k, by_net[t['net']]) and end_ok(t['route'][-1], t['net'], k, by_net[t['net']]))}
    if drop:
        traces = [t for k, t in enumerate(traces) if k not in drop]
        pr_t += len(drop)
        changed = True
    keep = []
    for v in vias:
        if v['net'] in PLANE:
            keep.append(v)
            continue
        P = Point(v['x'], v['y'])
        deg = sum(1 for t in traces if t['net'] == v['net'] for q in (t['route'][0], t['route'][-1]) if (q['x'] - v['x']) ** 2 + (q['y'] - v['y']) ** 2 < (v['d'] / 2) ** 2)
        deg += sum(1 for p in pads_by_net[v['net']] if p['g'].intersects(P.buffer(v['d'] / 2)))
        deg += sum(1 for L in ('top', 'inner1', 'inner2', 'bottom') for g in pour_geo.get((v['net'], L), []) if g.contains(P))
        if deg >= 2:
            keep.append(v)
        else:
            pr_v += 1
            changed = True
    vias = keep
print(f'step 3: pruned {pr_t} dead-end runs, {pr_v} vias')

for f in os.listdir(BD):
    if re.match(r'(traces|vias|pours)-\d+\.ts$', f) or f == 'index.ts':
        os.remove(os.path.join(BD, f))


def chunks(name, items, per):
    names = []
    for k in range(0, max(len(items), 1), per):
        fn = f'{name}-{k // per}'
        open(os.path.join(BD, fn + '.ts'), 'w').write('export default JSON.parse(' + json.dumps(json.dumps(items[k:k + per])) + ')\n')
        names.append(fn)
    return names


tn, vn, pn = chunks('traces', traces, 120), chunks('vias', vias, 1000), chunks('pours', pours, 20)
idx = [f'import {n.replace("-", "_")} from "./{n}"' for n in tn + vn + pn]
idx.append(f'const traces = [{", ".join("..." + n.replace("-", "_") for n in tn)}]')
idx.append(f'const vias = [{", ".join("..." + n.replace("-", "_") for n in vn)}]')
idx.append(f'const pours = [{", ".join("..." + n.replace("-", "_") for n in pn)}]')
idx.append('export default { traces, vias, pours }')
open(os.path.join(BD, 'index.ts'), 'w').write('\n'.join(idx) + '\n')
print(f'wrote {len(traces)} runs, {len(vias)} vias, {len(pours)} pours')
