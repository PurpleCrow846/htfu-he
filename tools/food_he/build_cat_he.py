# HTFU Hebrew fork food catalog (foodcat110 block; same packed layout as HTFU 1.10-1.14, so the same decoder reads it).
#   Packaged foods: Open Food Facts official nightly CSV export (ODbL 1.0 / DbCL 1.0): products tagged Israel or with the
#     Israeli GS1 prefix 729 (scan_il.py -> off_il.jsonl). Hebrew/English names from OFF's Parquet export (names_parquet.py).
#     Optional: US products with N+ scans (--us-min-scans, 0 = none).
#   Generic foods: Israel Ministry of Health national nutrition database "Tzameret" (data.gov.il, open licence; credit
#     the source), fetched by fetch_tzameret.py into tzameret/.
# Same quality filters as HTFU 1.14 build_cat114.py (the 1.10 rules); Israel takes the place Canada had there.
# Text layout after gunzip, split by \x00:
#  0 header JSON | 1 brands | 2 barcode deltas (hex) | 3 "brandIdx(hex)\tname\tflags\taltName" | 4 "kcal\tp\tf\tc\tsugar\tservG\tservLabel"
#  5 generic lines "nameHe\tkcal\tp\tf\tc\tsugar\tlabelHe~labelEn=g|...\tnameEn"
#  flags: i = sold in Israel / 729 barcode, u = US product, m = per 100 ml. altName = the English (or other-language)
#  name, shown in English mode and matched by search. Usage: python3 build_cat_he.py --off-date YYYY-MM-DD
import json, gzip, base64, re, collections, os, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument('--off-date', required=True); ap.add_argument('--tz-dir', default='tzameret')
ap.add_argument('--us-min-scans', type=int, default=0); ap.add_argument('--out', default='foodcat_he.b64')
A = ap.parse_args()
def num(v, d=1):
    if v is None or v == '': return ''
    v = round(float(v), d); s = ('%.*f' % (d, v)).rstrip('0').rstrip('.') if d else str(int(round(v)))
    return '0' if s in ('-0', '') else s
def clean(lbl):
    if not lbl: return ''
    t = re.sub(r'^serving\s*\(', '', lbl.strip()); t = re.sub(r'\)$', '', t).strip()
    t = re.sub(r'\s*\(\s*[\d.,]+\s*(g|ml|mL|gr|grams?)\s*\)\s*$', '', t).strip()
    if re.fullmatch(r'[\d.,\s]*(g|ml|mL|gr|grams?|l|גרם|גר|מ"ל|מל)?', t, re.I): return ''
    t = re.sub(r'^1 (serving|portion)$', '', t, flags=re.I)
    return t[:28].replace('\t', ' ')
def fnum(x):
    try:
        v = float(x); return v if v == v else None
    except (TypeError, ValueError): return None
CTL = re.compile(r'[\x00-\x1f\x7f]')
def ctl(t): return CTL.sub(' ', t or '')
def caps(t):
    t = re.sub(r'\s+', ' ', ctl(t)).strip()
    letters = [ch for ch in t if ch.isalpha()]
    if len(letters) >= 4 and all(ch.isupper() for ch in letters):
        t = re.sub(r"(^|[\s\-/(&.])(\w)", lambda m: m.group(1) + m.group(2).upper(), t.lower())
    return t
NUTERR = re.compile(r'^en:.*(energy|value-total-over|value-over-\d+-(carbohydrates|sugars|fat|proteins)$|greater-than-(carbohydrates|fat)$)')
def nut_suspect(tags): return any(NUTERR.search(t.strip()) for t in (tags or '').split(','))
ML = re.compile(r'\d\s*(ml|cl|fl\.? ?oz|מ"ל|מ״ל|מל)(\b|$)', re.I)
HEB = re.compile(r'[\u05d0-\u05ea]')
names = json.load(open('off_names.json', encoding='utf-8')) if os.path.exists('off_names.json') else {}
st = collections.Counter()
def pick_names(o):
    he, en, lang, main = (names.get(o['code']) or ['', '', '', ''])[:4]
    csvn = caps(o['product_name']); he, en = caps(he), caps(en)
    if not he and HEB.search(csvn): he = csvn
    if not en and csvn and not HEB.search(csvn): en = csvn
    if not he and not en:
        g = caps(o.get('generic_name', '')); (he := g) if HEB.search(g) else None
        if not he: en = g
    if he: st['name_he'] += 1
    prim = he or en; alt = en if he and en and en.lower() != he.lower() else ''
    return prim, alt
