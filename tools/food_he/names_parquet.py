# Hebrew and English product names (product_name_he / product_name_en) for the products in off_il.jsonl, read from
# Open Food Facts' Parquet export (huggingface.co/datasets/openfoodfacts/product-database, food.parquet, ODbL),
# because the CSV export carries only the main-language product_name. Output: off_names.json {code: [he, en, main_lang]}
import json, sys, pyarrow.parquet as pq
want = set()
for l in open('off_il.jsonl', encoding='utf-8'):
    d = json.loads(l)
    if d['_il'] or d['_729']: want.add(d['code'])
pf = pq.ParquetFile(sys.argv[1] if len(sys.argv) > 1 else 'food.parquet')
out = {}
for g in range(pf.metadata.num_row_groups):
    t = pf.read_row_group(g, columns=['code', 'lang', 'product_name', 'generic_name']).to_pylist()
    for r in t:
        if r['code'] not in want: continue
        nm = {x['lang']: (x['text'] or '').strip() for x in (r['product_name'] or []) if x and x.get('text')}
        gn = {x['lang']: (x['text'] or '').strip() for x in (r['generic_name'] or []) if x and x.get('text')}
        out[r['code']] = [nm.get('he', ''), nm.get('en', ''), r['lang'] or '', nm.get('main', ''), gn.get('he', ''), gn.get('en', '')]
json.dump(out, open('off_names.json', 'w'), ensure_ascii=False)
print(len(want), len(out), sum(1 for v in out.values() if v[0]), sum(1 for v in out.values() if v[1]))
