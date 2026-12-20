"""After-fall storyboards v3 (2026-12-20, Aeolus' storm clouds) -> review canvas cards.

The owner on the v5 build: "It doesnt really make sense for a jar to be there, could it be something else? The
animations arent the best and the storyline is kind of hard to follow", and chose storm clouds. One cause now drives
everything: Aeolus' storm sweeps up three wild sky pets into little storm clouds, his gust knocks the player down, the
clouds fall too and land round the crash, the player picks one and swipes it away, and the wind takes the other two.

Writes thirteen boards to qa/canvas/10-motion-storyboards/ (v3-01-flying.html .. v3-11-repeat-landing.html) plus
v3-index.md. It reuses the v2 engine (tools/storyboard_v2.py on tools/storyboard_cards.py) and adds: the storm cloud
(slab purples from UITheme.Looks.slab with a sky-blue rim, the pet's silhouette inside, lightning in the pet's
PetsConfig rarity colour), one caption per story beat (a slab-purple ribbon), pose keys (pk: the limbs blend from one
named pose to the next inside a shot, for anticipation and follow-through), a spiral suction wind and a palette swatch.
Aeolus' board cloud and the storm sky use the same slab purples; each section's sky uses ZonesConfig's colours.

    python tools/storyboard_v3.py            # write the cards and the index, check them, smoke-run each card in node
    python tools/storyboard_v3.py --no-smoke
"""
import html
import json
import re
import sys

import storyboard_cards as v1
import storyboard_v2 as v2
from storyboard_v2 import E, T, WING, PLAYER, AEOLUS, ZONE_NAMES, FX, beat, hero, pet, note, snd, swap

OUT = v1.OUT
STATUS = "PLAN v3"
v1.STATUS[STATUS] = "remade"
v1.TYPES |= {"scloud", "cap", "swatch", "swirl"}
v1.NEEDS.update({"scloud": v1.XY, "swirl": v1.XY, "cap": ("v",)})

# UITheme.Looks.slab (PANEL_LOOK "slab", owner 2026-12-19) and ZonesConfig Breeze Valley's sky: the only cloud colours
SLAB = {"panel": "#9d5cf4", "edge": "#2a0c66", "wall": "#4f21a8", "box": "#a97eff", "well": "#5b2bbe", "tray": "#8c66e6",
        "row": "#d4bfff", "track": "#35168a"}
SKYB = "#78beff"
TIER = {"chick": "common", "bunny": "uncommon", "puppy": "rare", "robin": "epic", "piglet": "legendary"}
FACES = {"wide", "shock", "awe", "grit", "strain", "dazed", "ouch", "grin", "happy", "sad", "squint", "yell", "smile"}
# board-only 2D poses, the same nine numbers as v2's HP table: lean, left arm [shoulder, elbow], right arm,
# left leg [hip, knee], right leg (degrees from straight down, + = away from the body, - = across it)
V3_POSES = {
    "reachOut": [10, 40, 15, 140, 0, 10, 20, 12, 30], "point": [4, 12, 0, 95, 0, 6, 0, 8, 0],
    "swipeReady": [-14, 140, 20, -140, -20, 20, -14, 12, 6], "swipe": [12, -70, 0, 75, -4, 12, 0, 26, -10],
    "swipeFollow": [18, -100, 10, 105, 10, 8, 0, 30, -16], "swipeBack": [-16, 105, 10, -85, 0, 28, -12, 10, 0],
    "push": [10, -88, 12, 92, -12, 30, -10, 6, 0], "shield": [-14, 95, -120, 95, -120, 16, -10, 18, -12],
}
# the same poses for the builder, in BodyPose.luau's degree format (Root/Waist/Neck pitch-yaw-roll, arms V(swing, 0, out))
BODYPOSE = {
    "sputter": "NEW · Waist V(-10) · Neck V(-18) (head drops) · LArm V(-10, 0, -25), RArm V(-10, 0, 25) (arms sag) · Elbows 15 · LLeg V(10, 0, -5), RLeg V(14, 0, 5), Knees -25 · FlightAdd at 0.3 strength",
    "reachOut": "NEW · Waist V(12, -15) · Neck V(20, -20) (eyes up on the clouds) · RArm V(150, 0, 25), RElbow 5 (hand open) · LArm V(40, 0, -35), LElbow 30 · LLeg V(-20, 0, -8), RLeg V(-35, 0, 8) (legs trail) · LKnee -40, RKnee -20",
    "swipeReady": "NEW (anticipation) · RootDrop 0.3 (knees bent, feet planted) · Waist V(-6, -40) (twist away from the cloud) · Neck V(-5, 35) (eyes stay on it) · LArm V(150, 0, -55), RArm V(140, 0, -20) (both hands high on the far side) · LElbow 25, RElbow 35 · LLeg V(-12, 0, -16), RLeg V(18, 0, 14) · LKnee -30, RKnee -45 · wings Flare",
    "swipe": "NEW (contact) · RootDrop 0.35 · Waist V(-18, 35) (twists through) · Neck V(-15, -10) · LArm V(60, 0, 40) (across the chest) · RArm V(45, 0, 70) · Elbows 5-10 · LLeg V(-20, 0, -14), RLeg V(35, 0, 10) (weight onto the front foot) · LKnee -20, RKnee -55 · one forward wing beat (FlightAdd 1.4, once)",
    "swipeFollow": "NEW (follow-through, 0.2 s, then settles to stand in 0.25 s) · RootDrop 0.2 · Waist V(-8, 55) · Neck V(0, -20) · LArm V(95, 0, 70), RArm V(110, 0, 80), Elbows 20 · LLeg V(-25, 0, -12), RLeg V(28, 0, 12)",
    "swipeBack": "NEW (backhand) · the mirror of swipe: Waist V(-16, -45) · LArm V(55, 0, -75), RArm V(50, 0, -40) · LLeg V(30, 0, -10), RLeg V(-20, 0, 12)",
    "push": "NEW (hold) · RootDrop 0.3 · Waist V(-20, 10) · LArm V(85, 0, -10), RArm V(85, 0, 10) (both arms straight into the cloud), Elbows 10 · LLeg V(-30, 0, -10) (back leg braced), RLeg V(30, 0, 8), RKnee -50 · wings beat fast",
    "shield": "NEW (the fake-out swell) · Root V(10) (leans back), RootDrop 0.25 · Waist V(8) · Neck V(-15, 0, 8) · LArm V(110, 0, -20), RArm V(110, 0, 20), Elbows 120 (forearms in front of the face) · LLeg V(-25, 0, -12) (a step back), Knees -35 / -20",
    "point": "NEW · Waist V(4, 20) · Neck V(-6, 25) · RArm V(80, 0, 35), RElbow 0 (points at the cloud) · LArm V(5, 0, -8)",
    "dazedShake": "REMADE · body as today, plus Neck yaw ±25° three times over 0.6 s (WakeReveal.Step) and LArm V(150, 0, -30), LElbow 120 (a hand rubs the head); today's shake does not show (v5-04 frames 7-12)",
    "headUp": "REUSED in place of crashSprawl · lie on the pile, then headUp (Neck -30°) at each cloud's thud and back down in 0.15 s; crashSprawl's diagonal read as a still black shape for 7 frames (v5-03 15-21)",
}


JS_V3 = r"""
// ---- v3 (2026-12-20, owner: storm clouds instead of jars): Aeolus' storm clouds, one caption per beat, pose keys ----
const SLAB = __SLAB__; // UITheme.Looks.slab
const SKYB = '__SKYB__'; // ZonesConfig Breeze Valley Sky
GUIDE.swatch = 1;
const TL_KEEP = { 5: 1, 7: 1 }; // the repeat strip: PICK and WIND always play
Object.assign(HP, __V3_POSES__);
AIR.reachOut = 1;
// pk = [[k, pose, face?], ...]: inside a shot the limbs blend from one named pose to the next (eased), the face switches halfway;
// shk = an extra head shake (degrees)
const heroV2 = R.hero;
R.hero = (ctx, o, t) => {
  if (o.pk && o.pk.length) {
    const ks = o.pk; let i = 0;
    while (i < ks.length - 1 && o.k >= ks[i + 1][0]) i++;
    const A = ks[i], B = ks[Math.min(i + 1, ks.length - 1)];
    const u = B === A || o.k <= A[0] ? 0 : EASE.io(clamp((o.k - A[0]) / Math.max(1e-6, B[0] - A[0])));
    const pa = HP[A[1]] || HP.stand, pb = HP[B[1]] || HP.stand, p = pa.map((v, j) => v + (pb[j] - v) * u), q = u < 0.5 ? A : B;
    o = Object.assign({}, o, { pose: q[1] });
    if (q[2]) o.face = q[2];
    if (o.lean == null) o.lean = p[0];
    if (!o.aL) o.aL = [p[1], p[2]];
    if (!o.aR) o.aR = [p[3], p[4]];
    if (!o.lL) o.lL = [p[5], p[6]];
    if (!o.lR) o.lR = [p[7], p[8]];
  }
  if (o.shk) o = Object.assign({}, o, { tilt: (o.tilt || 0) + Math.sin(t * 21) * o.shk });
  heroV2(ctx, o, t);
};

// ---- the storm cloud: slab-purple puffs, a sky-blue rim, a dark hollow with the pet's silhouette, rarity lightning ----
const PUFFS = [[-0.62, 0.1, 0.3], [-0.36, -0.14, 0.36], [0, -0.24, 0.4], [0.36, -0.12, 0.35], [0.64, 0.1, 0.28], [-0.32, 0.22, 0.34], [0.32, 0.22, 0.34], [0, 0.26, 0.36]];
const SILC = document.createElement('canvas'); SILC.width = 160; SILC.height = 160;
function petSil(ctx, sp, x, y, S, rim, t) { // black with a thin rim of the cloud's light (RescueCages' silhouette look)
  const c = SILC.getContext('2d'), Q = 56, k = S / Q;
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.clearRect(0, 0, 160, 160);
  c.save(); c.translate(80, 130);
  if (sp === 'piglet') { c.beginPath(); c.rect(-80, -Q * 0.74, 160, 160); c.rect(Q * 0.1, -Q * 1.4, 80, 160); c.clip(); } // no balloon string in the shape
  (PET_DRAW[sp] || PET_DRAW.chick)(c, Q, PETS[sp] || PETS.chick, { bal: 0 }, t, 3); c.restore();
  c.globalCompositeOperation = 'source-in'; c.fillStyle = rim; c.fillRect(0, 0, 160, 160);
  for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1]]) ctx.drawImage(SILC, x - 80 * k + dx * 2.5 * k, y - 130 * k + dy * 2.5 * k, 160 * k, 160 * k);
  c.fillStyle = '#0c0a1e'; c.fillRect(0, 0, 160, 160);
  ctx.drawImage(SILC, x - 80 * k, y - 130 * k, 160 * k, 160 * k);
}
function bolt(ctx, x, y, a, len, c, lw, seed) {
  let bx = x, by = y; ctx.beginPath(); ctx.moveTo(bx, by);
  for (let i = 1; i <= 4; i++) { const f = len / 4, j = (rnd(seed + i * 3.1) - 0.5) * len * 0.55; bx += Math.cos(a) * f - Math.sin(a) * j; by += Math.sin(a) * f + Math.cos(a) * j; ctx.lineTo(bx, by); }
  ctx.strokeStyle = c; ctx.lineWidth = lw; ctx.stroke(); ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = lw * 0.4; ctx.stroke();
}
// x, y = the spot on the ground under it; s = width (fraction of H); sp = the pet inside; c = its rarity colour (c2 + mix: the
// fake-out's climb); g = crackle 0..1 (faint at rest, bright on hover); form 0..1 = boiling up round the pet; clear 0..1 = swiped
// apart; dent = a swipe's squash; hl / sel = hover and picked rings; air = no ground shadow; lift (in s) = the fake-out's rise
R.scloud = (ctx, o, t) => {
  const S = (o.s || 0.28) * H, Q = S * 0.55, form = clamp(o.form == null ? 1 : o.form), clr = clamp(o.clear || 0), dent = clamp(o.dent || 0);
  const g = clamp(o.g == null ? 0.3 : o.g), al = o.al == null ? 1 : clamp(o.al), sh = o.shake || 0, lw = Math.max(0.8, S * 0.02);
  const c = o.c2 ? mixHex(o.c || '#bec4cc', o.c2, o.mix || 0) : (o.c || '#bec4cc');
  if (form < 0.01 || al < 0.01) return;
  ctx.translate(o.x * W, o.y * H);
  if (!o.air) { ctx.globalAlpha = al * (1 - clr); ctx.fillStyle = 'rgba(28,8,70,.28)'; ell(ctx, 0, 0, S * 0.42 * form, S * 0.075); ctx.fill(); }
  if (o.hl) { ctx.save(); ctx.globalAlpha = al * clamp(o.hl); ctx.strokeStyle = o.sel ? '#ffd23f' : '#ffffff'; ctx.lineWidth = o.sel ? 2.4 : 1.6; ell(ctx, 0, 0, S * (o.sel ? 0.46 : 0.5 + 0.03 * Math.sin(t * 6)), S * 0.1); ctx.stroke(); ctx.restore(); }
  const lift = (o.air ? 0 : S * 0.1) + (o.bob === false ? 0 : Math.sin(t * 2.2 + o.x * 9) * S * 0.025) + (o.lift || 0) * S;
  ctx.translate(Math.sin(t * 47 + o.x * 13) * sh * S * 0.03, -lift - Q * 0.75);
  ctx.rotate(((o.rot || 0) + Math.sin(t * 39 + o.x * 5) * sh * 4) * PI / 180);
  ctx.scale(form * (o.sx || 1) * (1 + 0.18 * dent), form * (1 - 0.3 * dent));
  if (g > 0.02) {
    const fl = g * (0.85 + 0.15 * Math.sin(t * 23)), rg = ctx.createRadialGradient(0, 0, Q * 0.1, 0, 0, Q * (1.2 + 0.9 * fl));
    rg.addColorStop(0, hexA(c, 0.6 * fl)); rg.addColorStop(1, hexA(c, 0)); ctx.globalAlpha = al * (1 - clr * 0.5); ctx.fillStyle = rg; ctx.fillRect(-Q * 2.4, -Q * 2.4, Q * 4.8, Q * 4.8);
  }
  const out = clr * Q * 1.3, pa = al * (1 - clr);
  const at = (px, py) => { const n = Math.hypot(px, py) || 1; return [px * Q + px / n * out, py * Q + py / n * out]; };
  ctx.globalAlpha = pa;
  for (const [px, py, r] of PUFFS) { const [x, y] = at(px, py); ctx.fillStyle = SLAB.edge; ell(ctx, x, y + Q * 0.04, r * Q + lw * 1.4, r * Q * 0.72 + lw * 1.4); ctx.fill(); }
  for (const [px, py, r] of PUFFS) { const [x, y] = at(px, py); ctx.fillStyle = SLAB.wall; ell(ctx, x, y + Q * 0.04, r * Q, r * Q * 0.72); ctx.fill(); }
  for (const [px, py, r] of PUFFS) { if (py > 0.12) continue; const [x, y] = at(px, py); ctx.fillStyle = SLAB.tray; ell(ctx, x - r * Q * 0.08, y - r * Q * 0.1, r * Q * 0.82, r * Q * 0.5); ctx.fill(); }
  for (const [px, py, r] of PUFFS) { if (py > -0.05) continue; const [x, y] = at(px, py); ctx.fillStyle = hexA(SLAB.row, 0.75); ell(ctx, x - r * Q * 0.28, y - r * Q * 0.3, r * Q * 0.32, r * Q * 0.13); ctx.fill(); }
  ctx.strokeStyle = hexA(SKYB, 0.9); ctx.lineWidth = lw * 1.1; ctx.lineCap = 'round';
  for (const [px, py, r] of PUFFS) { if (py > 0) continue; const [x, y] = at(px, py); ctx.beginPath(); ctx.ellipse(x, y + Q * 0.04, r * Q + lw * 0.5, r * Q * 0.72 + lw * 0.5, 0, PI * 1.08, PI * 1.6); ctx.stroke(); }
  const wr = Q * 0.5, wy = Q * 0.06, wa = pa * (1 - clr);
  if (wa > 0.01) {
    ctx.globalAlpha = wa;
    const wg = ctx.createRadialGradient(0, wy - wr * 0.1, 1, 0, wy, wr * 1.15); wg.addColorStop(0, mixHex(mixHex(c, '#ffffff', 0.45), SLAB.track, 0.45 - 0.4 * g)); wg.addColorStop(0.55, mixHex(c, SLAB.track, 0.62 - 0.25 * g)); wg.addColorStop(1, SLAB.edge);
    ctx.fillStyle = wg; ell(ctx, 0, wy, wr * 1.15, wr * 0.82); ctx.fill();
    if (o.sp && (o.sil == null || o.sil > 0)) {
      ctx.save(); ell(ctx, 0, wy, wr * 1.12, wr * 0.8); ctx.clip(); ctx.globalAlpha = wa * clamp(o.sil == null ? 1 : o.sil);
      const wig = (o.wig == null ? 0.4 : o.wig) * Q * 0.06;
      petSil(ctx, o.sp, Math.sin(t * 3.1 + o.x * 7) * wig, wy + wr * 0.6 - Math.abs(Math.sin(t * 4.3 + o.x * 3)) * wig, Q * 0.5 * (o.ps || 1), mixHex(c, '#ffffff', 0.5), t);
      ctx.restore();
    }
    ctx.globalAlpha = pa; ctx.fillStyle = SLAB.wall;
    for (const s of [-1, 1]) { ell(ctx, s * Q * 0.32, wy + wr * 0.74, Q * 0.26, Q * 0.15); ctx.fill(); }
    ell(ctx, 0, wy + wr * 0.88, Q * 0.3, Q * 0.14); ctx.fill();
  }
  const rate = 1.3 + 4 * g, vis = 0.2 + 0.55 * g;
  ctx.save(); ctx.shadowColor = c; ctx.shadowBlur = 3 + 9 * g; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (let i = 0; i < 2 + Math.round(4 * g); i++) {
    const ph = (t * rate + rnd(i + 5) * 9) % 1; if (ph > vis) continue;
    const seed = i * 17 + Math.floor(t * rate + rnd(i + 5) * 9), a = -PI * 0.95 + rnd(seed) * PI * 1.9;
    ctx.globalAlpha = pa * (0.45 + 0.55 * g) * (1 - 0.5 * ph / vis);
    bolt(ctx, Math.cos(a) * Q * 0.8, Q * 0.02 + Math.sin(a) * Q * 0.42, a, Q * (0.25 + 0.35 * g), c, lw * (1 + 0.8 * g), seed);
  }
  ctx.restore();
};
// the storm's suction: a spiral of slab purple and sky blue closing on (x, y)
R.swirl = (ctx, o, t) => {
  const r = (o.r || 0.12) * H, n = o.n || 4; ctx.translate(o.x * W, o.y * H); ctx.globalAlpha = o.al == null ? 0.85 : clamp(o.al); ctx.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    ctx.beginPath();
    for (let j = 0; j <= 22; j++) { const f = j / 22, a = i / n * PI * 2 + f * PI * 1.7 - t * (o.sp || 6), rad = r * (1 - 0.85 * f); ctx.lineTo(Math.cos(a) * rad * 1.3, Math.sin(a) * rad * 0.55); }
    ctx.strokeStyle = i % 2 ? hexA(SKYB, 0.9) : hexA(SLAB.tray, 0.95); ctx.lineWidth = 1 + (i % 2) * 0.8; ctx.stroke();
  }
};
// the beat's one caption: a slab-purple ribbon, white text with an edge-purple outline, top centre (\n = two lines)
R.cap = (ctx, o, t) => { // x defaults to the centre, kept left of the camera map (top right, where v2's sound chips expect it)
  const lines = String(o.v || '').split('\n'), fs = (o.s || 0.06) * H, pop = o.a == null ? 1 : Math.max(0.01, o.u);
  ctx.font = '900 ' + fs + 'px ' + FONT;
  const tw = Math.max(...lines.map((l) => Number(ctx.measureText(l).width) || fs * l.length * 0.56)), w = tw + fs * 1.4, h = fs * (1.18 * lines.length + 0.5);
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x == null ? Math.min(W / 2, W - 76 - w / 2) : o.x * W, (o.y == null ? 0.23 : o.y) * H); ctx.rotate(-1.2 * PI / 180); ctx.scale(pop, pop);
  rr(ctx, -w / 2, -h / 2 + h * 0.12, w, h, h * 0.3); ctx.fillStyle = SLAB.edge; ctx.fill();
  const g = ctx.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, SLAB.box); g.addColorStop(1, SLAB.panel);
  rr(ctx, -w / 2, -h / 2, w, h, h * 0.3); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = Math.max(1.2, fs * 0.12); ctx.strokeStyle = SLAB.edge; ctx.stroke();
  rr(ctx, -w / 2 + fs * 0.35, -h / 2 + fs * 0.18, w - fs * 0.7, fs * 0.32, fs * 0.16); ctx.fillStyle = hexA(SLAB.row, 0.45); ctx.fill();
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  lines.forEach((l, i) => {
    const y = (i - (lines.length - 1) / 2) * fs * 1.18 + fs * 0.05;
    ctx.lineWidth = Math.max(2, fs * 0.28); ctx.strokeStyle = SLAB.edge; ctx.strokeText(l, 0, y); ctx.fillStyle = '#ffffff'; ctx.fillText(l, 0, y);
  });
};
// guide: the palette the clouds use, so a reviewer can check them against the game
R.swatch = (ctx, o) => {
  const items = [['Wall', SLAB.wall], ['Edge', SLAB.edge], ['Tray', SLAB.tray], ['sky rim', SKYB], ['bolts: rarity', o.c || '#ffc428']];
  ctx.font = '800 5px ' + FONT; const ws = items.map(([l]) => (Number(ctx.measureText(l).width) || l.length * 2.6) + 11);
  const x0 = 5, y0 = o.y == null ? H - 13 : o.y * H, bw = ws.reduce((a, b) => a + b, 0) + 30;
  rr(ctx, x0, y0, bw, 10, 2.5); ctx.fillStyle = 'rgba(10,12,18,.84)'; ctx.fill(); ctx.strokeStyle = 'rgba(157,255,60,.5)'; ctx.lineWidth = 0.6; ctx.stroke();
  ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#9dff3c'; ctx.fillText('SLAB', x0 + 3, y0 + 5.2);
  let x = x0 + 26;
  items.forEach(([l, c], i) => { rr(ctx, x, y0 + 2.3, 5.4, 5.4, 1.2); ctx.fillStyle = c; ctx.fill(); ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 0.4; ctx.stroke(); ctx.fillStyle = '#ffffff'; ctx.fillText(l, x + 7, y0 + 5.2); x += ws[i]; });
};
"""

