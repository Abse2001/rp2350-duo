#!/usr/bin/env python3
"""SVG of a board region from circuit.json: pads, traces, vias per layer, component boxes + names.
usage: region_svg.py circuit.json out.svg x0 y0 x1 y1 [layers=top,bottom,inner1,inner2] [box x0,y0,x1,y1 ...]"""
import json, sys
cj = json.load(open(sys.argv[1])); out = sys.argv[2]
x0, y0, x1, y1 = map(float, sys.argv[3:7])
layers = (sys.argv[7] if len(sys.argv) > 7 else 'top,bottom,inner1,inner2').split(',')
boxes = [tuple(map(float, b.split(','))) for b in sys.argv[8:]]
S = 1800 / (x1 - x0); W = 1800; H = int((y1 - y0) * S)
X = lambda x: (x - x0) * S; Y = lambda y: (y1 - y) * S
C = {'top': '#e04040', 'bottom': '#4080ff', 'inner1': '#40c060', 'inner2': '#d0a020'}
el = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="100%" height="100%" fill="#111"/>']
src = {e['source_component_id']: e['name'] for e in cj if e['type'] == 'source_component'}
nets = {}
for e in cj:
    t = e['type']
    if t == 'pcb_copper_pour' and e['layer'] in layers:
        r = e['brep_shape']['outer_ring']['vertices']
        d = 'M' + ' L'.join(f'{X(v["x"]):.1f},{Y(v["y"]):.1f}' for v in r) + ' Z'
        el.append(f'<path d="{d}" fill="{C[e["layer"]]}" opacity="0.10"/>')
for e in cj:
    t = e['type']
    if t == 'pcb_trace':
        for a, b in zip(e['route'], e['route'][1:]):
            if 'x' in a and 'x' in b and b.get('layer') in layers:
                el.append(f'<line x1="{X(a["x"]):.1f}" y1="{Y(a["y"]):.1f}" x2="{X(b["x"]):.1f}" y2="{Y(b["y"]):.1f}" stroke="{C[b["layer"]]}" stroke-width="{max(1,b.get("width",.1)*S):.1f}" opacity="0.8" stroke-linecap="round"/>')
    elif t == 'pcb_smtpad' and e['layer'] in layers and e.get('shape') == 'polygon':
        d = 'M' + ' L'.join(f'{X(q["x"]):.1f},{Y(q["y"]):.1f}' for q in e['points']) + ' Z'
        el.append(f'<path d="{d}" fill="{C[e["layer"]]}" opacity="0.9"/>')
    elif t == 'pcb_smtpad' and e['layer'] in layers:
        w, h = e.get('width', 0.3), e.get('height', 0.3)
        el.append(f'<rect x="{X(e["x"]-w/2):.1f}" y="{Y(e["y"]+h/2):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" fill="{C[e["layer"]]}" opacity="0.9"/>')
    elif t == 'pcb_via':
        el.append(f'<circle cx="{X(e["x"]):.1f}" cy="{Y(e["y"]):.1f}" r="{e["outer_diameter"]/2*S:.1f}" fill="#ddd"/>')
for e in cj:
    if e['type'] == 'pcb_component':
        c = e['center']; w, h = e['width'], e['height']
        if e.get('rotation') in (90, 270, -90): w, h = h, w
        if c['x'] + w/2 < x0 or c['x'] - w/2 > x1 or c['y'] + h/2 < y0 or c['y'] - h/2 > y1: continue
        col = '#fff' if e.get('layer') == 'top' else '#8cf'
        el.append(f'<rect x="{X(c["x"]-w/2):.1f}" y="{Y(c["y"]+h/2):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" fill="none" stroke="{col}" stroke-dasharray="4,3"/>')
        el.append(f'<text x="{X(c["x"]):.1f}" y="{Y(c["y"]):.1f}" fill="{col}" font-size="16" text-anchor="middle">{src.get(e["source_component_id"],"")}</text>')
for b in boxes:
    el.append(f'<rect x="{X(b[0]):.1f}" y="{Y(b[3]):.1f}" width="{(b[2]-b[0])*S:.1f}" height="{(b[3]-b[1])*S:.1f}" fill="none" stroke="#f0f" stroke-width="3"/>')
for gx in range(int(x0), int(x1) + 1):
    el.append(f'<text x="{X(gx):.1f}" y="{H-4}" fill="#888" font-size="12">{gx}</text>')
for gy in range(int(y0), int(y1) + 1):
    el.append(f'<text x="2" y="{Y(gy):.1f}" fill="#888" font-size="12">{gy}</text>')
el.append('</svg>')
open(out, 'w').write('\n'.join(el))
