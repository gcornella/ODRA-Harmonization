// The moving figures of the ODRA page: a body (MHR, Meta, Apache-2.0) in the color of its class, with a gold watch.
// Built with esbuild into site/figures.js; see site/README.md.
import * as THREE from "three";
import { writing } from "./lettering.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

const D = window.ODRA_FIGURES;
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const AXES = ["ax", "ay", "az"];
const still = matchMedia("(prefers-reduced-motion: reduce)");

// ---------------------------------------------------------------- data
const raw = Uint8Array.from(atob(D.bin), c => c.charCodeAt(0)).buffer;
const view = (T, [o, n]) => new T(raw, o, n);
const M = D.mesh, V3 = a => new THREE.Vector3(...a);
for (const c of Object.values(D.clips)) {
  c.f = view(Int16Array, c.frames); c.m = view(Float32Array, c.morph);
  c.p = view(Uint16Array, c.pos); c.s = view(Int16Array, c.sig); c.len = c.p.length;
}

let shared = null;
function geometry() {
  if (shared) return shared;
  const g = new THREE.BufferGeometry(), q = view(Uint16Array, M.v), v = new Float32Array(q.length);
  for (let i = 0; i < q.length; i++) v[i] = q[i] / 65535 * M.size + M.min[i % 3];
  g.setAttribute("position", new THREE.BufferAttribute(v, 3));
  g.setIndex(new THREE.BufferAttribute(view(Uint16Array, M.f), 1));
  g.setAttribute("skinIndex", new THREE.BufferAttribute(view(Uint8Array, M.bi), 4));
  g.setAttribute("skinWeight", new THREE.BufferAttribute(view(Uint8Array, M.bw), 4, true));
  g.computeVertexNormals();
  const b = view(Int8Array, M.basis), n = M.nv * 3;
  g.morphAttributes.position = Array.from({ length: M.k }, (_, k) =>
    new THREE.BufferAttribute(Float32Array.from(b.subarray(k * n, k * n + n)), 3));
  g.morphTargetsRelative = true;
  return shared = g;
}

// ---------------------------------------------------------------- body, watch and objects
const mat = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .72, metalness: 0, toneMapped: false, ...o });   // only the gold is tone mapped
const add = (to, geo, m, p, r) => {
  const x = new THREE.Mesh(geo, m);
  if (p) x.position.set(...p); if (r) x.rotation.set(...r); to.add(x); return x;
};
const cyl = (r, h, s = 32, r2 = r) => new THREE.CylinderGeometry(r, r2, h, s);
const box = (x, y, z, r = .8) => new RoundedBoxGeometry(x, y, z, 3, Math.min(r, x / 2.01, y / 2.01, z / 2.01));

// The same gold for the watch and for the O of the title. A metal needs a room to reflect.
const room = r => new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .03).texture;
const shine = r => { r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.15; };
const gold = (env, o = {}) => new THREE.MeshStandardMaterial({ color: "#f5b22e", metalness: 1, roughness: .2, envMap: env, side: THREE.DoubleSide, ...o });

function watch(k, env) {
  const w = D.watch, g = new THREE.Group(), y = gold(env);
  const n = 56, ry = w.ry + .22, rz = w.rz + .22, half = 1.25 * k, th = .75, P = [], I = [], m = 9;
  const ring = [[-half, 0], ...Array.from({ length: m }, (_, i) => { const u = i / (m - 1) * 2 - 1; return [half * .96 * u, th * (1 - .35 * u * u)]; }), [half, 0]];   // rounded, like the ring
  for (let i = 0; i <= n; i++) {
    const a = i / n * 2 * Math.PI;
    for (const [x, h] of ring) P.push(x, Math.cos(a) * (ry + h), Math.sin(a) * (rz + h));
  }
  for (let i = 0; i < n; i++) for (let k = 0; k < m + 1; k++) {
    const a = i * (m + 2) + k, b = a + m + 2; I.push(a, a + 1, b, a + 1, b + 1, b);
  }
  const band = new THREE.BufferGeometry();
  band.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); band.setIndex(I); band.computeVertexNormals();
  add(g, band, y);
  add(g, box(4.7 * k, 4.9 * k, 1.5 * k, .8), y, [0, 0, rz + .7 * k]);
  add(g, box(3.1 * k, 3.3 * k, .3, .14), mat("#17181b", { roughness: .2 }), [0, 0, rz + 1.45 * k + .05]);
  g.matrix.makeBasis(V3(w.x), V3(w.y), V3(w.z)).setPosition(...w.c); g.matrixAutoUpdate = false;
  const hold = new THREE.Group(); hold.matrixAutoUpdate = false; hold.add(g);
  return hold;
}

function hand(side) {            // a group that follows a hand: x along the grip, y along the fingers, z out of the palm
  const h = D.hands[side], t = V3(h.t), f = V3(h.h), g = new THREE.Group(), hold = new THREE.Group();
  f.addScaledVector(t, -f.dot(t)).normalize();
  g.matrix.makeBasis(t, f, new THREE.Vector3().crossVectors(t, f)).setPosition(...h.o);
  g.matrixAutoUpdate = hold.matrixAutoUpdate = false; hold.add(g); hold.userData.bone = h.bone; hold.userData.in = g;
  return hold;
}

