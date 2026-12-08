"""Convert tools/maze output into SimpleRouteJson-style traces for tools/inject.ts.

Usage: python3 tools/maze_post.py route/maze_out.txt route/out_maze.json
"""
import json, sys

LAYER = {0: 'top', 1: 'inner2', 2: 'bottom', 3: 'inner1'}
src, dest = sys.argv[1], sys.argv[2]
traces = []
unrouted = []
lines = open(src).read().split('\n')
i = 0


def simplify(pts):
    """drop interior points of straight runs (same layer, collinear)"""
    out = []
    for p in pts:
        if len(out) >= 2 and out[-1][2] == p[2] and out[-2][2] == p[2]:
            (ax, ay, _), (bx, by, _) = out[-2], out[-1]
            if abs((bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)) < 1e-6:
                out[-1] = p
                continue
        out.append(p)
    return out


while i < len(lines):
    ln = lines[i].split()
    i += 1
    if not ln or ln[0] != 'NET':
        continue
    name, ok, width, npaths = ln[1], int(ln[2]), float(ln[3]), int(ln[4])
    if not ok:
        unrouted.append(name)
        continue
    for _ in range(npaths):
        h = lines[i].split()
        i += 1
        n, hasS, sx, sy, hasE, ex, ey = int(h[1]), int(h[2]), float(h[3]), float(h[4]), int(h[5]), float(h[6]), float(h[7])
        pts = []
        for _ in range(n):
            r, x, y = lines[i].split()
            i += 1
            pts.append((float(x), float(y), int(r)))
        if hasS:
            pts.insert(0, (sx, sy, pts[0][2]))
        if hasE:
            pts.append((ex, ey, pts[-1][2]))
        pts = simplify(pts)
        route = []
        for k, (x, y, r) in enumerate(pts):
            if k and pts[k - 1][2] != r:
                route.append(dict(route_type='via', x=x, y=y, from_layer=LAYER[pts[k - 1][2]], to_layer=LAYER[r]))
            route.append(dict(route_type='wire', x=round(x, 4), y=round(y, 4), width=width, layer=LAYER[r]))
        traces.append(dict(connection_name=name, route=route))
json.dump(dict(traces=traces), open(dest, 'w'))
print(f'{len(traces)} traces; unrouted nets: {unrouted}')
