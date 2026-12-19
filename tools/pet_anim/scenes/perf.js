// ---------------------------------------------------------------------------------------------- scene: performance
// scenes/perf.js: the hub from above with all 8 pens full (80 pets). Every pet dot is coloured by how it would be posed
// this frame, today (distance only) and in the plan (distance + in view + a full-life cap), and a model of the script
// cost sits beside the map. CFG: { budget, today, cp } (cp: ms per part write, calibrated so today's worst case = 1.3 ms)
const MS = 1.9, MX = 252, MY = 32; // map scale (px per stud) and origin
const mx = (X) => MX + X * MS, my = (Z) => MY + (Z + 110) * MS;
const PAD = [0, -75], RING = 102.66, PITCH = 24.2, SPAWN = [0, -35];
const NEAR = 45, MID = 90, RANGE = 160, HFOV = 102; // horizontal FOV of the default 70 deg camera on 16:9
const LODC = { full: '#9dff3c', cheap: '#5ee6ff', mid: '#ffd23f', far: '#ff8a1e', frozen: '#8b95a6', asleep: '#3a4456', paused: '#8b95a6' };
// the pens as WorldConfig builds them: a half ring south of the pad, odd = west, even = east, nearest the spawn line first
function plots() {
  const out = [];
  for (let k = 0; k < 4; k++) for (const [j, side] of [[1, -1], [2, 1]]) {
    const a = side * (k + 0.5) * PITCH * PI / 180, o = [Math.sin(a), Math.cos(a)];
    out[2 * k + j - 1] = { i: 2 * k + j, c: [PAD[0] + o[0] * RING, PAD[1] + o[1] * RING], out: o };
  }
  return out;
}
const PLOTS = plots();
const GATE1 = [PLOTS[0].c[0] - PLOTS[0].out[0] * 21, PLOTS[0].c[1] - PLOTS[0].out[1] * 21];

