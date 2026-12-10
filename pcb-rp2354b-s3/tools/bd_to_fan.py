#!/usr/bin/env python3
"""board-data/ -> fanout-paths JSON for tools/inject*.ts (connection = source_net_id of the built circuit).
usage: python3 tools/bd_to_fan.py built.circuit.json board-data out.json"""
import json, os, re, sys
cj, bd, out = sys.argv[1:4]
nid = {e['name']: e['source_net_id'] for e in json.load(open(cj)) if e['type'] == 'source_net'}
def load(prefix):
    o = []
    for f in os.listdir(bd):
        if re.match(prefix + r'-\d+\.ts$', f):
            s = open(os.path.join(bd, f)).read()
            o += json.loads(json.loads(re.match(r'export default JSON.parse\((.*)\)\n?$', s, re.S).group(1)))
    return o
fan = []
for t in load('traces'):
    fan.append(dict(connection=nid[t['net']], route=[dict(p, route_type='wire') for p in t['route']]))
for v in load('vias'):
    fan.append(dict(connection=nid[v['net']], route=[dict(route_type='via', x=v['x'], y=v['y'], from_layer='top', to_layer='bottom')]))
json.dump(fan, open(out, 'w'))
print(len(fan), 'items')
