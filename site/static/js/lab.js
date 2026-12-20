// The Shape Lab: draw a cookie, see the cookie and its mold in 3D.
//
// This is the same recipe the real mold builder uses, redone in the browser at
// a coarser grid: measure how far each point is from the edge of the drawing,
// turn that into a wall that leans, rounds over and goes flat, then add the
// ridges on top.

import { Viewer, loadGrid, loadShapes, siteRoot } from './viewer.js';

const N = 208;          // grid points per side
const RES = 0.25;       // millimetres per grid point: a 52 mm square
const PX = 2;           // drawing-pad pixels per grid point
const SIZE = N * PX;
const STORE = 'mcjingles-lab-v1';

const $ = (id) => document.getElementById(id);
const root = siteRoot();

// ---------- distance to the edge of a drawing ----------

// Felzenszwalb and Huttenlocher's exact distance transform, one row or column at a time.
function edt1d(f, n, d, v, z) {
  let k = 0;
  v[0] = 0; z[0] = -Infinity; z[1] = Infinity;
  for (let q = 1; q < n; q++) {
    let s;
    do {
      const p = v[k];
      s = (f[q] + q * q - (f[p] + p * p)) / (2 * q - 2 * p);
    } while (s <= z[k] && --k >= 0);
    k++;
    v[k] = q; z[k] = s; z[k + 1] = Infinity;
  }
  k = 0;
  for (let q = 0; q < n; q++) {
    while (z[k + 1] < q) k++;
    const p = v[k];
    d[q] = (q - p) * (q - p) + f[p];
  }
}

/**
 * How far inside the drawing each grid point is, in mm.
 *
 * `mask` has one entry per pad pixel (finer than the grid). Distances are
 * measured at that finer scale, averaged down to the grid, and lightly
 * smoothed, so a steep wall does not show the pixels it was drawn with.
 */
function insideDistance(mask) {
  const M = SIZE, BIG = 1e12, step = RES / PX;
  const f = new Float64Array(M), d = new Float64Array(M), z = new Float64Array(M + 1);
  const v = new Int32Array(M);
  const tmp = new Float64Array(M * M);
  for (let x = 0; x < M; x++) {
    for (let y = 0; y < M; y++) f[y] = mask[y * M + x] ? BIG : 0;
    edt1d(f, M, d, v, z);
    for (let y = 0; y < M; y++) tmp[y * M + x] = d[y];
  }
  const fine = new Float32Array(M * M);
  for (let y = 0; y < M; y++) {
    for (let x = 0; x < M; x++) f[x] = tmp[y * M + x];
    edt1d(f, M, d, v, z);
    // Half a pixel back, because the true edge runs between pixels.
    for (let x = 0; x < M; x++) fine[y * M + x] = mask[y * M + x] ? Math.max(0, Math.sqrt(d[x]) - 0.5) * step : 0;
  }
  const coarse = new Float32Array(N * N);
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      let sum = 0;
      for (let dy = 0; dy < PX; dy++) for (let dx = 0; dx < PX; dx++) sum += fine[(y * PX + dy) * M + x * PX + dx];
      coarse[y * N + x] = sum / (PX * PX);
    }
  }
  return blur(coarse);
}

/** The drawing at grid resolution: a grid point counts if most of its pixels are filled. */
function toGrid(mask) {
  const out = new Uint8Array(N * N);
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      let sum = 0;
      for (let dy = 0; dy < PX; dy++) for (let dx = 0; dx < PX; dx++) sum += mask[(y * PX + dy) * SIZE + x * PX + dx];
      out[y * N + x] = sum * 2 >= PX * PX ? 1 : 0;
    }
  }
  return out;
}

// ---------- from a drawing to heights ----------

function wallShape(settings) {
  const depth = settings.depth;
  const k = 1 / Math.tan((settings.draft * Math.PI) / 180);
  const s = Math.hypot(1, k);
  const radius = Math.max(0, Math.min(settings.fillet, depth * 0.95));
  const flat = (radius * (s - 1) + depth) / k;   // where the flat top starts
  const arcStart = flat - (radius * k) / s;        // where the wall hands over to the rounding
  const height = (dist) => {
    if (dist <= arcStart) return k * dist;
    if (dist >= flat) return depth;
    return depth - radius + Math.sqrt(Math.max(0, radius * radius - (dist - flat) ** 2));
  };
  return { height, flat };
}

