// ---------------------------------------------------------------------------------------------- scene: Pets menu
// scenes/menu.js: the Pets screen as built (TSR layout): grid tiles on the left are still pictures (one tile at a time
// plays a micro idle), the tilted 3D stat card on the right holds the live pet in a ViewportFrame that is larger than
// the card, so the pet can break the frame. CFG: { tier, pets: [[label, kind, rarity, opts]], others: [[kind, rarity]] }
const CARD = [250, 20, 208, 322];
const FEET = CARD[1] + CARD[3] * 0.585;
const VIEW = [CARD[0] - 18, CARD[1] - 16, CARD[2] + 36, CARD[3] * 0.66 + 16]; // the ViewportFrame: wider and taller than the art
const GRID = { x: 22, y: 66, w: 86, gap: 8, cols: 2 };
const SEL = () => CFG.pets.find((o) => o[0] === P.pet) || CFG.pets[0];
const MOTIF = () => (CFG.motifs ? (CFG.motifs.includes(P.motif) ? P.motif : CFG.motifs[0]) : null);
const ACC = { Sacred: 'halo', Divine: 'halo', Celestial: 'star', Eternal: 'ring', Cosmic: 'planet', Supreme: 'crown' };
const MCOL = { Sacred: '#ffe7a0', Divine: '#ffb347', Celestial: '#aab4ff', Eternal: '#ff7a88', Cosmic: '#f05aff', Supreme: '#ffffff' };

function tileRect(i) { const c = i % GRID.cols, r = Math.floor(i / GRID.cols); return [GRID.x + c * (GRID.w + GRID.gap), GRID.y + r * (GRID.w + GRID.gap), GRID.w, GRID.w]; }
function tileCam(a, r) { return fitCam({ x: 0, y: a.H * 0.48, z: 0, yaw: 28, pitch: 10, dist: 16, px: r[3] * 0.6, h: a.H, cx: r[0] + r[2] / 2, cy: r[1] + r[3] * 0.53 }); }
// the live card camera: eased push-in (zoom), tilt (pitch), pan (yaw, tx, ty) set per beat by the tier script
function vpCam(S, p) {
  const v = S.v, hpx = CARD[3] * 0.45 * v.zoom, dist = 16, H0 = p.H;
  return cam({ x: v.tx, y: H0 * 0.5 + v.ty, z: 0, yaw: 28 + v.yaw, pitch: 9 + v.pitch, dist, f: hpx * dist / H0, cx: CARD[0] + CARD[2] / 2 + v.sx + v.shx, cy: FEET - hpx / 2 + v.sy + v.shy });
}
function camEase(S) {
  const t = S.ct, r = S.ct.rate || 5;
  for (const k of ['zoom', 'tx', 'ty', 'yaw', 'pitch', 'sx', 'sy']) ease(S, k, t[k], r);
  S.v.shk = Math.max(0, (S.v.shk || 0) - S.dt * 9);
  S.v.shx = Math.sin(S.t * 71) * S.v.shk * 3; S.v.shy = Math.cos(S.t * 63) * S.v.shk * 2.4;
}
const CT0 = { zoom: 1, tx: 0, ty: 0, yaw: 0, pitch: 0, sx: 0, sy: 0, rate: 5 };

// ---- tier scripts: step(S, p) sets this step's drives per beat; back/front draw the tier's UI layers
const head = (S, p) => p.at(S.cam, 'Head') || [CARD[0] + CARD[2] / 2, FEET - 80, 10];
const feet = (S, p) => proj(S.cam, [p.x, 0, p.z]);
const TIERS = {};

