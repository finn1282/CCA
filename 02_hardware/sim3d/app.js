// SawitSense 3D assembly viewer. Renders wiring.json (single source of truth) with Three.js r170 (vendored, offline).
import * as THREE from 'three';
import { OrbitControls } from './vendor/OrbitControls.js';

const $ = (id) => document.getElementById(id);
let data;
try {
  data = await (await fetch('wiring.json')).json();
} catch (e) {
  $('err').textContent = 'Could not load wiring.json — serve this folder over http (python3 -m http.server), not file://.';
  throw e;
}

const P = data.pitch_mm;
const HM = data.hole_model;
const ROWS = HM.rows, RAILS = HM.rails;
const BOARDS = Object.fromEntries(data.breadboards.map((b) => [b.id, b]));
const PARTS = Object.fromEntries(data.parts.map((p) => [p.id, p]));
const LAST_STEP = Math.max(...data.steps.map((s) => s.id));
const WIRE_COLORS = { red: 0xd62020, black: 0x1c1c1c, orange: 0xff8a1a, yellow: 0xf2d21b, green: 0x2fa84f, blue: 0x2a6fdb,
  purple: 0x8e44ad, white: 0xeeeeee, cyan: 0x22c4d8, brown: 0x8b5a2b };

// ------------------------------------------------------------------ renderer / scene
const app = $('app');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
app.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0c2217);
scene.add(new THREE.HemisphereLight(0xfff6e0, 0x35502f, 1.6));
const sun = new THREE.DirectionalLight(0xffffff, 1.6);
sun.position.set(300, 900, 500);
scene.add(sun);

const persp = new THREE.PerspectiveCamera(40, 1, 1, 20000);
const ortho = new THREE.OrthographicCamera(-100, 100, 100, -100, -5000, 5000);
let camera = persp;
let controls = new OrbitControls(persp, renderer.domElement);
controls.enableDamping = true;

// ------------------------------------------------------------------ helpers
function parseHole(h) {
  let m = /^(BB\d):([a-j])(\d+)$/.exec(h);
  if (m) return { b: m[1], kind: 't', r: m[2], c: +m[3] };
  m = /^(BB\d):([TB][+-]):(\d+)$/.exec(h);
  if (m) return { b: m[1], kind: 'r', r: m[2], c: +m[3] };
  return null;
}
function holePos(h) {
  const p = parseHole(h);
  const o = BOARDS[p.b].origin;
  const z = o[2] + (p.kind === 't' ? ROWS[p.r] : RAILS[p.r]) * P;
  return new THREE.Vector3(o[0] + (BOARDS[p.b].cols - p.c) * P, 0, z);
}
function holeName(h) { return 'hole ' + h.replace(':', '-').replace(':', ''); }
function stripOf(h) {
  const p = parseHole(h);
  return p.kind === 'r' ? `${p.b}:${p.r}` : `${p.b}:${ROWS[p.r] <= 4 ? 'ae' : 'fj'}:${p.c}`;
}
function canvasTex(wmm, hmm, pxPerMm, draw) {
  const c = document.createElement('canvas');
  c.width = Math.round(wmm * pxPerMm); c.height = Math.round(hmm * pxPerMm);
  const g = c.getContext('2d');
  g.scale(pxPerMm, pxPerMm);
  draw(g);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}
// a flat textured plane lying on y = const; canvas top edge = -z side, canvas left = -x side
function topPlane(wmm, hmm, tex, x0, z0, y) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(wmm, hmm), new THREE.MeshStandardMaterial({ map: tex, roughness: .8 }));
  m.rotation.x = -Math.PI / 2;
  m.position.set(x0 + wmm / 2, y, z0 + hmm / 2);
  return m;
}
const mat = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: .6, metalness: 0, ...extra });
function box(w, h, d, color, extra) { return new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(color, extra)); }
function cyl(rt, rb, h, color, extra, seg = 24) { return new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat(color, extra)); }
function tube(points, r, color, extra) {
  const curve = new THREE.CatmullRomCurve3(points, false, 'centripetal');
  return new THREE.Mesh(new THREE.TubeGeometry(curve, Math.max(16, points.length * 12), r, 6, false), mat(color, extra));
}
function textSprite(text, worldH, opts = {}) {
  const fs = 48, pad = 14;
  const c = document.createElement('canvas');
  const g = c.getContext('2d');
  g.font = `600 ${fs}px Segoe UI, system-ui, sans-serif`;
  const lines = String(text).split('\n');
  const w = Math.max(...lines.map((l) => g.measureText(l).width)) + pad * 2;
  const h = lines.length * fs * 1.2 + pad * 2;
  c.width = w; c.height = h;
  g.font = `600 ${fs}px Segoe UI, system-ui, sans-serif`;
  g.fillStyle = opts.bg || 'rgba(12,34,23,0.85)';
  g.beginPath(); g.roundRect(0, 0, w, h, 16); g.fill();
  g.strokeStyle = opts.border || '#a6d25a'; g.lineWidth = 4; g.stroke();
  g.fillStyle = opts.color || '#f7f1de'; g.textBaseline = 'top';
  lines.forEach((l, i) => g.fillText(l, pad, pad + i * fs * 1.2));
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, depthTest: false }));
  s.scale.set(worldH * w / h, worldH, 1);
  s.renderOrder = 10;
  s.userData.isLabel = true;
  return s;
}

// ------------------------------------------------------------------ connectivity (same rules as check_consistency.py)
const uf = new Map();
const find = (a) => { if (!uf.has(a)) uf.set(a, a); while (uf.get(a) !== a) { uf.set(a, uf.get(uf.get(a))); a = uf.get(a); } return a; };
const union = (a, b) => uf.set(find(a), find(b));
const espGpio = {};
for (const pin of PARTS.esp32.pins) {
  union(`esp32:${pin.name}`, pin.hole); union(pin.hole, stripOf(pin.hole));
  espGpio[`esp32:${pin.name}`] = pin;
}
for (const p of data.parts) {
  for (const [pin, h] of Object.entries(p.holes || {})) { union(`${p.id}:${pin}`, h); union(h, stripOf(h)); }
  for (const [a, b] of p.internal || []) union(`${p.id}:${a}`, `${p.id}:${b}`);
}
for (const w of data.wires) {
  for (const e of [w.from, w.to]) if (e.startsWith('BB')) union(e, stripOf(e));
  union(w.from, w.to);
}
const members = (n) => [...uf.keys()].filter((k) => find(k) === find(n));
function pinLabel(node) {
  const [pid, pin] = node.split(':');
  const p = PARTS[pid];
  if (!p) return node;
  if (pid === 'esp32') { const e = espGpio[node]; return e.gpio != null ? `ESP32 ${e.silk} (GPIO${e.gpio})` : `ESP32 ${e.silk}`; }
  const pl = (p.pin_labels && p.pin_labels[pin]) || (p.pins || []).find((x) => x.name === pin)?.label;
  if (pid === 'ds18') return `DS18B20 ${pin.toLowerCase()}`;
  return `${p.short} ${pl ? pl.split(' (')[0].split(' —')[0] : pin}`;
}
function netDesc(node) {
  const m = members(node);
  const esp = m.filter((k) => espGpio[k]);
  const gp = esp.filter((k) => espGpio[k].gpio != null).map((k) => `GPIO${espGpio[k].gpio} (${espGpio[k].silk})`);
  if (gp.length) return gp.join(', ');
  if (esp.some((k) => espGpio[k].silk === 'VIN')) return '5V rail (VIN)';
  if (esp.some((k) => espGpio[k].silk === '3V3')) return '3V3 rail';
  if (esp.some((k) => espGpio[k].silk === 'GND')) return 'GND';
  const others = m.filter((k) => !k.startsWith('BB') && k !== node).map(pinLabel);
  return others.length ? others.join(', ') + ' (not a GPIO)' : 'nothing else';
}
function netMembersText(node) {
  return members(node).filter((k) => !k.startsWith('BB') && k !== node).map(pinLabel).join(', ') || '—';
}
const endDesc = (e) => (e.startsWith('BB') ? holeName(e) : pinLabel(e));