const SCENE = {
  init(S) {
    S.R2 = rng(77);
    S.pets = [];
    for (const pl of PLOTS) {
      const back = pl.out, right = [back[1], -back[0]];
      for (let r = 0; r < 2; r++) for (let c = 0; c < 5; c++) {
        const lx = (c - 2) * 6, lz = 2 + r * 8, roll = S.R2();
        const tier = roll < 0.5 ? 1 : roll < 0.78 ? 2 : roll < 0.92 ? 3 : roll < 0.985 ? 4 : 5;
        S.pets.push({ x: pl.c[0] + right[0] * lx + back[0] * lz, z: pl.c[1] + right[1] * lx + back[1] * lz, tier, plot: pl.i });
      }
    }
    S.v.px = SPAWN[0]; S.v.pz = SPAWN[1]; S.v.yaw = PI; // heading angle: 0 = +Z (south), PI = -Z (toward the pad)
  },
  step(S) {
    const k = S.k, u = S.u, toGate = Math.atan2(GATE1[0] - SPAWN[0], GATE1[1] - SPAWN[1]);
    if (k === 'spawn') { S.v.px = SPAWN[0]; S.v.pz = SPAWN[1]; S.v.yaw = PI; }
    if (k === 'turn') { S.v.yaw = lerp(PI, toGate + TAU * (toGate < 0 ? 1 : 0), EZ.io(u)); }
    if (k === 'walk') { const e = EZ.io(u); S.v.px = lerp(SPAWN[0], GATE1[0], e); S.v.pz = lerp(SPAWN[1], GATE1[1], e); S.v.yaw = toGate; }
    if (k === 'menu' || k === 'reduced' || k === 'budget') { S.v.px = GATE1[0]; S.v.pz = GATE1[1]; S.v.yaw = toGate + 0.25 * Math.sin(S.t * 0.6) * (k === 'budget' ? 1 : 0); }
    const hx = Math.sin(S.v.yaw), hz = Math.cos(S.v.yaw);
    S.cam = [S.v.px - hx * 12, S.v.pz - hz * 12];
    // classify every pet, today and in the plan
    const nearT = [], nearP = [], tally = { today: { full: 0, mid: 0, far: 0, asleep: 0 }, plan: { full: 0, cheap: 0, mid: 0, far: 0, frozen: 0, asleep: 0, paused: 0 } };
    for (const p of S.pets) {
      const dx = p.x - S.cam[0], dz = p.z - S.cam[1], d = Math.hypot(dx, dz);
      const ang = Math.acos(clamp((dx * hx + dz * hz) / Math.max(1e-6, d), -1, 1)) * 180 / PI;
      p.d = d; p.vis = ang < HFOV / 2 + 6 || d < 10; // a margin so a pet at the screen edge is already posed
      p.today = d < NEAR ? 'near' : d <= MID ? 'mid' : d <= RANGE ? 'far' : 'asleep';
      if (p.today === 'near') nearT.push(p);
    }
    nearT.sort((a, b) => a.d - b.d);
    nearT.forEach((p, i) => { if (i >= 12) p.today = 'mid'; });
    const menu = k === 'menu', reduced = k === 'reduced';
    const vis = S.pets.filter((p) => p.vis && p.d < NEAR).sort((a, b) => a.d - b.d);
    for (const p of S.pets) {
      if (menu) { p.plan = 'paused'; continue; }
      if (p.d > RANGE) { p.plan = 'asleep'; continue; }
      if (!p.vis) { p.plan = 'frozen'; continue; }
      const i = vis.indexOf(p);
      p.plan = i >= 0 && i < 8 ? 'full' : i >= 8 && i < 12 ? 'cheap' : p.d <= MID ? 'mid' : 'far';
    }
    for (const p of S.pets) { tally.today[p.today === 'near' ? 'full' : p.today]++; tally.plan[p.plan]++; }
    S.tally = tally;
    // the script-cost model: part writes a frame x CFG.cp; today = 12 near every frame + a 220-part round robin
    const parts = 20, cp = CFG.cp;
    const todayW = tally.today.full * parts + Math.min(220, (tally.today.mid + tally.today.far) * parts);
    const fullK = reduced ? 0.45 : 1.3; // the life layer's springs and lids cost ~30 % more math per posed pet; Reduced Motion keeps breath + blinks
    const planW = menu ? CFG.menuW : tally.plan.full * parts * fullK + tally.plan.cheap * 8 * 0.5 + Math.min(160, tally.plan.mid * parts * 0.5 + tally.plan.far * 2 / 6);
    S.costT = CFG.base + todayW * cp; S.costP = CFG.base + planW * cp;
    S.v.dim = ease(S, 'dimE', menu ? 1 : 0, 6);
  },
  draw(g, S, thumb) {
    const k = S.k;
    g.fillStyle = '#0f1828'; g.fillRect(0, 0, W, H);
    // the floor, the pad and the two stations
    rr(g, mx(-123.6), my(-110), 247.2 * MS, 158.52 * MS, 6); g.fillStyle = '#4f9a3e'; g.fill(); g.strokeStyle = '#2d5a24'; g.lineWidth = 2; g.stroke();
    g.beginPath(); g.arc(mx(PAD[0]), my(PAD[1]), 18 * MS, 0, TAU); g.fillStyle = '#7fd8ff'; g.fill(); g.strokeStyle = '#2b6c8c'; g.stroke();
    txt(g, 'LAUNCH PAD', mx(PAD[0]), my(PAD[1]), 8, '#0d2a3a', {});
    for (const [x, z, s] of [[42, -87, 'WING SHOP'], [-42, -87, 'DAILY GIFT']]) { rr(g, mx(x) - 11 * MS, my(z) - 5 * MS, 22 * MS, 10 * MS, 3); g.fillStyle = '#c7b27a'; g.fill(); txt(g, s, mx(x), my(z), 6.5, '#2a2010', {}); }
    // the LOD rings round the camera and its view
    const cx = mx(S.cam[0]), cy = my(S.cam[1]), hx = Math.sin(S.v.yaw), hz = Math.cos(S.v.yaw);
    for (const [r, c] of [[RANGE, 'rgba(255,138,30,.35)'], [MID, 'rgba(255,210,63,.45)'], [NEAR, 'rgba(157,255,60,.6)']]) { g.beginPath(); g.arc(cx, cy, r * MS, 0, TAU); g.strokeStyle = c; g.lineWidth = 1.5; g.setLineDash([5, 4]); g.stroke(); g.setLineDash([]); }
    const a0 = Math.atan2(hz, hx), half = HFOV / 2 * PI / 180;
    g.save(); g.beginPath(); g.moveTo(cx, cy); g.arc(cx, cy, RANGE * MS, a0 - half, a0 + half); g.closePath(); g.fillStyle = 'rgba(255,255,255,.1)'; g.fill(); g.strokeStyle = 'rgba(255,255,255,.4)'; g.lineWidth = 1; g.stroke(); g.restore();
    // the pens and their pets
    for (const pl of PLOTS) {
      const b = pl.out, r = [b[1], -b[0]], h = 18;
      const corner = (sx, sz) => [mx(pl.c[0] + r[0] * h * sx + b[0] * h * sz), my(pl.c[1] + r[1] * h * sx + b[1] * h * sz)];
      g.beginPath(); [corner(-1, -1), corner(1, -1), corner(1, 1), corner(-1, 1)].forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath(); g.fillStyle = pl.i === 1 ? '#5fb04a' : '#57a344'; g.fill(); g.strokeStyle = '#e8c27a'; g.lineWidth = 1.5; g.stroke();
      const q = corner(0, 1.25); txt(g, 'Pen ' + pl.i + (pl.i === 1 ? ' (yours)' : ''), q[0], q[1], 7, '#ffffff', { sw: 0.3 });
    }
    for (const p of S.pets) {
      const col = on('today') ? ({ near: LODC.full, mid: LODC.mid, far: LODC.far, asleep: LODC.asleep })[p.today] : LODC[p.plan];
      g.beginPath(); g.arc(mx(p.x), my(p.z), 3.4, 0, TAU); g.fillStyle = col; g.fill();
      if (p.tier >= 3 && (on('today') ? p.today === 'near' : p.plan === 'full') && k !== 'reduced') { g.strokeStyle = css(TIER[p.tier].col); g.lineWidth = 1.4; g.beginPath(); g.arc(mx(p.x), my(p.z), 5.6, 0, TAU); g.stroke(); }
    }
    // the player and the camera
    g.save(); g.translate(mx(S.v.px), my(S.v.pz)); g.rotate(Math.atan2(hz, hx)); g.beginPath(); g.moveTo(8, 0); g.lineTo(-5, -5); g.lineTo(-5, 5); g.closePath(); g.fillStyle = '#ffffff'; g.fill(); g.strokeStyle = '#0d1a2a'; g.lineWidth = 1.5; g.stroke(); g.restore();
    g.beginPath(); g.arc(cx, cy, 3, 0, TAU); g.fillStyle = '#ffffff'; g.fill();
    if (S.v.dim > 0.02) { g.fillStyle = css([10, 16, 30], 0.55 * S.v.dim); g.fillRect(mx(-123.6), my(-110), 247.2 * MS, 158.52 * MS); txt(g, 'PETS MENU OPEN: the world behind it pauses', mx(0), my(-20), 10, '#ffffff', { sw: 0.3 }); }
    // the side panel: the cost model
    const X = 496, Wd = 136;
    rr(g, X, 8, Wd, 344, 8); g.fillStyle = 'rgba(20,30,52,.95)'; g.fill(); g.strokeStyle = 'rgba(255,255,255,.25)'; g.lineWidth = 1; g.stroke();
    txt(g, 'CLIENT SCRIPT, MS A FRAME', X + Wd / 2, 22, 7.6, '#ffe9a6', { sw: 0.2 });
    const bx = X + 10, bw = Wd - 20, sc = bw / 2.4;
    const bar = (y, label, v, col) => { txt(g, label, bx + bw / 2, y - 9, 7.2, '#e8f1ff', {}); rr(g, bx, y - 4, bw, 12, 3); g.fillStyle = 'rgba(255,255,255,.08)'; g.fill(); rr(g, bx, y - 4, Math.min(bw, v * sc), 12, 3); g.fillStyle = col; g.fill(); txt(g, v.toFixed(2) + ' ms', bx + Math.min(bw - 18, v * sc + 18), y + 2, 7, '#ffffff', { sw: 0.3 }); };
    bar(48, 'TODAY (pens, by distance)', S.costT, v2(S.costT > CFG.budget));
    bar(80, 'PLAN (in view + life cap)', S.costP, v2(S.costP > CFG.budget));
    const bl = bx + CFG.budget * sc; g.strokeStyle = '#ff5a5a'; g.setLineDash([3, 3]); g.beginPath(); g.moveTo(bl, 42); g.lineTo(bl, 58); g.moveTo(bl, 74); g.lineTo(bl, 92); g.stroke(); g.setLineDash([]); txt(g, CFG.budget.toFixed(1) + ' budget', bl - 4, 100, 6.5, '#ff9a9a', {});
    const tl = bx + CFG.today * sc; g.strokeStyle = '#ffffff'; g.beginPath(); g.moveTo(tl, 42); g.lineTo(tl, 58); g.stroke(); txt(g, 'Day 10 measured: ' + CFG.today.toFixed(1) + ' (pets 1.3)', bx + bw / 2, 112, 6.5, '#ffffff', {});
    const T = S.tally.plan, O = S.tally.today, rows = on('today')
      ? [['near: every frame (cap 12)', O.full, LODC.full], ['mid: 154 parts shared', O.mid, LODC.mid], ['far: 66 parts shared', O.far, LODC.far], ['beyond 160: asleep', O.asleep, LODC.asleep], ['no view check today', '', '#0f1828']]
      : [['full life (cap 8)', T.full, LODC.full], ['cheap layer (next 4)', T.cheap, LODC.cheap], ['mid, 30 Hz', T.mid, LODC.mid], ['far, body only', T.far, LODC.far], ['out of view: frozen', T.frozen, LODC.frozen], ['beyond 160: asleep', T.asleep, LODC.asleep], ['menu open: paused', T.paused, LODC.paused]];
    txt(g, on('today') ? 'DOTS SHOW: TODAY' : 'DOTS SHOW: PLAN', X + Wd / 2, 128, 7.4, on('today') ? '#ffffff' : '#9dff3c', {});
    rows.forEach(([s, n, c], i) => { const y = 144 + i * 15; g.beginPath(); g.arc(bx + 4, y, 3.4, 0, TAU); g.fillStyle = c; g.fill(); txt(g, s, bx + 12, y, 6.8, '#e8f1ff', { align: 'left' }); txt(g, String(n), bx + bw - 6, y, 7, '#ffffff', { align: 'right' }); });
    const mv = k === 'menu' ? 'PC 4 live, phone 2' : '0 (menu closed)';
    txt(g, 'MENU VIEWPORTS', X + Wd / 2, 260, 7.4, '#ffe9a6', {}); txt(g, mv, X + Wd / 2, 274, 7.2, '#ffffff', {});
    txt(g, k === 'reduced' ? 'REDUCED MOTION: ON' : 'Reduced Motion: off', X + Wd / 2, 296, 7.2, k === 'reduced' ? '#5ee6ff' : '#8b95a6', {});
    txt(g, 'model: UNVERIFIED', X + Wd / 2, 320, 6.8, '#ff9a9a', {});
    txt(g, 'measure: tools/hub_cost.py', X + Wd / 2, 334, 6.4, '#c9d3e0', {});
    if (!thumb && on('layers')) tag(g, 'LOD', 'rings: 45 near / 90 mid / 160 range (camera distance)', 252, 18);
  },
};
function v2(over) { return over ? '#ff5a5a' : '#9dff3c'; }
