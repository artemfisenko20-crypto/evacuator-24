import json, sys, urllib.request
slugs = sys.argv[1:]
for slug in slugs:
    url = f'https://skillfoxx.ru/api/v1/recipe/{slug}'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        d = json.loads(urllib.request.urlopen(req, timeout=40).read().decode('utf-8'))
    except Exception as e:
        print(slug, 'ERR', e); continue
    rec = d.get('recipe') or {}
    src = rec.get('source', {})
    comps = [(c.get('kind'), c.get('name'), c.get('path')) for c in rec.get('components', [])]
    print(f"{slug} | {d.get('status')} | {src.get('owner')}/{src.get('repo')}@{src.get('commitSha')} | n={len(comps)}")
    print('   ', ', '.join(c[1] or '' for c in comps)[:900])