def off_record(o):
    il = o['_il'] or o['_729']
    k = fnum(o['energy-kcal_100g'])
    if k is None and fnum(o['energy-kj_100g']) is not None: k = round(fnum(o['energy-kj_100g']) / 4.184, 4)
    c = fnum(o['carbohydrates-total_100g'])
    if c is None: c = fnum(o['carbohydrates_100g'])
    nu = {kk: v for kk, v in (('208', k), ('203', fnum(o['proteins_100g'])), ('204', fnum(o['fat_100g'])), ('205', c), ('269', fnum(o['sugars_100g']))) if v is not None}
    ss = ctl(o['serving_size']).strip()
    prim, alt = pick_names(o) if il else (caps(o['product_name']), '')
    return {'c': o['code'], 'n': prim, 'alt': alt, 'b': caps((o['brands'] or '').split(',')[0]), 'il': il,
            'p': '100ml' if ML.search(ss) else '100g', 's': {'label': ss, 'grams': fnum(o['serving_quantity'])},
            'nu': nu, 'sc': int(fnum(o['unique_scans_n']) or 0), 'q': 'suspect' if nut_suspect(o['data_quality_errors_tags']) else 'community'}
recs = []
for l in open('off_il.jsonl', encoding='utf-8'):
    o = json.loads(l)
    if not (o['_il'] or o['_729']):
        if A.us_min_scans <= 0 or int(fnum(o['unique_scans_n']) or 0) < A.us_min_scans: continue
    d = off_record(o); nu = d['nu']; il = d['il']
    if d['q'] == 'suspect': st['drop_status'] += 1; continue
    name = (d['n'] or '').strip(); k = nu.get('208')
    if not name or k is None: st['drop_noname_nokcal_' + ('il' if il else 'us')] += 1; continue
    p, f, c = nu.get('203'), nu.get('204'), nu.get('205')
    if k < 0 or k > 900 or any(x is not None and (x < 0 or x > 100) for x in (p, f, c, nu.get('269'))): st['drop_range'] += 1; continue
    if p is not None and f is not None and c is not None:
        a = 4*p + 9*f + 4*c
        if abs(a - k) > max(40, 0.3*max(k, a)): st['drop_kcal_mismatch_' + ('il' if il else 'us')] += 1; continue
    elif not il: continue
    if not il and ((d['sc'] or 0) < 2 or p is None or f is None or c is None): continue
    try: code = int(d['c'])
    except: st['drop_code'] += 1; continue
    if code <= 0: st['drop_code'] += 1; continue
    recs.append((code, d, il))
seen = set(); R = []
for r in sorted(recs, key=lambda r: (r[0], not r[2])):
    if r[0] in seen: continue
    seen.add(r[0]); R.append(r)
brands = collections.Counter((d['b'] or '').strip() for _, d, _ in R); bl = [b for b, _ in brands.most_common()]; bi = {b: i for i, b in enumerate(bl)}
codes = []; nms = []; nums = []; prev = 0
for code, d, il in R:
    codes.append(format(code - prev, 'x')); prev = code
    fl = ('i' if il else 'u') + ('m' if d['p'] == '100ml' else '')
    alt = re.sub(r'\s+', ' ', d['alt'].strip())[:80]
    nms.append(format(bi[(d['b'] or '').strip()], 'x') + '\t' + re.sub(r'\s+', ' ', d['n'].strip())[:80] + '\t' + fl + ('\t' + alt if alt else ''))
    nu = d['nu']; s = d['s'] or {}; g = s.get('grams')
    g = g if g and 0 < g <= 2000 else None
    nums.append('\t'.join([num(nu.get('208'), 0), num(nu.get('203')), num(nu.get('204')), num(nu.get('205')), num(nu.get('269')), num(g, 0) if g else '', clean(s.get('label')) if g else '']))