const PROPS = {
  curl(o) {
    for (const s of ["l", "r"]) {
      const h = hand(s), g = h.userData.in, d = mat("#3b3e44", { roughness: .5 });
      add(g, cyl(1.3, 14), mat("#8b8f96", { metalness: .3, roughness: .4 }), [0, 0, 0], [0, 0, Math.PI / 2]);
      for (const x of [-8.6, 8.6]) add(g, cyl(4.3, 5.2, 6), d, [x, 0, 0], [0, 0, Math.PI / 2]);
      o.follow.push(h); o.scene.add(h);
    }
  },
  reach(o) {
    const wood = mat("#d9dbdf"), leg = mat("#b9bcc2");
    add(o.scene, box(66, 3, 54), wood, [8, 71, 53]);
    for (const [x, z] of [[-21, 30], [37, 30], [-21, 76], [37, 76]]) add(o.scene, cyl(1.6, 69.5, 16), leg, [x, 34.8, z]);
    add(o.scene, cyl(17, 4, 40), wood, [0, 41.5, -4]); add(o.scene, cyl(3, 39, 20), leg, [0, 20, -4]); add(o.scene, cyl(15, 1.6, 40), leg, [0, .8, -4]);
    for (const [x, z, c] of [[8, 35, "#2f6bd0"], [22, 71, "#ffc400"]]) add(o.scene, cyl(5.6, 2.6, 40), mat(c, { roughness: .55 }), [x, 73.8, z]);
  },
  hang(o) {
    const post = mat("#b9bcc2"), line = 187, z = 41;
    for (const x of [-56, 56]) { add(o.scene, cyl(1.7, line + 5, 20), post, [x, (line + 5) / 2, z]); add(o.scene, cyl(8, 1.6, 32), post, [x, .8, z]); }
    add(o.scene, cyl(.45, 112, 10), mat("#6d727b"), [0, line, z], [0, 0, Math.PI / 2]);
    const wicker = mat("#c9a46f", { side: THREE.DoubleSide }), pts = [[0, 0], [17, 0], [21, 30], [22.4, 30], [22.4, 32], [20.4, 32], [16, 2], [0, 2]].map(a => new THREE.Vector2(...a));
    add(o.scene, new THREE.LatheGeometry(pts, 40), wicker, [0, 50, 40]); add(o.scene, cyl(20, 3, 40), post, [0, 48.5, 40]); add(o.scene, cyl(3, 47, 20), post, [0, 23.5, 40]); add(o.scene, cyl(14, 1.6, 40), post, [0, .8, 40]);
    const p = new THREE.Shape(); [[-7, 1], [-20, -1], [-31, -13], [-24, -20], [-18, -14], [-18, -52], [18, -52], [18, -14], [24, -20], [31, -13], [20, -1], [7, 1]].forEach(([x, y], k) => k ? p.lineTo(x, y) : p.moveTo(x, y)); p.quadraticCurveTo(0, -8, -7, 1);
    const cloth = mat(o.color, { side: THREE.DoubleSide, transparent: true }), shirt = add(o.scene, new THREE.ExtrudeGeometry(p, { depth: 1, bevelEnabled: false }), cloth);
    const l = new THREE.Vector3(), r = new THREE.Vector3(), top = new THREE.Vector3(0, line + .5, z - .5), ease = (a, b, t) => { t = Math.min(1, Math.max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t); };
    o.update = f => {               // the shirt goes up with the hands, stays on the line, and fades before the next one
      l.set(...D.hands.l.o).applyMatrix4(o.mats[D.hands.l.bone]); r.set(...D.hands.r.o).applyMatrix4(o.mats[D.hands.r.bone]); l.add(r).multiplyScalar(.5);
      shirt.position.copy(l).lerp(top, f < .5 ? ease(.3, .5, f) : 1); cloth.opacity = f < .5 ? ease(0, .06, f) : 1 - ease(.8, 1, f); shirt.visible = cloth.opacity > .01;
    };
  },
  wipe(o) {
    const f = mat("#c3c6cc"), z = o.palmZ;
    const glass = new THREE.Mesh(new THREE.PlaneGeometry(82, 92), new THREE.MeshBasicMaterial({ color: "#9cc3e6", transparent: true, opacity: .2, side: THREE.DoubleSide, depthWrite: false, toneMapped: false }));
    glass.position.set(20, 150, z + 1); o.scene.add(glass);
    for (const y of [104, 196]) add(o.scene, box(86, 3, 3), f, [20, y, z + 1]);
    for (const x of [-21.5, 61.5]) add(o.scene, box(3, 95, 3), f, [x, 150, z + 1]);
    const h = hand("l"); add(h.userData.in, box(15, 13, 1.8, .8), mat("#f7f8fa"), [0, 1, -1.2]);
    o.follow.push(h); o.scene.add(h);
  },
};

