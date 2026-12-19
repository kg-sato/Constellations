'use strict';
// tools/pet_anim/lib.js: runtime of the pet animation storyboards (qa/canvas/15-pet-animations, built by build.py).
// A small 3D box renderer for the small-cube pets, a spring-driven pet actor that only moves the joints the built rig
// has (Body, Head, Ear, Tail, Leg/Shin, Wing, Fin, Jaw, Arm, accessory) plus the proposed Lid parts, 2D VFX, the TSR
// menu and the pen, and the board page (play, scrub, beats, table). The page supplies DEF, META, and SCENE.

// ---------------------------------------------------------------------------------------------- params, helpers
const P = window.P || (window.P = {});
for (const k in DEF) if (P[k] === undefined) P[k] = DEF[k];
const W = 640, H = 360, PI = Math.PI, TAU = PI * 2, DEG = PI / 180;
const FONT = '"Segoe UI Black", "Arial Black", "Segoe UI", system-ui, sans-serif';
const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
const lerp = (a, b, t) => a + (b - a) * t;
const span = (t, a, b) => clamp((t - a) / (b - a));
const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const bump = (u) => (u <= 0 || u >= 1 ? 0 : Math.sin(PI * u));
const wrapA = (a) => { a = (a + PI) % TAU; if (a < 0) a += TAU; return a - PI; };
const EZ = {
  out: (u) => 1 - Math.pow(1 - clamp(u), 3),
  in: (u) => Math.pow(clamp(u), 3),
  io: (u) => { u = clamp(u); return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; },
  back: (u) => { u = clamp(u); const c = 2.2, y = u - 1; return 1 + (c + 1) * y * y * y + c * y * y; },
  sine: (u) => 0.5 - 0.5 * Math.cos(PI * clamp(u)),
};
function rng(seed) { let s = (seed >>> 0) || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
const num = (k, d) => (typeof P[k] === 'number' && isFinite(P[k]) ? P[k] : d);
const on = (k) => P[k] === true || P[k] === 'true';
// beat-local progress windows: a key held from a to b with an ease in and out
const hold = (u, a, b, e = 0.12) => Math.min(sm(span(u, a, a + e)), 1 - sm(span(u, b - e, b)));

function C(h) { if (Array.isArray(h)) return h; const n = parseInt(String(h).slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; }
const css = (c, a) => 'rgba(' + (c[0] | 0) + ',' + (c[1] | 0) + ',' + (c[2] | 0) + ',' + (a === undefined ? 1 : +a.toFixed(3)) + ')';
const mulC = (c, k) => [Math.min(255, c[0] * k), Math.min(255, c[1] * k), Math.min(255, c[2] * k)];
const mixC = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
function hue(h, s = 0.85, l = 0.6) {
  const f = (n) => { const k = (n + h * 12) % 12, a = s * Math.min(l, 1 - l); return 255 * (l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1))); };
  return [f(0), f(8), f(4)];
}

// rarity colours and card fills (src/shared/Config/PetsConfig.luau Rarities: Color, Bg)
const RAR = {
  Common: { c: [190, 196, 204], bg: [[150, 156, 168], [70, 74, 84]] },
  Uncommon: { c: [92, 222, 92], bg: [[80, 200, 90], [24, 96, 34]] },
  Rare: { c: [64, 156, 255], bg: [[60, 150, 250], [20, 50, 140]] },
  Epic: { c: [176, 84, 255], bg: [[150, 80, 240], [56, 20, 120]] },
  Legendary: { c: [255, 196, 40], bg: [[250, 170, 40], [150, 70, 10]] },
  Mythic: { c: [255, 64, 140], bg: [[236, 60, 140], [110, 14, 60]] },
  Sacred: { c: [255, 244, 214], bg: [[250, 232, 180], [170, 124, 52]] },
  Divine: { c: [255, 196, 100], bg: [[255, 150, 50], [140, 40, 10]] },
  Celestial: { c: [160, 168, 255], bg: [[90, 84, 230], [20, 16, 80]] },
  Eternal: { c: [255, 120, 130], bg: [[226, 40, 64], [90, 0, 20]] },
  Cosmic: { c: [240, 90, 255], bg: [[200, 60, 240], [40, 110, 220]] },
  Supreme: { c: [255, 255, 255], bg: [[255, 90, 90], [70, 120, 255]], rainbow: true },
  Secret: { c: [40, 255, 230], bg: [[20, 60, 66], [6, 8, 16]] },
};
const TIER = [null,
  { n: 1, name: 'T1 Pals', rars: 'Common, Uncommon', col: [150, 225, 130] },
  { n: 2, name: 'T2 Show-offs', rars: 'Rare, Epic', col: [120, 150, 255] },
  { n: 3, name: 'T3 Legends', rars: 'Legendary, Mythic', col: [255, 170, 70] },
  { n: 4, name: 'T4 Ascended', rars: 'Sacred to Supreme', col: [255, 226, 140] },
  { n: 5, name: 'T5 Secret', rars: 'Secret', col: [40, 255, 230] },
];

// ---------------------------------------------------------------------------------------------- 3 x 4 matrices
const mT = (x, y, z) => [1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z];
const mRx = (a) => { const c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, 0, c, -s, 0, 0, s, c, 0]; };
const mRy = (a) => { const c = Math.cos(a), s = Math.sin(a); return [c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0]; };
const mRz = (a) => { const c = Math.cos(a), s = Math.sin(a); return [c, -s, 0, 0, s, c, 0, 0, 0, 0, 1, 0]; };
const mS = (x, y, z) => [x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0];
function mMul(A, B) {
  return [
    A[0] * B[0] + A[1] * B[4] + A[2] * B[8], A[0] * B[1] + A[1] * B[5] + A[2] * B[9], A[0] * B[2] + A[1] * B[6] + A[2] * B[10], A[0] * B[3] + A[1] * B[7] + A[2] * B[11] + A[3],
    A[4] * B[0] + A[5] * B[4] + A[6] * B[8], A[4] * B[1] + A[5] * B[5] + A[6] * B[9], A[4] * B[2] + A[5] * B[6] + A[6] * B[10], A[4] * B[3] + A[5] * B[7] + A[6] * B[11] + A[7],
    A[8] * B[0] + A[9] * B[4] + A[10] * B[8], A[8] * B[1] + A[9] * B[5] + A[10] * B[9], A[8] * B[2] + A[9] * B[6] + A[10] * B[10], A[8] * B[3] + A[9] * B[7] + A[10] * B[11] + A[11],
  ];
}
const mPt = (m, x, y, z) => [m[0] * x + m[1] * y + m[2] * z + m[3], m[4] * x + m[5] * y + m[6] * z + m[7], m[8] * x + m[9] * y + m[10] * z + m[11]];
// rotation in the order the actor uses: yaw, then pitch, then roll (degrees in, radians out)
const mRot = (rx, ry, rz) => mMul(mMul(mRy(ry), mRx(rx)), mRz(rz));

// camera: orbit round a target; pitch > 0 = above. f = focal length in design pixels.
function cam(o) {
  const cp = Math.cos(o.pitch * DEG), sp = Math.sin(o.pitch * DEG), cy = Math.cos(o.yaw * DEG), sy = Math.sin(o.yaw * DEG);
  const dir = [sy * cp, sp, cy * cp];
  const pos = [o.x + dir[0] * o.dist, o.y + dir[1] * o.dist, o.z + dir[2] * o.dist];
  const fwd = [-dir[0], -dir[1], -dir[2]];
  let rx = -fwd[2], rz = fwd[0]; const rl = Math.hypot(rx, rz) || 1; rx /= rl; rz /= rl;
  const right = [rx, 0, rz];
  const up = [right[1] * fwd[2] - right[2] * fwd[1], right[2] * fwd[0] - right[0] * fwd[2], right[0] * fwd[1] - right[1] * fwd[0]];
  return { pos, fwd, right, up, f: o.f, cx: o.cx, cy: o.cy, o };
}
function proj(c, p) {
  const dx = p[0] - c.pos[0], dy = p[1] - c.pos[1], dz = p[2] - c.pos[2];
  const x = dx * c.right[0] + dy * c.right[1] + dz * c.right[2];
  const y = dx * c.up[0] + dy * c.up[1] + dz * c.up[2];
  const z = dx * c.fwd[0] + dy * c.fwd[1] + dz * c.fwd[2];
  const zz = Math.max(0.1, z);
  return [c.cx + c.f * x / zz, c.cy - c.f * y / zz, z];
}
// a camera that frames a box of height h (and width w) round (x, y, z) into a rect of the given pixel height
function fitCam(o) {
  const dist = o.dist || 16;
  return cam({ x: o.x || 0, y: o.y, z: o.z || 0, yaw: o.yaw, pitch: o.pitch, dist, f: o.px * dist / o.h, cx: o.cx, cy: o.cy });
}

// ---------------------------------------------------------------------------------------------- rigs
// A part is one box. h = hinge in the parent's frame, o = box centre from the hinge, s = size (studs), role = which
// actor channel turns it (the built rig's Motion), rest = rest turn in degrees [rx, ry, rz].
// Axes: +Y up, the pet faces +Z, +X = its left. Rx(+) lowers a +Z part and raises a -Z part (tails); a leg's foot goes
// back with Rx(+); Rz(+) raises a +X wing; Ry(+) turns the face toward +X.
class Rig {
  constructor(o) { this.o = o; this.parts = []; this.by = {}; this.fam = o.fam || 'four'; this.hover = o.hover || 0; this.LH = o.legH || 0; this.stride = o.stride || 1.6; this.legs = []; }
  box(id, parent, h, o, s, col, x) {
    const p = Object.assign({ id, parent, h, o: o || [0, 0, 0], s, c: C(col || '#ff00ff'), bias: 0 }, x || {});
    this.parts.push(p); this.by[id] = p; return p;
  }
}
const SIDES = [[1, 'L'], [-1, 'R']];
const INK = '#141320';

function faceOn(r, head, fy, fz, hw, hh, o) {
  const ew = hw * (o.eyeW || 0.19), eh = hh * (o.eyeH || 0.3), ex = hw * (o.eyeX || 0.24), ey = fy + hh * (o.eyeY || 0.06);
  for (const [s, k] of SIDES) {
    r.box('Eye' + k, head, [s * ex, ey, fz], [0, 0, 0.02], [ew, eh, 0.05], o.eyeC || INK, { decal: 1, glow: !!o.eyeGlow });
    r.box('Shine' + k, 'Eye' + k, [-ew * 0.17, eh * 0.18, 0.05], [0, 0, 0], [ew * 0.36, eh * 0.3, 0.02], '#ffffff', { decal: 1 });
    // proposed rig change: Lid<L|R>, the eye's footprint in the head's skin colour, hidden at rest
    r.box('Lid' + k, head, [s * ex, ey + eh / 2 + 0.015, fz], [0, -eh / 2 - 0.015, 0.06], [ew * 1.18, eh + 0.06, 0.05], o.lidC || o.hc || o.c1, { role: 'lid' + k, decal: 2 });
    if (o.blush !== false) r.box('Blush' + k, head, [s * (ex + ew * 0.5), ey - eh * 0.66, fz], [0, 0, 0.012], [ew * 0.72, hh * 0.08, 0.03], '#ff8fae', { decal: 1 });
  }
  if (o.snout) {
    const sw = hw * (o.snoutW || 0.42), sh = hh * 0.3, sd = o.snoutD || 0.34;
    r.box('Snout', head, [0, fy - hh * 0.2, fz], [0, 0, sd / 2 - 0.02], [sw, sh, sd], o.snout);
    r.box('Nose', 'Snout', [0, sh * 0.22, sd - 0.02], [0, 0, 0.02], [sw * (o.noseW || 0.34), sh * 0.36, 0.06], o.nose || INK, { decal: 1 });
    if (o.nostrils) for (const [s] of SIDES) r.box('Nostril' + s, 'Snout', [s * sw * 0.18, 0, sd - 0.01], [0, 0, 0.02], [sw * 0.14, sh * 0.26, 0.04], '#5a2a36', { decal: 2 });
    if (o.tusks) for (const [s] of SIDES) r.box('Tusk' + s, 'Snout', [s * sw * 0.55, -sh * 0.1, sd * 0.8], [0, sh * 0.2, 0], [0.12, sh * 0.6, 0.12], '#fff6e6');
  }
  if (o.beak) r.box('Beak', head, [0, fy - hh * 0.14, fz], [0, 0, 0.16], [hw * 0.32, hh * 0.2, 0.34], o.beak);
  if (o.mouth) r.box('Mouth', head, [0, fy - hh * 0.3, fz], [0, 0, 0.01], [hw * 0.16, hh * 0.05, 0.03], '#3a1626', { decal: 1 });
}

