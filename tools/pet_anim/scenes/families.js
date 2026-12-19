// ---------------------------------------------------------------------------------------------- scene: body families
// scenes/families.js: one pet per body family runs the same verbs side by side, so the board shows how each verb maps
// onto each skeleton. CFG: { cells: [[kind, family label, count, rarity, camera yaw]] }
const COLS = 4, CW = 156, CH = 160, X0 = 8, Y0 = 30;
function cellRect(i) { const c = i % COLS, r = Math.floor(i / COLS); return [X0 + c * (CW + 1), Y0 + r * (CH + 5), CW, CH]; }
// long or wide bodies (serpents, bugs, round pets) are framed by their length as well as their height
function sizeOf(a) {
  let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
  for (const p of a.rig.parts) { const m = a.B[p.id]; if (!m || p.hidden) continue; for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const w = mPt(m, sx * p.s[0] / 2, 0, sz * p.s[2] / 2); x0 = Math.min(x0, w[0]); x1 = Math.max(x1, w[0]); z0 = Math.min(z0, w[2]); z1 = Math.max(z1, w[2]); } }
  return Math.max(a.H, 0.62 * Math.max(x1 - x0, z1 - z0));
}
function cellCam(a, r) { return fitCam({ x: 0, y: a.H * 0.46, z: 0, yaw: a.camYaw || 30, pitch: 12, dist: 16, px: r[3] * 0.44, h: a.size, cx: r[0] + r[2] / 2, cy: r[1] + r[3] * 0.58 }); }

const SCENE = {
  init(S) {
    S.cells = CFG.cells.map((o, i) => { const a = S.add(o[0], new Pet(o[0], { seed: 40 + i, rar: o[3] })); a.rarT = o[3]; a.camYaw = o[4]; a.home = a.faceT; a.size = sizeOf(a); return a; });
    S.cells.forEach((a, i) => { a.cam = cellCam(a, cellRect(i)); });
    S.cams.main = S.cells[0].cam;
  },
  step(S) {
    const k = S.k, u = S.u;
    S.cells.forEach((a, i) => {
      const c = a.cam, lens = c.pos, f = a.fam, W = win(S, 0, 1);
      if (k === 'breathe') { a.d.breath = 1.25; }
      if (k === 'look') { const side = u < 0.5 ? 1 : -1, h = hold(u, 0.05, 0.95, 0.1); if (h > 0.02) V.look(a, [a.x + side * 6, a.H * 0.9, a.z + 4], { speed: 1.4, body: 0.2 * h }); }
      if (k === 'move') {
        // each family's locomotion round a small loop; the gait comes from the distance covered
        const ang = u * TAU, r = 1.3, x = Math.sin(ang) * r, z = (Math.cos(ang) - 1) * r * 0.8;
        a.moveTo(x, z, false); a.faceT = Math.atan2(Math.cos(ang), -0.8 * Math.sin(ang));
        if (f === 'flyer') { V.levitate(a, 0.18); a.d.wing = 10; a.d.flap = 40; a.d.flapHz = 4; a.d.tp = 18; }
        if (f === 'swim') { a.d.swim = 1; a.d.flap = 26; a.d.flapHz = 5; }
        if (f === 'serpent') a.d.swim = 1;
        if (f === 'round') V.hop(a, { u: (u * 4) % 1, s: S.bd / 4, t: W.t, on: true }, 0.5);
        if (f === 'bird') { a.d.hpAdd += 6 * Math.sin(S.t * 14); }
      }
      if (k === 'notice') { a.moveTo(0, 0, false); a.faceT = a.home; V.notice(a, W, lens); }
      if (k === 'happy') { a.moveTo(0, 0, false); V.look(a, lens, { speed: 1.8 }); V.happy(a, win(S, 0.05, 0.95), 0.6); }
      if (k === 'sleep') { a.moveTo(0, 0, false); V.sleep(a, win(S, 0, 0.8)); if (f === 'flyer') { a.d.fold = sm(u / 0.4); a.d.wing = 0; } }
      if (k === 'sleep' && Math.floor(S.t / 0.9 + i * 0.13) !== Math.floor((S.t - S.dt) / 0.9 + i * 0.13) && u > 0.4) { const q = a.at(c, 'Head'); if (q) FXK.zz(S, q[0] + 10, q[1] - 8, { size: 3 }); }
    });
  },
  draw(g, S, thumb) {
    const t = S.t;
    g.fillStyle = '#16233a'; g.fillRect(0, 0, W, H);
    S.cells.forEach((a, i) => {
      const r = cellRect(i), o = CFG.cells[i];
      rr(g, r[0], r[1], r[2], r[3], 10); const gr = g.createLinearGradient(0, r[1], 0, r[1] + r[3]); gr.addColorStop(0, '#8fd0ff'); gr.addColorStop(0.62, '#c6e9ff'); gr.addColorStop(0.63, '#8fd36a'); gr.addColorStop(1, '#5fae48'); g.fillStyle = gr; g.fill();
      g.save(); rr(g, r[0], r[1], r[2], r[3], 10); g.clip();
      shadow(g, a.cam, a); render(g, a.cam, [a], { ink: 1.4 }); drawTrails(g, a.cam, a, VX());
      g.restore();
      rr(g, r[0], r[1], r[2], r[3], 10); g.strokeStyle = 'rgba(10,20,40,.8)'; g.lineWidth = 2; g.stroke();
      txt(g, o[1], r[0] + r[2] / 2, r[1] + 11, 9.5, '#ffffff', { sw: 0.3 });
      txt(g, o[2] + ' of 132 pets', r[0] + r[2] / 2, r[1] + 24, 7.5, '#ffe9a6', { sw: 0.3 });
    });
    S.fx.draw(g, null, 'back', 'ui', VX()); S.fx.draw(g, null, 'front', 'ui', VX());
    txt(g, 'Same verbs, eight skeletons', W / 2, 14, 11, '#9dff3c', { sw: 0.25 });
  },
};
