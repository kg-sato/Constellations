// ---------------------------------------------------------------------------------------------- scene: the pen
// scenes/pen.js: one plot's pen in the hub, seen from the player's side of the front fence. The subject pet lives a
// day in a few seconds; neighbours react to it; the player walks the path outside the fence. CFG: { tier, pets, motifs }
const SEL = () => CFG.pets.find((o) => o[0] === P.pet) || CFG.pets[0];
const MOTIF = () => (CFG.motifs ? (CFG.motifs.includes(P.motif) ? P.motif : CFG.motifs[0]) : null);
const ACC = { Sacred: 'halo', Divine: 'halo', Celestial: 'star', Eternal: 'ring', Cosmic: 'planet', Supreme: 'crown' };
const MCOL = { Sacred: '#ffe7a0', Divine: '#ffb347', Celestial: '#aab4ff', Eternal: '#ff7a88', Cosmic: '#f05aff', Supreme: '#ffffff' };
const NEST = [-8, -8];
const CT0 = { x: 0, z: -3, yaw: 18, pitch: 27, dist: 24, rate: 2.6 };

function penCam(S) {
  const v = S.v;
  return cam({ x: v.x + v.shx, y: 1.4 + v.shy, z: v.z, yaw: v.yaw, pitch: v.pitch, dist: v.dist, f: 540, cx: 320, cy: 196 });
}
const hd = (a) => [a.x, a.H * 0.8 + a.y, a.z];
const plHead = (S) => [S.pl.x, 5.4, S.pl.z];
const dist2 = (a, b) => Math.hypot(a.x - b.x, a.z - b.z);
// world-space effects
const W_ = {
  sparks(S, x, y, z, n, col, o = {}) { for (let i = 0; i < Math.round(n * VX()); i++) S.fx.add(Object.assign({ k: 'spark', sp: 'w', x, y, z, vx: (S.R() - 0.5) * 5, vy: 1 + S.R() * 3, vz: (S.R() - 0.5) * 5, ay: -4, drag: 1.5, size: 5, col: C(col), life: 0.8 }, o)); },
  motes(S, x, y, z, col, o = {}) { S.fx.add(Object.assign({ k: 'mote', sp: 'w', x: x + (S.R() - 0.5) * 1.6, y: y + S.R() * 0.6, z: z + (S.R() - 0.5) * 1.6, vy: 0.8 + S.R() * 0.6, vx: (S.R() - 0.5) * 0.4, size: 3, col: C(col), a: 0.8, life: 1.6 }, o)); },
  print(S, q, col) { S.fx.add({ k: 'print', sp: 'w', x: q[0], y: 0.03, z: q[2], size: 0.34, col: C(col), a: 0.75 * Math.min(1, VX()), life: 1.6, layer: 'ground' }); },
};

// neighbours: a small brain each (idle, look at something, flinch, avoid)
function npcStep(S, a) {
  const b = a.brain;
  if (b.look) V.look(a, b.look, { speed: b.lookSpeed || 1.4, body: b.body || 0 });
  if (b.peck) { const k = Math.max(0, Math.sin(S.t * 2.2 + a.bph * 0.3)); a.d.hp = -30 * k; }
  if (b.sleep) V.sleep(a, { u: 1, s: 1, t: 1, on: true });
  if (b.bow) a.d.hp = -16;
  if (b.flinch > 0) { const k = b.flinch; a.d.sq = 1 - 0.16 * k; a.d.back = k; a.d.y = 0.35 * bump(1 - k); a.d.micro = 0; b.flinch = Math.max(0, k - S.dt * 2); }
  if (b.walk) { const w = b.walk, u = clamp((S.t - w.t0) / w.d); V.walk(a, w.pts, u, { keepHead: !!b.look }); if (u >= 1) b.walk = null; }
  if (b.wag) V.wag(a, b.wag, 4);
  if (b.blessed) { b.blessed = Math.max(0, b.blessed - S.dt * 0.4); if (S.R() < 0.3) W_.motes(S, a.x, 0.6, a.z, b.blessCol || [255, 230, 150]); }
}