// The tasks of RehabSimUCI: a chair, a table and the two pucks.
const steel = () => mat("#b9bcc2"), puck = c => mat(c, { roughness: .55 }), BLUE = "#2f6bd0", YELLOW = "#ffc400";
function chair(o) {
  const wood = mat("#d9dbdf"), leg = steel();
  add(o.scene, box(38, 3.4, 37, 1.4), wood, [0, 41.6, -3]); add(o.scene, box(36, 22, 2.4, 1.2), wood, [0, 83, -18.6]);
  for (const x of [-16.5, 16.5]) { add(o.scene, cyl(1.3, 40.5, 14), leg, [x, 20.2, 13]); add(o.scene, cyl(1.3, 92, 14), leg, [x, 46, -18.6]); }
}
function table(o, x, z, w, d, top) {
  add(o.scene, box(w, 3, d), mat("#d9dbdf"), [x, top - 1.5, z]); const leg = steel();
  for (const i of [-1, 1]) for (const j of [-1, 1]) add(o.scene, cyl(1.5, top - 3, 14), leg, [x + i * (w / 2 - 4), (top - 3) / 2, z + j * (d / 2 - Math.min(4, d / 4))]);
}
const pucks = (o, ...at) => at.forEach(([x, z], k) => add(o.scene, cyl(4.7, 2.6, 40), puck([BLUE, YELLOW][k]), [x, 73.8, z]));
function held(o) {                // a puck in the hand; its free side is black
  const h = hand("l"), g = h.userData.in; add(g, cyl(4.7, 2.4, 40), puck(BLUE), [0, 1, 0], [Math.PI / 2, 0, 0]); add(g, cyl(3.7, .3, 40), puck("#1b1c20"), [0, 1, 1.2], [Math.PI / 2, 0, 0]);
  o.follow.push(h); o.scene.add(h);
}
Object.assign(PROPS, {
  a2(o) { chair(o); table(o, 9, 52, 76, 50, 72.5); pucks(o, [-15, 45], [36, 45]); },
  a4(o) { chair(o); table(o, 9, 54, 60, 54, 72.5); pucks(o, [19, 38], [21, 71]); },
  a6(o) { chair(o); table(o, 9, 43, 60, 44, 70); held(o); },
  a7(o) { chair(o); table(o, 9, 43, 60, 44, 72); held(o); },
  a9(o) { chair(o); held(o); }, a10(o) { chair(o); held(o); },
  c1: chair, c2: chair, c3: chair, c5: chair, c6: chair,
  c4(o) { chair(o); table(o, 14, 28, 50, 22, 76.2); },
});

// Camera: degrees to the watch side, height above the target, target, visible height (cm)
const CAM = { squat: [52, 10, [2, 90, 8], 204], curl: [32, 8, [2, 90, 4], 204], flexion: [58, 6, [2, 100, 12], 216],
  a2: [28, 40, [8, 76, 22], 124], a4: [58, 30, [6, 76, 26], 124], a6: [34, 34, [12, 82, 18], 92], a7: [66, 12, [8, 84, 12], 104],
  a9: [14, 8, [32, 82, 0], 150], a10: [18, 36, [15, 80, 8], 114], c1: [12, 6, [3, 86, 0], 112], c2: [30, 8, [18, 82, 8], 146],
  c3: [28, 28, [31, 82, 6], 148], c4: [70, 14, [10, 86, 26], 84], c5: [104, 10, [4, 108, -4], 142], c6: [66, 8, [8, 78, 2], 124],
  reach: [52, 24, [4, 70, 30], 184], hang: [133, 9, [0, 100, 22], 226], wipe: [140, 10, [13, 102, 18], 224] };

const qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), va = new THREE.Vector3(), vb = new THREE.Vector3(), one = new THREE.Vector3(1, 1, 1);

const BODY = { Fitness: "#9dbef5", Rehab: "#f2a49d", ADL: "#9adbb4" };   // light blue, red and green

