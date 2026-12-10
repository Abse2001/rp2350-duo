#!/usr/bin/env python3
"""Compare copper geometry (pads, holes, traces, vias, pours) and pad nets between two circuit.json files."""
import json, sys
from collections import Counter

def load(p):
    cj = json.load(open(p))
    by = {e.get('pcb_component_id'): e for e in cj if e['type'] == 'pcb_component'}
    src = {e['source_component_id']: e['name'] for e in cj if e['type'] == 'source_component'}
    pads = Counter()
    for e in cj:
        if e['type'] == 'pcb_smtpad':
            c = by.get(e.get('pcb_component_id'))
            name = src.get(c['source_component_id']) if c else None
            pads[(name, e['layer'], round(e.get('x', 0), 3), round(e.get('y', 0), 3),
                  round(e.get('width', e.get('radius', 0) or 0), 3), round(e.get('height', 0) or 0, 3))] += 1
        elif e['type'] == 'pcb_plated_hole':
            pads[('hole', round(e['x'], 3), round(e['y'], 3))] += 1
    cnt = Counter(e['type'] for e in cj if e['type'] in ('pcb_trace', 'pcb_via', 'pcb_copper_pour'))
    segs = sum(len(e.get('route', [])) for e in cj if e['type'] == 'pcb_trace')
    return pads, cnt, segs

a, ca, sa = load(sys.argv[1]); b, cb, sb = load(sys.argv[2])
print('pads/holes:', sum(a.values()), 'vs', sum(b.values()))
print('copper elements:', dict(ca), 'vs', dict(cb), '| route points', sa, 'vs', sb)
d1 = a - b; d2 = b - a
print('only in old:', sum(d1.values()), 'only in new:', sum(d2.values()))
for k in list(d1)[:10]: print('  old', k)
for k in list(d2)[:10]: print('  new', k)
sys.exit(1 if d1 or d2 or ca != cb else 0)
