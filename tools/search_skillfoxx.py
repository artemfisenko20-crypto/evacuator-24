import json, urllib.request, re, sys, os
url = 'https://skillfoxx.ru/catalog.json'
p = r'D:\Projects\evacuator-24\tools\skillfoxx_catalog.json'
if not os.path.exists(p) or os.path.getsize(p) < 100000:
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    data = urllib.request.urlopen(req, timeout=120).read()
    open(p, 'wb').write(data)
cat = json.load(open(p, encoding='utf-8'))
entries = cat.get('entries', [])
print('total', len(entries), 'generated', cat.get('generatedAt'))
kw = sys.argv[1:] or ['3d', 'blender', 'unreal', 'glb', 'gltf', 'mesh', 'модел']
for kwd in kw:
    pat = re.compile(re.escape(kwd), re.I)
    hits = []
    for e in entries:
        text = ' '.join(str(e.get(k, '')) for k in ('slug', 'title', 'titleOriginal', 'tagline', 'url', 'canonicalSource'))
        if pat.search(text):
            hits.append(e)
    print(f'\n=== {kwd}: {len(hits)}')
    for e in hits[:40]:
        print(f"{e.get('section')}/{e.get('slug')} | {e.get('title')} | risk={e.get('risk')} | stars={e.get('stars')} | {e.get('tagline','')[:130]}")