class Figure {
  constructor(name, cls, big, env, right) {   // right: mirrored, so that the watch is on the right wrist
    const c = this.clip = D.clips[name]; this.name = name; c.cls = cls;
    const scene = this.scene = new THREE.Scene(), g = geometry(); this.color = classColor(cls); this.follow = [];
    const bones = Array.from({ length: M.nb }, () => new THREE.Bone());
    this.sk = new THREE.Skeleton(bones, bones.map(() => new THREE.Matrix4())); this.sk.computeBoneTexture(); this.sk.update = () => {};
    const x = this.body = new THREE.SkinnedMesh(g, mat(BODY[c.cls], { roughness: .8 }));
    x.bindMode = THREE.DetachedBindMode; x.bind(this.sk, new THREE.Matrix4()); x.frustumCulled = false; scene.add(x);
    this.w = watch(big, env); this.w.userData.bone = D.watch.bone; this.follow.push(this.w); scene.add(this.w);
    this.mats = Array.from({ length: M.nb }, () => new THREE.Matrix4());
    this.pose(0); const h = D.hands.l; this.palmZ = V3(h.o).applyMatrix4(this.mats[h.bone]).z + 1.5;
    PROPS[name]?.(this);
    scene.add(new THREE.HemisphereLight("#ffffff", "#b4b8c0", 1.9));
    const key = this.key = new THREE.DirectionalLight("#ffffff", 2.1); key.position.set(90, 260, 170); scene.add(key);
    const [az, up, at, hgt] = CAM[name]; this.at = V3(at); this.hgt = hgt; this.cam = new THREE.PerspectiveCamera(16, 1, 50, 2400);
    if (right) { scene.scale.x = -1; this.at.x *= -1; }
    const dist = hgt / 2 / Math.tan(8 * Math.PI / 180), a = az * Math.PI / 180, e = up * Math.PI / 180;
    this.dir = new THREE.Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e)); if (right) this.dir.x *= -1; this.dist = dist;
    this.cam.position.copy(this.at).addScaledVector(this.dir, dist); this.cam.lookAt(this.at);
    if (az > 90) { const back = new THREE.DirectionalLight("#ffffff", 1.5); back.position.copy(this.dir).multiplyScalar(300); scene.add(back); }   // seen from behind: light that side too
    this.pose(0);
  }
  pose(i) {                       // i: position in the 50 Hz sequence, may fall between samples
    const c = this.clip, a = Math.floor(i) % c.len, b = (a + 1) % c.len, r = i - Math.floor(i);
    let x = c.p[a] / 1000, y = c.p[b] / 1000; if (c.loop && y < x - c.n / 2) y += c.n; x += (y - x) * r;
    const f0 = Math.floor(x) % c.n, f1 = c.loop ? (f0 + 1) % c.n : Math.min(f0 + 1, c.n - 1), u = x - Math.floor(x), S = M.nb * 7, k = M.tscale;
    for (let j = 0; j < M.nb; j++) {
      const p = f0 * S + j * 7, q = f1 * S + j * 7, d = c.f;
      qa.set(d[p], d[p + 1], d[p + 2], d[p + 3]).normalize(); qb.set(d[q], d[q + 1], d[q + 2], d[q + 3]).normalize(); qa.slerp(qb, u);
      va.set(d[p + 4], d[p + 5], d[p + 6]).lerp(vb.set(d[q + 4], d[q + 5], d[q + 6]), u).multiplyScalar(k);
      this.mats[j].compose(va, qa, one).toArray(this.sk.boneMatrices, j * 16);
    }
    this.sk.boneTexture.needsUpdate = true;
    for (let j = 0; j < M.k; j++) { const w = c.m[f0 * M.k + j] * (1 - u) + c.m[f1 * M.k + j] * u; this.body.morphTargetInfluences[j] = w; }
    if (this.update) { const t = i / M.fs; let k = 0; while (k < c.reps - 1 && t >= c.marks[k + 1]) k++; this.update(Math.min(1, (t - c.marks[k]) / (c.marks[k + 1] - c.marks[k]))); }
    for (const h of this.follow) { h.matrix.copy(this.mats[h.userData.bone]); h.matrixWorldNeedsUpdate = true; }
  }
  size(w, h) { this.cam.aspect = w / h; const v = Math.max(1, .62 / (w / h)); this.cam.fov = 2 * Math.atan(Math.tan(8 * Math.PI / 180) * v) * 180 / Math.PI; this.cam.updateProjectionMatrix(); }
}

function floor(scene, r) {  // soft round shadow under the figure
  const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"), g = x.createRadialGradient(64, 64, 4, 64, 64, 64);
  g.addColorStop(0, "rgba(0,0,0,1)"); g.addColorStop(1, "rgba(0,0,0,0)"); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const p = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, toneMapped: false }));
  p.rotation.x = -Math.PI / 2; p.position.set(0, -.2, 6); p.renderOrder = -1; scene.add(p); return p.material;
}

// ---------------------------------------------------------------- signal drawing (2D canvas)
function fit(cv) {
  const d = Math.min(devicePixelRatio || 1, 2), w = cv.clientWidth, h = cv.clientHeight;
  if (cv.width !== Math.round(w * d) || cv.height !== Math.round(h * d)) { cv.width = Math.round(w * d); cv.height = Math.round(h * d); }
  const x = cv.getContext("2d"); x.setTransform(d, 0, 0, d, 0, 0); x.clearRect(0, 0, w, h); return [x, w, h];
}
const done = (c, t) => { let n = 0; while (n < c.reps && t >= c.marks[n + 1] - 1e-6) n++; return n; };

function trace(cv, c, i) {        // the small one under each figure
  const [x, w, h] = fit(cv), lo = c.lo - .5, hi = c.hi + .5, X = k => k / (c.len - 1) * w, Y = v => 3 + (hi - v) / (hi - lo) * (h - 12);
  const t = i / M.fs, n = done(c, t);
  x.fillStyle = css("--line"); for (let k = 1; k <= c.reps; k++) { x.fillStyle = k <= n ? css("--ink") : css("--line"); const a = c.marks[k - 1] / c.dur * w, b = c.marks[k] / c.dur * w; x.fillRect(a + 1, h - 4, b - a - 2, 3); }
  AXES.forEach((a, j) => {
    x.strokeStyle = css("--" + a); x.lineWidth = 1.4; x.lineJoin = "round";
    for (const [from, to, al] of [[0, i, 1], [i, c.len - 1, .22]]) {
      x.globalAlpha = al; x.beginPath(); for (let k = Math.floor(from); k <= to; k += 2) x.lineTo(X(k), Y(c.s[k * 3 + j] / 100)); x.stroke();
    }
  });
  x.globalAlpha = 1; x.fillStyle = css("--ink"); x.fillRect(X(i) - .5, 0, 1, h - 6);
}