# ZonesConfig Sky / Fog per section (v2 used its own guesses)
ZONE_SKY = [("sky: '#5fb2ff', fog: '#d4ecff'", "sky: '#78beff', fog: '#c8e6ff'"),
            ("sky: '#ffb8e6', fog: '#fff0fa'", "sky: '#ffc8eb', fog: '#ffe1f5'"),
            ("sky: '#3a4a78', fog: '#7a8cb4'", "sky: '#465a8c', fog: '#6e82aa'"),
            ("sky: '#16286a', fog: '#4c6ab0'", "sky: '#1e3278', fog: '#4664aa'"),
            ("sky: '#141440', fog: '#3c4178'", "sky: '#191946', fog: '#3c4178'"),
            ("sky: '#2e0f52', fog: '#7a3aa6'", "sky: '#3c1464', fog: '#6e3296'")]
TLS_V3 = [["FLY", 2.0], ["STORM", 3.0], ["KNOCK", 2.4], ["LAND", 2.6], ["CLUE", 2.8], ["PICK", 4], ["CLEAR", 2.8],
          ["WIND", 2.8], ["GREET", 3.0], ["HOME", 2.2]]


def build_page():
    page, js = v2.build_page()
    page = swap(page, "<h3>NEW VERSION (PLAN 2026-12-19)</h3>", "<h3>NEW VERSION (v3: STORM CLOUDS, 2026-12-20)</h3>")
    page = swap(page, "<th>AEOLUS \u00b7 JARS \u00b7 PETS</th>", "<th>AEOLUS \u00b7 CLOUDS \u00b7 PETS</th>")
    # Aeolus' board cloud and the storm sky in the slab purples instead of v2's own grey-blues
    js = swap(js, "ctx.fillStyle = '#353a58'", "ctx.fillStyle = '#2a0c66'")
    js = swap(js, "ctx.fillStyle = '#565c82'", "ctx.fillStyle = '#4f21a8'")
    js = swap(js, "ctx.fillStyle = 'rgba(170,180,220,.4)'", "ctx.fillStyle = 'rgba(140,102,230,.55)'")
    js = swap(js, "ctx.shadowColor = '#bfe3ff'", "ctx.shadowColor = '#78beff'")
    js = swap(js, "o.dark ? 'rgba(90,96,128,.85)'", "o.dark ? 'rgba(79,33,168,.8)'")
    js = swap(js, "ctx.fillStyle = '#1a1e30'", "ctx.fillStyle = '#2a0c66'")
    for old, new in ZONE_SKY:
        js = swap(js, old, new)
    js = swap(js, "const TLS = [['GUST', 2.2], ['TUMBLE', 2.5], ['CRASH', 1.5], ['DAZED', 2.5], ['PICK', 4], ['UNCORK', 2.5], ['WHISK', 2.5], ['GREET', 3], ['HOME', 2]];",
              "const TLS = " + json.dumps(TLS_V3) + ";")
    js = swap(js, "skip = ri === 1 && i !== 4, lock = ri === 1 && i === 4", "skip = ri === 1 && !TL_KEEP[i], lock = ri === 1 && !!TL_KEEP[i]")
    js = swap(js, "o.gold && ri === 1 && i === 5", "o.gold && ri === 1 && i === 6")
    v3js = (JS_V3.replace("__SLAB__", json.dumps(SLAB)).replace("__SKYB__", SKYB)
            .replace("__V3_POSES__", json.dumps(V3_POSES)))
    js = swap(js, "function inWin(el, k)", v3js + "\nfunction inWin(el, k)")
    return page, js


# ------------------------------------------------------------------------------------------------------------------
# Spec helpers. x / y are fractions of the 16:9 panel, sizes fractions of its height (see storyboard_cards.py).
# ------------------------------------------------------------------------------------------------------------------
def cap(v, a=None, **kw):
    """The beat's one caption. a = when it pops in (fraction of the shot); None = it is already up."""
    if a is None:
        return E("cap", v=v, **kw)
    return E("cap", v=v, a=a, b=min(1.0, a + .14), e="back", on=[a, 1], **kw)


def cap_out(v, b=.3):
    """The caption slides up and fades (it never shares a beat with the next UI fact)."""
    return E("cap", v=v, al=1, y=.23, to={"al": 0, "y": .14}, b=b)


def sc(x, y, s, sp, **kw):
    """A storm cloud holding pet sp, its lightning in that pet's rarity colour."""
    kw.setdefault("c", T[TIER[sp]])
    return E("scloud", x=x, y=y, s=s, sp=sp, **kw)


def hk(x, y, s, keys, **kw):
    """The player with pose keys [[k, pose, face?], ...]."""
    return hero(x, y, s, keys[0][1], pk=[list(k) for k in keys], **kw)


def bars(h=.09, **kw):
    return E("bars", h=h, **kw)


def tv(cx, cy, ax, ay, mm, act, **kw):
    """The top-view camera map, top right as in v2 (the captions keep left of it)."""
    return E("plan", cx=cx, cy=cy, ax=ax, ay=ay, mm=mm, act=act, **kw)


def storm(x, y, s, **kw):
    """A big slab-purple storm cloud in the sky (v1 cloud shape, two layers)."""
    return [E("cloud", x=x, y=y + .03, s=s, c=SLAB["edge"], **kw), E("cloud", x=x, y=y, s=s * .94, c=SLAB["wall"], **kw)]


def site(gy=.6, sea=.48, dark=.2, cols=((.06, .5, 1), (.3, .34, 0), (.95, .44, 1)), **kw):
    """The crash site's island (v2's hero site), the storm still darkening the sky."""
    return [E("zbg", sea=sea, dark=dark), E("site", gy=gy, cols=[list(c) for c in cols], **kw)]


TWO = dict(gy=.52, sea=.42, cols=((.08, .5, 1), (.93, .44, 0)))  # the clear's two-shot dressing
FLY_MAP = [["P", .5, .55, PLAYER], ["c", .64, .45, T["common"]], ["e", .72, .58, T["epic"]], ["L", .8, .44, T["legendary"]]]
STORM_MAP = [["P", .3, .78, PLAYER], ["A", .55, .2, AEOLUS], ["c", .44, .5, T["common"]], ["e", .52, .56, T["epic"]], ["L", .6, .5, T["legendary"]]]
SITE_MAP = [["P", .36, .6, PLAYER], ["c", .56, .34, T["common"]], ["e", .72, .5, T["epic"]], ["L", .62, .74, T["legendary"]]]
TWO_MAP = [["P", .45, .6, PLAYER], ["L", .62, .5, T["legendary"]]]
WIND_MAP = [["P", .3, .62, PLAYER], ["c", .6, .4, T["common"]], ["e", .76, .5, T["epic"]]]
PICK3 = [(.47, .86, .3, "chick"), (.67, .8, .27, "robin"), (.87, .87, .3, "piglet")]  # the pick's arc (v5's framing)
HX, CX, CS = .34, .57, .34  # the clear's two-shot: the player, the picked cloud, its size


# ---- 1. flying ----
B1 = dict(
    id="v3-flying", file="v3-01-flying.html", cap="Wild sky pets!",
    name="1. Flying: wild sky pets, then the stamina runs out",
    trigger="Stamina hits 0 in flight (FlightClient's stall hands over to the cutscene)",
    code="Builder after the owner's OK: src/client/FlightClient.luau (stall hand-over), src/client/Pets/WakeReveal.luau (new first phase 'pets' before 'looms'), src/client/Pets/StormClouds.luau (NEW, WindJars' shape; the three pets fly free here, before the storm takes them), src/client/Flight/BodyPose.luau (NEW sputter), src/client/CameraController.luau (SetCutsceneShot)",
    verdict="Answers 'the storyline is kind of hard to follow': the three pets exist before anything happens to them. You fly with them for a moment, so when the storm takes them in beat 2 you know what was taken.",
    now="v5-01 frames 1-3: the capture opens on the hub grass with the HUD up, so the end of the run never shows; no pet appears before the jars, so nothing on screen says what is being saved.",
    plan="The last gameplay frame: the stamina bar empties and the wings sputter. Cut ahead of the player: three wild sky pets flutter up beside them (one per rescue slot) and the player smiles and waves. Thunder cracks behind; everyone looks back. 2.0 s.",
    poses="flight (reuse) 0.00 s, NEW sputter 0.25 s, flight at half wing strength (wings in hover) 0.50 s, greetHigh (reuse) as a wave 1.09 s, lookBackGust (reuse) 1.49 s. Gaze: forward, then to the pets (Neck yaw +35° to +50°), then back over the left shoulder (Neck yaw 72°).",
    change="New beat. v2 started on Aeolus' gust; the pets only appeared inside jars after the crash.",
    reuse="FlightClient stall hand-over (v2), BodyPose flight and lookBackGust, CameraController.SetCutsceneShot, the existing pet models (PetStyles idles) for the three wild pets",
    beats=[
        beat("Out of stamina", 0.5, "Game flight camera behind and above the player: the last gameplay frame", "Fov 70 (the game camera)",
             "POSE flight, then NEW sputter at 0.25 s: the head drops 18°, the arms sag from 40° to 16°, the legs trail; two weak wing beats. Eyes forward",
             "Three wild sky pets (Sky Chick, Golden Robin, Balloon Piglet) flutter up from below on the right, small",
             "HUD stamina bar drains its last sliver and flashes red; the HUD fades as the letterbox slides in (last 0.2 s)",
             "Wing puffs sputter", "StaminaSputter (existing) · WingFlap (existing, weak, pitch 0.8)",
             [E("zbg", isl=False, clouds=3, cs=40), E("streaks", dir="in", n=14, al=.3, sp=2),
              hk(.5, .5, .58, [[0, "flight"], [.5, "sputter"]], back=True, wst="open", flap=True, air=True, kf={"open": [[0, .8], [1, .45]]}),
              pet(.72, 1.0, .07, "chick", air=True, fly=True, flip=True, to={"y": .6}, e="out"),
              pet(.82, 1.08, .07, "robin", air=True, fly=True, flip=True, to={"y": .7}, a=.15, e="out"),
              pet(.9, 1.15, .06, "piglet", air=True, flip=True, to={"y": .62}, a=.3, e="out"),
              E("bar", x=.5, y=.86, w=.34, h=.045, f=.12, to={"f": 0}, b=.55, c="#ff5a5a", v="STAMINA"),
              E("flash", c="#ff3b3b", al=.25, a=.55, b=.85, on=[.55, .85]),
              bars(0, to={"h": .09}, a=.6, b=1),
              tv(.5, .9, .5, .3, 17, FLY_MAP), snd("StaminaSputter", 0), snd("WingFlap (weak)", .3, 1)]),
        beat("Sky pets fly with you", 0.9, "Cut ahead: the camera flies backwards in front of the player, slightly below; the player on the left third, the pets on the right; a slow drift in", "28 mm · Fov 46",
             "POSE flight at half wing strength (hover): the head turns to the pets (Neck yaw +35°), face happy; a small wave at 0.5 s (RArm up 160°, wrist waggle)",
             "The pets bob beside the player and look back at them: the chick flaps its little wings, the robin glides, the piglet floats on its balloon",
             "CAPTION \"Wild sky pets!\" pops in at 0.3 s (slab-purple ribbon, top centre). Nothing else",
             "Soft sun sparkles; white clouds drift past behind", "PetGreet (existing) ×3, staggered and soft · WindLoop (existing, ducked)",
             [E("zbg", isl=False, clouds=3, cs=24),
              hk(.34, .66, .56, [[0, "hover"], [.5, "hover"], [.65, "wave"]], face="happy", look=1, wst="open", flap=True, air=True, kf={"look": [[0, .2], [.35, 1]]}),
              pet(.62, .52, .1, "chick", air=True, fly=True, flip=True, kf={"y": [[0, .52], [.5, .48], [1, .52]]}),
              pet(.74, .66, .1, "robin", air=True, fly=True, flip=True, kf={"y": [[0, .66], [.5, .7], [1, .66]]}),
              pet(.86, .62, .09, "piglet", air=True, flip=True, kf={"y": [[0, .62], [.5, .58], [1, .62]]}),
              E("bits", kind="star", dir="float", x=.6, y=.45, r=.4, n=8, sz=.02, al=.6),
              cap("Wild sky pets!", .3), bars(), tv(.62, .3, .5, .55, 28, FLY_MAP),
              snd("PetGreet ×3 (soft)", .2), snd("WindLoop (ducked)", 0, 1)]),
        beat("Thunder!", 0.6, "Same framing; the sky behind turns to storm", "28 mm · Fov 46",
             "POSE lookBackGust at 0.1 s: flinches at the thunderclap, the head whips back over the left shoulder (Neck yaw 72°), one arm up; face wide; the wings pull in (open 0.8 to 0.5)",
             "Slab-purple storm clouds roll in from the left; the three pets flinch and huddle closer to the player",
             "Caption stays", "The sky darkens to 45 % storm; one lightning flash behind (white, 0.1 s)",
             "StormGust (existing, a thunder roll) · WindLoop ducks",
             [E("zbg", isl=False, clouds=3, cs=24, dark=0, to={"dark": .45}, b=.6),
              *storm(-.1, .22, .5, to={"x": .18}, b=.7, e="out"), *storm(-.3, .4, .4, to={"x": .02}, b=.8, e="out"),
              E("flash", c="#e8f6ff", al=.5, a=.12, b=.32, on=[.12, .32]),
              hk(.34, .66, .56, [[0, "hover", "happy"], [.15, "lookBackGust", "wide"]], look=-1, wst="open", air=True, kf={"open": [[0, .8], [1, .5]], "up": [[0, 0], [.3, .6]]}),
              pet(.6, .52, .1, "chick", air=True, fly=True, flip=True, to={"x": .55}, b=.6, kf={"rot": [[0, 0], [.2, -12], [.3, 8], [.4, 0]]}),
              pet(.7, .64, .1, "robin", air=True, fly=True, flip=True, to={"x": .64}, b=.6),
              pet(.8, .6, .09, "piglet", air=True, flip=True, to={"x": .73}, b=.6, kf={"rot": [[0, 0], [.2, 10], [.3, -8], [.4, 0]]}),
              cap("Wild sky pets!"), bars(), tv(.62, .3, .5, .55, 28, FLY_MAP), snd("StormGust (thunder roll)", .1)]),
    ],
)

