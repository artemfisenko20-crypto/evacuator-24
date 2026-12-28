import re, os, urllib.request, sys

base = r'D:\Projects\evacuator-24\assets-src\fonts'
os.makedirs(base, exist_ok=True)
css_path = os.path.join(base, 'google-fonts.css')
if not os.path.exists(css_path):
    req = urllib.request.Request(
        'https://fonts.googleapis.com/css2?family=Oswald:wght@500;600;700&family=Onest:wght@400;500;600;700&display=swap',
        headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'})
    open(css_path, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
css = open(css_path, encoding='utf-8').read()

blocks = re.findall(r'/\*\s*([^*]+?)\s*\*/\s*@font-face\s*\{(.*?)\}', css, re.S)
out = []
count = 0
for subset, body in blocks:
    subset = subset.strip()
    if subset not in ('latin', 'latin-ext', 'cyrillic', 'cyrillic-ext'):
        continue
    fam = re.search(r"font-family:\s*'([^']+)'", body).group(1)
    wt = re.search(r"font-weight:\s*(\d+)", body).group(1)
    url = re.search(r"url\((https://[^)]+)\)", body).group(1)
    urange = re.search(r"unicode-range:\s*([^;]+);", body).group(1).strip()
    fname = f"{fam.lower()}-{wt}-{subset}.woff2"
    dst = os.path.join(base, fname)
    if not os.path.exists(dst):
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        data = urllib.request.urlopen(req, timeout=30).read()
        open(dst, 'wb').write(data)
        count += 1
    out.append((fam, wt, subset, fname, urange))
    print(fam, wt, subset, len(open(dst, 'rb').read()))

css_out = []
for fam, wt, subset, fname, urange in out:
    css_out.append(
        "@font-face {\n  font-family: '%s';\n  font-style: normal;\n  font-weight: %s;\n  font-display: swap;\n  src: url('./%s') format('woff2');\n  unicode-range: %s;\n}\n" % (fam, wt, fname, urange)
    )
open(os.path.join(base, 'fonts.css'), 'w', encoding='utf-8').write('\n'.join(css_out))
print('downloaded', count, 'faces', len(out))
