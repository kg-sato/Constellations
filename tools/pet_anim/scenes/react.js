// ---------------------------------------------------------------------------------------------- scene: menu reactions
// scenes/react.js: the Pets menu reacting to the player. Hover wakes a grid tile, a click swaps the card pet (the old one
// hops out, the new one lands), the new pet notices you and does its tier's hello, rears out of the card to reach the
// cursor and gets a pat, celebrates Place in Pen, and cowers at Delete (blocked by the lock it just got).
// CFG: { a: [kind, rarity], picks: [[label, kind, rarity, tier, opts]], others: [[kind, rarity]] }
const CARD = [250, 20, 208, 322];
const FEET = CARD[1] + CARD[3] * 0.585;
const VIEW = [CARD[0] - 18, CARD[1] - 16, CARD[2] + 36, CARD[3] * 0.66 + 16];
const GRID = { x: 22, y: 66, w: 86, gap: 8, cols: 2 };
const PICK = () => CFG.picks.find((o) => o[0] === P.pet) || CFG.picks[0];
const TB = 3; // the tile the player clicks
const back = (u) => { u = clamp(u); const c = 1.7; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); };
function tileRect(i, k = 1) { const c = i % GRID.cols, r = Math.floor(i / GRID.cols), x = GRID.x + c * (GRID.w + GRID.gap), y = GRID.y + r * (GRID.w + GRID.gap), w = GRID.w * k; return [x + (GRID.w - w) / 2, y + (GRID.w - w) / 2, w, w]; }
function tileCam(a, r) { return fitCam({ x: 0, y: a.H * 0.48, z: 0, yaw: 28, pitch: 10, dist: 16, px: r[3] * 0.6, h: a.H, cx: r[0] + r[2] / 2, cy: r[1] + r[3] * 0.53 }); }
function vpCam(S, p) {
  const v = S.v, hpx = CARD[3] * 0.45 * v.zoom, dist = 16, H0 = p.H;
  return cam({ x: 0, y: H0 * 0.5 + v.ty, z: 0, yaw: 28 + v.yaw, pitch: 9 + v.pitch, dist, f: hpx * dist / H0, cx: CARD[0] + CARD[2] / 2 + v.shx, cy: FEET - hpx / 2 + v.shy });
}
const CT0 = { zoom: 1, ty: 0, yaw: 0, pitch: 0 };
// the card face geometry of card3D (tilt -0.05), for aiming the cursor at its buttons
function cardAt(u, v) {
  const [x, y, w, h] = CARD, cx = x + w / 2, cy = y + h / 2, t = -0.05, c = Math.cos(t), s = Math.sin(t), k = 0.03;
  const rot = (px, py) => [cx + (px - cx) * c - (py - cy) * s, cy + (px - cx) * s + (py - cy) * c];
  const TL = rot(x, y), TR = rot(x + w, y + h * k / 2), BR = rot(x + w, y + h - h * k / 2), BL = rot(x, y + h);
  const L = (p, q, f) => [lerp(p[0], q[0], f), lerp(p[1], q[1], f)];
  return L(L(TL, TR, u), L(BL, BR, u), v);
}
const PLACE = cardAt(0.27, 0.865), LOCK = cardAt(0.27, 0.94), DEL = cardAt(0.73, 0.94), PENCHIP = [150, 34];
// the cursor in 3D: a point t studs out along its ray through camera c
function ray(c, q, t = 9) { const dx = (q[0] - c.cx) / c.f, dy = (c.cy - q[1]) / c.f; return [0, 1, 2].map((i) => c.pos[i] + (c.fwd[i] + c.right[i] * dx + c.up[i] * dy) * t); }
// the scripted cursor per beat: [x, y, pressed]
function cursorAt(S) {
  const k = S.k, u = S.u, B = S.B, hq = B.at(S.cam, 'Head') || [354, 110];
  if (k === 'enter') return [520, 330, false];
  if (k === 'track') { const q = pathAt([[520, 330], [210, 300], [66, 112], [64, 206], [158, 204]], EZ.io(u)); return [q[0], q[1], false]; }
  if (k === 'press') return [158, 204, true];
  if (k === 'select') return [lerp(158, 172, EZ.out(u)), lerp(204, 222, EZ.out(u)), false];
  if (k === 'hello') return [lerp(172, 300, EZ.io(u)), lerp(222, 250, EZ.io(u)), false];
  if (k === 'popout') {
    if (u < 0.5) { const e = EZ.io(span(u, 0, 0.22)); return [lerp(300, 356, e), lerp(250, 18, e), false]; }
    const a = (u - 0.5) * 2 * TAU * 1.6, e = EZ.io(span(u, 0.5, 0.6)); return [lerp(356, hq[0] + Math.cos(a) * 9, e), lerp(18, hq[1] - 16 + Math.sin(a) * 5, e), false];
  }
  if (k === 'place') { const e = EZ.io(span(u, 0, 0.28)); return [lerp(hq[0], PLACE[0], e), lerp(hq[1] - 16, PLACE[1], e), u > 0.3 && u < 0.42]; }
  if (k === 'lockdel') {
    if (u < 0.3) { const e = EZ.io(span(u, 0, 0.2)); return [lerp(PLACE[0], LOCK[0], e), lerp(PLACE[1], LOCK[1], e), u > 0.2 && u < 0.27]; }
    if (u < 0.82) { const e = EZ.io(span(u, 0.3, 0.45)); return [lerp(LOCK[0], DEL[0], e), lerp(LOCK[1], DEL[1] - 2, e), false]; }
    const e = EZ.io(span(u, 0.82, 1)); return [lerp(DEL[0], 540, e), lerp(DEL[1] - 2, 320, e), false];
  }
  return [520, 330, false];
}
function inRect(q, r) { return q[0] >= r[0] && q[0] <= r[0] + r[2] && q[1] >= r[1] && q[1] <= r[1] + r[3]; }

