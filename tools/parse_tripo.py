import re, json
s = open(r"C:\Users\Мазай\Desktop\22.htm", encoding="utf-8", errors="replace").read()
idxs = [m.start() for m in re.finditer(r'\.glb', s)]
print("occurrences", len(idxs))
seen = {}
for i in idxs:
    seg = s[max(0,i-260):i+10]
    seg2 = seg.replace("\\u002F", "/")
    m = re.search(r'https://[^"\s<>]+\.glb', seg2)
    if m:
        u = m.group(0)
        u = u.split('"')[-1]
        seen[u] = True
print("unique", len(seen))
for u in seen:
    print(u)
open(r"D:\Projects\evacuator-24\tools\tripo_urls.txt", "w", encoding="utf-8").write("\n".join(seen.keys()))