const TIERS = {};
TIERS[1] = {
  init(S) {
    S.n.chick = S.add('chick', new Pet('chick', { x: 7.5, z: -9.5, yaw: -60, seed: 31 })); S.n.chick.brain = { peck: 1 };
    S.n.slime = S.add('slime', new Pet('slime', { x: -1.5, z: -9.8, yaw: 20, seed: 32 })); S.n.slime.brain = {};
    S.pet.moveTo(-6, -5, false); S.pet.faceT = 0.9; S.pl.moveTo(26, 8.6, false); S.pl.faceT = -PI / 2;
  },
  step(S) {
    const p = S.pet, k = S.k, ph = plHead(S), green = S.rar === 'Uncommon', ct = S.ct;
    ct.x = p.x; ct.z = p.z;
    if (k === 'wander') { V.walk(p, [[-6, -5], [-3, -2.5], [0, -3.5], [2.5, -5]], S.u, { keepHead: true }); p.d.hy = 22 * Math.sin(S.bt * 2.1); p.d.hp = -6; p.d.tp = 14; V.wag(p, 8, 1.6); }
    if (k === 'sniff') { V.sniff(p, win(S, 0, 1)); }
    if (k === 'notice' || k === 'run' || k === 'greet') walkPlayer(S, k === 'notice' ? [26, 13] : k === 'run' ? [13, 6.5] : [6.5, 6.5]);
    if (k === 'notice') { V.notice(p, win(S, 0, 1), ph, { body: 0.25 }); S.v.bang = S.u > 0.15 ? 1 : 0; ct.x = (p.x + S.pl.x) / 2; ct.z = (p.z + 8.6) / 2; ct.dist = 30; }
    if (k === 'run') {
      V.walk(p, [[2.5, -5], [3.4, -1], [4.6, 3.2]], S.u, { keepHead: true }); V.look(p, ph, { speed: 1.6 }); p.d.back = 0.6; p.d.tp = 20; V.wag(p, 18, 4);
      ct.x = (p.x + S.pl.x) / 2; ct.z = (p.z + 8.6) / 2; ct.dist = 24; ct.yaw = 40; S.v.bang = S.u < 0.3 ? 1 : 0;
    }
    if (k === 'greet') {
      p.moveTo(4.6, 3.2, false); p.faceT = 0.15; const W = win(S, 0, 1);
      if (legged(p)) p.d.rear = 0.62 * hold(W.u, 0.04, 0.85, 0.15); else V.hop(p, { u: (W.u * 2.2) % 1, s: 0.7, t: W.t, on: true }, 0.4);
      V.look(p, ph, { speed: 1.5 }); V.wag(p, 30, 5); p.d.perk = 1; S.pl.d.leg.ArmR = 160 * hold(W.u, 0.15, 0.85) + 20 * Math.sin(S.t * 12); S.pl.lookAt([p.x, 2, p.z]);
      if (W.x(0.3) || W.x(0.62)) S.hearts.push({ x: p.x, y: p.H + 0.6, z: p.z, t: S.t });
      if (green && W.x(0.35)) W_.sparks(S, p.x, p.H, p.z, 7, '#7dff6a');
      ct.x = 5.4; ct.z = 5.8; ct.dist = 15; ct.pitch = 14; ct.yaw = 64;
    }
    if (k === 'back') { V.walk(p, [[4.6, 3.2], [2, 0], [-3, -4]], S.u, { keepHead: true }); V.look(p, ph, { speed: 1.4 }); p.d.tp = 12; S.pl.moveTo(6.5 - S.u * 3, 8.6, false); }
    if (k === 'groom') {
      p.moveTo(-3, -4, false); const W = win(S, 0, 1), s = hold(W.u, 0.05, 0.92, 0.15);
      V.sit(p, s); if (legged(p)) { p.d.leg.FL = 55 * s; p.d.leg.kFL = 40 * s; }
      p.d.hp = -30 * s; p.d.hy = 14 * s; p.d.hpAdd = 6 * Math.sin(W.t * 5 * TAU) * s; p.d.lid = 0.5 * s; p.d.micro = 0;
      if (p.fam === 'bird') { p.d.hy = 70 * s; p.d.wl = 30 * s; }
      ct.dist = 15; ct.pitch = 24;
    }
    if (k === 'sleep') {
      const W = win(S, 0, 1);
      if (W.u < 0.3) V.walk(p, [[-3, -4], [-6, -6.4], [-7.6, -7.4]], W.u / 0.3, { keepHead: false });
      else { p.moveTo(-7.6, -7.4, false); p.faceT = -2.13 + 8.76 * EZ.io(span(W.u, 0.3, 0.6)); } // 1.4 turns, ends facing the path
      if (W.u > 0.56) V.sleep(p, win(S, 0.56, 1), { side: 30 });
      if (W.u > 0.6 && Math.floor(S.t / 0.8) !== Math.floor((S.t - S.dt) / 0.8)) S.zs.push({ x: p.x + 0.4, y: p.H * 0.7, z: p.z, t: S.t });
      ct.x = -7; ct.z = -6.5; ct.dist = 14; ct.pitch = 33;
    }
  },
};

