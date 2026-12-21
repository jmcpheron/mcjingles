// The 3D viewer. A cookie is a height map: one number per grid point saying how
// tall the cookie stands there. From that one grid this file builds either the
// cookie or the mold that would press it (the same surface upside down and
// mirrored, cut into a plate).

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const DOUGH_PALE = new THREE.Color('#ecd193');
const DOUGH_GOLD = new THREE.Color('#c48a41');
const PLASTIC = new THREE.Color('#b9352f');
const SUGAR = ['#c3252b', '#c3252b', '#1f7a4d', '#1f7a4d', '#fffaf0'];

let shapesPromise = null;

/** The list of shapes and mold settings written by `mcjingles site`. */
export function loadShapes(root) {
  shapesPromise ??= fetch(`${root}data/shapes.json`).then((r) => {
    if (!r.ok) throw new Error(`could not load the shape list (${r.status})`);
    return r.json();
  });
  return shapesPromise;
}

/** One shape's height map, in millimetres. Row 0 is the bottom of the drawing. */
export async function loadGrid(root, shape, part = shape) {
  const r = await fetch(`${root}${part.heights}`);
  if (!r.ok) throw new Error(`could not load ${shape.name} (${r.status})`);
  const raw = new Uint16Array(await r.arrayBuffer());
  if (raw.length !== part.nx * part.ny) throw new Error(`${shape.name}: height map is the wrong size`);
  const h = new Float32Array(raw.length);
  for (let i = 0; i < raw.length; i++) h[i] = raw[i] / shape.units_per_mm;
  return { h, nx: part.nx, ny: part.ny, res: shape.res_mm };
}

/** The stamp that presses a shape's pattern, as it sits on the printer: back down, pattern up. */
export function loadStamp(root, shape) {
  return loadGrid(root, shape, shape.stamp);
}

