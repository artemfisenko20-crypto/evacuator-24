// main.js — hero 3D stage (three.js) + UI interactions for «Эвакуатор 24»
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

const MODEL_URL = 'assets/models/tow-truck-24.glb';
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// ------------------------------------------------------------------ UI: reveal on scroll
(function reveal() {
  const items = document.querySelectorAll('[data-reveal]');
  if (!items.length) return;
  if (reduceMotion || !('IntersectionObserver' in window)) {
    items.forEach((el) => el.classList.add('in'));
    return;
  }
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting) {
        e.target.classList.add('in');
        io.unobserve(e.target);
      }
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
  items.forEach((el) => io.observe(el));
})();

// ------------------------------------------------------------------ UI: header state + mobile nav
(function header() {
  const hdr = document.getElementById('top');
  const onScroll = () => {
    if (hdr) hdr.classList.toggle('is-scrolled', window.scrollY > 24);
  };
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  const burger = document.getElementById('nav-toggle');
  const nav = document.getElementById('main-nav');
  if (burger && nav) {
    const close = () => {
      burger.setAttribute('aria-expanded', 'false');
      document.body.classList.remove('nav-open');
    };
    burger.addEventListener('click', () => {
      const open = burger.getAttribute('aria-expanded') === 'true';
      burger.setAttribute('aria-expanded', String(!open));
      document.body.classList.toggle('nav-open', !open);
    });
    nav.querySelectorAll('a').forEach((a) => a.addEventListener('click', close));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
  }

  // current year in footer
  document.querySelectorAll('[data-year]').forEach((el) => { el.textContent = String(new Date().getFullYear()); });
})();

// ------------------------------------------------------------------ UI: gallery lightbox
(function lightbox() {
  const box = document.getElementById('lightbox');
  if (!box) return;
  const img = box.querySelector('img');
  const cap = box.querySelector('[data-lb-cap]');
  const closeBtn = box.querySelector('[data-lb-close]');
  let lastFocus = null;

  const open = (src, alt, caption) => {
    lastFocus = document.activeElement;
    img.src = src;
    img.alt = alt;
    cap.textContent = caption || '';
    box.hidden = false;
    document.body.classList.add('lb-open');
    closeBtn.focus();
  };
  const close = () => {
    box.hidden = true;
    document.body.classList.remove('lb-open');
    if (lastFocus) lastFocus.focus();
  };
  document.querySelectorAll('[data-lightbox]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const im = btn.querySelector('img');
      open(btn.dataset.lightbox, im ? im.alt : '', btn.dataset.caption || '');
    });
  });
  closeBtn.addEventListener('click', close);
  box.addEventListener('click', (e) => { if (e.target === box) close(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !box.hidden) close(); });
})();