const smoothstep = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };

function blur(h) {
  const out = new Float32Array(h.length);
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      let sum = 0, w = 0;
      for (let dy = -1; dy <= 1; dy++) {
        const yy = y + dy; if (yy < 0 || yy >= N) continue;
        for (let dx = -1; dx <= 1; dx++) {
          const xx = x + dx; if (xx < 0 || xx >= N) continue;
          const k = (dx ? 1 : 2) * (dy ? 1 : 2);
          sum += k * h[yy * N + xx]; w += k;
        }
      }
      out[y * N + x] = sum / w;
    }
  }
  return out;
}

function countPieces(mask) {
  const seen = new Uint8Array(N * N);
  const stack = [];
  let pieces = 0;
  for (let i = 0; i < N * N; i++) {
    if (!mask[i] || seen[i]) continue;
    let size = 0;
    stack.push(i); seen[i] = 1;
    while (stack.length) {
      const j = stack.pop(); size++;
      const x = j % N, y = (j - x) / N;
      if (x > 0 && mask[j - 1] && !seen[j - 1]) { seen[j - 1] = 1; stack.push(j - 1); }
      if (x < N - 1 && mask[j + 1] && !seen[j + 1]) { seen[j + 1] = 1; stack.push(j + 1); }
      if (y > 0 && mask[j - N] && !seen[j - N]) { seen[j - N] = 1; stack.push(j - N); }
      if (y < N - 1 && mask[j + N] && !seen[j + N]) { seen[j + N] = 1; stack.push(j + N); }
    }
    if (size > 40) pieces++; // ignore specks
  }
  return pieces;
}

/** Heights (mm) and a few facts about the cookie, from the two drawn layers. */
function buildCookie(doughPx, ridgePx, settings) {
  const wall = wallShape(settings);
  // Keep a clear border so the mold's cavity is always closed, and note if the drawing wanted more.
  const BORDER = 2 * PX;
  let edge = false;
  for (let y = 0; y < SIZE; y++) {
    for (let x = 0; x < SIZE; x++) {
      if (x >= BORDER && y >= BORDER && x < SIZE - BORDER && y < SIZE - BORDER) continue;
      if (doughPx[y * SIZE + x]) { edge = true; doughPx[y * SIZE + x] = 0; }
    }
  }
  const dough = toGrid(doughPx);
  const dist = insideDistance(doughPx);
  let h = new Float32Array(N * N);
  let cells = 0, full = 0, minX = N, maxX = -1, minY = N, maxY = -1;
  for (let i = 0; i < N * N; i++) {
    if (!dough[i]) continue;
    h[i] = wall.height(dist[i]);
    cells++;
    if (dist[i] >= wall.flat) full++;
    const x = i % N, y = (i - x) / N;
    if (x < minX) minX = x; if (x > maxX) maxX = x;
    if (y < minY) minY = y; if (y > maxY) maxY = y;
  }
  if (settings.relief > 0) {
    // Ridges only count where the cookie is at full height, a little way in from the wall.
    const keep = new Uint8Array(SIZE * SIZE);
    let any = false;
    for (let y = 0; y < SIZE; y++) {
      for (let x = 0; x < SIZE; x++) {
        const g = Math.floor(y / PX) * N + Math.floor(x / PX);
        if (ridgePx[y * SIZE + x] && dist[g] >= wall.flat + settings.margin) { keep[y * SIZE + x] = 1; any = true; }
      }
    }
    if (any) {
      const rd = insideDistance(keep);
      const sign = settings.pressed ? -1 : 1;
      for (let i = 0; i < N * N; i++) if (rd[i] > 0) h[i] += sign * settings.relief * smoothstep(rd[i] / settings.ramp);
    }
  }
  h = blur(h);
  let volume = 0;
  for (let i = 0; i < N * N; i++) volume += h[i];
  // The viewer wants row 0 at the bottom of the drawing; the pad has it at the top.
  const flipped = new Float32Array(N * N);
  for (let y = 0; y < N; y++) flipped.set(h.subarray(y * N, y * N + N), (N - 1 - y) * N);
  return {
    grid: { h: flipped, nx: N, ny: N, res: RES },
    cells,
    widthMm: cells ? (maxX - minX + 1) * RES : 0,
    heightMm: cells ? (maxY - minY + 1) * RES : 0,
    grams: (volume * RES * RES) / 1000 * settings.density,
    fullShare: cells ? full / cells : 0,
    pieces: countPieces(dough),
    edge,
  };
}