TIERS[2] = {
  init(S) {
    const f = S.n.fox = S.add('fox', new Pet('fox', { x: 3.5, z: -6.5, yaw: -100, seed: 41 })); f.brain = { wag: 10 };
    S.n.chick = S.add('chick', new Pet('chick', { x: 9, z: -9, yaw: -40, seed: 42 })); S.n.chick.brain = { peck: 1 };
    S.pet.moveTo(-7, -4, false); S.pet.faceT = 1.2; S.pl.moveTo(26, 8.6, false); S.pl.faceT = -PI / 2;
  },
  step(S) {
    const p = S.pet, f = S.n.fox, k = S.k, ph = plHead(S), col = RAR[S.rar].c, ct = S.ct;
    ct.x = (p.x + f.x) / 2; ct.z = (p.z + f.z) / 2; ct.dist = 22;
    if (k === 'fidget') {
      const u = S.u, a = span(u, 0, 0.42), b = span(u, 0.58, 1);
      if (u < 0.42) V.walk(p, [[-7, -4], [-4.5, -2.5]], a, { keepHead: true }); else if (u > 0.58) V.walk(p, [[-4.5, -2.5], [-1.5, -4]], b, { keepHead: true });
      else { p.moveTo(-4.5, -2.5, false); if (p.fam !== 'swim') V.shake(p, win(S, 0.42, 0.58), 10, 9); }
      p.d.hy = 30 * Math.sin(S.bt * 2.6); p.d.tp = 18; V.wag(p, 12, 2.4); p.d.sq = 1 + 0.03 * Math.sin(S.bt * 14);
    }
    if (k === 'spot') { V.notice(p, win(S, 0, 1), hd(f), { body: 0.5 }); f.brain.look = hd(p); }
    if (k === 'bow') { p.faceTo(f.x, f.z); V.playBow(p, win(S, 0, 1)); V.look(p, hd(f), { speed: 2 }); f.faceTo(p.x, p.z); if (S.u > 0.25) V.playBow(f, win(S, 0.25, 1)); f.brain.look = hd(p); }
    if (k === 'chase') {
      const loop = [[3.5, -6.5], [1, -8.6], [-2.5, -7], [-2.6, -3.4], [1, -1.6], [4.6, -2.6], [5, -5.2]];
      f.brain.look = null; V.walk(f, loop, clamp(S.u * 1.05)); V.walk(p, [[-1.5, -4]].concat(loop), clamp(S.u * 1.08 - 0.1), { keepHead: true }); V.look(p, hd(f), { speed: 2 });
      V.wag(p, 24, 5); V.wag(f, 24, 5); p.d.back = 0.5; f.d.back = 0.5; ct.x = 2; ct.z = -5; ct.dist = 25;
    }
    if (k === 'tumble') {
      const W = win(S, 0, 0.8); V.tumble(p, W); V.tumble(f, win(S, 0.08, 0.88));
      if (W.x(0.12)) { W_.sparks(S, (p.x + f.x) / 2, 1.2, (p.z + f.z) / 2, 9, css(col)); S.fx.add({ k: 'ring', sp: 'w', x: (p.x + f.x) / 2, y: 0.05, z: (p.z + f.z) / 2, size: 0.5, grow: 6, col, a: 0.9, life: 0.5, layer: 'ground' }); }
      ct.dist = 17;
    }
    if (k === 'trick' || k === 'proud') walkPlayer(S, k === 'trick' ? [16, 3] : [3, 3]);
    if (k === 'trick') {
      const W = win(S, 0.1, 1); p.faceTo(p.x + 3, p.z + 8); V.look(p, ph, { speed: 2 });
      const air = V.spinHop(p, W, 1.1); if (air) p.trail('t', p.rig.by.TailTip ? 'TailTip' : 'Tail', [0, 0, 0], col, 0.4, 5);
      if (W.x(0.55)) W_.sparks(S, p.x, p.H + 0.5, p.z, 8, css(col));
      if (W.x(0.8)) { S.fx.add({ k: 'ring', sp: 'w', x: p.x, y: 0.05, z: p.z, size: 0.5, grow: 6, col, a: 0.9, life: 0.55, layer: 'ground' }); FXK.wDust(S, p.x, p.z, 6); }
      f.brain.look = hd(p); ct.x = p.x + 2; ct.z = p.z + 3; ct.dist = 20;
    }
    if (k === 'proud') { V.look(p, ph, { speed: 1.4 }); p.d.tilt = 12; V.wag(p, 20, 3); S.pl.d.leg.ArmL = S.pl.d.leg.ArmR = 70 + 20 * Math.sin(S.t * 16); S.pl.lookAt(hd(p)); ct.x = p.x + 2; ct.z = p.z + 4; ct.dist = 19; }
    if (k === 'nap') {
      const W = win(S, 0, 1);
      if (W.u < 0.3) { V.walk(p, [[p.x, p.z], [f.x - 1.4, f.z + 0.6]], W.u / 0.3); }
      V.sleep(f, win(S, 0, 0.5), { side: -20 }); if (W.u > 0.3) V.sleep(p, win(S, 0.3, 0.8), { side: 40 });
      if (W.u > 0.5 && Math.floor(S.t / 0.9) !== Math.floor((S.t - S.dt) / 0.9)) S.zs.push({ x: (p.x + f.x) / 2, y: 2.2, z: (p.z + f.z) / 2, t: S.t });
      ct.x = f.x; ct.z = f.z; ct.dist = 14; ct.pitch = 32;
    }
  },
};