# ---- 2. the storm steals the pets ----
B2 = dict(
    id="v3-storm-steals-pets", file="v3-02-storm-steals-pets.html", cap="The storm stole 3 pets!",
    name="2. The storm steals 3 pets",
    trigger="Straight on from beat 1",
    code="Builder: tools/art/aeolus.py (recolour his cloud to the slab purples), src/client/Pets/StormClouds.luau (NEW: New, Air(i, cf) holds each cloud on the theft path, Show(i, color, bright)), src/client/Pets/WakeReveal.luau (phases looms, suck, swallow, chase), src/client/Flight/BodyPose.luau (NEW reachOut, shield), RevealStage.Bolt (the first crackle)",
    verdict="Answers 'the storyline is kind of hard to follow' and 'a jar doesn't make sense': you see Aeolus' storm suck the three pets in and wrap each in a little storm cloud of his, so every cloud later on has a reason and a pet inside.",
    now="v5-01 frames 4-15: the player is a black blob beside Aeolus (4-6); a static Aeolus glare holds for 4 frames (7-10); then 5 frames of extreme close-ups of his face, the last a crop of eyes and nose under a grey overlay (11-15). No pet is ever shown, so the jars have no reason. Helper: nothing says why Aeolus blows the player down or that the jars hold pets.",
    plan="Wide from behind the group: Aeolus rises out of his storm, all of him in frame with the player and the pets. He breathes in; his storm sucks the three pets toward him and boils up a little storm cloud round each, crackling once in the pet's rarity colour. The player flies after them, one hand out. 3.0 s. His cloud and the three little ones are the game's slab purples with a sky-blue rim (the swatch guide shows them).",
    poses="flight (reuse) seen from behind, wings in hover, 0.00 s; NEW shield (pulled by the suction, forearms up) 1.08 s; NEW reachOut (flies after the clouds, face grit) 2.30 s. Gaze: on Aeolus, then on the gold cloud. Aeolus: Glare, then Puff (aeolus.py poses).",
    change="New beat: the theft. v2 went straight from 'he looms' to the gust and gave his jars no reason; here the cause (pets taken) comes before the effect (you fall).",
    reuse="tools/art/aeolus.py poses Glare and Puff, RevealStage.Bolt (crackle), RescueCages' silhouette code (the pet model in black with a light rim) for the shapes inside the clouds, CameraController.SetCutsceneShot",
    beats=[
        beat("Aeolus rises", 0.8, "Wide from behind and below the group: the player's back small on the left, the pets ahead, Aeolus rising out of his storm in the middle distance. All of him in frame, no face close-up", "24 mm · Fov 53",
             "POSE hover seen from behind: the wings flare (open 0.6 to 1) and the body pulls back 10° as he rises",
             "AEOLUS rises out of his slab-purple storm to the chest (0.6 s, ease out), Glare: V brows, cloud beard, gold laurel; his eyes on the pets",
             "none", "Two lightning flickers inside his cloud; the sky at 45 % storm", "StormGust (existing, thunder roll) · Aeolus 'Hrrmm' (optional voice)",
             [E("zbg", isl=False, clouds=2, cs=14, dark=.45), *storm(.2, .3, .45), *storm(.85, .26, .4),
              E("aeolus", x=.56, y=.6, s=.2, rise=0, to={"rise": 1}, b=.75, e="out", mood="glare"),
              E("flash", c="#e8f6ff", al=.35, a=.5, b=.62, on=[.5, .62]),
              hero(.24, .86, .44, "hover", back=True, air=True, wst="open", flap=True, lean=-6, kf={"open": [[0, .6], [.7, 1]]}),
              pet(.44, .7, .06, "chick", air=True, fly=True), pet(.52, .78, .06, "robin", air=True, fly=True), pet(.62, .72, .055, "piglet", air=True),
              bars(), E("swatch", c=T["legendary"]), tv(.3, .95, .55, .2, 24, STORM_MAP),
              snd("StormGust (thunder roll)", 0), snd("Aeolus 'Hrrmm' (optional)", .45, 1)]),
        beat("He breathes in", 0.8, "Same wide; a slow push in", "24 to 28 mm · Fov 53 to 46",
             "POSE hover to NEW shield at 0.3 s, seen from behind: pulled toward him, the player braces with both forearms up; wings beat hard",
             "AEOLUS breathes in (Puff: cheeks swell 0.2 to 1). His storm sucks: a whirlpool opens round each pet and drags it toward him, spinning",
             "none", "Spiral winds in slab purple and sky blue round each pet; air streaks pulled to his mouth",
             "BreathIn (existing, pitched down 0.6) · WindHiss (existing, rising)",
             [E("zbg", isl=False, clouds=2, cs=14, dark=.45), *storm(.2, .3, .45), *storm(.85, .26, .4),
              E("aeolus", x=.56, y=.6, s=.2, mood="puff", cheeks=.2, to={"cheeks": 1, "s": .22}, e="out"),
              E("streaks", dir="in", x=.56, y=.28, n=14, al=.4, sp=1.5),
              *[E("swirl", x=x, y=y, r=.09, to={"x": x + (.56 - x) * .3, "y": y - .1}, e="in") for x, y in ((.44, .66), (.52, .74), (.62, .68))],
              pet(.44, .7, .06, "chick", air=True, fly=True, to={"x": .48, "y": .6}, e="in", kf={"rot": [[0, 0], [1, 200]]}),
              pet(.52, .78, .06, "robin", air=True, fly=True, to={"x": .53, "y": .66}, e="in", kf={"rot": [[0, 0], [1, -160]]}),
              pet(.62, .72, .055, "piglet", air=True, to={"x": .6, "y": .6}, e="in", kf={"rot": [[0, 0], [1, 120]]}),
              hk(.24, .86, .44, [[0, "hover"], [.35, "shield"]], back=True, air=True, wst="open", flap=True, to={"x": .27}, e="in"),
              bars(), tv(.3, .9, .55, .2, 28, STORM_MAP), snd("BreathIn (pitched down)", 0), snd("WindHiss (rising)", .3, 1)]),
        beat("The clouds swallow them", 0.7, "Medium on the three pets, the camera level with them; Aeolus' cloud fills the top of the frame behind", "35 mm · Fov 38",
             "Off screen (a gasp)",
             "Three small storm clouds boil up round the three pets (0.3 s each, 0.1 s apart) and swallow them. Inside each, the pet's black silhouette; each crackles once in its pet's rarity colour (grey, purple, gold), then settles to a faint crackle",
             "CAPTION \"The storm stole 3 pets!\" pops in at 0.5 s", "Lightning in the rarity colours (RevealStage.Bolt, small); cloud puffs",
             "NEW CloudCrackle ×3 (pitch up per tier) · PetGreet (existing, muffled squeak from inside)",
             [E("zbg", isl=False, clouds=2, cs=14, dark=.45), *storm(.5, .02, 1.1),
              *[pet(x, y, .13, sp, air=True, fly=sp != "piglet", kf={"rot": [[0, -15], [.5, 15], [1, -10]], "al": [[a, 1], [a + .3, 0]]})
                for x, y, sp, a in ((.26, .6, "chick", .05), (.5, .54, "robin", .15), (.74, .62, "piglet", .25))],
              *[sc(x, y + .1, .3, sp, air=True, form=0, kf={"form": [[a, 0], [a + .3, 1]], "g": [[a, 1], [a + .45, .35]]}, ps=1.1)
                for x, y, sp, a in ((.26, .6, "chick", .05), (.5, .54, "robin", .15), (.74, .62, "piglet", .25))],
              cap("The storm stole 3 pets!", .5), bars(), tv(.5, .95, .5, .5, 35, STORM_MAP),
              snd("NEW CloudCrackle ×3", .1), snd("PetGreet (muffled)", .45, 1)]),
        beat("Give them back!", 0.7, "Reverse over Aeolus' shoulder: his cloud's edge soft in the foreground; the three clouds drift toward him; the player flies straight at the camera behind them", "35 mm · Fov 38",
             "POSE NEW reachOut: flies after the clouds with one hand out (RArm forward-up 150°), legs trailing; face grit; eyes on the gold cloud; wings beating hard",
             "The three clouds drift toward Aeolus (off left), crackling faintly; his storm cloud's edge rises in the foreground",
             "Caption stays", "Speed streaks round the player", "WingFlapBig (existing) ×2 · the player's yell (optional voice)",
             [E("zbg", isl=False, clouds=2, cs=14, dark=.45),
              *[sc(x, y, .2, sp, air=True, g=.4, to={"x": x - .22, "y": y - .08}, e="in")
                for x, y, sp in ((.5, .5, "chick"), (.6, .38, "robin"), (.66, .56, "piglet"))],
              hk(.74, .62, .5, [[0, "reachOut", "grit"]], flip=True, look=1, air=True, wst="open", flap=True, to={"y": .64, "s": .54}),
              E("streaks", dir="in", x=.74, y=.5, n=10, al=.3, sp=2.2),
              *storm(.02, .98, .7), cap("The storm stole 3 pets!"), bars(), tv(.2, .5, .75, .55, 35, STORM_MAP),
              snd("WingFlapBig ×2", 0), snd("the player's yell (optional)", .4, 1)]),
    ],
)

# ---- 3. knocked down ----
B3 = dict(
    id="v3-knocked-down", file="v3-03-knocked-down.html", cap="The wind knocks you down!",
    name="3. The gust knocks you down, and the clouds fall too",
    trigger="Straight on from beat 2",
    code="Builder: src/client/Pets/WakeReveal.luau (phases puff, blow, fall, grab; no wingsFail close-up), src/client/Pets/StormClouds.luau (Air(i, cf) on the fall path), src/client/CameraController.luau (SetCutsceneShot: Distance at least 9 studs, whole body and whole cloud in frame), src/client/Flight/BodyPose.luau (gustHit, tumble, flail, grabMiss reused)",
    verdict="Answers 'the storyline is kind of hard to follow': Aeolus blows because you came for his pets, and the same blast knocks his three clouds down with you, so they land beside you for a reason.",
    now="v5-01 16-24 and v5-02: the gust is invisible (only small sparkles, 16-18); the jars never visibly fall (19-22); the camera sits inside the wings (v5-01 23-24, v5-02 4) and inside the black body (v5-02 17-23). Helper: wingsFail is an unreadable feather close-up; in flail and grabMiss the body fills the frame and a jar fills the lens, so the grab doesn't read.",
    plan="Side-on and wide so the cause and the effect share a frame: Aeolus puffs up, blows, and the blast goes through his own three clouds and into the player. Everyone tumbles down together while Aeolus shakes his fist at his lost clouds. The player grabs for the gold cloud and misses by a hair. 2.4 s. No feather close-up: the wings just fold in the blast.",
    poses="NEW reachOut 0.00 s, gustHit (reuse) 0.55 s on contact, tumble (reuse) 0.85 to 1.75 s spinning 280°, flail (reuse) 1.75 s, grabMiss (reuse) 1.95 s, the zap 2.15 s, flail 2.27 s. Gaze: on Aeolus, then the clouds, then the hand reaching for the gold cloud.",
    change="v2's beats 1 and 2 (gust, Icarus tumble) become one: the jars rolling off his cloud become his clouds blown down with you; wingsFail (the feather close-up) is cut; the grab gets a side-on medium with the whole body and the whole cloud in frame.",
    reuse="BodyPose gustHit, tumble, flail, grabMiss; aeolus.py Puff, Blow, FistShake; WakeReveal's fall phase and hitstop; FallWind, StormGust, CloudHit",
    beats=[
        beat("He puffs up", 0.45, "Side-on wide: Aeolus on the left (waist up, not a close-up), his three clouds just in front of him, the player flying in from the right", "28 mm · Fov 46",
             "POSE NEW reachOut (mirrored: the hand reaches left at the clouds); face grit, then wide as he puffs up",
             "AEOLUS Puff: cheeks balloon (0.2 to 1), brows knit, eyes on the player (the anticipation, 0.45 s)",
             "none (the caption comes with the blast)", "Air streaks pulled into his mouth", "BreathIn (existing, pitched down 0.6)",
             [E("zbg", isl=False, clouds=2, cs=14, dark=.45),
              E("aeolus", x=.2, y=.84, s=.24, mood="puff", cheeks=.2, to={"cheeks": 1}, e="out"),
              E("streaks", dir="in", x=.2, y=.42, n=12, al=.35, sp=1.4),
              sc(.4, .5, .14, "chick", air=True, g=.35), sc(.47, .38, .14, "robin", air=True, g=.35), sc(.52, .6, .15, "piglet", air=True, g=.4),
              hk(.8, .64, .46, [[0, "reachOut", "grit"], [.6, "reachOut", "wide"]], flip=True, look=1, air=True, wst="open", flap=True, to={"x": .76}),
              bars(), tv(.5, .95, .5, .4, 28, STORM_MAP), snd("BreathIn (pitched down)", 0)]),
        beat("BLOW", 0.4, "Same side-on wide; a whip-pan follows the player right", "28 mm · Fov 46",
             "POSE reachOut to gustHit at 0.1 s, on contact: folds in half (Waist -42°), arms and legs flung forward; face ouch; the wings fold shut",
             "AEOLUS Blow: a cone of wind slams right, through his own three clouds and into the player; the clouds tumble down and right with them",
             "CAPTION \"The wind knocks you down!\" pops in at 0.5 s", "Hitstop 0.05 s on contact, white flash, camera shake; wind lines and curls",
             "StormGust (existing, the blast) · CloudHit (existing) on the body",
             [E("zbg", isl=False, clouds=3, cs=120, dark=.45),
              E("aeolus", x=.2, y=.84, s=.24, mood="blow"),
              E("gust", x=.3, y=.46, x2=1.04, y2=.56, w=.42, n=14),
              sc(.4, .5, .14, "chick", air=True, g=.6, rot=0, to={"x": .62, "y": .8, "rot": 80}, e="in"),
              sc(.47, .38, .14, "robin", air=True, g=.6, rot=0, to={"x": .72, "y": .7, "rot": -70}, e="in"),
              sc(.52, .6, .15, "piglet", air=True, g=.7, rot=0, to={"x": .66, "y": .96, "rot": 110}, e="in"),
              hk(.76, .64, .46, [[0, "reachOut", "wide"], [.25, "gustHit", "ouch"]], flip=True, look=1, air=True, wst="fold", rot=0, to={"x": .84, "y": .7, "rot": -35}, e="out"),
              E("flash", al=.6, a=.2, b=.5, on=[.2, .5]), E("shake", amp=5),
              cap("The wind knocks you down!", .5), bars(), note("hitstop 0.05 s on contact"), tv(.5, .95, .5, .4, 28, STORM_MAP),
              snd("StormGust (blast)", 0), snd("CloudHit", .25, 1)]),
        beat("Falling together", 0.9, "Wide side-on, the camera falling with them: the player tumbling in the centre, the clouds tumbling round them, Aeolus small and high on the left", "24 mm · Fov 53",
             "POSE tumble (Waist -28°, knees -100°) spinning 280°; wings folded; face wide; eyes on the clouds",
             "The three clouds tumble down with the player, crackling. AEOLUS, small above: sees his clouds go and shakes his fist (FistShake)",
             "Caption stays", "Speed streaks upward (falling); cloud wisps", "FallWind (existing) · NEW CloudCrackle (tumbling)",
             [E("zbg", isl=False, clouds=4, rush=1.2, dark=.35),
              E("aeolus", x=.14, y=.3, s=.07, mood="fist"), E("streaks", dir="up", n=12, al=.3),
              hero(.5, .5, .38, "tumble", face="wide", air=True, wst="fold", to={"y": .6}, e="lin", kf={"rot": [[0, 0], [1, 280]]}),
              sc(.3, .58, .14, "chick", air=True, g=.4, kf={"rot": [[0, 0], [1, -120]], "y": [[0, .5], [1, .66]]}),
              sc(.7, .44, .14, "robin", air=True, g=.4, kf={"rot": [[0, 0], [1, 140]], "y": [[0, .4], [1, .56]]}),
              sc(.64, .8, .15, "piglet", air=True, g=.45, kf={"rot": [[0, 20], [1, -90]], "y": [[0, .74], [1, .86]]}),
              cap("The wind knocks you down!"), bars(), tv(.5, .95, .5, .5, 24, [["P", .5, .5, PLAYER], ["A", .2, .1, AEOLUS]], view="side"),
              snd("FallWind", 0), snd("NEW CloudCrackle (tumbling)", .3, 1)]),
        beat("Grab... miss!", 0.65, "Medium side-on, falling: the camera 9 studs off so the whole body and the whole cloud stay in frame (never inside a wing)", "35 mm · Fov 38",
             "POSE flail, then grabMiss at 0.3 (one arm straight at the cloud, eyes on the hand); the fingers close on wisps at 0.55; the cloud zaps the hand: face ouch and the arm snaps back into flail (the follow-through)",
             "The gold cloud (the piglet's) drifts just out of reach and zaps the hand once in gold",
             "Caption stays", "A small gold spark at the fingertips; the island rushes up from below in the last 0.2 s",
             "NEW CloudCrackle (zap) · Heartbeat (existing, one beat)",
             [E("zbg", isl=False, clouds=3, rush=1.4, dark=.3, sea=1.3, to={"sea": .9}, a=.65, b=1, e="in"),
              hk(.4, .62, .52, [[0, "flail", "wide"], [.3, "grabMiss", "wide"], [.62, "grabMiss", "ouch"], [.8, "flail", "ouch"]], look=1, air=True, wst="fold"),
              sc(.68, .7, .2, "piglet", air=True, kf={"g": [[0, .4], [.5, .4], [.58, 1], [.75, .5]], "x": [[0, .66], [1, .72]]}),
              E("bits", kind="spark", c=T["legendary"], dir="out", x=.6, y=.5, r=.1, n=8, sz=.025, a=.55, b=.9, on=[.55, .9]),
              cap("The wind knocks you down!"), bars(), tv(.5, .95, .5, .45, 35, [["P", .45, .5, PLAYER], ["L", .62, .45, T["legendary"]]], view="side"),
              snd("NEW CloudCrackle (zap)", .55), snd("Heartbeat", .2, 1)]),
    ],
)

# ---- 4. the clouds land ----
DROP = [(.54, .8, .22, "chick", 0.0), (.72, .84, .25, "robin", .25), (.88, .92, .28, "piglet", .5)]


def drop(x, y, s, sp, a):
    land = a + .14
    return [sc(x, y, s, sp, g=.3, kf={"y": [[0, -.3], [a, -.3], [land, y], [land + .06, y - .04], [land + .14, y]],
                                      "dent": [[0, 0], [land, 0], [land + .02, .8], [land + .12, 0]]}),
            E("dust", x=x, y=y + .01, r=.12, c="#d4bfff", a=land, b=min(1, land + .35), on=[land, min(1, land + .35)])]


