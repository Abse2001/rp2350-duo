#!/usr/bin/env python3
"""Clear saved copper that clashes with new or moved parts, or lies in a keep-out.

usage: KEEPOUT=x0,y0,x1,y1 python3 tools/clear_new.py NEW.circuit.json board-data REF [REF ...]
Drops every trace run that comes within 0.1 mm of a pad of another net of the named parts, every
via within 0.1 mm of any of their pads, and every run / via touching the keep-out (all layers).
"""
import json, os, re, sys
from shapely.geometry import Point, LineString, box, Polygon
sys.path.insert(0, os.path.dirname(__file__))
CJ, BD, REFS = sys.argv[1], sys.argv[2], set(sys.argv[3:])
CLR = 0.1
KO = box(*map(float, os.environ['KEEPOUT'].split(','))) if os.environ.get('KEEPOUT') else None
def load_ts(fn):
    s = open(fn).read()
    return json.loads(json.loads(re.match(r'export default JSON.parse\((.*)\)\n?$', s, re.S).group(1)))
def files(prefix):
    return sorted((f for f in os.listdir(BD) if re.match(prefix + r'-\d+\.ts$', f)), key=lambda f: int(f.split('-')[1].split('.')[0]))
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
comp = {c['source_component_id']: c['name'] for c in cj if c['type'] == 'source_component'}
pcomp = {c['pcb_component_id']: comp.get(c['source_component_id']) for c in cj if c['type'] == 'pcb_component'}
pads = []
for e in cj:
    if e['type'] != 'pcb_smtpad' or pcomp.get(e.get('pcb_component_id')) not in REFS:
        continue
    if e['shape'] == 'polygon':
        g = Polygon([(q['x'], q['y']) for q in e['points']])
    elif e['shape'] == 'circle':
        g = Point(e['x'], e['y']).buffer(e['radius'])
    else:
        g = box(e['x'] - e['width'] / 2, e['y'] - e['height'] / 2, e['x'] + e['width'] / 2, e['y'] + e['height'] / 2)
    sp = psrc.get(e.get('pcb_port_id'))
    pads.append((e['layer'], grp.get(find(sp)) if sp else None, g))
print(len(pads), 'pads of', sorted(REFS))
keep, drop = [], 0
for t in traces:
    r = t['route']
    segs = [(LineString([(a['x'], a['y']), (b['x'], b['y'])]) if (a['x'], a['y']) != (b['x'], b['y']) else Point(a['x'], a['y'])).buffer(b.get('width', 0.1) / 2) for a, b in zip(r, r[1:])]
    L = r[0]['layer']
    bad = any(KO is not None and g.intersects(KO) for g in segs)
    bad = bad or any(pl == L and (pn != t['net'] or pn is None) and g.distance(pg) < CLR - 1e-4 for g in segs for pl, pn, pg in pads)
    if bad:
        drop += 1
    else:
        keep.append(t)
vk = []
for v in vias:
    g = Point(v['x'], v['y']).buffer(v['d'] / 2)
    if (KO is not None and g.intersects(KO)) or any(g.distance(pg) < CLR - 1e-4 for pl, pn, pg in pads):
        continue
    vk.append(v)
print(f'dropped {drop} runs, {len(vias) - len(vk)} vias')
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
tn, vn, pn = chunks('traces', keep, 120), chunks('vias', vk, 1000), chunks('pours', pours, 20)
idx = [f'import {n.replace("-", "_")} from "./{n}"' for n in tn + vn + pn]
idx.append(f'const traces = [{", ".join("..." + n.replace("-", "_") for n in tn)}]')
idx.append(f'const vias = [{", ".join("..." + n.replace("-", "_") for n in vn)}]')
idx.append(f'const pours = [{", ".join("..." + n.replace("-", "_") for n in pn)}]')
idx.append('export default { traces, vias, pours }')
open(os.path.join(BD, 'index.ts'), 'w').write('\n'.join(idx) + '\n')
