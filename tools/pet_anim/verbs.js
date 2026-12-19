// ---------------------------------------------------------------------------------------------- verbs
// tools/pet_anim/verbs.js: the motion vocabulary every board shares. A verb sets one step's drives on a pet over a
// window of the current beat. W = win(S, a, b): u = progress 0..1, s = window seconds, t = seconds in, x(k) = true on
// the step that crosses progress k (effects land on these). Families: four, flyer, bird, swim, serpent, bug, round, biped.
function win(S, a, b) {
  return { u: clamp((S.u - a) / (b - a)), s: Math.max(0.01, (b - a) * S.bd), t: (S.u - a) * S.bd, on: S.u >= a && S.u < b, x: (k) => S.cross(a + (b - a) * k) };
}
// smoothed scene values (camera moves): exponential approach, deterministic at the fixed step
function ease(S, key, target, rate = 6) { const v = S.v[key]; S.v[key] = v === undefined ? target : v + (target - v) * (1 - Math.exp(-rate * S.dt)); return S.v[key]; }
const VX = () => num('vfx', 1);
const legged = (p) => p.fam === 'four' || p.fam === 'flyer';
function pathAt(pts, u) {
  const L = [0]; for (let i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const d = clamp(u) * L[L.length - 1];
  for (let i = 1; i < pts.length; i++) if (d <= L[i] || i === pts.length - 1) { const k = (d - L[i - 1]) / Math.max(1e-6, L[i] - L[i - 1]); return [lerp(pts[i - 1][0], pts[i][0], k), lerp(pts[i - 1][1], pts[i][1], k)]; }
  return pts[0];
}
const pathLen = (pts) => { let l = 0; for (let i = 1; i < pts.length; i++) l += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); return l; };