B4 = dict(
    id="v3-clouds-land", file="v3-04-clouds-land.html", cap="The storm clouds fell too!",
    name="4. Crash, and the storm clouds land round you",
    trigger="Straight on from beat 3",
    code="Builder: src/client/Pets/StormClouds.luau (Bounce(i): squash, one bounce, settle hovering 1 stud up; Place[i] round the pile), src/client/Pets/WakeReveal.luau (crash, thuds, wake), src/client/Pets/WakeSets.luau (hero site, kept), src/client/Flight/BodyPose.luau (belly, lie, headUp, sitUp, leanListen reused; dazedShake remade)",
    verdict="Answers the owner: the clouds land in plain sight one after another while the player reacts to each thud, so you know where they came from. Keeps what worked in v5 (the octagon top-down, the impact, the sit-up).",
    now="v5-03 and v5-04 (the helper's strongest sheets; the octagon top-down and the impact stay): but the drop reads as a horizontal slide (v5-03 11-12), the player lies still on the diagonal for 7 frames while the jars land (15-21) and the camera ends inside the body (24); the sit-up is a black crouched blob with a tiny face (v5-04 4-6) and the head shake never shows across 6 frames of one pose (7-12).",
    plan="Top-down: the belly-flop into the soft pile. Then a low wide: the three clouds drop in one by one and squash down round the player, who flinches at every thud. The player sits up, shakes the head three big times, then hears something in the gold cloud. 2.6 s.",
    poses="belly (reuse) 0.30 s, lie + headUp at each thud 0.64 / 0.84 / 1.04 s (reuse, replaces crashSprawl), sitUp (reuse) 1.30 s, dazedShake (REMADE: three ±25° head shakes) 1.50 s, leanListen (reuse) 2.10 s. Gaze: dazed, then snaps to the gold cloud (Neck yaw 58°).",
    change="v2's crash (belly-flop, jars thud down) and dazed beats merge into one board; jars become clouds that squash and hover instead of clinking; the player now reacts to each landing; the shake is three big head turns.",
    reuse="WakeSets hero site and the octagon top-down (v5), BodyPose belly, lie, headUp, sitUp, leanListen; LandingBoom, BodyThud, CloudShatter, CloudHit, WakeChime",
    beats=[
        beat("Crash", 0.5, "Top-down over the crash site (kept from v5: the octagon island, the soft pile in the middle)", "28 mm · Fov 46, straight down",
             "POSE belly into the pile at 0.3 s (seen from above, the back to the camera); bounces once as the pile dents",
             "none yet (the clouds are still falling)", "none",
             "Impact ring, a burst of the section's soft cover, white flash 0.1 s, camera shake; hitstop 0.08 s",
             "LandingBoom + BodyThud (existing) · CloudShatter (existing) as a soft poof",
             [E("zbg", down=True), E("sitetop", x=.5, y=.55, r=.36),
              hero(.5, .2, .12, "belly", back=True, air=True, wst="fold", to={"y": .5, "s": .26}, b=.6, e="in"),
              E("ring", x=.5, y=.55, r=.06, to={"r": .4}, a=.6, b=1, fade=True, c="#ffffff", on=[.6, 1]),
              E("cover", x=.5, y=.55, r=.4, n=26, a=.6, b=1, on=[.6, 1]),
              E("flash", al=.6, a=.6, b=.85, on=[.6, .85]), E("shake", amp=4, a=.6, on=[.6, 1]),
              bars(), note("hitstop 0.08 s"), snd("LandingBoom + BodyThud", .6), snd("CloudShatter (soft poof)", .65, 1)]),
        beat("Thud, thud, thud", 0.8, "Low wide at knee height near the island's edge: the pile and the player left of centre, room on the right", "24 mm · Fov 53",
             "POSE lie on the pile; at each thud the head lifts (headUp) and drops back (three flinches)",
             "The three storm clouds drop in one by one (0.0, 0.2, 0.4 s): each squashes on landing, bounces once and settles hovering just above the grass in an arc round the player: grey (chick) behind, purple (robin) right, gold (piglet) in front",
             "CAPTION \"The storm clouds fell too!\" pops in at 0.66 s, after the last thud",
             "A lilac puff ring and a small thunder pop under each cloud; the faint crackle starts",
             "CloudHit (existing, pitched down) ×3 + a short StormGust thunder pop each",
             [*site(gy=.6, sea=.46), E("pile", x=.3, y=.9, w=.42, h=.2, dent=.6),
              hero(.3, .74, .4, "belly", air=True, rot=-90, face="dazed", wst="droop",
                   kf={"tilt": [[0, 0], [.14, 0], [.18, -25], [.3, 0], [.39, 0], [.43, -25], [.55, 0], [.64, 0], [.68, -25], [.8, 0]]}),
              *[el for x, y, s, sp, a in DROP for el in drop(x, y, s, sp, a)],
              cap("The storm clouds fell too!", .66), bars(), tv(.2, .95, .4, .55, 24, SITE_MAP),
              snd("CloudHit + thunder pop ×3", .14)]),
        beat("Sit up, dazed", 0.7, "Eye level in front of the pile, medium: the whole body, head room above", "35 mm · Fov 38",
             "POSE sitUp (0.0 to 0.25), then REMADE dazedShake: three big head shakes (±25°), spiral eyes, one hand rubbing the head",
             "The gold cloud hovers just behind the player's right shoulder, crackling faintly",
             "Caption stays", "Three little stars circle the head", "WakeChime (existing, soft)",
             [*site(gy=.58, sea=.44, cols=((.08, .62, 1), (.9, .55, 0))), E("pile", x=.42, y=1.04, w=.8, h=.26),
              sc(.76, .84, .3, "piglet", g=.3),
              hk(.42, .98, .74, [[0, "sitUp", "dazed"], [.3, "dazedShake", "dazed"]], leaf=True, wst="droop", kf={"shk": [[0, 0], [.3, 0], [.35, 18], [.95, 18], [1, 0]]}),
              E("bits", kind="star", dir="swirl", x=.42, y=.3, r=.1, n=5, sz=.03, a=.3, on=[.3, 1]),
              cap("The storm clouds fell too!"), bars(), tv(.42, .95, .42, .58, 35, SITE_MAP), snd("WakeChime (soft)", 0)]),
        beat("What's in there?", 0.6, "Same eye level; the camera slides right so the player (left) and the gold cloud (right) share the frame", "35 mm · Fov 38",
             "POSE leanListen: the head snaps to the cloud at 0.1 (Neck yaw 58°), a hand cupped at the ear; face wide; then leans in 10°",
             "The gold cloud crackles; inside it the piglet's silhouette bumps against the cloud wall and squeaks",
             "Caption stays", "Gold crackle on the cloud's edge", "NEW CloudCrackle · PetGreet (existing, muffled, from inside)",
             [*site(gy=.58, sea=.44, cols=((.05, .62, 1), (.93, .5, 0)), pan=0, to={"pan": .1}), E("pile", x=.36, y=1.04, w=.7, h=.26, to={"x": .3}),
              sc(.72, .86, .34, "piglet", g=.45, wig=2.5, to={"x": .66}),
              hk(.36, .98, .74, [[0, "sitUp", "dazed"], [.15, "leanListen", "wide"]], look=1, leaf=True, wst="droop", to={"x": .3}, kf={"lean": [[.5, 14], [1, 24]]}),
              cap("The storm clouds fell too!"), bars(), tv(.42, .95, .5, .55, 35, SITE_MAP),
              snd("NEW CloudCrackle", 0), snd("PetGreet (muffled, inside)", .3, 1)]),
    ],
)

# ---- 5. the clue ----
B5 = dict(
    id="v3-the-clue", file="v3-05-the-clue.html", cap="Lightning colour shows how rare!",
    name="5. The clue: a pet inside each cloud, lightning in its rarity colour",
    trigger="Straight on from beat 4",
    code="Builder: src/client/Pets/StormClouds.luau (Show(i, color, bright): the rarity crackle, 0.25 at rest, 1 under the hover; the silhouette from RescueCages; OnHover; Hop), src/server/Systems/PetGachaServer.luau (OfferLanding still sends each slot's tier, unchanged from v2), src/client/Flight/BodyPose.luau (kneel reused, peer)",
    verdict="Answers 'jars don't make sense' and 'hard to follow': the clue is a real one you can see: the pet's shape inside and lightning in its rarity colour, the same colours as the rarity tags in the Pets menu.",
    now="v5-04 13-24: 'What was that?' is a torso filling the frame with no face (13-15); the pan to the jars passes the player's back, so the gaze never shows (16-18); at phone size the three jars look the same and the crack glow does not read (19-24).",
    plan="A slow dolly along the three clouds: each pet's silhouette and its movement read at a glance. Then all three side by side flare in turn (grey, purple, gold) while the caption says what the colour means. A finger hovers the gold one: it brightens and hops, and the player leans in. 2.8 s.",
    poses="sitUp to kneel (reuse) 0.00 to 0.40 s, kneel with the head turning to each flare (Neck yaw 30° / 45° / 60°) 1.00 to 2.00 s, kneel leaning in (Waist -20°) 2.32 s under the hover. Gaze: follows the dolly, then each flare, then the hovered cloud; the gold light on the face.",
    change="v2's honest jar glow (cracks) becomes the clouds' lightning in the same PetsConfig colours, plus the pet's own silhouette inside; the clue gets its own board and caption instead of hiding in the dazed beat.",
    reuse="PetsConfig.Rarities colours (UITheme.Rarity), RescueCages' silhouette (black model, light rim), RevealStage.Bolt for the crackle, WindJars' hover (OnHover, ForceHover) and Hop",
    beats=[
        beat("Pets inside", 1.0, "Slow dolly right along the three clouds at the kneeling player's eye level (the player's shoulder on the left edge)", "35 mm · Fov 38",
             "POSE sitUp to kneel (0.4): up onto one knee; the head follows the dolly (Neck yaw 20° to 50°); face awe",
             "Each cloud's silhouette reads at a glance: the chick (grey), the robin (purple), the piglet (gold); each pet moves inside (a hop, a wing flap, the balloon's bob)",
             "none", "Faint crackle on all three (Show 0.25)", "NEW CloudCrackle ×3 (soft, panned)",
             [*site(gy=.56, sea=.42, dark=.15, cols=((.1, .5, 1), (.62, .36, 0)), pan=0, to={"pan": .2}),
              *[sc(x, .86, .32, sp, g=.3, wig=1.5, to={"x": x - .14}) for x, sp in ((.36, "chick"), (.62, "robin"), (.88, "piglet"))],
              hk(.08, 1.0, .72, [[0, "sitUp", "awe"], [.4, "kneel", "awe"]], look=1, wst="droop", kf={"look": [[0, .2], [1, 1]]}),
              bars(), tv(.3, .9, .62, .55, 35, SITE_MAP), snd("NEW CloudCrackle ×3 (soft)", 0)]),
        beat("Grey, purple, gold", 1.0, "Wider: all three clouds side by side, the player kneeling on the left third", "28 mm · Fov 46",
             "POSE kneel: the head turns to each cloud as it flares (Neck yaw 30°, 45°, 60°); eyes wide",
             "One at a time, each cloud's lightning flares in its pet's rarity colour (0.3 s each): grey, purple, gold; the crackle pitch rises with the tier",
             "CAPTION \"Lightning colour shows how rare!\" pops in at 0.1 s", "Lightning in PetsConfig.Rarities colours; a soft glow on the grass under each cloud",
             "NEW CloudCrackle, pitch 1.0 / 1.2 / 1.4",
             [*site(gy=.56, sea=.42, dark=.15, cols=((.1, .5, 1), (.62, .36, 0))),
              *[sc(x, y, s, sp, kf={"g": [[0, .3], [a, .3], [a + .1, 1], [a + .3, .3]]}) for x, y, s, sp, a in ((.42, .86, .26, "chick", .05), (.62, .82, .24, "robin", .35), (.83, .88, .27, "piglet", .65))],
              hero(.18, .97, .62, "kneel", face="wide", wst="droop", kf={"look": [[0, .3], [.35, .6], [.65, 1]]}),
              cap("Lightning colour shows how rare!", .1), bars(), tv(.3, .9, .62, .55, 28, SITE_MAP),
              snd("NEW CloudCrackle (grey, purple, gold)", .05)]),
        beat("Hover: brighter", 0.8, "Same; a small push in toward the hovered cloud", "28 to 32 mm · Fov 46 to 40",
             "POSE kneel to peer at 0.3: leans in 20° toward the hovered cloud; face awe; the gold light on the face",
             "A finger hovers the gold cloud: it brightens (Show bright 1), hops once (Hop), a white ring under it; the piglet presses against the cloud wall",
             "The hover ring only (white); caption stays", "Bright gold crackle and glow", "NEW CloudCrackle (louder, pitch up)",
             [*site(gy=.56, sea=.42, dark=.15, cols=((.1, .5, 1), (.62, .36, 0))),
              sc(.42, .86, .26, "chick", g=.25), sc(.62, .82, .24, "robin", g=.25),
              sc(.83, .88, .27, "piglet", g=.3, hl=0, to={"g": 1, "hl": 1}, b=.35, ps=1.15, wig=1.8, kf={"lift": [[.3, 0], [.45, .12], [.6, 0]]}),
              hk(.18, .97, .62, [[0, "kneel", "wide"], [.4, "peer", "awe"]], look=1, wst="droop", lit=T["legendary"], lita=0, to={"lita": 1}, b=.5),
              E("cursor", x=.83, y=.7, touch=True, to={"y": .66}, b=.4),
              cap("Lightning colour shows how rare!"), bars(), tv(.3, .9, .72, .6, 32, SITE_MAP), snd("NEW CloudCrackle (louder)", .2)]),
    ],
)

# ---- 6. the pick ----
B6 = dict(
    id="v3-pick", file="v3-06-pick.html", cap="Save one before\nthe wind takes them!",
    name="6. Pick one cloud (the player's pace)",
    trigger="The clouds have landed; the player's pace (30 s fuse); never skippable",
    code="Builder: src/client/Pets/StormClouds.luau (Awake(true), OnHover, OnTap picks, OnDouble clears at once (DOUBLE 0.38 s, as WindJars), Pressure(p) over the fuse: the clouds lean and strain in the coming wind, 15 s the wind hisses, 25 s they hop; SetPicked; Hop), src/client/UI/RescueUI.luau (no UNCORK button: the swipe is the action), src/server/Systems/PetGachaServer.luau (ChooseRescue and the 30 s fuse unchanged)",
    verdict="Answers 'the animations aren't the best': keeps v5's pick framing (all three clouds in one arc) but the player acts: stands up, looks at each cloud you hover, points at the one you tap. The wind coming back is the timer, so the caption explains why you only get one.",
    now="v5-05: all 24 frames are one static wide; the player crouches with the back to the camera; only a faint pink glow on the right jar from frame 15; no lean, no look, no push-in, the hover never reads. (The helper counts the pick's framing among the strongest sheets; v3 keeps that framing and adds the acting.)",
    plan="The pick shot from v5 (beside the player, a quarter turn in front, all three clouds in an arc). The player gets up and shakes out the wings; the wind starts tugging at the clouds. The head follows the finger from cloud to cloud, each brightening under the hover. A tap: gold ring, a hop, the player points; the other two dim as the wind catches them. Example 3.3 s; really the player's pace inside the 30 s fuse.",
    poses="kneel to stand (reuse) 0.09 to 0.36 s after a 0.09 s dip, stand with the head following the hover (Neck yaw -20° / 0° / +30°) 0.60 to 2.00 s, NEW point 2.13 s, stand with two steps to the cloud 2.50 to 3.30 s. Gaze: each hovered cloud, then the picked one.",
    change="v2's two-step pick (tap the jar, then a big UNCORK button) becomes one tap: the clear (beat 7) is the action. Hiss and rattle become the wind straining the clouds. The caption replaces the PICK ONE JAR! title.",
    reuse="WindJars' pick logic as is (Awake, OnHover, OnTap, OnDouble, ForceHover, Pressure, SetPicked, Hop), RescueUI's fuse, PetGachaServer ChooseRescue, UIClick",
    beats=[
        beat("Up on your feet", 0.6, "The pick shot (kept from v5): low beside the player, a quarter turn in front; all three clouds in an arc; no wing in the way", "28 mm · Fov 46",
             "POSE kneel to stand (a 0.1 s dip first, then up in 0.3); shakes out the wings (one flap)",
             "The wind comes back: all three clouds lean and strain a little (Pressure 0.1)",
             "The letterbox slides out (interactive); CAPTION \"Save one before / the wind takes them!\" pops in at 0.35 (two lines)",
             "Wind streaks from the left", "WindHiss (existing, rising)",
             [*site(gy=.56, sea=.46, dark=.12, cols=((.05, .52, 1), (.33, .36, 0), (.97, .46, 1))), E("pile", x=.06, y=.98, w=.3, h=.12),
              *[sc(x, y, s, sp, g=.3, kf={"sx": [[0, 1], [.5, 1.06], [1, 1.02]]}) for x, y, s, sp in PICK3],
              hk(.2, .97, .7, [[0, "kneel", "squint"], [.15, "kneel", "squint"], [.6, "stand", "grit"]], look=.6, wst="open", kf={"open": [[0, .3], [.7, .8], [1, .6]]}),
              E("streaks", dir="right", n=10, al=.25),
              E("bars", h=.09, to={"h": 0}, b=.4), cap("Save one before\nthe wind takes them!", .35),
              tv(.5, .9, .64, .46, 28, SITE_MAP), snd("WindHiss (rising)", 0)]),
        beat("Which one?", 1.4, "Locked; a 2° push toward whichever cloud is hovered", "28 mm · Fov 46",
             "POSE stand: the head and eyes follow the finger (Neck yaw -20°, 0°, +30°) and the body leans toward the hovered cloud (6°)",
             "Each cloud brightens while hovered (Show bright 1) and dims after; the silhouettes squirm; the wind leans them harder as the fuse runs (15 s hiss, 25 s hop)",
             "A hover ring under the hovered cloud; the caption stays; no countdown number (the wind is the timer)",
             "Rarity crackle per cloud", "NEW CloudCrackle per hover · WindHiss",
             [*site(gy=.56, sea=.46, dark=.12, cols=((.05, .52, 1), (.33, .36, 0), (.97, .46, 1))), E("pile", x=.06, y=.98, w=.3, h=.12),
              *[sc(x, y, s, sp, kf={"g": [[0, .3], [a, .3], [a + .06, 1], [a + .26, 1], [a + .32, .3]], "hl": [[0, 0], [a, 0], [a + .06, 1], [a + .26, 1], [a + .32, 0]], "sx": [[0, 1.02], [.5, 1.08], [1, 1.04]]})
                for (x, y, s, sp), a in zip(PICK3, (.05, .38, .7))],
              hero(.2, .97, .7, "stand", face="awe", wst="open", open=.6, kf={"look": [[0, .1], [.32, .1], [.4, .6], [.66, .6], [.74, 1]], "lean": [[0, 2], [.4, 5], [.74, 8]]}),
              E("cursor", x=.47, y=.66, touch=True, kf={"x": [[0, .47], [.32, .47], [.4, .67], [.66, .67], [.74, .87]], "y": [[0, .66], [.32, .66], [.4, .6], [.66, .6], [.74, .67]]}),
              cap("Save one before\nthe wind takes them!"), tv(.5, .9, .64, .46, 28, SITE_MAP),
              snd("NEW CloudCrackle per hover", .05), snd("WindHiss", 0, 1)]),
        beat("Tap!", 0.5, "Same; a quick 4° push in on the picked cloud", "28 to 32 mm",
             "POSE stand to NEW point at 0.2: the right arm points at the cloud; face grin",
             "Tap on the gold cloud: a gold ring (SetPicked), it hops (Hop), bright gold crackle; the other two dim and lift a stud as the wind catches them",
             "The gold ring; the caption slides away", "Gold crackle burst", "UIClick (existing) · NEW CloudCrackle (bright)",
             [*site(gy=.56, sea=.46, dark=.12, cols=((.05, .52, 1), (.33, .36, 0), (.97, .46, 1))), E("pile", x=.06, y=.98, w=.3, h=.12),
              sc(.47, .86, .3, "chick", g=.2, lift=0, to={"lift": .08}, sx=1.06), sc(.67, .8, .27, "robin", g=.2, lift=0, to={"lift": .08}, sx=1.06),
              sc(.87, .87, .3, "piglet", g=1, hl=1, sel=True, kf={"lift": [[0, 0], [.2, .14], [.4, 0]]}),
              hk(.2, .97, .7, [[0, "stand", "awe"], [.25, "point", "grin"]], look=1, wst="open", open=.6),
              E("cursor", x=.87, y=.67, touch=True, clicks=1, at=.05),
              cap_out("Save one before\nthe wind takes them!", .4),
              tv(.5, .9, .72, .6, 32, SITE_MAP), snd("UIClick", .05), snd("NEW CloudCrackle (bright)", .1, 1)]),
        beat("To the cloud", 0.8, "Swings round to the side-on two-shot of the clear", "28 to 35 mm · Fov 46 to 38",
             "Two quick steps to the cloud (hop), feet planted; face grit; eyes on the cloud",
             "The picked cloud crackles bright gold; the other two leave frame left behind the camera move",
             "none", "none", "footsteps (existing walk) · WindHiss",
             [*site(**TWO), sc(CX + .12, .93, CS, "piglet", g=.8, sel=True, hl=1, to={"x": CX}, e="io"),
              hero(.1, .95, .64, "stand", face="grit", look=1, wst="open", open=.6, hop=True, to={"x": HX}, e="io"),
              E("frame", x=.5, y=.5, w=.98, h=.96, to={"w": .9, "h": .9}, v="swing to the two-shot"),
              tv(.45, .92, .62, .5, 35, TWO_MAP), snd("footsteps", 0)]),
    ],
)


