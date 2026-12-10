#!/usr/bin/env python3
"""Check (and optionally fix) the JLC pick-and-place file against JLC's own footprints.

usage: python3 tools/cpl_check.py dist/index/circuit.json fab/cpl.csv [--write fixed_cpl.csv]

JLC places each part with the EasyEDA footprint of its LCSC number: CPL rotation 0 is that
footprint's own orientation and the CPL position is its origin. For every placed part this script
fetches that footprint (easyeda.com component API, cached in tools/.easyeda_cache/), fits it onto our
pads (4 rotations; mirrored for bottom-side parts; pin numbers used where they match, else nearest
pads), and reports the rotation and position JLC needs next to what the CPL file says.

Rotation convention: angles are counter-clockwise as seen from the top. A bottom part is the
footprint mirrored left-right and then rotated by that angle.
"""
import csv, json, math, os, sys, subprocess, re
import numpy as np

CJ, CPL = sys.argv[1], sys.argv[2]
OUT = sys.argv[sys.argv.index('--write') + 1] if '--write' in sys.argv else None
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.easyeda_cache')
os.makedirs(CACHE, exist_ok=True)
U = 0.254   # EasyEDA canvas unit (10 mil) in mm


def easyeda(lcsc):
    fn = os.path.join(CACHE, lcsc + '.json')
    if not os.path.exists(fn):
        r = subprocess.run(['curl', '-sS', '-m', '40', f'https://easyeda.com/api/products/{lcsc}/components?version=6.4.19.5'],
                           capture_output=True, text=True)
        open(fn, 'w').write(r.stdout)
    d = json.load(open(fn))['result']
    ds = d['packageDetail']['dataStr']
    ox, oy = float(ds['head']['x']), float(ds['head']['y'])
    pads = []
    for s in ds['shape']:
        if not s.startswith('PAD~'):
            continue
        f = s.split('~')
        x, y, num = float(f[2]), float(f[3]), f[8]
        pads.append((num, (x - ox) * U, -(y - oy) * U))     # mm, y up
    return d['packageDetail']['title'], pads


cj = json.load(open(CJ))
src = {e['source_component_id']: e for e in cj if e['type'] == 'source_component'}
pcomp = {e['pcb_component_id']: e for e in cj if e['type'] == 'pcb_component'}
name_of = {pid: src[c['source_component_id']]['name'] for pid, c in pcomp.items() if c['source_component_id'] in src}
port = {p['pcb_port_id']: p for p in cj if p['type'] == 'pcb_port'}
sport = {p['source_port_id']: p for p in cj if p['type'] == 'source_port'}
ours = {}
for e in cj:
    if e['type'] != 'pcb_smtpad' or e.get('pcb_component_id') not in name_of:
        continue
    if 'x' in e:
        x, y = e['x'], e['y']
    else:
        xs = [q['x'] for q in e['points']]; ys = [q['y'] for q in e['points']]
        x, y = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    hints = list(e.get('port_hints') or [])
    sp = sport.get(port.get(e.get('pcb_port_id'), {}).get('source_port_id'), {})
    hints += list(sp.get('port_hints') or []) + [sp.get('name') or '']
    num = None
    for h in hints:
        m = re.fullmatch(r'pin(\d+)', str(h))
        if m:
            num = m.group(1); break
    ours.setdefault(name_of[e['pcb_component_id']], []).append((num, x, y))
lcsc_of = {s['name']: ((s.get('supplier_part_numbers') or {}).get('jlcpcb') or [None])[0] for s in src.values()}
layer_of = {name_of[pid]: c.get('layer', 'top') for pid, c in pcomp.items() if pid in name_of}


def fit(E, O, mirror):
    """best (angle, tx, ty, err, by_number) mapping EasyEDA pads E onto our pads O"""
    best = None
    Oxy = np.array([[x, y] for _, x, y in O])
    for ang in (0, 90, 180, 270):
        a = math.radians(ang)
        ca, sa = round(math.cos(a)), round(math.sin(a))
        P = []
        for num, x, y in E:
            x2 = -x if mirror else x
            P.append((num, ca * x2 - sa * y, sa * x2 + ca * y))
        cnt_o = {}
        for n, _, _ in O:
            cnt_o[n] = cnt_o.get(n, 0) + 1
        cnt_e = {}
        for n, _, _ in P:
            cnt_e[n] = cnt_e.get(n, 0) + 1
        # pin numbers shared by several pads (thermal pad grids) cannot pair pads: leave them out
        on = {n: (x, y) for n, x, y in O if n and cnt_o[n] == 1}
        pairs = [(p, on[p[0]]) for p in P if p[0] in on and cnt_e[p[0]] == 1]
        if len(pairs) >= max(2, int(0.8 * len(P))):
            t = np.mean([[ox - px, oy - py] for (n, px, py), (ox, oy) in pairs], axis=0)
            err = max(math.hypot(px + t[0] - ox, py + t[1] - oy) for (n, px, py), (ox, oy) in pairs)
            bynum = True
        else:
            Pxy = np.array([[x, y] for _, x, y in P])
            t = Oxy.mean(0) - Pxy.mean(0)
            d = np.sqrt(((Pxy + t)[:, None, :] - Oxy[None, :, :]) ** 2).sum(-1)
            err = d.min(1).max()
            bynum = False
        cand = (err, ang, t[0], t[1], bynum)
        if best is None or (cand[4], -cand[0]) > (best[4], -best[0]):
            best = cand
    return best


rows = list(csv.DictReader(open(CPL)))
bad, out_rows = [], []
for r in rows:
    nm = r['Designator']
    lc = lcsc_of.get(nm)
    O = ours.get(nm, [])
    try:
        title, E = easyeda(lc)
    except Exception as ex:
        print(f'{nm:10s} {lc}: no EasyEDA footprint ({ex})'); out_rows.append(r); continue
    mirror = r['Layer'] == 'Bottom'
    err, ang, tx, ty, bynum = fit(E, O, mirror)
    rot = float(r['Rotation']) % 360
    x, y = float(r['Mid X'].rstrip('mm')), float(r['Mid Y'].rstrip('mm'))
    sym2 = len(E) == 2 and not bynum
    rot_ok = (ang - rot) % 360 == 0 or (len(E) == 2 and (ang - rot) % 180 == 0 and nm[0] in 'RC' and nm[:2] != 'CR')
    pos_err = math.hypot(tx - x, ty - y)
    flag = '' if (rot_ok and pos_err < 0.1 and err < 0.15) else '  <-- CHECK'
    if flag:
        bad.append(nm)
    print(f'{nm:10s} {lc:10s} {r["Layer"]:6s} cpl rot {rot:5.0f} -> JLC {ang:3d}  pos off {pos_err:5.2f} mm  fit {err:4.2f} mm '
          f'{"pins" if bynum else "shape"}  {title[:34]}{flag}')
    nr = dict(r)
    if err < 0.15:
        nr['Rotation'] = f'{ang:.0f}'; nr['Mid X'] = f'{tx:.3f}mm'; nr['Mid Y'] = f'{ty:.3f}mm'
    out_rows.append(nr)
print(f'\n{len(rows)} placements, {len(bad)} to check: {bad}')
if OUT:
    with open(OUT, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)
    print('wrote', OUT)