/** Large signal plot. s: {n, dur, reps, peaks, unit, lo, hi, val(i, axis)}; hover: time in s or null. */
function plot(cv, s, hover) {
  const [x, w, h] = fit(cv), L = 44, Rr = 34, T = 26, B = 28, pw = w - L - Rr, ph = h - T - B, pad = (s.hi - s.lo) * .06, lo = s.lo - pad, hi = s.hi + pad;
  const X = t => L + t / s.dur * pw, Y = v => T + (hi - v) / (hi - lo) * ph; cv._x = [L, pw, s.dur];
  x.font = "12px " + css("--font"); x.textBaseline = "middle";
  const step = [.25, .5, 1, 2, 5, 10, 20, 50].find(k => (hi - lo) / k <= 6) || 100; x.textAlign = "right"; x.lineWidth = 1;
  for (let v = Math.ceil(lo / step) * step; v <= hi; v += step) { x.strokeStyle = css("--line"); x.beginPath(); x.moveTo(L, Y(v)); x.lineTo(w - Rr, Y(v)); x.stroke(); x.fillStyle = css("--muted"); x.fillText(+v.toFixed(2), L - 8, Y(v)); }
  x.textAlign = "center"; const ts = [1, 2, 5, 10].find(k => s.dur / k <= w / 70) || 20; for (let t = 0; t <= s.dur; t += ts) { x.fillStyle = css("--muted"); x.fillText(t + (t + ts > s.dur ? " s" : ""), X(t), h - 12); }
  x.textAlign = "left"; x.fillStyle = css("--muted"); x.fillText(s.unit, 6, 11);
  const every = Math.ceil(s.reps * 20 / pw);
  s.peaks.forEach((t, k) => { x.strokeStyle = css("--ink"); x.globalAlpha = .55; x.setLineDash([2, 3]); x.beginPath(); x.moveTo(X(t), T); x.lineTo(X(t), h - B); x.stroke(); x.setLineDash([]); x.globalAlpha = 1; x.textAlign = "center"; x.fillStyle = css("--ink"); x.font = "600 12px " + css("--font"); if (k % every === 0) x.fillText(k + 1, X(t), 11); });
  x.font = "600 12px " + css("--font"); const ends = AXES.map((a, j) => ({ a, y: Y(s.val(s.n - 1, j)) })).sort((p, q) => p.y - q.y);
  for (let k = 1; k < 3; k++) ends[k].y = Math.max(ends[k].y, ends[k - 1].y + 15);
  const over = Math.max(0, ends[2].y - (h - B)); ends.forEach(e => e.y -= over);
  AXES.forEach((a, j) => {
    x.strokeStyle = css("--" + a); x.lineWidth = 2; x.lineJoin = "round"; const st = Math.max(1, Math.floor(s.n / pw / 1.5)); x.beginPath(); for (let i = 0; i < s.n; i += st) x.lineTo(X(i / (s.n - 1) * s.dur), Y(s.val(i, j))); x.stroke();
    const e = ends.find(e => e.a === a); x.fillStyle = css("--" + a); x.beginPath(); x.arc(w - Rr + 8, e.y, 3.5, 0, 7); x.fill(); x.fillStyle = css("--ink"); x.textAlign = "left"; x.fillText(a, w - Rr + 15, e.y);
  });
  if (hover != null) {
    const i = Math.round(hover / s.dur * (s.n - 1)), t = hover, lab = [["", t.toFixed(1) + " s"], ...AXES.map((a, j) => [a, s.val(i, j).toFixed(s.unit === "g" ? 2 : 1)])], bw = 84, bx = X(t) + 12 + bw > w ? X(t) - 12 - bw : X(t) + 12;
    x.strokeStyle = css("--muted"); x.lineWidth = 1; x.beginPath(); x.moveTo(X(t), T); x.lineTo(X(t), h - B); x.stroke();
    x.fillStyle = css("--panel"); x.strokeStyle = css("--line"); x.beginPath(); x.roundRect(bx, T + 6, bw, 74, 8); x.fill(); x.stroke();
    lab.forEach(([a, v], k) => { const y = T + 19 + k * 16; if (a) { x.fillStyle = css("--" + a); x.beginPath(); x.arc(bx + 12, y, 3.5, 0, 7); x.fill(); x.beginPath(); x.arc(X(t), Y(s.val(i, k - 1)), 3.5, 0, 7); x.fill(); } x.fillStyle = css(a ? "--muted" : "--ink"); x.font = (a ? "" : "600 ") + "12px " + css("--font"); x.textAlign = "left"; x.fillText(a || v, a ? bx + 21 : bx + 9, y); if (a) { x.textAlign = "right"; x.fillStyle = css("--ink"); x.fillText(v, bx + bw - 9, y); } });
  }
}
/** The recording next to the large figure: what has passed is drawn in full, the rest is faint. */
function segment(cv, c, i, hover) {
  plot(cv, { n: c.len, dur: c.dur, reps: c.reps, peaks: [], unit: "m/s²", lo: c.lo, hi: c.hi, val: (k, j) => c.s[k * 3 + j] / 100 }, hover);
  const x = cv.getContext("2d"), [L, pw] = cv._x, h = cv.clientHeight, X = t => L + t / c.dur * pw, t = i / M.fs, n = done(c, t);
  if (hover == null) { x.fillStyle = css("--bg"); x.globalAlpha = .72; x.fillRect(X(t), 27, L + pw - X(t), h - 56); x.globalAlpha = 1; }
  x.textBaseline = "middle"; x.textAlign = "center"; x.font = "600 14px " + css("--font");
  for (let k = 0; k <= c.reps; k++) {
    x.strokeStyle = css("--ink"); x.globalAlpha = .4; x.lineWidth = 1; x.setLineDash([2, 3]); x.beginPath(); x.moveTo(X(c.marks[k]), 24); x.lineTo(X(c.marks[k]), h - 28); x.stroke(); x.setLineDash([]); x.globalAlpha = 1;
    if (k < c.reps) { x.fillStyle = css(k < n ? "--ink" : "--mark"); x.fillText(k + 1, X((c.marks[k] + c.marks[k + 1]) / 2), 12); }
  }
  x.fillStyle = css("--ink"); x.fillRect(X(t) - 1, 22, 2, h - 50);
}
function pointer(cv, on) { const f = e => { const [L, w, d] = cv._x, r = cv.getBoundingClientRect(), t = (e.clientX - r.left - L) / w * d; on(t < 0 || t > d ? null : t, e); }; cv.addEventListener("pointermove", f); cv.addEventListener("pointerdown", f); cv.addEventListener("pointerleave", e => on(null, e)); }