const V = {
  // eyes lead, the body follows a share of the way (body 0..1 of the turn from its home facing)
  look(p, pt, o = {}) {
    const a = p.aim(pt);
    p.d.hy = a[0]; p.d.hp = a[1] + (o.dp || 0); p.d.look = o.speed || 1;
    if (o.body) { const wy = Math.atan2(pt[0] - p.x, pt[2] - p.z); p.faceT = p.home + o.body * wrapA(wy - p.home); }
    return p;
  },
  wag(p, amp = 22, hz = 3.5) { p.d.wag = amp; p.d.wagHz = hz; },
  // crouch (anticipation), stretch, air with tucked legs, squash on landing; returns true while airborne
  hop(p, W, h = 0.6, o = {}) {
    const u = W.u, c1 = o.c1 || 0.22, a1 = o.a1 || 0.8, f = p.fam;
    if (u < c1) { const k = EZ.out(u / c1); p.d.sq = lerp(1, o.crouch || 0.82, k); p.d.back = 0.5 * k; p.d.tp = -12 * k; if (legged(p)) p.d.bp = 5 * k; }
    const air = u >= c1 && u < a1;
    if (air) {
      const x = (u - c1) / (a1 - c1);
      p.d.y = h * 4 * x * (1 - x); p.d.sq = x < 0.2 ? 1.18 : 1.05; p.d.tp = 20;
      if (legged(p)) { p.d.leg.FL = p.d.leg.FR = 32; p.d.leg.kFL = p.d.leg.kFR = 60; p.d.leg.HL = p.d.leg.HR = -34; }
      if (f === 'bird') { p.d.flap = 38; p.d.flapHz = 11; p.d.leg.L = p.d.leg.R = -30; }
      if (f === 'biped' || f === 'player') { p.d.leg.L = 35; p.d.leg.R = 12; p.d.leg.ArmL = p.d.leg.ArmR = 70; }
      if (f === 'bug') { for (const k of ['FL', 'FR', 'HL', 'HR']) p.d.leg['k' + k] = 18; }
    }
    if (u >= a1 && u < a1 + 0.1) p.d.sq = o.land || 0.82;
    return air;
  },
  spinHop(p, W, h = 0.9) { const air = V.hop(p, W, h, { c1: 0.24, a1: 0.8 }); p.d.ry = 360 * EZ.io(span(W.u, 0.26, 0.78)); p.d.back = air ? 0.8 : p.d.back; return air; },
  // wet-dog shake: a direct roll at hz, decaying; ears and tail lag through their springs
  shake(p, W, amp = 12, hz = 8) {
    const e = Math.sin(W.t * hz * TAU) * amp * Math.pow(1 - W.u, 1.3) * sm(W.u / 0.08);
    p.d.rz += e; p.d.hrAdd += -e * 0.6; p.d.micro = 0;
    return e;
  },
  notice(p, W, pt, o = {}) { // ears first, then the head snaps, the breath holds for a beat
    p.d.perk = 1;
    if (W.u > 0.14) V.look(p, pt, { speed: 2.3, body: o.body || 0, dp: o.dp || 4 });
    p.d.micro = 0; p.d.breath = 0.2; p.d.sq = 1 + 0.05 * sm((W.u - 0.12) / 0.2); p.d.tp = 10; p.d.wag = 0;
  },
  happy(p, W, h = 0.55) {
    const f = p.fam;
    p.d.perk = 0.8;
    if (f === 'round') { const k = W.u < 0.5 ? 0 : 1; V.hop(p, { u: (W.u * 2) % 1, s: W.s / 2, t: W.t, on: W.on }, h * (k ? 0.5 : 0.8)); return; }
    if (f === 'swim') { p.d.rz = 360 * EZ.io(span(W.u, 0.15, 0.75)); p.d.y = 0.5 * bump(span(W.u, 0.1, 0.85)); p.d.flap = 30; p.d.flapHz = 8; return; }
    if (f === 'serpent') { p.d.sq = W.u < 0.25 ? 0.72 : 1.08; p.d.y = 0.6 * bump(span(W.u, 0.25, 0.85)); p.d.swim = 1; return; }
    V.hop(p, W, h);
    if (legged(p)) V.wag(p, 26, 4.5);
    if (f === 'biped') { p.d.leg.ArmL = p.d.leg.ArmR = 150 * hold(W.u, 0.1, 0.9); }
    if (f === 'bird') { p.d.flap = 40; p.d.flapHz = 10; }
  },
  sit(p, v = 1) { if (legged(p) || p.fam === 'biped' || p.fam === 'bird') p.d.sit = v; else if (p.fam === 'round') p.d.sq = 1 - 0.08 * v; else p.d.lie = 0.4 * v; },
  sleep(p, W, o = {}) {
    const k = sm(W.u / 0.3), f = p.fam;
    if (legged(p) || f === 'bird' || f === 'bug' || f === 'swim' || f === 'serpent') p.d.lie = k;
    if (f === 'round') p.d.sq = 1 - 0.14 * k;
    if (f === 'biped') p.d.sit = k;
    p.d.lid = sm((W.u - 0.2) / 0.3); p.d.blink = 0;
    p.d.breathT = 5.2; p.d.breath = 1 + 0.9 * k; p.d.micro = 0.04;
    p.d.hp = -16 * k; p.d.hy = (o.side === undefined ? 24 : o.side) * k; p.d.hr = 10 * k;
    p.d.ty = 60 * k; p.d.tp = -24 * k; p.d.back = 0.35 * k; p.d.wing = -18 * k; p.d.swim = 0;
    if (o.oneEye) { p.d.lidL = Math.min(1, p.d.lid); p.d.lidR = 0.45 * k; }
  },
  scratch(p, W) { // sit, hind leg scratches behind the ear, bliss squint, then a shake
    const u = W.u, s = hold(u, 0.05, 0.78, 0.12);
    p.d.sit = hold(u, 0, 0.92, 0.1);
    p.d.leg.HL = 70 * s + 14 * Math.sin(W.t * 7 * TAU) * hold(u, 0.18, 0.72, 0.05);
    p.d.leg.kHL = -50 * s;
    p.d.hr = -20 * s; p.d.hy = 28 * s; p.d.hp = -6 * s; p.d.lid = 0.6 * hold(u, 0.2, 0.74); p.d.micro = 0;
    p.d.wag = 10 * s; p.d.wagHz = 2;
    if (u > 0.76) V.shake(p, { u: (u - 0.76) / 0.24, t: (u - 0.76) * W.s }, 11, 8);
  },
  preen(p, W) { // bird: head to its own wing, wing lifts, three nibbles
    const u = W.u, s = hold(u, 0.05, 0.85, 0.14);
    p.d.hy = 72 * s; p.d.hp = -24 * s; p.d.hr = 12 * s; p.d.wl = 34 * s; p.d.micro = 0;
    p.d.hpAdd = 9 * Math.sin(W.t * 6 * TAU) * hold(u, 0.25, 0.7, 0.04);
    if (u > 0.86) V.shake(p, { u: (u - 0.86) / 0.14, t: (u - 0.86) * W.s }, 9, 9);
  },
  squish(p, W) { // round: squash (eyes shut), spring up, land, jiggle
    const u = W.u;
    if (u < 0.32) { p.d.sq = lerp(1, 0.66, EZ.out(u / 0.32)); p.d.lid = sm((u - 0.08) / 0.12); }
    else if (u < 0.7) { const x = (u - 0.32) / 0.38; p.d.sq = x < 0.3 ? 1.32 : 1.08; p.d.y = 0.9 * 4 * x * (1 - x); }
    else if (u < 0.8) p.d.sq = 0.8;
    p.d.micro = 0;
  },
  stretch(p, W) { // play-bow stretch, then a yawn with eyes shut, then a shiver
    const u = W.u, b = hold(u, 0.04, 0.58, 0.16), y = hold(u, 0.6, 0.86, 0.08), f = p.fam;
    if (legged(p)) { p.d.bow = b; p.d.tp = 26 * b; V.wag(p, 8 * b, 1.6); }
    if (f === 'bird') { p.d.wing = 42 * b; p.d.wl = 10 * b; p.d.wr = 10 * b; }
    if (f === 'swim') { p.d.bp = -12 * b; p.d.flap = 0; p.d.wing = 30 * b; }
    if (f === 'round') p.d.sq = 1 + 0.25 * b;
    if (f === 'biped') { p.d.leg.ArmL = p.d.leg.ArmR = 170 * b; }
    p.d.back = 0.6 * b; p.d.lid = Math.max(0.85 * b, y); p.d.hp = -8 * b + 30 * y; p.d.jaw = 28 * y; p.d.micro = 0;
    if (u > 0.86) V.shake(p, { u: (u - 0.86) / 0.14, t: (u - 0.86) * W.s }, 6, 10);
  },
  roar(p, W) { // rear (or rise), jaw open, wings flare, head up; a tremble while it holds
    const u = W.u, r = hold(u, 0.06, 0.74, 0.16), j = hold(u, 0.2, 0.8, 0.08), f = p.fam;
    if (legged(p)) p.d.rear = r;
    if (f === 'biped') { p.d.leg.ArmL = p.d.leg.ArmR = 125 * r; p.d.leg.ArmOutL = p.d.leg.ArmOutR = 40 * r; p.d.bp = -10 * r; }
    if (f === 'swim' || f === 'serpent') { p.d.bp = -24 * r; p.d.y = 0.4 * r; }
    p.d.jaw = 32 * j; p.d.hp = 26 * r; p.d.back = 0.75 * r; p.d.micro = 0;
    p.d.wing = 24 * r; p.d.flap = 22 * r; p.d.flapHz = 3;
    p.d.tp = 32 * r; V.wag(p, 14 * r, 5);
    p.d.hrAdd += Math.sin(W.t * 44) * 3.5 * j; p.d.hpAdd += Math.sin(W.t * 37) * 2 * j;
  },
  proud(p, k = 1, side = 30) { p.d.bp = -8 * k; p.d.hp = 10 * k; p.d.hy = side * k; p.d.tp = 22 * k; p.d.wing = 14 * k; p.d.lid = 0.28 * k; p.d.perk = 0.6 * k; p.d.micro = 0.4; },
  levitate(p, h) { // h in pet heights; legs dangle, ears float, tail droops
    p.d.lev = h;
    const k = clamp(h * 4);
    if (legged(p)) { p.d.leg.FL = p.d.leg.FR = -8 * k; p.d.leg.HL = p.d.leg.HR = -16 * k; p.d.leg.kFL = p.d.leg.kFR = 22 * k; p.d.leg.kHL = p.d.leg.kHR = 18 * k; }
    if (p.fam === 'bug') for (const id of ['FL', 'FR', 'HL', 'HR']) p.d.leg['k' + id] = -14 * k;
    p.d.perk = Math.max(p.d.perk, 0.35 * k); p.d.tp = -14 * k;
  },
  slowBlink(p, W) { // the trust blink: lids close slowly, hold, open; head dips with them
    const u = W.u, l = u < 0.36 ? EZ.io(u / 0.36) : u < 0.62 ? 1 : 1 - EZ.io((u - 0.62) / 0.38);
    p.d.lid = l; p.d.blink = 0; p.d.hpAdd += -5 * l; p.d.back = Math.max(p.d.back, 0.2 * l); p.d.micro = 0;
    return l;
  },
  tap(p, W) { // a front paw rises toward the viewer and taps twice; head tilts between taps
    const u = W.u, up = hold(u, 0.05, 0.9, 0.12), t1 = bump(span(u, 0.28, 0.42)), t2 = bump(span(u, 0.58, 0.72));
    if (legged(p)) { p.d.leg.FL = 82 * up + 16 * (t1 + t2); p.d.leg.kFL = -30 * up; p.d.br = -5 * up; p.d.bp = -6 * up; }
    else { p.d.ty = 40 * up; p.d.tp = 30 * up + 20 * (t1 + t2); }
    p.d.hrAdd += 15 * hold(u, 0.44, 0.58, 0.05); p.d.micro = 0;
  },
  sniff(p, W) { // head down, nose bobs at 4 Hz, a paw scrapes once
    const s = hold(W.u, 0.03, 0.95, 0.12);
    p.d.hp = -38 * s; p.d.hpAdd += 4 * Math.sin(W.t * 4 * TAU) * s; p.d.hy = 12 * Math.sin(W.t * 1.3) * s; p.d.micro = 0;
    p.d.tp = 18 * s; V.wag(p, 9 * s, 2);
    if (legged(p)) { const sc = bump(span(W.u, 0.55, 0.75)); p.d.leg.FL = 22 * sc; p.d.leg.kFL = 30 * sc; }
  },
  playBow(p, W) { const b = hold(W.u, 0.05, 0.95, 0.12); if (legged(p)) p.d.bow = b; p.d.perk = 1; p.d.tp = 30 * b; V.wag(p, 30 * b, 5); p.d.sq = 1 + 0.04 * Math.sin(W.t * 9); },
  tumble(p, W) { // roll over on the ground: body roll 360, legs up mid-roll
    const k = EZ.io(span(W.u, 0.1, 0.8)); p.d.rz = 360 * k; p.d.y = 0.25 * bump(span(W.u, 0.1, 0.8)); p.d.micro = 0;
    if (legged(p)) { const up = bump(span(W.u, 0.2, 0.7)); for (const id of ['FL', 'FR', 'HL', 'HR']) p.d.leg['k' + id] = 50 * up; }
  },
  // walk a polyline (x, z points); u is the window's progress, eased at both ends; returns the pet's speed share
  walk(p, pts, u, o = {}) {
    const e = o.linear ? u : EZ.io(u), q = pathAt(pts, e), q2 = pathAt(pts, Math.min(1, e + 0.02));
    p.moveTo(q[0], q[1], false);
    if (Math.hypot(q2[0] - q[0], q2[1] - q[1]) > 1e-4) p.faceT = Math.atan2(q2[0] - q[0], q2[1] - q[1]);
    if (!o.keepHead) { p.d.hy = 0; p.d.hp = -4; }
  },
};

