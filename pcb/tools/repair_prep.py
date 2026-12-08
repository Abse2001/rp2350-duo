"""Build a maze input that reconnects split nets (verify.py open_ports) on top/bottom only.

All routed copper of the snapshot becomes fixed obstacles; each open net becomes one
multi-terminal net whose terminals are one pad from every isolated piece.

Usage: python3 tools/repair_prep.py route/maze_in9.txt route/snapshot.txt out/verify.json \
           out/routed.circuit.json route/repair_in.txt [width]
"""
import json, math, os, sys

base, snap, ver, cjf, dest = sys.argv[1:6]
W = float(sys.argv[6]) if len(sys.argv) > 6 else 0.15
LM = {'top': 1, 'inner1': 2, 'inner2': 4, 'bottom': 8}
RM = {0: 1, 1: 4, 2: 8, 3: 2}

lines = open(base).read().split('\n')
old_names = [l.split()[1] for l in lines if l.startswith('NET ')]
name_of_label = {}
cj = json.load(open(cjf))
src_net_name = {e['source_net_id']: e['name'] for e in cj if e['type'] == 'source_net'}
# map display net names (GND, V3V3 …) back to router connection names (source_net_X)
for e in cj:
    if e['type'] == 'source_net':
        name_of_label[e['name']] = e['source_net_id']
pad = {}
for e in cj:
    if e['type'] == 'pcb_smtpad' and e.get('pcb_port_id'):
        pad[e['pcb_port_id']] = e
v = json.load(open(ver))

repair = []    # (conn name, width, [(x,y,mask)])
for label, pieces in v['open_ports']:
    conn = name_of_label.get(label)
    if conn is None or conn not in old_names:
        # nets without a source_net name (two-pin source traces): find by membership
        continue
    def pos(pid):
        p = pad[pid]
        return (p['x'], p['y'], LM[p['layer']])
    main = [pos(p) for p in pieces[0] if p in pad]
    pts = []
    for piece in pieces[1:]:
        cand = [pos(p) for p in piece if p in pad]
        if not cand:
            continue
        best = min(cand, key=lambda c: min(math.hypot(c[0] - m[0], c[1] - m[1]) for m in main))
        pts.append(best)
    if not pts or not main:
        continue
    anchor = min(main, key=lambda m: min(math.hypot(c[0] - m[0], c[1] - m[1]) for c in pts))
    w = W if label in ('GND', 'V3V3', 'GPU_3V3', 'V1V8', 'VIN5', 'ESP_3V3') else 0.1
    repair.append((conn, w, [anchor] + pts))
new_idx = {c: i for i, (c, _, _) in enumerate(repair)}
remap = {i: new_idx.get(n, -1) for i, n in enumerate(old_names)}

out = []
i = 0
while i < len(lines):
    l = lines[i]
    t = l.split()
    if not t:
        i += 1
        continue
    if t[0] == 'BOUNDS':
        out.append(l)
    elif t[0] == 'NETS':
        out.append(f'NETS {len(repair)}')
        for c, w, pts in repair:
            out.append(f'NET {c} {w} {len(pts)}')
            out += [f'P {x:.5f} {y:.5f} {m}' for x, y, m in pts]
    elif t[0] in ('NET', 'P'):
        pass
    elif t[0] == 'O':
        t[7] = str(remap.get(int(t[7]), -1)) if int(t[7]) >= 0 else t[7]
        out.append(' '.join(t))
    elif t[0] == 'S':
        t[7] = str(remap.get(int(t[7]), -1)) if int(t[7]) >= 0 else t[7]
        out.append(' '.join(t))
    elif t[0] in ('OBST', 'SEGS', 'FORBID', 'PLANES', 'PL', 'R', 'F'):
        out.append(l)
    i += 1

# routed copper of the snapshot as fixed obstacles
segs, vias = [], []
sl = open(snap).read().split('\n')
k = 0
while k < len(sl):
    t = sl[k].split(); k += 1
    if not t or t[0] != 'NET':
        continue
    name, ok, w, npaths = t[1], int(t[2]), float(t[3]), int(t[4])
    if not ok:
        continue
    nid = new_idx.get(name, -1)
    for _ in range(npaths):
        h = sl[k].split(); k += 1
        pts = []
        for _ in range(int(h[1])):
            r, x, y = sl[k].split(); k += 1
            pts.append((int(r), float(x), float(y)))
        for a, b in zip(pts, pts[1:]):
            if a[0] == b[0]:
                segs.append(f'S {a[1]:.4f} {a[2]:.4f} {b[1]:.4f} {b[2]:.4f} {w:.4f} {RM[a[0]]} {nid}')
            else:
                vias.append(f'O 1 {a[1]:.4f} {a[2]:.4f} 0.45 0.45 15 {nid} 0')

# assemble: counts must match the sections
res = []
for l in out:
    t = l.split()
    if t[0] == 'OBST':
        n_obs = sum(1 for x in out if x.startswith('O ')) + len(vias)
        res.append(f'OBST {n_obs}')
        res += [x for x in out if x.startswith('O ')] + vias
    elif t[0] == 'FORBID':
        if os.environ.get('REPAIR_INNER2'):
            res.append('FORBID 0')
        else:
            res.append('FORBID 1')
            res.append('F 0 0 60 45 4')          # no inner2 for repairs: keep the planes whole
    elif t[0] == 'SEGS':
        res.append(f'SEGS {sum(1 for x in out if x.startswith("S ")) + len(segs)}')
        res += [x for x in out if x.startswith('S ')] + segs
    elif t[0] == 'PLANES':
        res.append('PLANES 0')
    elif t[0] in ('O', 'S', 'F', 'PL', 'R'):
        continue
    else:
        res.append(l)
open(dest, 'w').write('\n'.join(res) + '\n')
print('repair nets:', [(c, len(p)) for c, _, p in repair])