// ---------------------------------------------------------------- page
const classColor = c => css("--" + c.toLowerCase());
const shade = () => document.documentElement.dataset.theme === "dark" ? .5 : .24;   // strength of the shadow on the floor
function renderer(canvas) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: "low-power" });
  r.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); r.setClearColor(0, 0); return r;
}

let playing = !still.matches;
const visible = el => { const o = { on: false }; new IntersectionObserver(e => { o.on = e[e.length - 1].isIntersecting; }, { rootMargin: "80px" }).observe(el); return o; };

function strip(root) {
  const cv = root.querySelector("canvas.gl"), r = renderer(cv), env = room(r), cards = [...root.querySelectorAll("[data-clip]")].map((el, k) => {
    const f = new Figure(el.dataset.clip, el.dataset.cls, 1.5, env); f.floor = floor(f.scene, 62); f.floor.opacity = shade();
    return { el, f, box: el.querySelector(".fig"), tr: el.querySelector(".trace"), n: el.querySelector(".n"), i: still.matches ? f.clip.len * .06 + 10 : f.clip.len * .08 * k };
  });
  const see = visible(root); shine(r);
  const draw = dt => {
    const R = cv.getBoundingClientRect(); if (!R.width) return;
    const s = new THREE.Vector2(); r.getSize(s); if (s.x !== Math.round(R.width) || s.y !== Math.round(R.height)) r.setSize(Math.round(R.width), Math.round(R.height), false);
    r.setScissorTest(false); r.clear(); r.setScissorTest(true);
    for (const c of cards) {
      const b = c.box.getBoundingClientRect(), x = b.left - R.left, y = R.bottom - b.bottom; if (b.right < R.left || b.left > R.right) continue;
      c.i = (c.i + dt * M.fs) % (c.f.clip.len - 1); c.f.pose(c.i); c.f.size(b.width, b.height); r.setViewport(x, y, b.width, b.height); r.setScissor(x, y, b.width, b.height); r.render(c.f.scene, c.f.cam);
      trace(c.tr, c.f.clip, c.i); c.n.textContent = done(c.f.clip, c.i / M.fs);
    }
  };
  return { draw, see, recolor() { for (const c of cards) c.f.floor.opacity = shade(); } };
}

