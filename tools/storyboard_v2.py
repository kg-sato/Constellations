"""After-fall remake storyboards (plan 2026-12-19, Aeolus' wind jars) -> review canvas cards.

Writes the twelve v2 boards to qa/canvas/10-motion-storyboards/ (v2-01-storm-gust.html .. v2-10-repeat-landing.html)
plus v2-index.md, where the Canvas Studio server picks them up. It reuses the v1 storyboard engine
(tools/storyboard_cards.py: page, animatic player, beat sliders, node smoke run) and adds what this sequence needs:
a blocky player with named poses and faces, Aeolus, the clay wind jars, small-cube pets, the hero crash site dressed
per section, TSR-style UI (glossy buttons, outlined gradient text with a soft glow), a top-view camera map per shot,
and sound cues that pop when they fire. Each card's CONTROLS: one slider per shot, playback speed, a Guides toggle
(camera map, notes and sound chips off for a clean frame) and a Section select (sky and site dressing).

    python tools/storyboard_v2.py            # write the cards and the index, then smoke-run each card in node
    python tools/storyboard_v2.py --no-smoke
"""
import html
import json
import sys

import storyboard_cards as v1

OUT = v1.OUT
STATUS = "PLAN v2"
v1.STATUS[STATUS] = "remade"
NEW = {"hero", "aeolus", "jar", "critter", "zbg", "site", "pile", "cover", "sitetop", "spout", "gust", "btn", "tsr",
       "chip", "fact", "sfx", "plan", "hand", "feather", "wipe", "hearts", "tl"}
v1.TYPES |= NEW
v1.NEEDS.update({k: v1.XY for k in ("hero", "aeolus", "jar", "critter", "pile", "cover", "sitetop", "spout", "btn",
                                       "tsr", "chip", "fact", "hand", "feather", "hearts")})
v1.NEEDS["gust"] = ("x", "y", "x2", "y2")
v1.NEEDS["plan"] = ("cx", "cy", "ax", "ay", "mm")
ZONE_NAMES = ["Breeze Valley", "Rainbow Cloudlands", "Thunder Spire", "Starlight Orbit", "Lunar Crater", "Zodiac Nebula"]


def swap(text, old, new):
    assert old in text, f"v1 template changed, cannot find: {old[:60]}"
    return text.replace(old, new, 1)