TIERS[1] = { // Pals: the life layer, one family idle, a notice and a happy hop
  step(S, p) {
    const f = p.fam, k = S.k, cp = S.cam.pos, rar = S.rar, green = rar === 'Uncommon';
    p.d.tp = 8; V.wag(p, 5, 0.45);
    if (k === 'blink') {
      if (S.cross(0.06)) p.blink(); if (S.cross(0.5)) p.blink();
      p.d.perk = -0.5 * bump(span(S.u, 0.72, 1));
    }
    if (k === 'glance') {
      const W = win(S, 0.04, 0.82);
      if (W.on) V.look(p, [p.x + 7, p.H * 0.9, p.z + 3], { speed: 1.6, body: 0.22 });
      p.d.perk = 0.6 * hold(S.u, 0.02, 0.85); S.ct.sx = -10 * hold(S.u, 0.06, 0.86, 0.2);
    }
    if (k === 'idle') {
      const W = win(S, 0, 1);
      if (f === 'bird') { V.preen(p, W); if (W.x(0.42)) { const q = p.at(S.cam, 'WingL') || head(S, p); S.fx.add({ k: 'feather', x: q[0], y: q[1], vx: 18, vy: -30, ay: 34, drag: 1.4, vr: 3, size: 7, col: [255, 236, 140], life: 1.4 }); } }
      else if (f === 'round') { V.squish(p, W); if (W.x(0.72)) { const q = feet(S, p); FXK.dust(S, q[0], q[1], 6); for (let i = 0; i < 3; i++) S.fx.add({ k: 'dust', x: q[0] + (i - 1) * 20, y: q[1] - 40, vx: (i - 1) * 60, vy: -70, ay: 260, size: 4, col: [255, 190, 230], a: 0.9, life: 0.6 }); } }
      else { V.scratch(p, W); p.faceT = -0.7 * hold(W.u, 0.02, 0.95, 0.15); S.ct.yaw = 8 * hold(W.u, 0.02, 0.95, 0.15); if (W.x(0.8)) { const q = p.at(S.cam, 'Body'); for (let i = 0; i < 5; i++) S.fx.add({ k: 'shard', x: q[0], y: q[1], vx: (S.R() - 0.5) * 160, vy: -40 - S.R() * 60, ay: 160, vr: 6, size: 4, col: p.rig.parts[0].c, life: 0.7 }); } }
      if (green && (W.x(0.8) || (f === 'round' && W.x(0.72)))) { const q = head(S, p); FXK.sparkles(S, q[0], q[1], 5, '#7dff6a'); }
    }
    if (k === 'notice') { V.notice(p, win(S, 0, 1), cp); S.ct.zoom = 1.07; S.ct.ty = 0.25; }
    if (k === 'happy') {
      const W = win(S, 0.04, 0.96);
      V.look(p, cp, { speed: 2 }); V.happy(p, W, 0.6);
      if (W.x(0.8)) { const q = feet(S, p); FXK.dust(S, q[0], q[1], 7); }
      if (green && W.x(0.5)) { const q = head(S, p); FXK.sparkles(S, q[0], q[1] - 6, 5, '#7dff6a'); }
      S.ct.zoom = 1.05;
    }
    if (k === 'rest') {
      V.look(p, cp, { speed: 0.8 }); p.d.tilt = 8 * hold(S.u, 0.1, 0.8);
      if (S.u > 0.3 && S.u < 0.75) V.slowBlink(p, win(S, 0.3, 0.75));
    }
  },
};

