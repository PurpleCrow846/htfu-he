# Fetch Israel Ministry of Health's national nutrition database (Tzameret, data.gov.il dataset "nutrition-database")
# through data.gov.il's CKAN datastore API (the e.data.gov.il file links refuse non-Israeli fetches).
# Licence: data.gov.il open-data licence ("Other (Open)"): copy, distribute, derivatives, commercial use; credit the source.
import json, sys, urllib.request, os, time
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tzameret'))
API = 'https://data.gov.il/api/3/action/'
def get(u):
    for t in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60))
        except Exception as e:
            print('retry', e, file=sys.stderr); time.sleep(3)
    raise SystemExit('fetch failed: ' + u)
pkg = get(API + 'package_show?id=nutrition-database')['result']
json.dump(pkg, open('package.json', 'w'), ensure_ascii=False, indent=1)
RES = {'c3cb0630-0650-46c1-a068-82d575c094b2': 'mitzrachim.json', '98fb46fe-e8de-4067-94d2-b0a8ea4269da': 'yehidot_mida.json',
       '755d28c0-75f7-40e1-9c8c-ecdd106f9b2d': 'yehidot_mida_lemitzrachim.json'}
for rid, fn in RES.items():
    recs = []; off = 0
    while True:
        r = get(f'{API}datastore_search?resource_id={rid}&limit=5000&offset={off}')['result']
        recs += r['records']; off += len(r['records'])
        if not r['records'] or off >= r['total']: break
    json.dump(recs, open(fn, 'w'), ensure_ascii=False); print(fn, len(recs), r['total'])