/** A grid surface. `height(col, row)` gives y; cells where `keep` is false are left out. */
function surface(nx, ny, res, height, keep, colour) {
  const pos = new Float32Array(nx * ny * 3);
  const col = colour ? new Float32Array(nx * ny * 3) : null;
  const c = new THREE.Color();
  for (let r = 0; r < ny; r++) {
    for (let q = 0; q < nx; q++) {
      const i = (r * nx + q) * 3;
      pos[i] = (q - (nx - 1) / 2) * res;
      pos[i + 1] = height(q, r);
      pos[i + 2] = -(r - (ny - 1) / 2) * res;
      if (col) {
        colour(q, r, c);
        col[i] = c.r; col[i + 1] = c.g; col[i + 2] = c.b;
      }
    }
  }
  const index = [];
  for (let r = 0; r < ny - 1; r++) {
    for (let q = 0; q < nx - 1; q++) {
      if (keep && !keep(q, r)) continue;
      const a = r * nx + q, b = a + 1, d = a + nx, e = d + 1;
      index.push(a, b, e, a, e, d);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  if (col) g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setIndex(index);
  g.computeVertexNormals();
  return g;
}

export function cookieGeometry(grid) {
  const { h, nx, ny, res } = grid;
  let top = 0;
  for (let i = 0; i < h.length; i++) if (h[i] > top) top = h[i];
  const at = (q, r) => h[r * nx + q];
  // Baked colour: golden at the thin edges, pale on the flat top.
  const colour = (q, r, c) => {
    const t = Math.min(1, at(q, r) / (0.8 * top || 1));
    c.copy(DOUGH_GOLD).lerp(DOUGH_PALE, t * t * (3 - 2 * t));
  };
  const keep = (q, r) => at(q, r) > 0 || at(q + 1, r) > 0 || at(q, r + 1) > 0 || at(q + 1, r + 1) > 0;
  return surface(nx, ny, res, at, keep, colour);
}

function roundedRect(w, d, radius) {
  const x = w / 2, y = d / 2, r = Math.min(radius, x, y);
  const s = new THREE.Shape();
  s.moveTo(-x + r, -y);
  s.lineTo(x - r, -y); s.absarc(x - r, -y + r, r, -Math.PI / 2, 0);
  s.lineTo(x, y - r); s.absarc(x - r, y - r, r, 0, Math.PI / 2);
  s.lineTo(-x + r, y); s.absarc(-x + r, y - r, r, Math.PI / 2, Math.PI);
  s.lineTo(-x, -y + r); s.absarc(-x + r, -y + r, r, Math.PI, 1.5 * Math.PI);
  return s;
}

/** The press mold: a plate with the cookie cut into it, mirrored left to right. */
export function moldGroup(grid, opts, material) {
  const { h, nx, ny, res } = grid;
  let deepest = 0;
  for (let i = 0; i < h.length; i++) if (h[i] > deepest) deepest = h[i];
  const thick = deepest + opts.base;
  const group = new THREE.Group();

  // The cavity: thickness minus the cookie, with columns reversed (the mirror).
  const cavity = surface(nx, ny, res, (q, r) => thick - h[r * nx + (nx - 1 - q)]);
  group.add(new THREE.Mesh(cavity, material));

  // The flat rim around it, and the plate's sides.
  const tw = (nx - 1) * res, td = (ny - 1) * res;
  const w = tw + 2 * opts.margin, d = td + 2 * opts.margin;
  const outline = roundedRect(w, d, opts.corner);
  const hole = new THREE.Path();
  hole.moveTo(-tw / 2, -td / 2); hole.lineTo(-tw / 2, td / 2); hole.lineTo(tw / 2, td / 2); hole.lineTo(tw / 2, -td / 2); hole.closePath();
  outline.holes.push(hole);
  const rim = new THREE.ShapeGeometry(outline, 12);
  rim.rotateX(-Math.PI / 2);
  rim.translate(0, thick, 0);
  group.add(new THREE.Mesh(rim, material));

  const pts = roundedRect(w, d, opts.corner).getPoints(12);
  const n = pts.length;
  const pos = new Float32Array(n * 2 * 3);
  const index = [];
  for (let i = 0; i < n; i++) {
    pos.set([pts[i].x, thick, -pts[i].y, pts[i].x, 0, -pts[i].y], i * 6);
    const a = i * 2, b = ((i + 1) % n) * 2;
    index.push(a, a + 1, b + 1, a, b + 1, b);
  }
  const side = new THREE.BufferGeometry();
  side.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  side.setIndex(index);
  side.computeVertexNormals();
  group.add(new THREE.Mesh(side, material));

  group.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  group.userData.size = Math.hypot(w, d, thick);
  return group;
}

// A small repeatable random-number generator, so the sugar lands the same way every time.
function mulberry(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Sanding sugar, scattered evenly at random. Not a simulation (that comes later). */
export function sugarMesh(grid, perSquareCm = 14) {
  const { h, nx, ny, res } = grid;
  let top = 0, cells = 0;
  for (let i = 0; i < h.length; i++) { if (h[i] > top) top = h[i]; if (h[i] > 0) cells++; }
  const count = Math.round((cells * res * res) / 100 * perSquareCm);
  const rand = mulberry(nx * 7919 + ny * 104729 + cells);
  const geo = new THREE.BoxGeometry(0.75, 0.55, 0.6);
  const mat = new THREE.MeshStandardMaterial({ roughness: 0.25, metalness: 0 });
  const mesh = new THREE.InstancedMesh(geo, mat, count);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), s = new THREE.Vector3(), p = new THREE.Vector3();
  const colour = new THREE.Color();
  let placed = 0, tries = 0;
  while (placed < count && tries < count * 40) {
    tries++;
    const fx = rand() * (nx - 1), fy = rand() * (ny - 1);
    const hh = h[Math.round(fy) * nx + Math.round(fx)];
    if (hh < 0.45 * top) continue; // keep it off the walls
    p.set((fx - (nx - 1) / 2) * res, hh + 0.18, -(fy - (ny - 1) / 2) * res);
    e.set(rand() * 0.9, rand() * Math.PI * 2, rand() * 0.9);
    const k = 0.7 + rand() * 0.7;
    m.compose(p, q.setFromEuler(e), s.set(k, k, k));
    mesh.setMatrixAt(placed, m);
    mesh.setColorAt(placed, colour.set(SUGAR[Math.floor(rand() * SUGAR.length)]));
    placed++;
  }
  mesh.count = placed;
  mesh.castShadow = true;
  return mesh;
}

/** Corner-to-corner size of the part of the grid that actually has cookie on it, in mm. */
function cookieSpan(grid) {
  const { h, nx, ny, res } = grid;
  let x1 = -1, y1 = -1;
  for (let r = 0; r < ny; r++) {
    for (let q = 0; q < nx; q++) {
      if (h[r * nx + q] <= 0) continue;
      // Measure from the middle of the grid, since that is where the camera looks.
      const dx = Math.abs(q - (nx - 1) / 2), dy = Math.abs(r - (ny - 1) / 2);
      if (dx > x1) x1 = dx;
      if (dy > y1) y1 = dy;
    }
  }
  if (x1 < 0) return 30;
  return Math.max(24, 2 * Math.hypot(x1 * res, y1 * res) + 6);
}

function button(label, pressed) {
  const b = document.createElement('button');
  b.type = 'button';
  b.textContent = label;
  b.setAttribute('aria-pressed', String(pressed));
  return b;
}

export class Viewer {
  /**
   * @param {HTMLElement} el  the box to draw in
   * @param {object} opts  { mode: 'cookie'|'mold', sugar: bool, spin: bool, mold: {base, margin, corner} }
   */
  constructor(el, opts = {}) {
    this.el = el;
    this.mode = opts.mode || 'cookie';
    this.sugar = opts.sugar ?? true;
    this.spin = !!opts.spin;
    this.moldOpts = { base: 2.4, margin: 6, corner: 6, ...(opts.mold || {}) };
    this.grid = null;
    this.framed = false;

    try {
      this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    } catch {
      this.message('This browser could not start 3D graphics, so there is no model to show here.');
      return;
    }
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    el.appendChild(this.renderer.domElement);
    this.renderer.domElement.setAttribute('role', 'img');

    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(30, 1, 1, 2000);
    this.scene.add(new THREE.HemisphereLight('#fff8ea', '#cdb88c', 0.95));
    this.sun = new THREE.DirectionalLight('#ffffff', 2.0);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(1024, 1024);
    this.sun.shadow.bias = -0.0015;
    this.sun.shadow.normalBias = 0.05;
    this.scene.add(this.sun, this.sun.target);

    const ground = new THREE.Mesh(new THREE.PlaneGeometry(2000, 2000), new THREE.ShadowMaterial({ opacity: 0.22 }));
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    this.scene.add(ground);

    this.cookieMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, metalness: 0 });
    this.moldMat = new THREE.MeshStandardMaterial({ color: PLASTIC, roughness: 0.48, metalness: 0 });
    this.model = new THREE.Group();
    this.scene.add(this.model);

    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.enablePan = false;
    // No zooming: the mouse wheel and two-finger swipes should scroll the page, not the model.
    this.controls.enableZoom = false;
    // Let an up-and-down swipe scroll the page on a phone; a sideways drag turns the model.
    this.renderer.domElement.style.touchAction = 'pan-y';
    this.controls.minPolarAngle = 0.05;
    this.controls.maxPolarAngle = 1.48;
    this.controls.autoRotate = this.spin;
    this.controls.autoRotateSpeed = 1.1;
    this.controls.addEventListener('start', () => { this.controls.autoRotate = false; });

    this.buildBar(opts.controls !== 'none');
    new ResizeObserver(() => this.resize()).observe(el);
    this.visible = true;
    new IntersectionObserver((entries) => { this.visible = entries[0].isIntersecting; }).observe(el);
    this.resize();
    this.renderer.setAnimationLoop(() => {
      if (!this.visible) return;
      this.controls.update();
      this.renderer.render(this.scene, this.camera);
    });
  }

  message(text) {
    const div = document.createElement('div');
    div.className = 'viewer-msg';
    div.textContent = text;
    this.el.appendChild(div);
  }

  buildBar(show) {
    if (!show) return;
    const bar = document.createElement('div');
    bar.className = 'viewer-bar';
    const seg = document.createElement('div');
    seg.className = 'seg';
    seg.setAttribute('role', 'group');
    seg.setAttribute('aria-label', 'What to show');
    this.modeButtons = {};
    for (const [mode, label] of [['cookie', 'Cookie'], ['mold', 'Mold']]) {
      const b = button(label, mode === this.mode);
      b.addEventListener('click', () => this.setMode(mode));
      this.modeButtons[mode] = b;
      seg.appendChild(b);
    }
    const sugarSeg = document.createElement('div');
    sugarSeg.className = 'seg';
    this.sugarButton = button('Sugar', this.sugar);
    this.sugarButton.addEventListener('click', () => { this.sugar = !this.sugar; this.rebuild(); });
    sugarSeg.appendChild(this.sugarButton);
    bar.append(seg, sugarSeg);
    this.el.appendChild(bar);
  }

  resize() {
    if (!this.renderer) return;
    const w = this.el.clientWidth, h = this.el.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    if (this.grid && !this.framed) this.frame();
  }

  setMode(mode) {
    if (mode === this.mode) return;
    this.mode = mode;
    this.framed = false;
    this.rebuild();
  }

  /** Show a new height map. Keeps the camera where it is unless `reframe` is set. */
  setGrid(grid, { reframe = true, label = '', stamp = null } = {}) {
    this.grid = grid;
    // With a stamp to show, the second view is the stamp; without one, a press mold made from the cookie.
    this.stamp = stamp;
    if (this.modeButtons) this.modeButtons.mold.textContent = stamp ? 'Stamp' : 'Mold';
    if (reframe) this.framed = false;
    if (label && this.renderer) this.renderer.domElement.setAttribute('aria-label', label);
    this.rebuild();
  }

  rebuild() {
    if (!this.renderer || !this.grid) return;
    for (const child of [...this.model.children]) {
      this.model.remove(child);
      child.traverse?.((o) => { if (o.geometry) o.geometry.dispose(); });
    }
    let size;
    if (this.mode === 'mold' && this.stamp) {
      const mesh = new THREE.Mesh(cookieGeometry(this.stamp), this.moldMat);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      this.model.add(mesh);
      size = cookieSpan(this.stamp);
    } else if (this.mode === 'mold') {
      const mold = moldGroup(this.grid, this.moldOpts, this.moldMat);
      size = mold.userData.size;
      this.model.add(mold);
    } else {
      const mesh = new THREE.Mesh(cookieGeometry(this.grid), this.cookieMat);
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      this.model.add(mesh);
      if (this.sugar) this.model.add(sugarMesh(this.grid));
      size = cookieSpan(this.grid);
    }
    this.size = size;
    if (this.modeButtons) for (const [m, b] of Object.entries(this.modeButtons)) b.setAttribute('aria-pressed', String(m === this.mode));
    if (this.sugarButton) {
      this.sugarButton.setAttribute('aria-pressed', String(this.sugar));
      this.sugarButton.parentElement.hidden = this.mode === 'mold';
    }
    if (!this.framed) this.frame();
  }

  frame() {
    const r = this.size / 2;
    const fov = THREE.MathUtils.degToRad(this.camera.fov);
    const fit = Math.min(1, this.camera.aspect);
    const dist = (r / Math.sin(fov / 2) / fit) * 0.98;
    const elev = THREE.MathUtils.degToRad(54), turn = THREE.MathUtils.degToRad(-8);
    this.camera.position.set(dist * Math.cos(elev) * Math.sin(turn), dist * Math.sin(elev), dist * Math.cos(elev) * Math.cos(turn));
    this.controls.target.set(0, 2, 0);
    this.controls.minDistance = dist * 0.45;
    this.controls.maxDistance = dist * 2.2;
    this.camera.near = dist / 50;
    this.camera.far = dist * 20;
    this.camera.updateProjectionMatrix();
    this.sun.position.set(-r * 1.4, r * 3.2, r * 1.6);
    const cam = this.sun.shadow.camera;
    cam.left = cam.bottom = -r * 1.5;
    cam.right = cam.top = r * 1.5;
    cam.near = 1;
    cam.far = r * 8;
    cam.updateProjectionMatrix();
    this.controls.update();
    this.framed = true;
  }
}