function earsOn(r, head, fy, hz, hw, hh, hd, o) {
  const t = o.ears;
  if (!t) return;
  for (const [s, k] of SIDES) {
    if (t === 'point') {
      const eh2 = hh * (o.earH || 0.4);
      r.box('Ear' + k, head, [s * hw * 0.3, fy + hh / 2 - 0.06, hz - hd * 0.12], [0, eh2 / 2, 0], [hw * 0.28, eh2, hd * 0.22], o.earC || o.hc || o.c1, { role: 'ear' + k, rest: [0, 0, -s * 8] });
      r.box('EarIn' + k, 'Ear' + k, [0, eh2 * 0.42, hd * 0.11 + 0.005], [0, 0, 0], [hw * 0.14, eh2 * 0.6, 0.04], o.earIn || '#ffb3c4', { decal: 1 });
      if (o.earTip) r.box('EarTip' + k, 'Ear' + k, [0, eh2 + 0.06, 0], [0, 0, 0], [hw * 0.18, 0.22, hd * 0.2], o.earTip, { glow: !!o.tipGlow });
    } else if (t === 'flop') {
      r.box('Ear' + k, head, [s * hw * 0.47, fy + hh * 0.32, hz], [s * 0.05, -hh * 0.3, 0], [hw * 0.17, hh * 0.66, hd * 0.4], o.earC || o.c2, { role: 'ear' + k, rest: [0, 0, s * 12], flop: 1 });
    } else if (t === 'nub') {
      r.box('Ear' + k, head, [s * hw * 0.42, fy + hh / 2 - 0.05, hz - hd * 0.15], [0, hh * 0.1, 0], [hw * 0.2, hh * 0.22, hd * 0.14], o.earC || o.hc || o.c1, { role: 'ear' + k, rest: [0, 0, -s * 25] });
    } else if (t === 'horn') {
      r.box('Ear' + k, head, [s * hw * 0.3, fy + hh / 2 - 0.08, hz - hd * 0.2], [0, hh * 0.24, 0], [hw * 0.12, hh * 0.5, hd * 0.12], o.earC || '#b8bcc8', { role: 'ear' + k, rest: [-25, 0, -s * 12] });
    }
  }
}

function tailOn(r, o, bh, bd) {
  const t = o.tail, base = [0, bh * 0.16, -bd / 2 + 0.06], L = o.tailL || 1.2, w = o.tailW || 0.6;
  if (!t) return;
  if (t === 'bushy') {
    r.box('Tail', 'Body', base, [0, 0, -L / 2], [w, w * 0.9, L], o.tailC || o.c1, { role: 'tail', rest: [38, 0, 0] });
    r.box('TailTip', 'Tail', [0, 0, -L], [0, 0, 0.06], [w * 0.88, w * 0.82, L * 0.34], o.tipC || '#ffffff', { glow: !!o.tipGlow });
  } else if (t === 'stub') {
    r.box('Tail', 'Body', base, [0, 0, -L / 2], [w, w, L], o.tailC || o.c1, { role: 'tail', rest: [62, 0, 0] });
  } else if (t === 'thin') {
    r.box('Tail', 'Body', base, [0, 0, -L / 2], [w, w, L], o.tailC || o.c1, { role: 'tail', rest: [20, 0, 0] });
    r.box('Tuft', 'Tail', [0, 0, -L], [0, 0, 0], [w * 2.1, w * 2.1, w * 2.2], o.tipC || o.c2);
  } else if (t === 'dragon') {
    r.box('Tail', 'Body', [0, bh * 0.0, -bd / 2 + 0.1], [0, 0, -L / 2], [w, w * 0.85, L], o.tailC || o.c1, { role: 'tail', rest: [14, 0, 0] });
    r.box('TailSpade', 'Tail', [0, 0, -L], [0, 0.1, -0.15], [w * 0.4, w * 1.3, 0.5], o.c2);
    r.box('TailSpike', 'Tail', [0, w * 0.45, -L * 0.45], [0, 0.12, 0], [0.16, 0.3, 0.3], '#ffe64a');
  } else if (t === 'fan3') {
    for (const [id, yaw] of [['TailL', 34], ['Tail', 0], ['TailR', -34]]) {
      const role = id === 'Tail' ? 'tail' : id === 'TailL' ? 'tailL' : 'tailR';
      r.box(id, 'Body', [0, bh * 0.22, -bd / 2 + 0.1], [0, 0, -L / 2], [w, w * 0.8, L], o.tailC || o.c1, { role, rest: [58, yaw, 0] });
      r.box(id + 'Tip', id, [0, 0, -L], [0, 0, 0.12], [w * 0.92, w * 0.74, L * 0.32], o.tipC || '#ff9bd6', { glow: !!o.tipGlow });
      r.box(id + 'Dot', id + 'Tip', [0, w * 0.37, 0.05], [0, 0, 0], [w * 0.4, 0.06, w * 0.34], '#ffe66a', { decal: 1 });
    }
  }
}

function wingsOn(r, o, bw, bh) {
  const wl = o.wingL || 2.0, wd = o.wingD || 1.3;
  for (const [s, k] of SIDES) {
    r.box('Wing' + k, 'Body', [s * (bw / 2 - 0.05), bh * 0.4, 0.1], [s * wl / 2, 0.04, -0.2], [wl, 0.12, wd], o.wingC || '#3d6be0', { role: 'wing' + k, rest: [0, s * 12, s * 52] });
    r.box('WingBone' + k, 'Wing' + k, [s * wl / 2, 0.07, wd * 0.32 - 0.2], [0, 0, 0], [wl * 1.04, 0.14, 0.2], o.boneC || '#b9bdc9');
    for (let i = 0; i < 3; i++) r.box('WingSpike' + k + i, 'Wing' + k, [s * wl * (0.35 + i * 0.27), 0.05, -wd * 0.5 - 0.05], [0, 0, 0], [0.16, 0.16, 0.42], o.spikeC || '#ffe64a');
  }
}

function accOn(r, o, head, hc, hh) {
  const k = o.acc, top = hc[1] + hh / 2;
  if (!k) return;
  const ring = (id, parent, at, n, rad, col, glow, cube, rest) => {
    r.box(id, parent, at, [0, 0, 0], [0.01, 0.01, 0.01], '#000', { role: 'acc', hidden: true, rest: rest || [0, 0, 0] });
    for (let i = 0; i < n; i++) {
      const a = i / n * TAU;
      r.box(id + 'B' + i, id, [Math.cos(a) * rad, 0, Math.sin(a) * rad], [0, 0, 0], [cube, cube * 0.42, cube], col, { glow, rest: [0, -a / DEG, 0] });
    }
  };
  const gold = o.accC || '#ffd45a';
  if (k === 'halo') ring('Acc', head, [0, top + (o.accH || 0.8), hc[2] - 0.1], 14, o.accR || 0.62, gold, true, 0.3);
  if (k === 'halo2') { ring('Acc', head, [0, top + 0.8, hc[2] - 0.1], 14, 0.62, gold, true, 0.3); }
  if (k === 'core') {
    ring('Acc', head, [0, top + 0.95, hc[2] - 0.2], 12, 0.5, '#ffe14d', true, 0.24);
    r.box('AccCore', 'Acc', [0, 0.04, 0], [0, 0, 0], [0.5, 0.18, 0.5], '#16141c');
  }
  if (k === 'star') {
    r.box('Acc', head, [0, top + 0.95, hc[2] - 0.1], [0, 0, 0], [0.34, 0.34, 0.16], '#bff6ff', { role: 'acc', glow: true });
    for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; r.box('AccP' + i, 'Acc', [Math.sin(a) * 0.3, Math.cos(a) * 0.3, 0], [0, 0.12, 0], [0.18, 0.3, 0.12], '#bff6ff', { glow: true, rest: [0, 0, -a / DEG] }); }
  }
  if (k === 'ring') ring('Acc', 'Body', [0, 0.2, 0], 20, 1.55, '#ff8a96', true, 0.32, [22, 0, 0]);
  if (k === 'planet') {
    r.box('Acc', 'Body', [0, 0.3, 0], [0, 0, 0], [0.01, 0.01, 0.01], '#000', { role: 'orb', hidden: true });
    r.box('Planet', 'Acc', [1.7, 0.7, 0], [0, 0, 0], [0.7, 0.7, 0.7], '#7c4dff', { glow: false });
    r.box('PlanetBand', 'Planet', [0, 0, 0], [0, 0, 0], [1.25, 0.08, 1.25], '#ff8af0', { glow: true, rest: [18, 0, 12] });
  }
  if (k === 'crown') {
    ring('Acc', head, [0, top + 0.9, hc[2] - 0.1], 14, 0.62, '#ffffff', true, 0.3);
    r.box('Crown', head, [0, top, hc[2] - 0.05], [0, 0.12, 0], [0.9, 0.24, 0.7], '#ffd23f');
    for (let i = 0; i < 3; i++) r.box('CrownP' + i, 'Crown', [(i - 1) * 0.32, 0.3, 0], [0, 0, 0], [0.16, 0.28, 0.16], i === 1 ? '#ff5ad2' : '#5ad2ff', { glow: true });
  }
}

function legsOn(r, o, bw, bh, bd) {
  const LH = o.legH, lw = o.legW || 0.46, ld = o.legD || 0.5;
  const lx = bw / 2 - lw * 0.58, lz = bd / 2 - ld * 0.62;
  for (const [id, x, z] of [['FL', lx, lz], ['FR', -lx, lz], ['HL', lx, -lz], ['HR', -lx, -lz]]) {
    const top = -bh / 2 + 0.2, len = LH + 0.2, a = len * 0.55, b = len - a;
    r.box('Leg' + id, 'Body', [x, top, z], [0, -a / 2, 0], [lw, a, ld], o.legC || o.c1, { role: 'leg', leg: id });
    r.box('Shin' + id, 'Leg' + id, [0, -a, 0], [0, -b / 2, 0.03], [lw * 0.95, b, ld * 1.08], o.legC || o.c1, { role: 'shin', leg: id });
    if (o.sock) r.box('Sock' + id, 'Shin' + id, [0, -b + 0.1, 0.03], [0, 0, 0], [lw * 1.0, 0.2, ld * 1.12], o.sock, { decal: 1 });
    r.legs.push(id);
  }
}

function quad(o) {
  const r = new Rig(o);
  const [bw, bh, bd] = o.body, LH = o.legH;
  r.box('Body', null, [0, LH + bh / 2, 0], [0, 0, 0], o.body, o.c1, { role: 'body' });
  if (o.belly) r.box('Belly', 'Body', [0, -bh * 0.1, bd / 2], [0, 0, 0.02], [bw * 0.64, bh * 0.62, 0.12], o.belly, { decal: 1 });
  if (o.band) { r.box('Band', 'Body', [0, -bh * 0.05, 0], [0, 0, 0], [bw * 1.02, bh * 0.3, bd * 1.02], o.band, { decal: 1 }); }
  if (o.patch) r.box('Patch', 'Body', [bw * 0.2, bh * 0.2, -bd * 0.12], [0, 0, 0], [bw * 0.66, bh * 0.66, bd * 0.4], o.patch, { decal: 1 });
  const [hw, hh, hd] = o.head;
  const hc = [0, hh * 0.42, hd * 0.34];
  r.box('Head', 'Body', [0, bh * 0.34, bd / 2 - 0.12], hc, o.head, o.hc || o.c1, { role: 'head' });
  const fz = hc[2] + hd / 2, fy = hc[1];
  faceOn(r, 'Head', fy, fz, hw, hh, o);
  earsOn(r, 'Head', fy, hc[2], hw, hh, hd, o);
  if (o.mane) r.box('Mane', 'Head', [0, fy + 0.05, hc[2] - hd * 0.32], [0, 0, 0], [hw * 1.32, hh * 1.36, hd * 0.55], o.mane);
  if (o.helmet) {
    r.box('Helmet', 'Head', [0, fy + hh / 2 + 0.02, hc[2]], [0, 0.12, 0], [hw * 1.1, 0.34, hd * 1.08], '#e5b13a');
    r.box('Crest', 'Helmet', [0, 0.3, -0.05], [0, 0.38, 0], [0.32, 0.8, hd * 0.92], '#3c74e6');
  }
  if (o.horns) for (const [s, k] of SIDES) r.box('Horn' + k, 'Head', [s * hw * 0.24, fy + hh / 2 - 0.05, hc[2] - hd * 0.25], [0, 0.26, 0], [0.2, 0.56, 0.2], '#c2c6d2', { rest: [-28, 0, -s * 10] });
  if (o.spikes) for (let i = 0; i < 3; i++) r.box('Spike' + i, 'Head', [(i - 1) * 0.26, fy + hh / 2, hc[2] + 0.1 - i * 0.05], [0, 0.16, 0], [0.14, 0.34 - Math.abs(i - 1) * 0.08, 0.14], '#ffe64a');
  if (o.jaw) {
    r.box('Jaw', 'Head', [0, fy - hh * 0.36, fz - 0.25], [0, -0.07, 0.3], [hw * 0.46, hh * 0.16, 0.62], o.snout || o.c1, { role: 'jaw' });
    for (const [s] of SIDES) r.box('Tooth' + s, 'Jaw', [s * hw * 0.12, 0.05, 0.55], [0, 0.06, 0], [0.12, 0.13, 0.08], '#ffffff');
  }
  legsOn(r, o, bw, bh, bd);
  tailOn(r, o, bh, bd);
  if (o.wings) wingsOn(r, o, bw, bh);
  accOn(r, o, 'Head', hc, hh);
  r.stride = o.stride || (LH * 1.5 + 0.4);
  return r;
}