TIERS[2] = { // Show-offs: fidgets, cursor tracking, a trick on a timer
  step(S, p) {
    const f = p.fam, k = S.k, cp = S.cam.pos, col = RAR[S.rar].c;
    p.d.tp = 12; V.wag(p, 7, 0.6);
    if (k === 'breathe' && S.cross(0.25) && S.rar === 'Epic') S.v.sheen = 0.001;
    if (k === 'cursor') {
      const q = cursorPath(S.u);
      S.v.cur = q;
      const c = S.cam, dx = (q[0] - c.cx) / c.f, dy = (c.cy - q[1]) / c.f, t = 9;
      const pt = [c.pos[0] + (c.fwd[0] + c.right[0] * dx + c.up[0] * dy) * t, c.pos[1] + (c.fwd[1] + c.right[1] * dx + c.up[1] * dy) * t, c.pos[2] + (c.fwd[2] + c.right[2] * dx + c.up[2] * dy) * t];
      V.look(p, pt, { speed: 1.8, body: 0.3 }); p.d.perk = 0.7;
      p.d.wag = 14; p.d.wagHz = 3;
    }
    if (k === 'fidget') {
      const W = win(S, 0.04, 1);
      if (f === 'swim') { p.d.rz = 360 * EZ.io(span(W.u, 0.1, 0.7)); p.d.wing = -30 * bump(span(W.u, 0.05, 0.75)); p.d.micro = 0; }
      else V.shake(p, W, 14, 8);
      if (W.x(0.12)) { const q = p.at(S.cam, 'Body'); for (let i = 0; i < 7; i++) S.fx.add({ k: f === 'swim' ? 'mote' : 'dust', x: q[0], y: q[1], vx: (S.R() - 0.5) * 220, vy: (S.R() - 0.7) * 120, drag: 3, size: 6, grow: 1, col: f === 'swim' ? [190, 160, 255] : [230, 244, 255], a: 0.85, life: 0.7 }); }
    }
    if (k === 'stretch') V.stretch(p, win(S, 0, 1));
    if (k === 'trick') {
      const W = win(S, 0.02, 1);
      if (f === 'swim') { // chomp lunge at the glass
        const l = hold(W.u, 0.2, 0.7, 0.12); p.moveTo(0, 1.6 * l, false); p.d.jaw = 34 * (bump(span(W.u, 0.3, 0.42)) + bump(span(W.u, 0.48, 0.6))); p.d.flap = 25; p.d.flapHz = 7; p.d.swim = 1;
        V.look(p, cp, { speed: 2 });
        if (W.x(0.36) || W.x(0.54)) { const q = head(S, p); FXK.ring(S, q[0], q[1], col, { size: 8, grow: 4, life: 0.35 }); FXK.sparkles(S, q[0], q[1], 5, css(col)); }
      } else {
        const air = V.spinHop(p, W, 1.0);
        if (air) p.trail('tip', p.rig.by.TailTip ? 'TailTip' : 'Tail', [0, 0, 0], col, 0.35, 4);
        if (W.x(0.5)) { const q = head(S, p); FXK.sparkles(S, q[0], q[1] - 10, 8, css(col)); }
        if (W.x(0.8)) { const q = feet(S, p); FXK.ring(S, q[0], q[1], col, { flat: 0.3 }); FXK.dust(S, q[0], q[1], 6); }
      }
      S.ct.pitch = 5 * hold(W.u, 0.25, 0.85); S.ct.ty = 0.5 * hold(W.u, 0.25, 0.85); S.ct.zoom = 1.04;
    }
    if (k === 'pleased') { V.look(p, cp, { speed: 1.5 }); p.d.tilt = 12; V.wag(p, 20, 2.6); p.d.bp = -5; if (S.u > 0.25) V.slowBlink(p, win(S, 0.25, 0.85)); }
    if (k === 'rest') { V.look(p, cp, { speed: 0.7 }); p.d.tilt = 5 * hold(S.u, 0, 0.7); }
  },
};

