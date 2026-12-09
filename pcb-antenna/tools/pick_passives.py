"""Pick a JLC part per passive value: basic first, then preferred, then largest stock.
Stock for each pick is then confirmed through the search endpoint."""
import json, sys, subprocess, urllib.parse
B = 'https://jlcsearch.tscircuit.com'
def get(path, **q):
    url = f'{B}/{path}?' + urllib.parse.urlencode(q)
    return json.loads(subprocess.run(['curl', '-sS', '-m', '60', url], capture_output=True, text=True, check=True).stdout)
def stock_of(lcsc):
    for c in get('api/search', q=f'C{lcsc}', limit=1).get('components', []):
        if c['lcsc'] == lcsc:
            return c.get('stock')
def pick(path, key, field, val, **q):
    for flt in ({'is_basic': 'true'}, {'is_preferred': 'true'}, {}):
        rows = get(path, **q, **flt)[key]
        rows = [r for r in rows if abs((r.get(field) or 0) - val) <= 1e-3 * val]
        if flt == {}:
            rows = [r for r in rows if (r.get('stock') or 0) > 0]
        if rows:
            rows.sort(key=lambda r: -(r.get('stock') or 0))
            return rows[0]
out = {}
R = {'27': 27, '33': 33, '270': 270, '1k': 1e3, '1.8k': 1.8e3, '4.7k': 4.7e3, '10k': 1e4, '13.3k': 13.3e3,
     '20k': 2e4, '27k': 2.7e4, '33k': 3.3e4, '100k': 1e5}
for k, v in R.items():
    out[f'R_{k}_0402'] = pick('resistors/list.json', 'resistors', 'resistance', v, package='0402', resistance=v)
C = [('33pF', 33e-12, '0402'), ('100nF', 1e-7, '0402'), ('1uF', 1e-6, '0402'), ('4.7uF', 4.7e-6, '0402'),
     ('4.7uF', 4.7e-6, '0603'), ('10uF', 1e-5, '0805'), ('22uF', 2.2e-5, '0805'), ('10uF', 1e-5, '0603')]
for k, v, pkg in C:
    out[f'C_{k}_{pkg}'] = pick('capacitors/list.json', 'capacitors', 'capacitance_farads', v, package=pkg, capacitance=v)
res = {}
for k, b in out.items():
    if not b:
        print(k, 'NONE'); continue
    st = stock_of(b['lcsc'])
    res[k] = {'lcsc': f"C{b['lcsc']}", 'mfr': b['mfr'], 'stock': st, 'basic': bool(b.get('is_basic')), 'price': b.get('price1')}
    print(f"{k:14s} C{b['lcsc']:<9} {b['mfr'][:26]:26s} stock={st} basic={b.get('is_basic')} ${b.get('price1')}")
json.dump(res, open(sys.argv[1], 'w'), indent=1)