# ---- 7. clear it: shared pieces ----
def two(dark=.1):
    return site(dark=dark, **TWO)


def swipe_hint():
    return [E("arrow", x=.48, y=.5, x2=.68, y2=.74, cv=-.18, c="#ffffff", al=.9),
            E("cursor", x=.48, y=.5, touch=True, to={"x": .68, "y": .74}, e="io")]


CLEAR_CAP = "Swipe the storm away!"
COMMON_FACTS = ("SKY CHICK", "COMMON", "grey", 5)
EPIC_FACTS = ("GOLDEN ROBIN", "EPIC", "purple", 87)
LEG_FACTS = ("BALLOON PIGLET", "LEGENDARY", "gold", 1000)


def fact_shots(sp, x, y, s, facts, hpose, extra=(), fly=False, size_y=None):
    """Name, odds, size: each fact on its own shot beside the pet (v2's RevealUI order)."""
    name, tier, pal, odds = facts
    kw = dict(air=True, fly=True) if fly else dict(hop=True)
    return [
        beat("Name", 0.5, "The two-shot holds; the pet in front, the facts to its right", "35 mm · Fov 38",
             "POSE stand: smiles at the pet, a head tilt", f"{name.title()} looks up at the player",
             f"Name plate beside the pet: {name} with its {tier} tag (back-ease pop)", "none", "BannerDrop (existing)",
             [*two(0), pet(x, y, s, sp, flip=True, **kw), hero(HX - .04, .95, .64, hpose, face="happy", look=1, tilt=8, wst="open", open=.5),
              *extra, *v2.name_beat(name, tier, pal), bars(), snd("BannerDrop", 0)]),
        beat("Odds", 0.5 if odds < 100 else .6, "Same", "35 mm · Fov 38", "Eyes go wide at the number", f"{name.title()} flaps / hops",
             f"'1 in {odds:,}' counts up under the name, then slams", "none", "TimingTick (existing) per tick · BannerSlam (existing) on the last",
             [*two(0), pet(x, y, s, sp, flip=True, **kw), hero(HX - .04, .95, .64, hpose, face="wide" if odds >= 100 else "happy", look=1, wst="open", open=.5),
              *extra, *v2.facts(name, tier, pal, odds, 1), v2.odds_beat(odds, .7 if odds >= 100 else .6), bars(),
              snd("TimingTick ×4", 0), snd("BannerSlam", .65, 1)]),
        beat("Size", 0.5, "Same", "35 mm · Fov 38", "Reaches toward the pet (sets up the greet)", f"{name.title()} comes closer",
             "Size chip slides in under the odds (ruler icon); all three facts stay until beat 8", "none", "UIClick (existing)",
             [*two(0), pet(x - .03, y, s, sp, flip=True, **kw), hero(HX - .04, .95, .64, hpose, face="happy", look=1, wst="open", open=.5, aR=[70, -10]),
              *extra, *v2.facts(name, tier, pal, odds, 2), v2.size_beat(), bars(), snd("UIClick", 0)]),
    ]


def wind_up(sp, g=.6):
    return beat("Wind up", 0.45, "Side-on two-shot at chest height: the player left, the picked cloud right, both whole in frame", "35 mm · Fov 38",
                "POSE stand to NEW swipeReady by 0.6: knees bend, the body twists away from the cloud, both hands go high on the far side; the wings rise and open; eyes stay on the cloud; face grit",
                "The cloud crackles in its colour and leans away from the player",
                f"CAPTION \"{CLEAR_CAP}\" pops in at 0.05 with a finger swipe hint across the cloud (first landings only; after that the hint goes)",
                "none", "WingFlap (existing, the wings rising)",
                [*two(), sc(CX, .93, CS, sp, g=g, sel=True, kf={"rot": [[0, 0], [1, 6]]}),
                 hk(HX, .95, .64, [[0, "stand", "grit"], [.6, "swipeReady", "grit"]], look=1, wst="open", kf={"open": [[0, .6], [.7, 1]]}),
                 *swipe_hint(), cap(CLEAR_CAP, .05), bars(), tv(.45, .92, .62, .5, 35, TWO_MAP), snd("WingFlap (rising)", .2)])


def swipe_shot(n, sp, d, clear, dent=.7, keys=None, ui="Caption stays", extra=(), sfx="WingFlapBig + Whirl (existing) · CloudHit (existing) on contact", **ckw):
    keys = keys or [[0, "swipeReady", "grit"], [.3, "swipe", "yell"], [1, "swipeFollow", "yell"]]
    return beat(n, d, "Same two-shot; a 2-frame push on contact", "35 mm · Fov 38",
                "POSE swipeReady to NEW swipe at 0.3 (the hands sweep down through the cloud, the weight onto the front foot) to swipeFollow (the arms carry on past, the body over-rotates, then settles); the wings beat forward once and throw a gust",
                "The cloud dents away from the swipe and sheds puffs", ui,
                "A gust from the wings into the cloud; hitstop 0.04 s on contact", sfx,
                [*two(), E("gust", x=HX + .02, y=.6, x2=CX + .2, y2=.68, w=.22, n=9, a=.3, b=.8, on=[.3, .8]),
                 sc(CX, .93, CS, sp, sel=True, kf={"dent": [[0, 0], [.32, 0], [.36, dent], [.6, 0]], "clear": clear}, **ckw),
                 hk(HX, .95, .64, keys, look=1, wst="open", flap=True), *extra,
                 E("flash", al=.25, a=.32, b=.5, on=[.32, .5]), bars(), note("hitstop 0.04 s on contact"), snd(sfx, .3)])


# ---- 7a. clear: Common ----
B7A = dict(
    id="v3-clear-common", file="v3-07a-clear-common.html", cap=CLEAR_CAP,
    name="7a. Swipe it away: Common (one swipe)",
    trigger="The pick tapped a Common cloud (or the 1.5 s auto-swipe, or a double tap clears at once)",
    code="Builder: src/client/Pets/StormClouds.luau (Strain(i, k), Pop(i, 1) bursts the cloud, Spout(i, true) the small puff that sets the pet down; swipe input: every swipe or tap is one hit, 1.5 s without input swipes by itself), src/client/Pets/WakeReveal.luau (the clear replaces the uncork), src/client/UI/RevealUI.luau (name, odds, size: unchanged), src/client/Flight/BodyPose.luau (NEW swipeReady, swipe, swipeFollow)",
    verdict="Answers 'the animations aren't the best': the tug that read as a hug or a lunge becomes a swipe with a wind-up, a hit and a follow-through, feet planted on the ground, and the cloud reacts to the hit.",
    now="v5-06a: a low angle with huge black legs over the jar; the tug reads as kicking or falling over (3-6); then the player lies on the back with the legs up for 6 frames (7-12); the name 'Wind Bunny' comes before the pet is visible (13); 'UNCOMM' is cut off (16-18); a static hold to the end (19-24). Helper: gripCork and tug read as hugging or lunging; the body floats because its root stays at standing height; there is no pull-back.",
    plan="Common takes one swipe: wind up (0.45 s), swipe (0.3 s), the cloud bursts into puffs and the chick drops out and shakes off the wisps, then the three facts one by one beside it. 2.85 s (v5's Common was 2.5 s). Rarity scales the clear: Common and Uncommon 1 swipe, Rare 2, Epic 2 and a hold, Legendary 3 with the fake-out, Mythic and up 3 and a hold.",
    poses="stand 0.00 s, NEW swipeReady 0.27 s (anticipation), NEW swipe 0.54 s (contact), NEW swipeFollow 0.75 s, stand + happy 0.99 s (settle), stand / head tilt for the facts 1.35 to 2.85 s. RootDrop keeps both feet on the ground through every swipe (fixes the floating body).",
    change="v2's tug, tug, pop (pTug, recoil, cork, wind spout) becomes wind up, swipe, burst; the pet comes out of the cloud where it sat; the facts are v2's, placed so no word is cut (the tag sizes to its text).",
    reuse="RevealUI name / 1 in N / size beats and timings, v2's fact layout, CloudShatter, RevealPop, BannerDrop, TimingTick, BannerSlam, UIClick; WindJars' Strain and Pop shape",
    beats=[
        wind_up("chick", .5),
        swipe_shot("SWIPE: it bursts", "chick", 0.3, [[0, 0], [.34, 0], [1, 1]],
                   extra=[E("bits", kind="smoke", c=SLAB["tray"], dir="out", x=CX, y=.74, r=.3, n=14, sz=.05, a=.36, b=1, on=[.36, 1])],
                   sfx="WingFlapBig + Whirl (existing) · CloudShatter (existing) on the burst", c=T["common"]),
        beat("Freed!", 0.6, "Same two-shot", "35 mm · Fov 38",
             "POSE swipeFollow settles to stand by 0.4; face happy; eyes on the chick",
             "SKY CHICK drops out where the cloud was, lands, shakes off the last wisps and blinks at the player",
             "none", "A puff ring where the cloud was; wisps fade", "RevealPop (existing, small) · PetGreet (existing) cheep",
             [*two(), E("ring", x=CX, y=.93, r=.08, to={"r": .32}, flat=True, fade=True, c=SLAB["row"]),
              E("bits", kind="smoke", c=SLAB["tray"], dir="out", x=CX, y=.74, r=.3, n=10, sz=.05, al=.6),
              pet(CX, .93, .17, "chick", flip=True, kf={"y": [[0, .62], [.35, .93], [.45, .9], [.55, .93]], "rot": [[.55, 0], [.65, -12], [.75, 12], [.85, 0]]}),
              hk(HX, .95, .64, [[0, "swipeFollow", "yell"], [.4, "stand", "happy"]], look=1, wst="open", open=.6),
              bars(), snd("RevealPop (small)", 0), snd("PetGreet cheep", .5, 1)]),
        *fact_shots("chick", CX, .93, .17, COMMON_FACTS, "stand"),
    ],
)

# ---- 7b. clear: Epic ----
B7B = dict(
    id="v3-clear-epic", file="v3-07b-clear-epic.html", cap=CLEAR_CAP,
    name="7b. Swipe it away: Epic (two swipes and a hold)",
    trigger="The pick tapped an Epic cloud",
    code="Builder: src/client/Pets/StormClouds.luau (Strain grows per hit, Pressure-style hold: the finger stays down and the wings keep beating, Pop(i, 2)), src/client/Pets/WakeReveal.luau, src/client/UI/RevealUI.luau, src/client/Flight/BodyPose.luau (NEW swipeBack, push)",
    verdict="Answers 'the animations aren't the best': a rarer pet fights harder, and you see it: the first swipe dents the cloud, the backhand tears it, the hold thins it, and the robin bursts out and stays fully in frame.",
    now="v5-06b: ten frames of a crumpled black body with the jar and cork out of frame (2-11); a cut to sky with a tiny cork speck (12-13); the Golden Robin's head is cropped by the top of the frame for 9 frames (16-24) while the player's back fills the left.",
    plan="Wind up, swipe (the cloud holds and dents), backhand (it tears), then hold: both hands in the cloud, wings beating, purple light on the face, until it pops. The robin bursts out, loops once and hovers at chest height (head room above it). Then the facts. 4.35 s (v5's Epic was 4.4 s).",
    poses="NEW swipeReady 0.27 s, NEW swipe 0.59 s, NEW swipeFollow 0.90 s, NEW swipeBack 1.04 s, NEW push (hold) 1.53 to 1.95 s, stand + awe 2.07 s (blown back half a step), stand for the facts 2.85 to 4.35 s. Gaze: on the cloud, then up after the robin, then on the robin at chest height.",
    change="v2's tug ×2, hold, pop becomes swipe, backhand, hold, pop with the same rhythm and v5's measured beat times kept close (tug2 0.5, hold 1.1, pop 1.7 there; swipe 0.59, backhand 1.04, hold 1.35, pop 1.95 here).",
    reuse="RevealStage.Pulse and Tint (the purple light), RevealUI, RevealPop, BannerSlam; v2's Epic fact timings",
    beats=[
        wind_up("robin", .6),
        swipe_shot("Swipe 1: it holds", "robin", 0.45, [[0, 0], [.34, 0], [.6, .25]], dent=.8, c=T["epic"], g=.7,
                   ui="Caption stays", sfx="WingFlapBig + Whirl (existing) · CloudHit (existing)"),
        swipe_shot("Swipe 2: backhand", "robin", 0.45, [[0, .25], [.34, .25], [.6, .5]], dent=.8, c=T["epic"], g=.85,
                   keys=[[0, "swipeFollow", "grit"], [.3, "swipeBack", "yell"], [1, "swipeBack", "strain"]],
                   sfx="WingFlapBig + Whirl (existing) · CloudHit (existing)"),
        beat("Hold!", 0.6, "Same two-shot; a slow push in", "35 to 42 mm · Fov 38 to 32",
             "POSE NEW push: both hands pushed into the cloud, the back leg braced, the wings beating fast; face strain; purple light on the face",
             "The cloud shrinks and thins under the hold (clear 0.5 to 0.8), shaking hard; purple lightning everywhere; the robin's silhouette flaps inside",
             "A hold ring fills round the finger (first landings only); caption stays", "Purple glow floods the frame edges (RevealStage.Tint)",
             "Charge (existing, rising) · NEW CloudCrackle (loud)",
             [*two(), sc(CX, .93, CS, "robin", sel=True, g=1, shake=1.2, to={"clear": .8}, clear=.5),
              hk(HX, .95, .64, [[0, "swipeBack", "strain"], [.3, "push", "strain"]], look=1, wst="open", flap=True, lit=T["epic"], lita=.5, to={"lita": 1}),
              E("cursor", x=CX, y=.72, touch=True), E("ring", x=CX, y=.72, r=.02, to={"r": .08}, c="#ffffff", lw=1.6),
              E("vignette", c=T["epic"], al=.25, to={"al": .5}), bars(), tv(.5, .92, .62, .5, 42, TWO_MAP),
              snd("Charge (rising)", 0), snd("NEW CloudCrackle (loud)", .2, 1)]),
        beat("POP", 0.4, "Same; the camera tilts up with the robin, then settles with it at chest height", "35 mm · Fov 38",
             "POSE push to stand at 0.3 (blown back half a step, then steady); face awe; the head tips up, then down",
             "The cloud pops in a purple burst; GOLDEN ROBIN bursts out, loops once and hovers at the player's chest height (head room above)",
             "none", "Purple burst and flash (RevealStage.Pulse)", "CloudShatter + RevealPop (existing)",
             [*two(), E("burst", x=CX, y=.72, r=.3, c=T["epic"], n=16), E("flash", c="#d59bff", al=.45),
              sc(CX, .93, CS, "robin", sel=True, g=1, clear=.8, to={"clear": 1}, b=.3),
              pet(CX, .6, .14, "robin", air=True, fly=True, flip=True, kf={"y": [[0, .74], [.4, .36], [1, .58]], "x": [[0, CX], [.5, CX + .08], [1, CX]]}),
              hk(HX, .95, .64, [[0, "push", "strain"], [.3, "stand", "awe"]], look=1, wst="open", open=.6, kf={"up": [[0, 0], [.4, .8], [1, .2]]}),
              bars(), snd("CloudShatter + RevealPop", 0)]),
        beat("Freed!", 0.5, "Same two-shot", "35 mm · Fov 38",
             "POSE stand: a little gasp, then a grin; eyes on the robin", "GOLDEN ROBIN circles the player's head once and comes back to chest height",
             "none", "Purple sparkles fall", "PetGreet (existing) chirp",
             [*two(0), E("bits", kind="spark", c="#d59bff", dir="down", n=10, sz=.02, al=.8),
              pet(CX, .58, .14, "robin", air=True, fly=True, flip=True, kf={"x": [[0, CX], [.5, HX + .1], [1, CX]], "y": [[0, .58], [.5, .44], [1, .58]]}),
              hk(HX, .95, .64, [[0, "stand", "awe"], [.5, "stand", "grin"]], look=1, wst="open", open=.6),
              bars(), snd("PetGreet chirp", .2)]),
        *fact_shots("robin", CX, .58, .14, EPIC_FACTS, "stand", fly=True),
    ],
)