TIERS[3] = {
  init(S) {
    S.rock = [6, -7];
    S.n.chick = S.add('chick', new Pet('chick', { x: -8, z: -3, yaw: 120, seed: 51 })); S.n.chick.brain = { peck: 1 };
    S.n.fox = S.add('fox', new Pet('fox', { x: -6, z: 1.5, yaw: 140, seed: 52 })); S.n.fox.brain = {};
    S.n.puppy = S.add('puppy', new Pet('puppy', { x: -5.5, z: -9.6, yaw: 60, seed: 53 })); S.n.puppy.brain = {};
    S.pet.moveTo(-1, -8.5, false); S.pet.faceT = 1.6;
  },
  step(S) {
    const p = S.pet, k = S.k, col = RAR[S.rar].c, ct = S.ct, R = S.rock, RY = 1.5;
    ct.x = p.x; ct.z = p.z; p.d.breathT = 4;
    const watchers = ['chick', 'fox', 'puppy'].map((n) => S.n[n]);
    if (k === 'patrol') {
      V.walk(p, [[-1, -8.5], [2, -8], [4.3, -7]], S.u, { keepHead: true }); p.d.hy = 18 * Math.sin(S.bt * 1.3); p.d.tp = 6; p.d.br = 3 * Math.sin(p.gph * TAU);
      while (p.plants.length) W_.print(S, p.plants.shift(), col);
      if (S.R() < 0.25) W_.motes(S, p.x, 0.3, p.z, col);
    }
    if (k === 'perch') { const W = win(S, 0.05, 0.85); const x = lerp(4.3, R[0], EZ.io(W.u)), z = lerp(-7, R[1], EZ.io(W.u)); p.moveTo(x, z, false); V.hop(p, W, 1.6); p.d.y += RY * EZ.io(span(W.u, 0.2, 0.8)); }
    if (k !== 'patrol' && k !== 'perch' && k !== 'leap' && k !== 'land' && k !== 'proud' && k !== 'sleep') { p.moveTo(R[0], R[1], false); p.d.y = RY; }
    if (k === 'pose') { p.faceT = -0.9; V.proud(p, hold(S.u, 0, 1.2, 0.25), -25); p.d.wing = 18; ct.dist = 18; ct.z = R[1] + 2; if (S.R() < 0.3) W_.motes(S, p.x - 2, 2.5, p.z + 1, [255, 255, 255], { vx: -2.5, life: 1 }); }
    if (k === 'windup') {
      p.faceT = -0.9; const w = sm(S.u / 0.6); p.d.sq = 1 - 0.14 * w; p.d.bp = 8 * w; p.d.hp = -10 * w; p.d.wing = -34 * w; p.d.ty = 24 * Math.sin(S.bt * 10) * w; p.d.back = 0.6 * w;
      for (const a of watchers) { a.brain.look = hd(p); a.brain.lookSpeed = 1.2; }
      ct.dist = 21;
    }
    if (k === 'leap') {
      const W = win(S, 0, 1), x = lerp(R[0], 0, EZ.io(W.u)), z = lerp(R[1], -2, EZ.io(W.u));
      p.moveTo(x, z, false); p.faceT = Math.atan2(-R[0], -2 - R[1]);
      p.d.y = lerp(RY, 0, W.u) + 3.6 * bump(W.u); p.d.flap = 50; p.d.flapHz = 5; p.d.wing = 10; p.d.back = 0.8; p.d.tp = 25; p.d.micro = 0;
      if (p.rig.by.WingL) { p.trail('wl', 'WingSpikeL2', [0, 0, 0], col, 0.45, 6); p.trail('wr', 'WingSpikeR2', [0, 0, 0], col, 0.45, 6); } else p.trail('t', 'Tail', [0, 0, -0.6], col, 0.45, 6);
      if (S.R() < 0.4) W_.sparks(S, p.x, p.y + 1.5, p.z, 1, '#9fe8ff', { k: 'bolt', life: 0.25, size: 6 });
      for (const a of watchers) a.brain.look = hd(p);
      ct.x = p.x * 0.5 + 1; ct.z = p.z * 0.5 - 2; ct.dist = 24;
    }
    if (k === 'land') {
      p.moveTo(0, -2, false); const W = win(S, 0, 1); p.d.sq = W.u < 0.25 ? 0.78 : 1; p.d.wing = -10;
      if (W.x(0.02)) {
        S.v.shk = 1; S.fx.add({ k: 'ring', sp: 'w', x: 0, y: 0.05, z: -2, size: 0.8, grow: 12, col, a: 1, life: 0.7, layer: 'ground' }); S.fx.add({ k: 'ring', sp: 'w', x: 0, y: 0.05, z: -2, size: 0.5, grow: 7, col: [255, 255, 255], a: 0.8, life: 0.45, layer: 'ground' }); FXK.wDust(S, 0, -2, 12);
        for (const a of watchers) a.brain.flinch = 1;
      }
      ct.x = 0; ct.z = 0; ct.dist = 22;
    }
    if (k === 'proud') { p.moveTo(0, -2, false); p.faceT = 0.4; V.proud(p, hold(S.u, 0, 1.2, 0.2), 20); S.v.hl = hold(S.u, 0, 1.2, 0.2); for (const a of watchers) { a.brain.look = hd(p); a.brain.lookSpeed = 1; } ct.x = 0; ct.z = 0; ct.dist = 17; }
    if (k === 'sleep') {
      p.moveTo(0, -2, false); V.sleep(p, win(S, 0, 0.7), { side: 30 }); p.d.fold = sm(S.u / 0.4); p.d.wing = 0;
      if (S.R() < 0.3 * VX()) W_.motes(S, p.x, 0.5, p.z, [255, 140, 60], { vy: 0.7, size: 2.5 });
      if (S.u > 0.5 && Math.floor(S.t / 0.9) !== Math.floor((S.t - S.dt) / 0.9)) S.zs.push({ x: p.x + 0.5, y: 2.6, z: p.z, t: S.t });
      for (const a of watchers) a.brain.look = null;
      ct.x = 0; ct.z = -1; ct.dist = 15; ct.pitch = 32;
    }
    if (k === 'patrol' || k === 'perch' || k === 'pose') for (const a of watchers) a.brain.look = null;
  },
};