TIERS[3] = { // Legends: a signature trick with anticipation, action, follow-through and a proud hold
  step(S, p) {
    const k = S.k, cp = S.cam.pos, col = RAR[S.rar].c;
    p.d.breathT = 4; p.d.breath = 1.3; p.d.tp = 10; V.wag(p, 6, 0.35); S.v.rayK = 1; S.v.raySp = 1;
    if (k === 'eye') { V.look(p, cp, { speed: 1.1 }); p.d.lid = 0.38 * hold(S.u, 0.35, 1.2); p.d.perk = -0.4 * bump(span(S.u, 0.6, 0.9)); p.d.micro = 0.2; S.ct.zoom = 1.04; }
    if (k === 'windup') {
      const w = sm(S.u / 0.5);
      p.d.sq = 1 - 0.13 * w; p.d.bp = 8 * w; p.d.hp = -14 * w; p.d.wing = -22 * w; p.d.back = 0.5 * w; p.d.lid = 0.3; p.d.micro = 0;
      p.d.wing = -34 * w; p.d.ty = 22 * Math.sin(S.bt * 9) * w; V.look(p, cp, { speed: 1.4, dp: -10 });
      S.v.rayK = 1 - 0.6 * w; S.v.raySp = 0.3; S.v.vig = 0.25 * w; S.ct.zoom = 1.0;
    }
    if (k === 'roar') {
      const W = win(S, 0, 1), r = hold(W.u, 0.06, 0.8, 0.16);
      V.roar(p, W); p.moveTo(0, 1.1 * r, false);
      S.v.rayK = 1 + 2.4 * hold(W.u, 0.22, 0.75, 0.05); S.v.raySp = 5; S.v.vig = 0.18 * (1 - W.u); S.v.rim = r;
      S.ct.zoom = 1.1; S.ct.pitch = 3; S.ct.ty = 0.15; S.ct.rate = 7;
      if (W.x(0.24)) { const q = head(S, p); S.v.shk = 1; FXK.ring(S, q[0], q[1], col, { size: 14, grow: 7, life: 0.55, a: 0.7 }); FXK.ring(S, q[0], q[1], [255, 255, 255], { size: 8, grow: 9, life: 0.35, a: 0.5 }); for (let i = 0; i < 10; i++) S.fx.add({ k: 'spark', x: q[0], y: q[1], vx: Math.cos(i / 10 * TAU) * 240, vy: Math.sin(i / 10 * TAU) * 200, drag: 4, size: 5, col, life: 0.6 }); }
      if (p.rig.by.WingL && W.on) { p.trail('wl', 'WingSpikeL2', [0, 0, 0], col, 0.3, 5); p.trail('wr', 'WingSpikeR2', [0, 0, 0], col, 0.3, 5); }
    }
    if (k === 'land') {
      const W = win(S, 0, 1);
      p.d.sq = W.u < 0.3 ? 0.8 : 1; p.d.jaw = 0; p.moveTo(0, 1.1 * (1 - EZ.out(W.u * 2)), false); p.d.back = 0.3 * (1 - W.u);
      V.look(p, cp, { speed: 1.5 }); S.v.rim = 1 - W.u;
      if (W.x(0.05)) { S.v.shk = 0.7; const q = feet(S, p); FXK.dust(S, q[0], q[1], 10); FXK.ring(S, q[0], q[1], col, { flat: 0.3, size: 20, grow: 4 }); }
      S.ct.zoom = 1.03;
    }
    if (k === 'proud') {
      V.proud(p, hold(S.u, 0, 1.2, 0.2), 30); S.v.rim = 0.8 * hold(S.u, 0, 1.2, 0.2); S.v.rayK = 1.6; S.v.raySp = 1.5;
      if (S.cross(0.18)) { const q = head(S, p); for (let i = 0; i < 4; i++) S.fx.add({ k: 'spark', x: q[0] + (S.R() - 0.5) * 120, y: q[1] + (S.R() - 0.6) * 90, size: 6, grow: 0.4, col, life: 0.7 }); }
      S.ct.yaw = -6; S.ct.zoom = 1.04;
    }
    if (k === 'settle') { V.look(p, cp, { speed: 0.6 }); p.d.lid = 0.2 * (1 - S.u); }
  },
};

TIERS[4] = { // Ascended: hovering, the accessory acts as a second character, a blessing
  step(S, p) {
    const k = S.k, cp = S.cam.pos, m = S.motif, col = C(MCOL[m] || '#ffe7a0');
    const lev0 = 0.05;
    p.d.breathT = 4.4; p.d.micro = 0.6; p.d.aSpin = m === 'Cosmic' ? 0 : 22; p.d.orbit = 40; p.d.tp = -6;
    V.levitate(p, lev0);
    if (k === 'tilt') { V.look(p, cp, { speed: 1.2 }); p.d.tilt = 20 * hold(S.u, 0.05, 0.75, 0.2); if (S.cross(0.62)) S.v.clink = 1; }
    if (k === 'rise') { V.levitate(p, lerp(lev0, 0.24, EZ.io(S.u))); S.v.shaft = EZ.out(S.u); p.d.perk = 0.4; V.look(p, cp, { speed: 0.8, dp: 6 }); }
    if (k === 'acc') {
      const W = win(S, 0.05, 0.9);
      V.levitate(p, 0.24); S.v.shaft = 1; V.look(p, cp, { speed: 0.8, dp: 10 });
      p.d.aFlip = 360 * EZ.io(span(W.u, 0.05, 0.55)); p.d.aY = 0.5 * bump(span(W.u, 0, 0.55)) - 0.35 * bump(span(W.u, 0.55, 0.75));
      p.d.aSpin = 22 + 300 * bump(span(W.u, 0, 0.6)); p.d.orbit = 40 + 400 * bump(span(W.u, 0, 0.8));
      p.d.hpAdd = -8 * bump(span(W.u, 0.55, 0.8)); // the accessory lands: the head dips under it
      if (W.x(0.6)) { const q = p.at(S.cam, p.rig.by.AccB0 ? 'AccB0' : 'Acc') || head(S, p); S.v.clink = 1; FXK.sparkles(S, q[0], q[1], 6, css(col)); }
      if (m === 'Eternal') p.echo = 1;
    }
    if (k === 'bless') {
      const W = win(S, 0, 1), b = hold(W.u, 0.08, 0.92, 0.2);
      V.levitate(p, 0.24); S.v.shaft = 1;
      p.d.hp = -20 * bump(span(W.u, 0, 0.45)) + 14 * hold(W.u, 0.45, 0.95, 0.15); p.d.lid = 0.9 * b; p.d.blink = 0; p.d.micro = 0;
      S.v.glow = 0.35 * bump(span(W.u, 0.4, 1));
      if (W.x(0.45)) motifBurst(S, p, m, col);
      if (m === 'Eternal') p.echo = 1;
    }
    if (k === 'descend') { V.levitate(p, lerp(0.24, lev0, EZ.io(S.u))); S.v.shaft = 1 - S.u; if (S.cross(0.85)) { const q = feet(S, p); FXK.ring(S, q[0], q[1], col, { flat: 0.3, size: 16, grow: 3 }); } }
    if (k === 'settle') { V.look(p, cp, { speed: 0.6 }); }
    if (k === 'hallowed' || k === 'settle') S.v.shaft = Math.max(0, (S.v.shaft || 0) - S.dt);
    S.ct.ty = 0.25 + (k === 'rise' || k === 'acc' || k === 'bless' ? 0.6 : 0); S.ct.zoom = k === 'bless' ? 1.06 : 1;
  },
};