# ---- 7c. clear: Legendary with the fake-out ----
LEG, MYTH = T["legendary"], T["mythic"]
B7C = dict(
    id="v3-clear-legendary-fakeout", file="v3-07c-clear-legendary-fakeout.html", cap=CLEAR_CAP,
    name="7c. Swipe it away: Legendary with a fake-out (three swipes)",
    trigger="The pick tapped a Legendary cloud (about 1 in 4 plays the fake-out: one tier up, then back; never a false final)",
    code="Builder: src/client/Pets/StormClouds.luau (Show(i, color) climbs gold to Mythic pink and back, Lift(i, studs) the swell and rise, Strain, Pop(i, 3) into RevealStage.GoldPillar), src/client/Pets/WakeReveal.luau (fake-out phases climb, stall, settle as v5), src/client/Pets/RevealStage.luau (GoldPillar, GoldRays, Shockwave), src/client/Flight/BodyPose.luau (NEW shield)",
    verdict="Answers 'the fake-out is only a colour change' (helper) and the owner's animation note: the cloud swells, rises and roars pink, the player is pushed back a step and shields their face, the pink sputters, it sinks back to gold, and the player steps in for the final swipe.",
    now="v5-06c: the camera is so close that the jars fill the frame round an S-shaped black blob (2-11); the fake-out's colour climb barely shows (a hint of yellow at 11-12); a confusing cut to a piglet flying up a yellow-rayed sky (14-15); 'LEGENDA' is cut off (19-24); a static hold. Helper: the fake-out is only a colour change.",
    plan="Two swipes; instead of breaking, the cloud swells and rises, its lightning climbing from gold to Mythic pink while the player shields their face. It stalls (pink flickers, sputters), settles back to gold and drops with a thump. The player steps in: the third swipe bursts it into a gold pillar and the piglet floats down. Then the facts. 5.75 s (v5's fake-out ran 6.2 s with v5's measured fakeClimb 1.2, fakeStall 1.9, fakeSettle 2.5; here 1.35, 2.05, 2.55).",
    poses="NEW swipeReady 0.27 s, NEW swipe 0.59 s, NEW swipeBack 1.04 s, NEW shield 1.24 to 2.30 s (a step back, forearms up), squint and lean in 2.30 s, swipeReady 2.82 s (steps back in), NEW swipe 3.14 s, swipeFollow 3.45 s, gasp (reuse) 3.66 s, stand for the facts 4.15 to 5.75 s. Gaze: on the cloud the whole time, up with the rise, down with the drop, down with the piglet.",
    change="v2's fake-out was a colour change in the jar's cracks; here the cloud acts (swells, rises, sinks with a thump) and the player acts (pushed back, shields, leans in, steps back in). Never a false final: it always settles on the true tier before the burst.",
    reuse="WakeReveal's fake-out rule and phases (climb, stall, settle), RevealStage.GoldPillar / GoldRays / Shockwave, RevealLegendary, the Legendary-and-up never-cut-short rule",
    beats=[
        wind_up("piglet", .7),
        swipe_shot("Swipe 1", "piglet", 0.45, [[0, 0], [.34, 0], [.6, .2]], dent=.8, c=LEG, g=.8,
                   sfx="WingFlapBig + Whirl (existing) · CloudHit (existing)"),
        beat(
            "Swipe 2: it swells", 0.45, "Same two-shot; the camera eases back a step as the cloud grows", "35 mm · Fov 38",
            "POSE swipeFollow to NEW swipeBack at 0.3 (the backhand lands), then NEW shield at 0.75: pushed back a step, forearms up in front of the face; face shock",
            "Instead of tearing, the cloud swells (size ×1.15) and its gold lightning arcs out at the player",
            "Caption stays", "Gold arcs; the cloud's glow doubles", "WingFlapBig (existing) · NEW CloudCrackle (a roar building)",
            [*two(), sc(CX, .93, CS, "piglet", sel=True, c=LEG, kf={"dent": [[0, 0], [.32, 0], [.36, .5], [.55, 0]], "s": [[0, CS], [.4, CS], [1, CS * 1.15]], "g": [[0, .8], [1, 1]]}, clear=.15),
             hk(HX, .95, .64, [[0, "swipeFollow", "grit"], [.3, "swipeBack", "yell"], [.75, "shield", "shock"]], look=1, wst="open", flap=True, kf={"x": [[.5, HX], [1, HX - .04]]}),
             E("bits", kind="spark", c=LEG, dir="out", x=CX, y=.68, r=.3, n=12, sz=.025, a=.4, b=1, on=[.4, 1]),
             bars(), snd("WingFlapBig", .3), snd("NEW CloudCrackle (roar)", .4, 1)]),
        beat("It climbs", 0.7, "Same; a slow push in as it rises", "35 to 42 mm · Fov 38 to 32",
             "POSE shield held, the weight on the back foot, the head turned a little away; face shock; the climbing light on the face, gold to pink",
             "The cloud rises 2 studs (Lift) and its lightning climbs from gold to Mythic pink (Show, colour mixed over 0.6 s); the crackle pitch climbs",
             "Caption stays", "Lightning shifts gold to pink; the frame edges tint with it", "NEW CloudCrackle (pitch climbing) · Charge (existing)",
             [*two(), sc(CX, .93, CS * 1.15, "piglet", sel=True, c=LEG, c2=MYTH, mix=0, g=1, shake=.8, clear=.15, lift=0, to={"mix": 1, "lift": .25}, b=.85),
              hk(HX - .04, .95, .64, [[0, "shield", "shock"]], look=1, wst="open", lit=LEG, kf={"lita": [[0, .6], [1, 1]]}),
              E("vignette", c=MYTH, al=0, to={"al": .45}, b=.85), bars(), tv(.5, .92, .62, .5, 42, TWO_MAP),
              snd("NEW CloudCrackle (climbing)", 0), snd("Charge", .1, 1)]),
        beat("Stall", 0.5, "Locked", "42 mm · Fov 32",
             "POSE shield lowers a little at 0.3: leans in 10° and squints at it (face squint)",
             "The pink sputters: the colour flickers between pink and gold, the cloud trembles in the air, the lightning stutters",
             "Caption stays", "Flicker", "NEW CloudCrackle (sputtering)",
             [*two(), sc(CX, .93, CS * 1.15, "piglet", sel=True, c=LEG, c2=MYTH, g=1, shake=1.4, clear=.15, lift=.25,
                         kf={"mix": [[0, 1], [.2, .7], [.3, .95], [.5, .6], [.6, .9], [.8, .55], [1, .8]]}),
              hk(HX - .04, .95, .64, [[0, "shield", "shock"], [.5, "shield", "squint"]], look=1, wst="open", kf={"lean": [[.3, -14], [1, -4]]}),
              E("vignette", c=MYTH, al=.4, to={"al": .2}), bars(), snd("NEW CloudCrackle (sputter)", 0)]),
        beat("Settles on gold", 0.45, "Locked; a small shake on the thump", "42 mm · Fov 32",
             "POSE shield to swipeReady at 0.6: steps back in, knees bend, both hands go high; face grit",
             "The colour falls back to gold (the true tier) and the cloud drops back down with a heavy thump",
             "Caption stays", "A gold flash on the thump; dust", "CloudHit (existing, heavy) · NEW CloudCrackle (back to gold)",
             [*two(), sc(CX, .93, CS * 1.15, "piglet", sel=True, c=LEG, c2=MYTH, mix=.8, g=1, clear=.15, lift=.25, to={"mix": 0, "lift": 0, "s": CS}, b=.5, e="in"),
              E("dust", x=CX, y=.94, r=.14, c="#ffe066", a=.5, b=1, on=[.5, 1]), E("shake", amp=3, a=.5, on=[.5, 1]),
              hk(HX - .04, .95, .64, [[0, "shield", "squint"], [.6, "swipeReady", "grit"]], look=1, wst="open", kf={"open": [[0, .6], [.8, 1]], "x": [[.5, HX - .04], [1, HX]]}),
              bars(), snd("CloudHit (heavy)", .5), snd("NEW CloudCrackle (gold)", .55, 1)]),
        beat("Final swipe: gold pillar", 0.45, "Same two-shot; the camera tilts up the pillar", "35 mm · Fov 38",
             "POSE swipeReady to NEW swipe at 0.3 to swipeFollow; face yell",
             "The cloud bursts into a gold pillar of light; its puffs fly out and fade",
             "Caption leaves", "RevealStage.GoldPillar and GoldRays, gold flash, Shockwave ring", "RevealLegendary (existing)",
             [*two(), E("dim", c="#2a1a00", al=0, to={"al": .3}),
              E("rays", x=CX, y=.6, r=.9, c="#ffe066", al=0, to={"al": .3}, a=.35),
              E("beam", x=CX, y=.92, w=.16, c="#ffd23f", al=0, to={"al": .85}, a=.35),
              sc(CX, .93, CS, "piglet", sel=True, c=LEG, g=1, clear=.15, kf={"dent": [[0, 0], [.32, 0], [.36, .8]], "clear": [[0, .15], [.36, .15], [1, 1]]}),
              hk(HX, .95, .64, [[0, "swipeReady", "grit"], [.3, "swipe", "yell"], [1, "swipeFollow", "yell"]], look=1, wst="open", flap=True),
              E("ring", x=CX, y=.92, r=.05, to={"r": .5}, flat=True, fade=True, c="#ffe066", a=.36, on=[.36, 1]),
              E("flash", c="#fff3a0", al=.6, a=.36, b=.7, on=[.36, .7]),
              cap_out(CLEAR_CAP), bars(), snd("RevealLegendary", .36)]),
        beat("Freed!", 0.7, "Same; tilts down with the piglet", "35 mm · Fov 38",
             "POSE swipeFollow to gasp at 0.3 (hands to the face), face awe; eyes follow the piglet down",
             "BALLOON PIGLET floats down out of the pillar on its balloon and lands beside the player",
             "none", "The pillar fades; gold sparkles fall", "PetGreet (existing) oink",
             [*two(0), E("dim", c="#2a1a00", al=.3, to={"al": 0}), E("beam", x=CX, y=.92, w=.16, c="#ffd23f", al=.85, to={"al": 0}),
              E("bits", kind="spark", c="#ffe066", dir="down", n=12, sz=.02, al=.85),
              pet(CX + .04, .93, .13, "piglet", flip=True, kf={"y": [[0, .5], [.8, .93]]}),
              hk(HX, .95, .64, [[0, "swipeFollow", "yell"], [.3, "gasp", "awe"]], look=1, wst="open", open=.6, kf={"up": [[0, .8], [1, -.2]]}),
              bars(), snd("PetGreet oink", .7)]),
        *fact_shots("piglet", CX + .04, .93, .13, LEG_FACTS, "stand"),
    ],
)

# ---- 8. the wind takes the rest ----
OFFER = dict(v="CALL THEM BACK!", sub="R$19", icon="robux", c="gold", w=.3, h=.11, fs=.42)
B8 = dict(
    id="v3-wind-takes-the-rest", file="v3-08-wind-takes-the-rest.html", cap="The wind takes the other 2!",
    name="8. The wind takes the other two (CALL THEM BACK, R$19)",
    trigger="After the reveal's facts; always plays, every landing (never skipped)",
    code="Builder: src/client/Pets/StormClouds.luau (Air(i, cf) on a rising path that stays in frame, then off the top right; Pop when called back), src/client/UI/RescueUI.luau (CALL THEM BACK! beside the departing clouds with a pointer to them, R$19 = ShopConfig SaveAllThree; docks to the CALL BACK pill for the server's 20 s window; none on the tutorial landing; the Always Save All pass skips it and plays the catch), src/server/Systems/PetGachaServer.luau (unchanged)",
    verdict="Answers 'hard to follow' and the helper's 'why CALL THEM BACK appears is unclear': you watch the wind lift the two other clouds, with their pets still inside, and the button appears right beside them, pointing at them, while they are still in the sky.",
    now="v5-07: the robin is cropped at the top (3-7); the other jars are never seen being whisked (3-12); five frames of mostly sky (8-12); the reach-up is good (13-18), but CALL THEM BACK! then jumps to the top left, cropped (19); no jars in the sky (19-23); the camera clips into the robin and the player (24). Helper: a flower fills one frame of the low shot, the pets spiral mostly off screen, and why CALL THEM BACK appears is unclear.",
    plan="A wide that keeps the clouds in frame the whole way: the wind sweeps in low, lifts the two clouds and carries them up and right, crackling, their pets' shapes still inside. The player reaches after them. CALL THEM BACK! (R$19) pops in beside them with a pointer while they hover high. Unbought, they blow off the top right and the button docks as the CALL BACK pill; bought, the wind turns round and drops them, and both pets tumble into the player's arms. 2.8 s, +1.7 s if bought (v5: 2.2 s).",
    poses="stand with a head turn to the clouds (Neck yaw 40°) 0.00 s, reachUp (reuse) 0.86 s, reachUp eases down to stand (a sigh) 2.47 s, then a smile at the piglet (Neck yaw -40°) 2.65 s; bought: hugClose (reuse) catching both 3.82 s. Gaze: the clouds all the way up, then the new pet.",
    change="v2's jars burst and their pets rode the winds away (off screen); here the closed clouds rise slowly and stay in frame, so the offer has something to point at. The button is beside the clouds, not on a jar.",
    reuse="RescueUI's CALL THEM BACK! button, its R$19 price (ShopConfig SaveAllThree), the CALL BACK dock and the 20 s window, the Always Save All pass rule, Purchase, Fanfare, BodyPose reachUp",
    beats=[
        beat("The wind comes back", 0.5, "Wide, low: the player and the new pet on the left, the two other clouds on the right, sky above them", "24 mm · Fov 53",
             "POSE stand: turns to the clouds (Neck yaw 40°), face wide",
             "A wind ribbon sweeps in low from the left; the two clouds lift off the grass and stretch in the wind (Air)",
             "CAPTION \"The wind takes the other 2!\" pops in at 0.35", "Wind ribbon; leaves fly", "WindHiss (existing) · Whirl (existing)",
             [*site(gy=.62, sea=.48, dark=.05), E("gust", x=-.05, y=.92, x2=1.05, y2=.62, w=.18, n=10),
              sc(.64, .88, .24, "chick", kf={"lift": [[0, 0], [.5, 0], [1, .15]], "sx": [[.5, 1], [1, 1.15]]}),
              sc(.82, .86, .25, "robin", kf={"lift": [[0, 0], [.55, 0], [1, .12]], "sx": [[.55, 1], [1, 1.15]]}),
              pet(.4, .62, .1, "piglet", air=True, flip=True),
              hero(.28, .95, .56, "stand", face="wide", look=1, wst="open", open=.5),
              cap("The wind takes the other 2!", .35), bars(), tv(.2, .95, .7, .45, 24, WIND_MAP, pos="tl"), snd("WindHiss + Whirl", 0)]),
        beat("Up and away", 0.9, "Same wide; the camera tilts up with the clouds and keeps both in frame", "24 mm · Fov 53",
             "POSE stand to reachUp at 0.4: one arm up after them, on tiptoe; face sad; eyes on the clouds",
             "The two clouds rise in an arc up and right (still in frame), crackling grey and purple, the chick's and robin's shapes still inside; the piglet looks up too",
             "Caption stays", "Wind ribbon spirals up", "WindHiss (rising)",
             [*site(gy=.62, sea=.48, dark=.05, pan=0, to={"pan": .04}),
              E("gust", x=.4, y=.95, x2=.95, y2=.25, w=.2, n=9),
              sc(.64, .84, .24, "chick", air=True, sx=1.12, kf={"x": [[0, .64], [1, .7]], "y": [[0, .84], [1, .46]], "s": [[0, .24], [1, .18]], "rot": [[0, 0], [.5, -8], [1, 4]]}),
              sc(.82, .82, .25, "robin", air=True, sx=1.12, kf={"x": [[0, .82], [1, .86]], "y": [[0, .82], [1, .4]], "s": [[0, .25], [1, .18]], "rot": [[0, 0], [.5, 8], [1, -4]]}),
              pet(.4, .62, .1, "piglet", air=True, flip=True),
              hk(.28, .95, .56, [[0, "stand", "wide"], [.4, "reachUp", "sad"]], look=1, wst="open", open=.5, kf={"up": [[0, 0], [1, 1]]}),
              cap("The wind takes the other 2!"), bars(), tv(.2, .95, .75, .35, 24, WIND_MAP, pos="tl"), snd("WindHiss (rising)", 0)]),
        beat("CALL THEM BACK!", 0.8, "Same; locked while the offer is up", "24 mm · Fov 53",
             "POSE reachUp held; the head turns from the clouds to the button and back",
             "The two clouds slow and hover high in the top right, crackling, waiting",
             "The caption leaves; CALL THEM BACK! (gold, R$19) pops in beside the clouds with a dashed pointer to them, then pulses. The one fact on this beat",
             "none", "Notify (existing) · BannerDrop (existing)",
             [*site(gy=.62, sea=.48, dark=.05, pan=.04),
              sc(.7, .46, .18, "chick", air=True, sx=1.08), sc(.86, .4, .18, "robin", air=True, sx=1.08),
              pet(.4, .62, .1, "piglet", air=True, flip=True),
              hero(.28, .95, .56, "reachUp", face="sad", look=1, up=1, wst="open", open=.5),
              E("btn", **OFFER, x=.54, y=.6, sc=0, to={"sc": 1}, b=.3, e="back", pulse=True),
              E("arrow", x=.62, y=.52, x2=.72, y2=.38, cv=.2, c="#ffd23f", a=.3, on=[.3, 1]),
              cap_out("The wind takes the other 2!", .25), bars(), snd("Notify + BannerDrop", 0)]),
        beat("Gone (not bought)", 0.6, "Same", "24 mm · Fov 53",
             "POSE reachUp to sigh at 0.4 (the arm comes down), then turns to the piglet and smiles (Neck yaw -40°, face happy): no sulking",
             "The two clouds blow off the top right and are gone",
             "The button shrinks and docks top right as the CALL BACK pill (it stays for the server's 20 s window)",
             "Wind wisps", "Whirl (existing)",
             [*site(gy=.62, sea=.48, dark=0, pan=.04),
              sc(.7, .46, .18, "chick", air=True, sx=1.1, al=1, to={"x": 1.0, "y": .05, "s": .08, "al": 0}, e="in"),
              sc(.86, .4, .18, "robin", air=True, sx=1.1, al=1, to={"x": 1.08, "y": .02, "s": .08, "al": 0}, e="in"),
              pet(.4, .62, .1, "piglet", air=True, flip=True, hop=True),
              hk(.28, .95, .56, [[0, "reachUp", "sad"], [.45, "sigh", "sad"], [.75, "stand", "happy"]], wst="open", open=.5, kf={"look": [[0, 1], [.6, 1], [.8, .3]]}),
              E("btn", **OFFER, x=.54, y=.6, sc=1, to={"x": .86, "y": .17, "sc": .45}, b=.6, e="io"),
              bars(), note("CALL BACK pill stays for the server's 20 s window"), snd("Whirl", .1)]),
        beat("(If bought) caught!", 1.7, "Same wide", "24 mm · Fov 53",
             "POSE catchHug at 0.7: both arms out, catches the chick and the robin, a big hug; face grin",
             "The wind turns round: the two clouds come back down, pop one after the other, and SKY CHICK and GOLDEN ROBIN tumble into the player's arms",
             "Purchase confirms; '+2 PETS' rises over the hug", "Pops in grey and purple, hearts", "Purchase (existing) · Fanfare (existing) · CloudShatter ×2",
             [*site(gy=.62, sea=.48, dark=0),
              E("gust", x=1.05, y=.1, x2=.4, y2=.7, w=.2, n=9, on=[0, .5]),
              sc(.9, .1, .12, "chick", air=True, to={"x": .42, "y": .62, "s": .2}, b=.4, e="out", kf={"clear": [[0, 0], [.4, 0], [.55, 1]]}),
              sc(.95, .05, .12, "robin", air=True, to={"x": .32, "y": .56, "s": .2}, b=.48, e="out", kf={"clear": [[0, 0], [.48, 0], [.62, 1]]}),
              pet(.36, .66, .11, "chick", air=True, fly=True, flip=True, on=[.45, 1], kf={"y": [[.45, .5], [.7, .64]]}),
              pet(.22, .6, .11, "robin", air=True, fly=True, on=[.55, 1], kf={"y": [[.55, .46], [.8, .58]]}),
              pet(.44, .56, .1, "piglet", air=True, flip=True),
              hk(.28, .95, .56, [[0, "stand", "wide"], [.6, "catchHug", "grin"]], look=1, wst="open", open=.5),
              E("hearts", x=.3, y=.4, n=6, a=.7, on=[.7, 1]), E("tsr", v="+2 PETS", x=.3, y=.26, s=.08, c="pink", glow="#ff8cc6", sc=0, to={"sc": 1}, a=.75, e="back", on=[.75, 1]),
              bars(), note("bought: the wind brings them back (the Always Save All pass plays this straight away)"),
              snd("Purchase", 0), snd("CloudShatter ×2", .45, 1), snd("Fanfare", .75, 2)]),
    ],
)