TIERS[4] = {
  init(S) {
    S.n.chick = S.add('chick', new Pet('chick', { x: -4.8, z: -4.0, yaw: 90, seed: 61 })); S.n.chick.brain = { peck: 1 };
    S.n.fox = S.add('fox', new Pet('fox', { x: -8, z: -1, yaw: 120, seed: 62 })); S.n.fox.brain = {};
    S.n.slime = S.add('slime', new Pet('slime', { x: 8, z: -6, yaw: -40, seed: 63 })); S.n.slime.brain = {};
    S.pet.moveTo(-7, -5, false); S.pet.faceT = 1.4; S.pl.moveTo(26, 8.6, false); S.pl.faceT = -PI / 2;
  },
  step(S) {
    const p = S.pet, k = S.k, m = S.motif, col = C(MCOL[m] || '#ffe7a0'), ct = S.ct, ch = S.n.chick, ph = plHead(S);
    ct.x = p.x; ct.z = p.z; p.d.breathT = 4.4; p.d.aSpin = m === 'Cosmic' ? 0 : 22; p.d.orbit = 40;
    const hov = 0.25 / p.H;
    V.levitate(p, hov);
    if (S.R() < 0.12 * VX()) W_.motes(S, p.x, 0.4, p.z, col);
    if (k === 'stroll') { V.walk(p, [[-7, -5], [-3.5, -6], [0, -4.6]], S.u, { keepHead: true }); p.d.hy = 15 * Math.sin(S.bt * 1.4); }
    if (k === 'bless') {
      p.moveTo(0, -4.6, false); p.faceTo(ch.x, ch.z); V.look(p, hd(ch), { speed: 1.2 }); const W = win(S, 0, 1);
      p.d.aZ = 18 * hold(W.u, 0.1, 0.8); // the halo leans toward the chick before the blessing flows
      if (W.u > 0.3 && W.u < 0.72) S.v.beam = span(W.u, 0.3, 0.6);
      else S.v.beam = null;
      if (W.x(0.68)) { ch.brain.peck = 0; ch.brain.blessed = 1; ch.brain.blessCol = col; W_.sparks(S, ch.x, 1.6, ch.z, 8, css(col)); }
      if (W.u > 0.7) { V.happy(ch, win(S, 0.7, 1), 0.5); ch.brain.look = hd(p); }
      ct.x = -2.2; ct.z = -4; ct.dist = 15;
    }
    if (k !== 'bless') S.v.beam = null;
    if (k === 'notice' || k === 'levitate') walkPlayer(S, k === 'notice' ? [17, 7.5] : [7.5, 7.5]);
    if (k === 'notice') {
      p.moveTo(0, -4.6, false); const W = win(S, 0, 1);
      // the halo turns first: it tips toward the player 0.25 s before the head moves
      p.d.aX = 22 * hold(W.u, 0.02, 0.6, 0.1); p.d.aY = -0.15 * bump(span(W.u, 0, 0.4));
      if (W.u > 0.3) V.look(p, ph, { speed: 1.4, body: 0.35 });
      ct.x = 2; ct.z = 0; ct.dist = 22;
    }
    if (k === 'levitate') { p.moveTo(0, -4.6, false); p.faceTo(4, 8); V.levitate(p, lerp(hov, 1.6 / p.H, EZ.io(S.u))); V.look(p, ph, { speed: 0.8 }); S.v.shaft = EZ.out(S.u); ct.dist = 18; ct.z = -2; ct.x = 1; }
    if (k === 'show') {
      p.moveTo(0, -4.6, false); p.faceTo(4, 8); V.levitate(p, 1.6 / p.H); S.v.shaft = 1; V.look(p, ph, { speed: 0.8 });
      const W = win(S, 0.05, 0.9); p.d.aFlip = 360 * EZ.io(span(W.u, 0.05, 0.55)); p.d.aY = 0.6 * bump(span(W.u, 0, 0.55)); p.d.aSpin = 22 + 320 * bump(span(W.u, 0, 0.7)); p.d.orbit = 40 + 400 * bump(span(W.u, 0, 0.8));
      if (W.x(0.55)) { W_.sparks(S, p.x, p.y + p.H, p.z, 12, css(col)); S.fx.add({ k: 'ring', sp: 'w', x: p.x, y: 0.05, z: p.z, size: 0.6, grow: 9, col, a: 0.9, life: 0.7, layer: 'ground' }); }
      if (m === 'Eternal') p.echo = 1;
      ct.dist = 17; ct.z = -2; ct.x = 1;
    }
    if (k === 'descend') { p.moveTo(0, -4.6, false); V.levitate(p, lerp(1.6 / p.H, hov, EZ.io(S.u))); S.v.shaft = 1 - S.u; if (S.cross(0.9)) S.fx.add({ k: 'ring', sp: 'w', x: p.x, y: 0.05, z: p.z, size: 0.5, grow: 4, col, a: 0.8, life: 0.5, layer: 'ground' }); }
    if (k === 'regal') {
      p.moveTo(0, -4.6, false); V.sit(p, hold(S.u, 0, 1.2, 0.2)); p.d.hp = 12; p.d.lid = 0.3; V.look(p, ph, { speed: 0.8, dp: 8 });
      for (const a of [S.n.fox, S.n.slime, ch]) { a.brain.look = hd(p); a.brain.bow = S.u > 0.4; }
      ct.dist = 18;
    }
    if (k === 'sleep') {
      p.moveTo(0, -4.6, false); V.sleep(p, win(S, 0, 0.7), { side: 20 }); p.d.aY = -0.55 * sm(S.u / 0.5); S.v.dimAcc = sm(S.u / 0.5);
      for (const a of [S.n.fox, S.n.slime, ch]) { a.brain.look = null; a.brain.bow = false; }
      if (S.u > 0.5 && Math.floor(S.t / 0.9) !== Math.floor((S.t - S.dt) / 0.9)) S.zs.push({ x: p.x + 0.5, y: 2.2, z: p.z, t: S.t });
      ct.dist = 14; ct.pitch = 32;
    }
  },
};

