"""Merge fanout paths and autorouter traces into tscircuit pcbTracePaths (route/paths.json).

Each saved path must name a PCB port (".Comp > .Pin") and start at it or join saved
copper already connected to it.

Usage: python3 tools/merge_paths.py route/srj.json route/srj_fan.json route/fanout_paths.json route/out.json route/paths.json
"""
import json, math, sys

srj0 = json.load(open(sys.argv[1]))
srjf = json.load(open(sys.argv[2]))
fan = json.load(open(sys.argv[3]))
out = json.load(open(sys.argv[4]))
dest = sys.argv[5]

sel_of_port = {}
pos_of_port = {}
for c in srj0['connections']:
    for p in c['pointsToConnect']:
        if p.get('pcb_port_id'):
            pos_of_port[p['pcb_port_id']] = (p['x'], p['y'])
        if p.get('pcb_port_id') and p.get('port_selector'):
            comp, pin = p['port_selector'].split('.', 1)
            sel_of_port[p['pcb_port_id']] = f'.{comp} > .{pin}'
points = {c['name']: c['pointsToConnect'] for c in srjf['connections']}

paths = []
missing = 0
for f in fan:
    sel = sel_of_port.get(f.get('port'))
    if not sel:
        missing += 1
        continue
    route = list(f['route'])
    px, py = pos_of_port[f['port']]
    first = route[0]
    if first['route_type'] == 'wire' and math.hypot(first['x'] - px, first['y'] - py) > 1e-3:
        route.insert(0, dict(route_type='wire', x=round(px, 4), y=round(py, 4), width=first['width'], layer=first['layer']))
    paths.append(dict(connection=sel, route=route))


def base(name):
    return name.split('_mst')[0] if '_mst' in name else name


unanchored = 0
for t in out.get('traces', []):
    route = t['route']
    if not route:
        continue
    cname = base(t.get('connection_name') or '')
    ends = [route[0], route[-1]]
    sel = None
    for e in ends:
        for p in points.get(cname, []):
            if p.get('pcb_port_id') and math.hypot(p['x'] - e['x'], p['y'] - e['y']) < 0.06:
                sel = sel_of_port.get(p['pcb_port_id'])
                if sel:
                    break
        if sel:
            break
    if not sel:
        # fall back to any port of the connection (the trace then joins saved copper)
        for p in points.get(cname, []):
            if p.get('pcb_port_id') in sel_of_port:
                sel = sel_of_port[p['pcb_port_id']]
                break
        unanchored += 1
    if not sel:
        continue
    clean = []
    for pt in route:
        if pt['route_type'] == 'wire':
            clean.append(dict(route_type='wire', x=round(pt['x'], 4), y=round(pt['y'], 4), width=round(pt.get('width', 0.127), 4), layer=pt['layer']))
        elif pt['route_type'] == 'via':
            clean.append(dict(route_type='via', x=round(pt['x'], 4), y=round(pt['y'], 4), from_layer=pt['from_layer'], to_layer=pt['to_layer']))
    paths.append(dict(connection=sel, route=clean))

json.dump(paths, open(dest, 'w'))
print(f'{len(paths)} saved paths ({len(fan)} fanout, {len(out.get("traces", []))} routed); '
      f'fanout without port: {missing}; routed traces anchored by fallback: {unanchored}')
