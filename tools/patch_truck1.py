p = r'D:\Projects\evacuator-24\model\truck.js'
s = open(p, encoding='utf-8').read()
rep = [
# glass
("    glass: mat({ color: 0x0b131c, metalness: 0.9, roughness: 0.07, side: THREE.DoubleSide }),",
 "    glass: mat({ color: 0x07121b, metalness: 0.65, roughness: 0.1, side: THREE.DoubleSide }),"),
("    glassBlue: mat({ color: 0x16324a, metalness: 0.85, roughness: 0.1, side: THREE.DoubleSide }),",
 "    glassBlue: mat({ color: 0x0c2233, metalness: 0.7, roughness: 0.12, side: THREE.DoubleSide }),"),
# windshield block
("""    const ws = new THREE.Mesh(new THREE.PlaneGeometry(1.70, len * 0.84), M.glass);
    ws.rotation.x = ang;
    ws.position.set(0, (b[1] + t[1]) / 2 - 0.02, (b[0] + t[0]) / 2 + 0.022);
    ws.name = 'Windshield'; add(ws);
    // rubber gasket frame
    const frame = new THREE.Mesh(new THREE.PlaneGeometry(1.78, len * 0.90), M.black);
    frame.rotation.x = ang; frame.position.copy(ws.position); frame.position.z -= 0.004; frame.position.y -= 0.003;
    add(frame);""",
"""    const ny = -Math.sin(ang), nz = Math.cos(ang);
    const wy = (b[1] + t[1]) / 2 + ny * 0.060, wz = (b[0] + t[0]) / 2 + nz * 0.060;
    const ws = new THREE.Mesh(new THREE.PlaneGeometry(1.70, len * 0.84), M.glass);
    ws.rotation.x = ang;
    ws.position.set(0, wy, wz);
    ws.name = 'Windshield'; add(ws);
    // rubber gasket frame (чуть больше и чуть глубже)
    const frame = new THREE.Mesh(new THREE.PlaneGeometry(1.78, len * 0.90), M.black);
    frame.rotation.x = ang;
    frame.position.set(0, wy - ny * 0.006, wz - nz * 0.006);
    add(frame);
    // central pillar hint (thin body-colour strip at centre of glass is not needed for a GAZelle)
    // black A-pillar trims along both glass edges
    for (const sx of [-1, 1]) {
      box(0.05, 0.03, len * 0.90, M.black, sx * 0.86, wy, wz, { radius: 0.012, rot: [ang, 0, 0] });
    }"""),
# wipers position (front of windshield base)
("      const wip = box(0.50, 0.022, 0.03, M.black, sx, 1.745, 2.145, { radius: 0.008 });",
 "      const wip = box(0.52, 0.022, 0.03, M.black, sx, 1.70, 2.225, { radius: 0.008 });"),
# roof marker lights forward near roof front
("  for (const lx of [-0.55, 0, 0.55]) box(0.10, 0.03, 0.04, M.amberLight, lx, 2.43, 1.93, { radius: 0.012 });",
 "  for (const lx of [-0.55, 0, 0.55]) box(0.10, 0.03, 0.04, M.amberLight, lx, 2.445, 1.88, { radius: 0.012 });"),
# bumper
("  box(1.98, 0.34, 0.24, M.plastic, 0, 0.84, 2.40, { radius: 0.06, name: 'FrontBumper' });\n  box(1.90, 0.12, 0.20, M.black, 0, 0.64, 2.38, { radius: 0.04 });",
 "  box(1.98, 0.34, 0.24, M.plastic, 0, 0.84, 2.45, { radius: 0.06, name: 'FrontBumper' });\n  box(1.90, 0.12, 0.20, M.black, 0, 0.64, 2.43, { radius: 0.04 });"),
("  box(1.86, 0.05, 0.28, M.black, 0, 0.56, 2.40, { radius: 0.02 });",
 "  box(1.86, 0.05, 0.28, M.black, 0, 0.56, 2.45, { radius: 0.02 });"),
# grille
("  box(0.98, 0.34, 0.05, M.black, 0, 1.24, 2.41, { radius: 0.03, name: 'Grille' });\n  for (let i = 0; i < 4; i++) box(0.88, 0.026, 0.025, M.chrome, 0, 1.13 + i * 0.075, 2.435, { radius: 0.008 });",
 "  box(1.02, 0.36, 0.05, M.black, 0, 1.245, 2.468, { radius: 0.03, name: 'Grille' });\n  for (let i = 0; i < 4; i++) box(0.90, 0.028, 0.025, M.chrome, 0, 1.13 + i * 0.078, 2.494, { radius: 0.008 });"),
("  emblem.rotation.x = Math.PI / 2; emblem.position.set(0, 1.25, 2.445); add(emblem);",
 "  emblem.rotation.x = Math.PI / 2; emblem.position.set(0, 1.25, 2.505); add(emblem);"),
# headlights
("    box(0.38, 0.21, 0.06, M.glass, sx * 0.70, 1.235, 2.415, { radius: 0.05 });\n    const hl = box(0.30, 0.14, 0.04, M.headlight, sx * 0.70, 1.235, 2.445, { radius: 0.045, name: 'Headlight' + (sx > 0 ? 'R' : 'L') });",
 "    box(0.40, 0.23, 0.07, M.black, sx * 0.70, 1.24, 2.462, { radius: 0.055 });\n    const hl = box(0.32, 0.15, 0.05, M.headlight, sx * 0.70, 1.24, 2.488, { radius: 0.05, name: 'Headlight' + (sx > 0 ? 'R' : 'L') });"),
("    box(0.26, 0.03, 0.03, M.amberLight, sx * 0.70, 1.115, 2.455, { radius: 0.012 });",
 "    box(0.28, 0.035, 0.03, M.amberLight, sx * 0.70, 1.115, 2.50, { radius: 0.012 });"),
# plate
("    plate.position.set(0, 0.845, 2.527); plate.name = 'FrontPlate'; add(plate);\n    box(0.56, 0.145, 0.02, M.black, 0, 0.845, 2.515, { radius: 0.02 });",
 "    plate.position.set(0, 0.845, 2.582); plate.name = 'FrontPlate'; add(plate);\n    box(0.56, 0.145, 0.02, M.black, 0, 0.845, 2.57, { radius: 0.02 });"),
# hood decal offset
("    m.position.set(0, (b[1] + t[1]) / 2 + ny * 0.012, (b[0] + t[0]) / 2 + nz * 0.012);",
 "    m.position.set(0, (b[1] + t[1]) / 2 + ny * 0.062, (b[0] + t[0]) / 2 + nz * 0.062);"),
# bed decal & markers
("    for (const lz of [-0.6, -1.6, -2.6]) box(0.02, 0.05, 0.12, M.amberLight, sx * (deckW / 2 + 0.065), deckTop - 0.20, lz, { radius: 0.01 });",
 "    for (const lz of [-2.3, -3.1]) box(0.02, 0.05, 0.12, M.amberLight, sx * (deckW / 2 + 0.065), deckTop - 0.20, lz, { radius: 0.01 });"),
("    const m = new THREE.Mesh(new THREE.PlaneGeometry(2.9, 2.9 * (160 / 2048)), decalMaterial(tex));\n    m.rotation.y = sx * Math.PI / 2;\n    m.position.set(sx * (deckW / 2 + 0.062), deckTop - 0.205, bedCenter - 0.2);",
 "    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.86, 1.86 * (160 / 2048)), decalMaterial(tex));\n    m.rotation.y = sx * Math.PI / 2;\n    m.position.set(sx * (deckW / 2 + 0.062), deckTop - 0.205, bedCenter + 1.98);"),
]
missing = []
for a, b in rep:
    if a not in s:
        missing.append(a[:80])
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print('missing', len(missing))
for m in missing: print('MISS', repr(m))

