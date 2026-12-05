# HTFU Hebrew fork: stream Open Food Facts' official nightly CSV export (ODbL) without unpacking it to disk and keep a
# trimmed record for every product tagged Israel, or whose barcode has the Israeli GS1 prefix 729 (EAN-13).
# Also keeps US-tagged products with 2+ scans (candidate imported products). Output: off_il.jsonl, off_il_counts.json
import gzip, csv, json, sys, collections
csv.field_size_limit(1 << 30)
src = sys.argv[1] if len(sys.argv) > 1 else 'off-products.csv.gz'
KEEP = ['code','product_name','abbreviated_product_name','generic_name','brands','countries_tags','serving_size','serving_quantity','quantity','product_quantity',
        'unique_scans_n','states_tags','data_quality_errors_tags','no_nutrition_data','last_modified_t',
        'energy-kcal_100g','energy-kj_100g','energy_100g','proteins_100g','fat_100g','carbohydrates_100g','carbohydrates-total_100g','fiber_100g','sugars_100g']
cnt = collections.Counter()
f = gzip.open(src, 'rt', encoding='utf-8', errors='replace', newline='')
r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
hdr = next(r); ix = {h: i for i, h in enumerate(hdr)}; ki = [(k, ix[k]) for k in KEEP if k in ix]
ci = ix['countries_tags']; nh = len(hdr); si = ix['unique_scans_n']
out = open('off_il.jsonl', 'w', encoding='utf-8')
for n, row in enumerate(r):
    cnt['all'] += 1
    if len(row) != nh: cnt['bad_row'] += 1; continue
    cs = row[ci].split(',') if row[ci] else []
    il = 'en:israel' in cs; p729 = len(row[0]) == 13 and row[0].startswith('729')
    us = False
    if not (il or p729):
        if 'en:united-states' not in cs: continue
        try: us = float(row[si] or 0) >= 2
        except ValueError: us = False
        if not us: continue
    cnt['il'] += il; cnt['p729'] += p729; cnt['il_or_729'] += (il or p729); cnt['us2'] += us
    d = {k: row[i] for k, i in ki}; d['_il'] = il; d['_729'] = p729
    out.write(json.dumps(d, ensure_ascii=False) + '\n')
json.dump(dict(cnt), open('off_il_counts.json', 'w'), indent=1)
print(dict(cnt))