// ------------------------------------------------------------------ 3D stage
(function stage() {
  const root = document.getElementById('stage');
  if (!root) return;
  const canvas = root.querySelector('canvas');
  const loaderEl = root.querySelector('[data-loader]');
  const barEl = root.querySelector('[data-progress]');
  const pctEl = root.querySelector('[data-percent]');
  const hintEl = root.querySelector('[data-hint]');
  const rotateBtn = document.getElementById('btn-rotate');
  const resetBtn = document.getElementById('btn-reset');

  const fallback = (msg) => {
    root.classList.add('stage--fallback', 'is-fallback', 'is-ready');
    root.classList.remove('is-loading');
    if (msg) console.warn('[stage]', msg);
  };

  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' });
  } catch (err) {
    fallback('WebGL unavailable');
    return;
  }
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.02;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(27, 1, 0.1, 80);

  // studio environment for crisp paint reflections
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new RoomEnvironment();
  const envTex = pmrem.fromScene(envScene, 0.035).texture;
  scene.environment = envTex;
  scene.environmentIntensity = 0.52;

  // ---- lights: warm key, cool rim, amber hazard accent
  const hemi = new THREE.HemisphereLight(0x9db9ff, 0x05070b, 0.45);
  scene.add(hemi);

  const key = new THREE.DirectionalLight(0xfff0dc, 3.1);
  key.position.set(-4.6, 6.8, 5.2);
  key.target.position.set(0, 0.8, 0.2);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.left = -5.2;
  key.shadow.camera.right = 5.2;
  key.shadow.camera.top = 5.2;
  key.shadow.camera.bottom = -5.2;
  key.shadow.camera.near = 1;
  key.shadow.camera.far = 24;
  key.shadow.bias = -0.0004;
  key.shadow.normalBias = 0.035;
  key.shadow.radius = 3;
  scene.add(key, key.target);

  const rim = new THREE.DirectionalLight(0x6ea8ff, 2.6);
  rim.position.set(5.0, 4.2, -5.6);
  rim.target.position.set(0, 1.0, 0);
  scene.add(rim, rim.target);

  const amber = new THREE.SpotLight(0xff9420, 260, 16, 0.75, 0.75, 1.7);
  amber.position.set(-3.2, 4.0, 2.2);
  amber.target.position.set(-0.2, 0.7, 0.5);
  scene.add(amber, amber.target);

  const amber2 = new THREE.PointLight(0xff8a14, 18, 9, 1.8);
  amber2.position.set(0, 2.75, -1.25);
  scene.add(amber2);

  // ---- floor: dark wet-look disc with soft falloff
  const floorGeo = new THREE.CircleGeometry(26, 72);
  const floorMat = new THREE.MeshStandardMaterial({
    color: 0x060a10, roughness: 0.62, metalness: 0.12, envMapIntensity: 0.05,
    transparent: true, opacity: 0.86, alphaMap: null,
  });
  const floor = new THREE.Mesh(floorGeo, floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  floor.position.y = -0.002;
  // the lit floor disc reflected the studio lights and washed out the dark stage: keep the CSS glow + blob shadow instead
  floor.visible = false;
  scene.add(floor);

  // soft radial contact shadow (fake ambient occlusion under the truck)
  const shCanvas = document.createElement('canvas');
  shCanvas.width = 256; shCanvas.height = 256;
  const sctx = shCanvas.getContext('2d');
  const grad = sctx.createRadialGradient(128, 128, 8, 128, 128, 126);
  grad.addColorStop(0, 'rgba(0,0,0,0.85)');
  grad.addColorStop(0.45, 'rgba(0,0,0,0.5)');
  grad.addColorStop(1, 'rgba(0,0,0,0)');
  sctx.fillStyle = grad;
  sctx.fillRect(0, 0, 256, 256);
  const shTex = new THREE.CanvasTexture(shCanvas);
  const blob = new THREE.Mesh(
    new THREE.PlaneGeometry(4.4, 8.4),
    new THREE.MeshBasicMaterial({ map: shTex, transparent: true, depthWrite: false, opacity: 0.85 })
  );
  blob.rotation.x = -Math.PI / 2;
  blob.position.set(0, 0.004, 0.25);
  blob.renderOrder = 1;
  scene.add(blob);

  // ---- controls + camera home
  const HOME = { target: new THREE.Vector3(0, 0.98, 0.28), az: -0.62, polar: 1.32, dist: 9.8 };
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = 0.075;
  controls.enablePan = false;
  controls.enableZoom = false;
  controls.rotateSpeed = 0.62;
  controls.minPolarAngle = 0.55;
  controls.maxPolarAngle = 1.535;
  controls.target.copy(HOME.target);
  controls.touches = { ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.ROTATE };

  let homeDist = HOME.dist;
  const placeHome = (instant = true) => {
    const sph = new THREE.Spherical(HOME.dist, HOME.polar, HOME.az);
    camera.position.setFromSpherical(sph).add(HOME.target);
    if (instant) {
      camera.lookAt(HOME.target);
      controls.target.copy(HOME.target);
      controls.update();
    }
  };
  const fit = () => {
    const w = root.clientWidth, h = root.clientHeight;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    // keep the whole truck in frame on narrow / portrait containers
    const a = camera.aspect;
    HOME.dist = homeDist = 9.8 * (a >= 1.45 ? 1 : Math.pow(1.45 / a, 0.86));
    HOME.dist = Math.min(HOME.dist, 17.5);
    const sph = new THREE.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
    if (sph.radius) {
      sph.radius = HOME.dist;
      camera.position.setFromSpherical(sph).add(controls.target);
    }
  };

  // ---- auto-rotate toggle
  let auto = !reduceMotion;
  const syncRotateBtn = () => {
    if (!rotateBtn) return;
    rotateBtn.setAttribute('aria-pressed', String(auto));
    rotateBtn.classList.toggle('is-on', auto);
    rotateBtn.querySelector('[data-label]').textContent = auto ? 'Автоповорот: вкл' : 'Автоповорот: выкл';
  };
  controls.autoRotate = auto;
  controls.autoRotateSpeed = -0.55;
  syncRotateBtn();
  if (rotateBtn) {
    rotateBtn.addEventListener('click', () => {
      auto = !auto;
      controls.autoRotate = auto;
      syncRotateBtn();
    });
  }
  let resetAnim = null;
  if (resetBtn) {
    resetBtn.addEventListener('click', () => {
      const from = new THREE.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
      const to = new THREE.Spherical(HOME.dist, HOME.polar, HOME.az);
      // shortest azimuth path
      let dTheta = to.theta - from.theta;
      while (dTheta > Math.PI) dTheta -= Math.PI * 2;
      while (dTheta < -Math.PI) dTheta += Math.PI * 2;
      resetAnim = { from, toTheta: from.theta + dTheta, t0: performance.now(), dur: reduceMotion ? 1 : 650 };
    });
  }

  // hint hides after first interaction
  let hinted = false;
  const hideHint = () => {
    if (hinted) return;
    hinted = true;
    if (hintEl) hintEl.classList.add('is-hidden');
  };
  canvas.addEventListener('pointerdown', hideHint, { passive: true });
  canvas.addEventListener('wheel', hideHint, { passive: true });
  canvas.addEventListener('touchstart', hideHint, { passive: true });

  // ---- model
  const truck = new THREE.Group();
  scene.add(truck);
  let modelReady = false;
  let introT0 = 0;

  const url = new URL(MODEL_URL, document.baseURI).href;
  const loader = new GLTFLoader();
  loader.load(url, (gltf) => {
    const model = gltf.scene;
    const box = new THREE.Box3().setFromObject(model);
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    model.position.x -= center.x;
    model.position.z -= center.z;
    model.position.y -= box.min.y;
    model.traverse((o) => {
      if (!o.isMesh) return;
      const m = o.material;
      const name = (m && m.name) || '';
      if (m && m.transparent) {
        m.depthWrite = false;
        m.side = THREE.DoubleSide;
        o.castShadow = false;
        o.renderOrder = 4;
        if (name.includes('Glass_Window')) { m.opacity = 0.74; m.roughness = 0.06; }
        if (name.includes('Glass_Clear')) { m.opacity = 0.2; }
      } else if (name.startsWith('Decal')) {
        o.castShadow = false;
        o.receiveShadow = false;
      } else {
        o.castShadow = true;
        o.receiveShadow = true;
      }
      if (m && name.startsWith('Decal')) { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; }
    });
    truck.add(model);
    // foot print for the contact shadow: stretch along Z for the truck length
    blob.scale.set(1, Math.min(1.25, 0.82 + size.z / 30), 1);

    modelReady = true;
    introT0 = performance.now();
    truck.scale.setScalar(reduceMotion ? 1 : 0.9);
    root.classList.remove('is-loading');
    root.classList.add('is-ready');
    if (loaderEl) loaderEl.setAttribute('aria-hidden', 'true');
    fit();
  }, (ev) => {
    if (ev && ev.total && barEl && pctEl) {
      const p = Math.min(100, Math.round((ev.loaded / ev.total) * 100));
      barEl.style.transform = `scaleX(${p / 100})`;
      pctEl.textContent = p + '%';
    }
  }, (err) => fallback(err && err.message ? err.message : 'model load error'));

  // ---- render loop (paused when stage is off-screen)
  let visible = true;
  if ('IntersectionObserver' in window) {
    new IntersectionObserver((es) => {
      visible = es[0].isIntersecting;
      if (visible) kick();
    }, { threshold: 0.02 }).observe(root);
  }
  const clock = new THREE.Clock();
  let running = false;
  const easeOut = (t) => 1 - Math.pow(1 - t, 3);
  function frame() {
    if (!visible || document.hidden) { running = false; return; }
    const dt = Math.min(clock.getDelta(), 0.05);
    const now = performance.now();

    if (resetAnim) {
      const k = Math.min(1, (now - resetAnim.t0) / resetAnim.dur);
      const e = easeOut(k);
      const s = new THREE.Spherical(
        THREE.MathUtils.lerp(resetAnim.from.radius, HOME.dist, e),
        THREE.MathUtils.lerp(resetAnim.from.phi, HOME.polar, e),
        THREE.MathUtils.lerp(resetAnim.from.theta, resetAnim.toTheta, e),
      );
      camera.position.setFromSpherical(s).add(controls.target);
      if (k >= 1) resetAnim = null;
    }
    controls.update(dt);

    if (modelReady) {
      const k = reduceMotion ? 1 : Math.min(1, (now - introT0) / 1100);
      const s = 0.9 + 0.1 * easeOut(k);
      truck.scale.setScalar(s);
      if (!reduceMotion && k < 1) truck.rotation.y = -0.12 * (1 - easeOut(k));
    }
    // gentle beacon pulse for amber accent light
    const t = now * 0.001;
    amber2.intensity = 14 + 7 * (0.5 + 0.5 * Math.sin(t * 3.2));

    renderer.render(scene, camera);
    if (!running) { running = true; }
    requestAnimationFrame(frame);
  }
  function kick() {
    if (!running) { clock.getDelta(); requestAnimationFrame(frame); }
  }

  placeHome(true);
  fit();
  placeHome(true);
  window.addEventListener('resize', () => { fit(); }, { passive: true });
  if (root.clientWidth > 0) kick();
  // make sure the loop starts once layout is settled
  requestAnimationFrame(() => { fit(); if (!modelReady) placeHome(true); kick(); });
})();