TIERS[5] = { // Secret: aware of the viewer and of the glass between you
  step(S, p) {
    const k = S.k, cp = S.cam.pos, col = [40, 255, 230];
    p.d.micro = 0.15; p.d.breath = 0.6; p.d.blink = k === 'watch' ? 0 : 1; p.d.tails = 0.4;
    V.look(p, cp, { speed: 0.7 }); S.v.vig = 0.35;
    if (k === 'watch') { p.d.lid = 0.12; }
    if (k === 'slowblink') { const l = V.slowBlink(p, win(S, 0.05, 0.95)); S.v.coreDim = l; }
    if (k === 'step') { const W = win(S, 0, 1); V.walk(p, [[0, 0], [0, 1.9]], W.u, { keepHead: true }); p.faceT = 0; V.look(p, cp, { speed: 1 }); S.ct.zoom = 1; }
    if (k === 'tap') {
      p.moveTo(0, 1.9, false); p.faceT = 0;
      const W = win(S, 0, 1); V.tap(p, W);
      for (const x of [0.35, 0.65]) if (W.x(x)) { const q = p.at(S.cam, p.rig.by.ShinFL ? 'ShinFL' : 'Tail3') || head(S, p); for (let i = 0; i < 3; i++) S.fx.add({ k: 'ripple', x: q[0], y: q[1] + 6, size: 4, grow: 6 + i * 3, col, a: 0.9, life: 0.7 + i * 0.15, flat: 0.8 }); S.v.crack = (S.v.crack || 0) + 1; S.v.crackAt = [q[0], q[1] + 6]; }
    }
    if (k === 'vanish') {
      p.moveTo(0, 1.9, false); const u = EZ.in(span(S.u, 0.1, 0.6));
      p.d.sx = 1 - 0.9 * u; p.d.sq = 1 + 0.35 * u; p.d.alpha = 1 - u; S.v.vig = 0.35 + 0.35 * bump(S.u);
      if (S.cross(0.12)) { const q = p.at(S.cam, 'Body'); for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; S.fx.add({ k: 'shard', x: q[0] + Math.cos(a) * 70, y: q[1] + Math.sin(a) * 60, vx: -Math.cos(a) * 160, vy: -Math.sin(a) * 140, size: 4, col, vr: 5, life: 0.42 }); } }
    }
    if (k === 'reappear') {
      const u = S.u, at = [3.3, 2.6, -1.2];
      if (u < 0.62) { p.moveTo(at[0], at[2], false); p.d.y = at[1]; p.faceT = -0.9; p.d.tilt = -34; p.d.alpha = sm(u / 0.12); p.d.lid = 0.1; V.look(p, cp, { speed: 2 }); }
      else { const w = (u - 0.62) / 0.38; p.moveTo(lerp(at[0], 0, EZ.io(w)), lerp(at[2], 0, EZ.io(w)), false); p.d.y = at[1] * (1 - EZ.io(w)) + 0.6 * bump(w); p.faceT = -0.9 * (1 - w); }
      if (S.cross(0.02)) { S.v.crack = 0; const q = head(S, p); FXK.ring(S, q[0], q[1], col, { size: 6, grow: 6, life: 0.4 }); }
    }
    if (k === 'return') { p.d.lid = 0.12; if (S.u > 0.55) V.slowBlink(p, win(S, 0.55, 1)); }
  },
};