/** Turn every `<div class="viewer" data-shape="...">` on the page into a live model. */
export async function startViewers(root, scope = document) {
  const boxes = [...scope.querySelectorAll('.viewer[data-shape]:not([data-started])')];
  if (!boxes.length) return;
  let data;
  try {
    data = await loadShapes(root);
  } catch (err) {
    for (const el of boxes) el.textContent = `The 3D models did not load (${err.message}).`;
    return;
  }
  const mold = { base: data.params.base_mm, margin: data.params.margin_mm, corner: data.params.plate_corner_mm };
  for (const el of boxes) {
    el.dataset.started = '1';
    const shape = data.shapes.find((s) => s.name === el.dataset.shape);
    if (!shape) { el.textContent = `No shape called "${el.dataset.shape}".`; continue; }
    const viewer = new Viewer(el, {
      mode: el.dataset.mode || 'cookie',
      sugar: el.dataset.sugar !== '0',
      spin: el.dataset.spin === '1',
      controls: el.dataset.controls,
      mold,
    });
    Promise.all([loadGrid(root, shape), shape.stamp ? loadStamp(root, shape) : null])
      .then(([grid, stamp]) => viewer.setGrid(grid, {
        stamp,
        label: `3D model of the ${shape.title.toLowerCase()} cookie and its stamp. Drag to turn it.`,
      }))
      .catch((err) => viewer.message(`This model did not load (${err.message}).`));
  }
}

export function siteRoot() {
  return document.getElementById('main')?.dataset.root || './';
}