JS_V2 = r"""
// ---- v2 (after-fall remake, plan 2026-12-19): Aeolus, wind jars, small-cube pets, hero site, TSR-style UI ----
if (typeof P.guides !== 'boolean') P.guides = true;
if (typeof P.zone !== 'string') P.zone = SB.zone || 'Breeze Valley';
const GUIDE = { note: 1, plan: 1, sfx: 1, frame: 1 };
const INK = '#14161c', SKIN = '#ffd2a6', HAIR = '#4a3020', SHIRT = '#3f8cff', PANTS = '#2d3b6b', SHOE = '#1d2233';
const WINGC = '#9fe3ff', ASKIN = '#f1c9a5', ROBE = '#5b6b9a';
// ZonesConfig Sky / GroundTop / GroundTrim per section; the soft cover you crash into is the board's own call
const ZONES = {
  'Breeze Valley': { sky: '#5fb2ff', fog: '#d4ecff', top: '#6ed246', top2: '#4fae35', rock: '#a08a6e', trim: '#f0f0eb', cover: 'leaves', mound: '#5cae3a', c: ['#8ee05a', '#f2c94c', '#e0873a'] },
  'Rainbow Cloudlands': { sky: '#ffb8e6', fog: '#fff0fa', top: '#f2acdc', top2: '#d98cc4', rock: '#c98fb8', trim: '#ffffff', cover: 'cloud', mound: '#fbeaf6', c: ['#ffffff', '#ffd1ee', '#c9e8ff'] },
  'Thunder Spire': { sky: '#3a4a78', fog: '#7a8cb4', top: '#3d4356', top2: '#2b2f3d', rock: '#262a36', trim: '#3cdcff', cover: 'storm', mound: '#5d6585', c: ['#8a93ad', '#aab3cc', '#3cdcff'] },
  'Starlight Orbit': { sky: '#16286a', fog: '#4c6ab0', top: '#e1e6f0', top2: '#b9c2d8', rock: '#7d88a8', trim: '#3ca0ff', cover: 'stardust', mound: '#a8c4ff', c: ['#dfe8ff', '#fff6b0', '#7fb4ff'] },
  'Lunar Crater': { sky: '#141440', fog: '#3c4178', top: '#b9bcc8', top2: '#9599a8', rock: '#6f7280', trim: '#8cc8ff', cover: 'sand', mound: '#a3a7b5', c: ['#c9ccd6', '#e4e6ee', '#8cc8ff'] },
  'Zodiac Nebula': { sky: '#2e0f52', fog: '#7a3aa6', top: '#5a32a0', top2: '#43247a', rock: '#30185a', trim: '#ffc846', cover: 'nebula', mound: '#b06cff', c: ['#ff7ad9', '#ffd6f4', '#ffc846'] },
};
const DARK = { 'Thunder Spire': 1, 'Starlight Orbit': 1, 'Lunar Crater': 1, 'Zodiac Nebula': 1 };
const zoneName = (o) => (o && o.zone) || P.zone;
const ZONE = (o) => ZONES[zoneName(o)] || ZONES['Breeze Valley'];
function box(ctx, x, y, w, h, fill, r, lw) {
  rr(ctx, x, y, w, h, r == null ? Math.min(w, h) * 0.2 : r); ctx.fillStyle = fill; ctx.fill();
  if (lw !== 0) { ctx.lineWidth = lw || 1; ctx.strokeStyle = INK; ctx.stroke(); }
}
function mixHex(a, b, k) {
  const A = parseInt(a.slice(1), 16), B = parseInt(b.slice(1), 16), q = clamp(k);
  const ch = (s) => Math.round(((A >> s) & 255) + (((B >> s) & 255) - ((A >> s) & 255)) * q);
  return '#' + ((1 << 24) + (ch(16) << 16) + (ch(8) << 8) + ch(0)).toString(16).slice(1);
}
function seg(ctx, x1, y1, x2, y2, w, c, lw) {
  const a = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1);
  ctx.save(); ctx.translate(x1, y1); ctx.rotate(a); rr(ctx, -w * 0.45, -w / 2, L + w * 0.9, w, w * 0.32);
  ctx.fillStyle = c; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke(); ctx.restore();
}
// a two-part limb from (x, y): a1 = degrees from straight down (+ = away from the body), a2 = the bend at the elbow / knee
function limb2(ctx, x, y, a1, a2, l1, l2, w, side, c1, c2, end, lw) {
  const r1 = a1 * PI / 180, r2 = (a1 + a2) * PI / 180;
  const kx = x + side * Math.sin(r1) * l1, ky = y + Math.cos(r1) * l1, fx = kx + side * Math.sin(r2) * l2, fy = ky + Math.cos(r2) * l2;
  seg(ctx, x, y, kx, ky, w, c1, lw); seg(ctx, kx, ky, fx, fy, w * 0.94, c2, lw);
  if (end) box(ctx, fx - w * 0.62, fy - w * 0.55, w * 1.24, w * 1.1, end, w * 0.32, lw);
}

// ---- the player: blocky avatar, named poses (BodyPose names), faces, stepped-voxel wings ----
// lean, left arm [shoulder, elbow], right arm, left leg [hip, knee], right leg (degrees from straight down, + = outward).
// Grounded poses stand on their lowest foot; AIR poses hang from the hip. PROF poses are drawn side-on facing right
// (arms: far, near; legs: far, near; + = forward).
const HP = {
  stand: [0, 10, 0, 10, 0, 4, 0, 4, 0], flight: [0, 40, 10, 40, 10, 6, 0, 6, 0], sputter: [6, 16, 12, 16, 12, 12, 22, 12, 22],
  lookBackGust: [-8, 130, 30, 35, 20, 18, 25, 6, 30], gustHit: [-20, 155, 25, 165, -10, 42, 35, 28, 45],
  fallGasp: [0, 135, 20, 140, -10, 30, 25, 18, 35], tumble: [0, 140, 30, 100, -40, 50, 40, 20, 60], flail: [0, 90, 0, 90, 0, 30, 30, 30, 30],
  grabMiss: [12, 40, 25, 120, -6, 32, 25, 12, 35], belly: [0, 112, 10, 112, 10, 30, 0, 30, 0], crashSprawl: [0, 118, 20, 110, -20, 20, 50, 12, -40],
  sitUp: [-4, 32, 18, 32, 18, 80, -12, 80, -12], dazedShake: [0, 28, 15, 28, 15, 82, -12, 82, -12],
  leanListen: [14, 22, 8, 160, 27, 80, -12, 78, -10], kneel: [4, 16, 10, 16, 10, 8, -110, 62, -118],
  peer: [16, 30, -30, 40, -40, 8, -110, 62, -118], recoil: [-28, 120, 30, 125, 25, 84, -10, 78, -20],
  reachUp: [8, 24, 10, 172, 0, 6, 0, 10, 0], hugLow: [10, 76, -40, 76, -40, 8, -110, 62, -118], hug: [6, 55, -120, 55, -120, 6, 0, 6, 0],
  cheer: [0, 160, 10, 160, 10, 8, 0, 8, 0], fistPump: [0, 50, -110, 150, -140, 6, 0, 6, 0], gasp: [-6, 150, -150, 150, -150, 6, 0, 6, 0],
  hover: [0, 70, 20, 70, 20, 14, 18, 14, 18], land: [6, 40, 20, 40, 20, 24, -40, 24, -40], sigh: [12, 6, 4, 6, 4, 6, 0, 6, 0],
  wave: [0, 12, 0, 160, 0, 6, 0, 6, 0], throwUp: [0, 150, 20, 120, -40, 10, 0, 30, 0], catchHug: [6, 60, -110, 60, -110, 14, -20, 14, -20],
  pKneel: [6, 20, -10, 30, -24, 0, -90, 80, -80], pGrip: [16, 70, 14, 74, 10, 0, -90, 80, -80], pTug: [-10, 94, 4, 100, 0, 0, -90, 80, -80],
};
const AIR = { flight: 1, sputter: 1, lookBackGust: 1, gustHit: 1, fallGasp: 1, tumble: 1, flail: 1, grabMiss: 1, belly: 1, crashSprawl: 1, hover: 1 };
const PROF = { pKneel: 1, pGrip: 1, pTug: 1 };
function heroFace(ctx, hs, f, look, up, t, o) {
  const fx = o.prof ? hs * 0.14 : look * hs * 0.17, fy = -up * hs * 0.09, ex = hs * 0.2, ey = hs * 0.02 + fy, my = hs * 0.25 + fy, lw = Math.max(0.8, hs * 0.07);
  ctx.strokeStyle = INK; ctx.fillStyle = INK; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const eyes = (fn) => { for (const s of (o.prof ? [1] : [-1, 1])) fn(fx + s * ex, ey, s); };
  const brows = (dy, tilt) => eyes((x, y, s) => { ctx.beginPath(); ctx.moveTo(x - hs * 0.1, y - hs * 0.16 + dy + s * tilt * hs * 0.05); ctx.lineTo(x + hs * 0.1, y - hs * 0.16 + dy - s * tilt * hs * 0.05); ctx.stroke(); });
  const dots = () => eyes((x, y) => { rr(ctx, x - hs * 0.045, y - hs * 0.08, hs * 0.09, hs * 0.16, hs * 0.04); ctx.fillStyle = INK; ctx.fill(); });
  const smile = (k) => { ctx.beginPath(); ctx.arc(fx * 0.9, my - hs * 0.08, hs * 0.13, PI * (0.5 - 0.32 * k), PI * (0.5 + 0.32 * k)); ctx.stroke(); };
  if (f === 'wide' || f === 'shock' || f === 'awe') {
    eyes((x, y) => {
      ctx.fillStyle = '#ffffff'; ell(ctx, x, y, hs * 0.11, hs * 0.13); ctx.fill(); ctx.stroke(); ctx.fillStyle = INK;
      const pr = f === 'awe' ? 0.08 : 0.045; ell(ctx, x + look * hs * 0.03, y - up * hs * 0.03, hs * pr, hs * pr * 1.2); ctx.fill();
      if (f === 'awe') { ctx.fillStyle = '#ffffff'; ctx.fillRect(x - hs * 0.04, y - hs * 0.07, hs * 0.04, hs * 0.04); ctx.fillRect(x + hs * 0.02, y + hs * 0.02, hs * 0.025, hs * 0.025); }
    });
    brows(-hs * 0.05, -1); ctx.fillStyle = INK;
    const big = f === 'shock' ? 1 : 0.55; ell(ctx, fx * 0.9, my + hs * 0.02, hs * 0.075 * big + hs * 0.02, hs * 0.09 * big + hs * 0.02); ctx.fill();
  } else if (f === 'grit' || f === 'strain') {
    eyes((x, y, s) => { ctx.beginPath(); if (f === 'strain') { ctx.moveTo(x - s * hs * 0.08, y - hs * 0.06); ctx.lineTo(x + s * hs * 0.04, y); ctx.lineTo(x - s * hs * 0.08, y + hs * 0.06); } else { ctx.moveTo(x - hs * 0.08, y - s * hs * 0.04); ctx.lineTo(x + hs * 0.08, y + s * hs * 0.02); } ctx.stroke(); });
    brows(hs * 0.03, 1.4);
    ctx.fillStyle = '#ffffff'; rr(ctx, fx - hs * 0.13, my - hs * 0.06, hs * 0.26, hs * 0.11, hs * 0.03); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(fx - hs * 0.13, my - hs * 0.005); ctx.lineTo(fx + hs * 0.13, my - hs * 0.005); ctx.lineWidth = lw * 0.6; ctx.stroke();
  } else if (f === 'dazed') {
    eyes((x, y) => { ctx.beginPath(); for (let i = 0; i <= 22; i++) { const a = i / 22 * PI * 4 + t * 9, r = hs * 0.1 * i / 22; ctx.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); } ctx.stroke(); });
    ctx.beginPath(); for (let i = 0; i <= 8; i++) ctx.lineTo(fx - hs * 0.12 + i * hs * 0.03, my + Math.sin(i * 1.6 + t * 6) * hs * 0.025); ctx.stroke();
  } else if (f === 'ouch') {
    eyes((x, y, s) => { ctx.beginPath(); ctx.moveTo(x - s * hs * 0.08, y - hs * 0.07); ctx.lineTo(x + s * hs * 0.05, y); ctx.lineTo(x - s * hs * 0.08, y + hs * 0.07); ctx.stroke(); });
    ell(ctx, fx, my + hs * 0.02, hs * 0.1, hs * 0.07); ctx.fill();
  } else if (f === 'grin' || f === 'happy') {
    eyes((x, y) => { ctx.beginPath(); ctx.arc(x, y + hs * 0.04, hs * 0.08, PI * 1.15, PI * 1.85); ctx.stroke(); });
    if (f === 'grin') { ctx.beginPath(); ctx.moveTo(fx - hs * 0.15, my - hs * 0.05); ctx.lineTo(fx + hs * 0.15, my - hs * 0.05); ctx.quadraticCurveTo(fx + hs * 0.12, my + hs * 0.14, fx, my + hs * 0.14); ctx.quadraticCurveTo(fx - hs * 0.12, my + hs * 0.14, fx - hs * 0.15, my - hs * 0.05); ctx.fill(); ctx.fillStyle = '#ff7a8a'; ell(ctx, fx, my + hs * 0.08, hs * 0.06, hs * 0.035); ctx.fill(); }
    else smile(1);
    ctx.fillStyle = 'rgba(255,110,140,.45)'; for (const s of [-1, 1]) { ell(ctx, fx + s * hs * 0.3, my - hs * 0.06, hs * 0.07, hs * 0.04); ctx.fill(); }
  } else if (f === 'sad') {
    dots(); brows(-hs * 0.02, -1.6); ctx.beginPath(); ctx.arc(fx, my + hs * 0.1, hs * 0.1, PI * 1.2, PI * 1.8); ctx.stroke();
  } else if (f === 'squint') {
    eyes((x, y) => { ctx.beginPath(); ctx.moveTo(x - hs * 0.08, y); ctx.lineTo(x + hs * 0.08, y); ctx.stroke(); });
    brows(0, 0.8); ctx.beginPath(); ctx.moveTo(fx - hs * 0.07, my); ctx.lineTo(fx + hs * 0.07, my); ctx.stroke();
  } else if (f === 'yell') {
    dots(); brows(-hs * 0.05, -1.2); ctx.fillStyle = INK; ell(ctx, fx, my + hs * 0.03, hs * 0.12, hs * 0.1); ctx.fill(); ctx.fillStyle = '#ff7a8a'; ell(ctx, fx, my + hs * 0.08, hs * 0.07, hs * 0.035); ctx.fill();
  } else { dots(); smile(0.8); }
  if (o.sweat) { ctx.fillStyle = '#9fe0ff'; ctx.beginPath(); ctx.moveTo(hs * 0.42, -hs * 0.28); ctx.quadraticCurveTo(hs * 0.52, -hs * 0.12, hs * 0.42, -hs * 0.08); ctx.quadraticCurveTo(hs * 0.32, -hs * 0.12, hs * 0.42, -hs * 0.28); ctx.fill(); ctx.lineWidth = lw * 0.6; ctx.stroke(); }
}
function heroHead(ctx, hs, o, t) {
  const lw = Math.max(0.8, hs * 0.06);
  box(ctx, -hs / 2, -hs / 2, hs, hs, SKIN, hs * 0.2, lw);
  if (o.back) { box(ctx, -hs / 2, -hs / 2 - hs * 0.03, hs, hs * 0.86, HAIR, hs * 0.2, lw); return; }
  if (o.prof) { // side-on: hair over the top and the back half, one eye, a nose bump
    box(ctx, -hs / 2, -hs / 2 - hs * 0.05, hs, hs * 0.3, HAIR, hs * 0.18, lw); box(ctx, -hs / 2, -hs / 2, hs * 0.42, hs * 0.78, HAIR, hs * 0.18, lw);
    box(ctx, hs * 0.44, -hs * 0.02, hs * 0.12, hs * 0.14, SKIN, hs * 0.05, lw * 0.8);
    heroFace(ctx, hs, o.face || 'smile', 1, o.up || 0, t, o);
    return;
  }
  const lk = (o.look || 0) * hs * 0.1;
  box(ctx, -hs / 2, -hs / 2 - hs * 0.05, hs, hs * 0.3, HAIR, hs * 0.18, lw);
  ctx.fillStyle = HAIR; ctx.fillRect(-hs * 0.46 + lk, -hs * 0.27, hs * 0.26, hs * 0.1); ctx.fillRect(hs * 0.02 + lk, -hs * 0.27, hs * 0.3, hs * 0.08);
  heroFace(ctx, hs, o.face || 'smile', o.look || 0, o.up || 0, t, o);
  if (o.leaf) { ctx.save(); ctx.translate(hs * 0.14, -hs * 0.58); ctx.rotate(0.5); box(ctx, -hs * 0.14, -hs * 0.06, hs * 0.28, hs * 0.12, '#8ee05a', hs * 0.05, lw * 0.7); ctx.restore(); }
}
function heroWings(ctx, y, L, o, t) {
  const size = L * (o.ws || 0.7), c = o.wings, st = o.wst || 'open', bare = clamp(o.bare || 0), n = 3 * (1 - bare), lw = Math.max(0.7, L * 0.01);
  if (st === 'tuck') {
    if (o.prof) { [[0.13, -0.07], [0.11, 0.04], [0.09, 0.15]].forEach(([bs, dy], i) => box(ctx, -L * 0.15 - bs * L * 0.5 - i * L * 0.012, y + dy * L - bs * L * 0.5, bs * L, bs * L, i ? shade(c, 0.15 * i) : c, L * 0.02, lw)); return; }
    for (const s of [-1, 1]) box(ctx, s * L * 0.1 - L * 0.06, y - L * 0.05, L * 0.12, L * 0.24, c, L * 0.03, lw); return;
  }
  const open = st === 'fold' ? 0.02 : st === 'droop' ? -0.22 : st === 'flail' ? 0.55 + 0.45 * Math.sin(t * 13) : (o.open == null ? 0.75 : o.open);
  if (bare > 0) { // the frame stays when the feathers go: one bone per side
    const ang = (-55 + 100 * clamp(open, -0.2, 1.2)) * PI / 180;
    for (const s of [-1, 1]) {
      ctx.lineCap = 'round'; ctx.strokeStyle = INK; ctx.lineWidth = Math.max(1.4, L * 0.024); ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(s * Math.cos(ang) * size * 0.86, y - Math.sin(ang) * size * 0.86); ctx.stroke();
      ctx.strokeStyle = '#eef4ff'; ctx.lineWidth = Math.max(0.6, L * 0.011); ctx.stroke();
    }
  }
  if (n > 0.02) wingPair(ctx, 0, y, size, c, open, t, o.flap, n);
}
R.hero = (ctx, o, t) => {
  const L = (o.s || 0.6) * H, p = (HP[o.pose] || HP.stand).slice();
  if (o.aL) { p[1] = o.aL[0]; p[2] = o.aL[1]; } if (o.aR) { p[3] = o.aR[0]; p[4] = o.aR[1]; }
  if (o.lL) { p[5] = o.lL[0]; p[6] = o.lL[1]; } if (o.lR) { p[7] = o.lR[0]; p[8] = o.lR[1]; }
  if (o.lean != null) p[0] = o.lean;
  const w = Math.sin(t * 15);
  if (o.pose === 'flail') { p[1] = 95 + 65 * w; p[3] = 95 - 65 * w; p[5] = 30 + 22 * w; p[7] = 30 - 22 * w; }
  if (o.pose === 'pTug') p[0] -= 6 * Math.max(0, Math.sin(t * 8));
  if (o.pose === 'fistPump') p[3] = 150 + 14 * Math.sin(t * 14);
  if (o.pose === 'cheer') { p[1] = 160 + 10 * w; p[3] = 160 - 10 * w; }
  if (o.pose === 'wave') p[3] = 160 + 16 * Math.sin(t * 10);
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  const prof = PROF[o.pose] || o.prof, air = AIR[o.pose] || o.air, lw = Math.max(0.8, L * 0.014);
  const tH = 0.28 * L, tW = (prof ? 0.17 : 0.25) * L, hs = 0.32 * L, aw = 0.085 * L, lgw = 0.1 * L;
  const reach = (a1, a2) => 0.17 * L * Math.cos(a1 * PI / 180) + 0.16 * L * Math.cos((a1 + a2) * PI / 180);
  const ground = Math.max(reach(p[5], p[6]), reach(p[7], p[8])) - lgw * 0.2 + lgw * 0.55; // the lowest foot stands on y
  ctx.translate(o.x * W, o.y * H - (air ? 0 : ground) - (o.hop ? Math.abs(Math.sin(t * 9)) * L * 0.07 : 0));
  if (o.flip) ctx.scale(-1, 1);
  ctx.rotate((o.rot || 0) * PI / 180);
  const hx = prof ? 0 : 0.065 * L, far = (c) => prof ? shade(c, -0.22) : c;
  limb2(ctx, -hx, -lgw * 0.2, p[5], p[6], 0.17 * L, 0.16 * L, lgw, prof ? 1 : -1, far(PANTS), far(PANTS), far(SHOE), lw);
  limb2(ctx, hx, -lgw * 0.2, p[7], p[8], 0.17 * L, 0.16 * L, lgw, 1, PANTS, PANTS, SHOE, lw);
  ctx.rotate(p[0] * PI / 180);
  const wy = -tH * 0.8, sx = prof ? 0 : tW / 2 + aw * 0.15, sy = -tH + aw * 0.55;
  const ho = Object.assign({}, o, { prof });
  if (o.wings && !o.back) heroWings(ctx, wy, L, ho, t);
  if (prof) limb2(ctx, 0, sy, p[1], p[2], 0.145 * L, 0.135 * L, aw, 1, far(o.c || SHIRT), far(SKIN), far(SKIN), lw);
  box(ctx, -tW / 2, -tH, tW, tH, o.c || SHIRT, tW * 0.18, lw);
  ctx.fillStyle = 'rgba(255,255,255,.2)'; ctx.fillRect(-tW / 2 + lw, -tH + lw * 1.5, tW * 0.26, tH - lw * 3);
  ctx.fillStyle = '#ffd23f'; ctx.fillRect(-tW / 2 + lw * 0.6, -tH * 0.2, tW - lw * 1.2, tH * 0.09);
  if (o.wings && o.back) heroWings(ctx, wy, L, ho, t);
  ctx.save(); ctx.translate(prof ? 0 : (o.look || 0) * hs * 0.06, -tH - 0.015 * L - hs / 2);
  ctx.rotate(((o.tilt || 0) + (o.pose === 'dazedShake' ? Math.sin(t * 16) * 14 : 0)) * PI / 180);
  heroHead(ctx, hs, ho, t); ctx.restore();
  if (!prof) limb2(ctx, -sx, sy, p[1], p[2], 0.145 * L, 0.135 * L, aw, -1, o.c || SHIRT, SKIN, SKIN, lw);
  limb2(ctx, sx, sy, p[3], p[4], 0.145 * L, 0.135 * L, aw, 1, o.c || SHIRT, SKIN, SKIN, lw);
  if (o.lit) { // the jar's light on the player's face
    ctx.globalCompositeOperation = 'lighter'; const cy = -tH - hs * 0.4, g = ctx.createRadialGradient(hs * 0.3, cy, 1, hs * 0.3, cy, hs * 1.1);
    g.addColorStop(0, hexA(o.lit, 0.22 * (o.lita == null ? 1 : o.lita))); g.addColorStop(1, hexA(o.lit, 0)); ctx.fillStyle = g; ctx.fillRect(-hs * 1.5, cy - hs * 1.5, hs * 3, hs * 3);
  }
};

// ---- Aeolus: grumpy stepped-voxel storm god, head, arms and wind bag rising out of his storm cloud ----
function stormCloud(ctx, x, y, s, t, lw) {
  const puffs = [[-0.85, 0.05, 0.38], [-0.45, -0.12, 0.45], [0, -0.18, 0.5], [0.45, -0.1, 0.44], [0.85, 0.06, 0.36], [-0.2, 0.2, 0.5], [0.3, 0.22, 0.48]];
  ctx.fillStyle = '#353a58'; puffs.forEach(([px, py, r]) => { ell(ctx, x + px * s, y + py * s + s * 0.09, r * s, r * s * 0.62); ctx.fill(); });
  ctx.fillStyle = '#565c82'; puffs.forEach(([px, py, r]) => { ell(ctx, x + px * s, y + py * s, r * s * 0.95, r * s * 0.55); ctx.fill(); });
  ctx.fillStyle = 'rgba(170,180,220,.4)'; puffs.slice(0, 5).forEach(([px, py, r]) => { ell(ctx, x + px * s - r * s * 0.2, y + py * s - r * s * 0.22, r * s * 0.5, r * s * 0.24); ctx.fill(); });
  if (Math.sin(t * 2.7) > 0.9) {
    const k = Math.floor(t * 3); let bx = x + (rnd(k) - 0.5) * s, by = y - s * 0.1;
    ctx.strokeStyle = '#eaf6ff'; ctx.lineWidth = lw * 1.4; ctx.shadowColor = '#bfe3ff'; ctx.shadowBlur = 8; ctx.beginPath(); ctx.moveTo(bx, by);
    for (let i = 0; i < 4; i++) { bx += (rnd(i + k * 7) - 0.5) * s * 0.35; by += s * 0.13; ctx.lineTo(bx, by); }
    ctx.stroke(); ctx.shadowBlur = 0;
  }
}
function windBag(ctx, x, y, s, t, lw) {
  ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = '#8a5a32'; ctx.beginPath(); ctx.moveTo(-s * 0.18, -s * 0.45); ctx.quadraticCurveTo(-s * 0.62, -s * 0.2, -s * 0.5, s * 0.25);
  ctx.quadraticCurveTo(-s * 0.3, s * 0.55, s * 0.1, s * 0.5); ctx.quadraticCurveTo(s * 0.55, s * 0.4, s * 0.45, -s * 0.05); ctx.quadraticCurveTo(s * 0.35, -s * 0.35, s * 0.18, -s * 0.45);
  ctx.closePath(); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw; ctx.stroke();
  ctx.fillStyle = 'rgba(255,255,255,.16)'; ell(ctx, -s * 0.2, -s * 0.02, s * 0.12, s * 0.2); ctx.fill();
  box(ctx, -s * 0.2, -s * 0.6, s * 0.4, s * 0.17, '#ffc428', s * 0.05, lw);
  ctx.strokeStyle = 'rgba(230,245,255,.85)'; ctx.lineWidth = lw * 0.9;
  for (let i = 0; i < 2; i++) { const a = t * 4 + i * 3; ctx.beginPath(); ctx.arc(s * 0.05 + Math.cos(a) * s * 0.05, -s * 0.76 - i * s * 0.13, s * 0.08, a, a + PI * 1.4); ctx.stroke(); }
  ctx.restore();
}
function aeolusHead(ctx, S, mood, ch, t, lw) {
  for (let i = 0; i < 7; i++) { const a = PI * (1.02 + i * 0.16), r = S * 0.6; box(ctx, Math.cos(a) * r - S * 0.21, Math.sin(a) * r * 0.85 - S * 0.28, S * 0.42, S * 0.38, i % 2 ? '#cfd6e4' : '#aab3c8', S * 0.13, lw); }
  box(ctx, -S * 0.5, -S * 0.55, S, S, ASKIN, S * 0.16, lw);
  for (let i = -2; i <= 2; i++) box(ctx, i * S * 0.19 - S * 0.07, -S * 0.53 - Math.abs(i) * S * 0.035, S * 0.14, S * 0.1, i % 2 ? '#ffe680' : '#ffc428', S * 0.03, lw * 0.7);
  for (const s of [-1, 1]) { ctx.save(); ctx.translate(s * S * 0.2, -S * 0.22); ctx.rotate(s * (mood === 'laugh' ? -0.15 : 0.4)); box(ctx, -S * 0.18, -S * 0.065, S * 0.36, S * 0.13, '#4a5068', S * 0.03, lw); ctx.restore(); }
  for (const s of [-1, 1]) {
    if (mood === 'laugh') { ctx.strokeStyle = INK; ctx.lineWidth = lw * 1.4; ctx.beginPath(); ctx.arc(s * S * 0.2, -S * 0.04, S * 0.08, PI * 1.1, PI * 1.9); ctx.stroke(); continue; }
    box(ctx, s * S * 0.2 - S * 0.09, -S * 0.13, S * 0.18, S * 0.13, '#ffffff', S * 0.03, lw * 0.8);
    ctx.fillStyle = INK; ctx.fillRect(s * S * 0.2 - S * 0.03 - s * S * 0.02, -S * 0.11, S * 0.06, S * 0.09);
  }
  box(ctx, -S * 0.08, -S * 0.05, S * 0.16, S * 0.2, '#e8a98a', S * 0.06, lw * 0.8);
  [[0.92, 0.22], [0.76, 0.2], [0.52, 0.2], [0.28, 0.16]].forEach(([bw, bh], i) => box(ctx, -S * bw / 2 + Math.sin(t * 3 + i) * S * 0.02, S * 0.3 + i * S * 0.16, S * bw, S * bh, i % 2 ? '#cfd6e4' : '#e6ebf5', S * 0.07, lw));
  const cr = S * (0.12 + 0.14 * ch);
  for (const s of [-1, 1]) { ctx.fillStyle = ch > 0.3 ? '#f39a98' : '#f0b8a0'; ell(ctx, s * S * (0.25 + 0.07 * ch), S * 0.2, cr, cr * 0.88); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw * 0.8; ctx.stroke(); }
  if (mood === 'blow') { ctx.fillStyle = '#7a2b2b'; ell(ctx, 0, S * 0.25, S * 0.07, S * 0.08); ctx.fill(); ctx.strokeStyle = '#c2565a'; ctx.lineWidth = lw * 1.5; ctx.stroke(); }
  else if (mood === 'puff') box(ctx, -S * 0.08, S * 0.22, S * 0.16, S * 0.05, '#c2565a', S * 0.02, lw * 0.6);
  else if (mood === 'laugh') { ctx.fillStyle = '#5a1f22'; ctx.beginPath(); ctx.ellipse(0, S * 0.22, S * 0.2, S * 0.16, 0, 0, PI); ctx.closePath(); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw; ctx.stroke(); ctx.fillStyle = '#ffffff'; ctx.fillRect(-S * 0.15, S * 0.22, S * 0.3, S * 0.045); }
  else if (mood === 'fist') { box(ctx, -S * 0.15, S * 0.19, S * 0.3, S * 0.1, '#ffffff', S * 0.02, lw * 0.8); ctx.strokeStyle = INK; ctx.lineWidth = lw * 0.6; for (let i = 1; i < 4; i++) { ctx.beginPath(); ctx.moveTo(-S * 0.15 + i * S * 0.075, S * 0.19); ctx.lineTo(-S * 0.15 + i * S * 0.075, S * 0.29); ctx.stroke(); } }
  else { ctx.strokeStyle = INK; ctx.lineWidth = lw * 1.4; ctx.beginPath(); ctx.arc(0, S * 0.36, S * 0.13, PI * 1.2, PI * 1.8); ctx.stroke(); }
}
R.aeolus = (ctx, o, t) => {
  const S = (o.s || 0.3) * H, rise = clamp(o.rise == null ? 1 : o.rise), mood = o.mood || 'glare', lw = Math.max(0.9, S * 0.045);
  const ch = clamp(o.cheeks == null ? (mood === 'puff' || mood === 'blow' ? 1 : 0) : o.cheeks);
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x * W, o.y * H); if (o.flip) ctx.scale(-1, 1);
  ctx.save(); ctx.beginPath(); ctx.rect(-S * 5, -S * 6, S * 10, S * 6.3); ctx.clip(); // he rises out of the cloud (y = 0.3 S)
  ctx.translate(0, (1 - rise) * S * 3 + (mood === 'laugh' ? Math.sin(t * 22) * S * 0.03 : 0));
  box(ctx, -S * 0.95, -S * 1.15, S * 1.9, S * 1.45, ROBE, S * 0.14, lw);
  ctx.fillStyle = '#7d8cbc'; ctx.beginPath(); ctx.moveTo(-S * 0.9, -S * 1.05); ctx.lineTo(-S * 0.5, -S * 1.12); ctx.lineTo(S * 0.75, S * 0.25); ctx.lineTo(S * 0.35, S * 0.3); ctx.closePath(); ctx.fill();
  box(ctx, -S * 0.13, -S * 1.13, S * 0.26, S * 0.2, '#ffd23f', S * 0.05, lw);
  windBag(ctx, -S * 1.62, -S * 0.72, S * 0.8, t, lw);
  seg(ctx, -S * 0.9, -S * 0.95, -S * 1.42, -S * 0.78, S * 0.36, ROBE, lw); seg(ctx, -S * 1.42, -S * 0.78, -S * 1.3, -S * 0.42, S * 0.32, ASKIN, lw);
  if (mood === 'fist') { const sh = Math.sin(t * 26) * S * 0.07; seg(ctx, S * 0.9, -S * 0.95, S * 1.35, -S * 1.5 + sh, S * 0.36, ROBE, lw); box(ctx, S * 1.15, -S * 1.92 + sh, S * 0.38, S * 0.38, ASKIN, S * 0.08, lw); }
  else if (mood === 'laugh') { seg(ctx, S * 0.9, -S * 0.95, S * 1.2, -S * 0.42, S * 0.36, ROBE, lw); box(ctx, S * 0.55, -S * 0.6, S * 0.38, S * 0.34, ASKIN, S * 0.08, lw); }
  else { seg(ctx, S * 0.9, -S * 0.95, S * 1.45, -S * 0.6, S * 0.36, ROBE, lw); box(ctx, S * 1.3, -S * 0.64, S * 0.36, S * 0.36, ASKIN, S * 0.08, lw); }
  ctx.save(); ctx.translate(0, -S * 1.72); aeolusHead(ctx, S, mood, ch, t, lw); ctx.restore();
  ctx.restore();
  stormCloud(ctx, 0, S * 0.3, S * 2.3, t, lw);
  for (let i = 0; i < (o.jars || 0); i++) drawJar(ctx, S * (1.55 + i * 0.36), S * 0.02, S * 0.5, { g: 0.35, c: ['#bec4cc', '#409cff', '#ffc428'][i % 3], shake: 0.3, rot: (i - 1) * 6 }, t);
};

// ---- the wind jar: a stepped clay amphora, cork, Greek key band, cracks that leak the rarity's light ----
const JAR_ROWS = [[0.3, 0.06], [0.46, 0.09], [0.62, 0.12], [0.68, 0.14], [0.6, 0.1], [0.44, 0.07], [0.22, 0.13], [0.32, 0.05]];
const CRACKS = [[[0, -0.56], [0.05, -0.5], [0.01, -0.45], [0.06, -0.38], [0.02, -0.31], [0.07, -0.24], [0.03, -0.17]],
  [[0.01, -0.45], [-0.06, -0.42], [-0.1, -0.36], [-0.17, -0.33]], [[0.06, -0.38], [0.13, -0.35], [0.18, -0.3], [0.24, -0.29]]];
function jarPath(ctx, h) { // the stepped silhouette, base at y = 0; returns the lip's y
  let y = 0; const pts = [];
  JAR_ROWS.forEach(([w, hh]) => { pts.push([w * h / 2, y]); y -= hh * h; pts.push([w * h / 2, y]); });
  ctx.beginPath(); ctx.moveTo(-pts[0][0], 0); pts.forEach(([px, py]) => ctx.lineTo(px, py));
  for (let i = pts.length - 1; i >= 0; i--) ctx.lineTo(-pts[i][0], pts[i][1]);
  ctx.closePath(); return y;
}
function drawJar(ctx, x, y, h, o, t) {
  const sh = clamp(o.shake || 0, 0, 2), g = clamp(o.g == null ? 0.3 : o.g), crack = clamp(o.crack == null ? 0.35 : o.crack), lw = Math.max(0.9, h * 0.03);
  const c = o.c2 ? mixHex(o.c || '#bec4cc', o.c2, o.mix || 0) : (o.c || '#bec4cc');
  ctx.save(); ctx.translate(x + Math.sin(t * 47 + x) * sh * h * 0.025, y - Math.abs(Math.sin(t * 31 + x)) * sh * h * 0.05);
  if (!o.air) { ctx.fillStyle = 'rgba(0,0,0,.24)'; ell(ctx, 0, 0, h * 0.38, h * 0.07); ctx.fill(); }
  if (o.hl) { ctx.save(); ctx.globalAlpha *= clamp(o.hl); ctx.strokeStyle = o.sel ? '#ffd23f' : '#ffffff'; ctx.lineWidth = o.sel ? 2.6 : 1.8; ell(ctx, 0, 0, h * (o.sel ? 0.46 : 0.54 + 0.04 * Math.sin(t * 6)), h * 0.12); ctx.stroke(); ctx.restore(); }
  ctx.rotate(((o.rot || 0) + Math.sin(t * 39 + x * 0.1) * sh * 5) * PI / 180);
  if (g > 0.02) { const rg = ctx.createRadialGradient(0, -h * 0.42, h * 0.05, 0, -h * 0.42, h * (0.5 + 0.8 * g)); rg.addColorStop(0, hexA(c, 0.7 * g)); rg.addColorStop(1, hexA(c, 0)); ctx.fillStyle = rg; ctx.fillRect(-h * 1.5, -h * 1.8, h * 3, h * 2.5); }
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s * h * 0.1, -h * 0.66); ctx.lineTo(s * h * 0.3, -h * 0.66); ctx.lineTo(s * h * 0.3, -h * 0.47); ctx.strokeStyle = INK; ctx.lineWidth = h * 0.085; ctx.stroke(); ctx.strokeStyle = '#c0663a'; ctx.lineWidth = h * 0.045; ctx.stroke(); }
  const lip = jarPath(ctx, h), body = ctx.createLinearGradient(-h * 0.34, 0, h * 0.34, 0);
  body.addColorStop(0, '#f6ae78'); body.addColorStop(0.42, '#d7793f'); body.addColorStop(1, '#8a4020');
  ctx.fillStyle = body; ctx.fill();
  ctx.save(); ctx.clip();
  let yy = 0; const tops = [];
  JAR_ROWS.forEach(([w, hh]) => { tops.push([yy - hh * h, hh * h, w * h]); yy -= hh * h; });
  const [by, bh, bw] = tops[3]; // the black-figure band with a Greek key in clay orange
  ctx.fillStyle = '#2b1c18'; ctx.fillRect(-h, by, h * 2, bh);
  ctx.strokeStyle = '#e8925a'; ctx.lineWidth = Math.max(0.6, h * 0.02); ctx.beginPath();
  for (let k = 0; k < 6; k++) { const kx = -bw * 0.42 + k * bw * 0.15, ky = by + bh * 0.25; ctx.moveTo(kx, ky + bh * 0.5); ctx.lineTo(kx, ky); ctx.lineTo(kx + bw * 0.1, ky); ctx.lineTo(kx + bw * 0.1, ky + bh * 0.3); ctx.lineTo(kx + bw * 0.05, ky + bh * 0.3); }
  ctx.stroke();
  ctx.strokeStyle = 'rgba(90,30,10,.35)'; ctx.lineWidth = Math.max(0.5, h * 0.012);
  tops.forEach(([ty]) => { ctx.beginPath(); ctx.moveTo(-h, ty); ctx.lineTo(h, ty); ctx.stroke(); });
  ctx.fillStyle = 'rgba(255,255,255,.22)'; ctx.fillRect(-h * 0.25, -h * 0.4, h * 0.06, h * 0.3);
  if (!o.eyes && h > 26) { const [sy0, shh] = tops[4]; ctx.strokeStyle = 'rgba(255,236,210,.75)'; ctx.lineWidth = Math.max(0.6, h * 0.014); ctx.beginPath(); for (let k = 0; k <= 14; k++) { const a = k / 14 * PI * 3.2, r = h * 0.035 * k / 14; ctx.lineTo(Math.cos(a) * r, sy0 + shh * 0.5 + Math.sin(a) * r); } ctx.stroke(); }
  ctx.restore();
  jarPath(ctx, h); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke();
  if (g > 0.02) { ctx.save(); ctx.shadowColor = c; ctx.shadowBlur = 4 + 12 * g; ctx.globalAlpha *= 0.25 + 0.55 * g; jarPath(ctx, h); ctx.strokeStyle = c; ctx.lineWidth = lw * 1.1; ctx.stroke(); ctx.restore(); }
  const parts = [clamp(crack * 1.6), clamp((crack - 0.35) / 0.4), clamp((crack - 0.6) / 0.4)];
  CRACKS.forEach((pts, ci) => {
    const n = Math.floor(parts[ci] * (pts.length - 1) + 1e-6); if (parts[ci] <= 0) return;
    const path = () => { ctx.beginPath(); ctx.moveTo(pts[0][0] * h, pts[0][1] * h); for (let i = 1; i <= n; i++) ctx.lineTo(pts[i][0] * h, pts[i][1] * h); };
    ctx.save(); ctx.globalAlpha *= 0.5 + 0.5 * g; ctx.shadowColor = c; ctx.shadowBlur = 4 + 12 * g; path(); ctx.strokeStyle = c; ctx.lineWidth = Math.max(1.2, h * 0.04); ctx.stroke();
    ctx.shadowBlur = 0; path(); ctx.strokeStyle = mixHex(c, '#ffffff', 0.55); ctx.lineWidth = Math.max(0.5, h * 0.014); ctx.stroke(); ctx.restore();
    if (g > 0.55) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha *= (g - 0.55) * 1.6; ctx.fillStyle = hexA(c, 0.55);
      for (let i = 1; i <= n; i++) { const [px, py] = pts[i], a = Math.atan2(py + 0.45, px) + (i % 2 ? 0.3 : -0.3), L = h * (0.5 + 0.4 * Math.sin(t * 3 + i + ci)); ctx.beginPath(); ctx.moveTo(px * h, py * h); ctx.lineTo(px * h + Math.cos(a - 0.08) * L, py * h + Math.sin(a - 0.08) * L); ctx.lineTo(px * h + Math.cos(a + 0.08) * L, py * h + Math.sin(a + 0.08) * L); ctx.closePath(); ctx.fill(); }
      ctx.restore(); }
  });
  if (o.eyes) { const blink = Math.sin(t * 2.6) > 0.85 ? 0.15 : 1; ctx.save(); ctx.globalAlpha *= clamp(o.eyes); for (const s of [-1, 1]) { ctx.fillStyle = '#ffffff'; ell(ctx, s * h * 0.045, -h * 0.47, h * 0.032, h * 0.04 * blink); ctx.fill(); ctx.fillStyle = INK; ell(ctx, s * h * 0.045 + h * 0.008, -h * 0.47, h * 0.016, h * 0.022 * blink); ctx.fill(); } ctx.restore(); }
  if (o.cork !== 'gone') { const cy = o.corkY || 0; ctx.save(); ctx.translate(0, lip - h * 0.05 - cy * h * 1.6); ctx.rotate(cy * 3.2);
    if (g > 0.05) { ctx.save(); ctx.shadowColor = c; ctx.shadowBlur = 8 * g; ctx.fillStyle = hexA(c, 0.8 * g); ctx.fillRect(-h * 0.11, h * 0.05, h * 0.22, h * 0.02); ctx.restore(); }
    box(ctx, -h * 0.1, -h * 0.07, h * 0.2, h * 0.13, '#dcb87e', h * 0.03, lw); ctx.fillStyle = '#a8804a'; ctx.fillRect(-h * 0.05, -h * 0.04, h * 0.03, h * 0.03); ctx.fillRect(h * 0.03, 0, h * 0.03, h * 0.03); ctx.restore(); }
  if (o.hiss) for (let i = 0; i < 4; i++) { const ph = (t * 2.2 + i * 0.25) % 1, s = i % 2 ? 1 : -1; ctx.globalAlpha = clamp(o.hiss) * (1 - ph) * 0.85; ctx.fillStyle = '#ffffff'; ell(ctx, s * (h * 0.13 + ph * h * 0.32), lip - h * 0.02 - ph * h * 0.28, h * 0.035 * (1 + ph * 1.6), h * 0.03 * (1 + ph * 1.6)); ctx.fill(); }
  ctx.restore();
}
R.jar = (ctx, o, t) => { ctx.globalAlpha = o.al == null ? 1 : clamp(o.al); drawJar(ctx, o.x * W, o.y * H, (o.s || 0.25) * H, o, t); };

// ---- pets: small-cube animals (PetsConfig colours), feet at (x, y), facing right ----
const PETS = { chick: ['#ffe25c', '#fffaeb', '#ff9628'], robin: ['#ffaa28', '#ffdc5a', '#ff5a28'], piglet: ['#ffaac4', '#ffecf0', '#5ac8ff'], puppy: ['#fafaff', '#bee1ff', '#5a463c'], bunny: ['#c8ffe1', '#ffffff', '#ffa0be'] };
function petEye(ctx, x, y, r) { ctx.fillStyle = INK; rr(ctx, x - r, y - r * 1.2, r * 2, r * 2.4, r * 0.8); ctx.fill(); ctx.fillStyle = '#ffffff'; ctx.fillRect(x - r * 0.45, y - r * 0.95, r * 0.7, r * 0.7); }
const PET_DRAW = {
  chick: (ctx, S, c, o, t, lw) => {
    box(ctx, -S * 0.22, -S * 0.09, S * 0.15, S * 0.09, c[2], 1, lw * 0.7); box(ctx, S * 0.06, -S * 0.09, S * 0.15, S * 0.09, c[2], 1, lw * 0.7);
    box(ctx, -S * 0.42, -S * 0.86, S * 0.84, S * 0.8, c[0], S * 0.26, lw); box(ctx, -S * 0.08, -S * 0.5, S * 0.4, S * 0.36, c[1], S * 0.14, 0);
    ctx.save(); ctx.translate(-S * 0.18, -S * 0.5); ctx.rotate(o.fly ? -0.7 + Math.sin(t * 20) * 0.5 : 0.15); box(ctx, -S * 0.2, -S * 0.1, S * 0.32, S * 0.22, shade(c[0], -0.12), S * 0.08, lw); ctx.restore();
    box(ctx, -S * 0.02, -S * 1.0, S * 0.1, S * 0.17, c[0], 1, lw * 0.7); box(ctx, S * 0.09, -S * 0.96, S * 0.08, S * 0.13, c[0], 1, lw * 0.7);
    box(ctx, S * 0.4, -S * 0.63, S * 0.18, S * 0.12, c[2], S * 0.03, lw * 0.8); petEye(ctx, S * 0.22, -S * 0.64, S * 0.055);
  },
  robin: (ctx, S, c, o, t, lw) => {
    box(ctx, -S * 0.08, -S * 0.12, S * 0.06, S * 0.12, '#7a4a2a', 0, lw * 0.6); box(ctx, S * 0.07, -S * 0.12, S * 0.06, S * 0.12, '#7a4a2a', 0, lw * 0.6);
    ctx.save(); ctx.translate(-S * 0.38, -S * 0.44); ctx.rotate(-0.5); box(ctx, -S * 0.34, -S * 0.08, S * 0.38, S * 0.17, shade(c[0], -0.18), S * 0.04, lw); ctx.restore();
    box(ctx, -S * 0.42, -S * 0.72, S * 0.8, S * 0.6, c[0], S * 0.2, lw); box(ctx, S * 0.06, -S * 0.58, S * 0.3, S * 0.42, c[1], S * 0.12, 0);
    box(ctx, S * 0.06, -S * 1.04, S * 0.46, S * 0.42, c[0], S * 0.14, lw); box(ctx, S * 0.5, -S * 0.88, S * 0.17, S * 0.1, '#ffd23f', S * 0.02, lw * 0.8); petEye(ctx, S * 0.34, -S * 0.86, S * 0.05);
    ctx.save(); ctx.translate(-S * 0.1, -S * 0.54); ctx.rotate(o.fly ? -1.2 + Math.sin(t * 22) * 0.6 : 0.1); box(ctx, -S * 0.3, -S * 0.1, S * 0.44, S * 0.22, c[2], S * 0.06, lw); ctx.restore();
  },
  piglet: (ctx, S, c, o, t, lw) => {
    const bs = o.bal == null ? 1 : o.bal, bx = S * (o.bx == null ? -0.25 : o.bx) + Math.sin(t * 2) * S * 0.08, by = -S * 1.9;
    ctx.strokeStyle = INK; ctx.lineWidth = lw * 0.6; ctx.beginPath(); ctx.moveTo(-S * 0.22, -S * 0.7); ctx.quadraticCurveTo(-S * 0.45, -S * 1.2, bx, by + S * 0.34 * bs); ctx.stroke();
    if (bs > 0.05) { box(ctx, bx - S * 0.3 * bs, by - S * 0.34 * bs, S * 0.6 * bs, S * 0.7 * bs, c[2], S * 0.26 * bs, lw); ctx.fillStyle = 'rgba(255,255,255,.55)'; ctx.fillRect(bx - S * 0.17 * bs, by - S * 0.22 * bs, S * 0.1 * bs, S * 0.17 * bs); }
    for (const lx of [-0.36, -0.16, 0.12, 0.3]) box(ctx, lx * S, -S * 0.2, S * 0.13, S * 0.2, shade(c[0], -0.12), S * 0.03, lw * 0.8);
    ctx.strokeStyle = shade(c[0], -0.25); ctx.lineWidth = lw * 1.4; ctx.beginPath(); ctx.arc(-S * 0.56, -S * 0.5, S * 0.07, 0, PI * 1.6); ctx.stroke();
    box(ctx, -S * 0.5, -S * 0.72, S * 0.92, S * 0.56, c[0], S * 0.18, lw);
    ctx.save(); ctx.translate(-S * 0.1, -S * 0.72); ctx.rotate(-0.5 + Math.sin(t * 12) * 0.3); box(ctx, -S * 0.08, -S * 0.26, S * 0.2, S * 0.28, '#ffffff', S * 0.06, lw * 0.8); ctx.restore();
    box(ctx, S * 0.18, -S * 0.98, S * 0.52, S * 0.5, c[0], S * 0.15, lw);
    box(ctx, S * 0.2, -S * 1.08, S * 0.13, S * 0.14, shade(c[0], -0.14), S * 0.03, lw * 0.8); box(ctx, S * 0.5, -S * 1.08, S * 0.13, S * 0.14, shade(c[0], -0.14), S * 0.03, lw * 0.8);
    box(ctx, S * 0.62, -S * 0.8, S * 0.2, S * 0.2, c[1], S * 0.06, lw * 0.8); ctx.fillStyle = INK; ctx.fillRect(S * 0.66, -S * 0.73, S * 0.04, S * 0.06); ctx.fillRect(S * 0.74, -S * 0.73, S * 0.04, S * 0.06);
    petEye(ctx, S * 0.47, -S * 0.82, S * 0.05); ctx.fillStyle = 'rgba(255,110,150,.5)'; ell(ctx, S * 0.38, -S * 0.66, S * 0.06, S * 0.04); ctx.fill();
  },
  puppy: (ctx, S, c, o, t, lw) => {
    for (const lx of [-0.34, -0.16, 0.1, 0.26]) box(ctx, lx * S, -S * 0.22, S * 0.12, S * 0.22, c[0], S * 0.03, lw * 0.8);
    ctx.save(); ctx.translate(-S * 0.45, -S * 0.62); ctx.rotate(-0.9 + Math.sin(t * 14) * 0.35); box(ctx, -S * 0.05, -S * 0.3, S * 0.1, S * 0.3, c[0], S * 0.04, lw * 0.8); ctx.restore();
    box(ctx, -S * 0.46, -S * 0.7, S * 0.86, S * 0.5, c[0], S * 0.16, lw);
    for (let i = 0; i < 4; i++) { ctx.fillStyle = c[1]; ell(ctx, S * (0.04 + i * 0.09), -S * 0.68, S * 0.07, S * 0.06); ctx.fill(); }
    box(ctx, S * 0.14, -S * 1.02, S * 0.5, S * 0.46, c[0], S * 0.15, lw);
    box(ctx, S * 0.56, -S * 0.82, S * 0.2, S * 0.18, c[1], S * 0.06, lw * 0.8); ctx.fillStyle = INK; ctx.fillRect(S * 0.7, -S * 0.82, S * 0.07, S * 0.06);
    box(ctx, S * 0.1, -S * 1.0, S * 0.14, S * 0.34, c[2], S * 0.05, lw * 0.8); box(ctx, S * 0.5, -S * 1.04, S * 0.12, S * 0.22, c[2], S * 0.04, lw * 0.8);
    petEye(ctx, S * 0.42, -S * 0.84, S * 0.05);
  },
  bunny: (ctx, S, c, o, t, lw) => {
    box(ctx, -S * 0.3, -S * 0.12, S * 0.2, S * 0.12, c[0], S * 0.04, lw * 0.7); box(ctx, S * 0.08, -S * 0.12, S * 0.2, S * 0.12, c[0], S * 0.04, lw * 0.7);
    ctx.fillStyle = '#ffffff'; ell(ctx, -S * 0.44, -S * 0.46, S * 0.12, S * 0.12); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw * 0.8; ctx.stroke();
    box(ctx, -S * 0.4, -S * 0.72, S * 0.74, S * 0.62, c[0], S * 0.22, lw); box(ctx, S * 0.08, -S * 1.04, S * 0.46, S * 0.44, c[0], S * 0.15, lw);
    for (const ex of [0.14, 0.34]) { ctx.save(); ctx.translate(ex * S, -S * 1.0); ctx.rotate(-0.12 + ex * 0.3 + Math.sin(t * 3 + ex) * 0.05); box(ctx, -S * 0.07, -S * 0.5, S * 0.14, S * 0.52, c[0], S * 0.06, lw * 0.8); box(ctx, -S * 0.03, -S * 0.44, S * 0.06, S * 0.38, c[2], S * 0.03, 0); ctx.restore(); }
    petEye(ctx, S * 0.36, -S * 0.86, S * 0.05);
  },
};
R.critter = (ctx, o, t) => {
  const S = (o.s || 0.14) * H, c = PETS[o.sp] || PETS.chick, lw = Math.max(0.7, S * 0.06);
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x * W, o.y * H - (o.hop ? Math.abs(Math.sin(t * 8 + o.x * 5)) * S * 0.3 : 0));
  if (!o.air) { ctx.fillStyle = 'rgba(0,0,0,.2)'; ell(ctx, 0, 0, S * 0.5, S * 0.08); ctx.fill(); }
  if (o.aura) { const g = ctx.createRadialGradient(0, -S * 0.5, 1, 0, -S * 0.5, S * 1.3); g.addColorStop(0, hexA(o.aura, 0.55)); g.addColorStop(1, hexA(o.aura, 0)); ctx.fillStyle = g; ctx.fillRect(-S * 1.4, -S * 1.9, S * 2.8, S * 2.8); }
  ctx.rotate(((o.rot || 0) + (o.spin ? t * o.spin * 57.3 : 0)) * PI / 180);
  if (o.flip) ctx.scale(-1, 1);
  (PET_DRAW[o.sp] || PET_DRAW.chick)(ctx, S, c, o, t, lw);
};

// ---- the hero crash site: zone sky, floating island ledge, broken marble columns, the soft cover pile ----
R.zbg = (ctx, o, t) => {
  const z = ZONE(o), zn = zoneName(o);
  if (o.down) { // looking straight down at the cloud sea
    const g0 = ctx.createLinearGradient(0, 0, 0, H); g0.addColorStop(0, DARK[zn] ? z.fog : '#eef7ff'); g0.addColorStop(1, DARK[zn] ? z.sky : '#cfe6ff'); ctx.fillStyle = g0; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 12; i++) { const a = rnd(i) * PI * 2, d = ((t * 0.5 + rnd(i + 4)) % 1), x = W / 2 + Math.cos(a) * d * W * 0.7, y = H * 0.6 + Math.sin(a) * d * H * 0.7; cloud(ctx, x, y, 30 + d * 70, DARK[zn] ? 'rgba(210,220,250,.35)' : 'rgba(255,255,255,.85)'); }
    return;
  }
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, z.sky); g.addColorStop(1, z.fog); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  if (DARK[zn]) for (let i = 0; i < 46; i++) { ctx.globalAlpha = 0.3 + 0.7 * Math.abs(Math.sin(t * (0.5 + rnd(i)) + i)); ctx.fillStyle = '#ffffff'; ctx.fillRect(rnd(i + 3) * W, rnd(i + 7) * H * 0.7, 1.2, 1.2); }
  ctx.globalAlpha = 1;
  if (o.isl !== false) for (let i = 0; i < 3; i++) {
    const x = ((0.16 + i * 0.34 + (o.pan || 0) * (0.3 + i * 0.1)) % 1.1) * W, y = H * ((o.sea == null ? 0.5 : o.sea) - 0.1 + 0.05 * (i % 2)), s = 12 + 7 * (i % 2);
    ctx.globalAlpha = 0.45; ctx.fillStyle = shade(z.top, 0.35); ctx.fillRect(x - s, y - 2, s * 2, 3); ctx.fillStyle = shade(z.rock, 0.4);
    ctx.beginPath(); ctx.moveTo(x - s, y + 1); ctx.lineTo(x + s, y + 1); ctx.lineTo(x + s * 0.3, y + s * 0.8); ctx.lineTo(x - s * 0.2, y + s * 0.9); ctx.closePath(); ctx.fill();
  }
  ctx.globalAlpha = 1;
  if (o.sea != null) { const sy = o.sea * H, col = DARK[zn] ? 'rgba(170,180,225,.55)' : 'rgba(255,255,255,.95)';
    for (let i = 0; i < 9; i++) cloud(ctx, ((i * 47 + t * 4) % (W + 80)) - 40, sy + (i % 3) * 5, 60 + (i % 3) * 14, col);
    ctx.fillStyle = col; ctx.fillRect(0, sy + 8, W, H - sy); }
  if (o.clouds) for (let i = 0; i < o.clouds; i++) {
    const x = o.rush ? (i * 97) % W : ((i * 83 + t * (o.cs || 6) * (1 + i % 2)) % (W + 140)) - 70;
    const y = o.rush ? H + 40 - ((t * o.rush * 160 + i * 61) % (H + 90)) : H * (0.15 + 0.18 * (i % 4));
    cloud(ctx, x, y, 50 + 20 * (i % 3), o.dark ? 'rgba(90,96,128,.85)' : 'rgba(255,255,255,.85)');
  }
  if (o.dark) { ctx.globalAlpha = clamp(o.dark); ctx.fillStyle = '#1a1e30'; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1; }
};
function column(ctx, x, y, h, broken, z) {
  const w = h * 0.16, cap = w * 1.5, base = y - h * 0.08, top = y - h * (broken ? 0.84 : 0.92);
  box(ctx, x - cap / 2, base, cap, h * 0.08, '#e9e3d6', 1, 0.8);
  ctx.fillStyle = '#f3efe6'; ctx.fillRect(x - w / 2, top, w, base - top);
  ctx.fillStyle = 'rgba(0,0,0,.12)'; for (let i = 1; i < 3; i++) ctx.fillRect(x - w / 2 + i * w / 3, top, 0.8, base - top);
  ctx.strokeStyle = INK; ctx.lineWidth = 0.8; ctx.strokeRect(x - w / 2, top, w, base - top);
  if (broken) { ctx.fillStyle = '#f3efe6'; ctx.beginPath(); ctx.moveTo(x - w / 2, top); ctx.lineTo(x - w * 0.15, top - h * 0.07); ctx.lineTo(x + w * 0.05, top - h * 0.02); ctx.lineTo(x + w / 2, top - h * 0.09); ctx.lineTo(x + w / 2, top); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  else box(ctx, x - cap / 2, top - h * 0.08, cap, h * 0.08, '#e9e3d6', 1, 0.8);
  ctx.fillStyle = z.trim; ctx.globalAlpha = 0.75; ctx.fillRect(x - w / 2, top + (base - top) * 0.3, w, 1.6); ctx.globalAlpha = 1;
}
R.site = (ctx, o, t) => {
  const z = ZONE(o), gy = (o.gy == null ? 0.66 : o.gy) * H;
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  (o.cols || []).forEach((c) => column(ctx, (c[0] - (o.pan || 0)) * W, gy + 2, c[1] * H, c[2], z));
  const g = ctx.createLinearGradient(0, gy, 0, H); g.addColorStop(0, z.top); g.addColorStop(1, z.top2); ctx.fillStyle = g; ctx.fillRect(0, gy, W, H - gy + 1);
  ctx.fillStyle = shade(z.top, 0.3); ctx.fillRect(0, gy, W, 1.6);
  ctx.fillStyle = 'rgba(0,0,0,.06)'; for (let j = 1; j < 7; j++) ctx.fillRect(0, gy + j * j * 2.2, W, 1);
};
function coverBit(ctx, kind, x, y, s, rot, c) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = c;
  if (kind === 'leaves') { ctx.fillRect(-s, -s * 0.45, s * 2, s * 0.9); ctx.strokeStyle = 'rgba(0,0,0,.25)'; ctx.lineWidth = 0.5; ctx.strokeRect(-s, -s * 0.45, s * 2, s * 0.9); }
  else if (kind === 'stardust') star4(ctx, 0, 0, s * 1.2, 0);
  else if (kind === 'sand') ctx.fillRect(-s * 0.45, -s * 0.45, s * 0.9, s * 0.9);
  else { ell(ctx, 0, 0, s * 1.25, s); ctx.fill(); }
  ctx.restore();
}
R.pile = (ctx, o, t) => {
  const z = ZONE(o), x = o.x * W, y = o.y * H, w = (o.w || 0.4) * W, h = (o.h || 0.14) * H * (1 - 0.35 * (o.dent || 0));
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  let yy = y; const tiers = [[1, 0.42], [0.8, 0.33], [0.52, 0.25]];
  tiers.forEach(([tw, th], i) => { const ww = w * tw, hh = h * th; yy -= hh; box(ctx, x - ww / 2, yy, ww, hh + 3, i ? shade(z.mound, 0.08 * i) : z.mound, hh * 0.7, 0.9); });
  for (let i = 0; i < 34; i++) { const a = rnd(i + 11), b = rnd(i + 23), tw = 1 - b * 0.5; coverBit(ctx, z.cover, x + (a - 0.5) * w * tw * 0.92, y - b * h * 0.9 - 2, 1.6 + rnd(i) * 1.8, i * 1.7, z.c[i % 3]); }
};
R.cover = (ctx, o, t) => {
  const z = ZONE(o), n = o.n || 26, cx = o.x * W, cy = o.y * H, R0 = (o.r || 0.35) * H;
  for (let i = 0; i < n; i++) {
    const a = -PI * (0.05 + 0.9 * rnd(i + 2)), d = R0 * (0.35 + 0.65 * rnd(i + 5)) * EASE.out(o.u);
    ctx.globalAlpha = 1 - o.u * 0.7; coverBit(ctx, z.cover, cx + Math.cos(a) * d * 1.5, cy + Math.sin(a) * d + (o.grav == null ? 40 : o.grav) * o.u * o.u, 2 + rnd(i) * 2.5, t * 4 + i, z.c[i % 3]);
  }
};
R.sitetop = (ctx, o, t) => {
  const z = ZONE(o), x = o.x * W, y = o.y * H, r = (o.r || 0.3) * H;
  const octo = (rad, dy) => { ctx.beginPath(); for (let i = 0; i < 8; i++) { const a = (i + 0.5) / 8 * PI * 2; ctx.lineTo(x + Math.cos(a) * rad, y + dy + Math.sin(a) * rad * 0.86); } ctx.closePath(); };
  octo(r * 1.05, r * 0.1); ctx.fillStyle = shade(z.rock, -0.1); ctx.fill();
  octo(r, 0); ctx.fillStyle = z.top; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 1; ctx.stroke();
  for (let i = 0; i < 8; i++) { if (i === 2 || i === 5) continue; const a = i / 8 * PI * 2; box(ctx, x + Math.cos(a) * r * 0.74 - r * 0.06, y + Math.sin(a) * r * 0.64 - r * 0.06, r * 0.12, r * 0.12, '#f3efe6', 1, 0.8); }
  ctx.fillStyle = z.mound; ell(ctx, x, y, r * 0.34, r * 0.28); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 0.8; ctx.stroke();
  for (let i = 0; i < 18; i++) coverBit(ctx, z.cover, x + (rnd(i) - 0.5) * r * 0.55, y + (rnd(i + 4) - 0.5) * r * 0.42, r * 0.035 + 1, i, z.c[i % 3]);
};

// ---- winds: Aeolus' gust, the wind spout a jar lets out, the wind-wipe transition ----
R.gust = (ctx, o, t) => {
  const x1 = o.x * W, y1 = o.y * H, x2 = o.x2 * W, y2 = o.y2 * H, wd = (o.w || 0.3) * H, n = o.n || 10, a = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1);
  ctx.globalAlpha = o.al == null ? 0.95 : clamp(o.al); ctx.translate(x1, y1); ctx.rotate(a);
  const g = ctx.createLinearGradient(0, 0, L, 0); g.addColorStop(0, 'rgba(230,245,255,.55)'); g.addColorStop(1, 'rgba(230,245,255,0)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(0, -wd * 0.1); ctx.lineTo(L, -wd); ctx.lineTo(L, wd); ctx.lineTo(0, wd * 0.1); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = o.c || '#ffffff'; ctx.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const ph = (t * 2.4 + rnd(i + 3)) % 1, xs = ph * L * 0.9, len = L * (0.16 + 0.12 * rnd(i + 5)), ys = (rnd(i) - 0.5) * 2 * wd * (0.12 + 0.88 * xs / L);
    ctx.lineWidth = 1 + rnd(i + 7) * 1.6; ctx.beginPath(); ctx.moveTo(xs, ys); ctx.quadraticCurveTo(xs + len * 0.5, ys + Math.sin(t * 9 + i) * 4, xs + len, ys); ctx.stroke();
    if (i % 3 === 0) { ctx.beginPath(); ctx.arc(xs + len, ys - 3, 3, PI * 0.5, PI * 2.1); ctx.stroke(); }
  }
};
R.spout = (ctx, o, t) => {
  const x = o.x * W, y = o.y * H, h = (o.h == null ? 0.5 : o.h) * H, w = (o.w || 0.14) * H, c = o.c || '#ffffff', n = 9;
  if (h < 1) return;
  ctx.globalAlpha = o.al == null ? 0.9 : clamp(o.al);
  if (o.c) { const g = ctx.createLinearGradient(0, y, 0, y - h); g.addColorStop(0, hexA(c, 0.35)); g.addColorStop(1, hexA(c, 0)); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - w * 0.15, y); ctx.lineTo(x - w + (o.lean || 0) * h, y - h); ctx.lineTo(x + w + (o.lean || 0) * h, y - h); ctx.lineTo(x + w * 0.15, y); ctx.closePath(); ctx.fill(); }
  for (let i = 0; i < n; i++) {
    const f = i / (n - 1), yy = y - f * h, r = w * (0.18 + 0.82 * f), xo = Math.sin(t * 7 + i * 0.9) * r * 0.25 + (o.lean || 0) * f * h, sp = (t * 2 + i * 0.3) % 1;
    ctx.strokeStyle = i % 2 ? 'rgba(255,255,255,.9)' : hexA(c, 0.9); ctx.lineWidth = 1.1 + f * 1.3;
    ctx.beginPath(); ctx.ellipse(x + xo, yy, Math.max(0.5, r), Math.max(0.3, r * 0.28), 0, PI * (0.15 + sp * 0.3), PI * (1.7 + sp * 0.3)); ctx.stroke();
  }
};
R.wipe = (ctx, o, t) => {
  const cov = clamp(o.cov == null ? 0.5 : o.cov); if (cov <= 0.001) return; const r = cov * W * 0.8;
  ctx.translate(W / 2, H / 2); ctx.rotate(t * 3);
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, Math.max(1, r)); g.addColorStop(0, 'rgba(240,252,255,1)'); g.addColorStop(0.8, 'rgba(205,242,255,.98)'); g.addColorStop(1, 'rgba(205,242,255,0)');
  ctx.fillStyle = g; ell(ctx, 0, 0, r * 1.25, r); ctx.fill();
  ctx.strokeStyle = 'rgba(120,200,240,.7)'; ctx.lineWidth = 3; for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.arc(0, 0, r * (0.18 + i * 0.17), i, i + PI * 1.2); ctx.stroke(); }
};
R.feather = (ctx, o, t) => { const s = (o.s || 0.035) * H; ctx.globalAlpha = o.al == null ? 1 : clamp(o.al); ctx.translate(o.x * W + Math.sin(t * 3) * s * 0.9, o.y * H); ctx.rotate(Math.sin(t * 2.5) * 0.6); box(ctx, -s / 2, -s * 0.8, s, s * 1.6, o.c || WINGC, s * 0.2, 0.8); ctx.fillStyle = 'rgba(255,255,255,.55)'; ctx.fillRect(-s * 0.1, -s * 0.7, s * 0.2, s * 1.4); };
R.hand = (ctx, o, t) => { const s = (o.s || 0.05) * H; ctx.translate(o.x * W, o.y * H); ctx.rotate(((o.rot || 0) + Math.sin(t * 6) * 9) * PI / 180); box(ctx, -s * 0.3, -s * 1.6, s * 0.6, s * 1.6, SHIRT, s * 0.15, 0.8); box(ctx, -s * 0.42, -s * 2.2, s * 0.84, s * 0.7, SKIN, s * 0.2, 0.8); box(ctx, s * 0.3, -s * 2.18, s * 0.22, s * 0.36, SKIN, s * 0.1, 0.8); };
function heart(ctx, x, y, s) { ctx.fillStyle = '#ff5fa2'; ctx.beginPath(); ctx.moveTo(x, y + s * 0.9); ctx.bezierCurveTo(x - s * 1.3, y, x - s * 0.6, y - s * 0.9, x, y - s * 0.3); ctx.bezierCurveTo(x + s * 0.6, y - s * 0.9, x + s * 1.3, y, x, y + s * 0.9); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 0.7; ctx.stroke(); }
R.hearts = (ctx, o, t) => { for (let i = 0; i < (o.n || 5); i++) { const ph = (t * 0.8 + rnd(i)) % 1; ctx.globalAlpha = (1 - ph) * (o.al == null ? 1 : o.al); heart(ctx, o.x * W + (rnd(i + 3) - 0.5) * W * 0.14 + Math.sin(t * 3 + i) * 3, o.y * H - ph * H * 0.25, 3 + rnd(i + 5) * 2.5); } };

// ---- TSR-style UI: glossy buttons with a bottom lip, thick dark outlines, gradient text with a soft glow ----
const PAL = { lime: ['#d8ff6a', '#62d41c', '#2f8a0e'], gold: ['#fff08a', '#ffb21f', '#b06400'], red: ['#ff8a7a', '#ff3b3b', '#a01818'], blue: ['#8fdcff', '#2f9bff', '#1450a8'],
  purple: ['#e2b8ff', '#a25bff', '#541aa8'], grey: ['#ffffff', '#c3c9d4', '#59606b'], pink: ['#ffc2e3', '#ff4fa6', '#a8125e'], white: ['#ffffff', '#dfe8f6', '#8892a6'], sky: ['#ffffff', '#9fe3ff', '#2f7fc0'] };
function tsrText(ctx, v, x, y, size, c1, c2, glow, align) {
  ctx.font = '900 ' + size + 'px ' + FONT; ctx.textAlign = align || 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  if (glow) { ctx.save(); ctx.shadowColor = glow; ctx.shadowBlur = size * 0.8; ctx.fillStyle = glow; ctx.globalAlpha *= 0.6; ctx.fillText(v, x, y); ctx.restore(); }
  ctx.lineWidth = Math.max(2, size * 0.3); ctx.strokeStyle = INK; ctx.strokeText(v, x, y);
  const g = ctx.createLinearGradient(0, y - size * 0.5, 0, y + size * 0.5); g.addColorStop(0, c1 || '#ffffff'); g.addColorStop(1, c2 || c1 || '#ffffff');
  ctx.fillStyle = g; ctx.fillText(v, x, y);
}
function star5(ctx, x, y, r) { ctx.beginPath(); for (let i = 0; i < 10; i++) { const a = -PI / 2 + i * PI / 5, q = i % 2 ? r * 0.45 : r; ctx.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } ctx.closePath(); }
function icon(ctx, k, x, y, s, t) {
  ctx.save(); ctx.translate(x, y); const lw = Math.max(0.8, s * 0.09);
  if (k === 'cork') { box(ctx, -s * 0.3, -s * 0.38, s * 0.6, s * 0.76, '#d9b47c', s * 0.12, lw); ctx.fillStyle = '#a8804a'; ctx.fillRect(-s * 0.14, -s * 0.16, s * 0.1, s * 0.1); ctx.fillRect(s * 0.06, s * 0.08, s * 0.1, s * 0.1); }
  else if (k === 'coin') { ctx.fillStyle = '#ffd23f'; ell(ctx, 0, 0, s * 0.45, s * 0.45); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw; ctx.stroke(); tsrText(ctx, '$', 0, s * 0.03, s * 0.55, '#fff6b0', '#ffb21f'); }
  else if (k === 'robux') { ctx.beginPath(); for (let i = 0; i < 6; i++) { const a = i / 6 * PI * 2 + PI / 6; ctx.lineTo(Math.cos(a) * s * 0.45, Math.sin(a) * s * 0.45); } ctx.closePath(); ctx.fillStyle = '#ffffff'; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw; ctx.stroke(); box(ctx, -s * 0.14, -s * 0.14, s * 0.28, s * 0.28, '#3a3f4b', 1, 0); }
  else if (k === 'wing') { box(ctx, -s * 0.48, -s * 0.1, s * 0.34, s * 0.3, WINGC, 2, lw); box(ctx, -s * 0.16, -s * 0.3, s * 0.34, s * 0.3, '#c9f0ff', 2, lw); box(ctx, s * 0.16, -s * 0.48, s * 0.3, s * 0.28, '#ffffff', 2, lw); }
  else if (k === 'star') { ctx.fillStyle = '#ffd23f'; star5(ctx, 0, 0, s * 0.5); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw; ctx.stroke(); }
  else if (k === 'ruler') { ctx.rotate(-0.45); box(ctx, -s * 0.5, -s * 0.15, s, s * 0.3, '#ffd23f', 2, lw); ctx.fillStyle = INK; for (let i = 1; i < 6; i++) ctx.fillRect(-s * 0.5 + i * s * 0.16, -s * 0.15, lw * 0.8, s * (i % 2 ? 0.12 : 0.18)); }
  else if (k === 'skip') { for (const d of [-0.16, 0.14]) { ctx.beginPath(); ctx.moveTo(d * s - s * 0.12, -s * 0.28); ctx.lineTo(d * s + s * 0.18, 0); ctx.lineTo(d * s - s * 0.12, s * 0.28); ctx.closePath(); ctx.fillStyle = '#ffffff'; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw; ctx.stroke(); } }
  else if (k === 'lock') { ctx.strokeStyle = INK; ctx.lineWidth = lw * 1.8; ctx.beginPath(); ctx.arc(0, -s * 0.12, s * 0.2, PI, 0); ctx.stroke(); box(ctx, -s * 0.3, -s * 0.12, s * 0.6, s * 0.46, '#ffd23f', 2, lw); }
  else if (k === 'heart') heart(ctx, 0, 0, s * 0.4);
  ctx.restore();
}
R.btn = (ctx, o, t) => {
  const w = (o.w || 0.3) * W, h = (o.h || 0.12) * H, pal = PAL[o.c] || PAL.lime; let sc = o.sc == null ? 1 : o.sc;
  if (o.pulse) sc *= 1 + 0.05 * Math.sin(t * 8);
  if (w < 1 || h < 1) return;
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x * W, o.y * H); ctx.rotate((o.rot || 0) * PI / 180); ctx.scale(Math.max(0.01, sc), Math.max(0.01, sc));
  const lip = h * 0.16, r = h * 0.3, lw = Math.max(1.2, h * 0.07);
  rr(ctx, -w / 2, -h / 2 + lip, w, h, r); ctx.fillStyle = pal[2]; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke();
  const g = ctx.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, pal[0]); g.addColorStop(1, pal[1]);
  rr(ctx, -w / 2, -h / 2, w, h, r); ctx.fillStyle = g; ctx.fill(); ctx.stroke();
  rr(ctx, -w / 2 + h * 0.14, -h / 2 + h * 0.1, w - h * 0.28, h * 0.32, r * 0.7); ctx.fillStyle = 'rgba(255,255,255,.4)'; ctx.fill();
  const fs = (o.fs || 0.46) * h; let tx = 0;
  if (o.icon) { icon(ctx, o.icon, -w / 2 + h * 0.55, o.sub ? -h * 0.02 : 0, h * 0.62, t); tx = h * 0.3; }
  tsrText(ctx, o.v || '', tx, o.sub ? -h * 0.14 : 0, fs, '#ffffff', '#f0f0f0');
  if (o.sub) tsrText(ctx, o.sub, tx, h * 0.24, fs * 0.58, '#ffffff', '#ffffff');
};
R.tsr = (ctx, o, t) => {
  let v = o.v || '';
  if (o.cf != null) v = (o.pre || '') + fmt(Math.exp(Math.log(o.cf) + (Math.log(o.ct) - Math.log(o.cf)) * Math.pow(o.u, 1.6))) + (o.suf || '');
  let sc = o.sc == null ? 1 : o.sc; if (o.pulse) sc *= 1 + 0.05 * Math.sin(t * 9);
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x * W, o.y * H); ctx.rotate((o.rot || 0) * PI / 180); ctx.scale(Math.max(0.01, sc), Math.max(0.01, sc));
  const pal = PAL[o.c] || PAL.white; tsrText(ctx, v, 0, 0, (o.s || 0.1) * H, pal[0], pal[1], o.glow || null, o.align);
};
R.chip = (ctx, o, t) => {
  const fs = (o.s || 0.05) * H, pal = PAL[o.c] || PAL.gold, sc = o.sc == null ? 1 : o.sc;
  ctx.font = '900 ' + fs + 'px ' + FONT; const tw = Number(ctx.measureText(o.v || '').width) || fs * 3, w = tw + fs * 1.3, h = fs * 1.6;
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x * W, o.y * H); ctx.rotate((o.rot || 0) * PI / 180); ctx.scale(Math.max(0.01, sc), Math.max(0.01, sc));
  rr(ctx, -w / 2, -h / 2 + h * 0.14, w, h, h * 0.35); ctx.fillStyle = pal[2]; ctx.fill(); ctx.lineWidth = Math.max(1, fs * 0.16); ctx.strokeStyle = INK; ctx.stroke();
  const g = ctx.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, pal[0]); g.addColorStop(1, pal[1]);
  rr(ctx, -w / 2, -h / 2, w, h, h * 0.35); ctx.fillStyle = g; ctx.fill(); ctx.stroke();
  tsrText(ctx, o.v || '', 0, 0, fs, '#ffffff', '#f4f4f4');
};
R.fact = (ctx, o, t) => {
  let v = o.v || '';
  if (o.cf != null) v = (o.pre || '') + fmt(o.cf + (o.ct - o.cf) * EASE.out(o.u)) + (o.suf || '');
  const fs = (o.s || 0.08) * H, sc = o.sc == null ? 1 : o.sc, pal = PAL[o.c] || PAL.white;
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x * W, o.y * H); ctx.rotate((o.rot || 0) * PI / 180); ctx.scale(Math.max(0.01, sc), Math.max(0.01, sc));
  if (o.icon) icon(ctx, o.icon, 0, 0, fs * 1.3, t);
  tsrText(ctx, v, o.icon ? fs * 0.9 : 0, fs * 0.04, fs, pal[0], pal[1], o.glow || null, 'left');
};

// ---- guides: sound cues, the top-view camera map, the skip-rules timeline ----
R.sfx = (ctx, o) => {
  const pop = 1 + 0.3 * clamp(1 - (o.k - (o.a || 0)) * 6);
  // top edge, left of the camera map: inside the letterbox bar, clear of the facts beside the pets
  ctx.font = '800 7px ' + FONT; const txt = o.v || '', tw = Number(ctx.measureText(txt).width) || 40, w = tw + 18, x = W - 74 - w, y = 3 + (o.row || 0) * 13;
  ctx.translate(x + w / 2, y + 6); ctx.scale(pop, pop); ctx.translate(-(x + w / 2), -(y + 6));
  rr(ctx, x, y, w, 12, 3); ctx.fillStyle = 'rgba(10,12,18,.86)'; ctx.fill(); ctx.strokeStyle = 'rgba(94,230,255,.8)'; ctx.lineWidth = 0.8; ctx.stroke();
  ctx.fillStyle = '#5ee6ff'; ctx.fillRect(x + 4, y + 4.5, 2.2, 3.5); ctx.beginPath(); ctx.moveTo(x + 6, y + 4.5); ctx.lineTo(x + 9, y + 2.5); ctx.lineTo(x + 9, y + 10); ctx.lineTo(x + 6, y + 8); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#ffffff'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(txt, x + 12, y + 6.5);
};
R.plan = (ctx, o, t) => {
  const bw = 66, bh = 52, pos = o.pos || 'tr', bx = pos[1] === 'r' ? W - bw - 4 : 4, by = pos[0] === 't' ? (pos[1] === 'l' ? 22 : 4) : H - bh - 34;
  rr(ctx, bx, by, bw, bh, 4); ctx.fillStyle = 'rgba(10,12,18,.82)'; ctx.fill(); ctx.strokeStyle = 'rgba(157,255,60,.6)'; ctx.lineWidth = 0.8; ctx.stroke();
  ctx.save(); rr(ctx, bx, by, bw, bh - 9, 4); ctx.clip();
  const pt = (px, py) => [bx + 4 + px * (bw - 8), by + 3 + py * (bh - 15)];
  const mm = o.mm || 35, vf = 2 * Math.atan(12 / mm), hf = 2 * Math.atan(Math.tan(vf / 2) * 16 / 9);
  const [cx, cy] = pt(o.cx, o.cy), [ax, ay] = pt(o.ax, o.ay), a = Math.atan2(ay - cy, ax - cx), Lc = 90;
  ctx.fillStyle = 'rgba(255,255,255,.14)'; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(a - hf / 2) * Lc, cy + Math.sin(a - hf / 2) * Lc); ctx.lineTo(cx + Math.cos(a + hf / 2) * Lc, cy + Math.sin(a + hf / 2) * Lc); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.lineWidth = 0.6; ctx.stroke();
  ctx.font = '800 5.2px ' + FONT; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  (o.act || []).forEach(([lab, px, py, col]) => { const [x, y] = pt(px, py); ctx.fillStyle = col || '#ffffff'; ell(ctx, x, y, 3, 3); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 0.7; ctx.stroke(); ctx.fillStyle = '#ffffff'; ctx.fillText(lab, x, y - 6); });
  ctx.translate(cx, cy); ctx.rotate(a); rr(ctx, -6, -3.5, 7, 7, 1.5); ctx.fillStyle = '#e8edf7'; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 0.7; ctx.stroke();
  ctx.beginPath(); ctx.moveTo(1, -2); ctx.lineTo(5, -4); ctx.lineTo(5, 4); ctx.lineTo(1, 2); ctx.closePath(); ctx.fillStyle = '#9aa6c0'; ctx.fill(); ctx.stroke();
  ctx.restore();
  ctx.font = '800 5.4px ' + FONT; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#9dff3c';
  ctx.fillText((o.view === 'side' ? 'SIDE' : 'TOP') + ' \u00b7 ' + Math.round(mm) + ' mm \u00b7 Fov ' + Math.round(vf * 180 / PI), bx + bw / 2, by + bh - 4.5);
};
const TLS = [['GUST', 2.2], ['TUMBLE', 2.5], ['CRASH', 1.5], ['DAZED', 2.5], ['PICK', 4], ['UNCORK', 2.5], ['WHISK', 2.5], ['GREET', 3], ['HOME', 2]];
R.tl = (ctx, o, t) => {
  const x0 = 0.03 * W, lab = 34, x1 = 0.97 * W, tot = TLS.reduce((s, v) => s + v[1], 0), y0 = (o.y == null ? 0.03 : o.y) * H, pos = [];
  rr(ctx, x0 - 3, y0 - 3, x1 - x0 + 6, 38, 4); ctx.fillStyle = 'rgba(10,12,18,.84)'; ctx.fill(); ctx.strokeStyle = 'rgba(157,255,60,.5)'; ctx.lineWidth = 0.8; ctx.stroke();
  [[['FIRST 3', 'LANDINGS'], 0], [['LANDING', '4 ON'], 1]].forEach(([name, ri]) => {
    const y = y0 + ri * 13, h = 10; let x = x0 + lab; pos[ri] = [];
    ctx.font = '800 4.6px ' + FONT; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = ri ? '#9dff3c' : '#ffffff';
    ctx.fillText(name[0], x0, y + h / 2 - 2.5); ctx.fillText(name[1], x0, y + h / 2 + 2.7);
    TLS.forEach(([nm, len], i) => {
      const w = (x1 - x0 - lab) * len / tot, on = o.hi && o.hi[0] === ri && o.hi[1] === i, skip = ri === 1 && i !== 4, lock = ri === 1 && i === 4;
      rr(ctx, x + 0.6, y, w - 1.2, h, 2.5); ctx.fillStyle = on ? '#9dff3c' : lock ? '#ffd23f' : ri ? '#cfd8e8' : '#ffffff'; ctx.fill();
      if (skip) { ctx.save(); rr(ctx, x + 0.6, y, w - 1.2, h, 2.5); ctx.clip(); ctx.strokeStyle = 'rgba(20,22,28,.16)'; ctx.lineWidth = 2; for (let sx = x - h; sx < x + w; sx += 5) { ctx.beginPath(); ctx.moveTo(sx, y + h); ctx.lineTo(sx + h, y); ctx.stroke(); } ctx.restore(); }
      rr(ctx, x + 0.6, y, w - 1.2, h, 2.5); ctx.strokeStyle = INK; ctx.lineWidth = 0.8; ctx.stroke();
      const label = (i + 1) + ' ' + nm; let fs = 4.6; ctx.font = '900 ' + fs + 'px ' + FONT;
      const tw = ctx.measureText(label).width; if (tw > w - 3) { fs *= (w - 3) / tw; ctx.font = '900 ' + fs.toFixed(2) + 'px ' + FONT; }
      ctx.textAlign = 'center'; ctx.fillStyle = INK; ctx.fillText(label, x + w / 2, y + h / 2 + 0.3);
      if (lock) icon(ctx, 'lock', x + w - 4, y - 1, 7, t);
      if (o.gold && ri === 1 && i === 5) icon(ctx, 'lock', x + w - 4, y - 1, 7, t);
      pos[ri].push([x, w, y]); x += w;
    });
  });
  if (o.jump) {
    const [ri, from, to, end] = o.jump, A = pos[ri][from], B = pos[ri][to], xa = A[0] + A[1] * 0.5, xb = end ? B[0] + B[1] - 3 : B[0] + 3, y = A[2] + 11;
    ctx.strokeStyle = '#ff5fa2'; ctx.lineWidth = 1.4; ctx.setLineDash([3, 2]); ctx.lineDashOffset = -t * 20;
    ctx.beginPath(); ctx.moveTo(xa, y); ctx.quadraticCurveTo((xa + xb) / 2, y + 9, xb, y); ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle = '#ff5fa2'; ctx.beginPath(); ctx.moveTo(xb, y - 1); ctx.lineTo(xb - 2.6, y + 3.4); ctx.lineTo(xb + 2.6, y + 3.4); ctx.closePath(); ctx.fill();
    ctx.font = '900 4.6px ' + FONT; ctx.textAlign = 'right'; ctx.fillText('SKIP TAP', Math.min(xa, xb) - 3, y + 4);
  }
};
"""


