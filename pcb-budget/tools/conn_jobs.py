#!/usr/bin/env python3
"""Connectivity of saved copper + pads: drop floating fragments, then write re-join jobs for tools/rejoin.py.

usage: python3 tools/conn_jobs.py built.circuit.json board-data jobs.json [PLANE_NETS=GND,V3V3]
- every connected group of a signal net's copper that holds no pad is deleted (board-data rewritten);
- every signal net whose pads fall into >1 group gets one job per extra group: from a pad of that group
  to sampled points of the largest group ({"net", "a", "goals"});
- every pad of a plane net (GND, V3V3) that is not on copper reaching a via / through hole gets a plane job.
"""
import json, os, re, sys, collections
from shapely.geometry import Point, LineString, box, Polygon
from shapely.strtree import STRtree
CJ, BD, OUT = sys.argv[1:4]
PLANES = {'GND': 'inner1', 'V3V3': 'inner2'}
LAY = ['top', 'inner1', 'inner2', 'bottom']
def load_ts(fn):
    s = open(fn).read(); return json.loads(json.loads(re.match(r'export default JSON.parse\((.*)\)\n?$', s, re.S).group(1)))
def files(p):
    return sorted((f for f in os.listdir(BD) if re.match(p + r'-\d+\.ts$', f)), key=lambda f: int(f.split('-')[1].split('.')[0]))
traces = [t for f in files('traces') for t in load_ts(os.path.join(BD, f))]
vias = [v for f in files('vias') for v in load_ts(os.path.join(BD, f))]
pours = [p for f in files('pours') for p in load_ts(os.path.join(BD, f))]
cj = json.load(open(CJ))
parent = {}
def find(x):
    while parent.setdefault(x, x) != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
for st in (e for e in cj if e['type'] == 'source_trace'):
    ids = st.get('connected_source_port_ids', []) + st.get('connected_source_net_ids', [])
    for i in ids[1:]:
        parent[find(i)] = find(ids[0])
grp = {find(n['source_net_id']): n['name'] for n in cj if n['type'] == 'source_net'}
psrc = {p['pcb_port_id']: p['source_port_id'] for p in cj if p['type'] == 'pcb_port'}
sport = {p['source_port_id']: p for p in cj if p['type'] == 'source_port'}
items = []   # (net, layers, geom, kind, ref)
for e in cj:
    if e['type'] == 'pcb_smtpad':
        sid = psrc.get(e.get('pcb_port_id'))
        n = grp.get(find(sid)) if sid else None
        if n is None and sid and '_internal' in (sport[sid].get('name') or ''):
            n = 'GND'
        if n is None:
            continue
        if e['shape'] == 'polygon':
            g = Polygon([(q['x'], q['y']) for q in e['points']]); c = g.representative_point(); x, y = c.x, c.y
        elif e['shape'] == 'circle':
            g = Point(e['x'], e['y']).buffer(e['radius']); x, y = e['x'], e['y']
        else:
            g = box(e['x'] - e['width'] / 2, e['y'] - e['height'] / 2, e['x'] + e['width'] / 2, e['y'] + e['height'] / 2); x, y = e['x'], e['y']
        items.append((n, [e['layer']], g, 'pad', (round(x, 4), round(y, 4), e['layer'])))
    elif e['type'] == 'pcb_plated_hole':
        sid = psrc.get(e.get('pcb_port_id'))
        n = grp.get(find(sid)) if sid else None
        if n:
            items.append((n, LAY, Point(e['x'], e['y']).buffer(e['outer_diameter'] / 2), 'hole', None))
for k, t in enumerate(traces):
    r = t['route']
    g = LineString([(p['x'], p['y']) for p in r]) if len(r) > 1 else Point(r[0]['x'], r[0]['y'])
    items.append((t['net'], [r[0]['layer']], g.buffer(max(p.get('width', 0.1) for p in r) / 2), 'run', k))
for k, v in enumerate(vias):
    items.append((v['net'], LAY, Point(v['x'], v['y']).buffer(v['d'] / 2), 'via', k))
uf = list(range(len(items)))
def f(x):
    while uf[x] != x:
        uf[x] = uf[uf[x]]; x = uf[x]
    return x
byl = collections.defaultdict(list)
for i, it in enumerate(items):
    for L in it[1]:
        byl[(it[0], L)].append(i)
for key, idx in byl.items():
    gs = [items[i][2] for i in idx]
    tr = STRtree(gs)
    for a, i in enumerate(idx):
        for b in tr.query(gs[a].buffer(1e-3)):
            j = idx[b]
            if j != i and gs[a].distance(gs[b]) < 1e-3:
                uf[f(i)] = f(j)