function bird(o) {
  const r = new Rig(Object.assign({ fam: 'bird' }, o));
  const [bw, bh, bd] = o.body, LH = o.legH;
  r.box('Body', null, [0, LH + bh / 2, 0], [0, 0, 0], o.body, o.c1, { role: 'body' });
  r.box('Belly', 'Body', [0, -bh * 0.12, bd / 2], [0, 0, 0.01], [bw * 0.66, bh * 0.6, 0.1], o.belly, { decal: 1 });
  const [hw, hh, hd] = o.head, hc = [0, hh * 0.44, hd * 0.16];
  r.box('Head', 'Body', [0, bh * 0.36, bd * 0.08], hc, o.head, o.hc || o.c1, { role: 'head' });
  const fy = hc[1], fz = hc[2] + hd / 2;
  faceOn(r, 'Head', fy, fz, hw, hh, o);
  for (let i = 0; i < 3; i++) r.box('Tuft' + i, 'Head', [(i - 1) * 0.16, fy + hh / 2, hc[2] + 0.1 - Math.abs(i - 1) * 0.1], [0, 0.1, 0], [0.13, 0.22 + (i === 1 ? 0.1 : 0), 0.13], o.c3 || o.c1);
  for (const [s, k] of SIDES) {
    r.box('Wing' + k, 'Body', [s * bw / 2, bh * 0.3, 0], [s * 0.07, -bh * 0.3, -0.05], [0.14, bh * 0.62, bd * 0.66], o.wingC || o.c1, { role: 'wing' + k });
    r.box('Leg' + k, 'Body', [s * bw * 0.22, -bh / 2 + 0.05, 0.05], [0, -(LH + 0.05) / 2, 0], [0.16, LH + 0.05, 0.16], o.legC, { role: 'leg', leg: k });
    r.box('Foot' + k, 'Leg' + k, [0, -LH - 0.02, 0.08], [0, 0, 0], [0.36, 0.08, 0.44], o.legC);
    r.legs.push(k);
  }
  r.box('Tail', 'Body', [0, bh * 0.05, -bd / 2], [0, 0, -0.17], [bw * 0.42, bh * 0.2, 0.36], o.c3 || o.c1, { role: 'tail', rest: [40, 0, 0] });
  r.stride = 0.9;
  return r;
}

const SPECIES = {
  fox: (o) => quad(Object.assign({ name: 'Prism Fox', rar: 'Uncommon', c1: '#ef8370', hc: '#ef8370', belly: '#fff4ee', body: [1.7, 1.3, 1.95], head: [2.0, 1.4, 1.6], legH: 1.0, snout: '#fff4ee', nose: '#3a2430', ears: 'point', earTip: '#5ee6f0', earIn: '#ffd0d6', tail: 'bushy', tailL: 1.25, tailW: 0.66, tipC: '#5ee6f0', tipGlow: true, sock: '#fff4ee' }, o)),
  puppy: (o) => quad(Object.assign({ name: 'Cloud Puppy', rar: 'Rare', c1: '#f6f7fc', hc: '#f6f7fc', c2: '#a9d3ff', belly: '#ffffff', patch: '#bfe0ff', body: [1.8, 1.4, 2.0], head: [2.1, 1.55, 1.65], legH: 1.0, snout: '#ffffff', nose: '#5a463c', ears: 'flop', earC: '#a9d3ff', tail: 'stub', tailL: 0.7, tailW: 0.42, sock: '#cfe6ff' }, o)),
  lion: (o) => quad(Object.assign({ name: 'Cosmic Lion', rar: 'Legendary', fam: 'four', c1: '#ffc54a', hc: '#ffc54a', c2: '#7a3cd0', belly: '#fff0c8', body: [1.9, 1.45, 2.2], head: [2.0, 1.5, 1.55], legH: 1.05, snout: '#fff0c8', nose: '#7a3cd0', ears: 'nub', mane: '#7a3cd0', jaw: true, tail: 'thin', tailL: 1.5, tailW: 0.22, tipC: '#7a3cd0', sock: '#fff0c8' }, o)),
  dragon: (o) => quad(Object.assign({ name: 'Storm Dragon', rar: 'Mythic', fam: 'flyer', c1: '#3cc8e6', hc: '#3cc8e6', belly: '#c9ced8', body: [1.9, 1.6, 2.2], head: [2.0, 1.55, 1.6], legH: 1.1, snout: '#7fe0f0', nose: '#2a6a80', noseW: 0.5, ears: 'horn', jaw: true, spikes: true, wings: true, wingL: 2.2, wingD: 1.4, tail: 'dragon', tailL: 1.7, tailW: 0.75, sock: '#2aa6c4' }, o)),
  boar: (o) => quad(Object.assign({ name: 'Hoplite Boar', rar: 'Sacred', c1: '#3a2f36', hc: '#3a2f36', band: '#d6703e', body: [1.9, 1.5, 2.1], head: [2.0, 1.6, 1.6], legH: 1.05, snout: '#d99a9e', snoutW: 0.5, noseW: 0.001, nostrils: true, tusks: true, ears: 'nub', helmet: true, tail: 'thin', tailL: 0.7, tailW: 0.18, tipC: '#d6703e', sock: '#d6703e', acc: 'halo', accH: 1.5 }, o)),
  kitsune: (o) => quad(Object.assign({ name: 'Void Kitsune', rar: 'Secret', c1: '#f2eff8', hc: '#f4f1fa', belly: '#d8cdf0', body: [1.7, 1.35, 1.95], head: [2.0, 1.6, 1.65], legH: 1.1, snout: '#e2daf2', nose: '#6a48b8', ears: 'point', earTip: '#9a5cff', earIn: '#d7c4ff', tail: 'fan3', tailL: 2.0, tailW: 0.62, tipC: '#ff9bd6', tipGlow: true, sock: '#8f5cf0', acc: 'core' }, o)),
  chick: (o) => bird(Object.assign({ name: 'Sky Chick', rar: 'Common', c1: '#ffe05c', hc: '#ffe05c', c3: '#ffb02e', belly: '#fff7dc', body: [1.7, 1.4, 1.5], head: [1.5, 1.3, 1.3], legH: 0.45, legC: '#ff9a2e', beak: '#ff9a2e', eyeX: 0.22 }, o)),
  shark: (o) => {
    o = Object.assign({ name: 'Galaxy Shark', rar: 'Epic', fam: 'swim', hover: 1.0, c1: '#5b3bc4', c2: '#ff5ac8', belly: '#d9c8ff' }, o);
    const r = new Rig(o);
    r.box('Body', null, [0, 0.65, -0.3], [0, 0, 0], [1.5, 1.25, 2.1], o.c1, { role: 'body' });
    r.box('BellyS', 'Body', [0, -0.62, 0.1], [0, 0, 0], [1.2, 0.08, 1.9], o.belly, { decal: 1 });
    r.box('Head', 'Body', [0, 0, 1.0], [0, 0, 0.62], [1.55, 1.25, 1.25], o.c1, { role: 'head' });
    faceOn(r, 'Head', 0.1, 1.25, 1.55, 1.25, Object.assign({}, o, { eyeX: 0.3, eyeW: 0.17, hc: o.c1 }));
    r.box('Jaw', 'Head', [0, -0.42, 0.05], [0, -0.1, 0.55], [1.32, 0.26, 1.08], o.belly, { role: 'jaw' });
    for (const [s] of SIDES) r.box('ToothS' + s, 'Jaw', [s * 0.3, 0.06, 1.0], [0, 0.07, 0], [0.13, 0.15, 0.08], '#ffffff');
    r.box('Dorsal', 'Body', [0, 0.62, -0.1], [0, 0.36, 0], [0.18, 0.8, 0.78], o.c2, { rest: [-24, 0, 0] });
    for (const [s, k] of SIDES) r.box('Fin' + k, 'Body', [s * 0.74, -0.3, 0.45], [s * 0.48, 0, -0.12], [0.95, 0.12, 0.62], o.c2, { role: 'fin' + k, rest: [0, 0, -s * 14] });
    r.box('Tail', 'Body', [0, 0.05, -1.05], [0, 0, -0.6], [0.95, 0.8, 1.2], o.c1, { role: 'tail' });
    r.box('Caudal', 'Tail', [0, 0, -1.2], [0, 0.12, -0.12], [0.16, 1.55, 0.55], o.c2, { rest: [-18, 0, 0] });
    for (let i = 0; i < 6; i++) r.box('StarS' + i, i < 3 ? 'Body' : 'Head', [((i * 37) % 9 - 4) * 0.12, 0.62, ((i * 53) % 7 - 3) * 0.2], [0, 0, 0], [0.12, 0.04, 0.12], '#ffffff', { glow: true, decal: 1 });
    r.stride = 2;
    return r;
  },
  eel: (o) => {
    o = Object.assign({ name: 'Tesla Eel', rar: 'Secret', fam: 'serpent', hover: 1.1, c1: '#ffe446', c2: '#2c3478', belly: '#fff3a8' }, o);
    const r = new Rig(o);
    r.box('Body', null, [0, 0.5, 0], [0, 0, 0], [0.9, 0.85, 1.15], o.c1, { role: 'body' });
    r.box('Head', 'Body', [0, 0.04, 0.56], [0, 0.08, 0.5], [1.15, 1.0, 1.0], o.c1, { role: 'head' });
    faceOn(r, 'Head', 0.16, 1.0, 1.15, 1.0, Object.assign({}, o, { eyeX: 0.26, hc: o.c1 }));
    let parent = 'Body', len = 1.15, w = 0.85;
    for (const id of ['Tail', 'Tail2', 'Tail3']) {
      const L = len * 0.92, ww = w * 0.9;
      r.box(id, parent, [0, 0, -len / 2 + (parent === 'Body' ? 0 : -len / 2)], [0, 0, -L / 2], [ww, ww * 0.95, L], o.c1, { role: id === 'Tail' ? 'tail' : id.toLowerCase() });
      r.box(id + 'Stripe', id, [0, ww * 0.48, -L / 2], [0, 0, 0], [ww * 0.7, 0.06, L * 0.3], o.c2, { decal: 1 });
      parent = id; len = L; w = ww;
    }
    r.box('EelFin', 'Tail3', [0, 0, -len], [0, 0, -0.2], [0.12, 0.9, 0.5], '#5ae6ff', { glow: true });
    for (const [s, k] of SIDES) r.box('Fin' + k, 'Body', [s * 0.45, -0.1, 0.2], [s * 0.25, 0, 0], [0.5, 0.08, 0.36], '#5ae6ff', { role: 'fin' + k, glow: true });
    r.box('Stripe0', 'Body', [0, 0.44, 0], [0, 0, 0], [0.62, 0.06, 0.4], o.c2, { decal: 1 });
    r.stride = 2;
    return r;
  },
  spider: (o) => {
    o = Object.assign({ name: 'Loom Spider', rar: 'Sacred', fam: 'bug', c1: '#35335e', c2: '#f6f1cf' }, o);
    const r = new Rig(o);
    r.box('Body', null, [0, 1.45, -0.55], [0, 0, 0], [2.0, 1.5, 1.9], o.c1, { role: 'body' });
    r.box('Mark', 'Body', [0, 0.76, -0.1], [0, 0, 0], [1.0, 0.06, 1.1], o.c2, { decal: 1 });
    r.box('Head', 'Body', [0, -0.18, 0.92], [0, 0, 0.52], [1.4, 1.05, 1.05], '#45427a', { role: 'head' });
    faceOn(r, 'Head', 0.12, 1.05, 1.4, 1.05, Object.assign({}, o, { hc: '#45427a', eyeX: 0.2, eyeW: 0.17 }));
    for (const [s] of SIDES) r.box('EyeSmall' + s, 'Head', [s * 0.18, 0.43, 1.04], [0, 0, 0.02], [0.12, 0.12, 0.04], INK, { decal: 1 });
    const legs = [['FL', 0.62, 0.62, -38], ['FR', -0.62, 0.62, 38], ['HL', 0.62, -0.25, 24], ['HR', -0.62, -0.25, -24]];
    for (const [id, x, z, yaw] of legs) {
      const s = Math.sign(x);
      r.box('Leg' + id, 'Body', [x, -0.25, z], [s * 0.8, 0.0, 0], [1.6, 0.2, 0.2], '#2a2850', { role: 'sleg', leg: id, rest: [0, yaw, s * 28] });
      r.box('Foot' + id, 'Leg' + id, [s * 1.6, 0, 0], [0, -0.62, 0], [0.18, 1.3, 0.18], '#2a2850', { rest: [0, 0, -s * 28] });
      r.legs.push(id);
    }
    for (const [x, z, yaw] of [[0.62, 0.3, -8], [-0.62, 0.3, 8], [0.62, 0.05, 8], [-0.62, 0.05, -8]]) {
      const s = Math.sign(x);
      r.box('Mid' + x + z, 'Body', [x, -0.3, z], [s * 0.7, 0, 0], [1.4, 0.18, 0.18], '#2a2850', { rest: [0, yaw, s * 26] });
    }
    accOn(r, Object.assign({ acc: 'halo', accH: 0.7 }, o), 'Head', [0, 0, 0.52], 1.05);
    r.stride = 1.2;
    return r;
  },
  slime: (o) => {
    o = Object.assign({ name: 'Cloud Slime', rar: 'Common', fam: 'round', c1: '#f6a6d8', c2: '#bfe4ff' }, o);
    const r = new Rig(o);
    r.box('Body', null, [0, 0.86, 0], [0, 0, 0], [2.3, 1.72, 2.0], o.c1, { role: 'body' });
    for (let i = 0; i < 3; i++) r.box('Puff' + i, 'Body', [(i - 1) * 0.62, 0.86, (i % 2) * 0.2 - 0.1], [0, 0.1, 0], [0.8, 0.28, 0.9], '#ffd2ee', { decal: 1 });
    faceOn(r, 'Body', 0.1, 1.0, 2.3, 1.72, Object.assign({}, o, { hc: o.c1, eyeW: 0.17, eyeH: 0.3, eyeX: 0.2, mouth: true }));
    r.box('CrownS', 'Body', [0, 1.0, -0.1], [0, 0.1, 0], [0.5, 0.22, 0.4], '#ffe05c');
    r.box('Orb', 'Body', [0, 0.1, 0], [0, 0, 0], [0.01, 0.01, 0.01], '#000', { role: 'orb', hidden: true });
    for (const [s, k] of SIDES) r.box('Puff' + k, 'Orb', [s * 1.55, 0.3, 0], [0, 0, 0], [0.5, 0.34, 0.46], o.c2);
    r.stride = 1.4;
    return r;
  },
  golem: (o) => {
    o = Object.assign({ name: 'Crater Golem', rar: 'Legendary', fam: 'biped', c1: '#8e93a6', c2: '#5aa6ff' }, o);
    const r = new Rig(o);
    r.box('Body', null, [0, 1.85, 0], [0, 0, 0], [2.0, 1.9, 1.45], o.c1, { role: 'body' });
    r.box('Core', 'Body', [0, 0.1, 0.73], [0, 0, 0.02], [0.62, 0.62, 0.08], '#8fe6ff', { glow: true, decal: 1 });
    r.box('Crack', 'Body', [0.55, 0.55, 0.73], [0, 0, 0.01], [0.5, 0.07, 0.03], '#5b6072', { decal: 1 });
    r.box('Head', 'Body', [0, 0.95, 0.18], [0, 0.5, 0.1], [1.3, 1.05, 1.05], '#a3a8ba', { role: 'head' });
    faceOn(r, 'Head', 0.55, 0.63, 1.3, 1.05, Object.assign({}, o, { hc: '#a3a8ba', eyeC: '#8fe6ff', eyeGlow: true, blush: false }));
    r.box('CrownG', 'Head', [0, 1.05, 0.1], [0, 0.1, 0], [0.7, 0.18, 0.6], '#ffd23f');
    for (const [s, k] of SIDES) {
      r.box('Arm' + k, 'Body', [s * 1.12, 0.62, 0], [s * 0.1, -0.68, 0], [0.62, 1.45, 0.62], o.c1, { role: 'arm' + k });
      r.box('Fist' + k, 'Arm' + k, [s * 0.1, -1.4, 0], [0, 0, 0], [0.76, 0.48, 0.76], '#7a7f92');
      r.box('Leg' + k, 'Body', [s * 0.5, -0.85, 0], [0, -0.5, 0], [0.74, 1.0, 0.74], '#7a7f92', { role: 'leg', leg: k });
      r.legs.push(k);
    }
    r.stride = 1.3;
    return r;
  },
  player: (o) => {
    o = Object.assign({ name: 'Player', fam: 'player', c1: '#3b82e0' }, o);
    const r = new Rig(o);
    r.box('Body', null, [0, 2.95, 0], [0, 0, 0], [1.9, 1.9, 0.95], o.c1, { role: 'body' });
    r.box('Head', 'Body', [0, 0.95, 0], [0, 0.6, 0], [1.15, 1.15, 1.15], '#ffd28a', { role: 'head' });
    for (const [s] of SIDES) r.box('PEye' + s, 'Head', [s * 0.22, 0.7, 0.58], [0, 0, 0.01], [0.14, 0.2, 0.03], INK, { decal: 1 });
    r.box('Smile', 'Head', [0, 0.4, 0.58], [0, 0, 0.01], [0.34, 0.07, 0.03], INK, { decal: 1 });
    for (const [s, k] of SIDES) {
      r.box('Arm' + k, 'Body', [s * 1.42, 0.85, 0], [0, -0.85, 0], [0.92, 1.9, 0.92], '#ffd28a', { role: 'arm' + k });
      r.box('Leg' + k, 'Body', [s * 0.48, -0.95, 0], [0, -0.98, 0], [0.92, 1.95, 0.95], '#2f3b55', { role: 'leg', leg: k });
      r.box('PWing' + k, 'Body', [s * 0.4, 0.5, -0.5], [s * 0.7, 0.2, -0.05], [1.4, 1.0, 0.1], '#8fe8ff', { rest: [0, s * 20, s * 10], glow: true });
      r.legs.push(k);
    }
    r.stride = 2.6;
    return r;
  },
};

