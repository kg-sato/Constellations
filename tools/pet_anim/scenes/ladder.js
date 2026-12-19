// ---------------------------------------------------------------------------------------------- scene: the tier ladder
// scenes/ladder.js: the five tiers side by side in small stat cards. Each beat plays one tier's signature while the others
// keep their life layer, so the step up from tier to tier is visible. CFG: { cols: [[kind, rarity, tier, opts]], chips }
const LX = 6, LW = 124, LG = 3, CT = 40, CHT = 176;
function colX(i) { return LX + i * (LW + LG); }
function cardRect(i) { return [colX(i) + 5, CT, LW - 10, CHT]; }
function viewRect(i) { return [colX(i), CT - 26, LW, CHT + 8]; } // the ViewportFrame: taller than the card art
// framed like the menu card (menu.js vpCam): feet on a line just above the rarity pill
function colCam(S, a, i) { const r = cardRect(i), v = S.v, hpx = r[3] * 0.42, feet = r[1] + r[3] * 0.585; return cam({ x: 0, y: a.H * 0.5 + (v['ty' + i] || 0), z: 0, yaw: 28, pitch: 9, dist: 16, f: hpx * 16 / a.H, cx: r[0] + r[2] / 2 + (v['shx' + i] || 0), cy: feet - hpx / 2 }); }