groups = collections.defaultdict(list)
for i in range(len(items)):
    groups[f(i)].append(i)
drop_runs, drop_vias = set(), set()
jobs, plane_jobs = [], []
by_net = collections.defaultdict(list)
for root, idx in groups.items():
    by_net[items[idx[0]][0]].append(idx)
for net, gl in by_net.items():
    if net in PLANES:
        for idx in gl:
            if any(items[i][3] in ('via', 'hole') for i in idx):
                continue
            for i in idx:
                if items[i][3] == 'pad':
                    plane_jobs.append({'net': net, 'a': list(items[i][4]), 'plane': PLANES[net]})
        continue
    padded = [idx for idx in gl if any(items[i][3] in ('pad', 'hole') for i in idx)]
    for idx in gl:
        if idx not in padded:
            for i in idx:
                (drop_runs if items[i][3] == 'run' else drop_vias).add(items[i][4])
    if len(padded) < 2:
        continue
    main = max(padded, key=lambda idx: (sum(items[i][3] == 'pad' for i in idx), len(idx)))
    goals = []
    for i in main:
        kind, ref = items[i][3], items[i][4]
        if kind == 'pad':
            goals.append(list(ref))
        elif kind == 'via':
            v = vias[ref]; goals += [[v['x'], v['y'], 'top'], [v['x'], v['y'], 'bottom']]
        elif kind == 'run':
            r = traces[ref]['route']
            for a, b in zip(r, r[1:]):
                ln = LineString([(a['x'], a['y']), (b['x'], b['y'])])
                for s in range(int(ln.length / 0.1) + 1):
                    p = ln.interpolate(s * 0.1); goals.append([round(p.x, 4), round(p.y, 4), a['layer']])
    for idx in padded:
        if idx is main:
            continue
        # start from the point of this group nearest the main group (a pad, a via end or a trace sample)
        cand = []
        for i in idx:
            kind, ref = items[i][3], items[i][4]
            if kind == 'pad':
                cand.append(list(ref))
            elif kind == 'via':
                v = vias[ref]; cand += [[v['x'], v['y'], 'top'], [v['x'], v['y'], 'bottom']]
            elif kind == 'run':
                r = traces[ref]['route']
                cand += [[r[0]['x'], r[0]['y'], r[0]['layer']], [r[-1]['x'], r[-1]['y'], r[-1]['layer']]]
        import math
        start = min(cand, key=lambda c: min(math.hypot(c[0] - g[0], c[1] - g[1]) for g in goals[::3] or goals))
        jobs.append({'net': net, 'a': list(start), 'goals': goals})
print(f'floating fragments removed: {len(drop_runs)} runs, {len(drop_vias)} vias')
print('signal re-joins:', collections.Counter(j['net'] for j in jobs))
print('plane jobs:', collections.Counter(j['net'] for j in plane_jobs))
traces = [t for k, t in enumerate(traces) if k not in drop_runs]
vias = [v for k, v in enumerate(vias) if k not in drop_vias]
order = os.environ.get('ORDER', '').split(',')
jobs.sort(key=lambda j: order.index(j['net']) if j['net'] in order else len(order))
json.dump(jobs + plane_jobs, open(OUT, 'w'))
for fn in os.listdir(BD):
    if re.match(r'(traces|vias|pours)-\d+\.ts$', fn) or fn == 'index.ts':
        os.remove(os.path.join(BD, fn))
def chunks(name, its, per):
    names = []
    for k in range(0, max(len(its), 1), per):
        fn = f'{name}-{k // per}'
        open(os.path.join(BD, fn + '.ts'), 'w').write('export default JSON.parse(' + json.dumps(json.dumps(its[k:k + per])) + ')\n'); names.append(fn)
    return names
tn, vn, pn = chunks('traces', traces, 120), chunks('vias', vias, 1000), chunks('pours', pours, 20)
idx = [f'import {n.replace("-", "_")} from "./{n}"' for n in tn + vn + pn]
idx.append(f'const traces = [{", ".join("..." + n.replace("-", "_") for n in tn)}]')
idx.append(f'const vias = [{", ".join("..." + n.replace("-", "_") for n in vn)}]')
idx.append(f'const pours = [{", ".join("..." + n.replace("-", "_") for n in pn)}]')
idx.append('export default { traces, vias, pours }')
open(os.path.join(BD, 'index.ts'), 'w').write('\n'.join(idx) + '\n')