// ---------------------------------------------------------------------------------------------- the pet actor
// Springs: [frequency Hz, damping ratio]. The looseness slider divides the damping of the secondary ones.
const SPR = { hy: [3.2, 0.62], hp: [3.2, 0.62], hr: [2.6, 0.5], face: [0.9, 0.92], bp: [2.4, 0.6], br: [2.4, 0.55], sq: [4.6, 0.34],
  earL: [4.2, 0.3], earR: [4.2, 0.3], flick: [3.5, 0.35], ty: [2.4, 0.34], tp: [2.4, 0.42], wing: [3, 0.42], aX: [1.7, 0.26], aZ: [1.7, 0.26], aY: [1.8, 0.3],
  lidL: [9, 1], lidR: [9, 1], sit: [2.2, 0.9], lie: [1.4, 0.95], bow: [3, 0.75], rear: [2.6, 0.62], lev: [1.4, 0.85], jaw: [6, 0.55],
  tails: [2, 0.45], perk: [4.5, 0.34], grow: [3, 0.7], wl: [3, 0.45], wr: [3, 0.45] };
const LOOSE = { earL: 1, earR: 1, flick: 1, ty: 1, tp: 1, wing: 1, wl: 1, wr: 1, aX: 1, aZ: 1, aY: 1, sq: 1, perk: 1, hr: 1, tails: 1 };
const DRIVE = { hy: 0, hp: 0, hr: 0, look: 1, bp: 0, br: 0, sq: 1, perk: 0, back: 0, ty: 0, tp: 0, wag: 0, wagHz: 3, wing: 0, fold: 0, flap: 0, flapHz: 6,
  wl: 0, wr: 0, aX: 0, aZ: 0, aY: 0, aSpin: 25, aFlip: 0, lid: 0, lidL: -1, lidR: -1, sit: 0, lie: 0, bow: 0, rear: 0, lev: 0, jaw: 0, tails: 0,
  y: 0, rx: 0, ry: 0, rz: 0, alpha: 1, sx: 1, grow: 1, breath: 1, breathT: 3.2, blink: 1, micro: 1, tilt: 0, hyAdd: 0, hpAdd: 0, hrAdd: 0, orbit: 30, gait: null, swim: 0, auto: 1 };
const blinkC = (u) => (u < 0.07 ? u / 0.07 : u < 0.11 ? 1 : u < 0.23 ? 1 - (u - 0.11) / 0.12 : 0);

