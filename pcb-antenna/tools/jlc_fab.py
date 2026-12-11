"""Write JLC assembly files (BOM + CPL) from a routed circuit.json.

Usage: python3 tools/jlc_fab.py dist/index/circuit.json fab/
Parts marked doNotPlace are left out of both files. The CPL rotation and position of
every part are then set from JLC's own (EasyEDA) footprint for its LCSC number by
tools/cpl_check.py: it fits that footprint onto our pads, so JLC places each part
the way it is drawn here (e.g. LED polarity).
"""
import collections, csv, json, os, sys

cj = json.load(open(sys.argv[1]))
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
src = {e['source_component_id']: e for e in cj if e['type'] == 'source_component'}
pcb = {e['source_component_id']: e for e in cj if e['type'] == 'pcb_component'}

rows = []
for sid, s in src.items():
    p = pcb.get(sid)
    if not p or s.get('do_not_place') or p.get('do_not_place'):
        continue
    spn = (s.get('supplier_part_numbers') or {}).get('jlcpcb') or []
    def eng(v, unit):
        if isinstance(v, str):
            return v
        for k, sfx in ((1e-12, 'p'), (1e-9, 'n'), (1e-6, 'u'), (1e-3, 'm'), (1, ''), (1e3, 'k'), (1e6, 'M')):
            if abs(v) < k * 1000:
                return f"{v / k:g}{sfx}{unit}"
        return f"{v:g}{unit}"
    if s.get('resistance') is not None:
        value = eng(s['resistance'], 'Ω')
    elif s.get('capacitance') is not None:
        value = eng(s['capacitance'], 'F')
    elif s.get('inductance') is not None:
        value = eng(s['inductance'], 'H')
    else:
        value = s.get('display_value') or s.get('manufacturer_part_number') or s['name']
    fp = s.get('footprinter_string') or s.get('ftype', '')
    rows.append(dict(name=s['name'], value=value, footprint=fp, lcsc=spn[0] if spn else '',
                     x=p['center']['x'], y=p['center']['y'], rot=p.get('rotation', 0) % 360,
                     layer='Bottom' if p.get('layer') == 'bottom' else 'Top',
                     mpn=s.get('manufacturer_part_number') or ''))

missing = [r['name'] for r in rows if not r['lcsc'] and not r['name'].startswith(('TP', 'MH'))]
groups = collections.OrderedDict()
for r in sorted(rows, key=lambda r: (r['lcsc'], r['name'])):
    if r['name'].startswith(('TP', 'MH')):
        continue
    groups.setdefault((r['lcsc'], r['value'], r['footprint']), []).append(r['name'])
with open(os.path.join(out, 'bom.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Comment', 'Designator', 'Footprint', 'JLCPCB Part #'])
    for (lcsc, value, fp), names in groups.items():
        w.writerow([value, ','.join(names), fp, lcsc])
with open(os.path.join(out, 'cpl.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for r in rows:
        if r['name'].startswith(('TP', 'MH')):
            continue
        w.writerow([r['name'], f"{r['x']:.3f}mm", f"{r['y']:.3f}mm", r['layer'], f"{r['rot']:.0f}"])
print(f"{len(groups)} BOM lines, {sum(len(v) for v in groups.values())} placements;",
      f"missing LCSC: {missing}" if missing else "every placed part has an LCSC number")
import subprocess
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cpl_check.py'), sys.argv[1],
                    os.path.join(out, 'cpl.csv'), '--write', os.path.join(out, 'cpl.csv')], capture_output=True, text=True)
print(r.stdout.strip().splitlines()[-2] if r.returncode == 0 else 'cpl_check failed: ' + r.stderr[-300:])
# The Gerber zip must hold only Gerbers and drills: tsci export adds its own bom.csv / pick_and_place.csv,
# which JLCPCB would read instead of the verified fab/bom.csv and fab/cpl.csv.
gz = os.path.join(out, 'gerbers.zip')
if os.path.exists(gz):
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'strip_gerber_zip.py'), gz])