// the tier's hello, played by the newly selected card pet
function hello(S, B, W) {
  const t = S.tierB, col = RAR[S.rarB].c, hq = () => B.at(S.cam, 'Head') || [354, 110], fq = () => proj(S.cam, [B.x, 0, B.z]);
  if (W.u < 0.22) { V.notice(B, { u: W.u / 0.22, s: W.s * 0.22, t: W.t, on: true, x: () => false }, S.cam.pos); return; }
  const H = { u: span(W.u, 0.22, 1), s: W.s * 0.78, t: W.t - W.s * 0.22, on: true, x: (k) => W.x(0.22 + 0.78 * k) };
  V.look(B, S.cam.pos, { speed: 1.8 });
  if (t <= 1) { V.happy(B, H, 0.6); if (S.rarB === 'Uncommon' && H.x(0.5)) { const q = hq(); FXK.sparkles(S, q[0], q[1], 6, '#7dff6a'); } }
  if (t === 2) { const air = V.spinHop(B, H, 1.0); if (air) B.trail('tip', B.rig.by.TailTip ? 'TailTip' : 'Tail', [0, 0, 0], col, 0.35, 4); if (H.x(0.5)) { const q = hq(); FXK.sparkles(S, q[0], q[1] - 8, 8, css(col)); } if (H.x(0.8)) { const q = fq(); FXK.ring(S, q[0], q[1], col, { flat: 0.3 }); } }
  if (t === 3) { const r = hold(H.u, 0.06, 0.8, 0.16); V.roar(B, H); B.moveTo(0, 0.8 * r, false); S.v.rayK = 1 + 2 * hold(H.u, 0.2, 0.75, 0.05); if (H.x(0.24)) { S.v.shk = 1; const q = hq(); FXK.ring(S, q[0], q[1], col, { size: 12, grow: 6, life: 0.5, a: 0.7 }); } }
  if (t === 4) { V.levitate(B, 0.1 * bump(H.u)); B.d.aFlip = 360 * EZ.io(span(H.u, 0.1, 0.6)); B.d.aY = 0.5 * bump(span(H.u, 0.05, 0.6)); B.d.aSpin = 22 + 300 * bump(span(H.u, 0, 0.7)); B.d.hpAdd = -8 * bump(span(H.u, 0.6, 0.8)); if (H.x(0.62)) { S.v.clink = 1; const q = B.at(S.cam, 'AccB0') || hq(); FXK.sparkles(S, q[0], q[1], 7, '#ffe7a0'); } }
  if (t === 5) { V.slowBlink(B, H); B.d.tails = 1; S.v.vig = 0.35 * bump(H.u); if (H.x(0.45)) { const q = hq(); for (let i = 0; i < 3; i++) S.fx.add({ k: 'ripple', x: q[0], y: q[1] + 30, size: 4, grow: 6 + i * 3, col: [40, 255, 230], a: 0.9, life: 0.7 + i * 0.15, flat: 0.8 }); } }
}

