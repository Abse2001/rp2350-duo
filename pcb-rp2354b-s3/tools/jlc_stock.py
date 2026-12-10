"""Live JLC stock, library type and unit price for LCSC part numbers (JLC parts API)."""
import json, subprocess, sys
API = 'https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList'
def lookup(lcsc):
    body = json.dumps({'keyword': lcsc, 'currentPage': 1, 'pageSize': 5})
    r = subprocess.run(['curl', '-sS', '-m', '40', '-X', 'POST', API, '-H', 'Content-Type: application/json', '-d', body],
                       capture_output=True, text=True)
    d = json.loads(r.stdout)
    for c in (d.get('data') or {}).get('componentPageInfo', {}).get('list') or []:
        if c.get('componentCode') == lcsc or lcsc in (c.get('lcscGoodsUrl') or ''):
            p = sorted(c.get('componentPrices') or [], key=lambda x: x['startNumber'])
            return {'lcsc': lcsc, 'mpn': c.get('componentModelEn'), 'type': c.get('componentLibraryType'),
                    'preferred': c.get('preferredComponentFlag'), 'stock': c.get('stockCount'),
                    'price': p[0]['productPrice'] if p else None, 'package': c.get('componentSpecificationEn')}
    return {'lcsc': lcsc, 'stock': None}
if __name__ == '__main__':
    out = [lookup(x) for x in sys.argv[2:]]
    json.dump(out, open(sys.argv[1], 'w'), indent=1)
    for o in out:
        print(f"{o['lcsc']:10s} {str(o.get('mpn'))[:26]:26s} {str(o.get('type')):6s} pref={o.get('preferred')} stock={o.get('stock')} ${o.get('price')}")