st['off_il'] = sum(1 for r in R if r[2]); st['off_il_729'] = sum(1 for r in R if r[2] and str(r[0]).startswith('729')); st['off_us_only'] = sum(1 for r in R if not r[2])
st['off_il_hebrew_name'] = sum(1 for r in R if r[2] and HEB.search(r[1]['n']))
# ---- Tzameret ----
TZ = lambda f: json.load(open(os.path.join(A.tz_dir, f), encoding='utf-8'))
foods = TZ('mitzrachim.json'); units = {u['smlmida']: re.sub(r'\s+', ' ', u['shmmida']).strip() for u in TZ('yehidot_mida.json')}
UEN = json.load(open('tz_units_en.json', encoding='utf-8'))   # English for the 108 measure names (hand translated)
W = collections.defaultdict(list)
for x in TZ('yehidot_mida_lemitzrachim.json'): W[str(x['mmitzrach'])].append(x)
def tz_line(f):
    if f['food_energy'] is None: return None
    ms = []
    for x in W[str(f['Code'])]:
        if x['mida'] in ('700', '2000'): continue   # grams, kilogram
        g = fnum(x['mishkal'])
        if not g or g <= 0: continue
        he = units.get(x['mida'], ''); en = UEN.get(x['mida'], '')
        if not he: continue
        ms.append((he + '~' + (en or he)).replace('|', '/').replace('=', '-').replace('\t', ' ') + '=' + num(g))
    nh = re.sub(r'\s+', ' ', ctl(f['shmmitzrach'])).strip()[:90]; ne = re.sub(r'\s+', ' ', ctl(f['english_name'] or '')).strip()[:90]
    if not nh: return None
    k, p, fa, c, s = (fnum(f[x]) for x in ('food_energy', 'protein', 'total_fat', 'carbohydrates', 'total_sugars'))
    if k is None or k < 0 or k > 900: return None
    return '\t'.join([nh, num(k, 0), num(p), num(fa), num(c), num(s), '|'.join(ms[:8]), ne])
lines = {}
for f in foods:
    l = tz_line(f)
    if l is None: st['tz_dropped'] += 1
    else: lines[str(f['smlmitzrach'])] = l
# keep each generic food at its previous index (the page names them "t" + index; favourites and recents keep that id)
prev = json.load(open('tz_order.json')) if os.path.exists('tz_order.json') else []
slots = [c if c in lines else None for c in prev]; placed = set(c for c in slots if c)
new = [str(f['smlmitzrach']) for f in foods if str(f['smlmitzrach']) in lines and str(f['smlmitzrach']) not in placed]
it = iter(new); order = [c if c else next(it, None) for c in slots]; order = [c for c in order if c] + list(it)
json.dump(order, open('tz_order.json', 'w'))
gen = [lines[c] for c in order]; st['tz'] = len(gen); st['tz_new'] = len(new); st['tz_kept_index'] = len(placed)
hdr = json.dumps({'v': 1, 'he': 1, 'off': f'Open Food Facts official export {A.off_date} (ODbL)', 'cnf': 'Tzameret, Israel Ministry of Health (data.gov.il)', 'n': len(R), 'ncnf': len(gen)}, ensure_ascii=False)
parts = [hdr, '\n'.join(bl), '\n'.join(codes), '\n'.join(nms), '\n'.join(nums), '\n'.join(gen)]
assert not any('\x00' in x for x in parts) and len(codes) == len(nms) == len(nums)
blob = '\x00'.join(parts).encode()
gz = gzip.compress(blob, 9, mtime=0); b64 = base64.b64encode(gz).decode()
open(A.out, 'w').write(b64)
st.update(raw_bytes=len(blob), gzip_bytes=len(gz), b64_bytes=len(b64), brands=len(bl), total=len(R) + len(gen), us_min_scans=A.us_min_scans)
json.dump(st, open('catstats_he.json', 'w'), indent=1); print(dict(st))
