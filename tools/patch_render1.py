import io
p = r'D:\Projects\evacuator-24\model\render.html'
s = open(p, encoding='utf-8').read()
repl = [
 ("renderer.toneMappingExposure = 1.12;", "renderer.toneMappingExposure = 1.0;"),
 ("scene.environmentIntensity = 0.62;", "scene.environmentIntensity = 0.42;"),
 ("const key = new THREE.DirectionalLight(0xcfe0ff, 2.0);", "const key = new THREE.DirectionalLight(0xcfe0ff, 1.35);"),
 ("const rim = new THREE.DirectionalLight(0x69a7ff, 2.6);", "const rim = new THREE.DirectionalLight(0x69a7ff, 1.0);"),
 ("const rim2 = new THREE.DirectionalLight(0xffa257, 1.2);", "const rim2 = new THREE.DirectionalLight(0xffa257, 0.4);"),
 ("const fill = new THREE.DirectionalLight(0x8fb0d6, 0.5);", "const fill = new THREE.DirectionalLight(0x8fb0d6, 0.22);"),
 ("scene.add(new THREE.HemisphereLight(0x1a3a55, 0x05070a, 0.55));", "scene.add(new THREE.HemisphereLight(0x1a3a55, 0x05070a, 0.3));"),
 ("new THREE.MeshStandardMaterial({ color: 0x070b10, roughness: 0.26, metalness: 0.72, envMapIntensity: 0.5 })", "new THREE.MeshStandardMaterial({ color: 0x05080d, roughness: 0.3, metalness: 0.82, envMapIntensity: 0.3 })"),
 ("const beaconLight = new THREE.PointLight(0xff8a1e, 40, 22, 2);", "const beaconLight = new THREE.PointLight(0xff8a1e, 12, 20, 2);"),
 ("const beaconLight2 = new THREE.PointLight(0xff7a10, 16, 12, 2);", "const beaconLight2 = new THREE.PointLight(0xff7a10, 6, 10, 2);"),
 ("blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.9 }));", "blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.55 }));"),
 ("beaconGlow.scale.set(2.6, 2.6, 1);", "beaconGlow.scale.set(1.5, 1.5, 1);"),
 ("transparent: true, opacity: 0.55 }));\nglowL.position.set", "transparent: true, opacity: 0.3 }));\nglowL.position.set"),
 ("glowL.scale.set(1.2, 1.2, 1);", "glowL.scale.set(0.6, 0.6, 1);"),
 ("const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.55, 0.55, 0.72);", "const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 0.3, 0.5, 0.98);"),
 ("beaconLight.intensity = 8 + 55 * b;", "beaconLight.intensity = 4 + 16 * b;"),
 ("beaconLight2.intensity = 4 + 22 * b;", "beaconLight2.intensity = 2 + 7 * b;"),
 ("beaconGlow.material.opacity = 0.25 + 0.75 * Math.min(1, b);", "beaconGlow.material.opacity = 0.12 + 0.5 * Math.min(1, b);"),
 ("const gs = 1.8 + 1.5 * Math.min(1, b);", "const gs = 1.0 + 0.9 * Math.min(1, b);"),
 ("for (const m of beaconMat) m.emissiveIntensity = 0.9 + 2.6 * b;", "for (const m of beaconMat) m.emissiveIntensity = 0.6 + 1.6 * b;"),
 ("for (const m of headMat) m.emissiveIntensity = 1.4 * hl;", "for (const m of headMat) m.emissiveIntensity = 0.9 * hl;"),
 ("glowL.material.opacity = 0.55 * hl; glowR.material.opacity = 0.55 * hl;", "glowL.material.opacity = 0.3 * hl; glowR.material.opacity = 0.3 * hl;"),
 ("key.intensity = opts.keyLight ?? 2.0;", "key.intensity = opts.keyLight ?? 1.35;"),
 ("rim.intensity = opts.rimLight ?? 2.6;", "rim.intensity = opts.rimLight ?? 1.0;"),
 ("renderer.toneMappingExposure = opts.exposure ?? 1.12;", "renderer.toneMappingExposure = opts.exposure ?? 1.0;"),
 ("bloom.strength = opts.bloom ?? 0.55;", "bloom.strength = opts.bloom ?? 0.3;"),
 ("  hero:   { target: [0, 1.02, 0.15], r: 15.2, rSpeed: -0.45, az: 0.62, azSpeed: 0.085, el: 0.16, elSpeed: 0, fov: 36 },", "  hero:   { target: [0, 1.0, 0.1], r: 11.6, rSpeed: -0.35, az: 0.66, azSpeed: 0.085, el: 0.15, elSpeed: 0, fov: 36 },"),
 ("  front:  { target: [0, 1.02, 0.5], r: 13.2, rSpeed: -0.25, az: 0.0, azSpeed: 0.03, el: 0.1, elSpeed: 0, fov: 35 },", "  front:  { target: [0, 1.02, 0.4], r: 11.0, rSpeed: -0.25, az: 0.0, azSpeed: 0.03, el: 0.1, elSpeed: 0, fov: 35 },"),
 ("  low:    { target: [0, 1.18, 0.5], r: 10.2, rSpeed: -0.2, az: 0.46, azSpeed: 0.06, el: 0.035, elSpeed: 0, fov: 42 },", "  low:    { target: [0, 1.12, 0.5], r: 8.6, rSpeed: -0.2, az: 0.5, azSpeed: 0.06, el: 0.03, elSpeed: 0, fov: 42 },"),
 ("  side:   { target: [0, 1.05, -0.45], r: 12.6, rSpeed: -0.3, az: 1.5, azSpeed: 0.06, el: 0.09, elSpeed: 0, fov: 35 },", "  side:   { target: [0, 1.02, -1.0], r: 12.4, rSpeed: -0.3, az: 1.5, azSpeed: 0.06, el: 0.09, elSpeed: 0, fov: 38 },"),
 ("  rear:   { target: [0, 1.0, -0.6], r: 13.6, rSpeed: -0.3, az: 3.72, azSpeed: 0.07, el: 0.2, elSpeed: 0, fov: 35 },", "  rear:   { target: [0, 1.0, -0.9], r: 11.6, rSpeed: -0.3, az: 3.7, azSpeed: 0.07, el: 0.2, elSpeed: 0, fov: 36 },"),
 ("  closeup:{ target: [0.35, 1.62, 1.2], r: 6.4, rSpeed: -0.18, az: 0.78, azSpeed: 0.07, el: 0.14, elSpeed: 0, fov: 32 },", "  closeup:{ target: [0.25, 1.55, 1.3], r: 5.4, rSpeed: -0.18, az: 0.8, azSpeed: 0.07, el: 0.12, elSpeed: 0, fov: 34 },"),
 ("  rear_detail: { target: [0, 1.05, -2.5], r: 8.2, rSpeed: -0.25, az: 3.7, azSpeed: 0.07, el: 0.28, elSpeed: 0, fov: 33 },", "  rear_detail: { target: [0, 1.05, -2.6], r: 7.6, rSpeed: -0.25, az: 3.72, azSpeed: 0.07, el: 0.28, elSpeed: 0, fov: 35 },"),
 ("  top:    { target: [0, 0.75, -0.3], r: 14.4, rSpeed: -0.3, az: 0.8, azSpeed: 0.1, el: 0.68, elSpeed: 0, fov: 35 },", "  top:    { target: [0, 0.75, -0.6], r: 12.0, rSpeed: -0.3, az: 0.8, azSpeed: 0.1, el: 0.68, elSpeed: 0, fov: 36 },"),
 ("  turntable: { target: [0, 1.05, -0.3], r: 13.8, az: 0.68, azSpeed: 0, el: 0.15, elSpeed: 0, fov: 35, spin: 0.62 },", "  turntable: { target: [0, 1.02, -0.6], r: 11.8, az: 0.68, azSpeed: 0, el: 0.15, elSpeed: 0, fov: 36, spin: 0.62 },"),
 ("  orbit: { target: [0, 1.05, -0.3], r: 12.2, rSpeed: 0, az: 0.55, azSpeed: 0.42, el: 0.13, elSpeed: 0, fov: 35 },", "  orbit: { target: [0, 1.02, -0.6], r: 11.4, rSpeed: 0, az: 0.55, azSpeed: 0.42, el: 0.13, elSpeed: 0, fov: 36 },"),
 ("  const r = (opts.r ?? s.r) + (opts.rSpeed ?? 0) * t;", "  const asp = W / H;\n  const fit = opts.noFit ? 1 : (asp < 0.8 ? Math.pow(0.8 / asp, 0.85) : Math.pow(Math.min(2.0, asp) / 0.8, -0.22));\n  const r = ((opts.r ?? s.r) + (opts.rSpeed ?? 0) * t) * (opts.rScale ?? fit);"),
]
missing = []
for a, b in repl:
    if a not in s:
        missing.append(a[:70])
    s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print('missing:', len(missing))
for m in missing:
    print('MISS', m)
