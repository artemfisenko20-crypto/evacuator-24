import json, sys, urllib.request
for slug in sys.argv[1:]:
    url = f'https://skillfoxx.ru/api/v1/recipe/{slug}'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        r = urllib.request.urlopen(req, timeout=40)
        d = json.loads(r.read().decode('utf-8'))
    except Exception as e:
        print(slug, 'ERR', e); continue
    e = d.get('entry', {}); rec = d.get('recipe') or {}
    print('=' * 80)
    print(slug, '| status', d.get('status'), '| risk', (d.get('risk') or {}).get('level'), '| hash', d.get('hash'))
    print('url:', e.get('url'), '| source:', e.get('canonicalSource'))
    print('summary:', json.dumps({k: rec.get(k) for k in ('summary', 'kind', 'package', 'repo', 'commit', 'dest', 'files', 'steps') if k in rec}, ensure_ascii=False)[:1500])
    if '-v' in sys.argv:
        print(json.dumps(d, ensure_ascii=False, indent=1)[:6000])