class Pet {
  constructor(kind, o = {}) {
    this.kind = kind; this.o = o;
    this.rig = SPECIES[kind](o); this.fam = this.rig.fam;
    this.x = o.x || 0; this.z = o.z || 0; this.px = this.x; this.pz = this.z;
    this.faceT = (o.yaw || 0) * DEG; this.home = this.faceT; this.prz = 0; this.vrz = 0; this.scale = o.scale || 1; this.rar = o.rar || this.rig.o.rar || 'Common';
    this.R = rng((o.seed || 1) * 7919 + 17);
    this.sp = {};
    for (const k in SPR) this.sp[k] = { x: 0, v: 0, t: 0, f: SPR[k][0], z: SPR[k][1], m: 1 };
    this.sp.face.x = this.faceT; this.sp.sq.x = 1; this.sp.grow.x = 1;
    this.t = 0; this.bph = this.R() * TAU; this.wph = 0; this.fph = 0; this.gph = this.R(); this.speed = 0; this.accA = 0; this.orbA = 0; this.vy = 0; this.ly = 0; this.y = 0; this.br = 0; this.H = 3;
    this.sac = [0, 0]; this.nSac = 1 + this.R() * 2; this.shift = 0; this.nShift = 2 + this.R() * 3;
    this.blinks = []; let bt = 0.5 + this.R() * 1.5;
    for (let i = 0; i < 90; i++) { this.blinks.push(bt); if (this.R() < 0.2) this.blinks.push(bt + 0.32); bt += 2.1 + this.R() * 3.3; }
    this.forced = []; this.M = {}; this.B = {}; this.trails = {}; this.treq = {}; this.hist = []; this.echo = 0; this.plants = []; this.lid = [0, 0];
    this.begin();
    this.pose();
    let top = 0; for (const p of this.rig.parts) if (!p.hidden && !/^Lid/.test(p.id)) { const m = this.B[p.id]; if (!m) continue; for (const sy of [-1, 1]) top = Math.max(top, mPt(m, 0, sy * p.s[1] / 2, 0)[1]); }
    this.H = top || 3;
  }
  begin() { this.d = Object.assign({}, DRIVE, { leg: {} }); this.treq = {}; }
  // ---- what the script asks for this step
  look(yaw, pitch = 0, mode = 1) { this.d.hy = yaw; this.d.hp = pitch; this.d.look = mode; return this; }
  // head yaw / pitch (degrees, against its body) that point the face at a world point
  aim(pt) {
    const hx = this.x + Math.sin(this.sp.face.x) * 0.8, hz = this.z + Math.cos(this.sp.face.x) * 0.8, hy = this.H * 0.72 + this.y;
    const yaw = wrapA(Math.atan2(pt[0] - hx, pt[2] - hz) - this.sp.face.x) / DEG;
    const pitch = Math.atan2(pt[1] - hy, Math.hypot(pt[0] - hx, pt[2] - hz)) / DEG;
    return [clamp(yaw, -80, 80), clamp(pitch, -40, 45)];
  }
  lookAt(pt, mode = 1) { const a = this.aim(pt); return this.look(a[0], a[1], mode); }
  faceTo(x, z) { this.faceT = Math.atan2(x - this.x, z - this.z); }
  face(deg) { this.faceT = deg * DEG; }
  moveTo(x, z, face = true) { if (face && Math.hypot(x - this.x, z - this.z) > 1e-4) this.faceT = Math.atan2(x - this.x, z - this.z); this.x = x; this.z = z; }
  blink() { this.forced.push(this.t); }
  trail(key, part, pt, col, life = 0.45, w = 3) { this.treq[key] = { part, pt, col: C(col), life, w }; }
  // ---- integrate one step
  update(S, dt) {
    const d = this.d, sp = this.sp, amp = num('amp', 1), loose = Math.max(0.3, num('loose', 1));
    this.t += dt;
    this.bph += dt * TAU / d.breathT;
    const br = Math.sin(this.bph) * d.breath; this.br = br;
    if (this.t > this.nSac) { this.sac = [(this.R() - 0.5) * 16, (this.R() - 0.5) * 7]; this.nSac = this.t + 1.3 + this.R() * 2.6; }
    if (this.t > this.nShift) { this.shift = (this.R() < 0.5 ? -1 : 1) * (1.2 + this.R() * 1.6); this.nShift = this.t + 3 + this.R() * 3.5; }
    const mic = d.micro;
    sp.hy.t = (d.hy + d.hyAdd + this.sac[0] * mic * 0.45) * DEG * amp;
    sp.hp.t = (d.hp + d.hpAdd + this.sac[1] * mic * 0.45 + br * 1.8 * mic) * DEG * amp;
    sp.hr.t = (d.hr + d.tilt + d.hrAdd) * DEG * amp;
    sp.hy.m = sp.hp.m = d.look;
    sp.bp.t = d.bp * DEG * amp; sp.br.t = (d.br + this.shift * mic) * DEG * amp;
    sp.sq.t = 1 + (d.sq - 1) * amp;
    sp.perk.t = d.perk - d.back;
    this.vrz = (d.rz - this.prz) * DEG / dt; this.prz = d.rz;
    sp.flick.t = clamp(-sp.hy.v * 0.07 - this.vrz * 0.05, -0.8, 0.8);
    sp.earL.t = sp.earR.t = sp.perk.x * 0.28 + Math.min(0, sp.perk.x) * 0.7 + br * 0.04 * mic - clamp(this.vy * 0.035, -0.5, 0.5);
    sp.ty.t = (d.ty + d.wag * Math.sin(this.wph)) * DEG * amp - wrapA(sp.face.v * 0.12);
    sp.ty.m = Math.max(1, d.wag ? d.wagHz * 0.75 : 1);
    sp.tp.t = d.tp * DEG * amp - this.vy * 0.05;
    sp.wing.t = d.wing * DEG * amp; sp.wl.t = d.wl * DEG * amp; sp.wr.t = d.wr * DEG * amp;
    // the accessory keeps 60 % level against the head and lags its turns
    sp.aX.t = sp.hp.x * 0.6 + sp.hp.v * 0.08 + d.aX * DEG; sp.aZ.t = -sp.hr.x * 0.6 - sp.hr.v * 0.08 + d.aZ * DEG; sp.aY.t = d.aY - this.vy * 0.07;
    sp.lidL.t = d.lidL >= 0 ? d.lidL : d.lid; sp.lidR.t = d.lidR >= 0 ? d.lidR : d.lid;
    sp.sit.t = d.sit; sp.lie.t = d.lie; sp.bow.t = d.bow; sp.rear.t = d.rear; sp.lev.t = d.lev; sp.jaw.t = d.jaw * DEG; sp.tails.t = d.tails; sp.grow.t = d.grow;
    sp.face.t = sp.face.x + wrapA(this.faceT - sp.face.x);
    const N = 4, h = dt / N;
    for (const k in sp) {
      const s = sp[k], w = TAU * s.f * s.m, z = LOOSE[k] ? s.z / loose : s.z;
      for (let i = 0; i < N; i++) { s.v += (w * w * (s.t - s.x) - 2 * z * w * s.v) * h; s.x += s.v * h; }
    }
    // blinks: the life clock plus any the script forces
    let bl = 0;
    if (d.blink) for (const b of this.blinks) { if (b > this.t) break; const u = this.t - b; if (u < 0.3) bl = Math.max(bl, blinkC(u)); }
    for (const b of this.forced) { const u = this.t - b; if (u >= 0 && u < 0.3) bl = Math.max(bl, blinkC(u)); }
    this.lid = [clamp(Math.max(sp.lidL.x, bl)), clamp(Math.max(sp.lidR.x, bl))];
    this.wph += dt * d.wagHz * TAU; this.fph += dt * d.flapHz * TAU;
    this.accA += dt * d.aSpin * DEG; this.orbA += dt * d.orbit * DEG;
    // gait: the phase moves with the ground covered, so feet keep pace with the body
    const dx = this.x - this.px, dz = this.z - this.pz, dist = Math.hypot(dx, dz);
    this.px = this.x; this.pz = this.z;
    this.speed += (dist / dt - this.speed) * (1 - Math.exp(-dt * 10));
    const before = this.gph; this.gph += dist / this.rig.stride;
    if (Math.floor(before * 2) !== Math.floor(this.gph * 2) && this.rig.legs.length) this.plants.push(this.footAt(Math.floor(this.gph * 2) % 2));
    const y = d.y + sp.lev.x * this.H; this.vy = (y - this.ly) / dt; this.ly = y; this.y = y;
    // trails and echoes need this step's pose
    const tk = Object.keys(this.treq);
    this.pose(); // every step: scenes read world positions (beams, aims, foot plants) between draws, e.g. when seeking
    for (const k of tk) {
      const q = this.treq[k], m = this.B[q.part];
      if (!m) continue;
      const tr = this.trails[k] || (this.trails[k] = { pts: [], col: q.col, life: q.life, w: q.w });
      tr.pts.push({ p: mPt(m, q.pt[0], q.pt[1], q.pt[2]), t: this.t }); tr.col = q.col; tr.life = q.life;
    }
    for (const k in this.trails) { const tr = this.trails[k]; while (tr.pts.length && this.t - tr.pts[0].t > tr.life) tr.pts.shift(); }
    if (this.echo) { this.hist.unshift(this.rig.parts.map((p) => this.B[p.id])); if (this.hist.length > 24) this.hist.pop(); } else this.hist.length = 0;
  }
  footAt(pair) { // a foot's ground spot (for prints): pair 0 = left legs, 1 = right legs
    const s = pair ? -1 : 1, f = this.sp.face.x, lx = s * 0.55, lz = 0.6 * (pair ? -1 : 1);
    return [this.x + Math.cos(f) * lx + Math.sin(f) * lz, 0.02, this.z - Math.sin(f) * lx + Math.cos(f) * lz];
  }
  // ---- this frame's pose: a world matrix per part
  pose() {
    const r = this.rig, sp = this.sp, d = this.d, amp = num('amp', 1);
    const sq = sp.sq.x, s = this.scale * sp.grow.x, sx = 1 / Math.sqrt(Math.max(0.2, sq));
    const hov = r.hover ? r.hover + Math.sin(this.t * 1.7 + this.bph) * 0.07 * this.H * (d.micro || 0.3) : 0;
    const sit = sp.sit.x, lie = sp.lie.x, bow = sp.bow.x, rear = sp.rear.x;
    const moving = clamp(this.speed / (r.stride * 1.6)), g = this.gph * TAU;
    let W0 = mT(this.x, this.y + hov, this.z);
    W0 = mMul(W0, mRy(sp.face.x + d.ry * DEG));
    W0 = mMul(W0, mS(s * sx * d.sx, s * sq, s * sx));
    const fam = this.fam, M = this.M;
    const legSwing = {};
    // body: breath, poses, the gait's bob and roll, the script's turns
    let bodyY = this.br * 0.022 * (this.H || 3) * d.breath, bodyP = sp.bp.x, bodyR = sp.br.x;
    if (fam === 'four' || fam === 'flyer') {
      bodyY += -sit * r.LH * 0.3 - lie * r.LH * 0.8 - bow * r.LH * 0.12 + moving * 0.05 * Math.abs(Math.sin(g * 2));
      bodyP += (-26 * sit + 16 * bow - 40 * rear) * DEG + moving * 2 * DEG * Math.sin(g * 2);
    } else if (fam === 'bird') {
      bodyY += -lie * 0.38 - sit * 0.3; bodyR += moving * 7 * DEG * Math.sin(g);
    } else if (fam === 'biped' || fam === 'player') {
      bodyY += -sit * 0.7 + moving * 0.06 * Math.abs(Math.sin(g)); bodyR += moving * (fam === 'biped' ? 5 : 1.5) * DEG * Math.sin(g);
    } else if (fam === 'bug') {
      bodyY += -lie * 0.6 + moving * 0.03 * Math.sin(g * 4);
    } else if (fam === 'swim' || fam === 'serpent') {
      bodyR += -sp.face.v * 0.25 + (d.swim * 6 * DEG) * Math.sin(this.t * 3);
      bodyY += -lie * 0.6;
    }
    for (const p of r.parts) {
      const par = p.parent ? M[p.parent] : W0;
      let L = mT(p.h[0], p.h[1], p.h[2]);
      if (p.rest) L = mMul(L, mRot(p.rest[0] * DEG, p.rest[1] * DEG, p.rest[2] * DEG));
      const role = p.role;
      if (role === 'body') {
        const pz = -p.s[2] * 0.38 * clamp(sit + rear + bow);
        L = mMul(L, mT(0, bodyY, pz));
        L = mMul(L, mRot(bodyP + d.rx * DEG, (fam === 'swim' || fam === 'serpent' ? -sp.ty.x * 0.25 : 0), bodyR + d.rz * DEG));
        L = mMul(L, mT(0, 0, -pz));
      } else if (role === 'head') {
        const lieH = (fam === 'four' || fam === 'flyer') ? lie * 12 * DEG : 0;
        L = mMul(L, mRot(-sp.hp.x + lieH - bodyP * 0.6, sp.hy.x, sp.hr.x));
      } else if (role === 'lidL' || role === 'lidR') {
        const v = this.lid[role === 'lidL' ? 0 : 1];
        if (v < 0.03) { M[p.id] = null; this.B[p.id] = null; continue; }
        L = mMul(L, mS(1, v, 1));
      } else if (role === 'earL' || role === 'earR') {
        const k = role === 'earL' ? 1 : -1, v = role === 'earL' ? sp.earL.x : sp.earR.x;
        if (p.flop) L = mMul(L, mRot(-v * 0.25, 0, k * (v * 0.9 + Math.abs(sp.hr.v) * 0.05) + sp.flick.x * 0.7));
        else L = mMul(L, mRot(v, 0, -k * sp.flick.x * 0.5));
      } else if (role === 'tail' || role === 'tail2' || role === 'tail3' || role === 'tailL' || role === 'tailR') {
        if (fam === 'serpent') {
          const i = role === 'tail' ? 1 : role === 'tail2' ? 2 : 3;
          const w = Math.sin(this.t * (2 + d.swim * 2) - i * 0.9) * (0.25 + 0.35 * moving + 0.2 * d.swim) * amp;
          L = mMul(L, mRot(0, w + (i === 1 ? sp.ty.x * 0.5 : sp.ty.x * 0.25), 0));
        } else {
          const fan = role === 'tailL' ? 1 : role === 'tailR' ? -1 : 0;
          const lag = role === 'tailL' ? 0.6 : role === 'tailR' ? -0.6 : 0;
          const wave = fan ? Math.sin(this.t * 1.6 + lag) * 0.12 * amp : 0;
          const swish = fam === 'swim' ? Math.sin(this.t * (2 + this.speed)) * (0.15 + d.swim * 0.25) : 0;
          L = mMul(L, mRot(sp.tp.x - sit * 0.4 * (fam === 'four' ? 1 : 0), sp.ty.x + fan * sp.tails.x * 0.6 + wave + swish, 0));
        }
      } else if (role === 'wingL' || role === 'wingR') {
        const k = role === 'wingL' ? 1 : -1, f = d.fold;
        const flap = d.flap * Math.sin(this.fph) * DEG * amp;
        // fold: sweep the wing back along the body (yaw about the body's vertical) and lower it onto the back
        if (f > 0 && p.rest) L = mMul(mT(p.h[0], p.h[1], p.h[2]), mRot(p.rest[0] * DEG, (p.rest[1] + k * 68 * f) * DEG, (p.rest[2] - k * 36 * f) * DEG));
        L = mMul(L, mRot(0, 0, k * (sp.wing.x + (k > 0 ? sp.wl.x : sp.wr.x) + flap)));
      } else if (role === 'finL' || role === 'finR') {
        const k = role === 'finL' ? 1 : -1;
        L = mMul(L, mRot(0, 0, k * (Math.sin(this.t * 2.6 + k) * 0.18 + sp.wing.x + d.flap * Math.sin(this.fph) * DEG)));
      } else if (role === 'jaw') {
        L = mMul(L, mRot(sp.jaw.x, 0, 0));
      } else if (role === 'armL' || role === 'armR') {
        const k = role === 'armL' ? 1 : -1, sw = (d.leg['Arm' + (k > 0 ? 'L' : 'R')] || 0);
        const walk = (fam === 'player' ? 30 : 16) * moving * Math.sin(g + (k > 0 ? PI : 0));
        L = mMul(L, mRot(-(walk + sw) * DEG, 0, k * (d.leg['ArmOut' + (k > 0 ? 'L' : 'R')] || 4) * DEG));
      } else if (role === 'leg' || role === 'shin') {
        const id = p.leg, front = id[0] === 'F', left = id.indexOf('L') >= 0;
        let swing = 0, bend = 0;
        if (fam === 'four' || fam === 'flyer') {
          const off = { FL: 0, HR: 0, FR: 0.5, HL: 0.5 }[id] * TAU;
          const A = 28 * moving * amp;
          swing = A * Math.sin(g + off); bend = Math.max(0, Math.cos(g + off)) * 38 * moving;
          if (front) { swing += -26 * sit + 75 * lie + 42 * bow + 40 * rear; bend += -20 * bow; }
          else { swing += 62 * sit + 70 * lie - 16 * bow - 40 * rear; bend += -112 * sit - 120 * lie; }
          if (rear > 0.05 && front) swing += Math.sin(this.t * 18) * 30 * rear;
          swing += (d.leg[id] || 0); bend += (d.leg['k' + id] || 0);
        } else if (fam === 'bird') {
          swing = 30 * moving * Math.sin(g + (left ? 0 : PI)) + (d.leg[id] || 0) - lie * 80;
        } else if (fam === 'biped' || fam === 'player') {
          swing = (fam === 'player' ? 34 : 22) * moving * Math.sin(g + (left ? 0 : PI)) + 70 * sit + (d.leg[id] || 0);
        }
        L = mMul(L, mRot(role === 'leg' ? -swing * DEG : bend * DEG, 0, 0));
      } else if (role === 'sleg') {
        const off = ({ FL: 0, HR: 0, FR: 0.5, HL: 0.5 })[p.leg] * TAU, k = Math.sign(p.h[0]);
        const swing = 20 * moving * Math.sin(g * 1.5 + off) + (d.leg[p.leg] || 0), lift = Math.max(0, Math.cos(g * 1.5 + off)) * 18 * moving + (d.leg['k' + p.leg] || 0) - lie * 18;
        L = mMul(L, mRot(0, swing * DEG, k * lift * DEG));
      } else if (role === 'acc') {
        L = mMul(L, mT(0, sp.aY.x, 0));
        L = mMul(L, mRot(sp.aX.x + d.aFlip * DEG, this.accA, sp.aZ.x));
      } else if (role === 'orb') {
        L = mMul(L, mRot(0, this.orbA, 0));
      }
      // children hang off the joint frame; the box sits at its offset from the joint
      const J = par ? mMul(par, L) : null;
      M[p.id] = J; this.B[p.id] = J ? mMul(J, mT(p.o[0], p.o[1], p.o[2])) : null;
    }
    return M;
  }
  // a part's centre on screen (for callouts and effects)
  at(c, id, local) { const m = this.B[id]; if (!m) return null; const q = local || [0, 0, 0]; return proj(c, mPt(m, q[0], q[1], q[2])); }
  world(id, local) { const m = this.B[id]; if (!m) return null; const q = local || [0, 0, 0]; return mPt(m, q[0], q[1], q[2]); }
}

// a still, boxy prop (fence, nest, plinths): parts with world hinges
class Props {
  constructor() { this.rig = { parts: [] }; this.M = {}; this.B = this.M; this.d = { alpha: 1 }; this.fam = 'prop'; this.static = true; }
  box(id, at, s, col, x) { const p = Object.assign({ id, h: at, o: [0, 0, 0], s, c: C(col), bias: 0 }, x || {}); this.rig.parts.push(p); this.M[id] = mMul(mT(at[0], at[1], at[2]), p.rot ? mRot(p.rot[0] * DEG, p.rot[1] * DEG, p.rot[2] * DEG) : mT(0, 0, 0)); return p; }
  pose() { return this.M; }
}