// ---------- the drawing pad ----------

const pad = $('lab-pad');
const padCtx = pad.getContext('2d');
pad.width = pad.height = SIZE;
const layers = {
  dough: Object.assign(document.createElement('canvas'), { width: SIZE, height: SIZE }),
  ridge: Object.assign(document.createElement('canvas'), { width: SIZE, height: SIZE }),
};
const ctx = { dough: layers.dough.getContext('2d', { willReadFrequently: true }), ridge: layers.ridge.getContext('2d', { willReadFrequently: true }) };
const tint = document.createElement('canvas');
tint.width = tint.height = SIZE;
const tintCtx = tint.getContext('2d');

let tool = 'dough';
const undoStack = [];
let settings = null;
let viewer = null;
let pending = false;

function drawPad() {
  padCtx.fillStyle = '#fffdf8';
  padCtx.fillRect(0, 0, SIZE, SIZE);
  // A grid of 10 mm squares, so sizes mean something.
  padCtx.strokeStyle = '#eadfc8';
  padCtx.lineWidth = 1;
  padCtx.beginPath();
  const step = (10 / RES) * PX, mid = SIZE / 2;
  for (let p = mid % step; p < SIZE; p += step) {
    padCtx.moveTo(p + 0.5, 0); padCtx.lineTo(p + 0.5, SIZE);
    padCtx.moveTo(0, p + 0.5); padCtx.lineTo(SIZE, p + 0.5);
  }
  padCtx.stroke();
  for (const [name, colour] of [['dough', '#e9cd8c'], ['ridge', '#b5282c']]) {
    tintCtx.globalCompositeOperation = 'source-over';
    tintCtx.clearRect(0, 0, SIZE, SIZE);
    tintCtx.drawImage(layers[name], 0, 0);
    tintCtx.globalCompositeOperation = 'source-in';
    tintCtx.fillStyle = colour;
    tintCtx.fillRect(0, 0, SIZE, SIZE);
    padCtx.drawImage(tint, 0, 0);
  }
}

function maskOf(context) {
  const data = context.getImageData(0, 0, SIZE, SIZE).data;
  const mask = new Uint8Array(SIZE * SIZE);
  for (let i = 0; i < mask.length; i++) mask[i] = data[i * 4 + 3] > 127 ? 1 : 0;
  return mask;
}

function readSettings() {
  return {
    ...settings,
    depth: Number($('lab-depth').value),
    relief: Number($('lab-relief').value),
    pressed: $('lab-style').value === 'pressed',
  };
}

function update({ reframe = false } = {}) {
  pending = false;
  drawPad();
  const s = readSettings();
  $('lab-depth-out').textContent = `${s.depth.toFixed(1)} mm`;
  $('lab-relief-out').textContent = `${s.relief.toFixed(1)} mm`;
  const cookie = buildCookie(maskOf(ctx.dough), maskOf(ctx.ridge), s);
  viewer.setGrid(cookie.grid, { reframe, label: 'Your cookie in 3D. Drag to turn it.' });
  const lines = [];
  if (!cookie.cells) {
    lines.push('<p>Nothing drawn yet. Pick <strong>Dough</strong> and scribble a shape.</p>');
  } else {
    lines.push(`<p><strong>${cookie.widthMm.toFixed(0)} × ${cookie.heightMm.toFixed(0)} mm</strong>, about <strong>${cookie.grams.toFixed(0)} g</strong> of dough.</p>`);
    if (cookie.pieces > 1) lines.push(`<p class="warn">This is ${cookie.pieces} separate pieces. A cavity makes one cookie, so join them up.</p>`);
    if (cookie.edge) lines.push('<p class="warn">The drawing runs off the edge of the pad.</p>');
    if (cookie.fullShare < 0.45) lines.push('<p class="warn">A lot of this cookie is too narrow to reach full thickness. Thin parts bake faster and snap off, so fatten them up.</p>');
    else lines.push(`<p>${Math.round(cookie.fullShare * 100)}% of it reaches full thickness. The rest is the sloped edge.</p>`);
  }
  $('lab-readout').innerHTML = lines.join('');
}