def build_page():
    page = swap(v1.PAGE, "<h3>PLANNED VERSION</h3>", "<h3>NEW VERSION (PLAN 2026-12-19)</h3>")
    page = swap(page, "<th>#</th><th>TIME</th><th>BEAT</th><th>CAMERA</th><th>CHARACTER</th><th>UI ON THIS BEAT</th><th>VFX</th><th>SFX</th>",
                "<th>#</th><th>TIME</th><th>SHOT</th><th>CAMERA \u00b7 LENS</th><th>PLAYER (POSES)</th><th>AEOLUS \u00b7 JARS \u00b7 PETS</th>"
                "<th>UI ON THIS BEAT</th><th>VFX</th><th>SOUND</th>")
    js = swap(v1.JS, "function inWin(el, k)", JS_V2 + "\nfunction inWin(el, k)")
    js = swap(js, "b.draw[0].t !== 'bg')", "b.draw[0].t !== 'bg' && b.draw[0].t !== 'zbg')")
    js = swap(js, "if (!inWin(el, k) || !R[el.t]) continue;", "if (!inWin(el, k) || !R[el.t] || (P.guides === false && GUIDE[el.t])) continue;")
    js = swap(js, "[String(i + 1), '', b.n, b.shot, b.act, b.ui, b.vfx, b.sfx]",
              "[String(i + 1), '', b.n, b.shot + ' \\u00b7 ' + b.lens, b.act, b.others, b.ui, b.vfx, b.sfx]")
    js = swap(js, "['CAMERA', b.shot], ['CHARACTER', b.act], ['UI', b.ui], ['VFX', b.vfx], ['SFX', b.sfx]",
              "['CAMERA', b.shot], ['LENS', b.lens], ['PLAYER', b.act], ['OTHERS', b.others], ['UI', b.ui], ['VFX', b.vfx], ['SOUND', b.sfx]")
    return page, js