// ---------------------------------------------------------------- RehabSimUCI: twelve small figures and a large one
const TELL = {
  a2: "Touch the puck on one side of the table, then the puck on the other side.", a4: "Touch the near puck, then the far puck.",
  a6: "Hold a puck and turn the palm up and down.", a7: "Lift a puck from the table to the shoulder and bring it back.",
  a9: "Raise the arm to the side and lower it.", a10: "Keep the elbow at the side and swing the forearm out and back.",
  c1: "Lift both shoulders and let them down.", c2: "Raise the straight arm diagonally, between the front and the side.",
  c3: "Move the straight arm from the front to the side, at shoulder height.", c4: "Rest the forearm on a table and bend the wrist up and down.",
  c5: "With the elbow next to the head, straighten the arm toward the ceiling.", c6: "Keep the upper arm still and straighten the elbow behind the body.",
};
function rehab(root) {
  const cards = [...root.querySelectorAll("[data-task]")], tell = root.querySelector(".tell"), sig = tell.querySelector("canvas"), big = tell.querySelector(".fig"), $ = q => tell.querySelector(q);
  const sum = window.ODRA_SUMMARY.datasets.find(d => d.key === "RehabSimUCI"), fmt = v => v.toLocaleString("en-US");
  let at = null, hover = null, gl = null, r = null, figs = null;
  const pos = Object.fromEntries(cards.map((c, k) => [c.dataset.task, still.matches ? D.clips[c.dataset.task].len * .06 : D.clips[c.dataset.task].len * (.13 * k % 1)]));
  const paint = () => sig.clientWidth && segment(sig, D.clips[at], pos[at], hover);
  const show = (k, user) => {
    const c = D.clips[k], t = sum.task_table.find(t => t.task === c.task), [code, name] = c.task.split(" - "); at = k; pos[k] = still.matches ? c.len - 1.001 : 0; hover = null;
    cards.forEach(b => b.setAttribute("aria-pressed", b.dataset.task === k));
    $("h3").innerHTML = `<span class="code">${code}</span> ${name}`; $(".how").textContent = TELL[k];
    $(".facts").innerHTML = [[t.entries, "recordings"], [t.repetitions, "repetitions"], [t.median_cadence_s.toFixed(1) + " s", "per repetition"]].map(([v, l]) => `<div class="cell"><b>${typeof v === "number" ? fmt(v) : v}</b><span>${l}</span></div>`).join("");
    $(".cap").innerHTML = `Real recording, at real speed: 4 of the ${c.total} repetitions of ${c.stream}.`; paint();
    if (user) { const b = tell.getBoundingClientRect(); if (b.bottom > innerHeight || b.top < 60) tell.scrollIntoView({ block: b.height > innerHeight - 80 ? "start" : "nearest", behavior: still.matches ? "auto" : "smooth" }); }
  };
  cards.forEach(b => b.addEventListener("click", () => show(b.dataset.task, true))); pointer(sig, t => { hover = t; paint(); });
  new ResizeObserver(paint).observe(sig); show(cards[0].dataset.task);
  const see = visible(root), set = () => {     // the 3D part starts when the section comes near
    gl = root.querySelector("canvas.gl"); r = renderer(gl); shine(r); const env = room(r);
    figs = cards.map(el => { const f = new Figure(el.dataset.task, "Rehab", 1.5, env, true); f.floor = floor(f.scene, 62); f.floor.opacity = shade(); return { el: el.querySelector(".fig"), f, k: el.dataset.task }; });
    root.classList.add("live");
  };
  const draw = dt => {
    if (!see.on) return;
    if (!r) { try { set(); } catch (e) { console.warn("The 3D figures need WebGL:", e.message); root.classList.add("no3d"); r = false; } }
    for (const k in pos) pos[k] = (pos[k] + dt * M.fs) % (D.clips[k].len - 1);
    if (dt || hover == null) paint(); if (!r) return;
    const R = gl.getBoundingClientRect(), s = new THREE.Vector2(); r.getSize(s); if (s.x !== Math.round(R.width) || s.y !== Math.round(R.height)) r.setSize(Math.round(R.width), Math.round(R.height), false);
    r.setScissorTest(false); r.clear(); r.setScissorTest(true);
    const one = (f, el) => {
      const b = el.getBoundingClientRect(), x = b.left - R.left, y = R.bottom - b.bottom; if (b.bottom < 0 || b.top > innerHeight || !b.width) return;
      f.size(b.width, b.height); r.setViewport(x, y, b.width, b.height); r.setScissor(x, y, b.width, b.height); r.render(f.scene, f.cam);
    };
    for (const { f, k, el } of figs) { f.pose(pos[k]); one(f, el); if (k === at) one(f, big); }
  };
  return { draw, see, recolor() { paint(); if (figs) for (const g of figs) g.f.floor.opacity = shade(); }, _go(q) { for (const k in pos) pos[k] = q * D.clips[k].len; } };
}

// ---------------------------------------------------------------- the O of the title: a gold bracelet with a screen
// It is the watch of the figures and it rocks like a wrist. Three axes, x red, y green and z blue,
// are fixed to it, like the axes and the colors of the signals. The pun of the title is engraved in a darker gold (lettering.js).
function engraving(gap, flip) {      // gap: part of the circle that the screen covers
  const w = 4600, h = 480, c = document.createElement("canvas"), x = c.getContext("2d"), tw = Math.round(w * (1 - gap)), text = writing(tw, h), at = (w - tw) / 2; c.width = w; c.height = h;
  const tint = color => { const d = document.createElement("canvas"), y = d.getContext("2d"); d.width = tw; d.height = h; y.drawImage(text, 0, 0); y.globalCompositeOperation = "source-in"; y.fillStyle = color; y.fillRect(0, 0, tw, h); return d; };
  x.globalAlpha = .75; x.drawImage(tint("#ffeeb0"), at, 5); x.globalAlpha = 1; x.drawImage(tint("#754600"), at, 0);   // a light lower edge makes the letters look cut in
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 16; if (flip) t.repeat.x = -1; return t;
}

function display() {                 // what the small screen shows: a repetitive signal
  const c = document.createElement("canvas"), x = c.getContext("2d"); c.width = c.height = 256; x.fillStyle = "#121317"; x.fillRect(0, 0, 256, 256);
  x.strokeStyle = "#ffffff"; x.lineWidth = 17; x.lineCap = x.lineJoin = "round"; x.beginPath(); for (let i = 34; i <= 222; i += 2) x.lineTo(i, 128 - 52 * Math.sin((i - 34) / 188 * Math.PI * 5)); x.stroke();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;
}