TIERS[5] = {
  init(S) {
    S.n.fox = S.add('fox', new Pet('fox', { x: 6, z: -10.2, yaw: -100, seed: 71 })); S.n.fox.brain = {};
    S.n.puppy = S.add('puppy', new Pet('puppy', { x: 9, z: -4, yaw: -130, seed: 72 })); S.n.puppy.brain = {};
    S.n.chick = S.add('chick', new Pet('chick', { x: -11, z: 0.5, yaw: 60, seed: 73 })); S.n.chick.brain = { peck: 1 };
    S.pet.moveTo(0, -9, false); S.pet.faceT = 0.2; S.pl.moveTo(32, 8.6, false); S.pl.faceT = -PI / 2;
  },
  step(S) {
    const p = S.pet, k = S.k, col = [40, 255, 230], ct = S.ct, ph = plHead(S);
    const others = [S.n.fox, S.n.puppy, S.n.chick];
    p.d.micro = 0.12; p.d.breath = 0.6; p.d.tails = 0.4; S.v.glowUnder = 1;
    for (const a of others) { // neighbours keep their distance and watch it nervously
      const d = dist2(a, p);
      if (d < 11) { a.brain.look = hd(p); a.d.back = 0.7; }
      else if (k !== 'setpiece') a.brain.look = null;
    }
    if (k === 'still') { p.moveTo(0, -9, false); p.faceT = 0.2; p.d.hy = 0; p.d.hp = -4; p.d.look = 0.5; ct.x = 0; ct.z = -6; ct.dist = 22; S.pl.moveTo(32, 8.6, false); }
    if (k === 'far') { p.moveTo(0, -9, false); walkPlayer(S, [32, 27]); V.look(p, ph, { speed: 0.45 }); p.d.tails = 0; ct.x = 13; ct.z = -1; ct.dist = 40; ct.yaw = 22; ct.rate = 5; }
    if (k === 'blink') {
      walkPlayer(S, [27, 18]);
      const W = win(S, 0, 1), spots = [[0, -9], [1, -4.5], [2, 0.5]], i = W.u < 0.5 ? 0 : 1, w = (W.u % 0.5) / 0.5;
      const a = spots[i], b = spots[i + 1], out = span(w, 0.35, 0.5), back = span(w, 0.5, 0.65);
      if (w < 0.5) p.moveTo(a[0], a[1], false); else p.moveTo(b[0], b[1], false);
      p.d.sx = w < 0.5 ? 1 - 0.9 * out : 0.1 + 0.9 * back; p.d.sq = w < 0.5 ? 1 + 0.3 * out : 1.3 - 0.3 * back; p.d.alpha = w < 0.5 ? 1 - out : back;
      V.look(p, ph, { speed: 1 }); p.faceTo(S.pl.x, S.pl.z);
      if (W.x(0.2) || W.x(0.7)) S.ghosts.push({ x: p.x, z: p.z, face: p.sp.face.x, t: S.t, mats: p.rig.parts.map((q) => p.B[q.id]) });
      ct.x = 2; ct.z = -2; ct.dist = 25;
    }
    if (k === 'shadow') {
      const W = win(S, 0, 1), px = lerp(18, -4, W.u);
      S.pl.moveTo(px, 8.6, true); S.pl.d.leg.ArmL = 0;
      V.walk(p, [[2, 0.5], [px - 1, 3.2]], Math.min(1, W.u * 1.4), { keepHead: true }); if (W.u > 0.7) p.moveTo(px - 1, 3.2, false);
      V.look(p, ph, { speed: 1.2 }); ct.x = px - 1; ct.z = 5.9; ct.dist = 19; ct.pitch = 16; ct.yaw = -35;
    }
    if (k === 'slowblink') { p.moveTo(-5, 3.2, false); p.faceTo(-4, 8.6); S.pl.moveTo(-4, 8.6, false); S.pl.faceT = PI; V.look(p, ph, { speed: 1 }); V.slowBlink(p, win(S, 0.1, 0.9)); ct.x = -5; ct.z = 4.5; ct.dist = 12; ct.pitch = 12; ct.yaw = -28; }
    if (k === 'setpiece') {
      p.moveTo(-5, 3.2, false); S.pl.moveTo(-4, 8.6, false); const W = win(S, 0, 1), d = hold(W.u, 0.08, 0.9, 0.18);
      S.v.dome = d; p.d.tails = 0.4 + 0.6 * d; p.d.y = 0.5 * d; p.d.lid = 0; V.look(p, ph, { speed: 1 }); S.v.eyeGlow = d;
      if (S.R() < 0.5 * VX() * d) { const a = S.R() * TAU; S.fx.add({ k: 'mote', sp: 'w', x: p.x + Math.cos(a) * 3, y: 0.3 + S.R() * 3, z: p.z + Math.sin(a) * 3, vx: -Math.sin(a) * 1.5, vz: Math.cos(a) * 1.5, vy: 0.4, size: 3, col, a: 0.9, life: 1.2 }); }
      for (const a of others) a.brain.look = hd(p);
      ct.x = -5; ct.z = 4; ct.dist = 15; ct.pitch = 14; ct.yaw = -28;
    }
    if (k === 'home') { V.walk(p, [[-5, 3.2], [-7, -2], [-7.6, -7.2]], S.u, { keepHead: true }); V.look(p, ph, { speed: 1 }); walkPlayer(S, [-4, 4], 8.6, true); ct.x = -6; ct.z = -2; ct.dist = 22; }
    if (k === 'sleep') {
      p.moveTo(-7.6, -7.2, false); p.faceT = 0.9; walkPlayer(S, [4, 14], 8.6, true);
      V.sleep(p, win(S, 0, 0.6), { oneEye: true, side: 10 }); p.d.hy = clamp(p.aim(ph)[0], -40, 40) * 0.6; // the open eye follows you out
      ct.x = -6.5; ct.z = -6; ct.dist = 13; ct.pitch = 28;
    }
  },
};

