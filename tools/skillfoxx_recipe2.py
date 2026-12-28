import json, sys, urllib.request
for slug in sys.argv[1:]:
    url = f'https://skillfoxx.ru/api/v1/recipe/{slug}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    d = json.loads(urllib.request.urlopen(req, timeout=40).read().decode('utf-8'))
    e = d.get('entry', {}); rec = d.get('recipe') or {}
    print('=' * 70)
    print(slug, '| status', d.get('status'), '| risk', (d.get('risk') or {}).get('level'), '| src', e.get('canonicalSource'))
    print(json.dumps(rec, ensure_ascii=False, indent=1)[:2500])
