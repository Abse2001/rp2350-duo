"""Add a 'gndfix' net to a full maze input: it owns the isolated GND pads reported by
verify.py (plus their fanout copper) and, for each, the nearest GND pad of the main piece.
The finisher can then connect them while pushing other nets aside.

Usage: python3 tools/gndfix_prep.py route/maze_in.txt route/fanout_paths.json out/verify.json \
           out/routed.circuit.json route/maze_in_fix.txt
"""
import json, math, os, sys

base, fanf, ver, cjf, dest = sys.argv[1:6]
lines = open(base).read().split('\n')
cj = json.load(open(cjf))
pad = {e['pcb_port_id']: e for e in cj if e['type'] == 'pcb_smtpad' and e.get('pcb_port_id')}
LM = {'top': 1, 'bottom': 8}
v = json.load(open(ver))
pieces = next(ps for n, ps in v['open_ports'] if n == 'GND')
main = [pad[p] for p in pieces[0] if p in pad]
iso = [pad[p] for piece in pieces[1:] for p in piece if p in pad]
pairs = []
used = set()
for q in iso:
    m = min((m for m in main if m['pcb_port_id'] not in used), key=lambda m: math.hypot(m['x'] - q['x'], m['y'] - q['y']))
    used.add(m['pcb_port_id'])
    pairs.append((q, m))
own = [x for pr in pairs for x in pr]
own_ports = {p['pcb_port_id'] for p in own}
fan = json.load(open(fanf))
own_geom = []
for f in fan:
    if f.get('port') in own_ports:
        for r in f['route']:
            own_geom.append((r['x'], r['y']))

net_names = [l.split()[1] for l in lines if l.startswith('NET ')]
NEW = len(net_names)

geom_of = {}
for f in fan:
    if f.get('port') in own_ports:
        geom_of.setdefault(f['port'], []).extend((r['x'], r['y']) for r in f['route'])
def owner(x, y, tol=0.02):
    for k, (q, m) in enumerate(pairs):
        for p in ((q,) if os.environ.get('SINGLE') else (q, m)):
            if abs(x - p['x']) < tol and abs(y - p['y']) < tol:
                return NEW + k
            if any(abs(x - gx) < tol and abs(y - gy) < tol for gx, gy in geom_of.get(p['pcb_port_id'], [])):
                return NEW + k
    return None

out = []
for l in lines:
    t = l.split()
    if not t:
        continue
    if t[0] == 'NETS':
        out.append(f'NETS {NEW + len(pairs)}')
        continue
    if t[0] == 'OBST':
        # append the new net's definition right before the obstacle section
        for k, (q, m) in enumerate(pairs):
            if os.environ.get('SINGLE'):          # reach the main GND pour (goal cells) from the isolated pad
                out.append(f'NET gndfix{k} 0.1 1')
                out.append(f"P {q['x']:.5f} {q['y']:.5f} {LM[q['layer']]}")
            else:
                out.append(f'NET gndfix{k} 0.1 2')
                out += [f"P {p['x']:.5f} {p['y']:.5f} {LM[p['layer']]}" for p in (m, q)]
        out.append(l)
        continue
    if t[0] == 'O' and owner(float(t[2]), float(t[3])) is not None:
        t[7] = str(owner(float(t[2]), float(t[3])))
        out.append(' '.join(t))
        continue
    if t[0] == 'S' and (owner(float(t[1]), float(t[2])) is not None or owner(float(t[3]), float(t[4])) is not None):
        t[7] = str(owner(float(t[1]), float(t[2])) if owner(float(t[1]), float(t[2])) is not None else owner(float(t[3]), float(t[4])))
        out.append(' '.join(t))
        continue
    out.append(l)
open(dest, 'w').write('\n'.join(out) + '\n')
print('gndfix pairs:', [((round(q['x'], 2), round(q['y'], 2)), (round(m['x'], 2), round(m['y'], 2))) for q, m in pairs])