p2 = r'D:\Projects\evacuator-24\model\render.html'
r = open(p2, encoding='utf-8').read()
rep2 = [
 ("const beaconLight = new THREE.PointLight(0xff8a1e, 12, 20, 2);", "const beaconLight = new THREE.PointLight(0xff8a1e, 8, 18, 2);"),
 ("const beaconLight2 = new THREE.PointLight(0xff7a10, 6, 10, 2);", "const beaconLight2 = new THREE.PointLight(0xff7a10, 4, 9, 2);"),
 ("transparent: true, opacity: 0.55 }));\nbeaconGlow.position", "transparent: true, opacity: 0.4 }));\nbeaconGlow.position"),
 ("beaconGlow.scale.set(1.5, 1.5, 1);", "beaconGlow.scale.set(1.1, 1.1, 1);"),
 ("const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.3, 0.5, 0.98);", "const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.22, 0.45, 1.05);"),
 ("beaconLight.intensity = 4 + 16 * b;", "beaconLight.intensity = 3 + 11 * b;"),
 ("beaconLight2.intensity = 2 + 7 * b;", "beaconLight2.intensity = 1.5 + 4.5 * b;"),
 ("beaconGlow.material.opacity = 0.12 + 0.5 * Math.min(1, b);", "beaconGlow.material.opacity = 0.08 + 0.34 * Math.min(1, b);"),
 ("const gs = 1.0 + 0.9 * Math.min(1, b);", "const gs = 0.8 + 0.65 * Math.min(1, b);"),
 ("for (const m of beaconMat) m.emissiveIntensity = 0.6 + 1.6 * b;", "for (const m of beaconMat) m.emissiveIntensity = 0.5 + 1.2 * b;"),
 ("new THREE.MeshStandardMaterial({ color: 0x05080d, roughness: 0.3, metalness: 0.82, envMapIntensity: 0.3 })", "new THREE.MeshStandardMaterial({ color: 0x05080d, roughness: 0.42, metalness: 0.55, envMapIntensity: 0.16 })"),
 ("  side:   { target: [0, 1.02, -1.0], r: 12.4, rSpeed: -0.3, az: 1.5, azSpeed: 0.06, el: 0.09, elSpeed: 0, fov: 38 },", "  side:   { target: [0, 1.02, -1.05], r: 14.6, rSpeed: -0.3, az: 1.5, azSpeed: 0.06, el: 0.09, elSpeed: 0, fov: 38 },"),
]
missing2 = []
for a, b in rep2:
    if a not in r:
        missing2.append(a[:80])
    r = r.replace(a, b)
open(p2, 'w', encoding='utf-8').write(r)
print('missing2', len(missing2))
for m in missing2: print('MISS2', repr(m))
