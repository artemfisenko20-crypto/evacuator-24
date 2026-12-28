import os, shutil, sys
BASE = r'D:\Projects\evacuator-24\tools\skillfoxx'
DSTS = [r'D:\OpenCode\config\skills', r'C:\Users\Мазай\.agents\skills']

def install_dir(src, name):
    for dst in DSTS:
        t = os.path.join(dst, name)
        if os.path.isdir(t):
            shutil.rmtree(t)
        shutil.copytree(src, t)
    print('installed', name)

# 1) el4cteo/blender-skills: actual skills live in .claude/skills
src_root = os.path.join(BASE, 'blender-skills', '.claude', 'skills')
names = sorted(os.listdir(src_root))
wanted = ['blender-core', 'blender-hardsurface-modeling', 'blender-pbr-materials', 'blender-lighting-lookdev',
          'blender-export-pipelines', 'blender-game-optimization', 'blender-asset-qa', 'blender-rendering',
          'blender-scene-setup', 'blender-retopology-uv', 'blender-texturing', 'blender-texture-baking',
          'blender-workflow-recipes', 'blender-pipeline-automation']
for n in wanted:
    p = os.path.join(src_root, n)
    if os.path.isdir(p):
        install_dir(p, n)
    else:
        print('MISSING', n)

# 2) text-to-3d-asset: root is the skill
p = os.path.join(BASE, 'unreal-game-assets-creation-skill')
install_dir(p, 'text-to-3d-asset')

# 3) arjun988/blender-skills: copy a few extra useful ones beyond the 2 installed
src2 = os.path.join(BASE, 'blender-skills', '.claude', 'skills') if os.path.isdir(os.path.join(BASE, 'blender-skills', '.claude', 'skills')) else None
alt = os.path.join(BASE, 'blender-skills', 'blender-skills', '.claude', 'skills')
if not src2 and os.path.isdir(alt):
    src2 = alt
print('arjun source:', src2)
if src2:
    for n in ['asset-optimization', 'export-pipeline', 'collision-proxy', 'lighting', 'materials']:
        p = os.path.join(src2, n)
        if os.path.isdir(p):
            install_dir(p, 'arjun-' + n)
        else:
            print('no arjun', n)