function walkPlayer(S, xs, z = 8.6, faceRight) {
  const x = lerp(xs[0], xs[1], S.u);
  S.pl.moveTo(x, z, true);
  if (faceRight !== undefined && xs[0] === xs[1]) S.pl.faceT = faceRight ? PI / 2 : -PI / 2;
}

// ---- the scene
const SCENE = {
  init(S) {
    const sel = SEL(), motif = MOTIF(), opt = Object.assign({ seed: 5 }, sel[3] || {});
    if (motif) { opt.acc = ACC[motif]; opt.rar = motif; }
    S.rar = motif || sel[2]; S.motif = motif;
    S.n = {}; S.hearts = []; S.zs = []; S.ghosts = [];
    S.pet = S.add('pet', new Pet(sel[1], opt));
    S.pl = S.add('player', new Pet('player', { x: 26, z: 8.6, seed: 9 }));
    S.props = penProps((pr) => { nest(pr, NEST[0], NEST[1]); if (CFG.tier === 3) { pr.box('Rock', [6, 0.7, -7], [2.6, 1.4, 2.4], '#9aa0ae'); pr.box('Rock2', [6.4, 1.2, -7.3], [1.6, 0.6, 1.4], '#b3b8c4'); } });
    TIERS[CFG.tier].init(S);
    for (const a of S.actors) a.home = a.faceT;
    S.ct = Object.assign({}, CT0); for (const k in CT0) S.v[k] = CT0[k];
    S.v.x = S.pet.x; S.v.z = S.pet.z; S.v.shx = 0; S.v.shy = 0; S.v.shk = 0;
    S.cam = penCam(S); S.cams.main = S.cam;
  },
  step(S) {
    S.ct = Object.assign({}, CT0); S.v.hl = 0;
    TIERS[CFG.tier].step(S);
    for (const a of S.actors) if (a.brain) npcStep(S, a);
    const t = S.ct, r = t.rate;
    for (const k of ['x', 'z', 'yaw', 'pitch', 'dist']) ease(S, k, t[k], r);
    S.v.shk = Math.max(0, S.v.shk - S.dt * 3); S.v.shx = Math.sin(S.t * 61) * S.v.shk * 0.25; S.v.shy = Math.cos(S.t * 53) * S.v.shk * 0.2;
    S.cam = penCam(S); S.cams.main = S.cam;
    S.hearts = S.hearts.filter((h) => S.t - h.t < 1.2); S.zs = S.zs.filter((h) => S.t - h.t < 2.2); S.ghosts = S.ghosts.filter((h) => S.t - h.t < 0.7);
  },
  draw(g, S, thumb) {
    const c = S.cam, p = S.pet, rc = RAR[S.rar].c;
    penBack(g, c);
    // ground layer: rarity discs (as built: the pen's ring part follows each pet), glow under the Secret, footprints, rings
    for (const a of S.actors) { if (a.fam === 'player') continue; const rar = a === p ? S.rar : (a.rig.o.rar || 'Common'); groundRing(g, c, a.x, a.z, 1.5 * Math.max(0.8, a.rig.parts[0].s[0] / 1.8), RAR[rar].c, 0.28, 0, true); }
    if (S.v.glowUnder) { g.save(); g.globalCompositeOperation = 'lighter'; groundRing(g, c, p.x, p.z, 2.4, [20, 160, 150], 0.25 * VX(), 0, true); g.restore(); }
    S.fx.draw(g, c, 'ground', 'w', VX());
    for (const a of S.actors) shadow(g, c, a);
    // ghosts left by blink-steps (afterimages: a faded clone, WORLD)
    for (const gh of S.ghosts) { const fd = 1 - (S.t - gh.t) / 0.7; const faces = []; collect(faces, p, c, { mats: gh.mats, alpha: 0.45 * fd, tint: [40, 255, 230], tintK: 0.7 }); g.save(); g.globalCompositeOperation = 'lighter'; paint(g, faces, {}); g.restore(); }
    if (p.hist.length && S.motif === 'Eternal') for (const b of [6, 12, 18]) renderEcho(g, c, p, b, 0.22 * VX(), [255, 120, 130]);
    if (S.v.hl) { const faces = []; collect(faces, p, c, {}); paint(g, faces, { ink: 0.6, rim: rc, rimA: 0.9 * S.v.hl, rimW: 5 }); }
    render(g, c, S.actors.concat([S.props]), { tint: S.v.eyeGlow ? null : null });
    for (const a of S.actors) partGlows(g, c, a, a === p ? 0.8 * (1 - 0.6 * (S.v.dimAcc || 0)) : 0.8);
    if (S.v.eyeGlow) for (const id of ['EyeL', 'EyeR']) { const q = p.at(c, id); if (q) { g.save(); g.globalCompositeOperation = 'lighter'; glowDot(g, q[0], q[1], 14, [40, 255, 230], 0.9 * S.v.eyeGlow); g.restore(); } }
    if (S.v.dome) { // this client only: ColorCorrection + a dark teal sphere; the Secret pet stays lit
      const q = proj(c, [p.x, 1.5, p.z]), d = S.v.dome * Math.min(1, VX());
      g.save(); g.globalAlpha = 0.8 * d; const gr = g.createRadialGradient(q[0], q[1], 20, q[0], q[1], 300); gr.addColorStop(0, 'rgba(0,60,66,0.35)'); gr.addColorStop(0.5, 'rgba(0,40,48,0.8)'); gr.addColorStop(1, 'rgba(0,14,18,0.97)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore();
      render(g, c, [p], { rim: [40, 255, 230], rimA: 0.9 * d, rimW: 4 });
    }
    drawTrails(g, c, p, VX());
    if (S.v.shaft) { const top = proj(c, [p.x, 14, p.z]), bot = proj(c, [p.x, 0, p.z]); g.save(); g.globalCompositeOperation = 'lighter'; const gr = g.createLinearGradient(0, top[1], 0, bot[1]); gr.addColorStop(0, 'rgba(255,248,220,0)'); gr.addColorStop(1, css([255, 248, 220], 0.35 * S.v.shaft * VX())); g.fillStyle = gr; g.beginPath(); g.moveTo(top[0] - 18, top[1]); g.lineTo(top[0] + 18, top[1]); g.lineTo(bot[0] + 46, bot[1]); g.lineTo(bot[0] - 46, bot[1]); g.closePath(); g.fill(); g.restore(); }
    if (S.v.beam) { // a Beam from the accessory to the blessed pet: an arc that grows toward it
      const a = p.world(p.B.Acc ? 'Acc' : 'Head'), b = hd(S.n.chick), u = S.v.beam, col = C(MCOL[S.motif] || '#ffe7a0');
      const mid = [(a[0] + b[0]) / 2, Math.max(a[1], b[1]) + 1.6, (a[2] + b[2]) / 2], pts = [];
      for (let i = 0; i <= 18; i++) { const t = (i / 18) * u, q = (x, y2, z2) => (1 - t) * (1 - t) * x + 2 * (1 - t) * t * y2 + t * t * z2; pts.push(proj(c, [q(a[0], mid[0], b[0]), q(a[1], mid[1], b[1]), q(a[2], mid[2], b[2])])); }
      g.save(); g.globalCompositeOperation = 'lighter'; g.lineCap = 'round';
      for (const [w, al, dash] of [[9, 0.22, null], [3.5, 0.95, [7, 5]]]) { g.strokeStyle = css(w > 5 ? col : [255, 255, 240], al * Math.min(1, VX())); g.lineWidth = w; g.setLineDash(dash || []); g.lineDashOffset = -S.t * 70; g.beginPath(); pts.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.stroke(); }
      const tip = pts[pts.length - 1]; glowDot(g, tip[0], tip[1], 10, col, 0.9); g.restore();
    }
    S.fx.draw(g, c, 'front', 'w', VX());
    // BillboardGuis over heads: "!", hearts, z's
    if (S.v.bang) { const q = proj(c, [p.x, p.H + 1.2 + p.y, p.z]); bang(g, q[0], q[1], 1.1, 1); }
    for (const h of S.hearts) { const u = (S.t - h.t) / 1.2, q = proj(c, [h.x, h.y + u * 1.4, h.z]); heart(g, q[0], q[1], 1.2 + u * 0.4, '#ff5a8a', 1 - u); }
    for (const z of S.zs) { const u = (S.t - z.t) / 2.2, q = proj(c, [z.x + u * 0.8, z.y + u * 1.8, z.z]); g.save(); g.globalAlpha = 1 - u; txt(g, 'z', q[0], q[1], 10 + u * 8, '#eaf6ff', { stroke: '#203050' }); g.restore(); }
    if (!thumb && on('layers')) penTags(g, S, c);
  },
};
function penTags(g, S, c) {
  const p = S.pet, q = proj(c, [p.x, p.H + p.y, p.z]);
  const lod = (() => { const d = Math.hypot(c.pos[0] - p.x, c.pos[2] - p.z); return d < 45 ? 'near: full rig + life layer, 60 Hz' : d < 90 ? 'mid: body, head, tail at 30 Hz' : 'far: body bob only'; })();
  tag(g, 'LOD', lod, 120, 20);
  tag(g, 'WORLD', 'pets, rings, particles, billboards', 500, 20);
}