// ---------------------------------------------------------------------------------------------- shared effects
// UI particles (2D, ScreenGui): sp 'ui'; world particles (workspace): sp 'w' with x, y, z in studs.
const FXK = {
  sparkles(S, x, y, n, col, o = {}) { S.fx.burst(Math.round(n * VX()), Object.assign({ k: 'spark', sp: 'ui', x, y, size: 4, col: C(col), life: 0.7, ay: 40, drag: 2.5, layer: 'front' }, o), o.spread || 1.2); },
  dust(S, x, y, n, o = {}) { for (let i = 0; i < Math.round(n * VX()); i++) S.fx.add(Object.assign({ k: 'dust', sp: 'ui', x: x + (S.R() - 0.5) * 30, y, vx: (S.R() - 0.5) * 70, vy: -12 - S.R() * 16, size: 4 + S.R() * 4, grow: 1.2, col: [255, 255, 255], a: 0.8, life: 0.55, drag: 3, layer: 'front' }, o)); },
  wDust(S, x, z, n, o = {}) { for (let i = 0; i < Math.round(n * VX()); i++) S.fx.add(Object.assign({ k: 'dust', sp: 'w', x: x + (S.R() - 0.5) * 0.8, y: 0.15, z: z + (S.R() - 0.5) * 0.8, vx: (S.R() - 0.5) * 1.6, vy: 0.6 + S.R() * 0.6, vz: (S.R() - 0.5) * 1.6, size: 5, grow: 1.4, col: [235, 230, 210], a: 0.7, life: 0.6, drag: 3 }, o)); },
  ring(S, x, y, col, o = {}) { S.fx.add(Object.assign({ k: 'ring', sp: 'ui', x, y, size: 10, grow: 5, col: C(col), a: 0.9 * Math.min(1, VX()), life: 0.5, layer: 'front' }, o)); },
  wRing(S, x, z, col, o = {}) { S.fx.add(Object.assign({ k: 'ring', sp: 'w', x, y: 0.05, z, size: 0.6, grow: 9, col: C(col), a: 0.9 * Math.min(1, VX()), life: 0.6 }, o)); },
  motes(S, x, y, w, h, col, o = {}) { if (S.R() < 0.08 * VX()) S.fx.add(Object.assign({ k: 'mote', sp: 'ui', x: x + S.R() * w, y: y + h, vy: -14 - S.R() * 10, vx: (S.R() - 0.5) * 6, size: 2.5 + S.R() * 2, col: C(col), a: 0.8, life: 2.2, layer: 'back' }, o)); },
  zz(S, x, y, o = {}) { S.fx.add(Object.assign({ k: 'z', sp: 'ui', x, y, vx: 6, vy: -16, size: 4, grow: 1.4, col: [235, 245, 255], a: 0.95, life: 1.8, layer: 'front' }, o)); },
};
function bang(g, x, y, s, a) { // the "!" pop above a head (BillboardGui in the world)
  if (a <= 0.01) return;
  g.save(); g.globalAlpha = a; g.translate(x, y); g.scale(s, s);
  rr(g, -9, -16, 18, 22, 6); g.fillStyle = '#ffffff'; g.fill(); g.strokeStyle = '#10243a'; g.lineWidth = 2.5; g.stroke();
  txt(g, '!', 0, -5, 16, ['#ffd23f', '#ff8a1e'], { sw: 0.2 });
  g.restore();
}
function heart(g, x, y, s, col, a) {
  if (a <= 0.01) return;
  g.save(); g.globalAlpha = a; g.translate(x, y); g.scale(s, s); g.beginPath();
  g.moveTo(0, 4); g.bezierCurveTo(-8, -2, -5, -9, 0, -4); g.bezierCurveTo(5, -9, 8, -2, 0, 4); g.closePath();
  g.fillStyle = col; g.fill(); g.strokeStyle = '#3a0d1c'; g.lineWidth = 1.2; g.stroke(); g.restore();
}