function ring(root) {
  const cv = root.querySelector("canvas"), r = renderer(cv), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, 1, .1, 30), see = visible(root), half = .38;
  shine(r); cam.position.z = 7.05;
  const env = scene.environment = room(r), metal = gold(env);
  const outer = h => 1 - .055 * (h / half) ** 2, inner = h => .80 + .02 * (h / half) ** 2, pts = [], n = 24;
  for (let k = 0; k <= n; k++) { const h = half * (k / n * 2 - 1); pts.push(new THREE.Vector2(outer(h), h)); }
  for (let k = n; k >= 0; k--) { const h = half * (k / n * 2 - 1); pts.push(new THREE.Vector2(inner(h), h)); }
  pts.push(pts[0].clone());
  const body = new THREE.Group(); scene.add(body); body.rotation.order = "ZXY";
  body.add(new THREE.Mesh(new THREE.LatheGeometry(pts, 160), metal));
  for (const [f, off, side] of [[outer, .004, THREE.FrontSide], [inner, -.004, THREE.BackSide]]) {   // the phrases run once around, outside and inside
    const q = Array.from({ length: 13 }, (_, k) => { const h = half * .86 * (k / 6 - 1); return new THREE.Vector2(f(h) + off, h); });
    const g = new THREE.MeshBasicMaterial({ map: engraving(f === outer ? .145 : 0, f === inner), transparent: true, side, depthWrite: false, toneMapped: false }); body.add(new THREE.Mesh(new THREE.LatheGeometry(q, 160), g));
  }
  add(body, box(.80, .84, .26, .12), metal, [0, 0, 1.02]);                                    // the case and the screen
  add(body, box(.62, .66, .06, .028), mat("#121317", { roughness: .25 }), [0, 0, 1.135]);
  add(body, new THREE.PlaneGeometry(.52, .54), new THREE.MeshBasicMaterial({ map: display(), toneMapped: false }), [0, 0, 1.168]);
  for (const [color, d, len] of [["#ff0000", [0, 1, 0], .92], ["#00ff00", [-1, 0, 0], .70], ["#0000ff", [0, 0, 1], .70]]) {   // the axes of the watch: x along the arm, y across, z out of the screen
    const m = new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: .55, roughness: .8, metalness: 0, envMapIntensity: .6, toneMapped: false }), a = new THREE.Group(), head = .22;
    add(a, cyl(.042, len - head, 20), m, [0, (len - head) / 2, 0]); add(a, new THREE.ConeGeometry(.115, head, 28), m, [0, len - head / 2, 0]);
    a.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...d)); body.add(a);
  }
  add(body, new THREE.SphereGeometry(.075, 24, 16), mat("#2a2d34", { roughness: .4 }));
  const key = new THREE.DirectionalLight("#fff3d6", 2.2); key.position.set(-2, 4, 5); scene.add(key);
  let t = 0;   // starts leaning, with the screen, the letters and the three axes in view
  const draw = dt => {
    const w = cv.clientWidth, s = new THREE.Vector2(); r.getSize(s); if (!w) return; if (s.x !== w) r.setSize(w, cv.clientHeight, false);
    t += dt;   // turns to both sides and leans, but never so far that the O closes or the case reaches the D
    body.rotation.set(Math.PI / 2 - .52 - .18 * Math.cos(t * .62), .62 * Math.sin(t * .5) - .40, .20 * Math.sin(t * .41 - .9));
    r.render(scene, cam);
  };
  return { draw, see, recolor() {} };
}

function start() {
  const parts = [], row = document.getElementById("strip"), o = document.getElementById("ring");
  try { parts.push(strip(row)); row.classList.add("live"); } catch (e) { console.warn("The 3D figures need WebGL:", e.message); row.classList.add("no3d"); return; }
  try { parts.push(ring(o)); o.classList.add("live"); } catch (e) { console.warn("The title keeps its plain O:", e.message); }
  try { parts.push(rehab(document.getElementById("rehab"))); } catch (e) { console.warn("RehabSimUCI:", e.message); }
  const btns = [...document.querySelectorAll("[data-play]")], label = () => btns.forEach(b => { b.textContent = playing ? "Pause" : "Play"; b.setAttribute("aria-label", (playing ? "Pause" : "Play") + " the animations"); });
  btns.forEach(b => b.addEventListener("click", () => { playing = !playing; label(); })); label();
  document.addEventListener("odra-theme", () => parts.forEach(p => p.recolor()));
  parts.forEach(p => p.draw(0));   // first picture at once, before any animation frame
  let last = performance.now();
  const tick = now => { const dt = Math.min((now - last) / 1000, .1); last = now; for (const p of parts) if (p.see.on) p.draw(playing ? dt : 0); requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
}

// ---------------------------------------------------------------- real recordings
function real() {
  const root = document.getElementById("real"); if (!root) return; const cv = root.querySelector("canvas"), tabs = [...root.querySelectorAll("[data-real]")], cap = root.querySelector(".cap"); let s = null, h = null;
  const draw = () => cv.clientWidth && plot(cv, s, h);
  const show = k => {
    const d = D.real[k], v = [d.ax, d.ay, d.az], all = v.flat(); s = { n: d.ax.length, dur: d.dur, reps: d.reps, peaks: d.peaks, unit: d.unit, lo: Math.min(...all), hi: Math.max(...all), val: (i, j) => v[j][i] };
    tabs.forEach((t, i) => t.setAttribute("aria-pressed", i === k)); cap.innerHTML = `<b>${d.task.replace(/^[A-Z]\d+ - /, "")}</b> · ${d.dataset}, ${d.stream} · <b>${d.reps} repetitions</b> annotated in ${Math.round(d.dur)}\u00a0s`; draw();
  };
  tabs.forEach((t, i) => t.addEventListener("click", () => show(i))); pointer(cv, t => { h = t; draw(); }); new ResizeObserver(draw).observe(cv); document.addEventListener("odra-theme", draw); show(0);
}
real(); start();