// ------------------------------------------------------------------ registries for step logic
const pickables = [];
const stepObjs = [];            // {obj, step, kind:'part'|'wire', id}
const poseParts = [];           // off-board parts with bench/demo poses
const dynWires = [];            // wires/cables to rebuild when poses change
const labels = [];
function addLabel(s, step = 0, onlyIn = null) { if (onlyIn === 'demo') s.scale.multiplyScalar(1.8); s.userData.step = step; s.userData.onlyIn = onlyIn; labels.push(s); scene.add(s); return s; }
function pickable(obj, info, sel) { obj.userData.info = info; obj.userData.sel = sel || info; pickables.push(obj); return obj; }

// ------------------------------------------------------------------ breadboards
// Column 1 sits at the RIGHT end (+x), as printed on the stakeholder's boards: x = (cols − col) × P (see hole_model.numbering).
function buildBoard(b) {
  const o = b.origin, N = b.cols;
  const cx = (c) => o[0] + (N - c) * P;
  const x0 = o[0] + HM.body_cols[0] * P, x1 = o[0] + HM.body_cols[1] * P;
  const z0 = o[2] + (b.top_rails ? HM.body_rows[0] : -HM.removed_strip_block_margin_rows) * P;
  const z1 = o[2] + (b.bottom_rails ? HM.body_rows[1] : 11 + HM.removed_strip_block_margin_rows) * P;
  const W = x1 - x0, D = z1 - z0;
  const body = box(W, 8.4, D, 0xf1eee4);
  body.position.set(x0 + W / 2, -4.25, z0 + D / 2);
  scene.add(body);
  const tex = canvasTex(W, D, 14, (g) => {
    const X = (x) => x - x0, Z = (z) => z - z0;
    g.fillStyle = '#f4f1e8'; g.fillRect(0, 0, W, D);
    g.fillStyle = '#dcd7c8'; g.fillRect(0, Z(o[2] + 4.6 * P), W, 1.8 * P);   // centre gap
    const rails = [];
    if (b.top_rails) rails.push(['T+', '#d22', -0.6], ['T-', '#2257c8', 0.6]);
    if (b.bottom_rails) rails.push(['B-', '#2257c8', -0.6], ['B+', '#d22', 0.6]);
    const hole = (x, z) => { g.fillStyle = '#9b978c'; g.fillRect(X(x) - .75, Z(z) - .75, 1.5, 1.5); g.fillStyle = '#2b2b2b'; g.fillRect(X(x) - .5, Z(z) - .5, 1, 1); };
    g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const [rail, color, off] of rails) {
      g.fillStyle = color; g.fillRect(X(cx(N)) - 1, Z(o[2] + (RAILS[rail] + off) * P) - .25, (N - 1) * P + 2, .5);
      for (const c of HM.rail_cols) hole(cx(c), o[2] + RAILS[rail] * P);
      g.font = 'bold 2.4px sans-serif';
      const sym = rail[1] === '+' ? '+' : '−';
      g.fillText(sym, X(cx(N) - 1.2 * P), Z(o[2] + RAILS[rail] * P)); g.fillText(sym, X(cx(1) + 1.2 * P), Z(o[2] + RAILS[rail] * P));
    }
    for (const [r, ri] of Object.entries(ROWS)) {
      for (let c = 1; c <= N; c++) hole(cx(c), o[2] + ri * P);
      g.fillStyle = '#444'; g.font = 'bold 1.7px sans-serif';
      g.fillText(r, X(cx(N) - 1.1 * P), Z(o[2] + ri * P)); g.fillText(r, X(cx(1) + 1.1 * P), Z(o[2] + ri * P));
    }
    for (let c = 1; c <= N; c++) {
      g.fillStyle = c % 5 === 0 || c === 1 ? '#222' : '#777';
      g.font = `${c % 5 === 0 || c === 1 ? 'bold ' : ''}1.15px sans-serif`;
      g.fillText(String(c), X(cx(c)), Z(o[2] - 0.75 * P));
      g.fillText(String(c), X(cx(c)), Z(o[2] + 11.75 * P));
    }
    g.fillStyle = '#7a7466'; g.font = 'bold 1.6px sans-serif'; g.textAlign = 'left';
    g.fillText(`${b.id} · rows a→j ↓`, X(cx(N)), Z(o[2] + 5.5 * P));
    g.textAlign = 'right'; g.fillText('← col 1 this end', X(cx(1)), Z(o[2] + 5.5 * P));
  });
  scene.add(topPlane(W, D, tex, x0, z0, 0.02));
  const railTxt = Object.entries(b.rails).map(([k, v]) => `${k} ${v}`).join(' · ');
  addLabel(textSprite(`${b.id}${b.note ? ' — ' + b.note : ''}: ${railTxt}`, 3.6), 0, 'bb').position.set(x0 + W / 2, 10, b.top_rails ? z0 - 6 : z1 + 30);
}
data.breadboards.forEach(buildBoard);
{ // the removed rail strip, lying beside BB1 (past column 1)
  const L = (HM.body_cols[1] - HM.body_cols[0]) * P;
  const s = box(L, 8.4, 9, 0xf1eee4); s.position.set(130, -4.25, -20);
  scene.add(s);
  addLabel(textSprite("BB2's top rail strip (removed)", 3.6), 0, 'bb').position.set(130, 8, -20);
}