# ------------------------------------------------------------------------------------------------------------------
# The spec. x / y are fractions of the 16:9 panel, sizes fractions of its height (see storyboard_cards.py).
# ------------------------------------------------------------------------------------------------------------------
WING = "#9fe3ff"
T = {"common": "#bec4cc", "uncommon": "#5cde5c", "rare": "#409cff", "epic": "#b054ff", "legendary": "#ffc428", "mythic": "#ff408c"}
PLAYER, AEOLUS = "#3f8cff", "#5b6b9a"


def E(t, **kw):
    return {"t": t, **kw}


def bars(h=0.09, **kw):
    return E("bars", h=h, **kw)


def note(v, row=0):
    return E("note", v=v, row=row)


def snd(v, a=0.0, row=0):
    return E("sfx", v=v, a=a, on=[a, 1], row=row)


def topv(cx, cy, ax, ay, mm, act, **kw):
    return E("plan", cx=cx, cy=cy, ax=ax, ay=ay, mm=mm, act=act, **kw)


def hero(x, y, s, pose, **kw):
    kw.setdefault("wings", WING)
    return E("hero", x=x, y=y, s=s, pose=pose, **kw)


def jar(x, y, s, c, **kw):
    return E("jar", x=x, y=y, s=s, c=c, **kw)


def pet(x, y, s, sp, **kw):
    return E("critter", x=x, y=y, s=s, sp=sp, **kw)


def beat(n, d, shot, lens, act, others, ui, vfx, sfx, draw):
    return {"n": n, "d": d, "shot": shot, "lens": lens, "act": act, "others": others, "ui": ui, "vfx": vfx, "sfx": sfx, "draw": draw}


GRIP = dict(wst="tuck")
HX = .41  # the player's spot in the uncork two-shot (side-on, kneeling at the jar)
JX, JS = .54, .5  # the opened jar in the two-shot
HXG = .37  # the pick's grip shot (35 mm): a step further from the jar than the uncork two-shot
SIT = dict(lL=[80, -12], lR=[80, -12])
KNEEL = dict(lL=[8, -110], lR=[62, -118])

# the crash site seen from above: pile and player at P, the jars J1..J3 in an arc to the east
SITE_MAP = [["P", .42, .58, PLAYER], ["J1", .62, .3, T["common"]], ["J2", .76, .48, T["rare"]], ["J3", .7, .72, T["legendary"]]]
STORM_MAP = [["P", .5, .42, PLAYER], ["A", .44, .88, AEOLUS]]


def wide_site(gy=0.68, sea=0.48, cols=((.1, .5, 1), (.27, .4, 0), (.73, .46, 1), (.9, .38, 0)), **kw):
    return [E("zbg", sea=sea), E("site", gy=gy, cols=[list(c) for c in cols], **kw)]