const SCENE = {
  init(S) {
    const pk = PICK(), opt = Object.assign({ seed: 4, rar: pk[2] }, pk[4] || {});
    S.rarA = CFG.a[1]; S.rarB = pk[2]; S.tierB = pk[3];
    S.A = S.add('petA', new Pet(CFG.a[0], { seed: 3, rar: CFG.a[1] }));
    S.B = S.add('petB', new Pet(pk[1], opt));
    const kinds = [[CFG.a[0], S.rarA, {}]].concat(CFG.others.slice(0, 2).map((o) => [o[0], o[1], {}]), [[pk[1], S.rarB, pk[4] || {}]], CFG.others.slice(2).map((o) => [o[0], o[1], {}]));
    S.tiles = kinds.map((o, i) => { const a = new Pet(o[0], Object.assign({ seed: 30 + i, rar: o[1] }, o[2])); a.rarT = o[1]; a.update(S, DT); return a; });
    for (const k in CT0) S.v[k] = CT0[k];
    S.v.shk = 0; S.v.shx = 0; S.v.shy = 0; S.v.pen = 3; S.v.placed = 0; S.v.locked = 0;
    S.cam = vpCam(S, S.A); S.cams.main = S.cam; S.A.cam = S.B.cam = S.cam;
    S.co = { side: 'right', y0: 84 };
    S.named.tile = S.tiles[TB]; S.tiles[TB].cam = tileCam(S.tiles[TB], tileRect(TB));
  },
  step(S) {
    const k = S.k, u = S.u, A = S.A, B = S.B, col = RAR[S.rarB].c;
    S.ct = Object.assign({}, CT0); S.v.rayK = 1; S.v.vig = 0; S.v.btnK1 = 1; S.v.btnK3 = 1; S.v.noShake = 0; S.v.pop = 0;
    for (const key of ['zoom', 'ty', 'yaw', 'pitch']) ease(S, key, S.ct[key], 5);
    S.v.shk = Math.max(0, S.v.shk - S.dt * 9); S.v.shx = Math.sin(S.t * 71) * S.v.shk * 3; S.v.shy = Math.cos(S.t * 63) * S.v.shk * 2.4;
    const first = k === 'enter' || k === 'track' || k === 'press' || (k === 'select' && u < 0.42);
    S.cardPet = first ? A : B; S.sel = first && !(k === 'select') ? 0 : TB;
    S.cam = vpCam(S, S.cardPet); A.cam = B.cam = S.cam; S.cams.main = S.cam;
    const cq = cursorAt(S); S.cur = [cq[0], cq[1]]; S.press = cq[2];
    const cp = S.cam.pos;
    // the grid: the hovered tile's ViewportFrame goes live (posed every frame) and looks at the cursor
    S.hover = -1;
    if (k === 'track' || k === 'press') S.tiles.forEach((a, i) => { if (inRect(S.cur, tileRect(i))) S.hover = i; });
    S.tiles.forEach((a, i) => {
      const was = a.hk || 0; a.hk = Math.max(0, Math.min(1, was + (i === S.hover ? 1 : -1) * S.dt / 0.12)); // the tile's lift spring (1.07 as built)
      if (a.hk > 0 || i === S.hover) {
        const r = tileRect(i, 1 + 0.07 * a.hk), tc = tileCam(a, r); a.cam = tc;
        a.begin(); V.look(a, ray(tc, S.cur, 7), { speed: 2 }); a.d.perk = 0.8 * a.hk;
        if (i === S.hover && was === 0) a.blink();
        if (k === 'press' && i === S.hover) { a.d.sq = 0.86; a.d.lid = 0.8; }
        a.update(S, S.dt);
      }
    });
    if (S.hover >= 0) { S.named.tile = S.tiles[S.hover]; }
    // the card pets
    if (k === 'enter') { const e = span(u, 0.1, 0.75); A.d.y = 2.2 * (1 - EZ.in(e)); A.d.sq = e >= 1 && u < 0.92 ? 0.8 : u < 0.75 ? 1.1 : 1; if (S.cross(0.76)) { const q = proj(S.cam, [0, 0, 0]); FXK.dust(S, q[0], q[1], 6); } }
    if (k === 'track') { if (S.hover >= 0) V.look(A, ray(S.cam, S.cur, 9), { speed: 1.4, body: 0.15 }); else V.look(A, cp, { speed: 0.9 }); }
    if (k === 'press') V.look(A, ray(S.cam, S.cur, 9), { speed: 2 });
    if (k === 'select') {
      // the old pet hops up out of the card and fades; the new one drops in, squashes, dust
      const o = span(u, 0, 0.42); A.d.y = 3.4 * EZ.in(o); A.d.sq = o < 0.25 ? 0.82 : 1.12; A.d.alpha = 1 - sm(span(o, 0.5, 1)); A.d.ry = 120 * EZ.in(o);
      const n = span(u, 0.38, 0.8); B.d.y = 3 * (1 - EZ.in(n)); B.d.sq = n >= 1 ? (u < 0.9 ? 0.78 : 1) : 1.12; B.d.alpha = sm(n / 0.15); B.d.perk = -0.3;
      if (S.cross(0.81)) { const q = proj(S.cam, [0, 0, 0]); FXK.dust(S, q[0], q[1], 8); FXK.ring(S, q[0], q[1], col, { flat: 0.3, size: 14, grow: 4 }); }
      S.v.pop = bump(span(u, 0.36, 0.62));
    } else if (!first) { A.d.alpha = 0; }
    if (first) B.d.alpha = 0;
    if (k === 'hello') hello(S, B, win(S, 0, 1));
    if (k === 'popout') {
      const W = win(S, 0, 1), up = hold(W.u, 0.12, 0.55, 0.14), pat = hold(W.u, 0.55, 0.98, 0.1), cur3 = ray(S.cam, S.cur, 10);
      if (legged(B)) B.d.rear = 0.75 * up; else if (B.fam === 'biped') { B.d.leg.ArmL = B.d.leg.ArmR = 150 * up; } else B.d.y = 0.9 * up;
      B.moveTo(0, 0.7 * up, false); B.d.perk = 1 * up; V.wag(B, 26, 5);
      if (W.u < 0.58) V.look(B, cur3, { speed: 2 });
      else { B.d.hy = 0; B.d.hp = 14 * pat; B.d.tilt = 14 * pat; B.d.lid = 0.75 * pat; B.d.blink = 0; B.d.hpAdd = 4 * Math.sin(W.t * 9) * pat; B.d.micro = 0; }
      if (W.u > 0.62 && Math.floor(W.t / 0.28) !== Math.floor((W.t - S.dt) / 0.28)) S.hearts.push({ x: S.cur[0] + (S.R() - 0.5) * 30, y: S.cur[1] + 8, t: S.t });
    }
    if (k === 'place') {
      const W = win(S, 0.38, 0.9); S.v.btnK1 = S.press ? 0.9 : 1 + 0.06 * bump(span(u, 0.42, 0.55));
      if (u > 0.36) { const air = V.spinHop(B, W, 0.8); if (air) B.trail('tip', B.rig.by.TailTip ? 'TailTip' : 'Tail', [0, 0, 0], col, 0.3, 4); }
      V.look(B, cp, { speed: 1.6 });
      if (S.cross(0.42)) { S.v.placed = 1; const q = proj(S.cam, [0, B.H * 0.5, 0]); S.icon = { x0: q[0], y0: q[1], t: S.t }; FXK.sparkles(S, PLACE[0], PLACE[1], 6, '#5ee6ff'); }
      if (S.icon && S.t - S.icon.t > 0.45 * S.bd && S.v.pen === 3) { S.v.pen = 4; S.v.penPulse = 1; FXK.sparkles(S, PENCHIP[0], PENCHIP[1], 7, '#9dff3c'); }
    }
    if (k === 'lockdel') {
      S.v.btnK3 = S.press ? 0.9 : 1 + 0.06 * bump(span(u, 0.27, 0.36));
      if (S.cross(0.22)) { S.v.locked = 1; S.v.clink = 1; FXK.sparkles(S, LOCK[0], LOCK[1], 7, '#ffe14d'); }
      const nod = bump(span(u, 0.22, 0.34)), cow = hold(u, 0.42, 0.84, 0.08), relax = span(u, 0.84, 1);
      V.look(B, u < 0.4 || u > 0.84 ? cp : ray(S.cam, S.cur, 9), { speed: 2 });
      B.d.hpAdd += -10 * nod; B.d.perk = 0.6 * nod - 1 * cow; B.d.back = 0.9 * cow; B.d.sq = 1 - 0.07 * cow; B.d.tp = -26 * cow + 10 * relax;
      B.moveTo(0, -0.35 * cow, false); B.d.hrAdd += 2.2 * Math.sin(S.t * 41) * cow; if (cow > 0.2) { B.d.lid = 0; B.d.blink = 0; }
      S.v.noShake = hold(u, 0.5, 0.72, 0.04); // the disabled Delete button shakes "no"
      if (relax > 0) { B.d.lid = 0.4 * bump(relax); B.d.tilt = 10 * relax; V.wag(B, 12 * relax, 3); }
    }
    S.v.clink = Math.max(0, (S.v.clink || 0) - S.dt * 3); S.v.penPulse = Math.max(0, (S.v.penPulse || 0) - S.dt * 2.5);
    S.hearts = (S.hearts || []).filter((h) => S.t - h.t < 1);
  },
  draw(g, S, thumb) {
    const p = S.cardPet, c = S.cam, t = S.t, rar = p === S.A ? S.rarA : S.rarB, rc = RAR[rar].c, k = S.k, u = S.u;
    menuBack(g, t); panel(g, [8, 8, 624, 344]);
    txt(g, 'PETS', 64, 34, 24, ['#ffffff', '#bfe6ff'], { rot: -0.06, sw: 0.26 });
    // pen counter chip (HUD): counts up when the placed pet's icon lands
    const pk = 1 + 0.25 * (S.v.penPulse || 0);
    g.save(); g.translate(PENCHIP[0], PENCHIP[1]); g.scale(pk, pk); rr(g, -30, -10, 60, 20, 10); g.fillStyle = '#163a72'; g.fill(); g.strokeStyle = '#9dff3c'; g.lineWidth = 2; g.stroke(); g.restore();
    txt(g, 'PEN ' + S.v.pen + '/8', PENCHIP[0], PENCHIP[1], 9 * pk, '#ffffff', { sw: 0.3 });
    // tiles: enter pops them in on a stagger; hover grows one 8 % and wakes it; a press squashes it
    S.tiles.forEach((a, i) => {
      let s = 1 + 0.07 * (a.hk || 0);
      if (k === 'enter') s *= back(span(u, i * 0.07, i * 0.07 + 0.5));
      if (k === 'press' && i === S.hover) s *= 0.94 / 1.07;
      if (s < 0.02) return;
      const r = tileRect(i, s); tile(g, r, a.rarT, { t, rays: t * (0.25 + 1.2 * (a.hk || 0)), rayK: 0.8 + (a.hk || 0) });
      render(g, a.hk > 0 ? a.cam : tileCam(a, r), [a], { ink: 1.3 });
      tileText(g, r, a.rig.o.name.split(' ').pop(), '$' + (12 + i * 7) + '/s');
      if (i === S.sel) { rr(g, r[0] - 4, r[1] - 4, r[2] + 8, r[3] + 8, 14); g.strokeStyle = '#9dff3c'; g.lineWidth = 3; g.stroke(); }
      if (i === TB && S.v.placed) { rr(g, r[0] + r[2] - 34, r[1] + 4, 30, 12, 6); g.fillStyle = '#2f86ff'; g.fill(); txt(g, 'IN PEN', r[0] + r[2] - 19, r[1] + 10, 6.5, '#ffffff', { sw: 0.3 }); }
      if (i === TB && S.v.locked) padlock(g, r[0] + r[2] * 0.16, r[1] + r[3] * 0.16, 1, S.v.clink || 0);
    });
    // the card: pops when the pet changes; Place in Pen turns into Take Out; the lock closes
    const pop = 1 + 0.05 * (S.v.pop || 0), shx = S.v.shx || 0, shy = S.v.shy || 0;
    const rect = [CARD[0] + CARD[2] * (1 - pop) / 2 + shx, CARD[1] + CARD[3] * (1 - pop) / 2 + shy, CARD[2] * pop, CARD[3] * pop];
    const tier = p === S.A ? 1 : S.tierB, rayK = tier >= 3 ? 1.4 * (S.v.rayK || 1) : 0.7;
    // as built: Pen reads TAKE OUT (orange) once the pet is in the pen; LOCK turns to UNLOCK (gold); DELETE greys out for a pet that is locked or in the pen
    card3D(g, rect, rar, { name: p.rig.o.name, stars: Math.min(5, 1 + tier), t, rays: t * 0.12, rayK: rayK * VX(), tilt: -0.05, btn1: S.v.placed ? 'TAKE OUT' : 'PLACE IN PEN', btn1Col: S.v.placed ? '#ff8a1e' : '#2f86ff', btnK1: S.v.btnK1, locked: S.v.locked, btnK3: S.v.btnK3, delOff: S.v.placed || S.v.locked, delDx: Math.sin(t * 50) * 3 * (S.v.noShake || 0) });
    S.fx.draw(g, null, 'back', 'ui', VX());
    // shadow under the card pet, re-measured from the feet every frame
    const fq = proj(c, [p.x, 0, p.z]), lift = Math.max(0, p.y), sw = c.f * (p.rig.parts[0].s[0] * 0.75) / fq[2];
    for (const q of [S.A, S.B]) { if (q.d.alpha <= 0.02) continue; const f2 = proj(c, [q.x, 0, q.z]), l2 = Math.max(0, q.y), s2 = c.f * (q.rig.parts[0].s[0] * 0.75) / f2[2]; g.save(); g.globalAlpha = 0.45 / (1 + l2 * 0.9) * q.d.alpha; g.fillStyle = '#081426'; g.beginPath(); g.ellipse(f2[0], f2[1] + 2, s2 * (1 - Math.min(0.5, l2 * 0.25)), s2 * 0.22, 0, 0, TAU); g.fill(); g.restore(); }
    g.save(); g.beginPath(); g.rect(VIEW[0] + shx, VIEW[1] + shy, VIEW[2], VIEW[3]); g.clip();
    for (const q of [S.A, S.B]) if (q.d.alpha > 0.02) render(g, c, [q], { ink: 2.1 });
    g.restore();
    drawTrails(g, c, S.B, VX());
    S.fx.draw(g, null, 'front', 'ui', VX());
    if (S.v.vig) vignette(g, [rect[0] - 30, rect[1] - 30, rect[2] + 60, rect[3] + 60], S.v.vig, [0, 30, 30]);
    if (S.v.clink > 0.3 && k === 'hello') { const q = S.B.at(c, 'AccB0'); if (q) txt(g, 'clink', q[0] + 26, q[1] - 10, 9, '#fff4c2', { sw: 0.3 }); }
    // the placed pet's icon flies to the pen chip
    if (S.icon && k === 'place') { const e = clamp((S.t - S.icon.t) / (0.45 * S.bd)); if (e < 1) { const x = lerp(S.icon.x0, PENCHIP[0], EZ.io(e)), y = lerp(S.icon.y0, PENCHIP[1], EZ.io(e)) - 60 * bump(e); g.save(); g.globalCompositeOperation = 'lighter'; glowDot(g, x, y, 14, [94, 230, 255], 0.9); g.restore(); paw(g, x, y); } }
    for (const h of S.hearts || []) { const e = (S.t - h.t) / 1; heart(g, h.x, h.y - e * 30, 1.1, '#ff5a8a', 1 - e); }
    cursor(g, S.cur[0], S.cur[1], S.press);
    if (!thumb && on('layers')) {
      dashRect(g, [VIEW[0], VIEW[1], VIEW[2], VIEW[3]], 'rgba(255,255,255,.7)', 'card ViewportFrame: live pet');
      tag(g, 'UI', 'hover: tile goes live, +8 %', 160, 54, 140, 70);
      tag(g, '3D', 'card pet (posed every frame)', 545, 62, VIEW[0] + VIEW[2] - 4, VIEW[1] + 30);
      tag(g, 'UI', 'shadow re-measured from the feet', 545, 300, fq[0] + sw * 0.6, fq[1] + 2);
    }
  },
};
function paw(g, x, y) { // the pet's icon on its way to the pen counter
  g.save(); g.fillStyle = '#ffffff'; g.strokeStyle = '#0d1a2a'; g.lineWidth = 1.4;
  for (const [dx, dy, r] of [[0, 2, 4.6], [-5, -4, 2], [-1.7, -6.5, 2], [1.7, -6.5, 2], [5, -4, 2]]) { g.beginPath(); g.arc(x + dx, y + dy, r, 0, TAU); g.fill(); g.stroke(); }
  g.restore();
}
function padlock(g, x, y, locked, flash) {
  g.save(); g.translate(x, y); g.rotate(-0.05);
  const sh = locked ? 0 : -4;
  g.strokeStyle = '#0d1a2a'; g.lineWidth = 4.5; g.beginPath(); g.arc(0, -4 + sh, 5.5, PI, 0); g.lineTo(5.5, -1 + (locked ? 0 : -2)); g.stroke();
  g.strokeStyle = locked ? '#ffe14d' : '#c9d3e0'; g.lineWidth = 2.2; g.beginPath(); g.arc(0, -4 + sh, 5.5, PI, 0); g.lineTo(5.5, -1 + (locked ? 0 : -2)); g.stroke();
  rr(g, -8, -3, 16, 12, 3); g.fillStyle = locked ? '#ffb31a' : '#8a96a8'; g.fill(); g.strokeStyle = '#0d1a2a'; g.lineWidth = 2; g.stroke();
  if (flash) { g.globalCompositeOperation = 'lighter'; glowDot(g, 0, 0, 18, [255, 230, 120], 0.8 * flash); }
  g.restore();
}