function cursorPath(u) { // a scripted pointer: over two tiles, along the card, onto the Place button
  const pts = [[60, 300], [70, 120], [160, 150], [215, 230], [300, 300], [330, 318]];
  const q = pathAt(pts, EZ.io(u));
  return MOUSE.on && on('live') ? [MOUSE.x, MOUSE.y] : q;
}
function motifBurst(S, p, m, col) {
  const q = head(S, p), b = p.at(S.cam, 'Body') || q;
  FXK.ring(S, b[0], b[1], col, { size: 20, grow: 6, life: 0.7 });
  if (m === 'Sacred') for (let i = 0; i < 9; i++) S.fx.add({ k: 'feather', x: b[0], y: b[1] - 20, vx: (S.R() - 0.5) * 200, vy: -60 - S.R() * 80, ay: 50, drag: 1.6, vr: 4, size: 7, col: [255, 236, 170], life: 1.6, layer: 'front' });
  if (m === 'Divine') S.v.sun = 1;
  if (m === 'Celestial') for (let i = 0; i < 8; i++) S.fx.add({ k: 'spark', x: b[0] + (S.R() - 0.5) * 170, y: b[1] + (S.R() - 0.7) * 150, size: 5 + S.R() * 4, grow: 0.3, col: [190, 200, 255], life: 0.9 });
  if (m === 'Eternal') S.v.echoBurst = 1;
  if (m === 'Cosmic') S.v.nebula = 1;
  if (m === 'Supreme') S.v.rainbow = 1;
}