# ---- 1. storm gust ----
B1 = dict(
    id="storm-gust", file="v2-01-storm-gust.html", step="2 art (aeolus.py, wind_jar.py), 4 client (FlightClient stall hands over; BodyPose lookBackGust, tumble), 5 sound",
    name="1. Storm gust: Aeolus blows you out of his sky",
    trigger="Stamina hits 0 in flight (the FlightClient stall hands over to the gust)",
    code="Plan step 2: tools/art/aeolus.py, tools/art/wind_jar.py. Step 4: src/client/FlightClient.luau (stall), src/client/Pets/WakeReveal.luau (phases), src/client/Flight/BodyPose.luau (lookBackGust, tumble). Step 5: StormGust, JarRattle",
    verdict="Answers the owner (random story): a villain with a reason. Aeolus knocks you out of his sky, and his own jars of bottled pets spill after you, so the pets at the crash are no accident.",
    now="Today a 0.45 s stall, then a 3.3 s dive through the section's sky and about 0.6 s of black (v1-13). Nothing explains why pets are waiting below.",
    plan="Stamina hits 0; Aeolus' puffed-cheek face looms out of a storm cloud and blows; the player looks back, eyes wide, and the gust slams them; three clay wind jars tumble out of his cloud after them. Plan length 1.5 s; this board runs 2.2 s (see shot lengths), because the three story facts (he is angry, he blows you down, his jars fall too) each need about 0.4 s to read.",
    beats=[
        beat("Stamina runs out", 0.3, "Game flight camera behind and above the player: the last gameplay frame", "Fov 70 (the game camera, before the first cut)",
             "POSE sputter: two weak flaps; the head droops, then jerks up at a crack of thunder behind",
             "A storm cloud boils up behind, off screen; the sky darkens",
             "Stamina bar: the last sliver drains and flashes red (today's HUD); then the HUD fades as the letterbox bars slide in (0.35 s)",
             "Wing sputter puffs; sky darkens 15 to 35 %", "StaminaSputter (existing) · WindLoop ducks · NEW StormGust (low rumble layer)",
             [E("zbg", isl=False, clouds=3, cs=40, dark=.15, to={"dark": .35}),
              E("streaks", dir="in", n=16, al=.35, sp=2.2),
              hero(.5, .5, .62, "sputter", back=True, wst="open", flap=True, kf={"tilt": [[0, 0], [.55, 12], [.8, -8], [1, -4]]}),
              E("bar", x=.5, y=.84, w=.34, h=.045, f=.12, to={"f": 0}, b=.6, c="#ff5a5a", v="STAMINA"),
              E("flash", c="#ff3b3b", al=.25, a=.55, b=.85, on=[.55, .85]),
              E("bars", h=0, to={"h": .09}, a=.45, b=1),
              topv(.5, .8, .5, .2, 17, [["P", .5, .45, PLAYER], ["A", .5, .98, AEOLUS]]),
              snd("StaminaSputter", 0), snd("NEW StormGust (rumble)", .5, 1)]),
        beat("He looms", 0.7, "Reverse: camera ahead of and just below the player, looking back past their shoulder at the cloud behind; slow push in", "35 mm · Fov 38",
             "POSE lookBackGust: twists to look back over the shoulder; eyes go wide; one arm comes up",
             "AEOLUS rises out of his storm cloud to the chest (rise 0 to 1): grumpy V brows, cloud beard, gold laurel, wind bag under one arm; three clay jars sit on his cloud",
             "none", "Lightning flickers inside the cloud; the sky darkens further", "NEW StormGust (thunder roll) · optional Aeolus grumble 'Hrrmm'",
             [E("zbg", isl=False, clouds=2, cs=30, dark=.42),
              E("aeolus", x=.27, y=.88, s=.25, rise=0, to={"rise": 1}, b=.65, e="out", mood="glare", cheeks=.1, jars=3),
              E("flash", c="#dfeaff", al=.35, a=.5, b=.62, on=[.5, .62]),
              hero(.7, .52, .64, "lookBackGust", face="wide", look=-1, wst="open", open=.7),
              E("frame", x=.5, y=.5, w=.98, h=.96, to={"w": .9, "h": .88}, v="slow push in"),
              bars(), topv(.56, .14, .44, .86, 35, STORM_MAP),
              snd("NEW StormGust (thunder roll)", 0), snd("Aeolus grumble (optional)", .45, 1)]),
        beat("Cheeks puff", 0.4, "Over the player's shoulder from behind, low, up at his face; push in", "50 mm · Fov 27",
             "POSE lookBackGust, seen from behind: the player shrinks back, shoulders up",
             "AEOLUS inhales: cheeks swell huge (cheeks 0.2 to 1), brows knit, eyes narrow",
             "none", "Air streaks are sucked toward his mouth; the cloud bulges", "BreathIn (existing, pitched down 0.6): a huge inhale",
             [E("zbg", isl=False, dark=.5),
              E("streaks", dir="in", x=.6, y=.62, n=14, al=.4, sp=1.5),
              E("aeolus", x=.62, y=1.12, s=.4, rise=1, mood="puff", cheeks=.2, to={"cheeks": 1, "s": .44}, e="out"),
              hero(.2, 1.3, 1.25, "flight", back=True, wst="open", ws=.5, aL=[30, 10], aR=[30, 10]),
              bars(), topv(.52, .3, .44, .86, 50, STORM_MAP), snd("BreathIn (pitched down)", 0)]),
        beat("BLOW", 0.35, "Side-on medium on the player as the gust hits; a whip-pan follows them", "28 mm · Fov 46",
             "POSE gustHit: folds in half, limbs flung forward; face ouch",
             "AEOLUS (off screen left) blows: a cone of wind lines and curls slams in",
             "none", "Hitstop 0.05 s on contact, white flash, camera shake; the first feather blocks rip off", "NEW StormGust (the blast) · CloudHit (existing) on the body",
             [E("zbg", isl=False, clouds=3, cs=120, dark=.45),
              E("gust", x=-.05, y=.42, x2=.98, y2=.5, w=.42, n=14),
              hero(.5, .5, .62, "gustHit", face="ouch", look=-.6, rot=0, bare=0, to={"x": .72, "rot": 38, "bare": .25}, e="out", wst="flail"),
              E("bits", kind="cube", c=WING, dir="right", n=10, sz=.035, al=.9),
              E("flash", al=.7, a=0, b=.3), E("shake", amp=5),
              bars(), topv(.85, .42, .5, .42, 28, STORM_MAP), note("hitstop 0.05 s on contact"),
              snd("NEW StormGust (blast)", 0), snd("CloudHit", .1, 1)]),
        beat("His jars fall", 0.45, "Wide and low under the cloud: Aeolus top left, the jars spilling, the player tumbling away bottom right", "24 mm · Fov 53",
             "POSE tumble: spinning away and down, bottom right",
             "AEOLUS: the kick of his own blow rocks the cloud and his three jars roll off after you; he grabs too late, then shakes his fist (fistShake)",
             "none", "Each falling jar's cracks glow faintly in its own colour: something is inside", "NEW JarRattle (three clinks) · optional Aeolus 'HMPH!'",
             [E("zbg", isl=False, clouds=2, cs=20, dark=.38),
              E("aeolus", x=.25, y=.5, s=.15, rise=1, mood="fist"),
              jar(.33, .47, .14, T["common"], air=True, g=.4, to={"y": .98}, e="in", kf={"rot": [[0, 0], [1, 240]]}),
              jar(.41, .46, .14, T["rare"], air=True, g=.4, to={"y": .92}, a=.12, e="in", kf={"rot": [[0, 20], [1, -200]]}),
              jar(.49, .47, .14, T["legendary"], air=True, g=.4, to={"y": .88}, a=.24, e="in", kf={"rot": [[0, -10], [1, 260]]}),
              hero(.78, .6, .34, "tumble", face="wide", rot=0, bare=.3, to={"y": .76, "rot": 200}, e="lin", wst="flail"),
              E("streaks", dir="up", n=10, al=.25),
              bars(), topv(.86, .62, .4, .5, 24, [["P", .78, .7, PLAYER], ["A", .28, .3, AEOLUS], ["J", .4, .45, T["legendary"]]], view="side"),
              snd("NEW JarRattle (three clinks)", .1), snd("Aeolus 'HMPH!' (optional)", .5, 1)]),
    ],
)

# ---- 2. Icarus tumble ----
FALL_MAP = [["P", .5, .5, PLAYER]]
B2 = dict(
    id="icarus-tumble", file="v2-02-icarus-tumble.html", step="4 client (WakeReveal fall phase, CameraController Drive shots; BodyPose tumble, flail, grabMiss), 2 art (wind_jar.py), 5 sound",
    name="2. Icarus tumble: the wings give out",
    trigger="Straight on from the gust",
    code="Plan step 4: src/client/Pets/WakeReveal.luau (fall), src/client/CameraController.luau (SetCutsceneShot), src/client/Flight/BodyPose.luau (tumble, flail, grabMiss). Step 2: tools/art/wind_jar.py. Step 5: JarRattle",
    verdict="Answers the owner (cheap look, random story): a real tumble the player acts through (wings fail, feathers peel, a missed grab), and the blinking eyes in a jar's crack show there are pets inside before you even land.",
    now="Today the dive fall plays 3.3 s through the section's sky (v1-13): the player reacts to the drop, but there is nothing to grab and no jars.",
    plan="The wings fail and their feather blocks peel off and scatter; the player spins and flails, grabs at a jar and misses; the camera falls with them, then swings ahead to see the crash site rushing up. Plan length 2.5 s; this board keeps it.",
    beats=[
        beat("Wings fail", 0.6, "Falls with the player: just above and in front, looking down at their face with the sky beyond", "28 mm · Fov 46 · handheld shake",
             "POSE fallGasp: looks at the right wing as its feathers peel off; eyes go huge (shock)", "none",
             "none", "Feather blocks (the wing tier's colour) peel off tip first and scatter up past the lens; speed lines rise",
             "FallWind (existing) swells · WingFlap (existing, reversed, pitched up) for each peel",
             [E("zbg", isl=False, clouds=4, rush=1.2),
              E("streaks", dir="up", n=18, al=.45, sp=2),
              hero(.5, .6, .66, "fallGasp", face="shock", look=.9, up=.15, wst="open", open=.85, bare=0, to={"bare": .75}, b=.9),
              E("bits", kind="cube", c=WING, dir="up", n=14, sz=.03),
              bars(), topv(.5, .18, .5, .5, 28, FALL_MAP, view="side"),
              snd("FallWind (swells)", 0), snd("WingFlap reversed, per peel", .25, 1)]),
        beat("Spin and flail", 0.7, "Locked wide in the air: the player tumbles through frame, one and a half turns; the jars tumble alongside", "24 mm · Fov 53",
             "POSE tumble, then flail: windmills arms and legs, mouth open (yell)", "JARS: all three tumble alongside, cracks glowing faintly",
             "none", "Loose feather blocks spiral; clouds rush up past", "FallWind (existing) · NEW JarRattle (tumbling clinks)",
             [E("zbg", isl=False, clouds=4, rush=2),
              E("streaks", dir="up", n=14, al=.35, sp=2.4),
              jar(.18, .42, .12, T["common"], air=True, g=.4, to={"y": .8}, e="lin", kf={"rot": [[0, 0], [1, 300]]}),
              jar(.8, .22, .12, T["rare"], air=True, g=.4, to={"y": .58}, e="lin", kf={"rot": [[0, 40], [1, -280]]}),
              jar(.9, .58, .12, T["legendary"], air=True, g=.4, to={"y": .9}, e="lin", kf={"rot": [[0, -20], [1, 330]]}),
              hero(.3, .3, .5, "flail", face="yell", rot=0, to={"x": .6, "y": .64, "rot": 520}, e="lin", wst="flail", bare=.75),
              E("bits", kind="cube", c=WING, dir="up", n=8, sz=.025, al=.8),
              bars(), topv(.92, .5, .5, .5, 24, FALL_MAP, view="side"),
              snd("FallWind", 0), snd("NEW JarRattle (tumbling)", .3, 1)]),
        beat("Grab... miss!", 0.6, "Close, side-on, tracking with the fall: the reaching hand and a jar", "50 mm · Fov 27",
             "POSE grabMiss: stretches for the jar, fingertips brush the cork... misses; then sees two eyes blink in the crack (grit, then wide)",
             "JAR: tumbles past the fingertips; two little eyes blink in its glowing crack",
             "none", "The crack's light catches the fingertips", "NEW JarRattle (close) with a muffled squeak inside · a whoosh",
             [E("zbg", isl=False, clouds=3, rush=2.6),
              E("streaks", dir="up", n=16, al=.35, sp=2.6),
              jar(.62, .5, .34, T["legendary"], air=True, g=.55, crack=.55, to={"x": .9, "y": 1.05}, e="in", kf={"rot": [[0, -15], [1, 25]], "eyes": [[0, 0], [.35, 0], [.45, 1], [1, 1]]}),
              hero(.3, .62, .8, "grabMiss", face="grit", look=1, wst="droop", bare=.8, on=[0, .5]),
              hero(.3, .62, .8, "grabMiss", face="wide", look=1, up=-.3, wst="droop", bare=.8, aR=[100, -6], on=[.5, 1]),
              bars(), topv(.25, .5, .6, .5, 50, [["P", .45, .5, PLAYER], ["J", .62, .45, T["legendary"]]], view="side"),
              snd("whoosh", 0), snd("NEW JarRattle + muffled squeak", .35, 1)]),
        beat("The site rushes up", 0.6, "Swings ahead and below: straight down past the player's back at the crash site rushing up", "20 mm · Fov 62 · fast push",
             "POSE belly: spreads arms and legs, braced for a belly-flop (seen from behind)",
             "THE SITE: a floating island, a ring of broken marble columns, the section's soft cover in the middle (Breeze Valley: a leaf pile); the jars fall alongside",
             "none", "Radial speed lines; the island grows fast (ease in)", "DiveWhoosh (existing), pitch rising",
             [E("zbg", down=True),
              E("sitetop", x=.5, y=.62, r=.16, to={"r": .72}, e="in"),
              E("streaks", dir="in", x=.5, y=.62, n=16, al=.3, sp=1.8),
              jar(.3, .36, .08, T["common"], air=True, g=.45, to={"y": .46, "s": .12}, e="in"),
              jar(.7, .3, .08, T["rare"], air=True, g=.45, to={"y": .4, "s": .12}, e="in"),
              jar(.62, .5, .08, T["legendary"], air=True, g=.45, to={"y": .62, "s": .12}, e="in"),
              hero(.5, .38, .5, "belly", back=True, wst="droop", bare=.8),
              bars(), topv(.5, .06, .5, .9, 20, [["P", .5, .32, PLAYER], ["site", .5, .92, "#6ed246"]], view="side"),
              snd("DiveWhoosh (rising)", 0)]),
    ],
)

# ---- 3. crash ----
CRASH_MAP = [["P", .42, .58, PLAYER], ["J1", .62, .3, T["common"]], ["J2", .76, .48, T["rare"]], ["J3", .7, .72, T["legendary"]]]
JL = [(.66, T["common"]), (.78, T["rare"]), (.9, T["legendary"])]


def landed(i, **kw):
    x, c = JL[i]
    return jar(x, .9 + .01 * i, .2, c, g=.3, **kw)


def drop(i):
    x, c = JL[i]
    y = .9 + .01 * i
    return [landed(i, kf={"y": [[0, -.2], [.55, y], [.68, y - .06], [.82, y], [1, y]]}),
            E("dust", x=x, y=y + .01, r=.12, a=.55, b=1, on=[.55, 1])]


SPRAWL = dict(rot=180, wst="droop", bare=.85)
B3 = dict(
    id="crash", file="v2-03-crash.html", step="2 art (crash_site.py with the per-zone dressing table), 4 client (WakeSets hero site at WorldConfig.WakeSpot; BodyPose crashSprawl), 5 sound",
    name="3. Crash: belly-flop into the soft cover",
    trigger="Straight on from the tumble",
    code="Plan step 2: tools/art/crash_site.py (dressing per ZonesConfig section). Step 4: src/client/Pets/WakeSets.luau (hero site at WorldConfig.WakeSpot), src/client/Flight/BodyPose.luau (crashSprawl). Step 5: LandingBoom, BodyThud, JarRattle",
    verdict="Answers the owner (cheap look): no blackout. A belly-flop, a hitstop and a burst of the section's own cover, then the three jars land one by one in plain sight while the player's buried legs react.",
    now="Today the dive ends in about 0.6 s of black and the player wakes up somewhere else (v1-13, v1-14).",
    plan="A belly-flop into the site's soft cover (leaves, clouds or sand by section). A big burst of feathers and dust and a short hitstop. The three jars thud down around them one after another. No blackout: the crash itself is the transition. Plan length 1.5 s; this board keeps it. Switch Section in the controls to see the other dressings.",
    beats=[
        beat("Belly-flop", 0.35, "Wide, low at knee height near the island's edge; the pile centre frame, columns behind", "24 mm · Fov 53",
             "POSE belly, then crashSprawl: belly-flops face first into the pile", "none",
             "none", "A motion streak on the fall", "DiveWhoosh tail into LandingBoom (existing)",
             [*wide_site(), hero(.44, -.15, .5, "belly", rot=80, to={"y": .74}, e="in", wst="droop", bare=.8),
              E("pile", x=.44, y=.9, w=.46, h=.2), E("streaks", dir="down", n=8, al=.3),
              bars(), topv(.2, .9, .42, .55, 24, CRASH_MAP), snd("DiveWhoosh tail", 0), snd("LandingBoom", .85, 1)]),
        beat("Impact", 0.25, "Same wide; the frame shakes", "24 mm · Fov 53",
             "POSE crashSprawl: buried head first, legs sticking up", "none",
             "none", "Hitstop 0.08 s, white flash, a burst of the cover and feather blocks, a dust ring; camera shake",
             "LandingBoom + BodyThud (existing) · CloudShatter (existing) as the soft poof",
             [*wide_site(), hero(.44, .8, .5, "crashSprawl", **SPRAWL), E("pile", x=.44, y=.9, w=.46, h=.2, dent=1),
              E("cover", x=.44, y=.78, r=.5, n=30), E("bits", kind="cube", c=WING, dir="out", x=.44, y=.72, r=.4, n=10, sz=.03),
              E("ring", x=.44, y=.9, r=.1, to={"r": .55}, flat=True, fade=True, c="#ffffff"), E("flash", al=.7, a=0, b=.4), E("shake", amp=5),
              bars(), topv(.2, .9, .42, .55, 24, CRASH_MAP), note("hitstop 0.08 s"), snd("LandingBoom + BodyThud", 0), snd("CloudShatter (soft poof)", .05, 1)]),
        beat("Jar 1 lands", 0.3, "Same wide, locked off", "24 mm · Fov 53",
             "The buried legs flinch at the thud", "JAR 1 thuds down, bounces once and settles (faint grey glow)",
             "none", "A dust puff", "BodyThud (existing, pitched down) · NEW JarRattle clink",
             [*wide_site(), hero(.44, .8, .5, "crashSprawl", **{**SPRAWL, "kf": {"rot": [[0, 180], [.55, 180], [.62, 168], [.8, 188], [1, 180]]}}),
              E("pile", x=.44, y=.9, w=.46, h=.2, dent=1), *drop(0),
              bars(), topv(.2, .9, .42, .55, 24, CRASH_MAP), snd("BodyThud + NEW JarRattle", .55)]),
        beat("Jar 2 lands", 0.3, "Same wide", "24 mm · Fov 53",
             "A hand pops out of the leaves and flops", "JAR 2 thuds down (faint blue glow)",
             "none", "A dust puff", "BodyThud (existing) · NEW JarRattle clink",
             [*wide_site(), hero(.44, .8, .5, "crashSprawl", **SPRAWL),
              E("hand", x=.36, y=.92, s=.075, kf={"y": [[0, 1.0], [.5, 1.0], [.7, .9], [1, .92]]}),
              E("pile", x=.44, y=.9, w=.46, h=.2, dent=1), landed(0), *drop(1),
              bars(), topv(.2, .9, .42, .55, 24, CRASH_MAP), snd("BodyThud + NEW JarRattle", .55)]),
        beat("Jar 3 lands", 0.3, "Same wide", "24 mm · Fov 53",
             "The head pops out of the pile with a leaf on it, dazed", "JAR 3 thuds down last, right beside the player (faint gold glow)",
             "none", "A dust puff", "BodyThud (existing) · NEW JarRattle clink",
             [*wide_site(), hero(.44, .8, .5, "crashSprawl", **SPRAWL, on=[0, .5]),
              hero(.44, 1.05, .5, "sitUp", face="dazed", leaf=True, wst="droop", bare=.85, kf={"y": [[.5, 1.08], [.75, .94], [1, .95]]}, on=[.5, 1]),
              E("pile", x=.44, y=.9, w=.46, h=.2, dent=1), landed(0), landed(1), *drop(2),
              bars(), topv(.2, .9, .42, .55, 24, CRASH_MAP), snd("BodyThud + NEW JarRattle", .55)]),
    ],
)

# ---- 4. dazed and discovering ----
def dazed_site(**kw):
    return [E("zbg", sea=.5), E("site", gy=.6, cols=[[.08, .62, 1], [.88, .55, 0], [.66, .4, 1]], **kw)]


PICK_JARS = [(.46, .88, .4, T["common"]), (.67, .84, .37, T["rare"]), (.88, .89, .4, T["legendary"])]


def pick_site():
    return [E("zbg", sea=.46), E("site", gy=.56, cols=[[.05, .52, 1], [.33, .36, 0], [.97, .46, 1]]), E("pile", x=.06, y=.98, w=.3, h=.12)]


B4 = dict(
    id="dazed-discover", file="v2-04-dazed-discover.html", step="4 client (WakeReveal; BodyPose dazedShake, leanListen), 5 sound (JarRattle, WindHiss)",
    name="4. Dazed, then discovering the jars",
    trigger="Straight on from the crash",
    code="Plan step 4: src/client/Pets/WakeReveal.luau (wake phase rebuilt), src/client/Flight/BodyPose.luau (dazedShake, leanListen). Step 5: JarRattle, WindHiss",
    verdict="Answers the owner (random story): the player hears the jars and the camera follows their gaze to them, so you discover the trapped pets with your character instead of waking up next to them.",
    now="Today a 4.8 s wake-up: eyelids open on a clearing where three bubbles are already waiting (v1-14, v1-15).",
    plan="The player sits up and shakes their head, a single feather drifting down. They hear rattling and turn. The camera follows their gaze to the three jars: rattling, hissing wind, cracks glowing faintly. Plan length 2.5 s; this board keeps it. The last shot lands on the pick framing, so beat 5 starts without a cut.",
    beats=[
        beat("Sit up, shake it off", 0.8, "Eye level in front of the pile, medium shot", "35 mm · Fov 38",
             "POSE sitUp, then dazedShake: sits up out of the leaves and shakes the head (spiral eyes, a leaf on top); then watches one last feather drift past the nose",
             "none", "none", "Three little stars circle the head; one feather block drifts down", "WakeChime (existing, soft) · a soft 'fwip' as the feather passes",
             [*dazed_site(),
              hero(.42, .98, .78, "dazedShake", face="dazed", leaf=True, wst="droop", bare=.7, on=[0, .55]),
              hero(.42, .98, .78, "sitUp", face="squint", leaf=True, wst="droop", bare=.7, kf={"up": [[.55, .5], [1, -.6]]}, on=[.55, 1]),
              E("pile", x=.42, y=1.04, w=.8, h=.26),
              E("bits", kind="star", dir="swirl", x=.42, y=.28, r=.12, n=5, sz=.03, on=[0, .55]),
              E("feather", x=.58, y=.05, to={"y": .62}, e="lin", c=WING),
              bars(), topv(.42, .9, .42, .58, 35, SITE_MAP), snd("WakeChime (soft)", 0), snd("feather 'fwip'", .6, 1)]),
        beat("What was that?", 0.5, "Same framing; holds", "35 mm · Fov 38",
             "POSE leanListen: the head snaps right toward the sound, a hand cups the ear, eyes wide",
             "Off screen right, the jars rattle", "none", "Sound rings from the right edge (storyboard mark only)",
             "NEW JarRattle off screen right (panned) · NEW WindHiss",
             [*dazed_site(), hero(.42, .98, .78, "leanListen", face="wide", look=1, leaf=True, wst="droop", bare=.7),
              E("pile", x=.42, y=1.04, w=.8, h=.26),
              E("ring", x=1.0, y=.62, r=.05, to={"r": .32}, fade=True, c="#ffffff", lw=1.5),
              E("ring", x=1.0, y=.62, r=.05, to={"r": .32}, fade=True, a=.4, b=1, c="#ffffff", lw=1.5),
              bars(), topv(.42, .9, .42, .58, 35, SITE_MAP), snd("NEW JarRattle (off right)", 0), snd("NEW WindHiss", .3, 1)]),
        beat("Follow the gaze", 1.2, "Pans right with the player's gaze and swings low beside them, ending on the pick framing: the player left, the three jars right", "35 mm to 28 mm · Fov 38 to 46",
             "POSE leanListen, then kneel: gets onto one knee and peers at the jars",
             "JARS rattle, wind hisses from their corks, cracks glow faintly in three colours (honest rarity)",
             "none (the pick's title comes with the next beat)", "Faint glow from each crack; wind wisps",
             "NEW JarRattle ×3 (staggered) · NEW WindHiss · PetGreet (existing, muffled) from inside one jar",
             [*dazed_site(pan=0, to={"pan": .3}, b=.45),
              hero(.42, .98, .78, "leanListen", face="wide", look=1, leaf=True, wst="droop", bare=.7, to={"x": .2}, b=.45, on=[0, .45]),
              E("pile", x=.42, y=1.04, w=.8, h=.26, to={"x": .12}, b=.45, on=[0, .45]),
              *[jar(x + .5, y, s, c, g=.45, shake=.35, hiss=.4, to={"x": x}, b=.45, on=[0, .45]) for x, y, s, c in PICK_JARS],
              *[E(**el, on=[.45, 1]) for el in pick_site()],
              hero(.2, .97, .72, "pKneel", face="wide", wst="tuck", on=[.45, 1]),
              *[jar(x, y, s, c, g=.45, shake=.35, hiss=.5, on=[.45, 1]) for x, y, s, c in PICK_JARS],
              bars(), topv(.42, .9, .42, .58, 35, SITE_MAP, to={"cx": .5, "cy": .86, "ax": .64, "ay": .46, "mm": 28}),
              snd("NEW JarRattle ×3", 0), snd("PetGreet (muffled, in a jar)", .6, 1)]),
    ],
)

