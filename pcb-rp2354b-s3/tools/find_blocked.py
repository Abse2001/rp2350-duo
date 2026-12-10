"""Repeatedly run pipeline 7 and set aside each connection it reports as unroutable."""
import json, re, subprocess, sys
srj = json.load(open(sys.argv[1]))
blocked = []
for it in range(int(sys.argv[2]) if len(sys.argv) > 2 else 12):
    s = dict(srj, connections=[c for c in srj['connections'] if c['name'] not in blocked])
    json.dump(s, open('route/_fb.json', 'w'))
    r = subprocess.run(['timeout', '600', 'bun', 'tools/run_router.ts', 'route/_fb.json', 'route/_fb_out.json', '9',
                        'AutoroutingPipelineSolver7_MultiGraph'], capture_output=True, text=True)
    line = [l for l in r.stdout.splitlines() if l.startswith('solved')]
    msg = line[0] if line else r.stdout[-300:]
    m = re.search(r'\((source_net_\d+)', msg) or re.search(r'(source_net_\d+)', msg)
    print(it, msg[:160], flush=True)
    if not m or 'solved true' in msg:
        break
    blocked.append(m.group(1))
for b in blocked:
    c = [c for c in srj['connections'] if c['name'] == b][0]
    print(b, [(p.get('port_selector'), round(p['x'], 2), round(p['y'], 2)) for p in c['pointsToConnect']])
