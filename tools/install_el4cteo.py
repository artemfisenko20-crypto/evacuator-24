import os, shutil, subprocess
BASE = r'D:\Projects\evacuator-24\tools\skillfoxx'
repo_dir = os.path.join(BASE, 'blender-skills-el4cteo')
if not os.path.isdir(repo_dir):
    subprocess.run(['git', 'init', '-q', repo_dir], check=True)
    subprocess.run(['git', '-C', repo_dir, 'remote', 'add', 'origin', 'https://github.com/el4cteo/blender-skills.git'], check=True)
    r = subprocess.run(['git', '-C', repo_dir, 'fetch', '--depth', '1', '-q', 'origin', 'fb92cfb4cc5a238c22113a6a230b09f535bd0656'], capture_output=True, text=True)
    if r.returncode != 0:
        print('fetch sha failed', r.stderr[:200])
        shutil.rmtree(repo_dir, ignore_errors=True)
        subprocess.run(['git', 'clone', '--depth', '1', '-q', 'https://github.com/el4cteo/blender-skills.git', repo_dir], check=True)
    else:
        subprocess.run(['git', '-C', repo_dir, 'checkout', '-q', 'FETCH_HEAD'], check=True)
print(sorted(os.listdir(repo_dir)))
for cand in ['skills', os.path.join('.claude', 'skills'), 'blender-skills']:
    p = os.path.join(repo_dir, cand)
    if os.path.isdir(p):
        print('FOUND', cand, sorted(os.listdir(p))[:40])
        src_root = p
        break
else:
    src_root = None
DSTS = [r'D:\OpenCode\config\skills', r'C:\Users\Мазай\.agents\skills']
if src_root:
    names = sorted(os.listdir(src_root))
    want_prefix = ['blender-core', 'blender-hardsurface-modeling', 'blender-pbr-materials', 'blender-lighting-lookdev',
                   'blender-export-pipelines', 'blender-game-optimization', 'blender-asset-qa', 'blender-rendering',
                   'blender-scene-setup', 'blender-retopology-uv', 'blender-texturing', 'blender-texture-baking',
                   'blender-workflow-recipes', 'blender-pipeline-automation']
    n = 0
    for name in names:
        if name in want_prefix or not want_prefix:
            s = os.path.join(src_root, name)
            if not os.path.isdir(s): continue
            for dst in DSTS:
                t = os.path.join(dst, name)
                if os.path.isdir(t): shutil.rmtree(t)
                shutil.copytree(s, t)
            n += 1
    print('installed', n, 'of', len(names))