# ---- 5. pick ----
PICK_CAM = dict(cx=.5, cy=.86, ax=.64, ay=.46, mm=28)


def pick_jars(over=None):
    over, out = over or {}, []
    for i, (x, y, s, c) in enumerate(PICK_JARS, 1):
        kw = {"g": .45, "shake": .25, "hiss": .25}
        kw.update(over.get(i, {}))
        kw.update(over.get("all", {}))
        out.append(jar(x, y, s, c, **kw))
    return out


def pick_title(**kw):
    return E("tsr", **{"v": "PICK ONE JAR!", "x": .5, "y": .13, "s": .1, "c": "gold", "glow": "#fff3a0", "rot": -3, **kw})


TWO_SITE = [E("zbg", sea=.42), E("site", gy=.52, cols=[[.08, .5, 1], [.93, .44, 0]])]
TWO_MAP = [["P", .5, .58, PLAYER], ["J", .66, .5, T["legendary"]]]
B5 = dict(
    id="pick", file="v2-05-pick.html", step="3 server (OfferLanding sends each slot's tier; saved Landings count), 4 client (WindJars.luau glow and pressure; RescueUI UNCORK; BodyPose peer, gripCork), 5 sound",
    name="5. Pick: read the glow, uncork one jar",
    trigger="The jars have landed; the player's pace (30 s fuse); never skippable",
    code="Plan step 3: src/server/Systems/PetGachaServer.luau (OfferLanding sends each slot's rarity tier, no TeaserOneIn; ChooseRescue and the 30 s fuse unchanged). Step 4: src/client/Pets/WindJars.luau (replaces RescueCages), src/client/UI/RescueUI.luau (UNCORK), src/client/Flight/BodyPose.luau (peer, gripCork)",
    verdict="Answers the owner (badly made picking): one clear shot of all three jars, an honest glow to read, the player's body leaning to whatever you hover, pressure in the jars instead of a bar, then a two-step pick: tap the jar, press UNCORK.",
    now="Today: pick 1 of 3 bubble traps in an over-the-shoulder shot with brown-block silhouettes, a rope fuse bar over 30 s, tap then SAVE (v1-15, v1-42). SAVE ALL 3 sits on the rescue capsule.",
    plan="A three-quarter shot from beside the player with all 3 jars fully in view and no wing in the way. Each jar's cracks leak its rarity's colour, faint at rest; hovering (or moving close on touch) makes the player lean in, the camera push in and the glow brighten. The timer is pressure: the jars rattle harder, wind hisses out, the cracks spread. Tap to pick, then a big UNCORK button; the player grabs the cork with both hands. Shot lengths are an example pace. Call on this board: no paid button during the pick; the same R$19 Save All product is offered once, by the hand, in beat 7.",
    beats=[
        beat("The pick shot", 1.0, "Low beside the player at knee height, a quarter turn in front of them: the player in 3/4 profile on the left third, the three jars in an arc across the rest", "28 mm · Fov 46 (locked; small pushes on hover)",
             "POSE kneel: on one knee beside the jars, eyes moving across them; wings folded flat, so no wing crosses a jar",
             "JARS rattle gently; faint honest glow: grey (Common), blue (Rare), gold (Legendary)",
             "Letterbox bars slide out (now interactive). Title PICK ONE JAR! slams in at the top: gold gradient text, thick dark outline, soft glow, tilted -3°, back ease from 220 %",
             "Faint glow leaks from each crack", "BannerSlam (existing) · NEW JarRattle loop (soft)",
             [*pick_site(), hero(.2, .97, .72, "pKneel", wst="tuck", kf={"up": [[0, 0], [.5, .3], [1, 0]]}), *pick_jars(),
              E("bars", h=.09, to={"h": 0}, b=.4), pick_title(sc=2.2, al=0, to={"sc": 1, "al": 1}, a=.3, b=.65, e="back"),
              topv(**PICK_CAM, act=SITE_MAP), snd("NEW JarRattle loop · BannerSlam", .3)]),
        beat("Hover: left jar", 0.9, "Same framing; pushes in about 10 % toward the hovered jar", "28 mm · Fov 46",
             "POSE peer: leans toward the hovered jar, ear turned to it, squints at the crack",
             "JAR 1 (left) brightens: soft grey-white light (Common), and rattles harder under the hover",
             "Hover ring under the jar (white, pulsing). First landing only: a pill under the title, 'The glow shows what's inside!'",
             "The hovered crack glows brighter", "UIClick (existing, soft) · NEW JarRattle (closer)",
             [*pick_site(), hero(.21, .97, .72, "pKneel", face="squint", lean=20, wst="tuck"),
              *pick_jars({1: {"g": .45, "to": {"g": .85}, "b": .4, "hl": 1, "shake": .5}}),
              pick_title(), E("pill", v="The glow shows what's inside!", x=.5, y=.25, s=.04, c="#ffd23f", al=0, to={"al": 1}, a=.3, b=.6),
              E("cursor", x=.46, y=.62, touch=True, clicks=0),
              E("frame", x=.52, y=.55, w=.98, h=.96, to={"w": .88, "h": .86}, v="push in"),
              topv(**PICK_CAM, act=SITE_MAP), note("first landing only: the hint pill"), snd("UIClick (soft)", 0)]),
        beat("Hover: middle jar", 0.9, "Same framing; the push drifts to the middle jar", "28 mm · Fov 46",
             "Shuffles toward the middle jar and peers in (squint)", "JAR 2 (middle) brightens blue (Rare); jar 1 dims back",
             "Hover ring moves under jar 2", "The hovered crack glows brighter", "UIClick (existing, soft) · NEW JarRattle",
             [*pick_site(), hero(.23, .97, .72, "pKneel", face="squint", lean=24, wst="tuck"),
              *pick_jars({2: {"g": .45, "to": {"g": .85}, "b": .4, "hl": 1, "shake": .5}}),
              pick_title(), E("cursor", x=.67, y=.6, touch=True), topv(**PICK_CAM, act=SITE_MAP), snd("UIClick (soft)", 0)]),
        beat("Hover: right jar", 1.0, "Same framing; pushes toward the right jar", "28 mm · Fov 46",
             "Eyes go wide in the gold light (awe); half rises off the knee",
             "JAR 3 (right) blazes gold (Legendary): light rays leak from its cracks",
             "Hover ring under jar 3", "Gold rays from the cracks; warm gold light on the player's face",
             "NEW JarRattle · Charge (existing, quiet shimmer)",
             [*pick_site(), hero(.23, .97, .72, "pKneel", face="awe", up=.2, lean=8, wst="tuck", lit=T["legendary"], lita=0, to={"lita": 1}, b=.5),
              *pick_jars({3: {"g": .45, "to": {"g": 1}, "b": .5, "hl": 1, "shake": .6}}),
              pick_title(), E("cursor", x=.88, y=.62, touch=True),
              E("frame", x=.6, y=.55, w=.98, h=.96, to={"w": .86, "h": .84}, v="push in"),
              topv(**PICK_CAM, act=SITE_MAP), snd("Charge (quiet)", .2)]),
        beat("Pressure rises (the timer)", 1.2, "Same framing; a slow creep in", "28 mm · Fov 46",
             "Glances jar to jar; a sweat drop: hurry", "All three jars rattle harder, hiss louder and their cracks spread: the pressure is the 30 s timer",
             "No bar: the pressure in the jars is the timer", "Wind jets from the corks; cracks race",
             "NEW WindHiss rising · NEW JarRattle faster · Heartbeat (existing) from 25 s",
             [*pick_site(), hero(.2, .97, .72, "pKneel", face="wide", sweat=True, wst="tuck", kf={"up": [[0, 0], [.3, .3], [.6, -.2], [1, .2]]}),
              *pick_jars({"all": {"shake": .3, "hiss": .3, "crack": .35, "to": {"shake": 1.2, "hiss": 1, "crack": .85}}}),
              pick_title(), topv(**PICK_CAM, act=SITE_MAP),
              note("15 s: wind hiss · 25 s: the jars hop, cracks race · 30 s: the top pick is chosen for you"), snd("NEW WindHiss rising · Heartbeat from 25 s", 0)]),
        beat("Tap: pick it", 0.8, "Tap, then cut closer: 3/4 front two-shot of the player and the picked jar, knee height", "35 mm · Fov 38",
             "POSE gripCork: scoots to the gold jar and grabs the cork with both hands (determined)",
             "The picked jar hops once (thunk); the other two dim and keep rattling behind",
             "The hover ring turns gold and snaps tight round the picked jar", "Gold glow steadies",
             "UIClick (existing) · BodyThud (existing, small) for the hop · NEW CorkPop (a squeak)",
             [*TWO_SITE, jar(.82, .66, .14, T["common"], g=.12, shake=.5, al=.8), jar(.93, .64, .13, T["rare"], g=.12, shake=.5, al=.8),
              jar(JX, .95, JS, T["legendary"], g=.7, hl=1, sel=True, shake=.2, kf={"y": [[0, .95], [.15, .89], [.3, .95], [1, .95]]}),
              hero(HXG, .97, .86, "pGrip", face="grit", **GRIP),
              E("cursor", x=JX, y=.66, touch=True, clicks=1, at=0),
              E("bars", h=0, to={"h": .09}, a=.6, b=1),
              topv(.6, .86, .66, .5, 35, TWO_MAP), snd("UIClick", 0), snd("NEW CorkPop (squeak)", .5, 1)]),
        beat("UNCORK!", 0.9, "Same two-shot", "35 mm · Fov 38",
             "Holds the cork, eyes on it, ready to pull (grit)", "The jar strains against the cork",
             "UNCORK! pops in beside the jar under the player's hands: glossy lime button, cork icon, thick dark outline; back-ease pop, then a slow pulse. A tap uncorks; a double tap on a jar uncorks at once (keeps today's double-click)",
             "The cork's rim glows", "Charge (existing) as it appears · UIClick (existing) on the tap",
             [*TWO_SITE, jar(.82, .66, .14, T["common"], g=.12, shake=.6, al=.8), jar(.93, .64, .13, T["rare"], g=.12, shake=.6, al=.8),
              jar(JX, .95, JS, T["legendary"], g=.75, hl=1, sel=True, shake=.3),
              hero(HXG, .97, .86, "pGrip", face="grit", **GRIP),
              E("btn", v="UNCORK!", x=.8, y=.4, w=.3, h=.14, c="lime", icon="cork", sc=0, to={"sc": 1}, b=.35, e="back", pulse=True,
                kf={"rot": [[0, 0], [.4, 0], [.5, -5], [.6, 5], [.7, 0]]}),
              E("cursor", x=.83, y=.43, touch=True, clicks=1, at=.75, on=[.7, 1]),
              bars(), topv(.6, .86, .66, .5, 35, TWO_MAP), snd("Charge", 0), snd("UIClick (tap)", .75, 1)]),
    ],
)


# ---- 6. uncork reveal: shared two-shot pieces ----
def uncork_bg():
    return [*TWO_SITE]


def facts(name, tier, tier_c, odds, at, size="SIZE ×1.0", dy=0.0):
    """The three facts beside the pet, each on its own beat: at = which of name / odds / size are already in (0..3)."""
    out = []
    if at >= 1:
        out += [E("tsr", v=name, x=FX, y=.24 + dy, s=.085, c=tier_c, glow=PAL_GLOW[tier_c], rot=-2), E("chip", v=tier, x=FX, y=.34 + dy, s=.04, c=tier_c, rot=3)]
    if at >= 2:
        out.append(E("tsr", v=f"1 in {odds:,}", x=FX, y=.46 + dy, s=.075, c="white", glow="#ffffff"))
    if at >= 3:
        out.append(E("fact", v=size, x=.63, y=.58 + dy, s=.05, icon="ruler", c="gold"))
    return out


FX = .76  # the facts column, top right of the two-shot
PAL_GLOW = {"grey": "#ffffff", "purple": "#d59bff", "gold": "#ffe066", "pink": "#ff8cc6"}


def name_beat(name, tier, tier_c):
    return [E("tsr", v=name, x=FX, y=.24, s=.085, c=tier_c, glow=PAL_GLOW[tier_c], rot=-2, sc=.3, to={"sc": 1}, b=.5, e="back"),
            E("chip", v=tier, x=FX, y=.34, s=.04, c=tier_c, rot=3, sc=0, to={"sc": 1}, a=.25, b=.7, e="back")]


def odds_beat(n, b=.6):
    return E("tsr", cf=1, ct=n, pre="1 in ", x=FX, y=.46, s=.075, c="white", glow="#ffffff", a=0, b=b, kf={"sc": [[0, 1], [b, 1], [b + .1, 1.4], [1, 1]]})


def size_beat(size="SIZE ×1.0"):
    return E("fact", v=size, x=.9, y=.58, s=.05, icon="ruler", c="gold", al=0, to={"x": .63, "al": 1}, b=.6, e="out")


UNCORK_MAP = TWO_MAP


B6A = dict(
    id="uncork-common", file="v2-06a-uncork-common.html", step="4 client (WindJars uncork; WakeReveal reveal phase; RevealUI facts; BodyPose tug, recoil), 5 sound (CorkPop)",
    name="6a. Uncork reveal: Common (quick)",
    trigger="UNCORK pressed on a Common jar",
    code="Plan step 4: src/client/Pets/WindJars.luau (uncork), src/client/Pets/WakeReveal.luau (reveal phases), src/client/UI/RevealUI.luau (name, 1 in N, size beside the pet), src/client/Flight/BodyPose.luau (tug, recoil). Step 5: CorkPop",
    verdict="Answers the owner (no suspense): even a Common gets a tug, tug, pop and a reaction, and its facts land one by one beside the pet instead of all at once.",
    now="Today a 2.05 s leap-and-pop save, then the '1 in N' odds climb (5 s at least); Common to Epic all share one hop (v1-16, v1-20).",
    plan="Every rarity: the player tugs once and twice, light spills, the jar shakes, then the cork pops and the pet bursts out on a wind spout. Common is quick, about 2.5 s; this board keeps it. Facts appear one at a time beside the pet: name, then '1 in N' counting up, then size. They stay until the greet.",
    beats=[
        beat("Tug, tug", 0.6, "3/4 front two-shot at knee height", "50 mm · Fov 27",
             "POSE tug: leans back and pulls, once (the cork budges), twice (light spills); strain face",
             "JAR: grey-white light spills from the cork's rim; the jar shakes", "none", "Grey-white light from the rim",
             "NEW CorkPop squeaks ×2 · NEW JarRattle",
             [*uncork_bg(), jar(JX, .95, JS, T["common"], g=.3, to={"g": .75}, shake=.5, crack=.4, kf={"corkY": [[0, 0], [.3, .12], [.45, .04], [.75, .16], [.9, .06]]}),
              hero(HX, .97, .86, "pTug", face="strain", **GRIP), bars(), topv(.6, .86, .66, .5, 50, UNCORK_MAP),
              snd("NEW CorkPop squeak", .25), snd("NEW CorkPop squeak", .7, 1)]),
        beat("Pop!", 0.3, "Same two-shot", "50 mm · Fov 27", "POSE recoil: falls back on their bottom, eyes wide",
             "The cork pops up and out of frame", "none", "A small white burst at the neck; a soft flash",
             "NEW CorkPop · RevealPop (existing)",
             [*uncork_bg(), jar(JX, .95, JS, T["common"], g=.8, crack=.45, corkY=0, to={"corkY": 3}, e="out"),
              hero(HX, .99, .86, "recoil", face="wide", look=1, wst="tuck", to={"x": .28}, e="out"),
              E("burst", x=JX, y=.58, r=.25, c="#ffffff"), E("flash", al=.35, a=0, b=.6),
              bars(), topv(.6, .86, .66, .5, 50, UNCORK_MAP), snd("NEW CorkPop + RevealPop", 0)]),
        beat("Wind spout", 0.5, "Tilts up with the spout, then down as the pet lands", "50 mm · Fov 27",
             "Watches it rise and fall (head tips up, then down)",
             "SKY CHICK bursts out on a small whirlwind spout, flips, and lands in front of the player", "none",
             "The spout rises from the jar's neck and fades", "WindLoop (existing) gust · PetGreet (existing) cheep",
             [*uncork_bg(), E("spout", x=JX, y=.62, h=0, to={"h": .55}, b=.5, w=.12, c="#e8f0ff", kf={"al": [[0, .9], [.7, .9], [1, 0]]}),
              jar(JX, .95, JS, T["common"], g=.4, crack=.45, cork="gone"),
              pet(.52, .6, .2, "chick", air=True, kf={"y": [[0, .62], [.45, .26], [1, .96]], "x": [[0, .54], [.5, .62], [1, .7]], "rot": [[0, 0], [.5, 360], [1, 360]]}),
              hero(.28, .99, .86, "recoil", face="wide", look=1, wst="tuck", kf={"up": [[0, 0], [.4, 1], [1, -.2]]}),
              bars(), topv(.6, .86, .66, .5, 50, UNCORK_MAP), snd("WindLoop gust", 0), snd("PetGreet cheep", .7, 1)]),
        beat("Name", 0.4, "Same two-shot; the pet in front, facts to its right", "50 mm · Fov 27",
             "POSE sitUp: sits up and smiles; a head tilt (aww)", "SKY CHICK hops in place, looks at the player",
             "Name plate beside the pet: SKY CHICK (white to grey gradient text, dark outline, soft glow) with its COMMON tag; back-ease pop",
             "none", "BannerDrop (existing)",
             [*uncork_bg(), jar(JX, .95, JS, T["common"], g=.3, crack=.45, cork="gone"), pet(.7, .96, .2, "chick", hop=True, flip=True),
              hero(.28, .99, .86, "sitUp", face="smile", look=1, tilt=10, wst="tuck"),
              *name_beat("SKY CHICK", "COMMON", "grey"), bars(), snd("BannerDrop", 0)]),
        beat("1 in 5", 0.4, "Same", "50 mm · Fov 27", "Nods, pleased", "SKY CHICK flaps its little wings",
             "'1 in 5' counts up under the name (ticks), then slams", "none", "TimingTick (existing) per tick · BannerSlam (existing) on the last",
             [*uncork_bg(), jar(JX, .95, JS, T["common"], g=.3, crack=.45, cork="gone"), pet(.7, .96, .2, "chick", flip=True, fly=True),
              hero(.28, .99, .86, "sitUp", face="smile", look=1, wst="tuck"),
              *facts("SKY CHICK", "COMMON", "grey", 5, 1), odds_beat(5), bars(), snd("TimingTick ×4", 0), snd("BannerSlam", .6, 1)]),
        beat("Size", 0.3, "Same", "50 mm · Fov 27", "Reaches toward the chick (sets up the greet)", "SKY CHICK hops toward the player",
             "Size chip slides in under the odds (ruler icon); all three facts stay until the greet", "none", "UIClick (existing)",
             [*uncork_bg(), jar(JX, .95, JS, T["common"], g=.3, crack=.45, cork="gone"), pet(.67, .96, .2, "chick", hop=True, flip=True),
              hero(.28, .99, .86, "sitUp", face="happy", look=1, wst="tuck", aR=[70, -10]),
              *facts("SKY CHICK", "COMMON", "grey", 5, 2), size_beat(), bars(), snd("UIClick", 0)]),
    ],
)

B6B = dict(
    id="uncork-epic", file="v2-06b-uncork-epic.html", step="4 client (WindJars uncork; WakeReveal; RevealStage Tint, Pulse, Shockwave; RevealUI facts), 5 sound",
    name="6b. Uncork reveal: Epic (holds longer)",
    trigger="UNCORK pressed on an Epic jar",
    code="Plan step 4: src/client/Pets/WindJars.luau, src/client/Pets/WakeReveal.luau, src/client/Pets/RevealStage.luau (Tint, Pulse, Shockwave), src/client/UI/RevealUI.luau. Step 5: CorkPop",
    verdict="Answers the owner (no suspense): the jar holds longer, shakes harder and goes silent before the pop; the player's reaction grows with the rarity.",
    now="Today an Epic lands with the same hop as a Common, and the player does nothing (v1-20).",
    plan="Each rarer tier holds longer before the pop, with bigger shaking and colour, and the player reacts more strongly. The plan gives no number for Epic; this board runs 4.4 s (Common 2.5 s, Legendary with a fake-out 6.2 s).",
    beats=[
        beat("First tug", 0.5, "3/4 front two-shot at knee height", "50 mm · Fov 27", "POSE tug: the first pull; the cork budges", "JAR: purple light spills from the rim",
             "none", "Purple light from the rim", "NEW CorkPop squeak · NEW JarRattle",
             [*uncork_bg(), jar(JX, .95, JS, T["epic"], g=.3, to={"g": .6}, shake=.5, crack=.35, kf={"corkY": [[0, 0], [.5, .12], [1, .05]]}),
              hero(HX, .97, .86, "pTug", face="strain", **GRIP), bars(), topv(.6, .86, .66, .5, 50, UNCORK_MAP), snd("NEW CorkPop squeak", .4)]),
        beat("Second tug", 0.6, "Same two-shot, pushing in", "50 mm to 65 mm · Fov 27 to 21", "POSE tug: a harder pull; the hair whips back in the wind from the cracks",
             "JAR shakes hard; purple cracks spread; wind howls out", "none", "Cracks race across the jar; purple wisps",
             "NEW WindHiss (howl) · NEW JarRattle hard",
             [*uncork_bg(), jar(JX, .95, JS, T["epic"], g=.6, to={"g": .85, "crack": .75}, shake=.9, crack=.35, hiss=.8, kf={"corkY": [[0, .05], [.6, .2], [1, .1]]}),
              hero(HX, .97, .86, "pTug", face="strain", **GRIP, lean=-22), E("frame", x=.45, y=.6, w=.98, h=.96, to={"w": .8, "h": .8}, v="push in"),
              bars(), topv(.6, .86, .66, .5, 65, UNCORK_MAP), snd("NEW WindHiss howl", 0)]),
        beat("Hold...", 0.6, "Same; holds", "65 mm · Fov 21", "Braces, eyes wide, holding the cork (shock)", "JAR shudders; purple rays leak from every crack",
             "none", "The sky tints purple; rays from the cracks", "Everything ducks to near silence · Heartbeat (existing) ×2",
             [*uncork_bg(), E("dim", c="#3a1466", al=0, to={"al": .22}), jar(JX, .95, JS, T["epic"], g=1, crack=.8, shake=1.1, corkY=.15),
              hero(HX, .97, .86, "pTug", face="shock", **GRIP), bars(), topv(.6, .86, .66, .5, 65, UNCORK_MAP), note("audio ducks: the held breath"), snd("Heartbeat ×2", 0)]),
        beat("POP!", 0.35, "Same; a kick of shake", "50 mm · Fov 27", "POSE recoil: thrown back onto their bottom", "The cork rockets up out of frame",
             "none", "Purple burst, a shockwave ring along the ground, flash", "NEW CorkPop (big) · RevealPop (existing, pitched down)",
             [*uncork_bg(), E("dim", c="#3a1466", al=.22), jar(JX, .95, JS, T["epic"], g=1, crack=.8, corkY=0, to={"corkY": 3}, e="out"),
              hero(HX, .99, .86, "recoil", face="wide", look=1, wst="tuck", to={"x": .26}, e="out"),
              E("burst", x=JX, y=.58, r=.35, c="#d59bff", n=18), E("ring", x=JX, y=.95, r=.05, to={"r": .7}, flat=True, fade=True, c="#d59bff", lw=3),
              E("flash", c="#e8d0ff", al=.6, a=0, b=.5), E("shake", amp=4), bars(), topv(.6, .86, .66, .5, 50, UNCORK_MAP), snd("NEW CorkPop (big) + RevealPop", 0)]),
        beat("Spout", 0.75, "Low angle; tilts up with the spout and back down", "24 mm · Fov 53",
             "Head follows the robin's loop (up, round, down)", "GOLDEN ROBIN bursts out on a purple spout, loops once and lands in front of the player",
             "none", "Purple wind spout; feathers of light", "WindLoop (existing) gust · PetGreet (existing) chirp",
             [*uncork_bg(), E("dim", c="#3a1466", al=.18), E("spout", x=JX, y=.62, h=0, to={"h": .6}, b=.45, w=.14, c="#d59bff", kf={"al": [[0, .9], [.75, .9], [1, 0]]}),
              jar(JX, .95, JS, T["epic"], g=.6, crack=.8, cork="gone"),
              pet(.52, .6, .2, "robin", air=True, fly=True, kf={"y": [[0, .62], [.35, .2], [.6, .3], [1, .96]], "x": [[0, .54], [.35, .6], [.6, .46], [1, .7]]}),
              hero(.26, .99, .86, "recoil", face="wide", look=1, wst="tuck", kf={"up": [[0, 0], [.35, 1], [1, -.2]]}),
              bars(), topv(.62, .9, .62, .4, 24, UNCORK_MAP), snd("WindLoop gust", 0), snd("PetGreet chirp", .7, 1)]),
        beat("Name", 0.45, "Two-shot; the pet in front, facts to its right", "50 mm · Fov 27",
             "POSE gasp: hands to the cheeks, jaw drops (awe)", "GOLDEN ROBIN puffs its chest",
             "Name plate beside the pet: GOLDEN ROBIN (lilac to purple gradient, glow) with its EPIC tag; back-ease pop", "Purple rays turn slowly behind the pet",
             "BannerDrop (existing)",
             [*uncork_bg(), E("rays", x=.7, y=.8, r=.5, c="#d59bff", al=.18), jar(JX, .95, JS, T["epic"], g=.4, crack=.8, cork="gone"),
              pet(.7, .96, .2, "robin", flip=True), hero(.28, .99, .86, "gasp", face="awe", look=1, wst="tuck", **SIT),
              *name_beat("GOLDEN ROBIN", "EPIC", "purple"), bars(), snd("BannerDrop", 0)]),
        beat("1 in 87", 0.75, "Same", "50 mm · Fov 27", "POSE fistPump: punches the air (grin)", "GOLDEN ROBIN flaps up onto the player's knee",
             "'1 in 87' counts up under the name (log curve, ticks), then slams", "A purple burst on the slam",
             "TimingTick (existing) per tick · BannerSlam (existing)",
             [*uncork_bg(), E("rays", x=.7, y=.8, r=.5, c="#d59bff", al=.18), jar(JX, .95, JS, T["epic"], g=.4, crack=.8, cork="gone"),
              pet(.7, .96, .2, "robin", flip=True, fly=True, hop=True), hero(.28, .99, .86, "fistPump", face="grin", look=1, wst="tuck", **SIT),
              *facts("GOLDEN ROBIN", "EPIC", "purple", 87, 1), odds_beat(87, .7), E("burst", x=FX, y=.46, r=.2, c="#d59bff", a=.7, b=1, on=[.7, 1]),
              bars(), snd("TimingTick ticks", 0), snd("BannerSlam", .7, 1)]),
        beat("Size", 0.4, "Same", "50 mm · Fov 27", "Holds out a hand; the robin hops onto it", "GOLDEN ROBIN hops to the hand",
             "Size chip slides in under the odds (ruler icon)", "none", "UIClick (existing)",
             [*uncork_bg(), E("rays", x=.7, y=.8, r=.5, c="#d59bff", al=.18), jar(JX, .95, JS, T["epic"], g=.4, crack=.8, cork="gone"),
              pet(.67, .96, .2, "robin", flip=True, hop=True), hero(.28, .99, .86, "sitUp", face="happy", look=1, wst="tuck", aR=[70, -10]),
              *facts("GOLDEN ROBIN", "EPIC", "purple", 87, 2), size_beat(), bars(), snd("UIClick", 0)]),
    ],
)