# ---- 9. greet and summary ----
GREET = dict(gy=.66, sea=.52, dark=0, cols=((.1, .62, 1), (.9, .5, 0)))
B9 = dict(
    id="v3-greet-summary", file="v3-09-greet-summary.html", cap="You saved a pet!",
    name="9. Greet the pet, then the run's summary",
    trigger="After beat 8 (offer declined or docked; after the catch if bought)",
    code="Builder: src/client/Pets/WakeReveal.luau (greet: no containers left to clean up; the camera frames the pet with head room), src/client/UI/RevealUI.luau / the run summary (each fact by what it describes), src/client/Flight/BodyPose.luau (greetLow, hugLow, hugClose, fistPump, cheer reused)",
    verdict="Answers the owner's animation note: a real hello (the pet comes down to the player, a hug), then each number on its own beat next to the thing it is about, in a clean frame: the wind has already taken the leftovers.",
    now="v5-08: the camera clips (3); for 21 frames (4-24) the player crouches between the robin, which floats over their head (4-18), and the chick; '+2 PETS' floats; money (12-19), distance and NEW BEST! (20) sit small at the left edge, far from the player. Helper: the flying robin touches the top edge and the leftover containers clutter the frame.",
    plan="The piglet floats down to the kneeling player and they hug, hearts round them. The player jumps up with a fist pump and the coins count up beside the fist; looks up and the distance counts up along a flight-path arc; NEW BEST! slams above the head while the player cheers. A short hold to end on. 3.0 s (as v5).",
    poses="hugLow (reuse) 0.36 s, the hug as the pet arrives 0.54 s (hugClose, reuse), fistPump (reuse) 1.08 s, stand looking up (Neck +35°) 1.50 s, cheer (reuse) with a hop 2.22 s, stand smiling at the camera 2.70 s. Gaze: the pet, the fist, the arc, the camera.",
    change="v2's greet-summary kept its facts in a row at the left; here coins sit by the fist, the distance along the arc, NEW BEST! above the head. The leftover jars are gone (the wind took them in beat 8).",
    reuse="BodyPose greetLow, hugLow, hugClose, fistPump, cheer; the run summary's numbers (money, distance, best) and their v5 timings (money 1.2, distance 1.8, best 2.47 there; 1.05, 1.68, 2.19 here); CoinGain, LandingChime, Fanfare",
    beats=[
        beat("Hello!", 0.9, "Medium, eye level, a clean frame (no leftover clouds): the player and the pet, head room above both", "35 mm · Fov 38",
             "POSE stand to hugLow at 0.4 (kneels, arms open), then a hug as the pet arrives; face happy; eyes on the pet",
             "BALLOON PIGLET floats down into the player's arms and nuzzles",
             "CAPTION \"You saved a pet!\" pops in at 0.3", "Hearts", "PetGreet (existing) · LandingChime (existing)",
             [*site(**GREET), pet(.58, .78, .12, "piglet", air=True, flip=True, kf={"y": [[0, .5], [.6, .82]], "x": [[0, .62], [.6, .54]]}),
              hk(.44, .96, .6, [[0, "stand", "happy"], [.4, "hugLow", "happy"]], look=1, wst="fold"),
              E("hearts", x=.5, y=.5, n=5, a=.5, on=[.5, 1]), cap("You saved a pet!", .3), bars(),
              tv(.5, .95, .5, .55, 35, [["P", .45, .55, PLAYER], ["pet", .55, .52, T["legendary"]]]),
              snd("PetGreet", .4), snd("LandingChime", .1, 1)]),
        beat("Coins", 0.6, "Same; a small push in", "35 to 40 mm",
             "POSE stand up into fistPump at 0.2 (the right fist up); face grin; eyes on the fist",
             "The piglet bobs beside the player", "The caption leaves; '+$54' counts up right beside the fist (coin icon)",
             "Coin sparkles", "CoinGain (existing) ticks",
             [*site(**GREET), pet(.6, .74, .12, "piglet", air=True, flip=True),
              hk(.44, .96, .6, [[0, "hugLow", "happy"], [.3, "fistPump", "grin"]], look=1, wst="fold"),
              E("fact", v="", cf=0, ct=54, pre="+$", x=.53, y=.4, s=.085, icon="coin", c="gold", glow="#ffe066", a=.25, on=[.25, 1]),
              cap_out("You saved a pet!", .25), bars(), snd("CoinGain ticks", .25)]),
        beat("Distance", 0.6, "Same", "40 mm · Fov 35",
             "POSE stand: looks up along the arc (Neck +35°); face awe", "The piglet looks up too",
             "A dotted flight-path arc draws over the sky; '1,294 m' counts up at its end (wing icon). Coins stay, dimmed",
             "none", "TimingTick (existing) ticks",
             [*site(**GREET), pet(.6, .74, .12, "piglet", air=True, flip=True),
              hero(.44, .96, .6, "stand", face="awe", look=.4, up=1, wst="fold"),
              E("fact", v="+$54", x=.53, y=.4, s=.07, icon="coin", c="gold", al=.75),
              E("arrow", x=.12, y=.6, x2=.68, y2=.3, cv=.25, c="#ffffff", al=.9),
              E("fact", v="", cf=0, ct=1294, suf=" m", x=.7, y=.3, s=.08, icon="wing", c="sky", glow="#9fe3ff", a=.3, on=[.3, 1]),
              bars(), snd("TimingTick ticks", .3)]),
        beat("New best!", 0.6, "Same; the camera bumps on the slam", "40 mm · Fov 35",
             "POSE cheer with a hop at 0.2 (both arms up); face grin", "The piglet spins",
             "NEW BEST! slams in above the player's head (gold, tilted, back ease from 220 %). The other two stay, dimmed",
             "Confetti stars", "BannerSlam (existing) · Fanfare (existing, short)",
             [*site(**GREET), pet(.6, .74, .12, "piglet", air=True, flip=True, spin=1),
              hk(.44, .96, .6, [[0, "stand", "awe"], [.2, "cheer", "grin"]], wst="fold", hop=True),
              E("fact", v="+$54", x=.53, y=.4, s=.07, icon="coin", c="gold", al=.6), E("fact", v="1,294 m", x=.7, y=.3, s=.065, icon="wing", c="sky", al=.6),
              E("tsr", v="NEW BEST!", x=.44, y=.2, s=.11, c="gold", glow="#fff3a0", rot=-4, sc=2.2, al=0, to={"sc": 1, "al": 1}, a=.15, b=.5, e="back"),
              E("bits", kind="star", dir="down", n=12, sz=.025, a=.3, on=[.3, 1]), E("shake", amp=2, a=.35, b=.6, on=[.35, .6]),
              bars(), snd("BannerSlam", .2), snd("Fanfare (short)", .3, 1)]),
        beat("Ready", 0.3, "Same; holds (the skip's end frame)", "40 mm · Fov 35",
             "POSE stand: looks at the camera and smiles", "The piglet looks at the camera too", "The three facts, dimmed", "none", "none",
             [*site(**GREET), pet(.6, .74, .12, "piglet", air=True), hero(.44, .96, .6, "stand", face="happy", wst="fold"),
              E("fact", v="+$54", x=.53, y=.4, s=.07, icon="coin", c="gold", al=.6), E("fact", v="1,294 m", x=.7, y=.3, s=.065, icon="wing", c="sky", al=.6),
              E("tsr", v="NEW BEST!", x=.44, y=.2, s=.11, c="gold", glow="#fff3a0", rot=-4), bars()]),
    ],
)

# ---- 10. the tailwind home ----
B10 = dict(
    id="v3-tailwind-home", file="v3-10-tailwind-home.html", cap="The tailwind takes you home!",
    name="10. The tailwind carries you and your pet home",
    trigger="After the summary",
    code="Builder: src/client/Pets/WakeReveal.luau (home phase: a real lift-off before the wipe; the wipe never shows plain white longer than 0.15 s), src/client/CutsceneClient.luau (wind wipe), src/client/Flight/BodyPose.luau (crouchPad, flight, land reused)",
    verdict="Answers the owner's animation note: the trip home is a lift-off you can see (crouch, launch, the legs trailing, the pet along for the ride), not ten frames of standing still and a white screen.",
    now="v5-09: ten frames standing still between the pets while the tailwind moves nothing (3-12); the robin fills the frame in the push-in (13-15); four frames of plain white (about 0.6 s, 16-19); a hub fade-in with a toast (20-24); no visible lift-off.",
    plan="The storm is gone and the sky is clear. A warm sky-blue wind ribbon curls in from behind; the wings open. The player crouches, launches up with the pet, and they shoot off along the ribbon; the wind wipe swirls straight into the hub, where they land on the launch pad. 2.2 s (v5: 1.6 s).",
    poses="stand 0.00 s, crouchPad (reuse, the anticipation dip) 0.75 s, flight (reuse) 0.85 s launching with the legs trailing (follow-through), flight 1.10 to 1.60 s, crouch (reuse) landing on the pad 1.84 s, stand 2.08 s. Gaze: up the ribbon, then home.",
    change="v2's tailwind plan kept; the lift-off gets a crouch and a launch, the pet flies along, the wipe swirls instead of fading to white.",
    reuse="CutsceneClient's wind wipe, BodyPose crouchPad / flight / land, the hub launch pad, Whirl, LandingChime",
    beats=[
        beat("The tailwind", 0.6, "Wide, low: the player and the pet small against a clear sky", "24 mm · Fov 53",
             "POSE stand: looks up at the wind (Neck +30°), face happy; the wings open (0.3 to 1)",
             "A warm sky-blue wind ribbon curls in from behind and lifts the leaves; the piglet perks up",
             "CAPTION \"The tailwind takes you home!\" pops in at 0.2", "The ribbon; leaves lift", "Whirl (existing, warm) · WindLoop (existing)",
             [*site(**GREET), E("gust", x=-.05, y=.95, x2=.9, y2=.3, w=.22, n=10, c="#ffffff"),
              E("bits", kind="petal", c="#8ee05a", dir="swirl", x=.4, y=.7, r=.2, n=8, sz=.03, rise=.2),
              pet(.56, .74, .11, "piglet", air=True, flip=True, kf={"y": [[0, .74], [.5, .7], [1, .74]]}),
              hero(.42, .96, .58, "stand", face="happy", look=.3, up=.8, wst="open", open=.3, to={"open": 1}),
              cap("The tailwind takes you home!", .2), bars(), tv(.5, .95, .45, .5, 24, [["P", .45, .55, PLAYER]]), snd("Whirl (warm)", 0)]),
        beat("Crouch, launch", 0.5, "Same wide; the camera starts to tilt up", "24 mm · Fov 53",
             "POSE stand to crouchPad (the 0.15 s dip, the anticipation) to flight at 0.5: launches up, the legs trail behind (the follow-through); face grin",
             "The piglet rises with them on its balloon",
             "Caption stays", "A dust ring on the launch", "WingFlapBig (existing) · LaunchWhoosh (existing)",
             [*site(**GREET), E("gust", x=-.05, y=.95, x2=.9, y2=.3, w=.22, n=10, c="#ffffff"),
              E("dust", x=.42, y=.96, r=.14, a=.45, b=1, on=[.45, 1]),
              pet(.56, .74, .11, "piglet", air=True, flip=True, kf={"y": [[0, .74], [.45, .74], [1, .5]]}),
              hk(.42, .96, .58, [[0, "stand", "happy"], [.3, "land", "grit"], [.5, "flight", "grin"]], wst="open", flap=True,
                 kf={"y": [[0, .96], [.45, .96], [1, .62]]}),
              cap("The tailwind takes you home!"), bars(), snd("WingFlapBig + LaunchWhoosh", .45)]),
        beat("Whoosh", 0.5, "Tilts up and pans right with them; the wind wipe swirls in", "24 mm · Fov 53",
             "POSE flight, tilted 30° into the climb; face grin", "The piglet flies alongside",
             "Caption leaves", "Speed streaks; the wind wipe (swirl) covers from 0.5", "Whirl (existing, peak)",
             [E("zbg", isl=False, clouds=3, cs=60), E("streaks", dir="left", n=14, al=.35),
              hero(.4, .62, .5, "flight", face="grin", air=True, wst="open", flap=True, rot=30, to={"x": .78, "y": .3}, e="in"),
              pet(.3, .7, .1, "piglet", air=True, to={"x": .66, "y": .42}, e="in"),
              cap_out("The tailwind takes you home!"),
              E("wipe", cov=0, kf={"cov": [[0, 0], [.5, 0], [1, 1]]}), bars(), snd("Whirl (peak)", 0)]),
        beat("Home", 0.6, "The wipe opens on the hub: the launch pad, the player landing on it", "28 mm · Fov 46",
             "POSE flight to land at 0.4 (knees bend), then stand; face happy",
             "The piglet lands beside the player",
             "none (a toast only if pets were called back)", "The wipe swirls open; never plain white for more than 0.15 s", "LandingChime (existing)",
             [E("bg", v="hub"), E("pad", x=.5, y=.84, s=.5),
              hk(.5, .86, .5, [[0, "flight", "grin"], [.4, "land", "happy"], [.8, "stand", "happy"]], wst="fold", kf={"y": [[0, .6], [.4, .86]]}),
              pet(.64, .86, .1, "piglet", flip=True, kf={"y": [[0, .6], [.5, .86]]}),
              E("wipe", cov=1, kf={"cov": [[0, 1], [.25, .9], [.6, 0]]}), bars(), snd("LandingChime", .4)]),
    ],
)