// ---------------------------------------------------------------------------------------------- renderer
const LIGHT = (() => { const l = [0.42, 0.82, 0.55], n = Math.hypot(...l); return l.map((v) => v / n); })();
const FACES = [[1, 3, 7, 5, 0, 1], [0, 4, 6, 2, 0, -1], [2, 6, 7, 3, 1, 1], [0, 1, 5, 4, 1, -1], [4, 5, 7, 6, 2, 1], [0, 2, 3, 1, 2, -1]];
function collect(out, a, c, o) {
  a.pose(); const M = a.B, alpha = (a.d && a.d.alpha !== undefined ? a.d.alpha : 1) * (o.alpha === undefined ? 1 : o.alpha);
  if (alpha <= 0.01) return;
  const mats = o.mats || null, parts = a.rig.parts, keys = {};
  for (let pi = 0; pi < parts.length; pi++) {
    const p = parts[pi];
    if (p.hidden) continue;
    const m = mats ? mats[pi] : M[p.id];
    if (!m) continue;
    const hx = p.s[0] / 2, hy = p.s[1] / 2, hz = p.s[2] / 2;
    let key;
    if (p.decal && keys[p.parent] !== undefined) key = keys[p.parent] - 0.0004 * p.decal;
    else key = proj(c, mPt(m, 0, 0, 0))[2] + (p.bias || 0) + (o.zoff || 0);
    keys[p.id] = key;
    const cw = [], cs = [];
    for (let i = 0; i < 8; i++) { const w = mPt(m, i & 1 ? hx : -hx, i & 2 ? hy : -hy, i & 4 ? hz : -hz); cw.push(w); cs.push(proj(c, w)); }
    if (cs.some((q) => q[2] < 0.2)) continue;
    for (const f of FACES) {
      const ax = f[4], sg = f[5];
      let nx = m[ax] * sg, ny = m[4 + ax] * sg, nz = m[8 + ax] * sg;
      const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
      const fc = [(cw[f[0]][0] + cw[f[2]][0]) / 2, (cw[f[0]][1] + cw[f[2]][1]) / 2, (cw[f[0]][2] + cw[f[2]][2]) / 2];
      if (nx * (c.pos[0] - fc[0]) + ny * (c.pos[1] - fc[1]) + nz * (c.pos[2] - fc[2]) <= 0) continue;
      let k;
      if (p.glow) k = 1.12 + (o.glowBoost || 0);
      else { const dl = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]; k = 0.6 + 0.44 * Math.max(0, dl) + (ny > 0.7 ? 0.06 : 0) - (ny < -0.7 ? 0.1 : 0); }
      let col = mulC(p.c, k);
      if (o.tint) col = mixC(col, o.tint, o.tintK || 0.6);
      out.push({ q: [cs[f[0]], cs[f[1]], cs[f[2]], cs[f[3]]], z: key, col, a: alpha * (p.alpha || 1), glow: p.glow, ink: o.ink, actor: a });
    }
  }
}
function paint(g, faces, o = {}) {
  faces.sort((a, b) => b.z - a.z);
  const path = (f) => { g.beginPath(); g.moveTo(f.q[0][0], f.q[0][1]); for (let i = 1; i < 4; i++) g.lineTo(f.q[i][0], f.q[i][1]); g.closePath(); };
  if (o.ink) { // TSR pop-out outline: every face fattened in ink first
    g.lineJoin = 'round';
    if (o.rim) { g.strokeStyle = css(o.rim, o.rimA || 0.9); g.lineWidth = o.ink * 2 + (o.rimW || 5); for (const f of faces) { path(f); g.stroke(); } }
    g.strokeStyle = g.fillStyle = css(C(INK), 0.95); g.lineWidth = o.ink * 2;
    for (const f of faces) { if (f.a < 0.5) continue; path(f); g.fill(); g.stroke(); }
  }
  g.lineJoin = 'round'; g.lineWidth = o.seam || 0.7;
  for (const f of faces) {
    path(f);
    g.fillStyle = css(f.col, f.a); g.fill();
    g.strokeStyle = css(mulC(f.col, 0.78), f.a * 0.9); g.stroke();
  }
}
function render(g, c, actors, o = {}) {
  const faces = [];
  for (const a of actors) if (a) collect(faces, a, c, o);
  paint(g, faces, o);
  return faces;
}
// a ghost copy of a pet from its history (Eternal echoes): mats = poses some steps ago
function renderEcho(g, c, a, back, alpha, tint) {
  const mats = a.hist[back];
  if (!mats) return;
  const faces = []; collect(faces, a, c, { mats, alpha, tint, tintK: 0.65 });
  g.save(); g.globalCompositeOperation = 'lighter'; paint(g, faces, {}); g.restore();
}
// contact shadow on the ground (world y = 0) under an actor
function shadow(g, c, a, k = 1) {
  const r = 0.5 * Math.max(1.4, (a.rig.parts[0].s[0] + a.rig.parts[0].s[2]) / 2) * a.scale * (a.sp ? a.sp.grow.x : 1);
  const lift = Math.max(0, a.y + (a.rig.hover || 0));
  const f = 1 / (1 + lift * 0.35), pts = [];
  for (let i = 0; i < 16; i++) { const t = i / 16 * TAU; pts.push(proj(c, [a.x + Math.cos(t) * r * 1.1, 0.02, a.z + Math.sin(t) * r * 1.25])); }
  g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath();
  g.fillStyle = 'rgba(20,30,40,' + (0.28 * f * k * (a.d ? a.d.alpha : 1)).toFixed(3) + ')'; g.fill();
}
// a flat ring or disc on the ground
function groundRing(g, c, x, z, r, col, a, w, fill) {
  g.beginPath();
  for (let i = 0; i <= 24; i++) { const t = i / 24 * TAU, p = proj(c, [x + Math.cos(t) * r, 0.04, z + Math.sin(t) * r]); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); }
  if (fill) { g.fillStyle = css(col, a); g.fill(); } else { g.strokeStyle = css(col, a); g.lineWidth = w || 2; g.stroke(); }
}
function glowDot(g, x, y, r, col, a) {
  if (r <= 0.5 || a <= 0.01) return;
  const gr = g.createRadialGradient(x, y, 0, x, y, r);
  gr.addColorStop(0, css(col, a)); gr.addColorStop(0.4, css(col, a * 0.45)); gr.addColorStop(1, css(col, 0));
  g.fillStyle = gr; g.beginPath(); g.arc(x, y, r, 0, TAU); g.fill();
}
// world glow round glowing parts (in the world only: ViewportFrames have no bloom)
function partGlows(g, c, a, k = 1) {
  if (!a.B) return;
  g.save(); g.globalCompositeOperation = 'lighter';
  for (const p of a.rig.parts) {
    if (!p.glow || p.hidden || !a.B[p.id]) continue;
    const q = proj(c, mPt(a.B[p.id], 0, 0, 0)), r = c.f * Math.max(p.s[0], p.s[1]) / Math.max(1, q[2]) * 1.6;
    glowDot(g, q[0], q[1], r, p.c, 0.22 * k * (a.d ? a.d.alpha : 1));
  }
  g.restore();
}
function drawTrails(g, c, a, k = 1) {
  g.save(); g.globalCompositeOperation = 'lighter'; g.lineCap = 'round';
  for (const key in a.trails) {
    const tr = a.trails[key], pts = tr.pts;
    for (let i = 1; i < pts.length; i++) {
      const u = 1 - (a.t - pts[i].t) / tr.life, p0 = proj(c, pts[i - 1].p), p1 = proj(c, pts[i].p);
      g.strokeStyle = css(tr.col, 0.75 * u * k); g.lineWidth = tr.w * (0.3 + u) * c.f / Math.max(4, p1[2]) / 30;
      g.beginPath(); g.moveTo(p0[0], p0[1]); g.lineTo(p1[0], p1[1]); g.stroke();
    }
  }
  g.restore();
}

// ---------------------------------------------------------------------------------------------- 2D effects
const star4 = (g, x, y, r, rot) => {
  g.save(); g.translate(x, y); g.rotate(rot || 0); g.beginPath();
  for (let i = 0; i < 8; i++) { const rr = i % 2 ? r * 0.3 : r, a = i * PI / 4; g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
  g.closePath(); g.fill(); g.restore();
};
// particles: sp 'w' = world (projected with the stage camera), 'ui' = screen. kinds: spark mote dust feather z ring
// print bolt shard ripple
class FX {
  constructor() { this.p = []; this.R = rng(99); }
  add(o) { this.p.push(Object.assign({ sp: 'ui', x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, ax: 0, ay: 0, az: 0, age: 0, life: 1, size: 4, grow: 0, col: [255, 255, 255], a: 1, rot: 0, vr: 0, drag: 0, layer: 'front' }, o)); }
  burst(n, o, spread = 1) {
    for (let i = 0; i < n; i++) {
      const R = this.R, a = R() * TAU, s = (0.4 + R() * 0.6) * spread;
      const e = Object.assign({}, o, { vx: (o.vx || 0) + Math.cos(a) * s * (o.sp === 'w' ? 2.2 : 70), vy: (o.vy || 0) + (o.sp === 'w' ? (R() * 2.2 + 0.6) * spread : Math.sin(a) * s * 70), vz: (o.vz || 0) + (o.sp === 'w' ? Math.sin(a) * s * 2.2 : 0), rot: R() * TAU, vr: (R() - 0.5) * 6, life: (o.life || 0.8) * (0.7 + R() * 0.6) });
      this.add(e);
    }
  }
  step(dt) {
    for (const p of this.p) {
      p.age += dt; p.vx += p.ax * dt; p.vy += p.ay * dt; p.vz += p.az * dt;
      const k = Math.exp(-p.drag * dt); p.vx *= k; p.vy *= k; p.vz *= k;
      p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.rot += p.vr * dt;
      if (p.sp === 'w' && p.k !== 'ring' && p.k !== 'print' && p.y < 0.05) { p.y = 0.05; p.vy *= -0.3; }
    }
    this.p = this.p.filter((p) => p.age < p.life);
  }
  draw(g, c, layer = 'front', sp = null, k = 1) {
    for (const p of this.p) {
      if (p.layer !== layer || (sp && p.sp !== sp)) continue;
      const u = p.age / p.life, fade = (1 - u) * Math.min(1, p.age / 0.06), a = p.a * fade * k;
      if (a <= 0.01) continue;
      let x = p.x, y = p.y, size = p.size * (1 + p.grow * u), d = 1;
      if (p.sp === 'w') { if (!c) continue; const q = proj(c, [p.x, p.y, p.z]); if (q[2] < 0.3) continue; x = q[0]; y = q[1]; d = c.f / q[2] / 30; size *= d; }
      g.save();
      if (p.k === 'spark') { g.globalCompositeOperation = 'lighter'; glowDot(g, x, y, size * 2.2, p.col, a * 0.5); g.fillStyle = css(mixC(p.col, [255, 255, 255], 0.6), a); star4(g, x, y, size, p.rot); }
      else if (p.k === 'mote') { g.globalCompositeOperation = 'lighter'; glowDot(g, x, y, size * 2, p.col, a * 0.8); }
      else if (p.k === 'dust') { g.fillStyle = css(p.col, a * 0.55); g.beginPath(); g.arc(x, y, size, 0, TAU); g.fill(); }
      else if (p.k === 'feather') { g.translate(x, y); g.rotate(p.rot); g.fillStyle = css(p.col, a); g.beginPath(); g.ellipse(0, 0, size, size * 0.34, 0, 0, TAU); g.fill(); g.strokeStyle = css([255, 255, 255], a * 0.7); g.lineWidth = 0.8; g.beginPath(); g.moveTo(-size, 0); g.lineTo(size, 0); g.stroke(); }
      else if (p.k === 'z') { g.font = '900 ' + Math.max(6, size * 2.4).toFixed(1) + 'px ' + FONT; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 3; g.strokeStyle = css([30, 40, 80], a); g.strokeText('z', x, y); g.fillStyle = css(p.col, a); g.fillText('z', x, y); }
      else if (p.k === 'shard') { g.translate(x, y); g.rotate(p.rot); g.fillStyle = css(p.col, a); g.fillRect(-size / 2, -size / 2, size, size); }
      else if (p.k === 'bolt') { g.globalCompositeOperation = 'lighter'; g.strokeStyle = css(p.col, a); g.lineWidth = 1.6; g.beginPath(); let bx = x, by = y; g.moveTo(bx, by); for (let i = 0; i < 4; i++) { bx += Math.cos(p.rot + (i % 2 ? 0.8 : -0.8)) * size; by += Math.sin(p.rot + (i % 2 ? 0.8 : -0.8)) * size; g.lineTo(bx, by); } g.stroke(); }
      else if (p.k === 'ripple') { g.globalCompositeOperation = 'lighter'; g.strokeStyle = css(p.col, a); g.lineWidth = 2.2 * (1 - u) + 0.6; g.beginPath(); g.ellipse(x, y, size, size * (p.flat || 1), 0, 0, TAU); g.stroke(); }
      else if ((p.k === 'ring' || p.k === 'print') && p.sp === 'w') { g.globalCompositeOperation = p.k === 'ring' ? 'lighter' : 'source-over'; groundRing(g, c, p.x, p.z, p.size * (1 + p.grow * u), p.col, a, p.k === 'ring' ? 2.6 * (1 - u) + 0.8 : 0, p.k === 'print'); }
      else if (p.k === 'ring') { g.globalCompositeOperation = 'lighter'; g.strokeStyle = css(p.col, a); g.lineWidth = 3 * (1 - u) + 0.6; g.beginPath(); g.ellipse(x, y, size, size * (p.flat || 1), 0, 0, TAU); g.stroke(); }
      g.restore();
    }
  }
}
// ray fan behind a pet (UI layer: an ImageLabel of rays turned by a tween)
function rays(g, x, y, r, n, rot, col, a) {
  if (a <= 0.01) return;
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) {
    const t = rot + i / n * TAU, w = PI / n * 0.55;
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, css(col, a)); gr.addColorStop(1, css(col, 0));
    g.fillStyle = gr; g.beginPath(); g.moveTo(x, y); g.arc(x, y, r, t - w, t + w); g.closePath(); g.fill();
  }
  g.restore();
}
function sheen(g, rect, u, a = 0.5) { // a light band across a rect (UIGradient offset tween)
  if (u <= 0 || u >= 1) return;
  g.save(); g.beginPath(); g.rect(rect[0], rect[1], rect[2], rect[3]); g.clip();
  const x = rect[0] - rect[2] * 0.4 + u * rect[2] * 1.8;
  const gr = g.createLinearGradient(x - 30, rect[1], x + 30, rect[1] + rect[3]);
  gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,' + a + ')'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(rect[0], rect[1], rect[2], rect[3]); g.restore();
}
function vignette(g, rect, a, col = [0, 0, 0]) {
  if (a <= 0.01) return;
  const cx = rect[0] + rect[2] / 2, cy = rect[1] + rect[3] / 2, r = Math.hypot(rect[2], rect[3]) / 2;
  const gr = g.createRadialGradient(cx, cy, r * 0.25, cx, cy, r);
  gr.addColorStop(0, css(col, 0)); gr.addColorStop(1, css(col, a));
  g.save(); g.beginPath(); g.rect(rect[0], rect[1], rect[2], rect[3]); g.clip(); g.fillStyle = gr; g.fillRect(rect[0], rect[1], rect[2], rect[3]); g.restore();
}

