# -*- coding: utf-8 -*-
"""site_check.py - tiny text utilities to inspect/patch the site HTML."""
import sys, re, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

ROOT = r'D:\Projects\evacuator-24\site'
mode = sys.argv[1] if len(sys.argv) > 1 else 'assets'

if mode == 'assets':
    for name in ('index.html', 'src/main.js'):
        s = open(ROOT + '\\' + name.replace('/', '\\'), encoding='utf-8').read()
        refs = sorted(set(re.findall(r'(?:src|href|content)=["\']([^"\']+)["\']', s)))
        print('==', name)
        for r in refs:
            if r.startswith(('assets/', 'favicon')) or r.endswith(('.jpg', '.png', '.svg', '.glb')):
                print('  ', r)
elif mode == 'css':
    s = open(ROOT + r'\assets\css\style.css', encoding='utf-8').read()
    for kw in sys.argv[2:]:
        i = s.find(kw)
        print('==', kw, i)
        if i >= 0:
            print(s[max(0, i - 80):i + 500])
elif mode == 'find':
    s = open(ROOT + r'\index.html', encoding='utf-8').read()
    for kw in sys.argv[2:]:
        print(kw, '->', [m.start() for m in re.finditer(re.escape(kw), s)])
