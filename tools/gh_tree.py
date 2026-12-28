import json, subprocess, sys
repo = sys.argv[1]
branch = sys.argv[2] if len(sys.argv) > 2 else 'main'
out = subprocess.run(['gh', 'api', f'repos/{repo}/git/trees/{branch}?recursive=1'], capture_output=True, text=True, encoding='utf-8')
try:
    data = json.loads(out.stdout)
except Exception:
    print('ERR', out.stdout[:500], out.stderr[:500]); sys.exit(1)
for t in data.get('tree', []):
    if t.get('type') == 'blob':
        print(f"{t.get('size', 0):>10}  {t['path']}")