// ---------------------------------------------------------------------------------------------- text, tags, UI kit
function txt(g, s, x, y, size, fill, o = {}) {
  g.save(); g.translate(x, y); if (o.rot) g.rotate(o.rot);
  g.font = (o.w || 900) + ' ' + size + 'px ' + (o.font || FONT); g.textAlign = o.align || 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
  if (o.stroke !== false) { g.lineWidth = Math.max(2, size * (o.sw || 0.24)); g.strokeStyle = o.stroke || '#10243a'; g.strokeText(s, 0, 0); }
  if (Array.isArray(fill)) { const gr = g.createLinearGradient(0, -size / 2, 0, size / 2); gr.addColorStop(0, fill[0]); gr.addColorStop(1, fill[1]); g.fillStyle = gr; } else g.fillStyle = fill;
  g.fillText(s, 0, 0); g.restore();
}
function rr(g, x, y, w, h, r) { g.beginPath(); if (g.roundRect) g.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); else g.rect(x, y, w, h); }
// a tag that says where an effect renders: UI (ScreenGui), 3D (inside the ViewportFrame), WORLD (workspace)
const TAGC = { UI: '#9dff3c', '3D': '#ffffff', WORLD: '#5ee6ff', RIG: '#ffd23f', LOD: '#ff9a5a' };
function tag(g, kind, text, x, y, tx, ty) {
  if (!on('layers')) return;
  const col = TAGC[kind] || '#fff';
  g.save(); g.font = '800 8.5px "Segoe UI", system-ui, sans-serif';
  const s = kind + '  ' + text, w = g.measureText(s).width + 10;
  if (tx !== undefined) { g.strokeStyle = col; g.globalAlpha = 0.75; g.lineWidth = 1; g.setLineDash([2, 2]); g.beginPath(); g.moveTo(x, y); g.lineTo(tx, ty); g.stroke(); g.setLineDash([]); g.globalAlpha = 1; g.fillStyle = col; g.beginPath(); g.arc(tx, ty, 2, 0, TAU); g.fill(); }
  rr(g, x - w / 2, y - 7, w, 14, 7); g.fillStyle = 'rgba(10,14,22,.82)'; g.fill(); g.strokeStyle = col; g.lineWidth = 1; g.stroke();
  g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, x, y + 0.5); g.restore();
}
function dashRect(g, r, col, label) {
  if (!on('layers')) return;
  g.save(); g.setLineDash([4, 3]); g.strokeStyle = col || 'rgba(255,255,255,.55)'; g.lineWidth = 1; g.strokeRect(r[0], r[1], r[2], r[3]); g.setLineDash([]);
  if (label) { g.font = '700 8px "Segoe UI", system-ui, sans-serif'; g.fillStyle = col || 'rgba(255,255,255,.75)'; g.textAlign = 'left'; g.textBaseline = 'top'; g.fillText(label, r[0] + 3, r[1] + 2); }
  g.restore();
}
function rarFill(rar, t) {
  const R = RAR[rar] || RAR.Common;
  if (R.rainbow) return [hue((t * 0.1) % 1, 0.85, 0.62), hue((t * 0.1 + 0.3) % 1, 0.8, 0.42)];
  return R.bg;
}
// a TSR pet tile: rarity fill, turning rays, a white line inside, the name and the money
function tile(g, r, rar, o = {}) {
  const [x, y, w, h] = r, [c0, c1] = rarFill(rar, o.t || 0), rad = w * 0.14;
  g.save();
  rr(g, x - 2, y - 2, w + 4, h + 4, rad + 2); g.fillStyle = css(mulC(RAR[rar].c, 0.55)); g.fill();
  rr(g, x, y, w, h, rad); const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, css(mixC(c0, [255, 255, 255], 0.18))); gr.addColorStop(1, css(c1)); g.fillStyle = gr; g.fill();
  g.save(); rr(g, x, y, w, h, rad); g.clip(); rays(g, x + w / 2, y + h * 0.46, w * 0.9, 10, o.rays || 0, [255, 255, 255], 0.09 * (o.rayK === undefined ? 1 : o.rayK)); g.restore();
  rr(g, x + 3, y + 3, w - 6, h - 6, rad - 2); g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 1.6; g.stroke();
  g.restore();
}
function tileText(g, r, name, money) {
  const [x, y, w, h] = r;
  if (name) txt(g, name, x + w / 2, y + h * 0.12, Math.max(7, w * 0.085), '#ffffff', { sw: 0.3 });
  if (money) txt(g, money, x + w / 2, y + h * 0.88, Math.max(8, w * 0.13), ['#c6ff6a', '#5fdc22'], { sw: 0.3 });
}
// the tilted 3D stat card (Kit.card3D): returns its face corners and the rects inside
function card3D(g, r, rar, o = {}) {
  const [x, y, w, h] = r, tilt = o.tilt === undefined ? -0.06 : o.tilt, shrink = 0.94;
  const cx = x + w / 2, cy = y + h / 2;
  const rot = (px, py) => { const dx = px - cx, dy = py - cy, c = Math.cos(tilt), s = Math.sin(tilt); return [cx + dx * c - dy * s, cy + dx * s + dy * c]; };
  const TL = rot(x, y), TR = rot(x + w, y + h * (1 - shrink) / 2), BR = rot(x + w, y + h - h * (1 - shrink) / 2), BL = rot(x, y + h);
  const poly = (pts, fill) => { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fillStyle = fill; g.fill(); };
  const [c0, c1] = rarFill(rar, o.t || 0);
  poly([TR, [TR[0] + 9, TR[1] + 7], [BR[0] + 9, BR[1] + 7], BR], css(mulC(c1, 0.55)));
  poly([BL, BR, [BR[0] + 9, BR[1] + 7], [BL[0] + 7, BL[1] + 7]], css(mulC(c1, 0.45)));
  g.save(); g.lineJoin = 'round'; g.lineWidth = 5; g.strokeStyle = '#0d1a2a';
  g.beginPath(); [TL, TR, BR, BL].forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.stroke();
  const gr = g.createLinearGradient(TL[0], TL[1], BL[0], BL[1]); gr.addColorStop(0, css(mixC(c0, [255, 255, 255], 0.12))); gr.addColorStop(1, css(c1));
  g.fillStyle = gr; g.fill(); g.clip();
  rays(g, cx, y + h * 0.36, w * 0.85, 12, o.rays || 0, [255, 255, 255], 0.08 * (o.rayK === undefined ? 1 : o.rayK));
  g.restore();
  g.save(); g.lineWidth = 1.6; g.strokeStyle = 'rgba(255,255,255,.7)';
  const ins = (p, q, k) => [lerp(p[0], q[0], k), lerp(p[1], q[1], k)];
  const a = ins(TL, BR, 0.02), b = ins(TR, BL, 0.02), cc = ins(BR, TL, 0.02), d = ins(BL, TR, 0.02);
  g.beginPath(); [a, b, cc, d].forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.stroke(); g.restore();
  const at = (u, v) => { const top = ins(TL, TR, u), bot = ins(BL, BR, u); return ins(top, bot, v); };
  if (o.name) txt(g, o.name, ...at(0.5, 0.09), Math.max(10, w * 0.1), '#ffffff', { rot: tilt + 0.02, sw: 0.28 });
  if (o.stars) { g.fillStyle = '#ffe14d'; for (let i = 0; i < o.stars; i++) { const p = at(0.5 + (i - (o.stars - 1) / 2) * 0.08, 0.17); star4(g, p[0], p[1], w * 0.03, 0); } }
  const pill = at(0.5, 0.66);
  g.save(); g.translate(pill[0], pill[1]); g.rotate(tilt); rr(g, -w * 0.3, -9, w * 0.6, 18, 9); g.fillStyle = css(mulC(c1, 0.6)); g.fill(); g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = 1.5; g.stroke(); g.restore();
  txt(g, rar.toUpperCase(), pill[0], pill[1], 9, '#ffffff', { rot: tilt, sw: 0.3 });
  for (let i = 0; i < 2; i++) {
    const p = at(0.5, 0.72 + i * 0.055);
    g.save(); g.translate(p[0], p[1]); g.rotate(tilt); rr(g, -w * 0.36, -3, w * 0.72, 6, 3); g.fillStyle = 'rgba(10,20,40,.55)'; g.fill();
    rr(g, -w * 0.36, -3, w * 0.72 * (i ? 0.35 : 0.62), 6, 3); g.fillStyle = i ? '#5ee6ff' : '#9dff3c'; g.fill(); g.restore();
  }
  // the card's 2 x 2 buttons as built (PetsScreen): Pen and Merge, under them Lock and Delete
  const btn = (u, v, label, col, k, dx) => { const p = at(u, v); p[0] += dx || 0; g.save(); g.translate(p[0], p[1]); g.rotate(tilt); g.scale(k || 1, k || 1); rr(g, -w * 0.21, -9, w * 0.42, 18, 6); g.fillStyle = col; g.fill(); g.strokeStyle = '#0d1a2a'; g.lineWidth = 2; g.stroke(); g.restore(); txt(g, label, p[0], p[1], 7, '#ffffff', { rot: tilt, sw: 0.3 }); return p; };
  const place = btn(0.27, 0.865, o.btn1 || 'PLACE IN PEN', o.btn1Col || '#2f86ff', o.btnK1), merge = btn(0.73, 0.865, 'MERGE 1/3', '#7d8696');
  const lock = btn(0.27, 0.94, o.locked ? 'UNLOCK' : 'LOCK', o.locked ? '#e8a414' : '#7d8696', o.btnK3), del = btn(0.73, 0.94, 'DELETE', o.delOff ? '#7d8696' : '#ff3d5a', o.btnK2, o.delDx);
  // the picture area: the ViewportFrame sits over the face, a little larger than it, on a layer that does not clip
  const v0 = at(0.5, 0.4);
  return { at, view: [v0[0] - w * 0.55, y + h * 0.13, w * 1.1, h * 0.52], center: v0, place, merge, lock, del, tilt };
}
function menuBack(g, t) {
  const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#7cc4ff'); gr.addColorStop(0.55, '#a9dcff'); gr.addColorStop(0.56, '#8fd36a'); gr.addColorStop(1, '#5fae48');
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 7; i++) glowDot(g, (i * 113 + t * 3) % 700 - 30, 60 + (i * 37) % 80, 60, [255, 255, 255], 0.35);
  g.fillStyle = 'rgba(10,20,40,.28)'; g.fillRect(0, 0, W, H);
}
function panel(g, r) {
  rr(g, r[0], r[1], r[2], r[3], 14); const gr = g.createLinearGradient(0, r[1], 0, r[1] + r[3]); gr.addColorStop(0, 'rgba(60,140,240,.92)'); gr.addColorStop(1, 'rgba(36,96,200,.92)');
  g.fillStyle = gr; g.fill(); g.strokeStyle = '#0d2244'; g.lineWidth = 3; g.stroke(); rr(g, r[0] + 4, r[1] + 4, r[2] - 8, r[3] - 8, 11); g.strokeStyle = 'rgba(255,255,255,.35)'; g.lineWidth = 1.5; g.stroke();
}
function cursor(g, x, y, press) {
  g.save(); g.translate(x, y); if (press) g.scale(0.88, 0.88);
  g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 15); g.lineTo(4, 11.5); g.lineTo(7, 17.5); g.lineTo(9.5, 16.5); g.lineTo(6.5, 10.5); g.lineTo(11, 10.5); g.closePath();
  g.fillStyle = '#fff'; g.fill(); g.strokeStyle = '#111'; g.lineWidth = 1.3; g.stroke(); g.restore();
}