LEG, MYTH = T["legendary"], T["mythic"]
B6C = dict(
    id="uncork-legendary-fakeout", file="v2-06c-uncork-legendary-fakeout.html", step="4 client (WindJars glow fake-out; RevealStage GoldPillar, GodRays; RevealUI facts; BodyPose reactions), 5 sound",
    name="6c. Uncork reveal: Legendary with a fake-out",
    trigger="UNCORK pressed on a Legendary jar (here the tutorial's fixed Balloon Piglet)",
    code="Plan step 4: src/client/Pets/WindJars.luau (the glow fake-out), src/client/Pets/RevealStage.luau (GoldPillar, GodRays), src/client/Pets/RevealBeats.luau (Mythic and up rows), src/client/UI/RevealUI.luau. Step 5: CorkPop, RevealLegendary",
    verdict="Answers the owner (no suspense): a fake-out (the glow climbs a tier, stalls, settles back) before a gold pillar, so a big roll feels earned, and the jar never shows a final rarity that isn't the real one.",
    now="Today a Legendary gets god rays for 2 s while the player stands still (v1-21).",
    plan="On some reveals (about 1 in 4) the glow flickers up one tier, stalls, then settles on the true one; it never shows a final rarity other than the real one. Legendary reuses the GoldBeam set piece (GoldPillar, GodRays); Mythic and up use their RevealBeats rows. Legendary and up are never cut short by a skip. This board runs 6.2 s.",
    beats=[
        beat("Gold spills", 0.6, "3/4 front two-shot at knee height", "50 mm · Fov 27", "POSE tug: the first pull", "JAR: gold light spills from the rim; the sky starts to dim",
             "none", "Gold light from the rim; the sky dims toward gold dusk", "NEW CorkPop squeak · RevealLegendary (existing) intro swell",
             [*uncork_bg(), E("dim", c="#2a1a00", al=0, to={"al": .2}), jar(JX, .95, JS, LEG, g=.3, to={"g": .65}, shake=.5, crack=.4, kf={"corkY": [[0, 0], [.5, .12], [1, .05]]}),
              hero(HX, .97, .86, "pTug", face="strain", **GRIP), bars(), topv(.6, .86, .66, .5, 50, UNCORK_MAP), snd("NEW CorkPop squeak", .4)]),
        beat("Second tug", 0.6, "Same, pushing in", "50 mm to 65 mm · Fov 27 to 21", "POSE tug: a harder pull, a foot braced on the jar", "JAR shakes hard; gold cracks spread",
             "none", "Cracks race; gold wisps", "NEW WindHiss (howl) · NEW JarRattle hard",
             [*uncork_bg(), E("dim", c="#2a1a00", al=.2), jar(JX, .95, JS, LEG, g=.65, to={"g": .9, "crack": .75}, shake=.9, crack=.4, hiss=.8),
              hero(HX, .97, .86, "pTug", face="strain", **GRIP, lean=-22), E("frame", x=.45, y=.6, w=.98, h=.96, to={"w": .8, "h": .8}, v="push in"),
              bars(), topv(.6, .86, .66, .5, 65, UNCORK_MAP), snd("NEW WindHiss howl", 0)]),
        beat("Fake-out: it climbs", 0.7, "Same; a slow creep in", "65 mm to 85 mm · Fov 21 to 16",
             "Eyes go huge (shock): is it MYTHIC?", "JAR: the gold flickers up to Mythic pink, the jar lifts a hand's width off the ground, shaking",
             "none", "Glow flickers gold / pink, climbing to pink", "Heartbeat (existing), faster · RevealMythic (existing) swell, filtered",
             [*uncork_bg(), E("dim", c="#2a0a1c", al=.22), jar(JX, .95, JS, LEG, c2=MYTH, g=.95, crack=.8, shake=1.2,
                                                                  kf={"mix": [[0, 0], [.12, .7], [.2, .1], [.32, .85], [.4, .3], [.55, 1], [1, 1]], "y": [[0, .95], [.6, .91], [1, .9]]}),
              hero(HX, .97, .86, "pTug", face="shock", **GRIP), E("frame", x=.48, y=.6, w=.86, h=.84, to={"w": .72, "h": .7}, v="creep in"),
              bars(), topv(.6, .86, .66, .5, 85, UNCORK_MAP), note("fake-out on about 1 in 4 reveals: the glow climbs one tier above the truth"), snd("Heartbeat, faster", 0)]),
        beat("Stall...", 0.6, "Same; holds", "85 mm · Fov 16", "Blinks, leans in close (squint)", "JAR: the pink sputters and stalls; the shaking stops dead",
             "none", "The pink glow gutters like a candle", "Silence; one creak of the cork",
             [*uncork_bg(), E("dim", c="#2a0a1c", al=.22), jar(JX, .9, JS, LEG, c2=MYTH, mix=1, crack=.8, shake=0, kf={"g": [[0, .9], [.2, .35], [.3, .7], [.5, .25], [.7, .5], [1, .3]]}),
              hero(HX, .97, .86, "pKneel", face="squint", lean=18, **GRIP), bars(), topv(.6, .86, .66, .5, 85, UNCORK_MAP), snd("silence · a cork creak", .4)]),
        beat("Settles: gold", 0.4, "Same", "85 mm · Fov 16", "Leans back, grips the cork again: here it comes", "JAR: the glow settles back to rich gold and surges",
             "none", "Gold floods back", "RevealLegendary (existing) build",
             [*uncork_bg(), E("dim", c="#2a1a00", al=.22), jar(JX, .9, JS, LEG, c2=MYTH, mix=1, to={"mix": 0, "g": 1}, g=.3, crack=.85, shake=.6),
              hero(HX, .97, .86, "pTug", face="wide", **GRIP), bars(), topv(.6, .86, .66, .5, 85, UNCORK_MAP), snd("RevealLegendary build", 0)]),
        beat("POP + gold pillar", 0.6, "Snaps wide and low to take in the pillar", "24 mm · Fov 53", "POSE recoil: blown back, an arm over the eyes",
             "The cork blasts off; a pillar of gold light shoots from the jar into the sky", "none",
             "GoldPillar and GodRays (RevealStage), a shockwave ring, flash", "NEW CorkPop (big) · RevealLegendary (existing) hit",
             [*uncork_bg(), E("dim", c="#2a1a00", al=.3), E("rays", x=JX, y=.55, r=.9, c="#ffe066", al=.28),
              E("beam", x=JX, y=.9, w=.16, c="#ffd23f", al=0, to={"al": .9}, b=.3), jar(JX, .95, JS, LEG, g=1, crack=.85, corkY=0, to={"corkY": 3}, e="out"),
              hero(HX, .99, .86, "recoil", face="wide", look=1, wst="tuck", aR=[150, -110], to={"x": .24}, e="out"),
              E("ring", x=JX, y=.95, r=.05, to={"r": .8}, flat=True, fade=True, c="#ffd23f", lw=3), E("flash", c="#fff6c0", al=.8, a=0, b=.5), E("shake", amp=5),
              bars(), topv(.62, .92, .6, .4, 24, UNCORK_MAP), snd("NEW CorkPop (big) + RevealLegendary", 0)]),
        beat("Spout", 0.9, "Low angle; tilts up the pillar and back down to eye level", "24 mm to 35 mm · Fov 53 to 38",
             "Watches it rise, mouth open", "BALLOON PIGLET rides a gold spout up the pillar, its balloon inflating; it twirls and floats down to the player's eye level",
             "none", "Gold spout inside the fading pillar; sparkles", "WindLoop (existing) · PetGreet (existing) oink",
             [*uncork_bg(), E("dim", c="#2a1a00", al=.25), E("beam", x=JX, y=.9, w=.16, c="#ffd23f", al=.8, to={"al": .3}),
              E("spout", x=JX, y=.62, h=0, to={"h": .62}, b=.45, w=.15, c="#ffd23f", kf={"al": [[0, .9], [.75, .9], [1, 0]]}),
              jar(JX, .95, JS, LEG, g=.7, crack=.85, cork="gone"),
              pet(.52, .6, .2, "piglet", air=True, bal=.2, to={"bal": 1}, kf={"y": [[0, .62], [.4, .3], [1, .58]], "x": [[0, .54], [.4, .58], [1, .44]], "rot": [[0, 0], [.4, 360], [1, 360]]}),
              hero(.26, .99, .86, "recoil", face="awe", look=1, wst="tuck", kf={"up": [[0, 0], [.4, 1], [1, .2]]}),
              E("bits", kind="spark", dir="up", n=14, al=.8), bars(), topv(.62, .92, .6, .4, 35, UNCORK_MAP), snd("WindLoop", 0), snd("PetGreet oink", .7, 1)]),
        beat("Name", 0.5, "Two-shot at the player's eye level", "50 mm · Fov 27", "POSE gasp: jaw drops, hands to the cheeks (awe)", "BALLOON PIGLET bobs in the air, looking at the player",
             "Name plate beside the pet: BALLOON PIGLET (gold gradient, warm glow) with its LEGENDARY tag; back-ease slam", "Gold rays turn behind the pet",
             "BannerSlam (existing)",
             [*uncork_bg(), E("dim", c="#2a1a00", al=.2), E("rays", x=.44, y=.45, r=.6, c="#ffe066", al=.22), jar(JX, .95, JS, LEG, g=.5, crack=.85, cork="gone"),
              pet(.44, .58, .2, "piglet", air=True, flip=True), hero(.28, .99, .86, "gasp", face="awe", look=1, wst="tuck", **SIT),
              *name_beat("BALLOON PIGLET", "LEGENDARY", "gold"), bars(), snd("BannerSlam", 0)]),
        beat("1 in 1,000", 0.9, "Same", "50 mm · Fov 27", "POSE cheer: jumps up and cheers (grin)", "BALLOON PIGLET does a happy loop",
             "'1 in 1,000' counts up under the name (log curve, accelerating ticks), then slams with a gold burst", "Gold burst on the slam",
             "TimingTick (existing) accelerating · BannerSlam (existing) · Fanfare (existing, short)",
             [*uncork_bg(), E("dim", c="#2a1a00", al=.2), E("rays", x=.44, y=.45, r=.6, c="#ffe066", al=.22), jar(JX, .95, JS, LEG, g=.5, crack=.85, cork="gone"),
              pet(.44, .58, .2, "piglet", air=True, flip=True, kf={"rot": [[0, 0], [.6, 0], [.85, 360], [1, 360]]}),
              hero(.28, .97, .8, "cheer", face="grin", look=1, wst="tuck", hop=True),
              *facts("BALLOON PIGLET", "LEGENDARY", "gold", 1000, 1), odds_beat(1000, .72), E("burst", x=FX, y=.46, r=.25, c="#ffd23f", n=18, a=.72, b=1, on=[.72, 1]),
              bars(), snd("TimingTick accelerating", 0), snd("BannerSlam + Fanfare", .72, 1)]),
        beat("Size", 0.4, "Same", "50 mm · Fov 27", "Holds both arms out to the piglet", "BALLOON PIGLET drifts toward the open arms",
             "Size chip slides in under the odds (ruler icon)", "none", "UIClick (existing)",
             [*uncork_bg(), E("dim", c="#2a1a00", al=.15), jar(JX, .95, JS, LEG, g=.5, crack=.85, cork="gone"),
              pet(.42, .6, .2, "piglet", air=True, flip=True), hero(.28, .99, .86, "sitUp", face="happy", look=1, wst="tuck", aR=[80, -10], aL=[60, -20]),
              *facts("BALLOON PIGLET", "LEGENDARY", "gold", 1000, 2), size_beat(), bars(), snd("UIClick", 0)]),
    ],
)

# ---- 7. the others whisk away ----
WHISK_SITE = [E("zbg", sea=.5), E("site", gy=.6, cols=[[.06, .5, 1], [.52, .34, 0], [.96, .44, 1]])]
WHISK_MAP = [["P", .4, .6, PLAYER], ["J1", .62, .3, T["common"]], ["J2", .76, .48, T["rare"]], ["pet", .5, .62, "#ffaac4"]]
B7 = dict(
    id="whisk-away", file="v2-07-whisk-away.html", step="4 client (WindJars whisk-away and call-back catch; RescueUI Save All by the hand), 3 server (Save All, Call Back unchanged)",
    name="7. The others whisk away (Save All / Call Back by the hand)",
    trigger="Straight on from the reveal",
    code="Plan step 4: src/client/Pets/WindJars.luau (whisk-away, cork-the-wind catch), src/client/UI/RescueUI.luau (the TSR Save All by the hand). Step 3: Save All, Call Back and their settlement unchanged (R$19, PetsConfig.Rescue.CallBack window 20 s)",
    verdict="Answers the owner (random story): the pets you didn't free are blown back to Aeolus and look back at you, and the paid call-back sits by your reaching hand while they are still in view.",
    now="Today the other bubbles run away (3.45 s), then CALL THEM BACK slides up (v1-17, v1-23).",
    plan="The other two jars burst their corks by themselves; their winds spiral up and carry their pets into the sky, each looking back. The player reaches after them. SAVE ALL / CALL BACK (the same product, R$19) appears right by the player's hand while the pets are still visible. Paying plays a cork-the-wind catch that brings them back down. Plan length 2.5 s; this board keeps it, plus 1.7 s for the paid catch. Calls on this board: if not tapped, the button docks top-right as a small pill until the server's 20 s call-back window ends; it never shows on the tutorial landing; the Always Save All pass skips the button and plays the catch.",
    beats=[
        beat("Corks blow", 0.6, "Wide at knee height: the player and the new pet left, the other two jars right", "24 mm · Fov 53",
             "Whips round at the first pop (look right, wide eyes)", "The two unpicked jars burst their own corks, one after the other; wind spouts rise",
             "none", "Two spouts rise", "NEW CorkPop ×2 (0.25 s apart) · NEW WindHiss into a whoosh",
             [*WHISK_SITE, jar(.1, .9, .26, LEG, g=.2, crack=.85, cork="gone"),
              jar(.64, .9, .26, T["common"], g=.6, shake=1, crack=.6, corkY=0, kf={"corkY": [[0, 0], [.2, 0], [.5, 3]]}),
              jar(.84, .91, .26, T["rare"], g=.6, shake=1, crack=.6, corkY=0, kf={"corkY": [[0, 0], [.45, 0], [.75, 3]]}),
              E("spout", x=.64, y=.66, h=0, to={"h": .4}, a=.2, b=.7, w=.1, c="#e8f0ff"), E("spout", x=.84, y=.67, h=0, to={"h": .4}, a=.45, b=.95, w=.1, c="#cfe4ff"),
              pet(.42, .76, .16, "piglet", air=True), hero(.26, .96, .62, "stand", face="wide", look=1, wst="droop", bare=.6),
              bars(), topv(.2, .92, .6, .5, 24, WHISK_MAP), snd("NEW CorkPop", .2), snd("NEW CorkPop", .45, 1)]),
        beat("Swept up", 0.7, "Low behind the player, looking up past their shoulder at the winds", "24 mm · Fov 53",
             "Seen from behind: the head tips back to follow them", "Their winds spiral up carrying SKY CHICK and CLOUD PUPPY into the sky; each pet looks back at the player",
             "none", "Wind spirals with leaves caught in them", "WindLoop (existing) rising · PetGreet (existing) as a sad call ×2",
             [E("zbg", isl=False, clouds=2, cs=10), E("spout", x=.56, y=1.1, h=.9, w=.16, c="#e8f0ff", lean=.08), E("spout", x=.8, y=1.1, h=.95, w=.16, c="#cfe4ff", lean=-.05),
              pet(.56, .62, .13, "chick", air=True, flip=True, to={"y": .24, "x": .62}, e="out"), pet(.78, .66, .13, "puppy", air=True, flip=True, to={"y": .2, "x": .74}, a=.1, e="out"),
              hero(.28, 1.25, 1.1, "reachUp", back=True, wst="droop", bare=.6),
              bars(), topv(.38, .7, .66, .3, 24, WHISK_MAP), snd("WindLoop rising", 0), snd("PetGreet (sad) ×2", .5, 1)]),
        beat("Reach: CALL THEM BACK", 0.6, "Front and low: the player reaching up, the pets still visible above", "28 mm · Fov 46",
             "POSE reachUp: one arm stretched high, up on tiptoe, calling after them (yell)", "The pets hang in their winds high above, looking back",
             "CALL THEM BACK! pops in right by the raised hand while the pets are in view: gold glossy button, R$19 badge (Save all 3 · R$19), back-ease pop and a wiggle",
             "none", "Notify (existing) as it appears",
             [*WHISK_SITE, E("spout", x=.62, y=.58, h=.5, w=.1, c="#e8f0ff", al=.6), E("spout", x=.8, y=.58, h=.5, w=.1, c="#cfe4ff", al=.6),
              pet(.62, .16, .09, "chick", air=True, flip=True), pet(.8, .13, .09, "puppy", air=True, flip=True),
              pet(.48, .78, .15, "piglet", air=True, flip=True), hero(.3, .97, .7, "reachUp", face="yell", look=.4, up=1, wst="droop", bare=.6),
              E("btn", v="CALL THEM BACK!", sub="Save all 3 · R$19", icon="robux", c="gold", x=.56, y=.34, w=.38, h=.15, sc=0, to={"sc": 1}, b=.4, e="back", rot=-3,
                kf={"rot": [[0, -3], [.5, -3], [.6, -7], [.7, 1], [.8, -3]]}),
              bars(), topv(.5, .95, .5, .4, 28, WHISK_MAP), note("not on the tutorial landing; the Always Save All pass skips straight to the catch"), snd("Notify", .1)]),
        beat("Gone", 0.6, "Same", "28 mm · Fov 46", "POSE sigh: the arm drops; a glance at the new pet, which nuzzles the player (sad, then a small smile)",
             "The pets shrink to specks toward a far storm cloud: back to Aeolus",
             "Not tapped: the button shrinks and docks top-right as a small gold CALL BACK pill until the 20 s call-back window ends (or home)",
             "Specks vanish into the far cloud", "WindLoop (existing) fades",
             [*WHISK_SITE, E("aeolus", x=.92, y=.24, s=.035, mood="laugh", al=.5),
              pet(.62, .16, .09, "chick", air=True, flip=True, al=1, to={"x": .88, "y": .18, "s": .02, "al": 0}), pet(.8, .13, .09, "puppy", air=True, flip=True, al=1, to={"x": .9, "y": .17, "s": .02, "al": 0}),
              pet(.46, .86, .15, "piglet", air=True, flip=True), hero(.3, .97, .7, "sigh", face="sad", look=.6, wst="droop", bare=.6),
              E("btn", v="CALL BACK", icon="robux", c="gold", x=.56, y=.34, w=.38, h=.15, to={"x": .86, "y": .18, "sc": .5, "w": .28}, sc=1, e="io"),
              bars(), topv(.5, .95, .5, .4, 28, WHISK_MAP), note("storm cloud in the far distance only: Aeolus is never seen again after the fall"), snd("WindLoop fades", 0)]),
        beat("IF PAID: cork the wind", 0.8, "Front and low, tilting up with the throw", "28 mm · Fov 46",
             "POSE throwUp: grabs the two popped corks and hurls them up into the winds", "Each cork plugs its wind: the spiral collapses with a pop",
             "none", "Two spirals pinch shut; puffs", "NEW CorkPop (reversed 'thoonk') ×2 · Purchase (existing)",
             [*WHISK_SITE, E("spout", x=.62, y=.58, h=.5, to={"h": 0}, a=.4, b=.8, w=.1, c="#e8f0ff"), E("spout", x=.8, y=.58, h=.5, to={"h": 0}, a=.55, b=.95, w=.1, c="#cfe4ff"),
              pet(.62, .16, .09, "chick", air=True, flip=True), pet(.8, .13, .09, "puppy", air=True, flip=True),
              E("btn", v="", icon="cork", c="white", x=.36, y=.4, w=.05, h=.06, to={"x": .62, "y": .14}, b=.45, e="out"),
              E("btn", v="", icon="cork", c="white", x=.4, y=.4, w=.05, h=.06, to={"x": .8, "y": .11}, a=.15, b=.6, e="out"),
              E("burst", x=.62, y=.16, r=.12, a=.45, b=.9, on=[.45, .9]), E("burst", x=.8, y=.13, r=.12, a=.6, b=1, on=[.6, 1]),
              pet(.48, .78, .15, "piglet", air=True, flip=True), hero(.3, .97, .7, "throwUp", face="grit", look=.4, up=1, wst="droop", bare=.6),
              bars(), topv(.5, .95, .5, .4, 28, WHISK_MAP), note("only after Save All / Call Back is bought (or with the pass)"), snd("Purchase", 0), snd("NEW CorkPop reversed ×2", .45, 1)]),
        beat("IF PAID: caught", 0.9, "Same; settles back down to the group", "28 mm · Fov 46",
             "POSE catchHug: catches both and hugs all of them (happy)", "SKY CHICK and CLOUD PUPPY float down on little wind puffs into the player's arms",
             "+2 PETS tag pops beside them", "Hearts pop", "PetGreet (existing) ×2 · Fanfare (existing, short)",
             [*WHISK_SITE, pet(.62, .16, .12, "chick", air=True, flip=True, to={"x": .4, "y": .66}, b=.7, e="out"), pet(.8, .13, .12, "puppy", air=True, flip=True, to={"x": .48, "y": .7}, b=.75, e="out"),
              pet(.56, .8, .15, "piglet", air=True, flip=True), hero(.3, .97, .7, "catchHug", face="happy", look=.4, wst="droop", bare=.6),
              E("hearts", x=.42, y=.5, n=6, a=.6, on=[.6, 1]), E("chip", v="+2 PETS", x=.66, y=.4, s=.05, c="lime", rot=-4, sc=0, to={"sc": 1}, a=.65, b=.9, e="back"),
              bars(), topv(.5, .95, .5, .4, 28, WHISK_MAP), snd("PetGreet ×2", .5), snd("Fanfare (short)", .7, 1)]),
    ],
)