const SIG = {
  1(S, p, W, i) { // notice, happy hop, sparkles (Uncommon), slow blink
    const lens = p.cam.pos;
    if (W.u < 0.25) V.notice(p, { u: W.u / 0.25, s: 0.5, t: W.t, on: true, x: () => false }, lens);
    else if (W.u < 0.75) { V.look(p, lens, { speed: 1.8 }); V.happy(p, { u: span(W.u, 0.25, 0.75), s: W.s / 2, t: W.t, on: true, x: (k) => W.x(0.25 + 0.5 * k) }, 0.6); if (W.x(0.5)) { const q = p.at(p.cam, 'Head'); if (q) FXK.sparkles(S, q[0], q[1], 6, '#7dff6a'); } }
    else V.slowBlink(p, { u: span(W.u, 0.75, 1), s: W.s / 4, t: W.t, on: true, x: () => false });
  },
  2(S, p, W, i) { // a fidget, then the trick: four legs spin-hop, swimmers lunge at the glass, chomp twice and barrel-roll; Epic: a UI trail
    const col = RAR[p.rarT].c, sw = p.fam === 'swim';
    if (W.u < 0.3) { V.shake(p, { u: W.u / 0.3, t: W.t, s: W.s * 0.3 }, 14, 8); return; }
    V.look(p, p.cam.pos, { speed: 2 });
    const H = { u: span(W.u, 0.32, 0.9), s: W.s * 0.58, t: W.t, on: true, x: (k) => W.x(0.32 + 0.58 * k) };
    let air;
    if (sw) {
      p.moveTo(0, 1.6 * hold(H.u, 0, 0.5, 0.14), false); p.d.jaw = 34 * (bump(span(H.u, 0.12, 0.26)) + bump(span(H.u, 0.28, 0.42)));
      if (H.u > 0.45) V.happy(p, { u: span(H.u, 0.45, 1), s: H.s * 0.55, t: H.t, on: true, x: () => false });
      air = H.u > 0.5 && H.u < 0.9;
    } else air = V.spinHop(p, H, 1.0);
    if (air && p.rarT === 'Epic') p.trail('tip', p.rig.by.Caudal ? 'Caudal' : p.rig.by.TailTip ? 'TailTip' : 'Tail', [0, 0, 0], col, 0.35, 3);
    if (H.x(0.8)) { const q = proj(p.cam, [p.x, sw ? (p.rig.hover || 0) : 0, p.z]); FXK.ring(S, q[0], q[1], col, { flat: 0.3, size: 8, grow: 4 }); if (!sw) FXK.dust(S, q[0], q[1], 4); }
  },
  3(S, p, W, i) { // wind-up, roar out of the card, land, proud
    const col = RAR[p.rarT].c, lens = p.cam.pos;
    if (W.u < 0.22) { const w = sm(W.u / 0.15); p.d.sq = 1 - 0.13 * w; p.d.bp = 8 * w; p.d.hp = -14 * w; p.d.wing = -34 * w; p.d.ty = 22 * Math.sin(W.t * 9) * w; V.look(p, lens, { speed: 1.4, dp: -10 }); }
    else if (W.u < 0.68) { const R = { u: span(W.u, 0.22, 0.68), s: W.s * 0.46, t: W.t, on: true, x: (k) => W.x(0.22 + 0.46 * k) }, r = hold(R.u, 0.06, 0.8, 0.16); V.roar(p, R); p.moveTo(0, 1.1 * r, false); S.v['rim' + i] = r; S.v['ray' + i] = 1 + 2.4 * r; if (R.x(0.24)) { S.v['shk' + i] = 1; const q = p.at(p.cam, 'Head'); if (q) { FXK.ring(S, q[0], q[1], col, { size: 9, grow: 5, life: 0.45, a: 0.7 }); } } }
    else { const L = span(W.u, 0.68, 1); p.moveTo(0, 1.1 * (1 - EZ.out(L * 3)), false); p.d.sq = L < 0.1 ? 0.8 : 1; V.proud(p, hold(L, 0.15, 1.2, 0.2), 28); S.v['rim' + i] = 0.8 * hold(L, 0.15, 1.2, 0.2); if (W.x(0.7)) { const q = proj(p.cam, [0, 0, 0]); FXK.dust(S, q[0], q[1], 6); S.v['shk' + i] = 0.6; } }
  },
  4(S, p, W, i) { // rise into the shaft, the accessory flips, the blessing, descend
    const lens = p.cam.pos, lev = W.u < 0.25 ? lerp(0.05, 0.24, EZ.io(W.u / 0.25)) : W.u < 0.8 ? 0.24 : lerp(0.24, 0.05, EZ.io(span(W.u, 0.8, 1)));
    V.levitate(p, lev); V.look(p, lens, { speed: 0.8, dp: 8 }); S.v['shaft' + i] = W.u < 0.85 ? sm(W.u / 0.2) : 1 - sm(span(W.u, 0.85, 1));
    const A = span(W.u, 0.25, 0.6); p.d.aFlip = 360 * EZ.io(A); p.d.aY = 0.5 * bump(A); p.d.aSpin = 22 + 300 * bump(A); p.d.hpAdd = -8 * bump(span(W.u, 0.58, 0.7));
    if (W.x(0.6)) { S.v.clink = 1; S.v.clinkAt = i; const q = p.at(p.cam, 'AccB0'); if (q) FXK.sparkles(S, q[0], q[1], 6, '#ffe7a0'); }
    if (W.u > 0.62 && W.u < 0.82) { const b = hold(span(W.u, 0.62, 0.82), 0, 1, 0.3); p.d.lid = 0.9 * b; p.d.hp = 14 * b; }
    if (W.x(0.66)) { const q = p.at(p.cam, 'Body'); if (q) { FXK.ring(S, q[0], q[1], [255, 231, 160], { size: 14, grow: 5, life: 0.6 }); for (let k = 0; k < 7; k++) S.fx.add({ k: 'feather', x: q[0], y: q[1] - 10, vx: (S.R() - 0.5) * 140, vy: -50 - S.R() * 60, ay: 40, drag: 1.6, vr: 4, size: 5, col: [255, 236, 170], life: 1.4, layer: 'front' }); } }
  },
  5(S, p, W, i) { // locked stare, slow blink, taps the glass, blinks out, peeks back in
    const lens = p.cam.pos, col = [40, 255, 230];
    p.d.micro = 0.12; V.look(p, lens, { speed: 0.7 }); S.v['vig' + i] = 0.4;
    if (W.u < 0.18) p.d.lid = 0.12;
    else if (W.u < 0.4) V.slowBlink(p, { u: span(W.u, 0.18, 0.4), s: W.s * 0.22, t: W.t, on: true, x: () => false });
    else if (W.u < 0.7) { const T = { u: span(W.u, 0.4, 0.7), s: W.s * 0.3, t: W.t, on: true, x: (k) => W.x(0.4 + 0.3 * k) }; p.moveTo(0, 1.2 * sm(T.u / 0.2), false); V.tap(p, T); for (const x of [0.35, 0.65]) if (T.x(x)) { const q = p.at(p.cam, p.rig.by.ShinFL ? 'ShinFL' : 'Head'); if (q) { for (let k = 0; k < 2; k++) S.fx.add({ k: 'ripple', x: q[0], y: q[1] + 4, size: 3, grow: 5 + k * 3, col, a: 0.9, life: 0.6 + k * 0.15, flat: 0.8 }); S.v.crack = (S.v.crack || 0) + 1; S.v.crackAt = [q[0], q[1] + 4]; } } }
    else if (W.u < 0.82) { const v = EZ.in(span(W.u, 0.7, 0.8)); p.moveTo(0, 1.2, false); p.d.sx = 1 - 0.9 * v; p.d.sq = 1 + 0.35 * v; p.d.alpha = 1 - v; }
    else { const w = span(W.u, 0.82, 1); S.v.crack = 0; p.moveTo(0, 1.2 * (1 - EZ.io(w)), false); p.d.alpha = sm(w / 0.3); p.d.tilt = -20 * (1 - w); }
  },
};