// ---------------------------------------------------------------------------------------------- the pen (world)
const PEN = { x0: -13, x1: 13, z0: -12, z1: 5 }; // the fence's inside; the player walks outside the front fence (z > 5)
function penProps(extra) {
  const pr = new Props();
  const post = '#f4f1e8', rail = '#f2c23a';
  for (let x = PEN.x0; x <= PEN.x1 + 0.01; x += 3.25) pr.box('PF' + x, [x, 0.8, PEN.z1], [0.45, 1.6, 0.45], post);
  for (let x = PEN.x0; x < PEN.x1 - 0.01; x += 3.25) pr.box('RF' + x, [x + 1.625, 1.15, PEN.z1], [3.25, 0.26, 0.2], rail);
  for (let z = PEN.z0; z < PEN.z1 - 0.01; z += 3.4) { for (const x of [PEN.x0, PEN.x1]) { pr.box('PS' + x + z, [x, 0.8, z], [0.45, 1.6, 0.45], post); pr.box('RS' + x + z, [x, 1.15, z + 1.7], [0.2, 0.26, 3.4], rail); } }
  for (let x = PEN.x0; x < PEN.x1 - 0.01; x += 3.25) { pr.box('PB' + x, [x, 0.8, PEN.z0], [0.45, 1.6, 0.45], post); pr.box('RB' + x, [x + 1.625, 1.15, PEN.z0], [3.25, 0.26, 0.2], rail); }
  if (extra) extra(pr);
  return pr;
}
function nest(pr, x, z, col) {
  const n = 10;
  for (let i = 0; i < n; i++) { const a = i / n * TAU; pr.box('N' + x + z + i, [x + Math.cos(a) * 1.5, 0.16, z + Math.sin(a) * 1.5], [1.05, 0.32, 1.05], i % 2 ? '#e9d7a8' : '#f4e6bd', { rot: [0, -a / DEG, 0] }); }
  pr.box('NC' + x + z, [x, 0.08, z], [2.4, 0.16, 2.4], col || '#ffe58a');
}
function penBack(g, c) {
  const hz = proj(c, [c.pos[0] + c.fwd[0] * 400, 0, c.pos[2] + c.fwd[2] * 400])[1];
  const gr = g.createLinearGradient(0, 0, 0, hz); gr.addColorStop(0, '#5fb6ff'); gr.addColorStop(1, '#cdeeff');
  g.fillStyle = gr; g.fillRect(0, 0, W, Math.max(0, hz) + 1);
  g.fillStyle = 'rgba(255,255,255,.9)';
  for (let i = 0; i < 5; i++) { const x = (i * 150 + 40) % 700, y = hz - 60 - (i % 3) * 22; g.beginPath(); g.ellipse(x, y, 46, 14, 0, 0, TAU); g.ellipse(x + 30, y + 4, 30, 10, 0, 0, TAU); g.fill(); }
  g.fillStyle = '#86d36a'; g.beginPath(); g.ellipse(120, hz + 6, 240, 26, 0, PI, TAU); g.ellipse(520, hz + 8, 260, 30, 0, PI, TAU); g.fill();
  g.fillStyle = '#9be37b'; g.fillRect(0, hz, W, H - hz);
  // toned stud grass: studs on a 2-stud grid near the camera's target, in perspective
  const tx = Math.round(c.o.x / 2) * 2, tz = Math.round(c.o.z / 2) * 2;
  g.fillStyle = 'rgba(255,255,255,.16)';
  for (let x = tx - 26; x <= tx + 26; x += 2) for (let z = tz - 22; z <= tz + 22; z += 2) {
    const q = proj(c, [x, 0, z]); if (q[2] < 1 || q[1] < hz) continue;
    const r = c.f / q[2] * 0.42; if (r < 0.6) continue;
    g.beginPath(); g.ellipse(q[0], q[1], r, r * 0.42, 0, 0, TAU); g.fill();
  }
  // the pen's floor tone
  const pts = [[PEN.x0, PEN.z0], [PEN.x1, PEN.z0], [PEN.x1, PEN.z1], [PEN.x0, PEN.z1]].map((p) => proj(c, [p[0], 0.01, p[1]]));
  g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fillStyle = 'rgba(70,150,60,.16)'; g.fill();
}

// ---------------------------------------------------------------------------------------------- stage state, timeline
const BEATS = META.beats;
let D = [], ST = [], TOTAL = 0;
function retime() { D = BEATS.map((b, i) => Math.max(0.05, num('b' + (i + 1), b.d))); ST = []; let t = 0; for (const d of D) { ST.push(t); t += d; } TOTAL = t; }
retime();
const HOLD = 0.8, DT = 1 / 60;
const MOUSE = { x: 320, y: 180, on: false };
function beatAt(t) { let b = 0; while (b < D.length - 1 && t >= ST[b + 1] - 1e-9) b++; return b; }
function newState() {
  const S = { t: 0, b: -1, k: '', u: 0, pu: -1, bt: 0, bd: 1, dt: DT, enter: true, actors: [], named: {}, fx: new FX(), R: rng(1234), mouse: MOUSE, cams: {}, v: {} };
  S.add = (name, a) => { S.actors.push(a); if (name) S.named[name] = a; a.name = name; return a; };
  S.cross = (u0) => S.pu < u0 && S.u >= u0;
  S.beat = (k) => S.k === k;
  S.since = (k) => { const i = BEATS.findIndex((b) => b.k === k); return i < 0 ? -1 : S.t - ST[i]; };
  SCENE.init(S);
  return S;
}
function stepState(S, dt) {
  const b = beatAt(S.t);
  S.enter = b !== S.b; S.pu = S.enter ? -1 : S.u;
  S.b = b; S.k = BEATS[b].k; S.bt = S.t - ST[b]; S.bd = D[b]; S.u = clamp(S.bt / D[b]); S.dt = dt;
  for (const a of S.actors) if (a.begin) a.begin(S);
  SCENE.step(S);
  for (const a of S.actors) if (a.update) a.update(S, dt);
  S.fx.step(dt);
  S.t += dt;
}
function simTo(sim, t) {
  if (!sim.S || t < sim.S.t - 1e-6) sim.S = newState();
  let n = 0;
  if (sim.S.b < 0) stepState(sim.S, DT);
  while (sim.S.t + DT <= t + 1e-9 && n++ < 6000) stepState(sim.S, DT);
}
// joint callouts for this beat: META.beats[i].jl = [[actor, part, text], ...]
function callouts(g, S) {
  const jl = BEATS[S.b] && BEATS[S.b].jl; if (!jl || !on('labels')) return;
  let li = 0, ri = 0;
  const co = S.co || {};
  for (const [an, part, text, fam] of jl) {
    const a = S.named[an], c = a && (a.cam || S.cams.main); if (!a || !c) continue;
    if (fam && fam.split('|').indexOf(a.fam) < 0) continue;
    const q = a.at(c, part); if (!q) continue;
    const right = co.side ? co.side === 'right' : q[0] > W * 0.5 ? (ri < 5) : !(li < 5);
    const y = (co.y0 || 52) + (right ? ri++ : li++) * 21, x = right ? W - 6 : 6;
    g.save(); g.font = '700 9px "Segoe UI", system-ui, sans-serif';
    const w = g.measureText(text).width + 12, bx = right ? x - w : x;
    g.strokeStyle = 'rgba(255,210,63,.85)'; g.lineWidth = 1; g.beginPath(); g.moveTo(right ? bx : bx + w, y); g.lineTo(q[0], q[1]); g.stroke();
    g.fillStyle = '#ffd23f'; g.beginPath(); g.arc(q[0], q[1], 2.4, 0, TAU); g.fill();
    rr(g, bx, y - 8, w, 16, 5); g.fillStyle = 'rgba(12,14,22,.86)'; g.fill(); g.strokeStyle = 'rgba(255,210,63,.9)'; g.stroke();
    g.fillStyle = '#ffe9a6'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(text, bx + 6, y + 0.5); g.restore();
  }
}
function caption(g, S) {
  const b = BEATS[S.b]; if (!b) return;
  const s = (S.b + 1) + '. ' + b.n;
  g.save(); g.font = '800 11px "Segoe UI", system-ui, sans-serif';
  const w = g.measureText(s).width + 16;
  rr(g, 6, H - 24, w, 18, 6); g.fillStyle = 'rgba(12,14,22,.8)'; g.fill();
  g.fillStyle = '#9dff3c'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(s, 14, H - 15); g.restore();
}

// ---------------------------------------------------------------------------------------------- the board page
const $ = (id) => document.getElementById(id);
const stage = $('stage'), playBtn = $('play'), scrub = $('scrub'), clock = $('clock'), strip = $('strip'), aside = $('beat'), rows = $('rows'), totEl = $('tot');
let sim = { S: null }, tl = 0, playing = true, last = performance.now(), dirty = true, shownBeat = -1, thumbs = [];
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const lines = (v) => (Array.isArray(v) ? v : [v]).filter(Boolean).map(esc).join('<br>');
function buildRows() {
  let h = '';
  BEATS.forEach((b, i) => {
    h += '<tr data-i="' + i + '"><td class="n">' + (i + 1) + '</td><td class="tm">' + ST[i].toFixed(2) + ' s<br>' + D[i].toFixed(2) + ' s</td><td><b>' + esc(b.n) + '</b></td><td>' + lines(b.frame) + '</td><td>' + lines(b.joints) + '</td><td>' + lines(b.vfx) + '</td><td>' + lines(b.sfx) + '</td></tr>';
  });
  rows.innerHTML = h;
  if (totEl) totEl.textContent = TOTAL.toFixed(2) + ' s';
}
function buildStrip() {
  strip.innerHTML = '';
  thumbs = BEATS.map((b, i) => {
    const d = document.createElement('div'); d.className = 'th'; d.dataset.i = i;
    const c = document.createElement('canvas'); c.width = 192; c.height = 108; d.appendChild(c);
    const l = document.createElement('div'); l.textContent = (i + 1) + '. ' + b.n; d.appendChild(l);
    d.onclick = () => { tl = ST[i] + 0.0001; };
    strip.appendChild(d); return c;
  });
}
function drawThumbs() {
  const s = { S: null };
  BEATS.forEach((b, i) => {
    simTo(s, ST[i] + D[i] * 0.6);
    const c = thumbs[i]; if (!c || !c.getContext) return;
    const g = c.getContext('2d'); g.setTransform(c.width / W, 0, 0, c.width / W, 0, 0); g.clearRect(0, 0, W, H);
    SCENE.draw(g, s.S, true);
  });
}
function showBeat(i) {
  if (i === shownBeat) return; shownBeat = i;
  const b = BEATS[i];
  aside.innerHTML = '<h2>' + (i + 1) + '. ' + esc(b.n) + ' <span class="tm">' + D[i].toFixed(2) + ' s</span></h2><dl>' +
    '<dt>FRAME</dt><dd>' + lines(b.frame) + '</dd><dt>JOINTS</dt><dd>' + lines(b.joints) + '</dd><dt>VFX</dt><dd>' + lines(b.vfx) + '</dd><dt>SFX</dt><dd>' + lines(b.sfx) + '</dd>' +
    (b.note ? '<dt>NOTE</dt><dd>' + lines(b.note) + '</dd>' : '') + '</dl>';
  const tr = rows.children; for (let k = 0; k < tr.length; k++) tr[k].className = k === i ? 'on' : '';
  const th = strip.children; for (let k = 0; k < th.length; k++) th[k].className = k === i ? 'th on' : 'th';
}
function drawStage(S) {
  const w = stage.clientWidth || 640, dpr = window.devicePixelRatio || 1, cw = Math.round(w * dpr);
  if (stage.width !== cw) { stage.width = cw; stage.height = Math.round(cw * 9 / 16); }
  const g = stage.getContext('2d'); g.setTransform(stage.width / W, 0, 0, stage.width / W, 0, 0); g.clearRect(0, 0, W, H);
  SCENE.draw(g, S, false);
  callouts(g, S); caption(g, S);
}
function frame(now) {
  const dt = Math.min(0.1, Math.max(0, (now - last) / 1000)); last = now;
  if (playing) { tl += dt * num('speed', 1); if (tl > TOTAL + HOLD) tl = 0; }
  if (dirty) { sim = { S: null }; dirty = false; }
  simTo(sim, Math.min(tl, TOTAL - 1e-4));
  drawStage(sim.S);
  showBeat(sim.S.b);
  if (scrub && !scrub.dragging) scrub.value = Math.round(Math.min(1, tl / TOTAL) * 1000);
  if (clock) clock.textContent = Math.min(tl, TOTAL).toFixed(2) + ' / ' + TOTAL.toFixed(2) + ' s';
  requestAnimationFrame(frame);
}
function start() {
  buildRows(); buildStrip();
  if (playBtn) playBtn.onclick = () => { playing = !playing; playBtn.textContent = playing ? 'Pause' : 'Play'; };
  if (scrub) { scrub.oninput = () => { scrub.dragging = true; tl = scrub.value / 1000 * TOTAL; }; scrub.onchange = () => { scrub.dragging = false; }; }
  if (rows) rows.onclick = (e) => { const tr = e.target && e.target.closest ? e.target.closest('tr') : null; if (tr) tl = ST[+tr.dataset.i] + 0.0001; };
  if (stage) {
    stage.onmousemove = (e) => { const r = stage.getBoundingClientRect(); MOUSE.x = (e.clientX - r.left) / r.width * W; MOUSE.y = (e.clientY - r.top) / r.height * H; MOUSE.on = true; };
    stage.onmouseleave = () => { MOUSE.on = false; };
  }
  let tmr = null;
  window.addEventListener('params', () => { retime(); dirty = true; shownBeat = -1; buildRows(); clearTimeout(tmr); tmr = setTimeout(drawThumbs, 250); });
  setTimeout(drawThumbs, 30);
  requestAnimationFrame(frame);
}
window.__pa = { total: () => TOTAL, beats: BEATS.length, state: () => sim.S, renderAll(g) { const s = { S: null }; BEATS.forEach((b, i) => { for (const k of [0.05, 0.5, 0.95]) { simTo(s, ST[i] + D[i] * k); SCENE.draw(g, s.S, false); callouts(g, s.S); } }); return s.S; } };