# ---- 8. greet and summary ----
GREET_SITE = [E("zbg", sea=.56), E("site", gy=.7, cols=[[.1, .62, 1], [.42, .5, 0]])]
GREET_MAP = [["P", .55, .55, PLAYER], ["pet", .35, .6, "#ffaac4"]]
B8 = dict(
    id="greet-summary", file="v2-08-greet-summary.html", step="4 client (WakeReveal greet; RevealUI run facts replace ShowSummary; BodyPose hugLow)",
    name="8. Greet, then the run facts one at a time",
    trigger="Straight on from the whisk-away (or the catch)",
    code="Plan step 4: src/client/Pets/WakeReveal.luau (greet), src/client/UI/RevealUI.luau (run facts beside the player replace ShowSummary), src/client/Flight/BodyPose.luau (hugLow). Money, distance and best come from the existing run result",
    verdict="Answers the owner (cheap look): a hug at the pet's eye level instead of a popup, and the run's money, distance and best arrive one at a time beside the player.",
    now="Today a walk-in greet, then a generic summary popup with count-ups and a section card (v1-18, v1-24).",
    plan="The pet runs to the player for a hug, at eye level. The run's facts appear one at a time beside the player: money earned, then distance, then a new best if there is one. Plan length 3 s; this board keeps it.",
    beats=[
        beat("Runs in", 0.6, "Low at the pet's eye level; the player kneeling right with open arms", "35 mm · Fov 38",
             "POSE hugLow: drops to a knee, arms wide (happy)", "BALLOON PIGLET runs (bounces) to the player, balloon bobbing",
             "none", "Little dust puffs at its feet", "PetGreet (existing) · little footsteps",
             [*GREET_SITE, pet(.04, .97, .22, "piglet", hop=True, to={"x": .44}, e="out"), hero(.68, 1.0, .95, "hugLow", face="happy", look=-1, wst="droop", bare=.4),
              bars(), topv(.25, .62, .55, .56, 35, GREET_MAP), snd("PetGreet", 0)]),
        beat("Hug", 0.6, "Pushes in to a two-shot", "50 mm · Fov 27", "POSE hug: hugs the pet, eyes closed, a nuzzle (happy)", "The piglet nuzzles back; the balloon bobs",
             "none", "Hearts pop", "PetGreet (existing, happy)",
             [*GREET_SITE, hero(.62, 1.02, .86, "hug", face="happy", look=-.6, wst="droop", bare=.4, flip=True), pet(.6, .8, .2, "piglet", air=True, bx=-1.3),
              E("hearts", x=.6, y=.42, n=6), E("frame", x=.6, y=.55, w=.98, h=.96, to={"w": .8, "h": .8}, v="push in"),
              bars(), topv(.3, .62, .55, .56, 50, GREET_MAP), snd("PetGreet (happy)", 0)]),
        beat("Money", 0.6, "Same two-shot", "50 mm · Fov 27", "Glances at the money and grins (look left)", "The piglet looks at it too",
             "+$12,480 counts up beside the player (coin icon, gold gradient, the existing 1.1 s cubic count-up), sliding in from the left",
             "none", "CoinGain (existing) ticks",
             [*GREET_SITE, hero(.62, 1.02, .86, "hug", face="grin", look=-1, wst="droop", bare=.4, flip=True), pet(.6, .8, .2, "piglet", air=True, bx=-1.3),
              E("fact", icon="coin", cf=0, ct=12480, pre="+$", x=-.2, to={"x": .06}, b=.35, e="out", y=.3, s=.085, c="gold", glow="#ffe066"),
              bars(), topv(.3, .62, .55, .56, 50, GREET_MAP), snd("CoinGain ticks", 0)]),
        beat("Distance", 0.5, "Same", "50 mm · Fov 27", "Nods to the pet: look how far we flew", "The piglet wiggles",
             "1,240 m counts up under it (wing icon, white to sky gradient)", "none", "TimingTick (existing) ×3",
             [*GREET_SITE, hero(.62, 1.02, .86, "hug", face="happy", look=-.8, wst="droop", bare=.4, **KNEEL, tilt=-8), pet(.6, .8, .2, "piglet", air=True, bx=-1.3),
              E("fact", icon="coin", v="+$12,480", x=.06, y=.3, s=.085, c="gold", glow="#ffe066"),
              E("fact", icon="wing", cf=0, ct=1240, suf=" m", x=-.2, to={"x": .06}, b=.35, e="out", y=.46, s=.07, c="sky", glow="#bff3ff"),
              bars(), topv(.3, .62, .55, .56, 50, GREET_MAP), snd("TimingTick ×3", 0)]),
        beat("New best!", 0.7, "Same; a small kick on the slam", "50 mm · Fov 27", "POSE fistPump with the pet tucked under one arm (grin)", "The piglet cheers with a little hop",
             "NEW BEST! tag slams onto the distance (only when it is one), with a gold burst", "Gold burst", "BannerSlam (existing) · Fanfare (existing, short)",
             [*GREET_SITE, hero(.64, 1.0, .84, "fistPump", face="grin", look=-.6, wst="droop", bare=.4), pet(.53, .82, .2, "piglet", air=True, hop=True),
              E("fact", icon="coin", v="+$12,480", x=.06, y=.3, s=.085, c="gold", glow="#ffe066"),
              E("fact", icon="wing", v="1,240 m", x=.06, y=.46, s=.07, c="sky", glow="#bff3ff"),
              E("chip", v="NEW BEST!", x=.34, y=.46, s=.055, c="pink", rot=-7, sc=2.2, al=0, to={"sc": 1, "al": 1}, b=.3, e="back"),
              E("burst", x=.34, y=.46, r=.22, c="#ffd23f", a=.25, b=.8, on=[.25, .8]), E("shake", amp=2, a=.25, b=.6, on=[.25, .6]),
              bars(), topv(.3, .62, .55, .56, 50, GREET_MAP), snd("BannerSlam + Fanfare", .25)]),
    ],
)

# ---- 9. tailwind home ----
B9 = dict(
    id="tailwind-home", file="v2-09-tailwind-home.html", step="4 client (CutsceneClient finishes with the tailwind instead of the cover fade)",
    name="9. Tailwind home (no dip to black)",
    trigger="Straight on from the summary",
    code="Plan step 4: src/client/CutsceneClient.luau (the tailwind replaces the 0.25 s cover fade; ReturnToHub happens under the wind wipe), src/client/Flight/WingMotion.luau (wings fluff back)",
    verdict="Answers the owner (cheap look): no dip to black. The freed jar's wind carries you and your pet home, and a wind wipe hides the teleport.",
    now="Today a plain 0.25 s dip to black and a teleport to the hub (v1-25).",
    plan="The uncorked jar's wind turns into a gentle tailwind that lifts the player and the pet up and out of frame. This replaces the dip to black and the teleport (the teleport now happens under a wind wipe). Plan length 2 s; this board keeps it.",
    beats=[
        beat("The tailwind", 0.6, "Medium wide at eye level; a slow orbit", "35 mm · Fov 38",
             "Looks at the jar, surprised, then smiles as the wind lifts the hair; the wings fluff back up (feathers regrow)",
             "The uncorked jar's wind curls out again, gentle and warm, and wraps round the player and the pet",
             "none", "A soft cyan-gold swirl; feather blocks pop back onto the wings", "WindLoop (existing, soft) · WingCrystal (existing) as the feathers regrow",
             [*WHISK_SITE, jar(.72, .92, .3, LEG, g=.4, crack=.85, cork="gone"),
              E("arrow", x=.72, y=.62, x2=.48, y2=.55, cv=.35, c="#bff3ff", lw=2), E("spout", x=.42, y=.98, h=.5, to={"h": .72}, w=.2, c="#bff3ff", al=.55),
              pet(.54, .8, .16, "piglet", air=True, flip=True),
              hero(.4, .96, .7, "stand", face="wide", look=1, wst="open", open=.35, bare=.7, to={"bare": 0}, on=[0, .5]),
              hero(.4, .96, .7, "stand", face="happy", look=.6, wst="open", open=.35, bare=0, on=[.5, 1]),
              bars(), topv(.4, .92, .5, .55, 35, WHISK_MAP), snd("WindLoop (soft)", 0), snd("WingCrystal", .3, 1)]),
        beat("Lift off", 0.7, "Tilts up with them as they rise out of the top of frame", "35 mm · Fov 38",
             "POSE hover: wings open, a happy wave down at the site (wave)", "BALLOON PIGLET floats up beside the player on the same wind",
             "none", "The swirl carries leaves and feather blocks up with them", "WingFlapBig (existing) · LaunchWhoosh (existing, soft)",
             [E("zbg", sea=.5, to={"sea": .9}), E("site", gy=.6, cols=[[.06, .5, 1], [.52, .34, 0], [.96, .44, 1]], to={"gy": 1.2}, e="in"),
              jar(.72, .92, .3, LEG, g=.3, crack=.85, cork="gone", to={"y": 1.5}, e="in"),
              E("spout", x=.42, y=1.0, h=.8, w=.2, c="#bff3ff", al=.5),
              hero(.4, .5, .6, "hover", face="happy", wst="open", flap=True, to={"y": -.3}, e="in", aR=[160, 0]),
              pet(.56, .62, .15, "piglet", air=True, flip=True, to={"y": -.1}, e="in"),
              E("bits", kind="cube", c=WING, dir="up", n=10, sz=.025, al=.8), E("cover", x=.42, y=.9, r=.5, grav=-30, n=18),
              bars(), topv(.4, .92, .45, .3, 35, WHISK_MAP, view="side"), snd("WingFlapBig", 0), snd("LaunchWhoosh (soft)", .3, 1)]),
        beat("Wind wipe, home", 0.7, "The swirl fills the frame (wind wipe), then unwinds on the hub: the player floats down onto the launch pad", "35 mm, then the hub camera",
             "POSE land: a soft two-foot landing on the pad, wings fold; the pet bobs down beside them", "none",
             "Letterbox bars slide out and the HUD slides back in (the money is already counted)", "The wind wipe hides the teleport (no black)",
             "Whirl (existing) for the wipe · LandingChime (existing) · MusicHub (existing) returns",
             [E("zbg", sea=.9, on=[0, .5]), E("bg", v="hub", on=[.5, 1]), E("pad", x=.5, y=.84, s=.5, on=[.5, 1]),
              hero(.5, .62, .5, "land", face="happy", wst="fold", kf={"y": [[.5, .62], [.85, .86], [1, .86]]}, on=[.5, 1]),
              pet(.64, .7, .13, "piglet", air=True, flip=True, kf={"y": [[.5, .5], [.9, .76], [1, .76]]}, on=[.5, 1]),
              E("wipe", cov=0, kf={"cov": [[0, 0], [.4, 1], [.6, 1], [1, 0]]}),
              E("bars", h=.09, to={"h": 0}, a=.75, b=1), topv(.5, .9, .5, .6, 35, [["P", .5, .6, PLAYER], ["pad", .5, .66, "#5ee6ff"]]),
              note("ReturnToHub runs while the wipe covers the frame"), snd("Whirl", 0), snd("LandingChime", .85, 1)]),
    ],
)

# ---- 10. repeat landings: the skip rules ----
SKIP = E("btn", v="SKIP", icon="skip", c="white", x=.87, y=.955, w=.16, h=.065, fs=.6, pulse=True, al=.95)
B10 = dict(
    id="repeat-landing", file="v2-10-repeat-landing.html", step="3 server (saved Landings count), 4 client (CutsceneClient skip rules; WakeReveal jumps to the pick or the reveal's end)",
    name="10. Repeat landings: skip rules (the pick never skips)",
    trigger="Every landing after the first 3 (a saved Landings count)",
    code="Plan step 3: a saved Landings count (src/server/Systems/PetGachaServer.luau settles the offer as today). Step 4: src/client/CutsceneClient.luau (skip sign and rules), src/client/Pets/WakeReveal.luau (jump to the pick, to the reveal's end, to home)",
    verdict="Answers the owner (too long when it repeats): after 3 landings one tap jumps to the pick, the pick itself (the only real choice) can never be skipped, and big reveals always play out.",
    now="Today the same ~32 s sequence plays on every landing for a Common; there is no landing count, so a returning player sees it in full each time.",
    plan="Full version for the first 3 landings. After that a skip tap during beats 1 to 4 jumps straight to the pick; after the pick, a skip tap jumps to the end of the reveal, then to home. Legendary and up are never cut short. Lengths here are illustrative. Owner (2026-12-19): the second skip never skips the whisk-away and its CALL BACK offer; they always play, then the skip sign returns and a third tap goes home.",
    beats=[
        beat("Landings 1 to 3: full", 1.2, "Any beat of the full version (here the gust)", "as each board",
             "As the full version", "As the full version", "No skip sign on the first 3 landings", "none", "as each board",
             [E("zbg", isl=False, clouds=2, dark=.42), E("aeolus", x=.3, y=.95, s=.18, mood="blow"), E("gust", x=.36, y=.62, x2=1.0, y2=.66, w=.25, n=10),
              hero(.72, .66, .5, "gustHit", face="ouch", look=-.6, wst="flail"), E("tl", hi=[0, 0]), bars(), note("the first 3 landings play in full (saved Landings count)")]),
        beat("Landing 4 on: skip sign", 0.8, "The gust again", "as board 1",
             "As the full version", "As the full version", "The SKIP sign sits on the bottom letterbox bar, right side (the existing skip sign, pulsing)", "none", "none",
             [E("zbg", isl=False, clouds=2, dark=.42), E("aeolus", x=.3, y=.95, s=.18, mood="blow"), E("gust", x=.36, y=.62, x2=1.0, y2=.66, w=.25, n=10),
              hero(.72, .66, .5, "gustHit", face="ouch", look=-.6, wst="flail"), E("tl", hi=[1, 0]), bars(), SKIP]),
        beat("Tap skip in beats 1 to 4", 0.8, "A wind wipe, then the pick framing", "board 1, then board 5",
             "Lands kneeling at the jars, ready", "The jars have already landed", "SKIP tapped; the wipe covers the jump", "Wind wipe (as the trip home)",
             "Whirl (existing)",
             [E("zbg", isl=False, clouds=2, dark=.42, on=[0, .5]), E("aeolus", x=.3, y=.95, s=.18, mood="blow", on=[0, .5]),
              hero(.72, .66, .5, "gustHit", face="ouch", look=-.6, wst="flail", on=[0, .5]),
              *[E(**el, on=[.5, 1]) for el in pick_site()], hero(.2, .97, .72, "pKneel", wst="tuck", on=[.5, 1]),
              *[jar(x, y, s, c, g=.45, shake=.3, on=[.5, 1]) for x, y, s, c in PICK_JARS],
              E("wipe", cov=0, kf={"cov": [[0, 0], [.35, 1], [.6, 1], [1, 0]]}), E("tl", hi=[1, 4], jump=[1, 0, 4, 0]),
              bars(on=[0, .5]), E(**SKIP, on=[0, .3]), E("cursor", x=.87, y=.955, touch=True, clicks=1, at=.05, on=[0, .4]), snd("Whirl", .1, row=3)]),
        beat("The pick: never skips", 1.2, "The pick framing", "28 mm · Fov 46",
             "Picks as in board 5", "Jars as in board 5",
             "No skip sign during the pick: a tap only picks. The pick can never be skipped; the 30 s fuse still runs", "none", "as board 5",
             [*pick_site(), hero(.21, .97, .72, "pKneel", face="squint", lean=20, wst="tuck"),
              *pick_jars({3: {"g": .45, "to": {"g": 1}, "b": .6, "hl": 1}}), pick_title(y=.32), E("tl", hi=[1, 4]),
              note("no skip sign here, ever")]),
        beat("Uncork, skip to the reveal's end", 0.9, "Two-shot; tap; the end frame of the reveal", "board 6",
             "Tugs, then (skipped) sits with the pet", "The pet out, its three facts in place", "SKIP returns after UNCORK; a tap jumps to the end frame of the reveal: the pet out and its three facts in place",
             "A quick wind wipe", "Whirl (existing, short)",
             [*uncork_bg(), jar(JX, .95, JS, T["common"], g=.6, shake=.5, on=[0, .45]), hero(HX, .97, .86, "pTug", face="strain", **GRIP, on=[0, .45]),
              jar(JX, .95, JS, T["common"], g=.3, crack=.45, cork="gone", on=[.45, 1]), pet(.68, .96, .2, "chick", flip=True, on=[.45, 1]),
              hero(.28, .99, .86, "sitUp", face="happy", look=1, wst="tuck", on=[.45, 1]),
              *[E(**el, on=[.45, 1]) for el in facts("SKY CHICK", "COMMON", "grey", 5, 3, dy=.08)],
              E("wipe", cov=0, kf={"cov": [[0, 0], [.3, .9], [.5, .9], [.75, 0]]}), E("tl", hi=[1, 5], jump=[1, 5, 5, 1]),
              bars(), E(**SKIP, on=[0, .3]), E("cursor", x=.87, y=.955, touch=True, clicks=1, at=.05, on=[0, .4])]),
        beat("Skip again: the whisk-away still plays", 1.4, "Front and low: the reach, then a wind wipe to the hub", "board 7, then board 9",
             "POSE reachUp after the flying pets, then lands on the pad with the pet",
             "The other jars burst and their pets ride the winds away, looking back (board 7, never skipped)",
             "A second tap after the reveal goes to the whisk-away, not home: no skip sign while CALL BACK sits by the hand. The sign returns once the pets are gone; a third tap goes home under the wind wipe",
             "Wind spirals, then the wind wipe", "Whirl (existing) · LandingChime (existing)",
             [*uncork_bg(), pet(.48, .5, .15, "piglet", air=True, flip=True, on=[0, .55]),
              hero(.3, .97, .7, "reachUp", face="yell", look=.4, up=1, wst="droop", bare=.6, on=[0, .55]),
              E("btn", v="CALL BACK", icon="robux", c="gold", x=.42, y=.6, w=.2, h=.075, on=[.08, .55]),
              E("bg", v="hub", on=[.6, 1]), E("pad", x=.5, y=.84, s=.5, on=[.6, 1]), hero(.5, .86, .5, "land", face="happy", wst="fold", on=[.6, 1]),
              pet(.64, .86, .12, "chick", flip=True, on=[.6, 1]),
              E("wipe", cov=0, kf={"cov": [[0, 0], [.5, 0], [.62, 1], [.72, 1], [.95, 0]]}), E("tl", hi=[1, 8], jump=[1, 7, 8, 1], on=[0, .6]),
              bars(), E(**SKIP, on=[.45, .6]), E("cursor", x=.87, y=.955, touch=True, clicks=1, at=.47, on=[.45, .6]),
              note("owner: the whisk-away and its CALL BACK offer always play; skip returns after")]),
        beat("Legendary and up: never cut short", 1.0, "The gold reveal (board 6c)", "board 6c",
             "Reacts as in board 6c", "The gold pillar plays out", "No skip sign during a Legendary-and-up reveal until its facts are in; it returns for the rest",
             "GoldPillar, GodRays", "as board 6c",
             [*uncork_bg(), E("dim", c="#2a1a00", al=.3), E("rays", x=JX, y=.55, r=.9, c="#ffe066", al=.28), E("beam", x=JX, y=.9, w=.16, c="#ffd23f", al=.85),
              jar(JX, .95, JS, LEG, g=1, crack=.85, cork="gone"), hero(.24, .99, .86, "recoil", face="awe", look=1, wst="tuck"),
              E("tl", hi=[1, 5], gold=True), bars(), note("Legendary and up: the skip sign stays hidden until the facts are in")]),
    ],
)

for _b in B10["beats"]:  # the skip strip sits on top of the letterbox bars and the wipes
    _b["draw"].sort(key=lambda el: el["t"] == "tl")
BOARDS = [B1, B2, B3, B4, B5, B6A, B6B, B6C, B7, B8, B9, B10]


def card(b, page, js):
    e = html.escape
    ctrl = v1.controls(b)
    ctrl["guides"] = {"type": "toggle", "label": "Guides: camera map, notes, sounds", "value": True}
    ctrl["zone"] = {"type": "select", "label": "Section (sky and site dressing)", "options": ZONE_NAMES, "value": ZONE_NAMES[0]}
    head = "<!--CONTROLS\n" + json.dumps(ctrl, indent=1) + "\n-->\n"
    spec = {"id": b["id"], "name": b["name"], "bg": "sky", "zone": ZONE_NAMES[0], "beats": b["beats"]}
    for key, val in {"NAME": e(b["name"]), "STATUS": e(b["status"]), "CLS": v1.STATUS[b["status"]], "TRIGGER": e(b["trigger"]),
                     "AREA": "After-fall remake (Aeolus' wind jars)", "CODE": e(b["code"]), "VERDICT": e(b["verdict"]), "NOW": e(b["now"]),
                     "PLAN": e(b["plan"]), "NOWTITLE": "OLD VERSION (WHAT THE OWNER DISLIKED)"}.items():
        page = page.replace("{{" + key + "}}", val)
    return head + page.replace("__SPEC__", json.dumps(spec).replace("</", "<\\/")).replace("__JS__", js)


def index_md():
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    lines = [
        "# After-fall remake storyboards (v2, plan 2026-12-19)",
        "",
        "Aeolus' wind jars: everything from the moment flight ends until the player is home. The owner's review gate: nothing",
        "is built in the game until these boards are OK. Play each card, retime any shot with its slider, switch Section to",
        "see the crash site's dressing per section, turn Guides off for a clean frame, and mark Needs edit on any beat.",
        "",
        "Plan: `C:\\Users\\kgsat\\.claude\\plans\\pure-doodling-codd-of-4e2deacc-cc07-47f9-87bf-d256e2344c67.md`. Rebuild the cards with",
        "`python tools/storyboard_v2.py` (it reuses the v1 engine in `tools/storyboard_cards.py`).",
        "",
        "| # | Board | Beat | What happens | Length | Plan step that builds it |",
        "|---|-------|------|--------------|--------|--------------------------|",
    ]
    for n, b in enumerate(BOARDS, 1):
        total = sum(x["d"] for x in b["beats"])
        length = {"pick": f"player's pace (example {total:.1f} s; 30 s fuse)", "repeat-landing": f"illustrative {total:.1f} s",
                  "whisk-away": f"{total - 1.7:.1f} s (+1.7 s if paid)"}.get(b["id"], f"{total:.1f} s")
        what = ", ".join(x["n"] for x in b["beats"])
        lines.append(f"| {b['file'].split('-')[1]} | `{b['file']}` | {cell(b['name'])} | {cell(what)} | {length} | {cell(b['step'])} |")
    lines += ["", "Timing changes against the plan: beat 1 runs 2.2 s instead of about 1.5 s (each story fact needs about 0.4 s to read);",
              "Epic (4.4 s) and Legendary with a fake-out (6.2 s) have no plan number, so these are the board's proposal.", ""]
    return "\n".join(lines)


def main():
    page, js = build_page()
    for b in BOARDS:
        b["status"] = STATUS
        b.setdefault("area", "After-fall remake")
    errors = v1.check(BOARDS)
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    paths = []
    for b in BOARDS:
        p = OUT / b["file"]
        p.write_text(card(b, page, js), encoding="utf-8")
        paths.append(p)
    (OUT / "v2-index.md").write_text(index_md(), encoding="utf-8")
    print(f"wrote {len(paths)} v2 cards + v2-index.md to {OUT.relative_to(v1.ROOT)}")
    if "--no-smoke" not in sys.argv and not v1.smoke(paths):
        sys.exit(1)


if __name__ == "__main__":
    main()