# ---- 11. repeat landings ----
SKIP = v2.SKIP
B11 = dict(
    id="v3-repeat-landing", file="v3-11-repeat-landing.html", cap="Save one before\nthe wind takes them!",
    name="11. Repeat landings: what can be skipped (the pick and the wind never skip)",
    trigger="Every landing after the first 3 (the saved Landings count)",
    code="Builder: src/server/Systems/PetGachaServer.luau (the saved Landings count, as v2), src/client/CutsceneClient.luau (skip sign and rules), src/client/Pets/WakeReveal.luau (jump to the pick, to the reveal's end, to home; captions only on landings 1-3 except the pick's)",
    verdict="Answers the owner (too long when it repeats): after 3 landings one tap jumps to the pick, the pick and the wind with its offer always play, big reveals always finish, and the captions step aside once you know the story.",
    now="v5-10: the skip works (Aeolus' loom and puff carry 'Tap anywhere to skip', 2-4; a white wipe, 5-6; the pick, 7-8), but the wake is still a black blob (9-12), the camera ends inside a wing and the chick (17-18), and CALL THEM BACK! sits on a jar that never left (19-21).",
    plan="Landings 1-3 play in full with their captions. From landing 4 a SKIP sign shows and the captions go, except the pick's, which is the instruction. A skip in beats 1-5 jumps to the pick; the pick never skips (30 s fuse); after the first swipe a skip jumps to the reveal's end frame; the wind and its CALL THEM BACK always play, then the sign returns and a tap goes home. Legendary and up are never cut short. Lengths here are illustrative.",
    poses="As each board.",
    change="v2's skip rules, moved onto the v3 beats: 'beats 1-4' becomes 'beats 1-5' (the clue is skippable), the uncork becomes the clear, and the whisk-away with its offer is locked on the strip.",
    reuse="CutsceneClient's skip sign, WakeReveal's jumps (to the pick, to the reveal's end, to home), the saved Landings count",
    beats=[
        beat("Landings 1 to 3: full", 1.0, "Any beat of the full version (here the theft)", "as each board",
             "As the full version", "As the full version", "No skip sign; every beat's caption shows", "none", "as each board",
             [E("zbg", isl=False, clouds=2, cs=14, dark=.45), E("aeolus", x=.56, y=.6, s=.2, mood="puff"),
              *[sc(x, y, .14, sp, air=True, g=.4) for x, y, sp in ((.4, .6, "chick"), (.52, .68, "robin"), (.64, .6, "piglet"))],
              hero(.22, .86, .44, "shield", back=True, air=True, wst="open"),
              cap("The storm stole 3 pets!"), E("tl", hi=[0, 1], y=.72), bars(), note("landings 1-3: full, with captions")]),
        beat("Landing 4 on: skip sign", 0.8, "The theft again", "as board 2",
             "As the full version", "As the full version", "The SKIP sign sits on the bottom letterbox bar, right (the existing sign, pulsing); no caption", "none", "none",
             [E("zbg", isl=False, clouds=2, cs=14, dark=.45), E("aeolus", x=.56, y=.6, s=.2, mood="puff"),
              *[sc(x, y, .14, sp, air=True, g=.4) for x, y, sp in ((.4, .6, "chick"), (.52, .68, "robin"), (.64, .6, "piglet"))],
              hero(.22, .86, .44, "shield", back=True, air=True, wst="open"),
              E("tl", hi=[1, 1], y=.72), bars(), SKIP]),
        beat("Skip in beats 1 to 5", 0.8, "A wind wipe, then the pick framing", "board 2, then board 6",
             "Stands at the clouds, ready", "The clouds have already landed", "SKIP tapped; the wipe covers the jump", "Wind wipe", "Whirl (existing)",
             [E("zbg", isl=False, clouds=2, dark=.45, on=[0, .5]), E("aeolus", x=.56, y=.6, s=.2, mood="puff", on=[0, .5]),
              *[E(**el, on=[.5, 1]) for el in site(gy=.56, sea=.46, dark=.12, cols=((.05, .52, 1), (.33, .36, 0), (.97, .46, 1)))],
              *[sc(x, y, s, sp, g=.3, on=[.5, 1]) for x, y, s, sp in PICK3], hero(.2, .97, .7, "stand", face="grit", look=.6, wst="open", on=[.5, 1]),
              E("wipe", cov=0, kf={"cov": [[0, 0], [.35, 1], [.6, 1], [1, 0]]}), E("tl", hi=[1, 5], jump=[1, 0, 5, 0], y=.72),
              bars(on=[0, .5]), E(**SKIP, on=[0, .3]), E("cursor", x=.87, y=.955, touch=True, clicks=1, at=.05, on=[0, .4]), snd("Whirl", .1, row=1)]),
        beat("The pick: never skips", 1.0, "The pick framing", "28 mm · Fov 46",
             "Picks as in board 6", "Clouds as in board 6",
             "No skip sign during the pick: a tap only picks. Its caption stays on every landing (it is the instruction); the 30 s fuse still runs",
             "none", "as board 6",
             [*site(gy=.56, sea=.46, dark=.12, cols=((.05, .52, 1), (.33, .36, 0), (.97, .46, 1))),
              sc(.47, .86, .3, "chick", g=.3), sc(.67, .8, .27, "robin", g=.3), sc(.87, .87, .3, "piglet", g=.3, hl=0, to={"g": 1, "hl": 1}, b=.6),
              hero(.2, .97, .7, "stand", face="awe", look=1, wst="open"), cap("Save one before\nthe wind takes them!"),
              E("tl", hi=[1, 5], y=.72), note("no skip sign here, ever")]),
        beat("Clear: skip to the reveal's end", 0.9, "Two-shot; the first swipe, then the reveal's end frame", "board 7",
             "Swipes once, then (skipped) stands with the pet", "The pet out, its three facts in place",
             "SKIP returns after the first swipe; a tap jumps to the end frame of the reveal: the pet out, the three facts in place",
             "A quick wind wipe", "Whirl (existing, short)",
             [*two(), sc(CX, .93, CS, "chick", sel=True, g=.5, on=[0, .45]),
              hk(HX, .95, .64, [[0, "swipeReady", "grit"], [.25, "swipe", "yell"]], look=1, wst="open", on=[0, .45]),
              pet(CX, .93, .17, "chick", flip=True, on=[.45, 1]), hero(HX - .04, .95, .64, "stand", face="happy", look=1, wst="open", open=.5, on=[.45, 1]),
              *[E(**el, on=[.45, 1]) for el in v2.facts(*COMMON_FACTS, 3)],
              E("wipe", cov=0, kf={"cov": [[0, 0], [.3, .9], [.5, .9], [.75, 0]]}), E("tl", hi=[1, 6], jump=[1, 6, 6, 1], y=.72),
              bars(), E(**SKIP, on=[0, .3]), E("cursor", x=.87, y=.955, touch=True, clicks=1, at=.05, on=[0, .4])]),
        beat("The wind always plays", 1.4, "The wide of board 8, then the wind wipe to the hub", "board 8, then board 10",
             "POSE reachUp after the clouds, then lands on the pad with the pet",
             "The two clouds rise and blow away (board 8, never skipped)",
             "A second tap after the reveal goes to the wind, not home: no skip sign while CALL THEM BACK! is up. The sign returns once the clouds are gone; a third tap goes home under the wind wipe",
             "Wind ribbon, then the wind wipe", "Whirl (existing) · LandingChime (existing)",
             [*[E(**el, on=[0, .55]) for el in site(gy=.62, sea=.48, dark=.05)],
              sc(.7, .46, .18, "chick", air=True, sx=1.08, on=[0, .55]), sc(.86, .4, .18, "robin", air=True, sx=1.08, on=[0, .55]),
              hero(.28, .95, .56, "reachUp", face="sad", look=1, up=1, wst="open", open=.5, on=[0, .55]),
              E("btn", **OFFER, x=.54, y=.6, on=[.05, .45]),
              E("bg", v="hub", on=[.6, 1]), E("pad", x=.5, y=.84, s=.5, on=[.6, 1]), hero(.5, .86, .5, "land", face="happy", wst="fold", on=[.6, 1]),
              pet(.64, .86, .1, "piglet", flip=True, on=[.6, 1]),
              E("wipe", cov=0, kf={"cov": [[0, 0], [.5, 0], [.62, 1], [.72, 1], [.95, 0]]}), E("tl", hi=[1, 9], jump=[1, 8, 9, 1], y=.72, on=[0, .6]),
              bars(), E(**SKIP, on=[.45, .6]), E("cursor", x=.87, y=.955, touch=True, clicks=1, at=.47, on=[.45, .6]),
              note("the wind and its CALL THEM BACK! always play; skip returns after")]),
        beat("Legendary and up: never cut short", 1.0, "The gold pillar (board 7c)", "board 7c",
             "Reacts as in board 7c", "The gold pillar plays out", "No skip sign during a Legendary-and-up clear until its facts are in", "GoldPillar, GoldRays", "as board 7c",
             [*two(0), E("dim", c="#2a1a00", al=.3), E("rays", x=CX, y=.6, r=.9, c="#ffe066", al=.28), E("beam", x=CX, y=.92, w=.16, c="#ffd23f", al=.85),
              hero(HX, .95, .64, "gasp", face="awe", look=1, wst="open", open=.6),
              E("tl", hi=[1, 6], gold=True, y=.72), bars(), note("Legendary and up: the skip sign stays hidden until the facts are in")]),
    ],
)
for _b in B11["beats"]:  # the skip strip sits on top of the scene, the wipes and the letterbox
    _b["draw"].sort(key=lambda el: el["t"] == "tl")

BOARDS = [B1, B2, B3, B4, B5, B6, B7A, B7B, B7C, B8, B9, B10, B11]

CALLS = [
    "Numbering: the brief's 'beat 6 three times' is the reveal (v2 numbered the uncork 6). In v3's story the pick is 6 and the clear is 7, so the three reveals are 07a (Common), 07b (Epic) and 07c (Legendary with the fake-out).",
    "The pets are wild sky pets, never the player's own: beat 1 shows them flying free, so losing two to the wind is a missed chance, not a loss, and the R$19 offer never threatens something the player owns.",
    "Why the clouds fall with you: Aeolus' blast goes through his own three clouds on its way to the player (beat 3), and he shakes his fist at the mistake. One cause for the theft, the fall and the clouds at the crash.",
    "The clear is a swipe (each swipe or tap is one hit; 1.5 s without input swipes by itself, a double tap clears at once, as WindJars' DOUBLE). Swipes by rarity: Common and Uncommon 1, Rare 2, Epic 2 and a hold, Legendary 3 with the fake-out, Mythic and up 3 and a hold. The player's wings beat with every swipe, so your own wind blows Aeolus' storm away.",
    "No UNCORK button: one tap picks, the swipe is the action. The pick keeps v5's framing (the helper's strongest sheet) and adds the acting.",
    "Clouds have no faces: they are pieces of Aeolus' storm, not characters; the pet inside is the character.",
    "Colours: storm clouds and Aeolus' board cloud use UITheme.Looks.slab (Wall #4F21A8 body, Edge #2A0C66 underside and outline, Tray #8C66E6 tops, Row #D4BFFF highlights, Track #35168A in the hollow) with a ZonesConfig sky-blue rim (#78BEFF); lightning uses PetsConfig.Rarities colours; the storm darkens the sky with Edge purple; each section's sky is ZonesConfig's Sky and Fog. Recolouring the 3D cloud in tools/art/aeolus.py is a builder step (not done here).",
    "Captions: one per story beat, a slab-purple ribbon at the top centre (the bottom holds the ground, the clouds and the pick's tap targets). They show on landings 1-3; from landing 4 only the pick's caption stays, because it is the instruction.",
    "The wind is the pick's timer (no countdown number): the clouds lean harder as the 30 s fuse runs (15 s the wind hisses, 25 s they hop), as WindJars' Pressure did with hiss and rattle.",
    "One new sound, CloudCrackle (pitch per tier), replaces JarRattle, CorkPop and CorkSqueak; everything else reuses AudioConfig sounds.",
    "Timings start from v5's measured beats (qa/save_beats/v5-beat-timing-pc_16x9.json). With a Common reveal the first landing grows from about 17.7 s plus the pick to about 23.7 s plus the pick (the flight, the theft and the clue are new beats, and each caption needs about 1.5 s to read); from landing 4 a skip jumps to the pick.",
    "Camera rule for the builder, from the v5 sheets: never closer than 9 studs to the player or a cloud, the whole body and the whole cloud in frame, at least 10 % head room over any pet, no wing between the lens and the subject.",
]
QUESTIONS = [
    "Swipe or blow? The boards use a swipe (the arms and a wing beat). The other option: the player blows the cloud away, mirroring Aeolus.",
    "Wild pets: OK that the three pets are wild sky pets met in flight (not pets the player already owns)?",
    "Captions after landing 3: hide them (boards) or keep them on every landing?",
    "Hover in the clue: the honest colour makes the best cloud obvious; keep the colour clue as is (the pick is then mostly 'which pet do I want'), or show only the silhouettes and light up the colour under the hover alone?",
]


# ------------------------------------------------------------------------------------------------------------------
def selfcheck():
    """What v1.check cannot see: pose keys, faces, captions."""
    hp = set(re.findall(r"(\w+): \[", v2.JS_V2[v2.JS_V2.index("const HP = {"):v2.JS_V2.index("const AIR")])) | set(V3_POSES)
    errs, files = [], set()
    for b in BOARDS:
        caps = {el["v"] for bt in b["beats"] for el in bt["draw"] if el["t"] == "cap"}
        if b["id"] != "v3-repeat-landing" and caps != {b["cap"]}:
            errs.append(f"{b['id']}: captions {caps} are not the board's one caption {b['cap']!r}")
        if len(b["cap"].replace("\n", " ").split()) > 7:
            errs.append(f"{b['id']}: caption longer than 7 words")
        if not b["file"].startswith("v3-") or b["file"] in files:
            errs.append(f"{b['id']}: file {b['file']}")
        files.add(b["file"])
        for k in ("poses", "change", "reuse", "cap"):
            if not b.get(k):
                errs.append(f"{b['id']}: missing {k}")
        for i, bt in enumerate(b["beats"], 1):
            for el in bt["draw"]:
                if el["t"] == "hero" and el.get("pose") not in hp:
                    errs.append(f"{b['id']} shot {i}: pose {el.get('pose')}")
                if el["t"] == "hero" and el.get("face") and el["face"] not in FACES:
                    errs.append(f"{b['id']} shot {i}: face {el['face']}")
                for key, v in (el.get("to") or {}).items():
                    if isinstance(v, (int, float)) and not isinstance(el.get(key), (int, float)):
                        errs.append(f"{b['id']} shot {i}: {el['t']} to.{key} has no start value (it would jump, not move)")
                keys = el.get("pk") or []
                if keys and [k[0] for k in keys] != sorted(k[0] for k in keys):
                    errs.append(f"{b['id']} shot {i}: pose keys out of order")
                for k in keys:
                    if not (2 <= len(k) <= 3 and 0 <= k[0] <= 1 and k[1] in hp and (len(k) == 2 or k[2] in FACES)):
                        errs.append(f"{b['id']} shot {i}: bad pose key {k}")
    return errs


def card(b, page, js):
    e = html.escape
    ctrl = v1.controls(b)
    ctrl["guides"] = {"type": "toggle", "label": "Guides: camera map, notes, sounds, palette", "value": True}
    ctrl["zone"] = {"type": "select", "label": "Section (sky and site dressing)", "options": ZONE_NAMES, "value": ZONE_NAMES[0]}
    head = "<!--CONTROLS\n" + json.dumps(ctrl, indent=1) + "\n-->\n"
    spec = {"id": b["id"], "name": b["name"], "bg": "sky", "zone": ZONE_NAMES[0], "beats": b["beats"]}
    for key, val in {"NAME": e(b["name"]), "STATUS": e(b["status"]), "CLS": v1.STATUS[b["status"]], "TRIGGER": e(b["trigger"]),
                     "AREA": "After-fall v3 (Aeolus' storm clouds) &middot; caption: &ldquo;" + e(b["cap"].replace("\n", " ")) + "&rdquo;",
                     "CODE": e(b["code"]), "VERDICT": e(b["verdict"]), "NOW": e(b["now"]), "PLAN": e(b["plan"]),
                     "NOWTITLE": "V5 IN GAME: WEAK FRAMES"}.items():
        page = page.replace("{{" + key + "}}", val)
    return head + page.replace("__SPEC__", json.dumps(spec).replace("</", "<\\/")).replace("__JS__", js)


def timing(b):
    s, out = 0.0, []
    for bt in b["beats"]:
        out.append(f"{bt['n']} {bt['d']:.2f} s ({s:.2f}-{s + bt['d']:.2f})")
        s += bt["d"]
    return s, " · ".join(out)


LENGTH = {"v3-pick": "player's pace (example {t} s; 30 s fuse)", "v3-repeat-landing": "illustrative {t} s",
          "v3-wind-takes-the-rest": "{u} s (+1.7 s if bought)"}


def secs(x):
    """2.0, 2.85, 4.35: two decimals, one trailing zero dropped."""
    v = f"{x:.2f}"
    return v[:-1] if v.endswith("0") else v
V5_NOW = {"v3-flying": "not in v5", "v3-storm-steals-pets": "not in v5 (storm 0-1.45 s)", "v3-knocked-down": "1.45-4.4 s (jarsFall to bellyFlop)",
          "v3-clouds-land": "4.4-7.2 s (bellyFlop to gaze)", "v3-the-clue": "inside 'gaze' 7.2-8.4 s", "v3-pick": "player's pace",
          "v3-clear-common": "2.5 s", "v3-clear-epic": "4.4 s", "v3-clear-legendary-fakeout": "6.2 s", "v3-wind-takes-the-rest": "2.2 s",
          "v3-greet-summary": "3.0 s", "v3-tailwind-home": "1.6 s", "v3-repeat-landing": "as v2"}


def index_md():
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    lines = [
        "# After-fall storyboards v3: Aeolus' storm clouds (2026-12-20)",
        "",
        "Owner on the v5 build: \"It doesnt really make sense for a jar to be there, could it be something else? The animations",
        "arent the best and the storyline is kind of hard to follow\". The owner chose storm clouds. Story in one line: Aeolus' storm",
        "steals three wild sky pets into little storm clouds, his gust knocks you down and the clouds fall too, you swipe one",
        "cloud away to free its pet, and the wind takes the other two unless you call them back.",
        "",
        "Nothing is built in the game until the owner OKs these boards. Play each card, retime any shot with its slider, switch",
        "Section for the sky and the site, turn Guides off for a clean frame. Rebuild with `python tools/storyboard_v3.py`",
        "(it reuses `tools/storyboard_v2.py` and `tools/storyboard_cards.py`). Report: `v3-report.md`.",
        "",
        "| # | Board | Caption | Length v3 | v5 now |",
        "|---|-------|---------|-----------|--------|",
    ]
    for b in BOARDS:
        t, _ = timing(b)
        length = LENGTH.get(b["id"], "{t} s").format(t=secs(t), u=secs(t - 1.7))
        lines.append(f"| {b['file'][3:6].strip('-')} | `{b['file']}` | {cell(b['cap'].replace(chr(10), ' '))} | {length} | {V5_NOW[b['id']]} |")
    lines += ["", "## Beat by beat", ""]
    for b in BOARDS:
        t, tl = timing(b)
        sounds = []
        for bt in b["beats"]:
            for s in re.split(r" · ", bt["sfx"]):
                if s and s not in sounds and s not in ("none", "as each board") and not s.startswith("as board"):
                    sounds.append(s)
        lines += [f"### {b['name']}", "",
                  f"- **Timing ({t:.2f} s):** {tl}",
                  f"- **Caption:** \"{b['cap'].replace(chr(10), ' ')}\"",
                  f"- **Key poses:** {b['poses']}",
                  f"- **Sound cues:** {' · '.join(sounds) or 'as each board'}",
                  f"- **What changes from v2:** {b['change']}",
                  f"- **Existing code reused:** {b['reuse']}",
                  f"- **Builder touches:** {b['code'].replace('Builder after the owner' + chr(39) + 's OK: ', '').replace('Builder: ', '')}", ""]
    lines += ["## Poses for BodyPose.luau (degrees, BodyPose's format)", ""]
    lines += [f"- **{k}:** {v}" for k, v in BODYPOSE.items()]
    lines += ["", "Reused as they are (they read once the camera keeps its distance and the avatar has colour): flight, lookBackGust,",
              "gustHit, tumble, flail, grabMiss, belly, lie, headUp, sitUp, leanListen, kneel, stand, crouchPad, reachUp, hugLow, hugClose,",
              "greetLow, greetHigh, fistPump, cheer, gasp, crouch. Board-only drawings with no BodyPose of their own: hover, wave, peer, sigh, catchHug, land (each board names the BodyPose to use). Retired with the jars: gripCork, tug, recoil (read as hugging, lunging or falling",
              "over in v5-06a frames 3-12 and v5-06b 2-11), crashSprawl (v5-03 15-21).", "",
              "## StormClouds.luau: WindJars' shape, cloud by cloud", "",
              "New(set, slots, places, calm, sfx) and Place / Tall / Mid as WindJars. Air(i, cf?) the theft path, the fall and the",
              "wind's path (beats 2, 3, 8). Bounce(i) the landing's squash (4). Awake, OnHover, OnTap, OnDouble, ForceHover the pick (5, 6).",
              "Pressure(p) the wind leaning on them over the fuse (6). SetPicked, Hop (5, 6). Strain(i, k) the shake under the swipes",
              "and the hold (7). Show(i, color, bright) the rarity lightning, also the fake-out's climb (5, 7c). Lift(i, studs) the",
              "fake-out's rise (7c). Pop(i, power) the burst: 1 puff, 2 purple burst, 3 into RevealStage.GoldPillar (7). Spout(i, on)",
              "the small puff that sets the pet down (7). MouthAt(i) becomes CoreAt(i) (where the pet sits, for the camera); CorkAt goes.",
              "Step, Clear, Destroy as WindJars. New: the silhouette inside (RescueCages' black model with a light rim) and Dent(i, dir)",
              "(RescueCages had one) for each swipe's hit.", "",
              "## Calls made", ""]
    lines += [f"{i}. {c}" for i, c in enumerate(CALLS, 1)]
    lines += ["", "## Questions for the owner", ""]
    lines += [f"{i}. {q}" for i, q in enumerate(QUESTIONS, 1)]
    lines.append("")
    return "\n".join(lines)


def main():
    page, js = build_page()
    for b in BOARDS:
        b["status"] = STATUS
    errors = v1.check(BOARDS) + selfcheck()
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    paths = []
    for b in BOARDS:
        p = OUT / b["file"]
        text = card(b, page, js)
        ctrl = json.loads(text[len("<!--CONTROLS"):text.index("-->")])  # the canvas reads this header
        assert ctrl["speed"] and ctrl["guides"] and len([k for k in ctrl if k[0] == "b" and k[1:].isdigit()]) == len(b["beats"])
        p.write_text(text, encoding="utf-8")
        paths.append(p)
    (OUT / "v3-index.md").write_text(index_md(), encoding="utf-8")
    print(f"wrote {len(paths)} v3 cards + v3-index.md to {OUT.relative_to(v1.ROOT)}; checks passed (v1.check, pose keys, captions, CONTROLS)")
    if "--no-smoke" not in sys.argv and not v1.smoke(paths):
        sys.exit(1)


if __name__ == "__main__":
    main()
