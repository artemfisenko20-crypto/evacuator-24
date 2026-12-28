import json, os, shutil, subprocess, sys, urllib.request

BASE = r'D:\Projects\evacuator-24\tools\skillfoxx'
DST1 = r'D:\OpenCode\config\skills'
DST2 = r'C:\Users\Мазай\.agents\skills'
os.makedirs(BASE, exist_ok=True); os.makedirs(DST1, exist_ok=True); os.makedirs(DST2, exist_ok=True)

slugs = sys.argv[1:]
for slug in slugs:
    url = f'https://skillfoxx.ru/api/v1/recipe/{slug}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    d = json.loads(urllib.request.urlopen(req, timeout=40).read().decode('utf-8'))
    rec = d['recipe']; src = rec['source']
    owner, repo, sha = src['owner'], src['repo'], src['commitSha']
    repo_dir = os.path.join(BASE, repo)
    if not os.path.isdir(repo_dir):
        print('cloning', owner, repo, sha[:8])
        subprocess.run(['git', 'init', '-q', repo_dir], check=True)
        subprocess.run(['git', '-C', repo_dir, 'remote', 'add', 'origin', f'https://github.com/{owner}/{repo}.git'], check=True)
        r = subprocess.run(['git', '-C', repo_dir, 'fetch', '--depth', '1', '-q', 'origin', sha], capture_output=True, text=True)
        if r.returncode != 0:
            print('  fetch sha failed:', r.stderr.strip()[:200], '-> fallback clone main')
            shutil.rmtree(repo_dir, ignore_errors=True)
            subprocess.run(['git', 'clone', '--depth', '1', '-q', f'https://github.com/{owner}/{repo}.git', repo_dir], check=True)
        else:
            subprocess.run(['git', '-C', repo_dir, 'checkout', '-q', 'FETCH_HEAD'], check=True)
    n = 0
    for c in rec.get('components', []):
        if c.get('kind') != 'skill':
            print('  skip non-skill', c.get('kind'), c.get('name')); continue
        name = c['name']; rel = c.get('path') or name
        s = os.path.join(repo_dir, rel.replace('/', os.sep))
        if not os.path.isdir(s):
            print('  MISSING', rel); continue
        for dst in (DST1, DST2):
            t = os.path.join(dst, name)
            if os.path.isdir(t):
                shutil.rmtree(t)
            shutil.copytree(s, t)
        n += 1
    print(f'{slug}: installed {n} skills from {owner}/{repo}@{sha[:8]}')