function schedule() {
  if (pending) return;
  pending = true;
  requestAnimationFrame(() => update());
}

function save() {
  try {
    localStorage.setItem(STORE, JSON.stringify({ dough: layers.dough.toDataURL(), ridge: layers.ridge.toDataURL() }));
  } catch { /* storage full or blocked: the drawing just will not survive a reload */ }
}

function snapshot() {
  undoStack.push({ dough: ctx.dough.getImageData(0, 0, SIZE, SIZE), ridge: ctx.ridge.getImageData(0, 0, SIZE, SIZE) });
  if (undoStack.length > 30) undoStack.shift();
}

function clearLayers() {
  ctx.dough.clearRect(0, 0, SIZE, SIZE);
  ctx.ridge.clearRect(0, 0, SIZE, SIZE);
}

function brushMm() { return Number($('lab-brush').value); }

function stroke(from, to) {
  const width = (brushMm() / RES) * PX;
  const targets = tool === 'erase' ? ['dough', 'ridge'] : [tool];
  for (const name of targets) {
    const c = ctx[name];
    c.globalCompositeOperation = tool === 'erase' ? 'destination-out' : 'source-over';
    c.strokeStyle = c.fillStyle = '#000';
    c.lineWidth = width;
    c.lineCap = c.lineJoin = 'round';
    c.beginPath();
    c.moveTo(from.x, from.y);
    c.lineTo(to.x, to.y);
    c.stroke();
    c.beginPath();
    c.arc(to.x, to.y, width / 2, 0, Math.PI * 2);
    c.fill();
    c.globalCompositeOperation = 'source-over';
  }
}

function padPoint(event) {
  const box = pad.getBoundingClientRect();
  return { x: ((event.clientX - box.left) / box.width) * SIZE, y: ((event.clientY - box.top) / box.height) * SIZE };
}

let last = null;
pad.addEventListener('pointerdown', (event) => {
  event.preventDefault();
  pad.setPointerCapture(event.pointerId);
  snapshot();
  last = padPoint(event);
  stroke(last, last);
  schedule();
});
pad.addEventListener('pointermove', (event) => {
  if (!last) return;
  const p = padPoint(event);
  stroke(last, p);
  last = p;
  schedule();
});
for (const type of ['pointerup', 'pointercancel']) {
  pad.addEventListener(type, () => { if (last) { last = null; save(); } });
}

// ---------- starting points ----------

function paintCircle(diameterMm) {
  clearLayers();
  ctx.dough.fillStyle = '#000';
  ctx.dough.beginPath();
  ctx.dough.arc(SIZE / 2, SIZE / 2, (diameterMm / 2 / RES) * PX, 0, Math.PI * 2);
  ctx.dough.fill();
}