// ------------------------------------------------------------------ ESP32 DevKit V1
function buildEsp() {
  const p = PARTS.esp32;
  const L = p.size_mm[0], Wd = p.size_mm[1];
  const vin = holePos(p.pins.find((x) => x.silk === 'VIN').hole);
  const en = holePos(p.pins.find((x) => x.silk === 'EN').hole);
  const d23 = holePos(p.pins.find((x) => x.silk === 'D23').hole);
  const zc = (en.z + d23.z) / 2;
  const xUsb = vin.x - 9.4, x1 = xUsb + L;
  const g = new THREE.Group();
  const pcb = box(L, 1.6, Wd, 0x15171c); pcb.position.set(xUsb + L / 2, 3.3, zc); g.add(pcb);
  for (const zr of [en.z, d23.z]) { const h = box(15 * P, 2.5, P, 0x111111); h.position.set(vin.x + 7 * P, 1.25, zr); g.add(h); }
  const tex = canvasTex(L, Wd, 20, (c) => {
    c.fillStyle = '#16181e'; c.fillRect(0, 0, L, Wd);
    c.textAlign = 'center'; c.textBaseline = 'middle';
    for (const pin of p.pins) {
      const hp = holePos(pin.hole);
      const u = hp.x - xUsb, v = hp.z - (zc - Wd / 2);
      c.fillStyle = '#d9b44a'; c.beginPath(); c.arc(u, v, .85, 0, 7); c.fill();
      c.fillStyle = '#16181e'; c.beginPath(); c.arc(u, v, .4, 0, 7); c.fill();
      c.fillStyle = '#ffffff'; c.font = 'bold 1.05px sans-serif';
      c.fillText(pin.silk, u, v + (pin.side === 'left' ? 2.1 : -2.1));
    }
    c.fillStyle = '#ffffff'; c.font = 'bold 1.6px sans-serif';
    c.fillText('ESP32 DEVKIT V1', 15, Wd / 2 - 1.3); c.font = '1.2px sans-serif'; c.fillText('DOIT · 30 pin', 15, Wd / 2 + 1.0);
    c.font = 'bold 1.1px sans-serif'; c.fillText('EN', 4.3, 7.4); c.fillText('BOOT', 4.3, Wd - 7.4);
  });
  const top = topPlane(L, Wd, tex, xUsb, zc - Wd / 2, 4.12); g.add(top);
  const wroom = box(25.5, 3.1, 18, 0xc9ccd2, { metalness: .6, roughness: .35 });
  wroom.position.set(x1 - 12.75, 5.65, zc); g.add(wroom);
  const wt = canvasTex(17.8, 16, 16, (c) => { c.fillStyle = '#c9ccd2'; c.fillRect(0, 0, 17.8, 16); c.fillStyle = '#333'; c.font = 'bold 1.6px sans-serif'; c.textAlign = 'center'; c.fillText('ESP-WROOM-32', 8.9, 7); c.font = '1.1px sans-serif'; c.fillText('Espressif', 8.9, 9.5); });
  g.add(topPlane(17.8, 16, wt, x1 - 25.5, zc - 8, 7.22));
  const ant = box(7, .4, 18, 0x14301f); ant.position.set(x1 - 3.5, 7.25, zc); g.add(ant);
  const usb = box(5.6, 2.6, 7.6, 0xb8bcc4, { metalness: .8, roughness: .3 }); usb.position.set(xUsb + 2.2, 5.4, zc); g.add(usb);
  for (const dz of [-7.4, 7.4]) { const b = box(3, 1.6, 3, 0x333333); b.position.set(xUsb + 4.3, 4.9, zc + dz); g.add(b); }
  const led = box(1, .5, .6, 0x2a6fdb, { emissive: 0x2a6fdb, emissiveIntensity: .8 }); led.position.set(xUsb + 9, 4.4, zc + 3); g.add(led);
  scene.add(g);
  pickable(pcb, 'ESP32 DevKit V1 (30-pin, DOIT-style, CP2102, micro-USB)\nUSB points left; left header in BB1 row j, right header in BB2 row a.\nHeader rows 25.4 mm = 10 hole-steps apart: 11 holes counting both pin holes (9 empty between).');
  for (const pin of p.pins) {
    const hp = holePos(pin.hole);
    const t = new THREE.Mesh(new THREE.BoxGeometry(2.2, 5, 2.2), new THREE.MeshBasicMaterial({ visible: false }));
    t.position.set(hp.x, 3, hp.z); scene.add(t);
    const node = `esp32:${pin.name}`;
    const gp = pin.gpio != null ? ` = GPIO${pin.gpio}` : '';
    pickable(t, `ESP32 pin ${pin.silk}${gp} · ${holeName(pin.hole)}\nConnected: ${netMembersText(node)}`);
  }
  const usbEnd = new THREE.Vector3(xUsb - 1, 5.4, zc);
  return usbEnd;
}
const ESP_USB = buildEsp();

// ------------------------------------------------------------------ on-board parts
const RES_BANDS = { 220: ['#d22', '#d22', '#7b4a1e'], 4700: ['#f2d21b', '#8e44ad', '#d22'], 10000: ['#7b4a1e', '#111', '#ff8a1a'] };
function legs(points, color = 0xb8bcc4) { return tube(points, .25, color, { metalness: .7, roughness: .3 }); }
function placeOnBoard(part) {
  const g = new THREE.Group();
  const H = Object.fromEntries(Object.entries(part.holes).map(([k, h]) => [k, holePos(h)]));
  const info = `${part.label}\n` + Object.entries(part.holes).map(([k, h]) => `${(part.pin_labels && part.pin_labels[k]) || k} → ${holeName(h)} → ${netDesc(part.id + ':' + k)}`).join('\n') + (part.note ? `\n${part.note}` : '');
  let pick;
  if (part.type === 'resistor') {
    const a = H['1'], b = H['2'];
    const mid = a.clone().add(b).multiplyScalar(.5); mid.y = 3.2;
    const dir = b.clone().sub(a); dir.y = 0; const len = dir.length();
    const bodyL = Math.min(6.3, len - 2.2);
    const body = cyl(1.15, 1.15, bodyL, 0xe8d7b0); body.rotation.z = Math.PI / 2;
    const holder = new THREE.Group(); holder.add(body); holder.position.copy(mid); holder.rotation.y = -Math.atan2(dir.z, dir.x);
    const bands = RES_BANDS[part.value_ohm] || [];
    bands.forEach((c, i) => { const r = cyl(1.2, 1.2, .5, c); r.rotation.z = Math.PI / 2; r.position.x = -bodyL / 2 + 1 + i * 1.1; holder.add(r); });
    const gold = cyl(1.2, 1.2, .5, '#c9a43a'); gold.rotation.z = Math.PI / 2; gold.position.x = bodyL / 2 - .9; holder.add(gold);
    g.add(holder);
    const u = dir.clone().normalize();
    const ea = mid.clone().addScaledVector(u, -bodyL / 2), eb = mid.clone().addScaledVector(u, bodyL / 2);
    g.add(legs([a, a.clone().setY(2.6), ea])); g.add(legs([b, b.clone().setY(2.6), eb]));
    pick = body;
  } else if (part.type === 'led') {
    const a = H.A, c = H.C; const mid = a.clone().add(c).multiplyScalar(.5);
    const col = { green: 0x2fe05a, amber: 0xffb020, red: 0xff2a2a }[part.color];
    const m = mat(col, { transparent: true, opacity: .85, emissive: col, emissiveIntensity: .15 });
    const body = new THREE.Mesh(new THREE.CylinderGeometry(2.5, 2.5, 5, 20), m); body.position.set(mid.x, 8.5, mid.z);
    const dome = new THREE.Mesh(new THREE.SphereGeometry(2.5, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), m); dome.position.set(mid.x, 11, mid.z);
    const rim = cyl(2.9, 2.9, .8, col); rim.material = m; rim.position.set(mid.x, 6.2, mid.z);
    g.add(body, dome, rim);
    g.add(legs([a, a.clone().setY(3), new THREE.Vector3(mid.x - .9, 5.8, mid.z)]));
    g.add(legs([c, c.clone().setY(3), new THREE.Vector3(mid.x + .9, 5.8, mid.z)]));
    part._mat = m; pick = body;
  } else if (part.type === 'button') {
    const ps = Object.values(H); const c = ps.reduce((s, v) => s.add(v), new THREE.Vector3()).multiplyScalar(1 / ps.length);
    const b = box(6, 3.4, 6, 0x222222); b.position.set(c.x, 2.2, c.z);
    const cap = cyl(1.8, 1.8, 1.6, 0x2fa84f); cap.position.set(c.x, 4.6, c.z);
    g.add(b, cap); ps.forEach((p) => g.add(legs([p, p.clone().setY(1), new THREE.Vector3(c.x + Math.sign(p.x - c.x) * 2.8, 1.2, c.z + Math.sign(p.z - c.z) * 2.6)])));
    pick = b;
  } else if (part.type === 'oled_ssd1306') {
    const pins = ['GND', 'VCC', 'SCL', 'SDA'].map((k) => H[k]);
    const x0 = pins[0].x - 9.3, z0 = pins[0].z - 2.2, W = 27.3, D = 27.8;
    const pcb = box(W, 1.2, D, 0x1d4fa0); pcb.position.set(x0 + W / 2, 3.2, z0 + D / 2); g.add(pcb);
    const h = box(4 * P, 2.5, P, 0x111111); h.position.set((pins[0].x + pins[3].x) / 2, 1.3, pins[0].z); g.add(h);
    const lt = canvasTex(W, 5, 20, (c) => { c.fillStyle = '#1d4fa0'; c.fillRect(0, 0, W, 5); c.fillStyle = '#fff'; c.font = 'bold 1.25px sans-serif'; c.textAlign = 'center'; ['GND', 'VCC', 'SCL', 'SDA'].forEach((t, i) => c.fillText(t, 9.3 + i * P, 4.2)); });
    g.add(topPlane(W, 5, lt, x0, z0, 3.82));
    const scr = (lines) => canvasTex(26, 14, 20, (c) => { c.fillStyle = '#050608'; c.fillRect(0, 0, 26, 14); c.fillStyle = '#7fe8ff'; c.font = 'bold 1.6px monospace'; c.fillText(lines[0], 1, 2.2); c.fillRect(1, 2.8, 24, .15); c.fillStyle = '#fff'; c.font = 'bold 3.2px monospace'; c.fillText(lines[1], 1, 7.2); c.font = '1.6px monospace'; c.fillText(lines[2], 1, 10); c.fillText(lines[3], 1, 12.5); });
    part._screens = { boot: scr(['SawitSense  BOOT', 'SawitSense', 'starting...', '']), demo: scr(['SawitSense  CLOUD', 'IRRIGATE', 'moist 24%<30%', 'led:red  #120']) };
    const screen = topPlane(26, 14, part._screens.boot, x0 + .65, z0 + 6.5, 3.84); g.add(screen); part._screenMesh = screen;
    pick = pcb;
  } else if (part.type === 'dht22_module') {
    const ps = ['+', 'OUT', '-'].map((k) => H[k]); const c = ps[1];
    const pcb = box(10, 22, 1.6, 0x1d4fa0); pcb.position.set(c.x, 13, c.z - 1.5); g.add(pcb);
    const s = box(15.1, 20, 7.7, 0xf4f4f0); s.position.set(c.x, 17, c.z + 2.8); g.add(s);
    const ft = canvasTex(15.1, 20, 20, (q) => { q.fillStyle = '#f4f4f0'; q.fillRect(0, 0, 15.1, 20); q.fillStyle = '#c8c8c0'; for (let y = 1.5; y < 13; y += 1.6) for (let x = 1.5; x < 14; x += 1.6) q.fillRect(x, y, 1, 1); q.fillStyle = '#222'; q.font = 'bold 1.6px sans-serif'; q.textAlign = 'center'; q.fillText('DHT22', 7.55, 15.5); q.font = 'bold 1.6px sans-serif'; q.fillText('+   out   −', 7.55, 18.6); });
    const face = new THREE.Mesh(new THREE.PlaneGeometry(15.1, 20), new THREE.MeshStandardMaterial({ map: ft })); face.position.set(c.x, 17, c.z + 6.7); g.add(face);
    const h = box(3 * P, 2.5, P, 0x111111); h.position.set(c.x, 1.3, c.z); g.add(h);
    ps.forEach((p) => g.add(legs([p, p.clone().setY(4)], 0xd9b44a)));
    pick = s;
  }
  scene.add(g);
  if (pick) pickable(pick, info);
  stepObjs.push({ obj: g, step: part.step, kind: 'part', id: part.id });
  addLabel(textSprite(part.short, 3.2), part.step, 'bb').position.copy(Object.values(H)[0]).add(new THREE.Vector3(0, part.type === 'dht22_module' ? 32 : 16, 0));
}
for (const p of data.parts) if (p.holes && p.type !== 'esp32_devkit_v1') placeOnBoard(p);

