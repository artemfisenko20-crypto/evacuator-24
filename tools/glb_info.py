# -*- coding: utf-8 -*-
"""glb_info.py - print structure summary of a GLB: nodes, meshes, materials, images."""
import json, struct, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
path = sys.argv[1]
with open(path, 'rb') as f:
    magic, ver, length = struct.unpack('<III', f.read(12))
    clen, ctype = struct.unpack('<II', f.read(8))
    doc = json.loads(f.read(clen))
print('generator', doc.get('asset', {}).get('generator'), 'extensionsUsed', doc.get('extensionsUsed'))
for i, n in enumerate(doc.get('nodes', [])):
    print('node', i, n.get('name'), 'mesh', n.get('mesh'), 'children', n.get('children'),
          'T', n.get('translation'), 'R', n.get('rotation'), 'S', n.get('scale'))
for i, m in enumerate(doc.get('meshes', [])):
    for p in m.get('primitives', []):
        print('mesh', i, m.get('name'), 'mat', p.get('material'), 'attrs', list(p.get('attributes', {}).keys()),
              'tris', doc['accessors'][p['indices']]['count'] // 3 if 'indices' in p else None)
for i, m in enumerate(doc.get('materials', [])):
    pbr = m.get('pbrMetallicRoughness', {})
    print('mat', i, m.get('name'), 'alphaMode', m.get('alphaMode'), 'doubleSided', m.get('doubleSided'),
          'baseTex', pbr.get('baseColorTexture'), 'mrTex', pbr.get('metallicRoughnessTexture'),
          'normalTex', m.get('normalTexture'), 'factor', pbr.get('baseColorFactor'),
          'metal', pbr.get('metallicFactor'), 'rough', pbr.get('roughnessFactor'))
for i, im in enumerate(doc.get('images', [])):
    bv = doc['bufferViews'][im['bufferView']] if 'bufferView' in im else {}
    print('img', i, im.get('name'), im.get('mimeType'), 'bytes', bv.get('byteLength'))
print('textures', doc.get('textures'))
