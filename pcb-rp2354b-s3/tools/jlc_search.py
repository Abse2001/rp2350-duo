import json, subprocess, sys
API = 'https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList'
for kw in sys.argv[1:]:
    body = json.dumps({'keyword': kw, 'currentPage': 1, 'pageSize': 25})
    d = json.loads(subprocess.run(['curl', '-sS', '-m', '40', '-X', 'POST', API, '-H', 'Content-Type: application/json', '-d', body], capture_output=True, text=True).stdout)
    for c in (d.get('data') or {}).get('componentPageInfo', {}).get('list') or []:
        p = sorted(c.get('componentPrices') or [], key=lambda x: x['startNumber'])
        print(f"{kw[:14]:14s} {c.get('componentCode'):10s} {str(c.get('componentModelEn'))[:28]:28s} {str(c.get('componentSpecificationEn'))[:14]:14s} {c.get('componentLibraryType'):6s} stock={c.get('stockCount'):>8} ${p[0]['productPrice'] if p else None}")
