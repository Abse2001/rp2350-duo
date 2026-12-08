"""Move "soft" parts (passives, LEDs, test points) to the nearest legal spot.

Footprint sizes come from the previous build's circuit.json (pcb_component
width/height, by name), with fallbacks per package.  Rules:
  - stay 0.3 mm inside the board edge
  - no overlap (with SPACING margin) with any part on the same side
  - bottom side: outside the carrier's DF40 receptacle zones and the standoff zones
  - top side: outside the screw-head zones and the connector fanout bands
"""
import json, math, os

BOARD = (-27.5, 27.5, -20.0, 20.0)
EDGE = 0.3
SPACING = 0.02
HOLES = [(-24, 16.5), (24, 16.5), (-24, -16.5), (24, -16.5)]
ZONES = {
    'bottom': [(-15.5, 10.5, 11.6, 20.0), (-15.5, 10.5, -20.0, -11.6), (-12.8 - 2.4, -12.8 + 2.4, 0.5 - 2.4, 0.5 + 2.4), (4.6 - 2.4, 4.6 + 2.4, 0.5 - 2.4, 0.5 + 2.4)],
    'top': [(-14.0, 9.0, 14.3, 20.0), (-14.0, 9.0, -20.0, -14.3)],
}
HOLE_R = {'bottom': 3.2, 'top': 3.0}
FALLBACK = {'0402': (1.5, 0.75), '0603': (2.3, 1.1), '0805': (2.9, 1.6), 'tp': (0.9, 0.9)}


def load_sizes(path):
    """Unrotated (w, h) per part name: courtyard bounding box if present, else the part's box."""
    sizes = {}
    if not os.path.exists(path):
        return sizes
    cj = json.load(open(path))
    src = {e['source_component_id']: e['name'] for e in cj if e['type'] == 'source_component'}
    comp = {c['pcb_component_id']: c for c in cj if c['type'] == 'pcb_component'}
    court = {}
    for e in cj:
        if e['type'] == 'pcb_courtyard_rect':
            cx, cy, w, h = e['center']['x'], e['center']['y'], e['width'], e['height']
            pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy + h / 2)]
        elif e['type'] == 'pcb_courtyard_outline':
            pts = [(q['x'], q['y']) for q in e['outline']]
        else:
            continue
        court.setdefault(e['pcb_component_id'], []).extend(pts)
    for cid, c in comp.items():
        name = src.get(c.get('source_component_id'))
        if not name:
            continue
        if cid in court:
            xs = [q[0] for q in court[cid]]; ys = [q[1] for q in court[cid]]
            cx, cy = c['center']['x'], c['center']['y']
            w = 2 * max(cx - min(xs), max(xs) - cx)
            h = 2 * max(cy - min(ys), max(ys) - cy)
        else:
            w, h = c.get('width', 0), c.get('height', 0)     # already in the rotated frame
        rot = c.get('rotation', 0) % 180
        if rot == 90:
            w, h = h, w
        if w > 0 and h > 0:
            sizes[name] = (w, h)
    return sizes


def rect(p, size):
    w, h = size
    if p['rot'] % 180 == 90:
        w, h = h, w
    return (p['x'] - w / 2, p['x'] + w / 2, p['y'] - h / 2, p['y'] + h / 2)


def overlap(a, b, m):
    return not (a[1] + m <= b[0] or b[1] + m <= a[0] or a[3] + m <= b[2] or b[3] + m <= a[2])


def legal(r, layer, placed):
    if r[0] < BOARD[0] + EDGE or r[1] > BOARD[1] - EDGE or r[2] < BOARD[2] + EDGE or r[3] > BOARD[3] - EDGE:
        return False
    for z in ZONES[layer]:
        if overlap(r, z, 0):
            return False
    for hx, hy in HOLES:
        dx = max(r[0] - hx, 0, hx - r[1]); dy = max(r[2] - hy, 0, hy - r[3])
        if dx * dx + dy * dy < HOLE_R[layer] ** 2:
            return False
    return not any(overlap(r, o, SPACING) for o in placed[layer])


def run(parts, sizes_file):
    sizes = load_sizes(sizes_file)

    # one stable size per package (largest seen), so results don't oscillate between builds
    fp_size = {}
    for p in parts:
        if p['fp'] and p['name'] in sizes:
            w, h = sorted(sizes[p['name']], reverse=True)
            ow, oh = fp_size.get(p['fp'], (0, 0))
            fp_size[p['fp']] = (max(w, ow), max(h, oh))

    def size_of(p):
        if p['fp']:
            return fp_size.get(p['fp']) or FALLBACK.get(p['fp'], (1.5, 1.5))
        if p['name'] in sizes:
            return sizes[p['name']]
        return (1.5, 1.5)

    placed = {'top': [], 'bottom': []}
    for p in parts:
        if not p['soft']:
            placed[p['layer']].append(rect(p, size_of(p)))
    moved = 0
    for p in parts:
        if not p['soft']:
            continue
        sz = size_of(p)
        x0, y0, r0 = p['x'], p['y'], p['rot']
        best = None
        for ring in range(0, 90):
            rad = ring * 0.15
            n = max(1, int(2 * math.pi * rad / 0.15))
            for k in range(n):
                a = 2 * math.pi * k / n
                for rot in (r0, (r0 + 90) % 180):
                    q = dict(p, x=round(x0 + rad * math.cos(a), 3), y=round(y0 + rad * math.sin(a), 3), rot=rot)
                    r = rect(q, sz)
                    if legal(r, p['layer'], placed):
                        best = (q, r)
                        break
                if best:
                    break
            if best:
                break
        if not best:
            raise RuntimeError(f"no legal spot for {p['name']} near ({x0}, {y0})")
        q, r = best
        if (q['x'], q['y'], q['rot']) != (x0, y0, r0):
            moved += 1
        p.update(x=q['x'], y=q['y'], rot=q['rot'])
        placed[p['layer']].append(r)
    print(f'legalised: {moved} parts moved')