// ---- the scene
const SCENE = {
  init(S) {
    const sel = SEL(), motif = MOTIF();
    const opt = Object.assign({ seed: 3 }, sel[3] || {});
    if (motif) { opt.acc = ACC[motif]; opt.rar = motif; }
    S.rar = motif || sel[2]; S.motif = motif;
    S.pet = S.add('pet', new Pet(sel[1], opt));
    S.tiles = (CFG.others || []).map((o, i) => { const a = new Pet(o[0], { seed: 20 + i }); a.rarT = o[1]; a.update(S, DT); return a; });
    S.tiles.unshift(new Pet(sel[1], Object.assign({ seed: 9 }, opt)));
    S.tiles[0].rarT = S.rar;
    S.ct = Object.assign({}, CT0);
    for (const k in CT0) S.v[k] = CT0[k];
    S.v.shk = 0; S.v.shx = 0; S.v.shy = 0;
    S.cam = vpCam(S, S.pet);
    S.co = { side: 'right', y0: 84 };
  },
  step(S) {
    S.ct = Object.assign({}, CT0);
    camEase(S);
    S.cam = vpCam(S, S.pet);
    const p = S.pet;
    p.cam = S.cam; p.echo = 0;
    TIERS[CFG.tier].step(S, p);
    // round-robin micro idle on the grid: one tile at a time breathes, blinks and glances, the rest stay pictures
    const n = S.tiles.length, live = Math.floor(S.t / 1.4) % n;
    if (live !== 0) { const a = S.tiles[live]; a.begin(); a.d.hy = Math.sin(S.t * 1.7) * 18; if (S.t % 1.4 < S.dt) a.blink(); a.update(S, S.dt); }
    S.live = live;
    // continuous UI layers
    if (CFG.tier >= 2) FXK.motes(S, CARD[0] + 20, CARD[1] + 60, CARD[2] - 40, CARD[3] * 0.4, RAR[S.rar].c);
    if (CFG.tier === 5) FXK.motes(S, CARD[0] + 10, CARD[1] + 40, CARD[2] - 20, CARD[3] * 0.5, [20, 120, 110], { a: 0.6 });
    if (S.v.sheen !== undefined) S.v.sheen += S.dt / 0.7;
    for (const k of ['sun', 'nebula', 'rainbow', 'echoBurst', 'clink']) if (S.v[k]) S.v[k] = Math.max(0, S.v[k] - S.dt * (k === 'clink' ? 4 : 0.9));
  },
  draw(g, S, thumb) {
    const p = S.pet, c = S.cam, t = S.t, rar = S.rar, rc = RAR[rar].c, tier = CFG.tier;
    menuBack(g, t);
    panel(g, [8, 8, 624, 344]);
    txt(g, 'PETS', 64, 34, 24, ['#ffffff', '#bfe6ff'], { rot: -0.06, sw: 0.26 });
    // grid: still pictures (rendered once), lime outline on the selected tile
    S.tiles.forEach((a, i) => {
      const r = tileRect(i); tile(g, r, a.rarT, { t, rays: t * 0.25, rayK: 0.8 });
      const tc = tileCam(a, r); render(g, tc, [a], { ink: 1.3 });
      tileText(g, r, a.rig.o.name.split(' ').pop(), '$' + (12 + i * 7) + '/s');
      if (i === 0) { rr(g, r[0] - 4, r[1] - 4, r[2] + 8, r[3] + 8, 14); g.strokeStyle = '#9dff3c'; g.lineWidth = 3; g.stroke(); }
      if (i === S.live && i) dashRect(g, [r[0] + 2, r[1] + 2, r[2] - 4, r[3] - 4], 'rgba(255,255,255,.5)', 'live');
    });
    // the card (art layer), then the UI layers that sit between the art and the ViewportFrame
    const shx = S.v.shx || 0, shy = S.v.shy || 0;
    const rect = [CARD[0] + shx, CARD[1] + shy, CARD[2], CARD[3]];
    const rayK = tier >= 3 ? (S.v.rayK === undefined ? 1 : S.v.rayK) * (tier === 3 && rar === 'Mythic' ? 0.6 : 1.4) : 0.7;
    const cd = card3D(g, rect, rar, { name: p.rig.o.name, stars: Math.min(5, 1 + tier), t, rays: t * 0.12 * (S.v.raySp || 1) + (tier === 3 ? t * 0.3 * (S.v.raySp || 1) : 0), rayK: rayK * VX(), tilt: -0.05 });
    if (S.v.sheen !== undefined && S.v.sheen < 1) sheen(g, rect, S.v.sheen, 0.5 * VX());
    S.fx.draw(g, null, 'back', 'ui', VX());
    if (S.v.shaft) { const a = 0.45 * S.v.shaft * VX(), x = rect[0] + rect[2] / 2, gr = g.createLinearGradient(0, rect[1] - 20, 0, FEET); gr.addColorStop(0, css([255, 250, 220], a)); gr.addColorStop(1, css([255, 250, 220], 0)); g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = gr; g.beginPath(); g.moveTo(x - 26, rect[1] - 20); g.lineTo(x + 26, rect[1] - 20); g.lineTo(x + 70, FEET); g.lineTo(x - 70, FEET); g.closePath(); g.fill(); g.restore(); }
    if (S.v.sun) rays(g, rect[0] + rect[2] / 2, FEET - 70, 170, 16, t * 0.8, [255, 190, 90], 0.35 * S.v.sun * VX());
    if (S.v.nebula) { g.save(); g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 3; i++) glowDot(g, rect[0] + rect[2] / 2 + Math.cos(t * 2 + i * 2) * 40, FEET - 60 + Math.sin(t * 2 + i * 2) * 20, 70, i ? [90, 120, 255] : [240, 90, 255], 0.35 * S.v.nebula * VX()); g.restore(); }
    if (S.v.rainbow) for (let i = 0; i < 6; i++) { g.save(); g.globalCompositeOperation = 'lighter'; g.strokeStyle = css(hue(i / 6), 0.6 * S.v.rainbow * VX()); g.lineWidth = 4; g.beginPath(); g.arc(rect[0] + rect[2] / 2, FEET - 60, 40 + (1 - S.v.rainbow) * 120 + i * 6, 0, TAU); g.stroke(); g.restore(); }
    if (tier === 4 && S.motif === 'Celestial') for (let i = 0; i < 5; i++) { const tw = 0.5 + 0.5 * Math.sin(t * 3 + i * 1.7); g.fillStyle = css([210, 220, 255], 0.8 * tw * VX()); star4(g, rect[0] + 20 + ((i * 53) % 170), rect[1] + 40 + ((i * 71) % 140), 3 + 3 * tw, 0); }
    if (tier === 3 && rar === 'Mythic') orbitMotes(g, S, 'back');
    // shadow follows the feet: re-measured each frame (UI ellipse under the ViewportFrame)
    const fq = proj(c, [p.x, 0, p.z]), lift = Math.max(0, p.y + (p.rig.hover || 0)), sw = c.f * (p.rig.parts[0].s[0] * 0.75) / fq[2];
    g.save(); g.globalAlpha = (0.45 / (1 + lift * 0.9)) * p.d.alpha; g.fillStyle = '#081426'; g.beginPath(); g.ellipse(fq[0], fq[1] + 2, sw * (1 - Math.min(0.5, lift * 0.25)), sw * 0.22, 0, 0, TAU); g.fill(); g.restore();
    // the live pet in its ViewportFrame (clips to its own rect), outline copy posed with it
    g.save(); g.beginPath(); g.rect(VIEW[0] + shx, VIEW[1] + shy, VIEW[2], VIEW[3]); g.clip();
    if (p.hist.length && (S.motif === 'Eternal')) for (const b of [6, 12, 18]) renderEcho(g, c, p, b, 0.22 * VX() * (1 + (S.v.echoBurst || 0)), [255, 120, 130]);
    render(g, c, [p], { ink: 2.1, rim: S.v.rim > 0.02 ? rc : null, rimA: 0.85 * (S.v.rim || 0) * Math.min(1, VX()), rimW: 5, glowBoost: S.v.glow || 0, tint: S.v.glow ? [255, 250, 220] : null, tintK: S.v.glow || 0 });
    g.restore();
    drawTrails(g, c, p, VX());
    if (tier === 3 && rar === 'Mythic') orbitMotes(g, S, 'front');
    if (tier === 5 && S.v.crack) { const q = S.v.crackAt; g.save(); g.strokeStyle = 'rgba(160,255,240,.8)'; g.lineWidth = 1.2; g.beginPath(); for (let i = 0; i < 5; i++) { const a = i * 1.3 + 0.4; g.moveTo(q[0], q[1]); g.lineTo(q[0] + Math.cos(a) * 10 * S.v.crack, q[1] + Math.sin(a) * 8 * S.v.crack); } g.stroke(); g.restore(); }
    S.fx.draw(g, null, 'front', 'ui', VX());
    if (S.v.vig) vignette(g, [rect[0] - 30, rect[1] - 30, rect[2] + 60, rect[3] + 60], S.v.vig * Math.min(1.2, VX()), tier === 5 ? [0, 30, 30] : [0, 0, 0]);
    if (S.v.clink > 0.5) { const q = p.at(c, p.rig.by.AccB0 ? 'AccB0' : 'Head'); if (q) txt(g, 'clink', q[0] + 26, q[1] - 10, 9, '#fff4c2', { sw: 0.3 }); }
    if (S.k === 'cursor' && S.v.cur) cursor(g, S.v.cur[0], S.v.cur[1], false);
    // where things render
    if (!thumb && on('layers')) {
      dashRect(g, [VIEW[0], VIEW[1], VIEW[2], VIEW[3]], 'rgba(255,255,255,.7)', 'ViewportFrame: live pet, posed every frame');
      tag(g, '3D', 'pet + outline copy', 545, 62, VIEW[0] + VIEW[2] - 4, VIEW[1] + 30);
      tag(g, 'UI', 'shadow follows feet', 545, 300, fq[0] + sw * 0.6, fq[1] + 2);
      tag(g, 'UI', tier >= 3 ? 'rays, rim, bursts' : tier === 2 ? 'motes, rings, sparks' : 'dust, sparkles', 545, 330, rect[0] + rect[2] - 30, rect[1] + 90);
      tag(g, 'UI', 'tiles: still pictures', 160, 54, 130, 70);
    }
  },
};
function orbitMotes(g, S, layer) { // Mythic: motes circle the pet, in front when near the camera, behind when far
  const p = S.pet, c = S.cam, n = 4;
  for (let i = 0; i < n; i++) {
    const a = S.t * 1.6 + i / n * TAU, w = [p.x + Math.cos(a) * 1.9, p.H * (0.45 + 0.15 * Math.sin(a * 2)), p.z + Math.sin(a) * 1.9];
    const q = proj(c, w), front = Math.sin(a) > 0 === (c.pos[2] > p.z);
    if ((layer === 'front') !== front) continue;
    g.save(); g.globalCompositeOperation = 'lighter'; glowDot(g, q[0], q[1], 9, [255, 90, 170], 0.9 * VX()); g.restore();
  }
}