/** Paint one of the project's own shapes onto the pad, from its height map. */
function paintShape(shape, grid) {
  clearLayers();
  const dough = ctx.dough.createImageData(SIZE, SIZE), ridge = ctx.ridge.createImageData(SIZE, SIZE);
  const mmPerPx = RES / PX;
  const flatTop = shape.depth_mm;
  for (let py = 0; py < SIZE; py++) {
    for (let px = 0; px < SIZE; px++) {
      const xmm = (px + 0.5 - SIZE / 2) * mmPerPx, ymm = (SIZE / 2 - py - 0.5) * mmPerPx;
      // Blend the four nearest grid points, so the painted edge is smooth rather than blocky.
      const fq = xmm / grid.res + (grid.nx - 1) / 2, fr = ymm / grid.res + (grid.ny - 1) / 2;
      const q = Math.floor(fq), r = Math.floor(fr);
      if (q < 0 || r < 0 || q >= grid.nx - 1 || r >= grid.ny - 1) continue;
      const tx = fq - q, ty = fr - r, at = r * grid.nx + q;
      const hh = (grid.h[at] * (1 - tx) + grid.h[at + 1] * tx) * (1 - ty)
        + (grid.h[at + grid.nx] * (1 - tx) + grid.h[at + grid.nx + 1] * tx) * ty;
      const i = (py * SIZE + px) * 4 + 3;
      if (hh > 0.6) dough.data[i] = 255;
      if (shape.detail === 'raised' && hh > flatTop + 0.4) ridge.data[i] = 255;
    }
  }
  ctx.dough.putImageData(dough, 0, 0);
  ctx.ridge.putImageData(ridge, 0, 0);
}

function restore(saved) {
  return Promise.all(['dough', 'ridge'].map((name) => new Promise((resolve) => {
    const img = new Image();
    img.onload = () => { ctx[name].clearRect(0, 0, SIZE, SIZE); ctx[name].drawImage(img, 0, 0); resolve(); };
    img.onerror = resolve;
    img.src = saved[name];
  })));
}

// ---------- wiring ----------

function setTool(next) {
  tool = next;
  for (const b of document.querySelectorAll('[data-tool]')) b.setAttribute('aria-pressed', String(b.dataset.tool === tool));
  const brush = $('lab-brush');
  brush.value = tool === 'ridge' ? 2.5 : tool === 'erase' ? 5 : 9;
  $('lab-brush-out').textContent = `${Number(brush.value).toFixed(1)} mm`;
}

async function start() {
  let data;
  try {
    data = await loadShapes(root);
  } catch (err) {
    $('lab-readout').innerHTML = `<p class="warn">The lab could not load its settings (${err.message}).</p>`;
    return;
  }
  const p = data.params;
  settings = { draft: p.draft_deg, fillet: p.floor_fillet_mm, ramp: p.relief_ramp_mm, margin: p.detail_margin_mm, density: p.dough_g_per_ml };
  $('lab-depth').value = p.depth_mm;
  $('lab-relief').value = p.relief_mm;

  viewer = new Viewer($('lab-view'), { mold: { base: p.base_mm, margin: 3, corner: p.plate_corner_mm } });

  const select = $('lab-start');
  for (const shape of data.shapes) select.add(new Option(shape.title, shape.name));
  select.addEventListener('change', async () => {
    const choice = select.value;
    if (!choice) return;
    snapshot();
    if (choice === 'blank') clearLayers();
    else if (choice === 'circle') paintCircle(p.size_mm);
    else {
      const shape = data.shapes.find((s) => s.name === choice);
      paintShape(shape, await loadGrid(root, shape));
    }
    select.value = '';
    save();
    update({ reframe: true });
  });

  for (const b of document.querySelectorAll('[data-tool]')) b.addEventListener('click', () => setTool(b.dataset.tool));
  $('lab-brush').addEventListener('input', () => { $('lab-brush-out').textContent = `${brushMm().toFixed(1)} mm`; });
  for (const id of ['lab-depth', 'lab-relief', 'lab-style']) $(id).addEventListener('input', schedule);
  $('lab-undo').addEventListener('click', () => {
    const prev = undoStack.pop();
    if (!prev) return;
    ctx.dough.putImageData(prev.dough, 0, 0);
    ctx.ridge.putImageData(prev.ridge, 0, 0);
    save();
    update();
  });
  $('lab-clear').addEventListener('click', () => { snapshot(); clearLayers(); save(); update(); });
  $('lab-save').addEventListener('click', () => {
    drawPad();
    pad.toBlob((blob) => {
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'my-cookie.png';
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    });
  });

  setTool('dough');
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem(STORE) || 'null'); } catch { saved = null; }
  if (saved?.dough) await restore(saved);
  else paintCircle(p.size_mm);
  update({ reframe: true });
}

start();