// ------------------------------------------------------------------ off-board modules (pose-able)
function header(g, pins, color = 0xd9b44a) {
  for (const pin of pins) {
    const [x, y, z] = pin.local;
    const p = box(.64, 6, .64, color, { metalness: .6, roughness: .3 }); p.position.set(x, y - 3, z); g.add(p);
  }
  const xs = pins.map((p) => p.local[0]);
  const hb = box(Math.max(...xs) - Math.min(...xs) + P, 2.5, P, 0x111111);
  hb.position.set((Math.max(...xs) + Math.min(...xs)) / 2, pins[0].local[1] - 5.5, pins[0].local[2]); g.add(hb);
}
function moduleTex(W, D, bg, draw) { return canvasTex(W, D, 16, (c) => { c.fillStyle = bg; c.fillRect(0, 0, W, D); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle'; draw(c); }); }
function buildModule(part) {
  const g = new THREE.Group();
  let pick, probe = null, probeTop = null, cableFrom = null;
  if (part.type === 'moisture_v12') {
    const sh = new THREE.Shape();
    sh.moveTo(0, -11.5); sh.lineTo(88, -11.5); sh.lineTo(98, 0); sh.lineTo(88, 11.5); sh.lineTo(0, 11.5); sh.lineTo(0, -11.5);
    const geo = new THREE.ExtrudeGeometry(sh, { depth: 1.6, bevelEnabled: false }); geo.rotateX(Math.PI / 2); geo.translate(0, 1.6, 0);
    const b = new THREE.Mesh(geo, mat(0x161616)); g.add(b);
    const t = moduleTex(98, 23, '#161616', (c) => { c.font = 'bold 2.4px sans-serif'; c.fillText('Capacitive Soil Moisture Sensor v1.2', 52, 11.5); c.fillStyle = '#ddd'; c.fillRect(60, 18, 26, .4); c.font = 'bold 1.6px sans-serif'; c.fillText('AOUT', 9, 11.5 - P); c.fillText('VCC', 9, 11.5); c.fillText('GND', 9, 11.5 + P); });
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(98, 23), new THREE.MeshStandardMaterial({ map: t, transparent: true }));
    pl.rotation.x = -Math.PI / 2; pl.position.set(49, 1.62, 0); g.add(pl);
    const jst = box(6, 6, 9, 0xf4f4f0); jst.position.set(3, 4, 0); g.add(jst);
    header(g, part.pins); pick = b;
  } else if (part.type === 'ph4502c' || part.type === 'tds_module') {
    const isPh = part.type === 'ph4502c';
    const W = isPh ? 42 : 42, D = isPh ? 32 : 30;
    const b = box(W, 1.6, D, isPh ? 0x1d4fa0 : 0x1b1b1b); b.position.set(0, .8, 0); g.add(b);
    const t = moduleTex(W, D, isPh ? '#1d4fa0' : '#1b1b1b', (c) => {
      c.font = 'bold 2.2px sans-serif'; c.fillText(isPh ? 'PH-4502C' : 'TDS Meter v1.0', W / 2, 9);
      c.font = 'bold 1.5px sans-serif';
      part.pins.forEach((p) => c.fillText(p.name.replace(/[12]$/, ''), W / 2 + p.local[0], D / 2 + p.local[2] - 2.6));
    });
    g.add(topPlane(W, D, t, -W / 2, -D / 2, 1.62));
    if (isPh) {
      const bnc = cyl(4.5, 4.5, 11, 0xc0c4cc, { metalness: .8, roughness: .3 }); bnc.rotation.x = Math.PI / 2; bnc.position.set(-8, 6, -D / 2 - 2); g.add(bnc);
      for (const dx of [6, 13]) { const pot = box(6.5, 6, 6.5, 0x2a6fdb); pot.position.set(dx, 4.6, -6); g.add(pot); const s = cyl(1.2, 1.2, 1, 0xf4f4f0); s.position.set(dx, 8, -6); g.add(s); }
      cableFrom = new THREE.Vector3(-8, 6, -D / 2 - 8);
    } else {
      const j = box(8, 5, 6, 0xf4f4f0); j.position.set(0, 4, -D / 2 + 4); g.add(j);
      cableFrom = new THREE.Vector3(0, 6, -D / 2 + 1);
    }
    header(g, part.pins); pick = b;
    probe = new THREE.Group();
    if (isPh) {
      const body = cyl(6, 6, 120, 0xdde6ea, { transparent: true, opacity: .75 }); body.position.y = 70; probe.add(body);
      const tip = new THREE.Mesh(new THREE.SphereGeometry(5.5, 16, 10), mat(0xeef4ff, { transparent: true, opacity: .6 })); tip.position.y = 8; probe.add(tip);
      const cap = cyl(6.5, 6.5, 30, 0x111111); cap.position.y = 145; probe.add(cap); probeTop = new THREE.Vector3(0, 160, 0);
    } else {
      const body = cyl(4.5, 4.5, 60, 0x111111); body.position.y = 30; probe.add(body);
      for (const dx of [-1.6, 1.6]) { const e = cyl(.5, .5, 6, 0xc0c4cc); e.position.set(dx, -2, 0); probe.add(e); }
      probeTop = new THREE.Vector3(0, 60, 0);
    }
  } else if (part.type === 'dht22_module') {
    const b = box(16, 1.6, 26, 0x1d4fa0); b.position.set(0, .8, 2); g.add(b);
    const s2 = box(15.1, 7.7, 20, 0xf4f4f0); s2.position.set(0, 5.5, 5); g.add(s2);
    const ft = canvasTex(15.1, 20, 20, (q) => { q.fillStyle = '#f4f4f0'; q.fillRect(0, 0, 15.1, 20); q.fillStyle = '#c8c8c0'; for (let y = 1.5; y < 13; y += 1.6) for (let x = 1.5; x < 14; x += 1.6) q.fillRect(x, y, 1, 1); q.fillStyle = '#222'; q.font = 'bold 1.6px sans-serif'; q.textAlign = 'center'; q.fillText('DHT22', 7.55, 15.5); q.fillText('+   out   −', 7.55, 18.6); });
    const face = topPlane(15.1, 20, ft, -7.55, -5, 9.4); g.add(face);
    header(g, part.pins); pick = s2;
  } else if (part.type === 'ds18b20_probe') {
    const sp = box(5, 3, 3, 0x111111); g.add(sp);
    cableFrom = new THREE.Vector3(0, 0, 2);
    probe = new THREE.Group();
    const steel = cyl(3, 3, 50, 0xc0c4cc, { metalness: .85, roughness: .25 }); steel.position.y = 25; probe.add(steel);
    probeTop = new THREE.Vector3(0, 52, 0);
    pick = sp;
  }
  scene.add(g);
  if (probe) scene.add(probe);
  const info = `${part.label}\n` + part.pins.map((p) => `${(part.pin_labels && part.pin_labels[p.name]) || p.label || p.name} → ${netDesc(part.id + ':' + p.name)}`).join('\n') + (part.note ? `\n${part.note}` : '');
  if (pick) pickable(pick, info);
  if (probe) probe.children.forEach((c) => pickable(c, `${part.short} probe — ${part.id === 'ph' ? 'glass bulb: never into soil; store wet' : part.id === 'ds18' ? 'measures the cup / slurry temperature' : 'dip in the cup'}`));
  const rec = { part, g, probe, probeTop, cableFrom, cable: null, label: addLabel(textSprite(part.short, 4.5), part.step, null) };
  poseParts.push(rec);
  stepObjs.push({ obj: g, step: part.step, kind: 'part', id: part.id });
  if (probe) stepObjs.push({ obj: probe, step: part.step, kind: 'part', id: part.id + '_probe' });
  for (const pin of part.pins) {
    const t = new THREE.Mesh(new THREE.BoxGeometry(2, 4, 2), new THREE.MeshBasicMaterial({ visible: false }));
    t.position.set(...pin.local); g.add(t);
    pickable(t, `${pinLabel(part.id + ':' + pin.name)} → ${netDesc(part.id + ':' + pin.name)}`);
  }
}
const deg = (v) => v.map((d) => THREE.MathUtils.degToRad(d));
function applyPose(rec, mode) {
  const pose = rec.part.pose ? rec.part.pose[mode] : null;
  if (pose) { rec.g.position.set(...pose.pos); rec.g.rotation.set(...deg(pose.rot)); }
  rec.g.updateMatrixWorld(true);
  if (rec.probe) {
    const pp = rec.part.probe[mode]; rec.probe.position.set(...pp.pos); rec.probe.rotation.set(...deg(pp.rot)); rec.probe.updateMatrixWorld(true);
    if (rec.cable) { scene.remove(rec.cable); rec.cable.geometry.dispose(); }
    const a = rec.g.localToWorld(rec.cableFrom.clone()), b = rec.probe.localToWorld(rec.probeTop.clone());
    const lift = Math.max(a.y, b.y) + 30 + a.distanceTo(b) * .08;
    rec.cable = tube([a, a.clone().setY(a.y + 8), new THREE.Vector3((a.x + b.x) / 2, lift, (a.z + b.z) / 2), b.clone().setY(b.y + 15), b], rec.part.id === 'ph' ? 1.6 : 1.3, 0x111111);
    rec.cable.visible = rec.probe.visible;
    scene.add(rec.cable);
  }
  const lp = rec.g.localToWorld(new THREE.Vector3(...rec.part.pins[0].local)); rec.label.position.copy(lp).add(new THREE.Vector3(0, 16, 0));
}
for (const p of data.parts) if (p.pins && p.type !== 'esp32_devkit_v1') buildModule(p);
function pinWorld(end) {
  if (end.startsWith('BB')) return holePos(end);
  const [pid, pin] = end.split(':');
  const rec = poseParts.find((r) => r.part.id === pid);
  return rec.g.localToWorld(new THREE.Vector3(...rec.part.pins.find((x) => x.name === pin).local));
}

// ------------------------------------------------------------------ ESP32-CAM on MB base
const CAM = (() => {
  const part = PARTS.cam;
  const g = new THREE.Group();
  const W = 27, L = 40.5;
  const base = box(W, 1.6, L, 0x1b1b1b); base.position.y = 4; g.add(base);
  const usb = box(7.6, 2.6, 5.6, 0xb8bcc4, { metalness: .8 }); usb.position.set(0, 2, L / 2 - 2); g.add(usb);
  const ch = box(5, 1.5, 4, 0x222222); ch.position.set(0, 5.5, 8); g.add(ch);
  for (const dx of [-8, 8]) { const b = box(3.5, 1.6, 3.5, 0x333333); b.position.set(dx, 5.6, L / 2 - 6); g.add(b); }
  for (const sx of [-1, 1]) { const f = box(P, 8, 8 * P, 0x111111); f.position.set(sx * 11.43, 9, 0); g.add(f); }
  const cam = box(W, 1.6, L, 0x14301f); cam.position.y = 13.8; g.add(cam);
  const pinsTex = canvasTex(W, L, 20, (c) => {
    c.fillStyle = '#16302a'; c.fillRect(0, 0, W, L);
    c.fillStyle = '#c0c4cc'; c.fillRect(W / 2 - 7, .5, 14, 9); c.fillStyle = '#333'; c.font = 'bold 1.3px sans-serif'; c.textAlign = 'center'; c.fillText('microSD', W / 2, 5.5);
    c.textBaseline = 'middle';
    part.cam_pins.left.forEach((n, i) => { const z = L / 2 - 3.5 * P + i * P; c.fillStyle = '#d9b44a'; c.beginPath(); c.arc(W / 2 - 11.43, z, .8, 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = 'bold 1.15px sans-serif'; c.fillText(n, W / 2 - 7.8, z); });
    part.cam_pins.right.forEach((n, i) => { const z = L / 2 - 3.5 * P + i * P; c.fillStyle = '#d9b44a'; c.beginPath(); c.arc(W / 2 + 11.43, z, .8, 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = 'bold 1.15px sans-serif'; c.fillText(n, W / 2 + 7.8, z); });
    c.fillStyle = '#fff'; c.font = 'bold 1.4px sans-serif'; c.fillText('ESP32-CAM (AI-Thinker)', W / 2, L - 3);
  });
  g.add(topPlane(W, L, pinsTex, -W / 2, -L / 2, 14.62));
  const cm = box(8.5, 3, 8.5, 0x111111); cm.position.set(0, 16.2, 6); g.add(cm);
  const lens = cyl(3.2, 3.2, 4, 0x222222); lens.position.set(0, 19, 6); g.add(lens);
  const glass = cyl(2.2, 2.2, .3, 0x335577, { metalness: .9, roughness: .1 }); glass.position.set(0, 21.1, 6); g.add(glass);
  const fl = box(3, 1, 3, 0xffffee, { emissive: 0xffffcc, emissiveIntensity: .3 }); fl.position.set(-8, 15, 14); g.add(fl);
  scene.add(g);
  pickable(cam, `${part.label}\nLeft (SD slot at top): ${part.cam_pins.left.join(', ')}\nRight: ${part.cam_pins.right.join(', ')}\n${part.note}`);
  pickable(base, 'ESP32-CAM-MB USB base: micro-USB to the laptop (D26); IO0 + RST buttons for flashing.');
  stepObjs.push({ obj: g, step: part.step, kind: 'part', id: 'cam' });
  const label = addLabel(textSprite('ESP32-CAM on MB base', 5), part.step, null);
  return { part, g, label, usb: new THREE.Vector3(0, 2, L / 2 + 1), cable: null };
})();

// ------------------------------------------------------------------ demo table scene
const SC = data.scene;
const sceneItems = [];   // {obj, show(step)}
function addItem(obj, show) { scene.add(obj); sceneItems.push({ obj, show }); return obj; }
const inDemo = (s) => s === LAST_STEP;
{
  const t = SC.table; const W = t.x[1] - t.x[0], D = t.z[1] - t.z[0];
  const top = box(W, 25, D, 0x8a6a45); top.position.set(t.x[0] + W / 2, t.y - 12.5, t.z[0] + D / 2); scene.add(top);
  const tr = SC.tray; const tw = tr.x[1] - tr.x[0], td = tr.z[1] - tr.z[0];
  const tray = box(tw, 4, td, 0x2f6146); tray.position.set(tr.x[0] + tw / 2, t.y + 2, tr.z[0] + td / 2);
  addItem(tray, inDemo);
  const pot = SC.pot; const pg = new THREE.Group();
  const potM = cyl(pot.r_top, pot.r_bottom, pot.h, 0xb5562e, {}, 40); potM.position.y = pot.h / 2; pg.add(potM);
  const soil = cyl(pot.r_top - 5, pot.r_top - 5, 2, 0x5a3b22, {}, 40); soil.position.y = pot.soil_y; pg.add(soil);
  const stem = cyl(3, 4, 120, 0x4c7a2a); stem.position.y = pot.soil_y + 60; pg.add(stem);
  for (let i = 0; i < 6; i++) {
    const leaf = new THREE.Mesh(new THREE.ConeGeometry(14, 110, 4), mat(0x5f9a3a)); leaf.scale.z = .25;
    leaf.position.set(Math.cos(i) * 40, pot.soil_y + 120, Math.sin(i) * 40); leaf.rotation.set(Math.sin(i) * .9, i, Math.cos(i) * .9); pg.add(leaf);
  }
  pg.position.set(...pot.pos); addItem(pg, inDemo);
  pickable(potM, 'Potted plant = one management block. Moisture probe in the soil; start state: pot dry → IRRIGATE (05_demo_plan.md §2).');
  addItem(addLabel(textSprite('Potted plant\n(moisture probe in soil)', 22), 0, 'demo'), inDemo).position.set(pot.pos[0], 320, pot.pos[2]);
  const cupObj = (c, r = 35, h = 90) => {
    const g = new THREE.Group();
    const cup = new THREE.Mesh(new THREE.CylinderGeometry(r, r * .8, h, 32, 1, true), mat(0xffffff, { transparent: true, opacity: .25, side: THREE.DoubleSide })); cup.position.y = h / 2; g.add(cup);
    const water = cyl(r * .95 - 1, r * .8, h * .85, c.label === 'NUTRIENT' ? 0x9bbf6a : c.label === 'REFERENCE' ? 0xb39b6a : 0x9fd3ff, { transparent: true, opacity: .55 }, 32); water.position.y = h * .85 / 2; g.add(water);
    g.position.set(...c.pos);
    pickable(cup, `${c.label} cup` + ({ REFERENCE: ' — tap water + fertiliser; sets the TDS baseline (D117)', PLAIN: ' — tap water → FERTILISE (simulated)', NUTRIENT: ' — rehearsal only (not on the stage table, D89)', RINSE: ' — rinse probes between cups' }[c.label] || ''));
    return g;
  };
  for (const c of SC.cups) { addItem(cupObj(c), inDemo); addItem(addLabel(textSprite(c.label, 14), 0, 'demo'), inDemo).position.set(c.pos[0], 135, c.pos[2]); }
  const bc = SC.bench_cup; addItem(cupObj(bc, 30, 70), (s) => bc.steps.includes(s));
  addItem(addLabel(textSprite(bc.label, 5), 0, null), (s) => bc.steps.includes(s)).position.set(bc.pos[0], 85, bc.pos[2]);
  const pb = SC.power_bank; const pbm = box(...pb.size, 0x2b2f36); pbm.position.set(pb.pos[0], pb.pos[1] + pb.size[1] / 2, pb.pos[2]);
  addItem(pbm, inDemo); pickable(pbm, 'Power bank (soil node supply, D26). Test it stays on ≥ 15 min at node load.');
  addItem(addLabel(textSprite('Power bank', 14), 0, 'demo'), inDemo).position.set(pb.pos[0], 60, pb.pos[2]);
  const lp = SC.laptop; const lg = new THREE.Group();
  const lb = box(330, 18, 230, 0x9aa0a8, { metalness: .5 }); lb.position.y = 9; lg.add(lb);
  const st = canvasTex(330, 210, 2, (c) => { c.fillStyle = '#0c2217'; c.fillRect(0, 0, 330, 210); c.fillStyle = '#a6d25a'; c.font = 'bold 20px sans-serif'; c.fillText('SawitSense dashboard', 16, 34); c.fillStyle = '#f7f1de'; c.font = '14px sans-serif'; c.fillText('IRRIGATE — moist 24% < 30%', 16, 70); c.fillText('Ripeness: ripe 0.87 + heatmap', 16, 96); c.fillStyle = '#173b28'; c.fillRect(16, 115, 298, 80); c.fillStyle = '#f5a028'; c.fillRect(30, 160, 60, 25); c.fillRect(110, 140, 60, 45); c.fillRect(190, 125, 60, 60); });
  const scr = new THREE.Mesh(new THREE.BoxGeometry(330, 210, 6), [mat(0x555555), mat(0x555555), mat(0x555555), mat(0x555555), mat(0x555555), new THREE.MeshBasicMaterial({ map: st })]);
  scr.rotation.x = .25; scr.position.set(0, 115, 125); lg.add(scr);
  lg.position.set(...lp.pos); addItem(lg, (s) => s >= LAST_STEP - 1);
  pickable(lb, 'Presenter laptop: dashboard on the projector, ESP32-CAM on its USB (D26).');
  addItem(addLabel(textSprite('Laptop (dashboard → projector)', 16), 0, 'demo'), (s) => s >= LAST_STEP - 1).position.set(lp.pos[0], 280, lp.pos[2]);
  const cs = SC.cam_stand; const sg = new THREE.Group();
  const post = cyl(6, 6, 340, 0x444444); post.position.set(cs.pos[0], cs.pos[1] + 170, cs.pos[2]); sg.add(post);
  const arm = box(10, 8, 75, 0x444444); arm.position.set(cs.pos[0], cs.pos[1] + 335, cs.pos[2] + 32); sg.add(arm);
  const ft = box(120, 6, 80, 0x444444); ft.position.set(cs.pos[0], cs.pos[1] + 3, cs.pos[2]); sg.add(ft);
  addItem(sg, inDemo);
  const prt = canvasTex(148, 210, 2, (c) => { c.fillStyle = '#fbf6ea'; c.fillRect(0, 0, 148, 210); c.fillStyle = '#9d2a1e'; c.beginPath(); c.ellipse(74, 100, 50, 65, 0, 0, 7); c.fill(); c.fillStyle = '#f5a028'; for (let i = 0; i < 70; i++) { c.beginPath(); c.arc(74 + Math.cos(i * 2.4) * (i * .65), 100 + Math.sin(i * 2.4) * (i * .85), 5, 0, 7); c.fill(); } c.fillStyle = '#333'; c.font = 'bold 9px sans-serif'; c.fillText('A5 FFB print (ripe)', 22, 200); });
  const pr = topPlane(148, 210, prt, cs.print[0] - 74, cs.print[2] - 105, cs.print[1] + 1); addItem(pr, inDemo);
  pickable(pr, 'A5 D1 test print (held-out Indonesian FFB photo, D85/D89) under the camera, ≈ 30 cm (25–40 cm) below the lens (CC BY 4.0 dataset image, attribution on the back).');
  addItem(addLabel(textSprite('ESP32-CAM ≈ 30 cm (25–40 cm)\nabove D1 test print', 16), 0, 'demo'), inDemo).position.set(cs.print[0], 420, cs.print[2]);
  addItem(addLabel(textSprite('Soil node — OLED faces the audience', 16), 0, 'demo'), inDemo).position.set(80, 140, 60);
  addItem(addLabel(textSprite('AUDIENCE this side ↓', 18, { border: '#f4c95d' }), 0, 'demo'), inDemo).position.set(450, 30, 330);
}
const usbTag = addItem(addLabel(textSprite(SC.usb_soil.bench_label, 3.6, { border: '#ef5a40' }), 0, null), (s) => s < LAST_STEP);

// ------------------------------------------------------------------ wires
const wireRecs = [];
function buildWire(w, idx) {
  const a = pinWorld(w.from), b = pinWorld(w.to);
  const d = a.distanceTo(b);
  const h = Math.min(4 + d * .12, 22) + (idx % 3) * 1.3 + Math.max(a.y, b.y);
  const up = (v, k) => v.clone().setY(Math.max(v.y, 0) + k);
  const mid = a.clone().add(b).multiplyScalar(.5); mid.y = h;
  const pts = [a, up(a, Math.min(4, h * .5)), mid, up(b, Math.min(4, h * .5)), b];
  const col = WIRE_COLORS[w.color] ?? 0x888888;
  const m = tube(pts, .55, col, { emissive: col, emissiveIntensity: 0 });
  const g = new THREE.Group(); g.add(m);
  for (const e of [w.from, w.to]) if (e.startsWith('BB')) { const p = holePos(e); const plug = cyl(.8, .8, 3, 0x222222); plug.position.set(p.x, 1.5, p.z); g.add(plug); }
  const net = netDesc(w.from);
  const text = `${endDesc(w.from)} → ${endDesc(w.to)} → ${net}`;
  pickable(m, `${w.label}\n${text}\nNet ${w.net} · ${w.color} wire · step ${w.step}`, `${w.id}: ${w.label}\n${text}`);
  m.userData.wire = w;
  return g;
}
function rebuildWires() {
  for (const r of wireRecs) { scene.remove(r.obj); r.obj.traverse((o) => { if (o.geometry) o.geometry.dispose(); const i = pickables.indexOf(o); if (i >= 0) pickables.splice(i, 1); }); }
  wireRecs.length = 0;
  data.wires.forEach((w, i) => { const obj = buildWire(w, i); scene.add(obj); wireRecs.push({ obj, w }); });
}

// soil node USB cable (to laptop tag on the bench, to the power bank in the demo)
let usbCable = null;
function rebuildUsb(mode) {
  const unpick = (o) => { const i = pickables.indexOf(o); if (i >= 0) pickables.splice(i, 1); };
  if (usbCable) { scene.remove(usbCable); usbCable.geometry.dispose(); unpick(usbCable); }
  const a = ESP_USB.clone();
  const b = mode === 'demo' ? new THREE.Vector3(SC.power_bank.pos[0] + SC.power_bank.size[0] / 2 + 2, SC.power_bank.pos[1] + 11, SC.power_bank.pos[2]) : new THREE.Vector3(...SC.usb_soil.bench);
  usbCable = tube([a, a.clone().add(new THREE.Vector3(-15, 0, 0)), new THREE.Vector3((a.x + b.x) / 2, 8, (a.z + b.z) / 2 + 10), b], 1.6, 0x222222);
  scene.add(usbCable);
  usbTag.position.set(-8, 16, -24);   // behind BB1's left end: stays visible beside the 400 px side panel (H60-09)
  if (CAM.cable) { scene.remove(CAM.cable); CAM.cable.geometry.dispose(); unpick(CAM.cable); }
  const c0 = CAM.g.localToWorld(CAM.usb.clone());
  const lap = new THREE.Vector3(SC.laptop.pos[0] - 165, SC.laptop.pos[1] + 9, SC.laptop.pos[2] + 40);
  CAM.cable = tube([c0, c0.clone().add(new THREE.Vector3(0, mode === 'demo' ? 30 : 6, 15)), new THREE.Vector3((c0.x + lap.x) / 2, mode === 'demo' ? 60 : 15, (c0.z + lap.z) / 2 + 30), lap], 1.6, 0x222222);
  scene.add(CAM.cable);
  pickable(usbCable, mode === 'demo' ? 'Soil node USB → power bank (D26)' : 'Soil node USB → laptop for the Serial Monitor. Unplug before changing any wire.');
  pickable(CAM.cable, 'ESP32-CAM MB base USB → laptop (D26). Use a short data cable; brownout → 2-port ≥2 A bank.');
}

// ------------------------------------------------------------------ step logic / UI
let step = 0, showAll = false, showLabels = true, mapMode = false, curMode = null;
const sel = $('stepSelect');
data.steps.forEach((s) => { const o = document.createElement('option'); o.value = s.id; o.textContent = s.title; sel.appendChild(o); });
$('layoutWhy').innerHTML = `<b>${data.layout_decision.summary}</b><ul>${data.layout_decision.why.map((w) => `<li>${w}</li>`).join('')}</ul><i>Fallback:</i> ${data.layout_decision.fallback}`;

const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
const md = (s) => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>');

function setMode(mode) {
  if (mode === curMode) return;
  curMode = mode;
  for (const r of poseParts) applyPose(r, mode);
  const cp = CAM.part.pose[mode]; CAM.g.position.set(...cp.pos); CAM.g.rotation.set(...deg(cp.rot)); CAM.g.updateMatrixWorld(true);
  CAM.label.position.copy(CAM.g.position).add(new THREE.Vector3(0, mode === 'demo' ? 60 : 45, 0));
  rebuildWires(); rebuildUsb(mode);
  const oled = PARTS.oled; if (oled._screenMesh) oled._screenMesh.material.map = oled._screens[mode === 'demo' ? 'demo' : 'boot'];
  ['g', 'a', 'r'].forEach((c) => { const m = PARTS['led_' + c]._mat; if (m) m.emissiveIntensity = (mode === 'demo' && c === 'r') ? 1.6 : .15; });
}
function render_step() {
  tip.style.display = 'none'; if (typeof setHover === 'function') setHover(null);
  const s = data.steps.find((x) => x.id === step);
  const eff = showAll ? LAST_STEP : step;
  setMode(s.view === 'demo' || showAll ? 'demo' : 'bench');
  sel.value = step;
  $('stepTitle').textContent = s.title;
  $('stepRef').textContent = 'Source: ' + s.guide;
  $('stepText').innerHTML = s.instruction.map((t) => `<li>${md(t)}</li>`).join('');
  $('stepSerial').innerHTML = md(s.expected_serial);
  $('stepWrong').innerHTML = md(s.if_wrong);
  $('stepSafety').innerHTML = s.safety.map((t) => `<div class="safety">${md(t)}</div>`).join('');
  const parts = data.parts.filter((p) => p.step <= eff);
  $('stepParts').innerHTML = parts.map((p) => `<li class="${p.step === step && !showAll ? 'new' : ''}">${esc(p.label)}</li>`).join('') +
    data.wires.filter((w) => w.step === step).map((w) => `<li class="new">wire: ${esc(w.label)}</li>`).join('');
  for (const so of stepObjs) so.obj.visible = so.step <= eff;
  for (const r of poseParts) { if (r.cable) r.cable.visible = r.part.step <= eff; }
  if (CAM.cable) CAM.cable.visible = CAM.part.step <= eff;
  for (const r of wireRecs) { r.obj.visible = r.w.step <= eff; r.obj.userData.isNew = r.w.step === step && !showAll; }
  for (const it of sceneItems) it.obj.visible = it.show(showAll ? LAST_STEP : step);
  updateLabels();
  frame(s.view);
}
function updateLabels() {
  const eff = showAll ? LAST_STEP : step;
  const demo = curMode === 'demo';
  for (const l of labels) {
    let v = showLabels && l.userData.step <= eff;
    if (l.userData.onlyIn === 'bb') v = v && !demo;
    if (l.userData.onlyIn === 'demo') v = v && demo;
    const item = sceneItems.find((i) => i.obj === l);
    if (item) v = v && item.show(eff);
    l.visible = v;
  }
}
const VIEWS = {
  board: { target: [37, 0, 46], pos: [37, 130, 175] },
  cam: { target: [820, 10, 225], pos: [800, 170, 380] },
  demo: { target: [470, 60, 40], pos: [470, 950, 1650] },
};
function frame(view) {
  const v = VIEWS[view] || VIEWS.board;
  if (mapMode) {
    const span = view === 'demo' ? 1700 : view === 'cam' ? 220 : 150;
    camera = ortho; controls.object = ortho; controls.enableRotate = false;
    ortho.position.set(v.target[0], 1000, v.target[2] + 0.001); ortho.up.set(0, 0, -1); ortho.zoom = 1;
    ortho.userData.span = span; resize();
    controls.target.set(v.target[0], 0, v.target[2]);
  } else {
    camera = persp; controls.object = persp; controls.enableRotate = true;
    persp.up.set(0, 1, 0); persp.position.set(...v.pos); controls.target.set(...v.target);
  }
  controls.update();
}
function go(d) { step = Math.min(LAST_STEP, Math.max(0, step + d)); render_step(); }
$('prev').onclick = () => go(-1); $('next').onclick = () => go(1);
sel.onchange = () => { step = +sel.value; render_step(); };
const tog = (id, fn) => { $(id).onclick = () => { fn(); }; };
tog('tLabels', () => { showLabels = !showLabels; $('tLabels').classList.toggle('on', showLabels); updateLabels(); });
tog('tMap', () => { mapMode = !mapMode; $('tMap').classList.toggle('on', mapMode); render_step(); });
tog('tAll', () => { showAll = !showAll; $('tAll').classList.toggle('on', showAll); render_step(); });
tog('tReset', () => render_step());
window.addEventListener('keydown', (e) => {
  if (e.target.tagName === 'SELECT') return;
  if (e.key === 'ArrowRight') go(1); else if (e.key === 'ArrowLeft') go(-1);
  else if (e.key === 'l' || e.key === 'L') $('tLabels').click(); else if (e.key === 'm' || e.key === 'M') $('tMap').click();
  else if (e.key === 'a' || e.key === 'A') $('tAll').click(); else if (e.key === 'r' || e.key === 'R') $('tReset').click();
});

// ------------------------------------------------------------------ picking
const ray = new THREE.Raycaster();
const mouse = new THREE.Vector2();
const tip = $('tip');
let hovered = null;
function visibleChain(o) { while (o) { if (!o.visible) return false; o = o.parent; } return true; }
function pick(ev) {
  const r = renderer.domElement.getBoundingClientRect();
  mouse.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(mouse, camera);
  const hits = ray.intersectObjects(pickables, false).filter((h) => visibleChain(h.object));
  // prefer wires and pins over big bodies when several are under the cursor
  hits.sort((a, b) => (a.object.userData.wire || !a.object.material.visible ? 0 : 1) - (b.object.userData.wire || !b.object.material.visible ? 0 : 1) || a.distance - b.distance);
  return hits[0]?.object || null;
}
function setHover(o) {
  if (hovered && hovered.userData.wire) hovered.material.emissiveIntensity = 0;
  hovered = o;
  if (o && o.userData.wire) o.material.emissiveIntensity = .9;
}
renderer.domElement.addEventListener('pointermove', (ev) => {
  const o = pick(ev);
  setHover(o);
  if (o) { tip.style.display = 'block'; tip.textContent = o.userData.info; tip.style.left = ev.clientX + 14 + 'px'; tip.style.top = ev.clientY + 14 + 'px'; }
  else tip.style.display = 'none';
});
renderer.domElement.addEventListener('pointerleave', () => { tip.style.display = 'none'; setHover(null); });
renderer.domElement.addEventListener('click', (ev) => {
  const o = pick(ev);
  if (o) $('selected').innerHTML = `<div class="serial">${esc(o.userData.sel)}</div>`;
});

// ------------------------------------------------------------------ loop
function resize() {
  const w = app.clientWidth, h = app.clientHeight;
  renderer.setSize(w, h);
  persp.aspect = w / h; persp.updateProjectionMatrix();
  const span = ortho.userData.span || 210;
  ortho.left = -span / 2; ortho.right = span / 2; ortho.top = span / 2 * h / w; ortho.bottom = -span / 2 * h / w; ortho.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
resize();
render_step();
const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const t = clock.getElapsedTime();
  const pulse = .35 + .35 * Math.sin(t * 5);
  for (const r of wireRecs) { const m = r.obj.children[0]; if (m !== hovered) m.material.emissiveIntensity = r.obj.userData.isNew ? pulse : 0; }
  controls.update();
  renderer.render(scene, camera);
});
window.__sim = { data, scene, members, netDesc };   // for console debugging