const SCENE = {
  init(S) {
    S.cols = CFG.cols.map((o, i) => { const a = S.add('t' + (i + 1), new Pet(o[0], Object.assign({ seed: 60 + i, rar: o[1] }, o[3] || {}))); a.rarT = o[1]; a.tier = o[2]; return a; });
    S.cols.forEach((a, i) => { a.cam = colCam(S, a, i); });
    S.cams.main = S.cols[0].cam; S.co = { side: 'right', y0: 300 };
  },
  step(S) {
    const k = S.k, u = S.u;
    S.cols.forEach((a, i) => {
      for (const key of ['rim', 'ray', 'shaft', 'vig']) S.v[key + i] = 0;
      S.v['shk' + i] = Math.max(0, (S.v['shk' + i] || 0) - S.dt * 8); S.v['shx' + i] = Math.sin(S.t * 71) * S.v['shk' + i] * 2.5;
      a.cam = colCam(S, a, i);
      if (a.tier >= 4) { V.levitate(a, 0.05); a.d.aSpin = 22; }
      if (a.tier === 5) { a.d.micro = 0.15; a.d.breath = 0.6; V.look(a, a.cam.pos, { speed: 0.7 }); S.v['vig' + i] = 0.35; }
      if (k === 't' + (i + 1)) SIG[i + 1](S, a, win(S, 0, 1), i);
      else if (k === 'all') { V.look(a, a.cam.pos, { speed: 0.8 }); a.d.tilt = 8 * Math.sin(S.t * 0.9 + i); }
    });
    if (S.k !== 't5') S.v.crack = 0;
    S.v.clink = Math.max(0, (S.v.clink || 0) - S.dt * 3);
    for (let i = 1; i < 4; i++) if (S.cols[i].tier >= 2) FXK.motes(S, cardRect(i)[0] + 10, CT + 40, LW - 30, CHT * 0.4, RAR[S.cols[i].rarT].c);
  },
  draw(g, S, thumb) {
    const t = S.t;
    menuBack(g, t);
    S.cols.forEach((a, i) => {
      const r = cardRect(i), x = colX(i), tc = TIER[a.tier].col, on2 = S.k === 't' + (i + 1);
      // column header: the tier and its rarities
      rr(g, x + 4, 6, LW - 8, 20, 7); g.fillStyle = on2 ? css(tc) : 'rgba(10,20,40,.7)'; g.fill();
      txt(g, TIER[a.tier].name.toUpperCase(), x + LW / 2, 16, 9.5, on2 ? '#0d1a2a' : css(tc), on2 ? { stroke: false } : { sw: 0.25 });
      const shx = S.v['shx' + i] || 0;
      card3D(g, [r[0] + shx, r[1], r[2], r[3]], a.rarT, { name: a.rig.o.name, stars: Math.min(5, a.tier + 1), t, rays: t * 0.15 * (1 + (S.v['ray' + i] || 0)), rayK: (a.tier >= 3 ? 1.3 * (1 + (S.v['ray' + i] || 0)) : 0.7) * VX(), tilt: -0.04 });
      if (S.v['shaft' + i]) { const s = S.v['shaft' + i] * 0.45 * VX(), cx = r[0] + r[2] / 2, gr = g.createLinearGradient(0, r[1], 0, r[1] + r[3] * 0.66); gr.addColorStop(0, css([255, 250, 220], s)); gr.addColorStop(1, css([255, 250, 220], 0)); g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = gr; g.beginPath(); g.moveTo(cx - 14, r[1]); g.lineTo(cx + 14, r[1]); g.lineTo(cx + 40, r[1] + r[3] * 0.66); g.lineTo(cx - 40, r[1] + r[3] * 0.66); g.closePath(); g.fill(); g.restore(); }
      const c = a.cam, fq = proj(c, [a.x, 0, a.z]), sw = c.f * (a.rig.parts[0].s[0] * 0.75) / fq[2], lift = Math.max(0, a.y + (a.rig.hover || 0));
      g.save(); g.globalAlpha = 0.45 / (1 + lift * 0.9) * a.d.alpha; g.fillStyle = '#081426'; g.beginPath(); g.ellipse(fq[0], fq[1] + 2, sw * (1 - Math.min(0.5, lift * 0.25)), sw * 0.22, 0, 0, TAU); g.fill(); g.restore();
      const v = viewRect(i); g.save(); g.beginPath(); g.rect(v[0], v[1], v[2], v[3]); g.clip();
      const rim = S.v['rim' + i] || 0;
      render(g, c, [a], { ink: 1.6, rim: rim > 0.02 ? RAR[a.rarT].c : null, rimA: 0.85 * rim, rimW: 4 });
      g.restore();
      drawTrails(g, c, a, VX());
      if (S.v['vig' + i]) vignette(g, [r[0] - 10, r[1] - 10, r[2] + 20, r[3] + 20], S.v['vig' + i], [0, 30, 30]);
      if (a.tier === 5 && S.v.crack) { const q = S.v.crackAt; g.save(); g.strokeStyle = 'rgba(160,255,240,.85)'; g.lineWidth = 1.1; g.beginPath(); for (let j = 0; j < 5; j++) { const an = j * 1.3 + 0.4; g.moveTo(q[0], q[1]); g.lineTo(q[0] + Math.cos(an) * 8 * S.v.crack, q[1] + Math.sin(an) * 6 * S.v.crack); } g.stroke(); g.restore(); }
      // what this tier adds (every tier keeps everything to its left)
      const chips = CFG.chips[i];
      chips.forEach((s, j) => { const y = CT + CHT + 22 + j * 17; rr(g, x + 4, y - 7, LW - 8, 14, 5); g.fillStyle = j === 0 ? 'rgba(10,20,40,.82)' : 'rgba(10,20,40,.6)'; g.fill(); txt(g, s, x + LW / 2, y, 7.4, j === 0 ? css(tc) : '#e8f1ff', { sw: 0.2 }); });
    });
    S.fx.draw(g, null, 'back', 'ui', VX()); S.fx.draw(g, null, 'front', 'ui', VX());
    if (S.v.clink > 0.3) { const a = S.cols[S.v.clinkAt || 3], q = a.at(a.cam, 'AccB0'); if (q) txt(g, 'clink', q[0] + 20, q[1] - 8, 8, '#fff4c2', { sw: 0.3 }); }
  },
};
