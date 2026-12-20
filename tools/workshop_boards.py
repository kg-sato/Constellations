"""Wing Workshop storyboards (design 2026-12-19, plan Task 1, the owner's gate) -> review canvas cards.

Writes v2-01-workshop-screen.html .. v2-08-tailwind-and-locks.html and v2-index.md to qa/canvas/9-training/, where the
Canvas Studio server picks them up. It reuses the v1 storyboard engine (tools/storyboard_cards.py: page, animatic
player, beat sliders, node smoke run) and the after-fall renderers (tools/storyboard_v2.py: the blocky player with
poses and faces, TSR text and buttons, sound chips, the top-view camera map, Aeolus) and adds what the Workshop needs:
the 3D slab windows, stat cards, the effect track, the live frame onto the wing stand, the three wing families
(feather, jet, crystal) with the five Workshop effects, the forge station, the TRAIN popup and the Sky Tree's Tailwind.

The wing tiers (name, colours) come from src/shared/Config/WingsConfig.luau and each tier's family from the STYLE table
in src/client/Flight/WingMotion.luau, so the boards follow the game's config.

    python tools/workshop_boards.py            # write the cards and the index, check every CONTROLS header, smoke-run each card in node
    python tools/workshop_boards.py --no-smoke
"""
import html
import json
import re
import sys

import storyboard_cards as v1
import storyboard_v2 as v2

ROOT = v1.ROOT
OUT = ROOT / "qa" / "canvas" / "9-training"
STATUS = "PLAN Workshop"
v1.STATUS[STATUS] = "remade"
NEW = {"slab", "scard", "fxtrack", "wpill", "live", "stand", "forge", "rack", "tname", "offer", "skytree", "tcard", "wcard", "halo",
       "starring", "slines", "gclock", "phone", "callout", "span", "strike", "prompt"}
v1.TYPES |= NEW
v1.NEEDS.update({k: v1.XY for k in NEW - {"phone", "callout", "span"}})
v1.NEEDS["callout"] = ("x", "y", "x2", "y2")
v1.NEEDS["span"] = ("x", "y", "x2")
v1.NEEDS["phone"] = ("x", "y", "w", "h")
E, snd, topv, bars, note = v2.E, v2.snd, v2.topv, v2.bars, v2.note


def read_tiers():
    """WingsConfig's 12 tiers (name, speed, stamina, cost, colours) with WingMotion's STYLE family per tier."""
    src = (ROOT / "src" / "shared" / "Config" / "WingsConfig.luau").read_text(encoding="utf-8")
    style = (ROOT / "src" / "client" / "Flight" / "WingMotion.luau").read_text(encoding="utf-8")
    fams = re.findall(r'\{ kind = "(feather|jet|crystal)"', style.split("local STYLE", 1)[1])
    hexc = lambda m: "#%02x%02x%02x" % tuple(int(v) for v in m.split(","))
    tiers = []
    for m in re.finditer(r'\{ Tier = (\d+), Id = "\w+", Name = "([^"]+)", Speed = ([\d.e]+), StaminaSeconds = ([\d.]+), '
                         r'Cost = ([\d.e]+).*?Primary = c\(([\d, ]+)\), Secondary = c\(([\d, ]+)\), Trail = c\(([\d, ]+)\)', src):
        n = int(m[1])
        tiers.append({"n": n, "name": m[2], "speed": float(m[3]), "stam": float(m[4]), "cost": float(m[5]),
                      "fam": fams[n - 1], "c": [hexc(m[6]), hexc(m[7]), hexc(m[8])]})
    assert len(tiers) == 12 and len(fams) == 12 and [t["n"] for t in tiers] == list(range(1, 13)), "WingsConfig / STYLE changed"
    return tiers


TIERS = read_tiers()
FAM_TIERS = {f: [t for t in TIERS if t["fam"] == f] for f in ("feather", "jet", "crystal")}
OPT = lambda t: f"T{t['n']} {t['name']}"


JS_WS = r"""
// ---- Wing Workshop (design 2026-12-19): slab windows, stat cards, the effect track, the live frame, family wings and
// the five Workshop effects, the forge station, the TRAIN popup, the Sky Tree's Tailwind ----
GUIDE.callout = 1; GUIDE.span = 1;
const TIERS = SB.tiers || [];
function tierOf(n) {
  const i = clamp(Math.round(Number(n) || 6), 1, 12) - 1;
  return TIERS[i] || { n: i + 1, name: 'Galaxy Starlight Wings', fam: 'feather', c: ['#963cdc', '#ffc846', '#dc78ff'], speed: 250, stam: 15 };
}
['featherT', 'jetT', 'crystalT'].forEach((k) => { if (typeof P[k] !== 'string') P[k] = (SB.picks && SB.picks[k]) || 'T6'; });
function pickT(k) { return tierOf(parseInt(String(P[k] || '').replace(/^\D+/, ''), 10)); }
function wingOf(o) { return o.pick ? pickT(o.pick) : tierOf(o.tier); }
function fmtK(n) {
  n = Math.max(0, Number(n) || 0);
  for (const [v, s] of [[1e12, 'T'], [1e9, 'B'], [1e6, 'M'], [1e3, 'K']]) if (n >= v) { const q = n / v; return (q >= 100 ? String(Math.round(q)) : q.toFixed(1).replace(/\.0$/, '')) + s; }
  return String(Math.round(n));
}
const tw = (ctx, s, fs) => Number(ctx.measureText(s).width) || fs * String(s).length * 0.6;
const SLAB = { face: ['#B184FF', '#8B4CEF'], edge: '#2A0C66', wall: '#4F21A8', box: ['#A97EFF', '#8A55F2'], foot: '#5E2DC4', well: ['#5B2BBE', '#4A22A0'], track: '#35168A' };
const STAT = {
  size: { name: 'WING SIZE', pal: ['#fff3a0', '#ffc02e', '#a86400'], icon: 'ruler' },
  speed: { name: 'TOP SPEED', pal: ['#ffc6a6', '#ff6a2a', '#a8300a'], icon: 'speed' },
  glide: { name: 'GLIDE', pal: ['#dcfbff', '#3fd2ff', '#0f6f9a'], icon: 'clock' },
};
const STATS = ['size', 'speed', 'glide'];
const FXS = [['trail', 'TRAIL', 3, '#3fb6ff'], ['burst', 'BURST', 9, '#ff5fa2'], ['aura', 'AURA', 18, '#b77dff'], ['halo', 'HALO', 27, '#ffb21f'], ['plume', 'PLUMAGE', 36, '#ff8a3c']];
const FXAT = [0, 3, 9, 18, 27, 36], FXPOS = [0, 0.12, 0.34, 0.56, 0.78, 1];
function fxPos(L) { for (let i = 1; i < FXAT.length; i++) if (L <= FXAT[i]) return lerp(FXPOS[i - 1], FXPOS[i], (L - FXAT[i - 1]) / (FXAT[i] - FXAT[i - 1])); return 1; }
const GOLD = '#ffc428', MARB = ['#fbf8f1', '#d9d0bf'];

// ---- icons (added to the v2 icon() set) ----
function pathBolt(ctx, s) { ctx.beginPath(); ctx.moveTo(s * 0.12, -s * 0.5); ctx.lineTo(-s * 0.3, s * 0.08); ctx.lineTo(-s * 0.02, s * 0.08); ctx.lineTo(-s * 0.14, s * 0.5); ctx.lineTo(s * 0.32, -s * 0.1); ctx.lineTo(s * 0.04, -s * 0.1); ctx.closePath(); }
function featherGlyph(ctx, s, c, lwk) {
  ctx.save(); ctx.rotate(0.55);
  ctx.beginPath(); ctx.moveTo(0, -s * 0.5); ctx.quadraticCurveTo(s * 0.32, -s * 0.08, s * 0.06, s * 0.38); ctx.lineTo(-s * 0.04, s * 0.38); ctx.quadraticCurveTo(-s * 0.3, -s * 0.1, 0, -s * 0.5); ctx.closePath();
  ctx.fillStyle = c; ctx.fill(); ctx.lineWidth = Math.max(0.6, s * (lwk || 0.07)); ctx.strokeStyle = INK; ctx.stroke();
  ctx.beginPath(); ctx.moveTo(0, -s * 0.4); ctx.lineTo(0, s * 0.5); ctx.strokeStyle = 'rgba(20,22,28,.55)'; ctx.lineWidth = Math.max(0.5, s * 0.05); ctx.stroke();
  ctx.restore();
}
const WSI = {
  power: (ctx, s, t, lw) => { pathBolt(ctx, s); const g = ctx.createLinearGradient(0, -s / 2, 0, s / 2); g.addColorStop(0, '#fff6a0'); g.addColorStop(1, '#ffb21f'); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke(); },
  speed: (ctx, s, t, lw) => {
    ctx.lineCap = 'round';
    for (const [y, l] of [[-0.24, 0.5], [0, 0.72], [0.24, 0.5]]) { ctx.beginPath(); ctx.moveTo(-s * 0.5, y * s); ctx.lineTo(-s * 0.5 + l * s * 0.62, y * s); ctx.strokeStyle = INK; ctx.lineWidth = lw * 2.6; ctx.stroke(); ctx.strokeStyle = '#ffffff'; ctx.lineWidth = lw * 1.2; ctx.stroke(); }
    ctx.beginPath(); ctx.moveTo(s * 0.08, -s * 0.36); ctx.lineTo(s * 0.5, 0); ctx.lineTo(s * 0.08, s * 0.36); ctx.lineTo(s * 0.18, 0); ctx.closePath(); ctx.fillStyle = '#ff6a2a'; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke();
  },
  clock: (ctx, s, t, lw) => {
    ctx.fillStyle = '#dcfbff'; ell(ctx, 0, s * 0.06, s * 0.42, s * 0.42); ctx.fill(); ctx.lineWidth = lw * 1.2; ctx.strokeStyle = INK; ctx.stroke();
    box(ctx, -s * 0.09, -s * 0.52, s * 0.18, s * 0.13, '#3fd2ff', 1, lw * 0.8);
    ctx.beginPath(); ctx.moveTo(0, s * 0.06); ctx.lineTo(0, -s * 0.22); ctx.moveTo(0, s * 0.06); ctx.lineTo(s * 0.2, s * 0.14); ctx.strokeStyle = INK; ctx.lineWidth = lw * 1.1; ctx.stroke();
  },
  stamina: (ctx, s, t, lw) => { box(ctx, -s * 0.44, -s * 0.26, s * 0.8, s * 0.52, '#1f2a3a', s * 0.1, lw); box(ctx, s * 0.36, -s * 0.11, s * 0.09, s * 0.22, '#1f2a3a', 1, lw * 0.8); box(ctx, -s * 0.37, -s * 0.18, s * 0.52, s * 0.36, '#62d41c', s * 0.06, 0); },
  arm: (ctx, s, t, lw) => {
    seg(ctx, -s * 0.44, s * 0.24, s * 0.1, s * 0.24, s * 0.3, '#ffd23f', lw); seg(ctx, s * 0.1, s * 0.24, s * 0.16, -s * 0.2, s * 0.28, '#ffd23f', lw);
    box(ctx, -s * 0.02, -s * 0.52, s * 0.36, s * 0.32, '#ffd23f', s * 0.1, lw); ctx.fillStyle = '#fff6b0'; ell(ctx, -s * 0.12, s * 0.14, s * 0.14, s * 0.07); ctx.fill();
  },
  trail: (ctx, s, t, lw) => { ctx.lineCap = 'round'; for (const [d, w] of [[0, 2.6], [0.2, 1.6]]) { ctx.beginPath(); ctx.moveTo(-s * 0.46, s * (0.3 - d)); ctx.quadraticCurveTo(0, s * (0.36 - d), s * 0.44, -s * (0.36 + d * 0.3)); ctx.strokeStyle = '#ffffff'; ctx.lineWidth = lw * w; ctx.stroke(); } },
  burst: (ctx, s, t, lw) => { ctx.lineCap = 'round'; for (let i = 0; i < 6; i++) { const a = i * PI / 3 + 0.3; ctx.beginPath(); ctx.moveTo(Math.cos(a) * s * 0.2, Math.sin(a) * s * 0.2); ctx.lineTo(Math.cos(a) * s * 0.46, Math.sin(a) * s * 0.46); ctx.strokeStyle = '#ffffff'; ctx.lineWidth = lw * 2; ctx.stroke(); } ctx.fillStyle = '#ffffff'; ell(ctx, 0, 0, s * 0.12, s * 0.12); ctx.fill(); },
  aura: (ctx, s, t, lw) => { ctx.strokeStyle = '#ffffff'; ctx.lineWidth = lw * 1.6; ell(ctx, 0, 0, s * 0.42, s * 0.42); ctx.stroke(); ctx.fillStyle = '#ffffff'; for (const sd of [-1, 1]) { ctx.fillRect(sd * s * 0.08 - (sd < 0 ? s * 0.22 : 0), -s * 0.14, s * 0.22, s * 0.16); ctx.fillRect(sd * s * 0.1 - (sd < 0 ? s * 0.14 : 0), s * 0.04, s * 0.14, s * 0.12); } },
  halo: (ctx, s, t, lw) => { ctx.strokeStyle = '#ffffff'; ctx.lineWidth = lw * 2.2; ell(ctx, 0, 0, s * 0.44, s * 0.2); ctx.stroke(); ctx.fillStyle = '#ffffff'; star4(ctx, s * 0.3, -s * 0.22, s * 0.16, 0); },
  plume: (ctx, s, t, lw) => { featherGlyph(ctx, s * 0.95, '#fff6c8', 0.06); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = 'rgba(255,240,180,.5)'; ell(ctx, 0, 0, s * 0.5, s * 0.5); ctx.fill(); ctx.restore(); },
};

// ---- the three wing families, drawn in four modes: fill, ghost (the old size), edge (Mythic Plumage), shine (glide) ----
const FAMBIT = { feather: 'feather', jet: 'spark', crystal: 'shard' };
function paint(ctx, m, fill, i, n) {
  if (m.mode === 'fill') { ctx.fillStyle = fill; ctx.fill(); ctx.lineWidth = m.lw || 0.8; ctx.strokeStyle = INK; ctx.stroke(); }
  else if (m.mode === 'ghost') { ctx.setLineDash([2.2, 1.8]); ctx.lineWidth = 1; ctx.strokeStyle = 'rgba(255,255,255,.95)'; ctx.stroke(); ctx.setLineDash([]); }
  else if (m.mode === 'edge') { ctx.save(); ctx.shadowColor = m.c; ctx.shadowBlur = 7; ctx.lineWidth = 2.2; ctx.strokeStyle = hexA(m.c, 0.9); ctx.stroke(); ctx.lineWidth = 0.9; ctx.strokeStyle = '#ffffff'; ctx.stroke(); ctx.restore(); }
  else if (m.mode === 'shine') { const q = 1 - Math.abs(m.ph * (n + 1) - i - 0.5); if (q > 0) { ctx.fillStyle = 'rgba(255,255,255,' + (0.8 * q * m.k).toFixed(3) + ')'; ctx.fill(); } }
}
function featherSide(ctx, size, ang, wc, m) { // one feather wing in a frame at its root, x outward
  const L = size, fw = size * 0.19, lw = m.lw || 0.8, fore = clamp(0.32 + ang * 180 / PI / 40, 0.32, 1);
  ctx.save(); ctx.rotate(-ang);
  for (let i = 4; i >= 0; i--) { // primaries hang from the arm, longest at the tip, fanned outward
    const q = i / 4, len = size * (0.4 + 0.42 * q) * fore;
    ctx.save(); ctx.translate(L * (0.22 + 0.7 * q), size * 0.02); ctx.rotate(-(0.08 + 0.5 * q));
    rr(ctx, -fw / 2, 0, fw, len, fw * 0.48); paint(ctx, m, i % 2 ? wc[1] : shade(wc[1], -0.12), i, 6);
    ctx.restore();
  }
  // the arm: thick at the shoulder, a step at the wrist, a pointed tip
  ctx.beginPath(); ctx.moveTo(-size * 0.04, -size * 0.13); ctx.lineTo(L * 0.5, -size * 0.17); ctx.lineTo(L * 0.98, -size * 0.1); ctx.lineTo(L * 1.06, -size * 0.02);
  ctx.lineTo(L * 0.94, size * 0.07); ctx.lineTo(L * 0.5, size * 0.13); ctx.lineTo(-size * 0.04, size * 0.15); ctx.closePath();
  paint(ctx, m, wc[0], 5, 6);
  if (m.mode === 'fill') { // coverts: a lighter (or gold) scalloped row along the arm, a highlight on its top
    for (let i = 0; i < 4; i++) { rr(ctx, L * (0.1 + 0.22 * i) - fw * 0.5, size * 0.02, fw, size * 0.16, fw * 0.45); ctx.fillStyle = m.cov || mixHex(wc[0], '#ffffff', 0.3); ctx.fill(); ctx.lineWidth = lw * 0.8; ctx.strokeStyle = INK; ctx.stroke(); }
    ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fillRect(L * 0.05, -size * 0.12, L * 0.6, size * 0.05);
  }
  ctx.restore();
}
function featherW(ctx, cx, cy, size, ang, wc, m) {
  for (const side of [-1, 1]) { ctx.save(); ctx.translate(cx, cy); ctx.scale(side, 1); featherSide(ctx, size, ang, wc, m); ctx.restore(); }
}
function jetW(ctx, cx, cy, size, ang, wc, m, t) {
  for (const side of [-1, 1]) {
    const s = size; ctx.save(); ctx.translate(cx, cy); ctx.scale(side, 1); ctx.rotate(-ang * 0.75);
    ctx.beginPath(); ctx.moveTo(s * 0.06, -s * 0.1); ctx.lineTo(s * 0.6, -s * 0.2); ctx.lineTo(s * 0.98, -s * 0.31); ctx.lineTo(s * 1.03, -s * 0.21); ctx.lineTo(s * 0.86, s * 0.02); ctx.lineTo(s * 0.36, s * 0.14); ctx.lineTo(s * 0.06, s * 0.12); ctx.closePath();
    if (m.mode === 'shine') { const g = ctx.createLinearGradient(0, 0, s, 0), p = clamp(m.ph * 1.3 - 0.15, 0, 1); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(clamp(p - 0.12), 'rgba(255,255,255,0)'); g.addColorStop(p, 'rgba(255,255,255,' + (0.85 * m.k).toFixed(3) + ')'); g.addColorStop(clamp(p + 0.12), 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(255,255,255,0)'); ctx.fillStyle = g; ctx.fill(); }
    else paint(ctx, m, wc[0], 0, 1);
    if (m.mode === 'fill') {
      ctx.beginPath(); ctx.moveTo(s * 0.12, -s * 0.06); ctx.lineTo(s * 0.92, -s * 0.27); ctx.strokeStyle = wc[1]; ctx.lineWidth = Math.max(1, s * 0.06); ctx.stroke();
      box(ctx, s * 0.3, s * 0.02, s * 0.22, s * 0.12, shade(wc[0], -0.25), s * 0.04, 0.8);
      const fl = s * 0.24 * (0.8 + 0.2 * Math.sin(t * 31)); ctx.save(); ctx.globalCompositeOperation = 'lighter';
      ctx.fillStyle = hexA(wc[2], 0.85); ctx.beginPath(); ctx.moveTo(s * 0.34, s * 0.15); ctx.lineTo(s * 0.41, s * 0.15 + fl); ctx.lineTo(s * 0.48, s * 0.15); ctx.closePath(); ctx.fill(); ctx.restore();
    }
    ctx.restore();
  }
}
function crystalW(ctx, cx, cy, size, ang, wc, m, t) {
  const br = 1 + 0.04 * Math.sin(t * 2.2);
  for (const side of [-1, 1]) for (let j = 2; j >= 0; j--) {
    const L = size * [1.04, 0.84, 0.62][j] * br, w = size * [0.22, 0.19, 0.16][j];
    ctx.save(); ctx.translate(cx, cy); ctx.scale(side, 1); ctx.rotate(-ang + j * 0.42 - 0.08);
    ctx.beginPath(); ctx.moveTo(size * 0.05, 0); ctx.lineTo(L * 0.4, -w / 2); ctx.lineTo(L, 0); ctx.lineTo(L * 0.42, w / 2); ctx.closePath();
    if (m.mode === 'fill') { const g = ctx.createLinearGradient(0, -w / 2, 0, w / 2); g.addColorStop(0, mixHex(j === 1 ? wc[1] : wc[0], '#ffffff', 0.45)); g.addColorStop(1, j === 1 ? wc[1] : wc[0]); paint(ctx, m, g, 0, 1); ctx.beginPath(); ctx.moveTo(size * 0.1, 0); ctx.lineTo(L * 0.96, 0); ctx.strokeStyle = 'rgba(255,255,255,.6)'; ctx.lineWidth = 0.7; ctx.stroke(); }
    else paint(ctx, m, null, 2 - j, 3);
    ctx.restore();
  }
}
function foldW(ctx, cx, cy, size, wc, fam, m) {
  for (const side of [-1, 1]) {
    ctx.save(); ctx.translate(cx + side * size * 0.2, cy); ctx.scale(side, 1); ctx.rotate(0.12);
    const w = size * 0.2, top = -size * 0.42, bot = size * 0.5;
    if (fam === 'crystal') {
      for (const [dx, k] of [[0.05, 1], [-0.05, 0.75]]) { ctx.beginPath(); ctx.moveTo(dx * size, top * k); ctx.lineTo(dx * size + w * 0.55, 0); ctx.lineTo(dx * size, bot * k); ctx.lineTo(dx * size - w * 0.4, 0); ctx.closePath(); paint(ctx, m, k === 1 ? wc[0] : wc[1], 0, 1); }
    } else {
      ctx.beginPath(); ctx.moveTo(0, top); ctx.quadraticCurveTo(w, top * 0.6, w * 0.7, 0); ctx.lineTo(w * 0.35, bot); ctx.lineTo(-w * 0.35, bot * 0.8); ctx.quadraticCurveTo(-w * 0.55, 0, 0, top); ctx.closePath();
      paint(ctx, m, wc[0], 0, 1);
      if (m.mode === 'fill') {
        if (fam === 'jet') { ctx.beginPath(); ctx.moveTo(0, top * 0.8); ctx.lineTo(w * 0.4, bot * 0.7); ctx.strokeStyle = wc[1]; ctx.lineWidth = Math.max(1, w * 0.25); ctx.stroke(); }
        else for (let i = 0; i < 3; i++) { rr(ctx, -w * 0.3 + i * w * 0.22, bot * 0.2 + i * size * 0.04, w * 0.3, bot * 0.75 - i * size * 0.05, w * 0.14); ctx.fillStyle = i % 2 ? wc[1] : shade(wc[1], -0.12); ctx.fill(); ctx.lineWidth = 0.7; ctx.strokeStyle = INK; ctx.stroke(); }
      }
    }
    ctx.restore();
  }
}
function famWings(ctx, cx, cy, size0, open, t, o) {
  let size = size0;
  const tr = wingOf(o), fam = tr.fam, wc = tr.c, tc = wc[2], fx = o.fx || [], on = (k) => fx.indexOf(k) >= 0, kk = o.fxk == null ? 1 : clamp(o.fxk, 0, 2), base = ctx.globalAlpha;
  const fb = o.flap ? (fam === 'feather' ? Math.sin(t * 9) * 0.35 : fam === 'jet' ? Math.sin(t * 5) * 0.06 : Math.sin(t * 2.2) * 0.08) : 0;
  const ang = (-55 + 100 * clamp(open + fb, -0.2, 1.2)) * PI / 180;
  const fold = open < 0.12;
  const draw = (m, sz) => fold ? foldW(ctx, cx, cy, sz, wc, fam, m) : fam === 'jet' ? jetW(ctx, cx, cy, sz, ang, wc, m, t) : fam === 'crystal' ? crystalW(ctx, cx, cy, sz, ang, wc, m, t) : featherW(ctx, cx, cy, sz, ang, wc, m, t);
  const tips = [-1, 1].map((s) => [s, cx + s * Math.cos(ang) * size * 0.92, cy - Math.sin(ang) * size * 0.92 + size * 0.14]);
  if (on('aura') && kk > 0) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; const ay = cy - size * 0.18, pul = 0.85 + 0.15 * Math.sin(t * 3);
    const g = ctx.createRadialGradient(cx, ay, size * 0.1, cx, ay, size * 1.45); g.addColorStop(0, hexA(tc, 0.55 * kk * pul)); g.addColorStop(0.6, hexA(tc, 0.22 * kk * pul)); g.addColorStop(1, hexA(tc, 0));
    ctx.fillStyle = g; ell(ctx, cx, ay, size * 1.5, size * 1.0); ctx.fill();
    for (let j = 0; j < 7; j++) { const a = t * 0.9 + j * PI * 2 / 7; ctx.globalAlpha = base * 0.7 * kk; ctx.fillStyle = '#ffffff'; star4(ctx, cx + Math.cos(a) * size * 1.12, ay + Math.sin(a) * size * 0.68, 1.4 + Math.sin(t * 5 + j) * 0.6, 0); }
    ctx.restore();
  }
  if (o.own && !fold) for (const [s, x0, y0] of tips) { ctx.save(); ctx.globalAlpha = base * 0.8; ctx.strokeStyle = tc; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.quadraticCurveTo(x0 + s * size * 0.1, y0 + size * 0.7, x0 + s * size * 0.04, y0 + size * 1.5); ctx.stroke(); ctx.restore(); }
  if (on('trail') && kk > 0 && !fold) for (const [s, x0, y0] of tips) {
    const len = size * 1.3, wd = size * 0.16, x1 = x0 + s * size * 0.24, y1 = y0 + len * 0.5, x2 = x0 + s * size * 0.1 + Math.sin(t * 3 + s) * size * 0.05, y2 = y0 + len;
    ctx.save(); const g = ctx.createLinearGradient(x0, y0, x2, y2); g.addColorStop(0, hexA(tc, 0.85 * Math.min(1, kk))); g.addColorStop(1, hexA(tc, 0));
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x0 - wd / 2, y0); ctx.quadraticCurveTo(x1 - wd / 2, y1, x2, y2); ctx.quadraticCurveTo(x1 + wd / 2, y1, x0 + wd / 2, y0); ctx.closePath(); ctx.fill();
    for (let j = 0; j < 5; j++) { const q = (t * 0.9 + j / 5) % 1, a = 1 - q; ctx.globalAlpha = base * a * Math.min(1, kk); bit(ctx, FAMBIT[fam], a * a * x0 + 2 * a * q * x1 + q * q * x2 + Math.sin(t * 4 + j) * 2, a * a * y0 + 2 * a * q * y1 + q * q * y2, size * 0.08 * (1 - q * 0.4), t * 3 + j, j % 2 ? '#ffffff' : tc); }
    ctx.restore();
  }
  if (o.gws) { ctx.save(); ctx.globalAlpha = base * (o.gal == null ? 0.9 : clamp(o.gal)); draw({ mode: 'ghost' }, size * o.gws / (o.ws || 0.7)); ctx.restore(); }
  draw({ mode: 'fill', lw: Math.max(0.7, size * 0.02) }, size);
  if (on('plume') && kk > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = base * Math.min(1, kk) * (0.75 + 0.25 * Math.sin(t * 4)); draw({ mode: 'edge', c: tc }, size); ctx.restore(); }
  if (o.shim) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; draw({ mode: 'shine', k: clamp(o.shim), ph: (t * 1.4) % 1 }, size); ctx.restore(); }
  if (on('burst') && kk > 0 && !fold) {
    const bk = o.bk != null ? clamp(o.bk) : (o.flap ? (t * 9 / (2 * PI) + 0.25) % 1 : (t * 0.9) % 1);
    ctx.save();
    for (const s of [-1, 1]) for (let j = 0; j < 10; j++) {
      const a = (s > 0 ? 0 : PI) + s * (-0.9 + 1.6 * rnd(j + 3)), d = size * (0.5 + 0.7 * rnd(j + 11)) * EASE.out(bk), mx = cx + s * Math.cos(ang) * size * 0.5, my = cy - Math.sin(ang) * size * 0.5;
      ctx.globalAlpha = base * (1 - bk * bk) * Math.min(1, kk); bit(ctx, FAMBIT[fam], mx + Math.cos(a) * d, my + Math.sin(a) * d * 0.8 + size * 0.5 * bk * bk, size * 0.12, t * 4 + j, j % 3 ? tc : '#ffffff');
    }
    ctx.restore();
  }
}

// ---- slab UI: the window's 3D slab (violet face, light top bevel, dark edge, deeper wall under it), boxes, wells ----
function slabBox(ctx, x, y, w, h, o) {
  o = o || {};
  const d = (o.depth == null ? 0.02 : o.depth) * H, r = o.r == null ? Math.min(w, h) * 0.06 : o.r, f = o.face || SLAB.face, lw = o.lw || 1.3, edge = o.edge || SLAB.edge;
  if (o.shadow !== false) { ctx.save(); ctx.globalAlpha *= 0.32; ctx.fillStyle = '#05060c'; rr(ctx, x + d * 0.4, y + d * 1.9, w, h, r); ctx.fill(); ctx.restore(); }
  if (d > 0.2) { rr(ctx, x, y + d, w, h, r); ctx.fillStyle = o.wall || SLAB.wall; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = edge; ctx.stroke(); }
  const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, f[0]); g.addColorStop(1, f[1]);
  rr(ctx, x, y, w, h, r); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = edge; ctx.stroke();
  ctx.save(); rr(ctx, x, y, w, h, r); ctx.clip();
  const lg = ctx.createLinearGradient(0, y, 0, y + Math.min(h, 40)); lg.addColorStop(0, 'rgba(255,255,255,.75)'); lg.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.strokeStyle = lg; ctx.lineWidth = Math.max(1.3, Math.min(w, h) * 0.03); rr(ctx, x + 0.6, y + 0.6, w - 1.2, h - 1.2, r); ctx.stroke(); ctx.restore();
}
function wellIn(ctx, x, y, w, h, r) {
  rr(ctx, x, y, w, h, r); const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, SLAB.well[1]); g.addColorStop(1, SLAB.well[0]); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = 1; ctx.strokeStyle = SLAB.edge; ctx.stroke();
  ctx.save(); rr(ctx, x, y, w, h, r); ctx.clip(); ctx.fillStyle = 'rgba(0,0,0,.28)'; ctx.fillRect(x, y, w, Math.max(1.5, h * 0.1)); ctx.restore();
}
function place(ctx, o) { // the usual element frame: alpha, position, turn, scale
  const sc = o.sc == null ? 1 : o.sc; ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x * W, o.y * H); ctx.rotate((o.rot || 0) * PI / 180); ctx.scale(Math.max(0.01, sc), Math.max(0.01, sc));
  return ctx.globalAlpha;
}
R.slab = (ctx, o) => {
  const w = (o.w || 0.6) * W, h = (o.h || 0.6) * H; if (w < 1 || h < 1) return;
  place(ctx, o); slabBox(ctx, -w / 2, -h / 2, w, h, { depth: o.depth, face: o.f ? [o.f, o.f2 || shade(o.f, -0.15)] : null, wall: o.wall, r: o.r == null ? null : o.r * H });
};
function arrowR(ctx, x, y, s, c) { ctx.beginPath(); ctx.moveTo(x - s * 0.5, y - s * 0.55); ctx.lineTo(x + s * 0.5, y); ctx.lineTo(x - s * 0.5, y + s * 0.55); ctx.closePath(); ctx.fillStyle = c || '#9dff3c'; ctx.fill(); ctx.lineWidth = Math.max(0.6, s * 0.18); ctx.strokeStyle = INK; ctx.stroke(); }
function nowNext(ctx, a, b, y, fs, c2, maxW) { // "now > next", centred; shrinks to fit maxW
  ctx.font = '900 ' + fs + 'px ' + FONT; let wa = tw(ctx, a, fs), wb = tw(ctx, b, fs), gap = fs * 1.3, tot = wa + gap + wb;
  if (maxW && tot > maxW) { const k = maxW / tot; fs *= k; wa *= k; wb *= k; gap *= k; tot = maxW; }
  tsrText(ctx, a, -tot / 2, y, fs, '#ffffff', '#e8ddff', null, 'left'); arrowR(ctx, -tot / 2 + wa + gap / 2, y, fs * 0.62, c2);
  tsrText(ctx, b, -tot / 2 + wa + gap, y, fs, c2 || '#d8ff6a', c2 || '#62d41c', null, 'left');
}
function gbtn(ctx, x, y, w, h, pal, v, fs, press) { // a glossy button with a lip, its centre at x, y
  const lip = h * 0.16, r = h * 0.3, lw = Math.max(1, h * 0.07), sy = (press || 0) * lip;
  rr(ctx, x - w / 2, y - h / 2 + lip, w, h, r); ctx.fillStyle = pal[2]; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke();
  const g = ctx.createLinearGradient(0, y - h / 2 + sy, 0, y + h / 2 + sy); g.addColorStop(0, pal[0]); g.addColorStop(1, pal[1]);
  rr(ctx, x - w / 2, y - h / 2 + sy, w, h, r); ctx.fillStyle = g; ctx.fill(); ctx.stroke();
  rr(ctx, x - w / 2 + h * 0.14, y - h / 2 + h * 0.1 + sy, w - h * 0.28, h * 0.3, r * 0.7); ctx.fillStyle = 'rgba(255,255,255,.4)'; ctx.fill();
  if (v) tsrText(ctx, v, x, y + sy, fs || h * 0.5, '#ffffff', '#f0f0f0');
}

// ---- the stat card: name band, icon, level and pips (lit, open up to the tier's cap, locked above), now > next,
// cost and UPGRADE, or LOCKED UNTIL TIER N at the cap ----
R.scard = (ctx, o, t) => {
  const w = (o.w || 0.2) * W, h = (o.h || 0.45) * H, st = STAT[o.stat] || STAT.size; if (w < 1 || h < 1) return;
  const base = place(ctx, o), x0 = -w / 2, y0 = -h / 2, lw = Math.max(0.9, h * 0.012), cap = o.cap == null ? 6 : o.cap, lv = o.lv == null ? 3 : Math.round(o.lv), locked = lv >= cap && cap < 12;
  if (o.hov) { ctx.save(); ctx.shadowColor = '#ffffff'; ctx.shadowBlur = 12 * clamp(o.hov); rr(ctx, x0, y0, w, h, w * 0.08); ctx.strokeStyle = 'rgba(255,255,255,' + (0.9 * clamp(o.hov)).toFixed(3) + ')'; ctx.lineWidth = 2.2; ctx.stroke(); ctx.restore(); }
  slabBox(ctx, x0, y0, w, h, { face: SLAB.box, wall: SLAB.foot, depth: 0.014, r: w * 0.08, lw, shadow: false });
  const hb = h * 0.13;
  ctx.save(); rr(ctx, x0, y0, w, h, w * 0.08); ctx.clip();
  const hg = ctx.createLinearGradient(0, y0, 0, y0 + hb); hg.addColorStop(0, st.pal[0]); hg.addColorStop(1, st.pal[1]); ctx.fillStyle = hg; ctx.fillRect(x0, y0, w, hb);
  ctx.strokeStyle = 'rgba(255,255,255,.22)'; ctx.lineWidth = 2; for (let sx = x0 - hb; sx < x0 + w; sx += 7) { ctx.beginPath(); ctx.moveTo(sx, y0 + hb); ctx.lineTo(sx + hb, y0); ctx.stroke(); }
  ctx.fillStyle = st.pal[2]; ctx.fillRect(x0, y0 + hb - lw, w, lw); ctx.restore();
  rr(ctx, x0, y0, w, h, w * 0.08); ctx.strokeStyle = SLAB.edge; ctx.lineWidth = lw; ctx.stroke();
  tsrText(ctx, st.name, 0, y0 + hb * 0.53, Math.min(hb * 0.66, w * 0.135), '#ffffff', '#f2f2f2');
  const iw = h * 0.15, iy = y0 + h * 0.165; wellIn(ctx, -iw * 0.8, iy, iw * 1.6, iw, iw * 0.22);
  icon(ctx, st.icon, 0, iy + iw / 2, iw * (st.icon === 'ruler' ? 0.82 : 0.78), t);
  tsrText(ctx, 'LV ' + lv + ' / ' + cap, 0, y0 + h * 0.395, h * 0.068, '#ffffff', '#e6ddff');
  const py = y0 + h * 0.44, pw = w * 0.86, n = 12, gap = pw * 0.014, pwd = (pw - gap * (n - 1)) / n, ph = h * 0.045, gl = clamp(o.glow || 0);
  for (let i = 0; i < n; i++) {
    const px = -pw / 2 + i * (pwd + gap); rr(ctx, px, py, pwd, ph, pwd * 0.3);
    ctx.fillStyle = i < lv ? st.pal[1] : i < cap ? '#2f1478' : '#1c0c48'; ctx.fill(); ctx.lineWidth = 0.6; ctx.strokeStyle = SLAB.edge; ctx.stroke();
    if (i >= cap) { ctx.fillStyle = 'rgba(255,255,255,.22)'; ctx.fillRect(px + pwd * 0.3, py + ph * 0.4, pwd * 0.4, ph * 0.3); }
    if (i === lv - 1 && gl > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.shadowColor = st.pal[0]; ctx.shadowBlur = 10 * gl; rr(ctx, px - 1, py - 1, pwd + 2, ph + 2, pwd * 0.4); ctx.fillStyle = 'rgba(255,255,255,' + (0.8 * gl).toFixed(3) + ')'; ctx.fill(); ctx.restore(); }
    if (i === lv && o.pulse && !locked) { ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,' + (0.5 + 0.5 * Math.sin(t * 10)).toFixed(3) + ')'; ctx.lineWidth = 1; rr(ctx, px - 0.8, py - 0.8, pwd + 1.6, ph + 1.6, pwd * 0.4); ctx.stroke(); ctx.restore(); }
  }
  const vy = y0 + h * 0.56;
  if (locked) tsrText(ctx, o.now || '', 0, vy, h * 0.075, '#ffffff', '#e8ddff');
  else nowNext(ctx, o.now || '', o.next || '', vy, h * 0.075, st.pal[0], w * 0.9);
  if (o.sub) tsrText(ctx, o.sub, 0, y0 + h * 0.638, Math.min(h * 0.054, w * 0.078), '#e9dcff', '#d4c2ff');
  const by = y0 + h * 0.865, bh = h * 0.14, bw = w * 0.84;
  if (locked) {
    rr(ctx, -bw / 2, by - bh * 0.62 - h * 0.06, bw, bh * 1.2 + h * 0.06, bh * 0.3); ctx.fillStyle = '#2b1b5e'; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = SLAB.edge; ctx.stroke();
    icon(ctx, 'lock', -bw / 2 + bh * 0.55, by - bh * 0.1, bh * 0.85, t);
    tsrText(ctx, 'LOCKED UNTIL', bh * 0.32, by - bh * 0.42, bh * 0.3, '#d8ccff', '#b9a6ff');
    tsrText(ctx, o.lockT || ('TIER ' + (cap + 1)), bh * 0.32, by + bh * 0.08, bh * 0.44, '#fff08a', '#ffb21f');
  } else {
    const cfs = h * 0.064, cy = y0 + h * 0.725; ctx.font = '900 ' + cfs + 'px ' + FONT;
    const cwid = tw(ctx, o.cost || '', cfs), isz = cfs * 1.35, tot = isz + cfs * 0.3 + cwid;
    icon(ctx, 'power', -tot / 2 + isz / 2, cy, isz, t); tsrText(ctx, o.cost || '', -tot / 2 + isz + cfs * 0.3, cy + 0.3, cfs, '#fff08a', '#ffb21f', null, 'left');
    gbtn(ctx, 0, by + bh * 0.04, bw, bh * 0.92, o.poor ? PAL.grey : PAL.lime, 'UPGRADE', bh * 0.46, o.press);
  }
};

// ---- the effect track: five medallions at 3 / 9 / 18 / 27 / 36 total levels, the fill, ON / OFF toggles ----
R.fxtrack = (ctx, o, t) => {
  const w = (o.w || 0.6) * W, h = (o.h || 0.15) * H; if (w < 1 || h < 1) return;
  place(ctx, o); const x0 = -w / 2, y0 = -h / 2, total = o.total == null ? 8 : o.total, off = o.off || [];
  wellIn(ctx, x0, y0, w, h, h * 0.25);
  const lab = h * 1.75; tsrText(ctx, 'EFFECTS', x0 + h * 0.22, -h * 0.16, h * 0.2, '#ffffff', '#efe6ff', null, 'left');
  tsrText(ctx, Math.floor(total) + ' / 36', x0 + h * 0.22, h * 0.15, h * 0.2, '#fff08a', '#ffb21f', null, 'left');
  const lx0 = x0 + lab + h * 0.2, lx1 = x0 + w - h * 0.42, ly = -h * 0.08, f = fxPos(total);
  rr(ctx, lx0, ly - h * 0.055, lx1 - lx0, h * 0.11, h * 0.05); ctx.fillStyle = SLAB.track; ctx.fill(); ctx.lineWidth = 0.8; ctx.strokeStyle = SLAB.edge; ctx.stroke();
  if (f > 0) { const g = ctx.createLinearGradient(0, ly - h * 0.05, 0, ly + h * 0.05); g.addColorStop(0, '#fff08a'); g.addColorStop(1, '#ffb21f'); rr(ctx, lx0, ly - h * 0.055, (lx1 - lx0) * f, h * 0.11, h * 0.05); ctx.fillStyle = g; ctx.fill(); }
  FXS.forEach(([k, name, at, c], i) => {
    const mx = lx0 + (lx1 - lx0) * FXPOS[i + 1], un = total >= at && o.pend !== i, isOff = off.indexOf(i) >= 0, pop = o.pop === i ? clamp(o.popk == null ? 1 : o.popk) : 0;
    const mr = h * 0.26 * (1 + 0.45 * Math.sin(pop * PI));
    if (pop > 0) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createRadialGradient(mx, ly, 1, mx, ly, mr * 3); g.addColorStop(0, hexA(c, 0.8 * (1 - pop * 0.5))); g.addColorStop(1, hexA(c, 0)); ctx.fillStyle = g; ell(ctx, mx, ly, mr * 3, mr * 3); ctx.fill(); ctx.restore(); }
    ctx.fillStyle = un ? (isOff ? '#6b5a99' : c) : '#3a2a6a'; ell(ctx, mx, ly, mr, mr); ctx.fill(); ctx.lineWidth = 1.1; ctx.strokeStyle = INK; ctx.stroke();
    if (o.pend === i) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.shadowColor = c; ctx.shadowBlur = 10; ctx.strokeStyle = hexA(c, 0.6 + 0.4 * Math.sin(t * 9)); ctx.lineWidth = 1.6; ell(ctx, mx, ly, mr * 1.2, mr * 1.2); ctx.stroke(); ctx.restore(); }
    if (un) { ctx.save(); ctx.globalAlpha *= isOff ? 0.5 : 1; icon(ctx, k, mx, ly, mr * 1.25, t); ctx.restore(); } else icon(ctx, 'lock', mx, ly + mr * 0.05, mr * 1.1, t);
    tsrText(ctx, un ? name : name + ' ' + at, mx, ly + mr + h * 0.16, h * 0.15, un ? '#ffffff' : '#bfb2e6', un ? '#f2ecff' : '#9c8dce');
    if (un) { const pw = h * 0.42, ph = h * 0.2, px = mx + mr * 0.7, pyy = ly - mr * 0.95; rr(ctx, px - pw / 2, pyy - ph / 2, pw, ph, ph / 2); ctx.fillStyle = isOff ? '#59606b' : '#3fbf2a'; ctx.fill(); ctx.lineWidth = 0.8; ctx.strokeStyle = INK; ctx.stroke(); tsrText(ctx, isOff ? 'OFF' : 'ON', px, pyy + 0.2, ph * 0.62, '#ffffff', '#f0f0f0'); }
    else if (o.next === i) tsrText(ctx, o.nextV || '1 MORE', mx, ly - mr - h * 0.1, h * 0.15, '#d8ff6a', '#62d41c');
  });
};

// ---- the Wing Power balance pill ----
R.wpill = (ctx, o, t) => {
  let v = o.v || ''; if (o.cf != null) v = fmtK(o.cf + (o.ct - o.cf) * o.u);
  const fs = (o.s || 0.05) * H; place(ctx, o); ctx.font = '900 ' + fs + 'px ' + FONT;
  const w = tw(ctx, v, fs) + fs * 3.4, h = fs * 1.75;
  rr(ctx, -w / 2, -h / 2 + h * 0.12, w, h, h / 2); ctx.fillStyle = SLAB.edge; ctx.fill();
  rr(ctx, -w / 2, -h / 2, w, h, h / 2); const g = ctx.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, '#6a3be0'); g.addColorStop(1, '#4a22a8'); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = Math.max(1, fs * 0.12); ctx.strokeStyle = INK; ctx.stroke();
  ctx.fillStyle = '#2a1460'; ell(ctx, -w / 2 + h * 0.5, 0, h * 0.42, h * 0.42); ctx.fill(); icon(ctx, 'power', -w / 2 + h * 0.5, 0, h * 0.7, t);
  tsrText(ctx, v, -w / 2 + h * 1.05, 0.5, fs, '#fff6b0', '#ffc02e', null, 'left');
  if (o.lab) tsrText(ctx, o.lab, w / 2 + fs * 0.4, 0.5, fs * 0.6, '#ffffff', '#e6ddff', null, 'left');
};

// ---- the wing stand: a plinth in the pen's colour, a gold T, your wings at the trained size with your effects ----
function standAt(ctx, x, y, k, o, t, tint) {
  const lw = Math.max(0.7, k * 0.11);
  box(ctx, x - 1.5 * k, y - 1.0 * k, 3 * k, 1.0 * k, tint || '#ff7ab8', 0.25 * k, lw);
  box(ctx, x - 1.7 * k, y - 1.3 * k, 3.4 * k, 0.4 * k, GOLD, 0.12 * k, lw);
  box(ctx, x - 0.22 * k, y - 5.3 * k, 0.44 * k, 4.1 * k, GOLD, 0.15 * k, lw);
  box(ctx, x - 1.0 * k, y - 5.5 * k, 2.0 * k, 0.42 * k, GOLD, 0.15 * k, lw);
  const ws = o.sws == null ? 1.075 : o.sws;
  famWings(ctx, x, y - 5.1 * k, 2.7 * k * ws, o.sopen == null ? 0.95 : o.sopen, t, { tier: o.tier, pick: o.pick, fx: o.stfx || [], flap: o.sflap, bk: o.sbk, shim: o.sshim, fxk: o.fxk, gws: o.sgws ? o.sgws * 0.7 / ws : 0, ws: 0.7 });
}
R.stand = (ctx, o, t) => { ctx.globalAlpha = o.al == null ? 1 : clamp(o.al); standAt(ctx, o.x * W, o.y * H, (o.s || 0.5) * H / 18, o, t, o.tint); };

// ---- the live frame: the window's right card is a hole onto the real wing stand (particles don't render in a
// ViewportFrame), with the player beside it, acting ----
R.live = (ctx, o, t) => {
  const w = (o.w || 0.25) * W, h = (o.h || 0.7) * H; if (w < 1 || h < 1) return;
  const base = place(ctx, o), x0 = -w / 2, y0 = -h / 2, r = w * 0.09, d = 0.02 * H;
  ctx.save(); ctx.globalAlpha = base * 0.32; ctx.fillStyle = '#05060c'; rr(ctx, x0 + d * 0.4, y0 + d * 1.9, w, h, r); ctx.fill(); ctx.restore();
  rr(ctx, x0, y0 + d, w, h, r); ctx.fillStyle = SLAB.wall; ctx.fill(); ctx.lineWidth = 1.4; ctx.strokeStyle = SLAB.edge; ctx.stroke();
  ctx.save(); rr(ctx, x0, y0, w, h, r); ctx.clip();
  const g = ctx.createLinearGradient(0, y0, 0, y0 + h); g.addColorStop(0, '#43aaf6'); g.addColorStop(0.75, '#d8f2ff'); ctx.fillStyle = g; ctx.fillRect(x0, y0, w, h);
  cloud(ctx, x0 + w * 0.3 + Math.sin(t * 0.2) * 4, y0 + h * 0.14, w * 0.5, 'rgba(255,255,255,.9)');
  const gy = y0 + h * 0.8, gg = ctx.createLinearGradient(0, gy, 0, y0 + h); gg.addColorStop(0, '#7dd85f'); gg.addColorStop(1, '#4fb045'); ctx.fillStyle = gg; ctx.fillRect(x0, gy, w, y0 + h - gy);
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; const fg = ctx.createRadialGradient(x0, gy - h * 0.25, 1, x0, gy - h * 0.25, w * 0.7); fg.addColorStop(0, 'rgba(143,240,255,.45)'); fg.addColorStop(1, 'rgba(143,240,255,0)'); ctx.fillStyle = fg; ctx.fillRect(x0, y0, w, h); ctx.restore();
  const k = h / 15.5;
  standAt(ctx, x0 + w * 0.66, gy + 0.4 * k, k, { tier: o.tier, pick: o.pick, sws: o.sws, stfx: o.fx, sflap: o.flap, sshim: o.shim, sbk: o.bk, sgws: o.sgws }, t, o.tint);
  if (o.hero !== false) R.hero(ctx, { x: (x0 + w * 0.24) / W, y: (gy + 1) / H, s: o.hs || 0.27, pose: o.pose || 'stand', face: o.face, look: o.look == null ? 0.7 : o.look, up: o.up, tilt: o.tilt, wings: '#963cdc', tier: o.tier, wst: o.wst || 'fold', aL: o.aL, aR: o.aR, hop: o.hop, al: base }, t);
  ctx.restore();
  ctx.globalAlpha = base;
  rr(ctx, x0, y0, w, h, r); ctx.lineWidth = Math.max(3.4, w * 0.055); ctx.strokeStyle = SLAB.face[1]; ctx.stroke(); ctx.lineWidth = 1.4; ctx.strokeStyle = SLAB.edge; ctx.stroke();
  rr(ctx, x0 + w * 0.035, y0 + w * 0.035, w * 0.93, h - w * 0.07, r * 0.8); ctx.lineWidth = 1; ctx.strokeStyle = SLAB.edge; ctx.stroke();
  if (o.ping) { ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,' + (0.4 + 0.6 * Math.abs(Math.sin(t * 5))).toFixed(3) + ')'; ctx.lineWidth = 2; rr(ctx, x0 - 2, y0 - 2, w + 4, h + 4, r + 2); ctx.stroke(); ctx.restore(); }
  const fs = Math.max(4.6, h * 0.045); ctx.font = '900 ' + fs + 'px ' + FONT;
  const lw0 = tw(ctx, 'LIVE', fs) + fs * 2; rr(ctx, x0 + w * 0.08, y0 + w * 0.08, lw0, fs * 1.6, fs * 0.8); ctx.fillStyle = 'rgba(16,10,40,.78)'; ctx.fill();
  ctx.fillStyle = '#ff3b3b'; ell(ctx, x0 + w * 0.08 + fs * 0.75, y0 + w * 0.08 + fs * 0.8, fs * 0.32, fs * 0.32); ctx.fill();
  tsrText(ctx, 'LIVE', x0 + w * 0.08 + fs * 1.3, y0 + w * 0.08 + fs * 0.85, fs, '#ffffff', '#ffffff', null, 'left');
  const tr = wingOf(o), cap1 = (o.cap1 || tr.name).toUpperCase(), cap2 = o.cap2 || ('SIZE \u00d7' + (o.sws == null ? 1.075 : o.sws).toFixed(3).replace(/0$/, ''));
  rr(ctx, x0 + w * 0.06, y0 + h - h * 0.15, w * 0.88, h * 0.12, h * 0.04); ctx.fillStyle = 'rgba(16,10,40,.78)'; ctx.fill();
  tsrText(ctx, cap1, 0, y0 + h - h * 0.115, Math.min(h * 0.038, w * 0.06), '#ffffff', '#e6ddff');
  tsrText(ctx, cap2, 0, y0 + h - h * 0.065, Math.min(h * 0.04, w * 0.062), '#fff08a', '#ffb21f');
};

// ---- the Wing Workshop station: the forge 6.4 studs behind the vent (WorldConfig.Train.Rig) with its chimney, the
// gold bracket that holds the glowing feather 14 studs over the vent, the crown's five stars, three quill gauges and
// the wing stand. x, y = the vent's centre on the floor; s: 18 studs = s of the panel's height ----
const ZX = 0.45, ZY = 0.3;
function quill(ctx, x, y, hgt, ang, pal, lv, cap, lw, t, flash) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
  const w = hgt * 0.22;
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(-w, -hgt * 0.45, -w * 0.15, -hgt); ctx.quadraticCurveTo(w * 0.95, -hgt * 0.55, 0, 0); ctx.closePath();
  const g = ctx.createLinearGradient(-w, 0, w, 0); g.addColorStop(0, mixHex(pal[1], '#ffffff', 0.35)); g.addColorStop(1, pal[2]);
  ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke();
  ctx.beginPath(); ctx.moveTo(0, hgt * 0.06); ctx.quadraticCurveTo(-w * 0.1, -hgt * 0.5, -w * 0.15, -hgt * 0.97); ctx.strokeStyle = '#fff8e0'; ctx.lineWidth = lw * 0.9; ctx.stroke();
  for (let i = 0; i < 12; i++) {
    const q = 0.12 + i * 0.07, px = -w * 0.1 * q * 1.5, py = -hgt * q, r = Math.max(0.8, hgt * 0.027), on = i < lv, open = i < cap, f = flash && i === lv - 1 ? flash : 0;
    ctx.save(); if (on) { ctx.shadowColor = pal[0]; ctx.shadowBlur = 4 + 10 * f; }
    ctx.fillStyle = on ? '#ffffff' : open ? '#3a2a6a' : '#1a1430'; ell(ctx, px, py, r * (1 + f * 0.8), r * (1 + f * 0.8)); ctx.fill(); ctx.restore();
    ctx.lineWidth = 0.5; ctx.strokeStyle = INK; ell(ctx, px, py, r, r); ctx.stroke();
  }
  ctx.restore();
}
function vent(ctx, x, y, k, lw, t, tint, glowC, fan) {
  const oct = (r, dy) => { ctx.beginPath(); for (let i = 0; i < 8; i++) { const a = (i + 0.5) / 8 * PI * 2; ctx.lineTo(x + Math.cos(a) * r * k, y + dy + Math.sin(a) * r * k * 0.36); } ctx.closePath(); };
  oct(3.9, 0.4 * k); ctx.fillStyle = '#b07a00'; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke();
  oct(3.9, 0); ctx.fillStyle = GOLD; ctx.fill(); ctx.stroke();
  oct(3.42, 0); ctx.fillStyle = tint; ctx.fill(); ctx.stroke();
  oct(3.0, 0); ctx.fillStyle = '#1c2250'; ctx.fill();
  ctx.save(); oct(2.95, 0); ctx.clip();
  const sp = t * (fan || 3);
  for (let i = 0; i < 4; i++) { const a = sp + i * PI / 2; ctx.fillStyle = 'rgba(150,205,255,.55)'; ctx.beginPath(); ctx.ellipse(x + Math.cos(a) * 1.15 * k, y + Math.sin(a) * 0.42 * k, 1.25 * k, 0.3 * k, a * 0.36, 0, PI * 2); ctx.fill(); }
  const gg = ctx.createRadialGradient(x, y, 1, x, y, 3 * k); gg.addColorStop(0, hexA(glowC, 0.65)); gg.addColorStop(1, hexA(glowC, 0)); ctx.fillStyle = gg; ctx.fillRect(x - 3 * k, y - 1.3 * k, 6 * k, 2.6 * k);
  for (let i = -2; i <= 2; i++) { ctx.fillStyle = '#d4dbee'; ctx.fillRect(x - 2.95 * k, y + i * 0.42 * k - 0.1 * k, 5.9 * k, 0.2 * k); }
  ctx.restore();
  oct(3.0, 0); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke();
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; oct(3.2, 0); ctx.strokeStyle = hexA(glowC, 0.75); ctx.lineWidth = Math.max(1, 0.2 * k); ctx.stroke(); ctx.restore();
}
function rack(ctx, gx, gy, k, lw, o, t) { // GaugeWingSize, GaugeTopSpeed, GaugeGlide: three quills in a gold rack, a pip a level
  const lv = o.g || [3, 3, 2], cap = o.cap == null ? 6 : o.cap;
  STATS.forEach((st, i) => quill(ctx, gx + (i - 1) * 1.1 * k, gy - 1.0 * k, 5.4 * k, (i - 1) * 0.17, STAT[st].pal, lv[i], cap, lw, t, o.gi === i ? clamp(o.gfl || 0) : 0));
  box(ctx, gx - 2.1 * k, gy - 1.35 * k, 4.2 * k, 1.35 * k, GOLD, 0.3 * k, lw); ctx.fillStyle = 'rgba(255,255,255,.45)'; ctx.fillRect(gx - 1.9 * k, gy - 1.25 * k, 3.8 * k, 0.2 * k);
}
R.rack = (ctx, o, t) => { const k = (o.s || 0.6) * H / 18; ctx.globalAlpha = o.al == null ? 1 : clamp(o.al); rack(ctx, o.x * W, o.y * H, k, Math.max(0.7, k * 0.11), o, t); };
R.forge = (ctx, o, t) => {
  const k = (o.s || 0.6) * H / 18, ox = o.x * W, oy = o.y * H, lw = Math.max(0.7, k * 0.11), glowC = o.glow || '#8ff0ff', tint = o.tint || '#ff7ab8', gl = clamp(o.gl == null ? 0.55 : o.gl, 0, 1.6);
  const at = (sx, sy, z) => [ox + (sx + z * ZX) * k, oy - (sy + z * ZY) * k];
  const base = o.al == null ? 1 : clamp(o.al); ctx.globalAlpha = base;
  const [fx, fy] = at(0, 0, 6.4), bob = Math.sin(t * 2) * 0.12 * k;  // the forge stands where the mast stood
  // the marble wings: spread up from the kiln's shoulders, gold coverts (the station's silhouette)
  for (const side of [-1, 1]) { ctx.save(); ctx.translate(fx + side * 2.2 * k, fy - 6.3 * k); ctx.scale(side, 1); featherSide(ctx, 5.4 * k, 0.62, [MARB[0], '#ece4d4'], { mode: 'fill', lw, cov: GOLD }); ctx.restore(); }
  // chimney: 7 to 13.4 studs, tapering, three gold bands
  const cb = fy - 7 * k, ct = fy - 13.4 * k;
  ctx.beginPath(); ctx.moveTo(fx - 1.25 * k, cb); ctx.lineTo(fx - 0.9 * k, ct); ctx.lineTo(fx + 0.9 * k, ct); ctx.lineTo(fx + 1.25 * k, cb); ctx.closePath();
  let g = ctx.createLinearGradient(fx - 1.25 * k, 0, fx + 1.25 * k, 0); g.addColorStop(0, MARB[0]); g.addColorStop(1, MARB[1]); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke();
  for (const q of [0.25, 0.6]) { const y = cb + (ct - cb) * q, hw = lerp(1.25, 0.9, q) * k; box(ctx, fx - hw - 0.12 * k, y - 0.25 * k, 2 * hw + 0.24 * k, 0.5 * k, GOLD, 0.15 * k, lw); }
  // the crown and its five crest stars on gold spokes (TrainTowerStar1Glow .. 5)
  const crY = ct - 0.35 * k, lit = o.lit == null ? 2 : o.lit;
  for (let i = 0; i < 5; i++) {
    const a = PI * (1.12 + i * 0.19), sx = fx + Math.cos(a) * 2.1 * k, sy = crY - 0.6 * k + Math.sin(a) * 1.55 * k, on = i < lit;
    ctx.strokeStyle = INK; ctx.lineWidth = lw * 3; ctx.beginPath(); ctx.moveTo(fx + Math.cos(a) * 0.9 * k, crY - 0.5 * k); ctx.lineTo(sx, sy); ctx.stroke(); ctx.strokeStyle = GOLD; ctx.lineWidth = lw * 1.6; ctx.stroke();
    ctx.save(); if (on) { ctx.shadowColor = '#ffe066'; ctx.shadowBlur = 9; } ctx.fillStyle = on ? '#ffe45a' : '#34405f'; star5(ctx, sx, sy, 0.72 * k); ctx.fill(); ctx.restore();
    ctx.lineWidth = lw * 0.8; ctx.strokeStyle = INK; star5(ctx, sx, sy, 0.72 * k); ctx.stroke();
  }
  box(ctx, fx - 1.35 * k, crY - 0.75 * k, 2.7 * k, 1.1 * k, GOLD, 0.3 * k, lw);
  // the plinth, the kiln with its hearth (TrainTowerGlow), the gold cornice
  box(ctx, fx - 4.8 * k, fy - 1.2 * k, 9.6 * k, 1.2 * k, MARB[1], 0.3 * k, lw); ctx.fillStyle = GOLD; ctx.fillRect(fx - 4.8 * k + lw, fy - 1.22 * k, 9.6 * k - 2 * lw, 0.24 * k);
  const bx0 = fx - 3.2 * k, by0 = fy - 7.2 * k;
  g = ctx.createLinearGradient(0, by0, 0, fy - 1.2 * k); g.addColorStop(0, MARB[0]); g.addColorStop(1, MARB[1]);
  rr(ctx, bx0, by0, 6.4 * k, 6 * k, 0.8 * k); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke();
  ctx.strokeStyle = 'rgba(80,70,60,.18)'; ctx.lineWidth = Math.max(0.5, lw * 0.6);
  for (let r = 1; r < 4; r++) { const y = by0 + r * 1.5 * k; ctx.beginPath(); ctx.moveTo(bx0 + 0.3 * k, y); ctx.lineTo(bx0 + 6.1 * k, y); ctx.stroke(); }
  box(ctx, bx0 - 0.35 * k, by0 - 0.25 * k, 7.1 * k, 0.75 * k, GOLD, 0.25 * k, lw);
  const hx = fx, hy = fy - 1.2 * k, hw = 1.65 * k, hh = 3.4 * k;
  const arch = () => { ctx.beginPath(); ctx.moveTo(hx - hw, hy); ctx.lineTo(hx - hw, hy - hh + hw); ctx.arc(hx, hy - hh + hw, hw, PI, 0); ctx.lineTo(hx + hw, hy); ctx.closePath(); };
  arch(); ctx.fillStyle = '#1c1430'; ctx.fill();
  ctx.save(); arch(); ctx.clip();
  const fl = ctx.createLinearGradient(0, hy, 0, hy - hh); fl.addColorStop(0, hexA(glowC, 0.95 * Math.min(1, gl))); fl.addColorStop(1, hexA(glowC, 0.08)); ctx.fillStyle = fl; ctx.fillRect(hx - hw, hy - hh, hw * 2, hh);
  for (let i = 0; i < 5; i++) {
    const fxx = hx - hw * 0.8 + i * hw * 0.4, fh = hh * (0.3 + 0.35 * gl) * (0.7 + 0.3 * Math.sin(t * 9 + i * 1.7));
    ctx.globalAlpha = base * 0.85; ctx.fillStyle = i % 2 ? '#ffffff' : glowC; ctx.beginPath(); ctx.moveTo(fxx - hw * 0.22, hy); ctx.quadraticCurveTo(fxx, hy - fh * 1.2, fxx + hw * 0.05, hy - fh); ctx.quadraticCurveTo(fxx + hw * 0.1, hy - fh * 0.4, fxx + hw * 0.22, hy); ctx.closePath(); ctx.fill();
  }
  ctx.restore(); ctx.globalAlpha = base;
  arch(); ctx.lineWidth = lw * 2.2; ctx.strokeStyle = GOLD; ctx.stroke(); arch(); ctx.lineWidth = lw * 0.7; ctx.strokeStyle = INK; ctx.stroke();
  if (gl > 0.05 && !o.mini) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const sg = ctx.createRadialGradient(hx, hy - hh * 0.4, 1, hx, hy - hh * 0.4, hh * 1.7); sg.addColorStop(0, hexA(glowC, 0.32 * Math.min(1.3, gl))); sg.addColorStop(1, hexA(glowC, 0)); ctx.fillStyle = sg; ctx.fillRect(hx - hh * 1.7, hy - hh * 2.1, hh * 3.4, hh * 2.6); ctx.restore(); }
  ctx.save(); ctx.translate(hx, hy - hh - 0.2 * k); box(ctx, -0.6 * k, -0.62 * k, 1.2 * k, 1.05 * k, GOLD, 0.22 * k, lw); featherGlyph(ctx, 0.9 * k, '#ffffff'); ctx.restore();
  // the gold bracket from the chimney over the vent; the glowing feather (TrainTowerPrize) hangs from its curl, 14 studs up
  const [px, py] = at(0, 14, 0), ax0 = fx - 0.95 * k, ay0 = fy - 12.3 * k, hx2 = px, hy2 = py - 1.65 * k;
  ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(ax0, ay0); ctx.quadraticCurveTo((ax0 + hx2) / 2, hy2 - 1.2 * k, hx2, hy2);
  ctx.arc(hx2 - 0.35 * k, hy2, 0.35 * k, 0, PI * 1.3, false);
  ctx.strokeStyle = INK; ctx.lineWidth = 0.55 * k + lw * 2.2; ctx.stroke(); ctx.strokeStyle = GOLD; ctx.lineWidth = 0.55 * k; ctx.stroke();
  ctx.strokeStyle = '#b07a00'; ctx.lineWidth = Math.max(0.6, 0.12 * k); ctx.beginPath(); ctx.moveTo(px, hy2); ctx.lineTo(px, py - 1.0 * k + bob); ctx.stroke();
  const fs = 1 + clamp(o.flash || 0) * 0.45, spin = Math.cos(t * 1.6);
  ctx.save(); ctx.translate(px, py + bob);
  if (!o.mini) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const pg = ctx.createRadialGradient(0, 0, 1, 0, 0, 2.4 * k * fs); pg.addColorStop(0, hexA(glowC, 0.55 + 0.4 * clamp(o.flash || 0))); pg.addColorStop(1, hexA(glowC, 0)); ctx.fillStyle = pg; ell(ctx, 0, 0, 2.4 * k * fs, 2.4 * k * fs); ctx.fill(); ctx.restore(); }
  ctx.scale(fs * (0.4 + 0.6 * Math.abs(spin)), fs);
  ctx.fillStyle = GOLD; star5(ctx, 0, 0, 1.3 * k); ctx.fill(); ctx.lineWidth = lw; ctx.strokeStyle = INK; ctx.stroke();
  ctx.fillStyle = '#2a1460'; star5(ctx, 0, 0, 0.9 * k); ctx.fill();
  featherGlyph(ctx, 1.35 * k, '#ffffff'); ctx.restore();
  // the gauges (GaugeWingSize, GaugeTopSpeed, GaugeGlide): three quills in a gold rack, one pip a level
  if (o.gauge !== false) { const [gx, gy] = at(-5.8, 0, 3.0); rack(ctx, gx, gy, k, lw, o, t); }
  if (o.stand !== false) { const [sx, sy] = at(6.6, 0, 1.6); standAt(ctx, sx, sy, k, o, t, tint); }
  vent(ctx, ox, oy, k, lw, t, tint, glowC, o.fan);
  if (o.sign) { // the station sign (WorldBuilder/Plots): its face reads WING WORKSHOP
    const [sx, sy] = at(-12, 0, 6);
    for (const d of [-1, 1]) box(ctx, sx + d * 1.6 * k - 0.25 * k, sy - 6.5 * k, 0.5 * k, 6.5 * k, MARB[0], 0.1 * k, lw);
    box(ctx, sx - 2.4 * k, sy - 6.2 * k, 4.8 * k, 3.4 * k, GOLD, 0.3 * k, lw); box(ctx, sx - 2.1 * k, sy - 5.9 * k, 4.2 * k, 2.8 * k, shade(tint, -0.2), 0.2 * k, lw);
    tsrText(ctx, 'WING', sx, sy - 5.05 * k, 0.95 * k, '#ffffff', '#f0f0f0'); tsrText(ctx, 'WORKSHOP', sx, sy - 3.95 * k, 0.8 * k, '#ffffff', '#f0f0f0');
  }
};

// ---- the TRAIN offer card (OfferCard "TRAIN YOUR WINGS!"): the tile shows the station model turning, outlined like
// the menu pets; o.icon = today's card with the icon ----
R.offer = (ctx, o, t) => {
  const w = (o.w || 0.62) * W, h = (o.h || 0.36) * H; if (w < 1 || h < 1) return;
  const base = place(ctx, o), x0 = -w / 2, y0 = -h / 2, pad = h * 0.06, hh = h * 0.25;
  slabBox(ctx, x0, y0, w, h, { face: SLAB.box, depth: 0.016, r: h * 0.1 });
  tsrText(ctx, 'TRAIN YOUR WINGS!', x0 + pad * 1.4, y0 + hh * 0.56, hh * 0.58, '#fff3b0', '#ffb21f', '#ffd56a', 'left');
  rr(ctx, -w * 0.25, y0 + h * 0.012, w * 0.5, h * 0.024, h * 0.012); ctx.fillStyle = '#ffc02e'; ctx.fill();
  const xs = hh * 0.82; gbtn(ctx, x0 + w - xs / 2 - pad * 0.4, y0 + hh * 0.5, xs, xs, PAL.red, 'X', xs * 0.55);
  const bodyTop = y0 + hh + pad, bodyH = h - hh - pad * 2.4, tx = x0 + pad, ts = bodyH;
  rr(ctx, tx, bodyTop, ts, ts, ts * 0.16); const tg = ctx.createLinearGradient(0, bodyTop, 0, bodyTop + ts); tg.addColorStop(0, '#FFE79A'); tg.addColorStop(1, '#F0A83A'); ctx.fillStyle = tg; ctx.fill();
  ctx.save(); rr(ctx, tx, bodyTop, ts, ts, ts * 0.16); ctx.clip(); ctx.translate(tx + ts / 2, bodyTop + ts / 2); ctx.rotate(t * 0.42); ctx.fillStyle = 'rgba(255,255,255,.2)';
  for (let i = 0; i < 12; i++) { ctx.rotate(PI / 6); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-ts * 0.07, -ts); ctx.lineTo(ts * 0.07, -ts); ctx.closePath(); ctx.fill(); }
  ctx.restore();
  if (o.icon) icon(ctx, 'arm', tx + ts / 2, bodyTop + ts / 2, ts * 0.72, t);
  else {
    ctx.save(); rr(ctx, tx, bodyTop, ts, ts, ts * 0.16); ctx.clip();
    ctx.fillStyle = 'rgba(40,20,10,.25)'; ell(ctx, tx + ts / 2, bodyTop + ts * 0.86, ts * 0.38, ts * 0.06); ctx.fill();
    const turn = Math.cos(t * (o.spin || 1.1)), mk = ts / 25, SS = 4, off = document.createElement('canvas');
    off.width = Math.ceil(ts * SS); off.height = Math.ceil(ts * SS); const oc = off.getContext('2d');
    oc.scale(SS, SS); oc.translate(ts / 2, ts * 0.86); oc.scale((0.18 + 0.82 * Math.abs(turn)) * (turn < 0 ? -1 : 1), 1); oc.translate(-1.9 * mk, 0);
    R.forge(oc, { x: 0, y: 0, s: mk * 18 / H, mini: 1, lit: 3, g: [4, 3, 2], gl: 0.8, tier: 6, sws: 1.1, stfx: ['trail'] }, t);
    ctx.filter = 'drop-shadow(1px 0 0 #14161c) drop-shadow(-1px 0 0 #14161c) drop-shadow(0 1px 0 #14161c) drop-shadow(0 -1px 0 #14161c) drop-shadow(0 2px 1.5px rgba(40,20,10,.45))';
    ctx.drawImage(off, tx, bodyTop, ts, ts); ctx.filter = 'none'; ctx.restore(); ctx.globalAlpha = base;
  }
  rr(ctx, tx, bodyTop, ts, ts, ts * 0.16); ctx.lineWidth = 1.4; ctx.strokeStyle = INK; ctx.stroke();
  const bh = h * 0.19, x1 = x0 + pad * 2.4 + ts, x2 = x0 + w - pad * 1.2, textH = bodyH - bh, goW = Math.min(bh * 2.7, (x2 - x1) * 0.58);
  tsrText(ctx, 'TRAIN AT YOUR PEN FOR', x1, bodyTop + textH * 0.18, textH * 0.24, '#e8e8f4', '#c8cbe0', null, 'left');
  tsrText(ctx, o.v || '+312 POWER/S', x1, bodyTop + textH * 0.66, textH * 0.42, '#fff3b0', '#ffc02e', null, 'left');
  tsrText(ctx, 'FREE!', x1, bodyTop + bodyH - bh / 2, bh * 0.56, '#d8ff6a', '#62d41c', null, 'left');
  gbtn(ctx, x2 - goW / 2, bodyTop + bodyH - bh / 2, goW, bh, PAL.lime, 'TRAIN', bh * 0.5, o.press);
  rr(ctx, -w * 0.47, y0 + h - pad * 0.95, w * 0.94 * clamp(o.time == null ? 0.7 : o.time), pad * 0.6, pad * 0.3); ctx.fillStyle = '#ffc02e'; ctx.fill();
  if (o.cursor) { const cx = x2 - goW / 2 + bh * 0.3, cy = bodyTop + bodyH - bh * 0.2; ctx.fillStyle = 'rgba(255,255,255,.9)'; ell(ctx, cx, cy, 4, 4); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 1; ctx.stroke(); }
};

// ---- the Sky Tree (SkyTreeScreen): the radial tree; o.rn 0..1 relabels the Wings branch TRAINING -> TAILWIND ----
R.skytree = (ctx, o, t) => {
  const w = (o.w || 0.66) * W, h = (o.h || 0.76) * H; place(ctx, o); const x0 = -w / 2, y0 = -h / 2;
  slabBox(ctx, x0, y0, w, h, { depth: 0.02 });
  const cx = 0, cy = h * 0.25, rn = clamp(o.rn == null ? 1 : o.rn), hl = o.hl || '';
  const BR = [['tail', '#2f8cff', 0, -0.55, '3/15', 'arm'], ['income', '#3cc85a', -0.32, -0.27, '2/15', 'coin'], ['space', '#3cc85a', -0.36, 0.05, '0/1', 'star'], ['luck', '#a05aff', 0.3, -0.27, '1/13', 'star'], ['bag', '#a05aff', 0.34, 0.05, '1/5', 'heart']];
  const tile = h * 0.15;
  BR.forEach(([key, c, fx2, fy2, n], i) => {
    const tx = fx2 * w, ty = cy + fy2 * h, tx2 = tx + (tx - cx) * 0.45, ty2 = ty + (ty - cy) * 0.45 - (key === 'tail' ? h * 0.02 : 0);
    ctx.lineCap = 'round'; ctx.strokeStyle = INK; ctx.lineWidth = tile * 0.26; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(tx, ty); ctx.lineTo(tx2, ty2); ctx.stroke();
    ctx.strokeStyle = c; ctx.lineWidth = tile * 0.16; ctx.stroke();
    for (let j = 1; j <= 3; j++) { const q = j / 3.4, dx = tx + (tx2 - tx) * q, dy = ty + (ty2 - ty) * q, lt = key === 'tail' && j === 1; ctx.fillStyle = lt ? '#ffffff' : '#d9d2f2'; ell(ctx, dx, dy, tile * 0.17, tile * 0.17); ctx.fill(); ctx.lineWidth = 1; ctx.strokeStyle = INK; ctx.stroke(); }
  });
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; const sg = ctx.createRadialGradient(cx, cy, 1, cx, cy, tile * 1.4); sg.addColorStop(0, 'rgba(255,240,150,.7)'); sg.addColorStop(1, 'rgba(255,240,150,0)'); ctx.fillStyle = sg; ell(ctx, cx, cy, tile * 1.4, tile * 1.4); ctx.fill(); ctx.restore();
  ctx.fillStyle = '#ffd23f'; ell(ctx, cx, cy, tile * 0.62, tile * 0.62); ctx.fill(); ctx.lineWidth = 1.4; ctx.strokeStyle = INK; ctx.stroke(); tsrText(ctx, '7/49', cx, cy + tile * 0.05, tile * 0.3, '#ffffff', '#fff3c0');
  BR.forEach(([key, c, fx2, fy2, n, ic]) => {
    const tx = fx2 * w, ty = cy + fy2 * h, on = hl === key;
    if (on) { ctx.save(); ctx.shadowColor = '#ffffff'; ctx.shadowBlur = 10; rr(ctx, tx - tile * 0.6, ty - tile * 0.6, tile * 1.2, tile * 1.2, tile * 0.2); ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 2; ctx.stroke(); ctx.restore(); }
    box(ctx, tx - tile * 0.5, ty - tile * 0.5, tile, tile, c, tile * 0.18, 1.3); icon(ctx, ic, tx, ty - tile * 0.04, tile * 0.62, t);
    chipAt(ctx, n, tx, ty + tile * 0.42, tile * 0.24, PAL.purple);
    let lab = { income: 'INCOME', space: 'SPACE', luck: 'LUCK', bag: 'BAG' }[key];
    if (key === 'tail') {
      if (rn < 0.5) { lab = 'TRAINING'; } else lab = 'TAILWIND';
      const ps = rn < 0.5 ? 1 : 1 + 0.5 * Math.sin(clamp((rn - 0.5) * 2) * PI);
      ctx.save(); ctx.translate(tx, ty + tile * 0.82); ctx.scale(ps, ps); chipAt(ctx, lab, 0, 0, tile * 0.26, rn < 0.5 ? PAL.grey : PAL.blue);
      if (rn < 0.5 && rn > 0.02) { ctx.strokeStyle = '#ff3b3b'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.moveTo(-tile * 0.75, tile * 0.08); ctx.lineTo(-tile * 0.75 + tile * 1.5 * clamp(rn * 2), -tile * 0.08); ctx.stroke(); }
      ctx.restore();
    } else chipAt(ctx, lab, tx, ty + tile * 0.82, tile * 0.26, key === 'luck' || key === 'bag' ? PAL.purple : PAL.lime);
  });
};
function chipAt(ctx, v, x, y, fs, pal) {
  ctx.font = '900 ' + fs + 'px ' + FONT; const w = tw(ctx, v, fs) + fs * 1.2, h = fs * 1.55;
  rr(ctx, x - w / 2, y - h / 2 + h * 0.12, w, h, h * 0.4); ctx.fillStyle = pal[2]; ctx.fill(); ctx.lineWidth = Math.max(0.8, fs * 0.14); ctx.strokeStyle = INK; ctx.stroke();
  const g = ctx.createLinearGradient(0, y - h / 2, 0, y + h / 2); g.addColorStop(0, pal[0]); g.addColorStop(1, pal[1]); rr(ctx, x - w / 2, y - h / 2, w, h, h * 0.4); ctx.fillStyle = g; ctx.fill(); ctx.stroke();
  tsrText(ctx, v, x, y + 0.3, fs, '#ffffff', '#f4f4f4');
}
// the Sky Tree's side card for the Tailwind branch
R.tcard = (ctx, o, t) => {
  const w = (o.w || 0.27) * W, h = (o.h || 0.7) * H; if (w < 1 || h < 1) return;
  place(ctx, o); const x0 = -w / 2, y0 = -h / 2;
  slabBox(ctx, x0, y0, w, h, { depth: 0.02, r: w * 0.08 });
  tsrText(ctx, o.v || 'TAILWIND', 0, y0 + h * 0.08, h * 0.075, '#e8fbff', '#7fd8ff', '#bff3ff');
  chipAt(ctx, 'WINGS UPGRADE', 0, y0 + h * 0.165, h * 0.035, PAL.blue);
  const iw = h * 0.2; box(ctx, -iw / 2, y0 + h * 0.215, iw, iw, '#2f8cff', iw * 0.18, 1.3); icon(ctx, 'arm', 0, y0 + h * 0.215 + iw / 2, iw * 0.66, t);
  wellIn(ctx, x0 + w * 0.07, y0 + h * 0.46, w * 0.86, h * 0.4, h * 0.04);
  tsrText(ctx, 'LEVEL', x0 + w * 0.12, y0 + h * 0.51, h * 0.04, '#ffffff', '#efe6ff', null, 'left'); tsrText(ctx, o.lvl || '3 / 15', x0 + w * 0.88, y0 + h * 0.51, h * 0.052, '#ffffff', '#efe6ff', null, 'right');
  rr(ctx, x0 + w * 0.12, y0 + h * 0.555, w * 0.76, h * 0.025, h * 0.012); ctx.fillStyle = SLAB.track; ctx.fill(); rr(ctx, x0 + w * 0.12, y0 + h * 0.555, w * 0.76 * 0.2, h * 0.025, h * 0.012); ctx.fillStyle = '#ffb21f'; ctx.fill();
  tsrText(ctx, o.names || 'UPDRAFT > THERMAL', 0, y0 + h * 0.63, h * 0.042, '#bff3ff', '#7fd8ff');
  ctx.save(); ctx.translate(0, y0 + h * 0.71); nowNext(ctx, o.now || '+8/s', o.next || '+16/s', 0, h * 0.055, '#d8ff6a', w * 0.8); ctx.restore();
  tsrText(ctx, 'Wing Power a second while you train', 0, y0 + h * 0.79, Math.min(h * 0.03, w * 0.05), '#efe6ff', '#d8ccff');
  gbtn(ctx, 0, y0 + h * 0.92, w * 0.8, h * 0.09, PAL.lime, o.buy || 'BUY $9K', h * 0.045, o.press);
};
// a Wing Shop card (WingsScreen): the tier's colours, its wings, TIER N and the price, or EQUIPPED
R.tname = (ctx, o) => { // the picked wing under a column label: follows the board's select
  const tr = wingOf(o); ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  tsrText(ctx, 'T' + tr.n + ' ' + tr.name.toUpperCase(), o.x * W, o.y * H, (o.s || 0.032) * H, '#ffffff', '#e8e8f4');
};
R.wcard = (ctx, o, t) => {
  const w = (o.w || 0.26) * W, h = (o.h || 0.62) * H; if (w < 1 || h < 1) return;
  const base = place(ctx, o), x0 = -w / 2, y0 = -h / 2, tr = tierOf(o.tier);
  slabBox(ctx, x0, y0, w, h, { face: [mixHex(tr.c[1], '#ffffff', 0.3), shade(tr.c[1], -0.25)], depth: 0.016, r: w * 0.08 });
  tsrText(ctx, tr.name, 0, y0 + h * 0.08, Math.min(h * 0.06, w * 0.085), '#ffffff', '#f2f2f2');
  tsrText(ctx, 'Speed ' + tr.speed + ' \u2022 ' + tr.stam + 's flight', 0, y0 + h * 0.16, Math.min(h * 0.04, w * 0.06), '#ffffff', '#f2f2f2');
  famWings(ctx, 0, y0 + h * 0.46, h * 0.24, 0.75, t, { tier: o.tier, flap: 1 });
  chipAt(ctx, 'TIER ' + tr.n, 0, y0 + h * 0.75, h * 0.04, PAL.gold);
  if (o.eq) { rr(ctx, x0 + w * 0.1, y0 + h * 0.83, w * 0.8, h * 0.1, h * 0.03); ctx.fillStyle = '#6a7282'; ctx.fill(); ctx.lineWidth = 1; ctx.strokeStyle = INK; ctx.stroke(); tsrText(ctx, 'EQUIPPED', 0, y0 + h * 0.88, h * 0.045, '#ffffff', '#dfe3ea'); }
  else if (o.own) gbtn(ctx, 0, y0 + h * 0.88, w * 0.8, h * 0.1, PAL.sky, 'EQUIP', h * 0.05);
  else gbtn(ctx, 0, y0 + h * 0.88, w * 0.8, h * 0.1, PAL.lime, '$' + fmtK(tr.cost), h * 0.05, o.press);
  ctx.globalAlpha = base;
};

// ---- world effects: a Star Ring, the Halo Wake it leaves, Top Speed's lines, Glide's clock ring ----
R.starring = (ctx, o, t) => {
  const r = (o.r || 0.12) * H, x = o.x * W, y = o.y * H; ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.save(); ctx.shadowColor = '#ffd23f'; ctx.shadowBlur = 8; ctx.lineWidth = Math.max(2, r * 0.2); ctx.strokeStyle = '#c98a00'; ell(ctx, x, y, r, r * (o.flat || 1)); ctx.stroke(); ctx.restore();
  ctx.lineWidth = Math.max(1, r * 0.1); ctx.strokeStyle = '#ffe680'; ell(ctx, x, y, r, r * (o.flat || 1)); ctx.stroke();
  for (let i = 0; i < 4; i++) { const a = t * 0.8 + i * PI / 2; ctx.fillStyle = '#fff6b0'; star4(ctx, x + Math.cos(a) * r, y + Math.sin(a) * r * (o.flat || 1), Math.max(2, r * 0.16), a); }
};
R.halo = (ctx, o, t) => {
  const tr = wingOf(o), c = tr.c[2], fam = tr.fam, x = o.x * W, y = o.y * H, r0 = (o.r || 0.12) * H, u = clamp(o.u == null ? 0.5 : o.u), base = o.al == null ? 1 : clamp(o.al);
  for (const [d, a] of [[0, 1], [0.18, 0.55]]) {
    const q = clamp(u - d), r = r0 * (0.9 + 1.0 * EASE.out(q)); if (q <= 0) continue;
    ctx.save(); ctx.globalAlpha = base * a * (1 - q * 0.85); ctx.globalCompositeOperation = 'lighter'; ctx.shadowColor = c; ctx.shadowBlur = 10; ctx.strokeStyle = c; ctx.lineWidth = Math.max(1.5, r0 * 0.14 * (1 - q * 0.5)); ell(ctx, x, y, r, r * (o.flat || 1)); ctx.stroke(); ctx.restore();
  }
  ctx.save();
  for (let i = 0; i < 10; i++) { const a = i / 10 * PI * 2 + t * 0.7, r = r0 * (0.9 + 1.0 * EASE.out(u)); ctx.globalAlpha = base * (1 - u * 0.8); bit(ctx, FAMBIT[fam], x + Math.cos(a) * r, y + Math.sin(a) * r * (o.flat || 1), Math.max(1.6, r0 * 0.1), a + t, i % 2 ? '#ffffff' : c); }
  ctx.restore();
};
R.slines = (ctx, o, t) => { // horizontal speed lines either side of x; gl = the old length (dashed), len = the new
  const x = o.x * W, y = o.y * H, n = o.n || 7, len = (o.len || 0.3) * W, gl = (o.gl || 0) * W, sp = (o.ys || 0.5) * H, base = o.al == null ? 1 : clamp(o.al);
  ctx.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const yy = y - sp / 2 + sp * (i + 0.5) / n, side = i % 2 ? 1 : -1, x0 = x + side * (o.gap || 0.08) * W, ph = (t * 3 + rnd(i)) % 1;
    if (gl > 0) { ctx.globalAlpha = base * 0.85; ctx.setLineDash([3, 2]); ctx.strokeStyle = 'rgba(255,255,255,.9)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(x0, yy - 2.5); ctx.lineTo(x0 + side * gl, yy - 2.5); ctx.stroke(); ctx.setLineDash([]); }
    ctx.globalAlpha = base * (0.55 + 0.45 * Math.sin(ph * PI)); ctx.strokeStyle = o.c || '#ffffff'; ctx.lineWidth = 1.2 + rnd(i + 4) * 1.4;
    ctx.beginPath(); ctx.moveTo(x0 + side * len * ph * 0.25, yy); ctx.lineTo(x0 + side * len * (0.25 * ph + 0.75), yy); ctx.stroke();
  }
};
R.gclock = (ctx, o, t) => { // the glide clock round the player: old part, the new part lit
  const x = o.x * W, y = o.y * H, r = (o.r || 0.2) * H, f0 = clamp(o.f0 || 0), f = clamp(o.f || 0), base = o.al == null ? 1 : clamp(o.al), a0 = -PI / 2;
  ctx.globalAlpha = base; ctx.lineCap = 'round';
  ctx.strokeStyle = 'rgba(16,10,40,.55)'; ctx.lineWidth = r * 0.12; ell(ctx, x, y, r, r * 0.45); ctx.stroke();
  const arc = (from, to, c, w) => { if (to <= from) return; ctx.beginPath(); ctx.ellipse(x, y, r, r * 0.45, 0, a0 + from * PI * 2, a0 + to * PI * 2); ctx.strokeStyle = c; ctx.lineWidth = w; ctx.stroke(); };
  arc(0, Math.min(f, f0), '#3fd2ff', r * 0.1);
  if (f > f0) { ctx.save(); ctx.shadowColor = '#bff7ff'; ctx.shadowBlur = 8; arc(f0, f, '#ffffff', r * 0.12); ctx.restore(); }
  if (o.v) tsrText(ctx, o.v, x + r * 1.08, y, r * 0.22, '#dcfbff', '#3fd2ff', '#bff7ff', 'left');
};

// ---- frames and guides: the phone bezel, part callouts, a span line, a strike-through, the proximity prompt ----
R.phone = (ctx, o, t) => { // a landscape phone: the bezel, and the hub on its screen (the screen's own sky and grass)
  const x = o.x * W, y = o.y * H, w = o.w * W, h = o.h * H, b = h * 0.05;
  rr(ctx, x - b * 1.6, y - b, w + b * 3.2, h + b * 2, b * 3); ctx.fillStyle = '#111318'; ctx.fill(); ctx.lineWidth = 1.2; ctx.strokeStyle = '#3a3f4b'; ctx.stroke();
  ctx.save(); rr(ctx, x, y, w, h, b); ctx.clip();
  const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#43aaf6'); g.addColorStop(0.7, '#d8f2ff'); ctx.fillStyle = g; ctx.fillRect(x, y, w, h);
  cloud(ctx, x + w * 0.25 + Math.sin(t * 0.2) * 5, y + h * 0.2, w * 0.2, 'rgba(255,255,255,.9)'); cloud(ctx, x + w * 0.75, y + h * 0.12, w * 0.16, 'rgba(255,255,255,.8)');
  ctx.fillStyle = '#6fd04f'; ctx.fillRect(x, y + h * 0.72, w, h * 0.28); ctx.restore();
  ctx.fillStyle = '#05060a'; ell(ctx, x - b * 0.8, y + h / 2, b * 0.35, b * 0.35); ctx.fill();
};
R.callout = (ctx, o) => {
  const x = o.x * W, y = o.y * H, x2 = o.x2 * W, y2 = o.y2 * H, fs = (o.s || 0.034) * H, right = o.side === 'r', c = o.c || '#ffe680';
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.strokeStyle = INK; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x2, y2); ctx.stroke();
  ctx.strokeStyle = c; ctx.lineWidth = 1; ctx.stroke(); ctx.fillStyle = c; ell(ctx, x2, y2, 1.8, 1.8); ctx.fill(); ctx.lineWidth = 0.6; ctx.strokeStyle = INK; ctx.stroke();
  ctx.font = '900 ' + fs + 'px ' + FONT; const l1 = o.v || '', l2 = o.sub || '', w = Math.max(tw(ctx, l1, fs), l2 ? tw(ctx, l2, fs * 0.86) * 0.86 : 0) + fs * 0.9, h = fs * (l2 ? 2.5 : 1.5);
  const bx = right ? x : x - w, by = y - h / 2;
  rr(ctx, bx, by, w, h, fs * 0.35); ctx.fillStyle = 'rgba(12,14,22,.86)'; ctx.fill(); ctx.lineWidth = 0.8; ctx.strokeStyle = c; ctx.stroke();
  ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = c; ctx.fillText(l1, bx + fs * 0.45, by + fs * 0.78);
  if (l2) { ctx.font = '700 ' + (fs * 0.86) + 'px ' + FONT; ctx.fillStyle = '#ffffff'; ctx.fillText(l2, bx + fs * 0.45, by + fs * 1.8); }
};
R.span = (ctx, o) => { // a dimension line from x to x2 at y with a label
  const x = o.x * W, x2 = o.x2 * W, y = o.y * H, c = o.c || '#fff08a';
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al); ctx.strokeStyle = c; ctx.lineWidth = 1;
  ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x2, y); ctx.moveTo(x, y - 3); ctx.lineTo(x, y + 3); ctx.moveTo(x2, y - 3); ctx.lineTo(x2, y + 3); ctx.stroke();
  if (o.v) tsrText(ctx, o.v, (x + x2) / 2, y - (o.s || 0.04) * H * 0.9, (o.s || 0.04) * H, '#fff08a', '#ffb21f');
};
R.strike = (ctx, o) => { const x = o.x * W, y = o.y * H, w = (o.w || 0.2) * W * clamp(o.f == null ? 1 : o.f); ctx.globalAlpha = o.al == null ? 1 : clamp(o.al); ctx.strokeStyle = '#ff3b3b'; ctx.lineWidth = 2; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x, y + 2); ctx.lineTo(x + w, y - 2); ctx.stroke(); };
R.prompt = (ctx, o, t) => { // a ProximityPrompt: the key, the action, the object
  const fs = (o.s || 0.04) * H; place(ctx, o); ctx.font = '900 ' + fs + 'px ' + FONT;
  const w = Math.max(tw(ctx, o.v || 'Upgrade', fs), tw(ctx, o.sub || '', fs * 0.8) * 0.8) + fs * 3.4, h = fs * 2.6;
  rr(ctx, -w / 2, -h / 2, w, h, fs * 0.5); ctx.fillStyle = 'rgba(10,12,18,.8)'; ctx.fill();
  box(ctx, -w / 2 + fs * 0.4, -fs * 0.9, fs * 1.8, fs * 1.8, '#f4f4f4', fs * 0.35, 1); tsrText(ctx, o.key || 'E', -w / 2 + fs * 1.3, 0.3, fs, '#14161c', '#14161c');
  ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#ffffff'; ctx.font = '800 ' + fs + 'px ' + FONT; ctx.fillText(o.v || 'Upgrade', -w / 2 + fs * 2.7, -fs * 0.45);
  ctx.fillStyle = '#c8cbe0'; ctx.font = '700 ' + (fs * 0.8) + 'px ' + FONT; ctx.fillText(o.sub || '', -w / 2 + fs * 2.7, fs * 0.6);
};
"""


def build_page():
    page = v2.swap(v1.PAGE, "<h3>PLANNED VERSION</h3>", "<h3>WING WORKSHOP (DESIGN 2026-12-19)</h3>")
    page = v2.swap(page, "<th>#</th><th>TIME</th><th>BEAT</th><th>CAMERA</th><th>CHARACTER</th><th>UI ON THIS BEAT</th><th>VFX</th><th>SFX</th>",
                   "<th>#</th><th>TIME</th><th>BEAT</th><th>SHOT \u00b7 CAMERA</th><th>CHARACTER (POSE \u00b7 GAZE)</th><th>WINGS</th>"
                   "<th>UI ON THIS BEAT</th><th>VFX (WHERE IT RENDERS)</th><th>SOUND</th><th>ANSWERS THE OWNER</th>")
    js = v2.swap(v1.JS, "function inWin(el, k)", v2.JS_V2 + JS_WS + "\nfunction inWin(el, k)")
    js = v2.swap(js, "b.draw[0].t !== 'bg')", "b.draw[0].t !== 'bg' && b.draw[0].t !== 'zbg')")
    js = v2.swap(js, "if (!inWin(el, k) || !R[el.t]) continue;", "if (!inWin(el, k) || !R[el.t] || (P.guides === false && GUIDE[el.t])) continue;")
    js = v2.swap(js, "[String(i + 1), '', b.n, b.shot, b.act, b.ui, b.vfx, b.sfx]",
                 "[String(i + 1), '', b.n, b.shot + ' \\u00b7 ' + b.lens, b.act, b.wings, b.ui, b.vfx, b.sfx, b.why]")
    js = v2.swap(js, "['CAMERA', b.shot], ['CHARACTER', b.act], ['UI', b.ui], ['VFX', b.vfx], ['SFX', b.sfx]",
                 "['CAMERA', b.shot], ['LENS', b.lens], ['CHARACTER', b.act], ['WINGS', b.wings], ['UI', b.ui], ['VFX', b.vfx], ['SOUND', b.sfx], ['OWNER', b.why]")
    # the player's wings: a tier (or a Section select pick) draws that tier's family and colours
    js = v2.swap(js, "if (n > 0.02) wingPair(ctx, 0, y, size, c, open, t, o.flap, n);",
                 "if (n > 0.02) { if (o.tier || o.pick) famWings(ctx, 0, y, size, open, t, o); else wingPair(ctx, 0, y, size, c, open, t, o.flap, n); }")
    js = v2.swap(js, "else if (k === 'heart') heart(ctx, 0, 0, s * 0.4);", "else if (k === 'heart') heart(ctx, 0, 0, s * 0.4);\n  else if (WSI[k]) WSI[k](ctx, s, t, lw);")
    return page, js


# ------------------------------------------------------------------------------------------------------------------
# The example player (every board unless it says otherwise): Galaxy Starlight Wings (tier 6, feather), so every stat's
# cap is 6. Workshop before the boards: Wing Size 3, Top Speed 3, Glide 2 (8 of 36 levels: Feather Trail on, Flap
# Burst one level away). Wing Power 48.2K. Costs are the plan's placeholder 100 x 4^(level - 1) until Task 3's sim.
# ------------------------------------------------------------------------------------------------------------------
GAL = 6
GALC = TIERS[GAL - 1]["c"]
PLAYER, FORGE_C, STAND_C, CAM_C = "#3f8cff", "#ffc428", "#ff7ab8", "#ffffff"
WS = 0.7  # the hero's wing size at x1.0 (storyboard_v2 heroWings)
COST = lambda nxt: 100 * 4 ** (nxt - 1)
SCALE = lambda lv: 1 + 0.025 * lv


def beat(n, d, shot, lens, act, wings, ui, vfx, sfx, why, draw):
    return {"n": n, "d": d, "shot": shot, "lens": lens, "act": act, "wings": wings, "ui": ui, "vfx": vfx, "sfx": sfx, "why": why, "draw": draw}


def hero(x, y, s, pose, **kw):
    kw.setdefault("wings", GALC[0])
    kw.setdefault("tier", GAL)
    return E("hero", x=x, y=y, s=s, pose=pose, **kw)


def fmt_k(n):
    for v, s in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if n >= v:
            q = n / v
            return (str(round(q)) if q >= 100 else f"{q:.1f}".rstrip("0").rstrip(".")) + s
    return str(round(n))


def xs(v):
    """A size multiplier with two or three decimals: 1.075, 1.10, 1.125."""
    t = f"{v:.3f}"
    return "\u00d7" + (t[:-1] if t.endswith("0") else t)


def stat_rows(lv):
    """now / next / sub / cost per stat at the levels lv = (size, speed, glide)."""
    s, p, g = lv
    return [
        dict(stat="size", lv=s, now=xs(SCALE(s)), next=xs(SCALE(s + 1)), sub=f"+{1.67 * (s + 1):.1f} % stamina", cost=fmt_k(COST(s + 1))),
        dict(stat="speed", lv=p, now=f"+{1.67 * p:.1f} %", next=f"+{1.67 * (p + 1):.1f} %", sub="longer speed lines", cost=fmt_k(COST(p + 1))),
        dict(stat="glide", lv=g, now=f"{0.25 * g:.2f} s", next=f"{0.25 * (g + 1):.2f} s", sub="at 0 stamina", cost=fmt_k(COST(g + 1))),
    ]


# The screen's layout per device, in fractions of its screen rect: title (x, y, size), window (x, y, w, h), pill
# (x, y, size), X (x, y, w, h), the three cards' centres and size, the effect track and the live frame.
LAY = {
    "pc": dict(title=(.035, .1, .085), win=(.365, .56, .67, .74), pill=(.37, .19, .045), x=(.692, .205, .05, .085),
               cards=(.155, .365, .575), cy=.485, card=(.2, .48), track=(.365, .81, .61, .15), live=(.848, .53, .245, .74)),
    "phone": dict(title=(.03, .085, .1), win=(.372, .565, .71, .8), pill=(.372, .17, .055), x=(.716, .19, .06, .11),
                  cards=(.147, .372, .597), cy=.47, card=(.212, .5), track=(.372, .84, .67, .15), live=(.862, .55, .23, .8)),
}
PC_RECT = (0.0, 0.0, 1.0, 1.0)
PH_RECT = (0.025, 0.11, 0.95, 0.95 * 320 * 9 / 20 / 180)  # a 20:9 phone screen inside the 16:9 panel


def screen(rect=PC_RECT, dev="pc", lv=(3, 3, 2), cap=6, wp=48200, total=8, anim=None, card_kw=None, live_kw=None, track_kw=None, dim=0.72):
    """The Workshop window as elements; anim[key] adds animation props to one part (dim, win, title, pill, x, card0..2,
    track, live); card_kw[i] / live_kw override a part's state."""
    L, rx, ry, rw, rh = LAY[dev], *rect
    anim, card_kw = anim or {}, card_kw or {}
    X = lambda fx: round(rx + fx * rw, 4)
    Y = lambda fy: round(ry + fy * rh, 4)
    A = lambda key, el: {**el, **anim.get(key, {})}
    out = [A("dim", E("dim", c="#0c121e", al=dim))] if dim else []
    wx, wy, ww, wh = L["win"]
    out.append(A("win", E("slab", x=X(wx), y=Y(wy), w=round(ww * rw, 4), h=round(wh * rh, 4), depth=0.022)))
    tx, ty, ts = L["title"]
    out.append(A("title", E("tsr", v="Wing Workshop", x=X(tx), y=Y(ty), s=round(ts * rh, 4), c="sky", glow="#bff3ff", rot=-3, align="left")))
    px, py, ps = L["pill"]
    out.append(A("pill", E("wpill", v=fmt_k(wp), x=X(px), y=Y(py), s=round(ps * rh, 4))))
    xx, xy, xw, xh = L["x"]
    out.append(A("x", E("btn", v="X", c="red", x=X(xx), y=Y(xy), w=round(xw * rw, 4), h=round(xh * rh, 4), fs=.55)))
    cw, ch = L["card"]
    for i, row in enumerate(stat_rows(lv)):
        out.append(A(f"card{i}", E("scard", x=X(L["cards"][i]), y=Y(L["cy"]), w=round(cw * rw, 4), h=round(ch * rh, 4), **{"cap": cap, **row, **card_kw.get(i, {})})))
    kx, ky, kw_, kh = L["track"]
    out.append(A("track", E("fxtrack", x=X(kx), y=Y(ky), w=round(kw_ * rw, 4), h=round(kh * rh, 4), total=total, next=1 if total < 9 else None, nextV="1 MORE" if total == 8 else None, **(track_kw or {}))))
    lx, ly, lw_, lh = L["live"]
    live = dict(x=X(lx), y=Y(ly), w=round(lw_ * rw, 4), h=round(lh * rh, 4), rot=2, tier=GAL, sws=SCALE(lv[0]), fx=["trail"] if total >= 3 else [], hs=round(0.25 * rh, 4))
    live.update(live_kw or {})
    out.append(A("live", E("live", **live)))
    return out


def station(x=.36, y=.97, s=2.0, haze=.2, **kw):
    """The hub at the pen's Workshop: the forge behind the vent at (x, y), its gauges, the wing stand; a light haze
    sets it back behind the player."""
    kw.setdefault("tier", GAL)
    kw.setdefault("g", [3, 3, 2])
    kw.setdefault("stfx", ["trail"])
    return [E("bg", v="hub"), E("forge", x=x, y=y, s=s, **kw)] + ([E("dim", c="#e8f6ff", al=haze)] if haze else [])


ST_MAP = lambda px=.5, py=.62: [["P", px, py, PLAYER], ["F", .5, .26, FORGE_C], ["S", .8, .5, STAND_C], ["G", .2, .4, "#3fd2ff"]]
SLIDE_OUT = {"win": dict(to={"x": -.45}, a=.35, b=1, e="in"), "title": dict(to={"x": -.6}, a=.35, b=1, e="in"),
             "pill": dict(to={"x": -.4}, a=.35, b=1, e="in"), "x": dict(to={"x": -.1}, a=.35, b=1, e="in"),
             "card0": dict(to={"x": -.6}, a=.35, b=1, e="in"), "card1": dict(to={"x": -.4}, a=.35, b=1, e="in"),
             "card2": dict(to={"x": -.2}, a=.35, b=1, e="in"), "track": dict(to={"x": -.4}, a=.35, b=1, e="in"),
             "live": dict(to={"x": 1.4}, a=.35, b=1, e="in"), "dim": dict(to={"al": 0}, a=.3, b=1)}


def slide_in(lv, total, **kw):
    """The window sliding back after a beat: each part starts where SLIDE_OUT left it and comes back to its place."""
    out = screen(lv=lv, total=total, **kw)
    for el in out:
        key = {"dim": "dim", "slab": "win", "tsr": "title", "wpill": "pill", "btn": "x", "fxtrack": "track", "live": "live"}.get(el["t"])
        if el["t"] == "scard":
            key = "card%d" % ("size", "speed", "glide").index(el["stat"])
        if key:
            prop, val = next(iter(SLIDE_OUT[key]["to"].items()))
            el.update({prop: val, "to": {prop: el.get(prop, 0.72 if prop == "al" else 0)}, "b": .8, "e": "out"})
    return out


# ------------------------------------------------------------------------------------------------------------------
# v2-01 the Workshop screen, PC and phone
# ------------------------------------------------------------------------------------------------------------------
OPEN = {"dim": dict(al=0, to={"al": .72}, b=.4), "win": dict(sc=.7, al=0, to={"sc": 1, "al": 1}, b=.55, e="back"),
        "title": dict(sc=2, al=0, to={"sc": 1, "al": 1}, a=.35, b=.75, e="back"), "pill": dict(y=.08, al=0, to={"y": .19, "al": 1}, a=.45, b=.85, e="back"),
        "x": dict(sc=0, to={"sc": 1}, a=.6, b=.95, e="back"), "card0": dict(al=0), "card1": dict(al=0), "card2": dict(al=0),
        "track": dict(al=0), "live": dict(x=1.25, to={"x": .848}, a=.45, b=1, e="out")}
LANDED = {"card0": dict(sc=0, al=0, to={"sc": 1, "al": 1}, a=0, b=.45, e="back"), "card1": dict(sc=0, al=0, to={"sc": 1, "al": 1}, a=.2, b=.65, e="back"),
          "card2": dict(sc=0, al=0, to={"sc": 1, "al": 1}, a=.4, b=.85, e="back"), "track": dict(al=0)}
B1 = dict(
    id="workshop-screen", file="v2-01-workshop-screen.html", step="Task 7 (WorkshopScreen.luau; ScreenManager; TrainingUI's WORKSHOP button)",
    name="1. The Wing Workshop screen (PC and phone)",
    trigger="The station's Upgrade prompt, or WORKSHOP on the training HUD",
    code="Plan Task 7: src/client/UI/WorkshopScreen.luau (new), src/client/UI/ScreenManager.luau (register), src/client/UI/TrainingUI.luau (the WORKSHOP button). Look: UITheme.Looks.slab, Kit.card3D, UIValidate and tools/gates/ui_probe.luau at 0",
    verdict="Answers the owner (\"training gives you other modifiers too, like larger wings, more vfx, faster speed\"): one window where Wing Power buys bigger wings, top speed and glide, with the effects unlocking along the bottom, in the same 3D slab look as the other windows.",
    now="Today the station's prompt buys a Training level (Wing Power a second); nothing on screen shows what Wing Power does (+25 % stamina at most on a log curve, LuckMath.luau:280-290).",
    plan="A slab window: three stat cards (level and pips, now and next value, cost, UPGRADE), the effect track along the bottom with ON / OFF toggles, and on the right a live frame onto the real wing stand (your wings at their trained size, with your effects, which a ViewportFrame could not show). Each stat's cap is your wing tier: the pips past it are locked.",
    beats=[
        beat("Opens", 0.55, "Hub: the pen's Workshop, the player at the vent; then the window", "Training camera (WorldConfig.Train.Cam)",
             "At the vent, turns from the forge to the wing stand (gaze screen right), a small nod",
             "Folded on the back (Galaxy Starlight, tier 6)", "The world dims to the slab backdrop (navy); the window rises with a back ease; the title slams in tilted; the Wing Power pill drops onto the window's edge; the X pops; the live frame slides in from the right",
             "UI: window rise, title slam. WORLD: none", "UIOpen (existing)",
             "Same open as every other window, so the Workshop feels like part of the game",
             [*station(x=.4, y=1.02, s=1.6), hero(.4, 1.02, .5, "stand", look=.8, face="smile", wst="fold"),
              E("prompt", x=.62, y=.5, v="Upgrade", sub="Wing Workshop", s=.04, on=[0, .3]),
              *screen(anim=OPEN), snd("UIOpen", .2)]),
        beat("Stat cards land", 0.6, "The screen", "UI", "In the live frame: watches the cards (gaze screen left)",
             "On the stand: Galaxy wings at \u00d71.075 with Feather Trail", "WING SIZE, TOP SPEED, GLIDE land one at a time (0.2 s apart): name band in the stat's colour, icon, LV 3 / 6 with 12 pips (lit, open up to tier 6, locked above), now \u203a next, the cost in Wing Power, UPGRADE",
             "UI only", "UIClick (existing, soft) per card",
             "Three modifiers the owner named: larger wings, faster speed, and glide",
             [*station(x=.4, y=1.02, s=1.6), hero(.4, 1.02, .5, "stand", look=.8, wst="fold"), *screen(anim=LANDED, live_kw=dict(look=-.6)),
              snd("UIClick \u00d73", 0)]),
        beat("The effect track", 0.5, "The screen", "UI", "In the live frame: a glance down at the track",
             "Feather Trail ribbons stream off the stand's wing tips", "The track slides up: the fill runs to 8 of 36; FEATHER TRAIL lit with ON; FLAP BURST shows 1 MORE; AURA 18, HALO 27, PLUMAGE 36 locked",
             "UI: the fill. WORLD (in the live frame): Feather Trail on the stand", "TimingTick (existing) on the fill",
             "\"More vfx\": every 3rd-9th-18th-27th-36th level unlocks a wing effect",
             [*station(x=.4, y=1.02, s=1.6), *screen(anim={"track": dict(y=.95, al=0, to={"y": .81, "al": 1}, b=.4, e="out")}, live_kw=dict(look=-.3, up=-.2)),
              E("fxtrack", x=.365, y=.81, w=.61, h=.15, total=0, to={"total": 8}, a=.35, b=1, next=1, nextV="1 MORE"),
              snd("TimingTick", .35)]),
        beat("The live frame", 0.6, "The screen; the right card pulses once", "UI + the world through the frame",
             "In the live frame: steps beside the stand and points at the wings (arm up), proud grin",
             "On the stand: \u00d71.075, Feather Trail", "The live frame is a hole in the window (the backdrop leaves it out): the camera frames the pen's real wing stand there. LIVE tag; the caption names the wings and the trained size",
             "WORLD: the stand's wings with your effects (ParticleEmitters render here; they would not in a ViewportFrame)", "none",
             "Shows the real wings growing and glowing, not a picture",
             [*station(x=.4, y=1.02, s=1.6), *screen(live_kw=dict(ping=1, pose="stand", aR=[150, -20], face="grin", look=.9)),
              note("the live frame: a cut-out of the backdrop; the camera frames the real stand")]),
        beat("Hover UPGRADE", 0.6, "The screen", "UI", "In the live frame: turns to look at the window (gaze screen left), leans in",
             "Unchanged", "The pointer moves to WING SIZE's UPGRADE: the card lifts with a white rim, the next pip pulses, \u00d71.10 brightens; the click squashes the button",
             "UI only", "UIClick (existing) on the click",
             "Clear before / after on every stat, so a buy is never a guess",
             [*station(x=.4, y=1.02, s=1.6), *screen(card_kw={0: dict(hov=1, pulse=1, press=0, kf={"press": [[0, 0], [.75, 0], [.85, 1], [1, 0]]})}, live_kw=dict(look=-1, face="smile")),
              E("cursor", x=.3, y=.9, to={"x": .165, "y": .655}, b=.7, e="out", clicks=1, at=.78), snd("UIClick", .78)]),
        beat("Phone 20:9", 0.9, "The same screen on a 20:9 phone (landscape)", "UI",
             "In the live frame: idle, looks at the cards", "Unchanged",
             "Same parts at phone size: cards and buttons at least 46 px tall, the live frame narrower; the title stays outside the window, the X inside the screen's safe edge",
             "UI only", "none", "Phone first, like the other windows",
             [E("bg", v="ui"), E("phone", x=PH_RECT[0], y=PH_RECT[1], w=PH_RECT[2], h=PH_RECT[3]),
              *screen(PH_RECT, "phone"), note("phone 20:9 (landscape)")]),
        beat("Phone: tap UPGRADE", 0.6, "Phone", "UI", "In the live frame: a little hop as the pip lights", "Glide shimmer once on the stand's wings",
             "A thumb taps GLIDE's UPGRADE: press, the 3rd pip lights, 0.50 s \u203a 0.75 s; then the beat (v2-04) plays",
             "UI: the pip glow. WORLD (live frame): the glide shimmer", "UIClick, Purchase (existing)", "Same flow by touch",
             [E("bg", v="ui"), E("phone", x=PH_RECT[0], y=PH_RECT[1], w=PH_RECT[2], h=PH_RECT[3]),
              *screen(PH_RECT, "phone", card_kw={2: dict(press=0, kf={"press": [[0, 0], [.3, 1], [.45, 0]], "glow": [[0, 0], [.45, 0], [.6, 1], [1, .3]], "lv": [[0, 2], [.45, 2], [.46, 3]]})},
                      live_kw=dict(hop=1, shim=1, look=-.5)),
              E("cursor", x=.62, y=.8, touch=1, clicks=1, at=.25), snd("UIClick", .25), snd("Purchase", .45, 1)]),
    ],
)


# ------------------------------------------------------------------------------------------------------------------
# v2-02 .. v2-04 the upgrade beat at the station, one per stat
# ------------------------------------------------------------------------------------------------------------------
def press_beat(i, lv, total, d=0.3, wp=48200, st=None):
    cost = COST(lv[i] + 1)
    anim = dict(SLIDE_OUT)
    anim[f"card{i}"] = dict(SLIDE_OUT[f"card{i}"], kf={"press": [[0, 0], [.1, 1], [.3, 0]]})
    anim["pill"] = dict(SLIDE_OUT["pill"], cf=wp, ct=wp - cost)
    name = STAT_NAMES[i]
    return beat("Press UPGRADE", d, "The screen, then the station behind it", "UI, then the training camera",
                "Behind the window, at the vent: looks up from the window to the camera", "Folded",
                f"{name}'s UPGRADE squashes; the pill counts {fmt_k(wp)} \u203a {fmt_k(wp - cost)}; the window slides off left and the live frame off right; the backdrop lifts",
                "UI only", "Purchase (existing)", "The buy hands straight to the character: no popup",
                [*station(**(st or STATION_AT)), hero(*HERO_AT, "stand", look=.3, wst="fold"), *screen(lv=lv, total=total, wp=wp, anim=anim), snd("Purchase", 0)])


STAT_NAMES = ("WING SIZE", "TOP SPEED", "GLIDE")
STATION_AT = dict(x=.42, y=.99, s=1.25)
HERO_AT = (.42, .99, .555)
PAN = dict(x=.42, to={"x": .66}, b=.5, e="io")  # the camera pans so the player stands right of centre, facts left


def back_beat(i, lv_after, total_after, card_glow=True, pend=None, wp=48200 - 6400, st=None):
    kw = {i: dict(glow=1)} if card_glow else {}
    return beat("Back to the window", 0.25, "The screen", "UI", "In the live frame: a quick fist pump", "The stand's wings match the new size",
                f"The window slides back; {STAT_NAMES[i]}'s new pip glows; now and next move one level on, the next cost shows",
                "UI only", "UIOpen (existing, soft)", "The facts land where you read them next time",
                [*station(**(st or STATION_AT)), *slide_in(lv_after, total_after, wp=wp, card_kw=kw, live_kw=dict(pose="fistPump", face="grin", sws=SCALE(lv_after[0])),
                                                track_kw={"pend": pend} if pend is not None else None)])


SIZE_LV, SIZE_TOTAL = (3, 3, 2), 8
B2 = dict(
    id="upgrade-wing-size", file="v2-02-upgrade-wing-size.html", step="Task 7 (WorkshopBeat.luau), Task 6 (AttachWing scaling), Task 8 (WingGrow sound)",
    name="2. Upgrade beat: Wing Size (the wings grow)",
    trigger="UPGRADE on WING SIZE (level 3 \u203a 4 here)",
    code="Plan Task 7: src/client/Cine/WorkshopBeat.luau (new; CameraController.SetCutsceneShot, BodyPose), Task 6: HubServer AttachWing (Model:ScaleTo from WorkshopConfig.Value), Task 8: NEW WingGrow via AudioController",
    verdict="Answers the owner (\"larger wings\") with the cutscene standard: the player steps up, spreads and watches the wings grow, the camera pulls back to keep them in frame, and the three facts arrive one per beat.",
    now="Today a buy at the station adds Wing Power a second and shows a HUD toast; the wings never change.",
    plan="About 2.5 s from the window sliding off to sliding back. One level is only 2.5 % (hard to see), so the wings swell to \u00d71.3 for a moment and settle at the new size, with the old size as a dashed outline. Facts beside the player: level, size, stamina. After the first Wing Size buy a tap skips to the facts; Reduced Motion shows only the facts in the window (last beat).",
    beats=[
        press_beat(0, SIZE_LV, SIZE_TOTAL, 0.3),
        beat("Step up", 0.35, "3/4 front medium at eye level; the forge glowing behind, the wing stand right", "35 mm \u00b7 Fov 38",
             "Steps onto the vent (left knee up, down), looks back over the shoulder at own wings (gaze screen left, up)", "Folded",
             "none (the HUD stays hidden for the beat)", "WORLD: the vent's glow ring brightens", "NEW WorkshopForge (a low anvil ring + fire whoomph)",
             "The character acts first: a look at the thing that will change",
             [*station(**STATION_AT, gl=.5, to={"gl": .9}), hero(*HERO_AT, "stand", look=-.8, up=.3, tilt=-8, face="smile", wst="fold", lL=[40, -60], on=[0, .45]),
              hero(*HERO_AT, "stand", look=-.8, up=.3, tilt=-8, face="smile", wst="fold", on=[.45, 1]),
              topv(.5, .95, .5, .5, 35, ST_MAP()), snd("NEW WorkshopForge", 0)]),
        beat("Spread", 0.3, "Same; a short push in", "35 mm \u00b7 Fov 38",
             "Arms out, chest up (proud), eyes forward", "Snap open wide (open 0.2 \u203a 0.9, back ease)",
             "none", "WORLD: a puff of Galaxy feathers off the wings; the forge's hearth flares", "WingFlapBig (existing)",
             "Big readable pose before the change",
             [*station(**STATION_AT, gl=.9, to={"gl": 1.3}), hero(*HERO_AT, "stand", aL=[100, 0], aR=[100, 0], lean=-4, face="grin", wst="open", open=.2, to={"open": .9}, e="back"),
              E("bits", kind="feather", c=GALC[2], dir="out", x=.42, y=.45, r=.4, n=14, sz=.035),
              E("frame", x=.45, y=.5, w=.98, h=.96, to={"w": .9, "h": .88}, v="push in"), topv(.5, .88, .5, .5, 35, ST_MAP()), snd("WingFlapBig", 0)]),
        beat("Grow", 0.5, "Same, dollies back to keep the grown wings in frame", "35 \u203a 28 mm \u00b7 Fov 38 \u203a 46",
             "Looks from one wing tip to the other (gaze right, then left), eyes wide (awe), mouth open", "Swell to \u00d71.3 in 0.15 s, settle at \u00d71.10; the old size (\u00d71.075) as a dashed outline for 0.4 s",
             "none", "WORLD: a ring of light runs out along the wing edge; feathers puff off the tips; the forge's WING SIZE quill lights its 4th pip", "NEW WingGrow (a stretching whoosh up into a chime)",
             "\"Larger wings\" you can see grow, not a number",
             [*station(**STATION_AT, gl=1.3, gi=0, gfl=0, g=[4, 3, 2], to={"gfl": 1, "s": 1.15}, a=.4, b=1),
              hero(*HERO_AT, "stand", aL=[100, 0], aR=[100, 0], face="awe", wst="open", open=.9, ws=WS * SCALE(3), gws=WS * SCALE(3), gal=.9,
                   kf={"ws": [[0, WS * SCALE(3)], [.3, WS * 1.3], [.7, WS * SCALE(4)], [1, WS * SCALE(4)]], "look": [[0, .9], [.5, .9], [.6, -.9], [1, -.9]], "s": [[0, .555], [1, .5]]}),
              E("span", x=.18, x2=.66, y=.22, v="SPAN +2.5 %", al=0, to={"al": 1}, a=.6, b=.8),
              E("bits", kind="feather", c=GALC[0], dir="out", x=.42, y=.5, r=.55, n=12, sz=.03, a=.25, b=1),
              topv(.5, 1.0, .5, .5, 28, ST_MAP()), snd("NEW WingGrow", 0)]),
        beat("Fact: level", 0.3, "Pans right with a slight orbit: the player in the right third, the left third empty for the facts", "35 mm \u00b7 Fov 38",
             "Turns to the fact (gaze screen left), grins", "Open, \u00d71.10", "WING SIZE 4 / 6 pops in beside the player, tilted, gold gradient with a glow (TSR text)",
             "UI: the fact (anchored to the player's screen position)", "BannerSlam (existing, quiet)",
             "One fact per beat, beside the character",
             [*station(**{**STATION_AT, **PAN}), hero(.42, .99, .5, "stand", face="grin", look=-1, wst="open", open=.8, ws=WS * SCALE(4), **{"to": {"x": .66}, "b": .5, "e": "io"}),
              E("tsr", v="WING SIZE 4 / 6", x=.27, y=.3, s=.085, c="gold", glow="#ffe066", rot=-3, sc=.3, to={"sc": 1}, a=.3, b=.8, e="back"),
              snd("BannerSlam (quiet)", .3)]),
        beat("Fact: size", 0.3, "Holds", "35 mm \u00b7 Fov 38", "Glances at the right wing, back to the camera", "Open, \u00d71.10",
             "\u00d71.10 WINGS slides in under it (ruler icon)", "UI", "TimingTick (existing)", "The number that matches what you just saw",
             [*station(**{**STATION_AT, "x": .66}), hero(.66, .99, .5, "stand", face="grin", look=.6, wst="open", open=.8, ws=WS * SCALE(4)),
              E("tsr", v="WING SIZE 4 / 6", x=.27, y=.3, s=.085, c="gold", glow="#ffe066", rot=-3),
              E("fact", v="\u00d71.10 WINGS", icon="ruler", x=-.2, to={"x": .08}, b=.45, e="out", y=.46, s=.07, c="white", glow="#ffffff"), snd("TimingTick", 0)]),
        beat("Fact: stamina", 0.3, "Holds", "35 mm \u00b7 Fov 38", "A satisfied nod (tilt down)", "Open, \u00d71.10",
             "+6.7 % STAMINA slides in under it (battery icon)", "UI", "TimingTick (existing)", "Bigger wings also fly longer: the hidden reach bonus becomes visible",
             [*station(**{**STATION_AT, "x": .66}), hero(.66, .99, .5, "stand", face="happy", tilt=8, wst="open", open=.8, ws=WS * SCALE(4)),
              E("tsr", v="WING SIZE 4 / 6", x=.27, y=.3, s=.085, c="gold", glow="#ffe066", rot=-3),
              E("fact", v="\u00d71.10 WINGS", icon="ruler", x=.08, y=.46, s=.07, c="white", glow="#ffffff"),
              E("fact", v="+6.7 % STAMINA", icon="stamina", x=-.2, to={"x": .08}, b=.45, e="out", y=.6, s=.07, c="lime", glow="#d8ff6a"), snd("TimingTick", 0)]),
        back_beat(0, (4, 3, 2), 9, pend=1, wp=41800),
        beat("Only if it unlocks: an effect", 0.7, "The screen", "UI", "In the live frame: gasps, then cheers", "On the stand: a puff of feathers (Flap Burst's first show)",
             "This buy made 9 levels: FLAP BURST's medallion pops, its toggle shows ON, NEW EFFECT! slams over the track. The full unlock and every effect are on v2-06",
             "UI: medallion pop. WORLD (live frame): the burst", "Fanfare (existing, short) + BannerSlam",
             "Effects arrive as a reward of the stats, never bought separately",
             [*station(**STATION_AT), *screen(lv=(4, 3, 2), total=9, wp=41800, live_kw=dict(pose="cheer", face="grin", fx=["trail", "burst"], sws=SCALE(4)), anim={"track": dict(pop=1, popk=0, to={"popk": 1}, b=.6)}),
              E("chip", v="NEW EFFECT!", x=.33, y=.72, s=.045, c="pink", rot=-6, sc=2, al=0, to={"sc": 1, "al": 1}, a=.2, b=.5, e="back"), snd("Fanfare (short)", .1)]),
        beat("Repeat buy or Reduced Motion", 0.6, "The screen only (no camera move)", "UI",
             "In the live frame: a small nod", "On the stand: the wings tick up to the next size",
             "After the first Wing Size buy: a tap anywhere skips to this. Reduced Motion: always this. The card's value flips, the pip glows, the pill counts down",
             "UI only", "Purchase (existing)", "Quick buying is never slowed down",
             [*station(**STATION_AT), *screen(lv=(5, 3, 2), total=10, wp=16200, card_kw={0: dict(glow=1, kf={"glow": [[0, 1], [1, 0]]})}, live_kw=dict(face="happy", tilt=6, sws=SCALE(5))),
              E("chip", v="TAP TO SKIP", x=.52, y=.07, s=.04, c="grey"), note("example: the 5th Wing Size buy (\u00d71.10 \u203a \u00d71.125)")]),
    ],
)

SPEED_LV = (4, 3, 2)
ST3 = {**STATION_AT, "g": [4, 3, 2], "sws": SCALE(4)}
B3 = dict(
    id="upgrade-top-speed", file="v2-03-upgrade-top-speed.html", step="Task 7 (WorkshopBeat.luau), Task 8 (sound)",
    name="3. Upgrade beat: Top Speed (the speed lines stretch)",
    trigger="UPGRADE on TOP SPEED (level 3 \u203a 4 here)",
    code="Plan Task 7: src/client/Cine/WorkshopBeat.luau; the flight's own speed lines (CorridorVFXClient) read the Workshop's SpeedPct; the existing MAX_SPEED \u00d7 1.25 cap stays",
    verdict="Answers the owner (\"faster speed\"): a crouch and a dash in place in the vent's updraft, the speed lines visibly longer than before, then the facts one per beat.",
    now="Today nothing raises speed outside the wing tier; Training levels only pay Wing Power.",
    plan="About 2.4 s. The player crouches, the vent roars and the speed lines stream past; the new lines run past the dashed old ones. Facts: level, then +% speed. Skip and Reduced Motion as on v2-02.",
    beats=[
        press_beat(1, SPEED_LV, 9, 0.3, wp=41800, st=ST3),
        beat("Set", 0.35, "3/4 front medium, low (knee height): the player bigger in frame", "35 mm \u00b7 Fov 38",
             "Crouches into a launch stance on the vent, leans forward, jaw set (grit), eyes on the camera", "Tuck back hard (tuck)",
             "none", "WORLD: dust and wind curl in toward the vent", "Charge (existing)", "A pose that reads as speed before anything moves",
             [*station(**ST3, gl=.5, to={"gl": .9}), hero(.42, .99, .555, "land", lean=14, face="grit", look=.2, wst="tuck"),
              E("streaks", dir="in", x=.42, y=.6, n=12, al=.35, sp=1.6), topv(.5, .95, .5, .5, 35, ST_MAP()), snd("Charge", 0)]),
        beat("Dash", 0.45, "Same; a fast push in with a field-of-view kick and a shake", "35 mm \u00b7 Fov 38 \u203a 50",
             "Lunges forward in place (lean 20), arms back, a shout (yell)", "Swept back (tuck)",
             "none", "WORLD: speed lines stream past both sides of the player (Beams on two client attachments, 0.4 s)", "LaunchWhoosh (existing) + WindLoop swell",
             "Speed felt in the body and the camera",
             [*station(**ST3, gl=1.2), hero(.42, .99, .58, "land", lean=20, face="yell", wst="tuck"),
              E("slines", x=.42, y=.58, len=.32, n=8, ys=.5), E("frame", x=.45, y=.5, w=.98, h=.96, to={"w": .82, "h": .8}, v="push in + Fov kick"), E("shake", amp=3),
              topv(.5, .9, .5, .5, 35, ST_MAP()), snd("LaunchWhoosh", 0), snd("WindLoop swell", .2, 1)]),
        beat("Lines stretch", 0.4, "Holds, the shake settles", "35 mm \u00b7 Fov 50 \u203a 42",
             "Straightens up, grins at the camera", "Opening from the tuck",
             "none", "WORLD: the new speed lines run past the old (dashed) length; the forge's TOP SPEED quill lights its 4th pip", "NEW SpeedRush (a short rising whoosh)",
             "\"Faster speed\" as something you see: longer lines",
             [*station(**{**ST3, "g": [4, 4, 2]}, gl=1.0, gi=1, gfl=0, to={"gfl": 1}), hero(.42, .99, .57, "stand", face="grin", look=0, wst="open", open=.78),
              E("slines", x=.42, y=.58, len=.28, gl=.24, n=8, ys=.5, to={"len": .34}), E("span", x=.66, x2=.76, y=.27, v="LONGER"), snd("NEW SpeedRush", 0)]),
        beat("Fact: level", 0.3, "Pans right: the player in the right third", "35 mm \u00b7 Fov 38", "Turns to the fact, grins", "Open",
             "TOP SPEED 4 / 6 pops in beside the player", "UI", "BannerSlam (existing, quiet)", "One fact per beat",
             [*station(**{**ST3, **PAN}), hero(.42, .99, .5, "stand", face="grin", look=-1, wst="open", open=.78, to={"x": .66}, b=.5, e="io"),
              E("tsr", v="TOP SPEED 4 / 6", x=.27, y=.32, s=.085, c="red", glow="#ffb38a", rot=-3, sc=.3, to={"sc": 1}, a=.3, b=.8, e="back"), snd("BannerSlam (quiet)", .3)]),
        beat("Fact: speed", 0.35, "Holds", "35 mm \u00b7 Fov 38", "Thumbs up (arm up), nod", "Open",
             "+6.7 % SPEED slides in under it (speed icon)", "UI", "TimingTick (existing)", "The number behind the longer lines",
             [*station(**{**ST3, "x": .66}), hero(.66, .99, .5, "stand", face="happy", aR=[150, -40], tilt=6, wst="open", open=.78),
              E("tsr", v="TOP SPEED 4 / 6", x=.27, y=.32, s=.085, c="red", glow="#ffb38a", rot=-3),
              E("fact", v="+6.7 % SPEED", icon="speed", x=-.2, to={"x": .08}, b=.45, e="out", y=.48, s=.075, c="white", glow="#ffffff"),
              note("the flight's top-speed cap (MAX_SPEED \u00d7 1.25) stays"), snd("TimingTick", 0)]),
        back_beat(1, (4, 4, 2), 10, wp=35400, st={**ST3, "g": [4, 4, 2]}),
    ],
)

GLIDE_LV = (4, 4, 2)
ST4 = {**STATION_AT, "g": [4, 4, 2], "sws": SCALE(4)}
B4 = dict(
    id="upgrade-glide", file="v2-04-upgrade-glide.html", step="Task 7 (WorkshopBeat.luau), Task 8 (GlideShimmer sound)",
    name="4. Upgrade beat: Glide (the shimmer and the clock)",
    trigger="UPGRADE on GLIDE (level 2 \u203a 3 here)",
    code="Plan Task 7: src/client/Cine/WorkshopBeat.luau; the shimmer is the same effect the flight's glide-out plays (v2-05, Task 4 FlightClient)",
    verdict="Answers the owner (a creative modifier beyond size and speed): the updraft lifts the player, the wings lock flat and shimmer, and a clock ring shows the glide time getting longer, then the facts.",
    now="Nothing in the game glides today: at 0 stamina the flight ends at once.",
    plan="About 2.4 s. The vent lifts the player a stud, the wings spread flat and the glide shimmer runs root to tip; a clock ring round the player fills to the old time and the new quarter second lights up. Facts: level, then glide seconds. Skip and Reduced Motion as on v2-02.",
    beats=[
        press_beat(2, GLIDE_LV, 10, 0.3, wp=35400, st=ST4),
        beat("Lift", 0.35, "3/4 front medium, a slow rise with the player", "35 mm \u00b7 Fov 38",
             "Floats up a stud on the vent's updraft, looks up (gaze up), calm smile", "Half open, rising (open 0.45)",
             "none", "WORLD: the vent's updraft streaks and a few feathers rise", "WindLoop (existing, soft swell)", "Glide is about air: the beat starts in the air",
             [*station(**ST4, gl=.6), hero(.42, .99, .555, "hover", face="smile", up=.6, wst="open", open=.45, to={"y": .93}, e="out"),
              E("streaks", dir="up", n=10, al=.35, sp=1.2), E("bits", kind="feather", c="#ffffff", dir="up", n=6, sz=.025, al=.7),
              topv(.5, .95, .5, .5, 35, ST_MAP()), snd("WindLoop (swell)", 0)]),
        beat("Spread flat", 0.35, "Same; the camera drifts a little sideways with the player", "35 mm \u00b7 Fov 38",
             "Arms out level, leans forward into a glide, eyes half closed (relaxed)", "Locked flat (open 0.55), still",
             "none", "WORLD: the updraft thins", "none", "The glide pose you will see in flight",
             [*station(**ST4, gl=.6), hero(.42, .93, .555, "hover", aL=[95, 0], aR=[95, 0], lean=8, face="happy", wst="open", open=.55, to={"x": .45}),
              topv(.5, .95, .55, .5, 35, ST_MAP(.55))]),
        beat("Shimmer and clock", 0.55, "Same; a slow push in", "35 mm \u00b7 Fov 38 \u203a 34",
             "Glides a body length forward and sinks back to the vent (a soft land), eyes closed, smiling", "Flat; the glide shimmer runs root to tip twice",
             "none", "WORLD: the glide shimmer on the wings; a clock ring round the player fills to 0.50 s (cyan), then the new 0.25 s lights white; the GLIDE quill lights its 3rd pip", "NEW GlideShimmer (an airy chime that rises)",
             "Glide time you can watch get longer",
             [*station(**{**ST4, "g": [4, 4, 3]}, gl=.7, gi=2, gfl=0, to={"gfl": 1}, a=.5, b=1),
              hero(.45, .93, .555, "hover", aL=[95, 0], aR=[95, 0], lean=8, face="happy", wst="open", open=.55, shim=1, to={"y": .99}, a=.6, b=1),
              E("gclock", x=.45, y=.95, r=.26, f0=2 / 12, f=0, to={"f": 3 / 12}, b=.7, v="0.75 s"), E("frame", x=.45, y=.5, w=.98, h=.96, to={"w": .9, "h": .88}, v="push in"),
              topv(.5, .92, .55, .5, 34, ST_MAP(.55)), snd("NEW GlideShimmer", 0)]),
        beat("Fact: level", 0.3, "Pans right: the player in the right third", "35 mm \u00b7 Fov 38", "Turns to the fact, grins", "Settling folded",
             "GLIDE 3 / 6 pops in beside the player", "UI", "BannerSlam (existing, quiet)", "One fact per beat",
             [*station(**{**ST4, **PAN}), hero(.45, .99, .5, "stand", face="grin", look=-1, wst="open", open=.78, to={"x": .66}, b=.5, e="io"),
              E("tsr", v="GLIDE 3 / 6", x=.27, y=.32, s=.085, c="sky", glow="#bff3ff", rot=-3, sc=.3, to={"sc": 1}, a=.3, b=.8, e="back"), snd("BannerSlam (quiet)", .3)]),
        beat("Fact: seconds", 0.35, "Holds", "35 mm \u00b7 Fov 38", "Flaps once, pleased (happy)", "One flap, then folded",
             "0.75 s GLIDE slides in under it (clock icon)", "UI", "TimingTick (existing)", "The number behind the shimmer",
             [*station(**{**ST4, "x": .66}), hero(.66, .99, .5, "stand", face="happy", wst="open", open=.78, flap=1),
              E("tsr", v="GLIDE 3 / 6", x=.27, y=.32, s=.085, c="sky", glow="#bff3ff", rot=-3),
              E("fact", v="0.75 s GLIDE", icon="clock", x=-.2, to={"x": .08}, b=.45, e="out", y=.48, s=.075, c="white", glow="#ffffff"), snd("TimingTick", 0)]),
        back_beat(2, (4, 4, 3), 11, wp=33800, st={**ST4, "g": [4, 4, 3]}),
    ],
)


# ------------------------------------------------------------------------------------------------------------------
# v2-05 the glide-out in flight, then the hand-over to Aeolus' gust (10-motion-storyboards v2-01, shot 1)
# ------------------------------------------------------------------------------------------------------------------
AST = 12
FLY_MAP = [["P", .5, .45, PLAYER]]
GLIDE_HERO = dict(tier=AST, wings=TIERS[AST - 1]["c"][0])
B5 = dict(
    id="glide-out", file="v2-05-glide-out.html", step="Task 4 (FlightClient stamina-zero hand-over, LuckMath.FlightBudget glide, FlightServer distance)",
    name="5. Glide-out in flight, then Aeolus' gust",
    trigger="Stamina hits 0 in flight with Glide above 0 (level 12 here: 3.0 s)",
    code="Plan Task 4: src/client/FlightClient.luau (stamina 0 starts the glide; when it ends, the after-fall hand-over), src/shared/LuckMath.luau FlightBudget (+ glideSeconds \u00d7 maxSpeed \u00d7 0.7), src/server/Systems/FlightServer.luau (distance check). The hand-over matches 10-motion-storyboards v2-01 storm gust",
    verdict="Answers the owner (more creative modifiers that mesh): stamina 0 no longer ends the flight at once; the wings lock flat and shimmer and you glide on, slowing, and the run's distance counts it. When the glide ends, Aeolus' gust takes over exactly as on the after-fall board.",
    now="Today stamina 0 plays a 0.45 s sputter and the after-fall starts at once (v1-12, v1-13; the remake starts with Aeolus' gust, 10-motion-storyboards v2-01).",
    plan="Glide 12 = 3.0 s (0.25 s a level), speed easing from 100 % to 40 %, distance = glide seconds \u00d7 top speed \u00d7 0.7. The stamina bar turns into a glide bar; the wings lock open and shimmer; the camera drops to a low chase, then swings to see the player's face. When the bar empties, the storm-gust board's first shot plays (sputter, thunder, letterbox). Glide 0 goes straight to the gust, as today.",
    beats=[
        beat("Stamina hits 0", 0.4, "Game flight camera behind and above (the last gameplay frame)", "Fov 70 (the game camera)",
             "Back to camera; the flapping stops; head lifts (gaze ahead), calm", "Last flap, then locked open flat (open 0.55)",
             "The stamina bar's last sliver drains; GLIDE! pops over it and the bar refills as a cyan glide bar (3.0 s); the distance counter keeps counting",
             "UI: GLIDE! chip, the bar swap. WORLD: the glide shimmer starts on the wings", "NEW GlideOn (a soft rising chime + wind hush); no sputter",
             "The flight doesn't just stop at 0: a reward you bought kicks in",
             [E("zbg", isl=False, clouds=3, cs=60), E("streaks", dir="in", n=16, al=.35, sp=2.4),
              hero(.5, .55, .55, "flight", back=True, wst="open", flap=True, on=[0, .45], **GLIDE_HERO),
              hero(.5, .55, .55, "flight", back=True, wst="open", open=.55, aL=[95, 0], aR=[95, 0], shim=1, on=[.45, 1], **GLIDE_HERO),
              E("bar", x=.5, y=.86, w=.34, h=.045, f=.08, to={"f": 0}, b=.45, c="#9dff3c", v="STAMINA", on=[0, .45]),
              E("bar", x=.5, y=.86, w=.34, h=.045, f=0, to={"f": 1}, a=.45, b=.8, c="#7fe8ff", v="GLIDE 3.0 s", glow=1, on=[.45, 1]),
              E("chip", v="GLIDE!", x=.5, y=.78, s=.05, c="sky", sc=2, al=0, to={"sc": 1, "al": 1}, a=.45, b=.7, e="back", on=[.45, 1]),
              E("fact", icon="wing", cf=1840, ct=1940, suf=" m", x=.04, y=.08, s=.06, c="sky", glow="#bff3ff"),
              topv(.5, .82, .5, .2, 17, FLY_MAP, view="side"), snd("NEW GlideOn", .45)]),
        beat("Glide: low chase", 1.0, "Drops to a low chase just behind and under the player; the corridor slides below", "28 mm \u00b7 Fov 46",
             "Glide pose: arms out level; looks along the right wing (gaze right), then ahead", "Flat; the shimmer runs root to tip every 0.7 s; a faint white trail off the tips",
             "The glide bar drains 3.0 \u203a 2.0 s; the distance keeps counting", "WORLD: the shimmer, the tip trail; speed lines slow (100 % \u203a 80 %)",
             "NEW GlideShimmer loop (quiet) \u00b7 WindLoop softens", "It looks like gliding, not falling",
             [E("zbg", isl=True, sea=.78, clouds=2, cs=30), E("streaks", dir="in", n=12, al=.3, sp=1.7),
              hero(.5, .55, .55, "flight", back=True, wst="open", open=.55, aL=[95, 0], aR=[95, 0], shim=1, look=.6, own=1, **GLIDE_HERO, kf={"look": [[0, .6], [.6, .6], [.8, 0]]}),
              E("bar", x=.5, y=.86, w=.34, h=.045, f=1, to={"f": .67}, c="#7fe8ff", v="GLIDE", glow=1),
              E("fact", icon="wing", cf=1940, ct=2290, suf=" m", x=.04, y=.08, s=.06, c="sky", glow="#bff3ff"),
              topv(.5, .7, .5, .3, 28, FLY_MAP, view="side"), snd("NEW GlideShimmer (loop)", 0)]),
        beat("Glide: the face", 1.0, "Swings round to a 3/4 front, below the player, looking up at their face against the sky", "35 mm \u00b7 Fov 38",
             "Glide pose seen from the front: eyes half closed, happy; glances down at the clouds, then ahead", "Flat, shimmering",
             "The glide bar drains 2.0 \u203a 1.0 s", "WORLD: shimmer; speed lines slower (80 % \u203a 60 %)", "WindLoop (existing, low)",
             "The character acts in the glide: it feels good",
             [E("zbg", isl=True, sea=.86, clouds=2, cs=20), E("streaks", dir="left", n=8, al=.25, sp=1),
              hero(.55, .5, .6, "flight", wst="open", open=.55, aL=[95, 0], aR=[95, 0], shim=1, face="happy", up=-.3, **GLIDE_HERO, kf={"up": [[0, -.3], [.5, -.4], [.7, .2], [1, .2]]}),
              E("bar", x=.5, y=.86, w=.34, h=.045, f=.67, to={"f": .33}, c="#7fe8ff", v="GLIDE", glow=1),
              E("fact", icon="wing", cf=2290, ct=2600, suf=" m", x=.04, y=.08, s=.06, c="sky", glow="#bff3ff"),
              topv(.62, .2, .5, .5, 35, FLY_MAP, view="side"), snd("WindLoop (low)", 0)]),
        beat("Glide ends", 1.0, "Same angle, a slow drift back", "35 mm \u00b7 Fov 38",
             "The smile fades; glances up and back (gaze up-left), eyes widening: something is coming", "Sag from flat to drooping (open 0.55 \u203a 0.35); the shimmer fades out",
             "The glide bar's last sliver flashes; +1,029 m GLIDE pops beside the distance (the glide's share, server-checked)",
             "UI: the glide fact. WORLD: the shimmer fades; the sky starts to darken", "TimingTick (existing) on the fact \u00b7 a distant thunder (NEW StormGust, rumble)",
             "The glide pays: its distance is part of the run",
             [E("zbg", isl=True, sea=.86, clouds=2, cs=14, dark=0, to={"dark": .2}), E("streaks", dir="left", n=6, al=.2, sp=.7),
              hero(.55, .5, .6, "flight", wst="open", open=.55, to={"open": .35}, aL=[95, 0], aR=[90, 0], shim=1, face="happy", **GLIDE_HERO, kf={"shim": [[0, 1], [.7, 0]], "look": [[0, 0], [.5, 0], [.7, -.7]], "up": [[0, 0], [.5, 0], [.7, .5]]}, on=[0, .55]),
              hero(.55, .5, .6, "flight", wst="open", open=.35, aL=[95, 0], aR=[90, 0], face="wide", look=-.7, up=.5, **GLIDE_HERO, on=[.55, 1]),
              E("bar", x=.5, y=.86, w=.34, h=.045, f=.33, to={"f": 0}, b=.8, c="#7fe8ff", v="GLIDE", glow=1),
              E("fact", icon="wing", v="2,869 m", x=.04, y=.08, s=.06, c="sky", glow="#bff3ff"),
              E("chip", v="+1,029 m GLIDE", x=.17, y=.18, s=.04, c="sky", sc=2, al=0, to={"sc": 1, "al": 1}, a=.55, b=.8, e="back"),
              topv(.62, .2, .5, .5, 35, FLY_MAP, view="side"), snd("TimingTick", .55), snd("NEW StormGust (distant)", .7, 1)]),
        beat("Hand-over: the gust's shot 1", 0.4, "Game flight camera behind and above: storm-gust shot 1 (10-motion-storyboards v2-01)", "Fov 70",
             "POSE sputter: two weak flaps; the head droops, then jerks up at a crack of thunder behind", "Two weak flaps",
             "The empty glide bar flashes red; then the HUD fades as the letterbox bars slide in (0.35 s)",
             "WORLD: wing sputter puffs; the sky darkens 15 \u203a 35 %", "StaminaSputter (existing) \u00b7 WindLoop ducks \u00b7 NEW StormGust (low rumble layer)",
             "The glide hands over to the after-fall story without a cut",
             [E("zbg", isl=False, clouds=3, cs=40, dark=.15, to={"dark": .35}), E("streaks", dir="in", n=16, al=.35, sp=2.2),
              hero(.5, .55, .6, "sputter", back=True, wst="open", flap=True, kf={"tilt": [[0, 0], [.55, 12], [.8, -8], [1, -4]]}, **GLIDE_HERO),
              E("bar", x=.5, y=.84, w=.34, h=.045, f=0, c="#ff5a5a", v="GLIDE"), E("flash", c="#ff3b3b", al=.25, a=.55, b=.85, on=[.55, .85]),
              E("bars", h=0, to={"h": .09}, a=.45, b=1), topv(.5, .8, .5, .2, 17, [["P", .5, .45, PLAYER], ["A", .5, .98, v2.AEOLUS]]),
              snd("StaminaSputter", 0), snd("NEW StormGust (rumble)", .5, 1)]),
        beat("Continues: he looms", 0.6, "Storm-gust shot 2: reverse, ahead of and below the player, back to the cloud", "35 mm \u00b7 Fov 38",
             "POSE lookBackGust: twists to look back; eyes wide", "Open", "none",
             "WORLD: lightning in the cloud", "NEW StormGust (thunder roll)", "Continues on 10-motion-storyboards v2-01 from shot 2",
             [E("zbg", isl=False, clouds=2, cs=30, dark=.42), E("aeolus", x=.27, y=.88, s=.25, rise=0, to={"rise": 1}, b=.65, e="out", mood="glare", cheeks=.1, jars=3),
              hero(.7, .52, .64, "lookBackGust", face="wide", look=-1, wst="open", open=.7, **GLIDE_HERO), bars(),
              note("continues: 10-motion-storyboards v2-01 storm gust, shot 2"), snd("NEW StormGust (thunder roll)", 0)]),
    ],
)


# ------------------------------------------------------------------------------------------------------------------
# v2-06 the five effects on a feather, a jet and a crystal wing
# ------------------------------------------------------------------------------------------------------------------
COLS = ((.18, "featherT"), (.5, "jetT"), (.82, "crystalT"))
FX_ALL = ["trail", "burst", "aura", "halo", "plume"]


def trio(fx, y=.62, s=.42, flap=False, **kw):
    out = []
    for x, pick in COLS:
        out.append(hero(x, y, s, "flight", back=True, wst="open", open=.72, ws=.62, pick=pick, tier=None, wings="#ffffff", fx=fx, flap=flap, own=1, **kw))
    return out


def col_labels():
    return [*[E("chip", v=lab, x=x, y=.07, s=.036, c=c) for (x, _), (lab, c) in zip(COLS, (("FEATHER", "pink"), ("JET", "blue"), ("CRYSTAL", "purple")))],
            *[E("tname", x=x, y=.145, s=.03, pick=p) for x, p in COLS]]


def caption(name, at, tier, what):
    return [E("tsr", v=f"{name} \u00b7 {at} LEVELS", x=.5, y=.86, s=.07, c="gold", glow="#ffe066"),
            E("tsr", v=f"first reachable at tier {tier} \u00b7 {what}", x=.5, y=.94, s=.04, c="white")]


B6 = dict(
    id="effects", file="v2-06-effects.html", step="Task 6 (WorkshopFx.luau; WingMotion calls it, tier effects untouched)",
    name="6. The five effects on a feather, a jet and a crystal wing",
    trigger="Unlocked by total Workshop levels (3 / 9 / 18 / 27 / 36); each switches off in the Workshop",
    code="Plan Task 6: src/client/Flight/WorkshopFx.luau (new): Apply(character, wing, fx, family, trailColor); family from WingMotion STYLE, colour from WingsConfig Colors.Trail; other players read the Workshop attribute",
    verdict="Answers the owner (\"more vfx\", and the halo / feather-glow look he liked in the shop): five effects you earn by training, each drawn per wing family in your wing's own trail colour, added on top of the tier's own effects, never replacing them.",
    now="Today a wing tier's own trail and tip particles are its only effects (WingMotion); training adds none.",
    plan="Feather wings shed feathers, jet wings sparks and crystal wings shards; Mythic Plumage is a glowing edge on all of them. Use the three selects to see any tier of each family. At tier N you can reach at most 3N levels, so Halo Wake (27) needs tier 9 and Mythic Plumage (36) tier 12.",
    beats=[
        beat("An effect unlocks", 0.9, "The screen's effect track (example: Flap Burst at 9 levels)", "UI",
             "In the live frame: gasps, then cheers", "On the stand: the first puff",
             "The medallion swells and lights; NEW EFFECT! slams in; the toggle shows ON; from now on the effect plays wherever you fly",
             "UI: medallion pop and glow. WORLD (live frame): the burst", "Fanfare (existing, short) + BannerSlam",
             "Effects are unlocked by training, not bought",
             [E("bg", v="ui"), E("fxtrack", x=.5, y=.62, w=.9, h=.26, total=8, to={"total": 9}, b=.3, pop=1, popk=0, a=.3, kf={"popk": [[0, 0], [.3, 0], [.8, 1]]}),
              E("chip", v="NEW EFFECT!", x=.5, y=.3, s=.07, c="pink", rot=-6, sc=2, al=0, to={"sc": 1, "al": 1}, a=.35, b=.6, e="back"),
              E("tsr", v="FLAP BURST", x=.5, y=.18, s=.08, c="pink", glow="#ff8cc6", al=0, to={"al": 1}, a=.45, b=.7), snd("Fanfare (short)", .35)]),
        beat("Feather Trail", 0.9, "Three chase cams side by side, behind and above each flyer", "Fov 70 (flight)",
             "Flying away from the camera, steady", "Open, gliding between beats",
             "none", "WORLD: a thicker ribbon in the trail colour off each tip, shedding feathers / sparks / shards; the tier's own thin trail stays", "none (visual only)",
             "Your trail is yours: it follows your wing's own colour",
             [E("bg", v="sky"), *trio(["trail"]), *col_labels(), *caption("FEATHER TRAIL", 3, 1, "a thicker tip trail")]),
        beat("Flap Burst", 0.9, "Same", "Fov 70",
             "Flapping (as on launch and each training flap)", "Flapping",
             "none", "WORLD: each downstroke puffs feathers / sparks / shards off the wings", "WingFlap / WingJet / WingCrystal (existing) + a soft puff layer",
             "Every flap feels stronger",
             [E("bg", v="sky"), *trio(["burst"], flap=True), *col_labels(), *caption("FLAP BURST", 9, 3, "on launch and every training flap")]),
        beat("Wing Aura", 0.9, "Same", "Fov 70", "Gliding", "Open",
             "none", "WORLD: a soft glow round the wings with a few turning sparkles (the shop's feather-glow look), in flight and in the hub", "none (visual only)",
             "The halo glow the owner liked in the shop, on your own wings",
             [E("bg", v="sky"), *trio(["aura"]), *col_labels(), *caption("WING AURA", 18, 6, "a glow round the wings, in flight and in the hub")]),
        beat("Halo Wake", 1.0, "Same; each flyer passes a Star Ring", "Fov 70", "Flies through the ring", "Open",
             "none", "WORLD: as you pass a Star Ring, a ring in your trail colour is left behind and grows, with feathers / sparks / shards round it", "RingChime (existing) + a shimmer tail",
             "Rings feel like a reward each time",
             [E("bg", v="sky"),
              *[E("starring", x=x, y=.42, r=.05, to={"r": .2, "y": .52}, b=.45, e="in", on=[0, .5]) for x, _ in COLS],
              *trio(["halo"]),
              *[E("halo", x=x, y=.52, r=.16, u=0, to={"u": 1}, a=.45, b=1, pick=p, on=[.45, 1]) for x, p in COLS],
              *col_labels(), *caption("HALO WAKE", 27, 9, "a ring left behind at every Star Ring")]),
        beat("Mythic Plumage", 0.9, "Same", "Fov 70", "Gliding", "Open",
             "none", "WORLD: a glowing edge in the trail colour runs round every feather / panel / shard, pulsing slowly", "none (visual only)",
             "The top reward reads from across the hub",
             [E("bg", v="sky"), *trio(["plume"]), *col_labels(), *caption("MYTHIC PLUMAGE", 36, 12, "glowing edge feathers")]),
        beat("All five, and the switches", 1.2, "Same; then the effect track comes up from the bottom", "Fov 70",
             "Gliding", "Open",
             "The effect track with all five ON; Wing Aura is switched OFF: its glow fades from all three. Other players see your effects as you set them",
             "WORLD: all five, then four. UI: the toggle", "UIClick (existing) on the toggle",
             "Each one can be switched off, as the design promises",
             [E("bg", v="sky"), *[dict(h, on=[0, .55]) for h in trio(FX_ALL)], *[dict(h, on=[.55, 1]) for h in trio(["trail", "burst", "halo", "plume"])],
              *col_labels(), E("fxtrack", x=.5, y=.88, w=.84, h=.2, total=36, off=[], kf={"y": [[0, 1.2], [.3, .88]]}, on=[0, .55]),
              E("fxtrack", x=.5, y=.88, w=.84, h=.2, total=36, off=[2], on=[.55, 1]), E("cursor", x=.6, y=.98, to={"x": .52, "y": .84}, b=.5, clicks=1, at=.52), snd("UIClick", .55)]),
    ],
)
B6["controls"] = {f"{fam}T": {"type": "select", "label": f"{fam.capitalize()} wing", "options": [OPT(t) for t in FAM_TIERS[fam]],
                                "value": OPT(next(t for t in FAM_TIERS[fam] if t["n"] == n))} for fam, n in (("feather", 6), ("jet", 4), ("crystal", 7))}


# ------------------------------------------------------------------------------------------------------------------
# v2-07 the station: the forge with the flap game's parts, training on it, the wing stand, the TRAIN popup
# ------------------------------------------------------------------------------------------------------------------
WIDE = dict(x=.515, y=.89, s=.7)


def fpt(sx, sy, z, o=WIDE):
    """A stud point of the forge -> panel fractions (the projection R.forge uses)."""
    k = o["s"] * 180 / 18
    return round(o["x"] + (sx + z * 0.45) * k / 320, 4), round(o["y"] - (sy + z * 0.3) * k / 180, 4)


def co(v, sub, x, y, pt, side="l", c=None):
    return E("callout", v=v, sub=sub, x=x, y=y, x2=pt[0], y2=pt[1], side=side, **({"c": c} if c else {}))


CALLOUTS = [
    co("TrainTowerPrize", "glowing feather, 14 studs up", .01, .2, fpt(0, 14, 0), "r"),
    co("GaugeWingSize, -TopSpeed, -Glide", "three quills, a pip a level", .01, .42, fpt(-5.8, 4.2, 3.0), "r"),
    co("TrainTowerFan / Tint", "vent kept; lip in pen colour", .01, .76, fpt(-2.6, 0, 0), "r"),
    co("TrainTowerStar1Glow..5", "crest stars on the crown", .99, .08, fpt(0.6, 15.4, 6.4), "l"),
    co("TrainTowerGlow", "hearth, Tailwind colour", .99, .27, fpt(0.4, 2.6, 6.4), "l"),
    co("WingStand + WingMount", "your wings, size, effects", .99, .44, fpt(6.6, 5.2, 1.6), "l"),
]
STATION_MAP = [["P", .5, .7, PLAYER], ["F", .5, .3, FORGE_C], ["S", .8, .6, STAND_C], ["G", .22, .45, "#3fd2ff"]]
PARTS = [("TrainTower (forge, wings, chimney, crown, bracket)", "1"), ("TrainTowerFan", "1"), ("TrainTowerPrize (the feather)", "1"),
         ("TrainTowerStar1Glow..5", "5"), ("TrainTowerGlow (hearth)", "1"), ("WingStand (its plinth is the Tint)", "1"),
         ("GaugeWingSize, GaugeTopSpeed, GaugeGlide", "3"), ("station sign + TrainRoot (unchanged)", "13"), ("total a pen (cap 26)", "26")]
B7 = dict(
    id="station", file="v2-07-station.html", step="Task 5 (tools/art/hub_workshop.py, Plots.luau, OfferCard.luau)",
    name="7. The Wing Workshop station and the TRAIN popup",
    trigger="Built in front of every pen (WorldConfig.Train); the popup: OfferCard's Train offer",
    code="Plan Task 5: tools/art/hub_workshop.py (new, headless Blender like hub_train.py), src/server/WorldBuilder/Plots.luau (Props \"Workshop\"), src/client/TrainingClient.luau rig table (names kept), src/client/UI/OfferCard.luau (Train tile), assets/uploads.json, gate0 rows 408-436",
    verdict="Answers the owner: \"Remake the models needed for the training\" (the Star Climb tower is replaced by a mythic feather forge, not re-dressed), the open Star Climb mark (\"related to flying ... models have to be high quality\"), and \"the popup uses the training station's model instead of the icon\".",
    now="Today the Star Climb tower: a crescent mast over the wind vent with a prize star and five crest stars (TrainTower, 10 parts); the TRAIN popup shows the Wing Power icon.",
    plan="A white-marble feather forge with gold trim, 6.4 studs behind the vent: marble wings spread from its shoulders, a hearth that glows in your Tailwind level's colour, a chimney whose gold bracket holds the glowing feather over the vent (the climb target), five crest stars on its crown, three quill gauges and the wing stand. The flap game is unchanged and its parts keep their names. The popup's tile shows this model turning, outlined like the menu pets.",
    beats=[
        beat("The forge", 1.4, "Wide 3/4 from the plaza at eye height; a slow orbit", "24 mm \u00b7 Fov 53",
             "On the vent: looks up at the glowing feather (gaze up), hands on hips", "Folded; on the stand: Galaxy wings \u00d71.075 with Feather Trail",
             "none", "WORLD: the hearth flickers; the feather spins and bobs; the fan turns under the slats; crest stars 1-2 lit", "AmbienceHub (existing) + a soft fire crackle loop (NEW WorkshopForge, idle layer)",
             "A station that says wings and flight, high quality, unique to this game",
             [E("bg", v="hub"), E("forge", **WIDE, tier=GAL, g=[3, 3, 2], stfx=["trail"], lit=2, sign=1),
              hero(.515, .89, .2, "stand", up=.7, look=.1, face="awe", wst="fold", aL=[38, -40], aR=[38, -40]),
              *CALLOUTS, E("frame", x=.5, y=.5, w=.98, h=.96, v="slow orbit"), topv(.5, .95, .5, .4, 24, STATION_MAP, pos="br")]),
        beat("Parts and budget", 1.0, "Same, held", "24 mm \u00b7 Fov 53", "Unchanged", "Unchanged",
             "none (a planning card)", "none", "none",
             "Fits the hub rules: nothing collides, at most 26 parts a pen",
             [E("bg", v="hub"), E("forge", **WIDE, tier=GAL, g=[3, 3, 2], stfx=["trail"], lit=2, sign=1), E("dim", c="#0c121e", al=.45),
              E("slab", x=.5, y=.5, w=.86, h=.86, depth=.02),
              E("tsr", v="PARTS A PEN", x=.5, y=.15, s=.06, c="gold", glow="#ffe066"),
              *[E("tsr", v=name, x=.12, y=.25 + i * .072, s=.04, c="white", align="left") for i, (name, _) in enumerate(PARTS)],
              *[E("tsr", v=n, x=.88, y=.25 + i * .072, s=.045, c="gold" if i == len(PARTS) - 1 else "white", align="right") for i, (_, n) in enumerate(PARTS)],
              note("today 23 a pen: tower 10, sign 12, root 1")]),
        beat("Training on it: the climb", 1.3, "3/4 front medium on the vent, the feather above; the training camera (WorldConfig.Train.Cam)", "35 mm \u00b7 Fov 38",
             "Flaps hard and rises in the updraft (Climb 5.5 studs at a full gauge), eyes on the feather above (gaze up), straining, then a cheer as the wings touch it",
             "Flapping (training flaps); Flap Burst puffs on each downstroke",
             "Training HUD: WING POWER 41.8K (the balance), the gust tube filling with the prize star at its top and five stars beside it, FLAP; at the bottom NEXT UPGRADE: GLIDE 3, 1.2K / 1.6K and WORKSHOP",
             "WORLD: updraft streaks; at the top a Mega Gust: the feather flashes and swells, a burst, crest star 3 lights", "WingFlap (existing) per flap \u00b7 Whirl + Fanfare (existing) on the Mega Gust",
             "The flap game stays as it is, now under the feather; the HUD points at the next upgrade",
             [*station(x=.4, y=1.0, s=1.05, lit=2, kf={"lit": [[0, 2], [.85, 2], [.86, 3]], "flash": [[0, 0], [.85, 0], [.9, 1], [1, .4]]}, g=[3, 3, 2]),
              hero(.4, 1.0, .3, "hover", up=.8, face="strain", wst="open", flap=1, fx=["trail", "burst"], kf={"y": [[0, 1.0], [.85, .68], [1, .7]]}),
              E("burst", x=.4, y=.2, r=.25, c="#8ff0ff", a=.85, b=1, on=[.85, 1]),
              E("streaks", dir="up", n=10, al=.35, sp=1.4),
              E("wpill", v="41.8K", x=.1, y=.08, s=.05),
              E("bar", x=.92, y=.53, w=.045, h=.46, f=.2, to={"f": 1}, b=.85, c="#9dff3c", glow=1),
              E("fact", v="", icon="star", x=.92, y=.24, s=.07),
              *[E("fact", v="", icon="star", x=.865, y=.36 + i * .075, s=.03) for i in range(5)],
              E("btn", v="FLAP", c="lime", x=.88, y=.88, w=.15, h=.11, fs=.45),
              E("bar", x=.4, y=.94, w=.44, h=.04, f=.75, c="#ffc02e", v="NEXT UPGRADE: GLIDE 3 \u00b7 1.2K / 1.6K"),
              E("btn", v="WORKSHOP", c="purple", x=.71, y=.93, w=.15, h=.075, fs=.4),
              topv(.55, .95, .5, .4, 35, STATION_MAP, pos="bl"), snd("WingFlap per flap", 0), snd("Whirl + Fanfare (Mega Gust)", .85, 1)]),
        beat("The wing stand", 0.9, "Close on the wing stand and the quills, eye level", "50 mm \u00b7 Fov 27",
             "Off frame (training on the vent): each flap puffs the stand's wings too", "On the stand: \u00d71.075, Feather Trail; a puff on each of your flaps",
             "none", "WORLD: the stand's wings show your size and your unlocked effects; the quills show your levels (3 / 3 / 2 of 6)", "none",
             "Your wings on show at your pen, for other players too",
             [E("bg", v="hub"), E("forge", x=.38, y=1.02, s=.95, stand=False, gauge=False, gl=.6), E("dim", c="#e8f6ff", al=.3),
              E("rack", x=.24, y=.97, s=1.5, g=[3, 3, 2]), E("stand", x=.66, y=.97, s=1.45, tier=GAL, sws=SCALE(3), stfx=["trail", "burst"], sflap=1),
              co("GaugeWingSize, -TopSpeed, -Glide", "3 / 3 / 2 of 6 lit", .01, .1, (.24, .5), "r"),
              co("WingStand + WingMount", "what the live frame looks at", .965, .1, (.66, .55), "l")]),
        beat("TRAIN popup: today", 0.6, "The hub, the popup under the top edge", "UI", "Off frame", "n/a",
             "Today's card: TRAIN YOUR WINGS! with the Wing Power icon in the tile", "UI", "Notify (existing)",
             "The before, so the change is clear",
             [E("bg", v="hub"), E("dim", c="#0c121e", al=.2), E("offer", x=.5, y=.24, w=.62, h=.36, icon=1),
              E("tsr", v="TODAY: AN ICON", x=.5, y=.62, s=.06, c="grey")]),
        beat("TRAIN popup: the station", 1.1, "The hub, the popup under the top edge", "UI",
             "Off frame", "The model's stand shows your wings",
             "The card drops in (back ease); the tile shows the Workshop station turning slowly, in a thick ink outline with a soft shadow (Kit.popOut, like the menu pets), on the gold tile with turning rays",
             "UI: a ViewportFrame with the station model (a copy of Props.Workshop), lit like the menu pets", "Notify (existing)",
             "\"The popup uses the training station's model instead of the icon\"",
             [E("bg", v="hub"), E("dim", c="#0c121e", al=.2), E("offer", x=.5, y=-.2, to={"y": .3}, b=.35, e="back", w=.74, h=.5),
              E("tsr", v="NOW: THE STATION, TURNING", x=.5, y=.7, s=.06, c="gold", glow="#ffe066", al=0, to={"al": 1}, a=.4, b=.7)]),
        beat("Tap TRAIN", 0.7, "The popup, then the camera flies to your pen", "UI, then the hub camera",
             "Arrives at the vent (Kit.goTo \"Train\")", "n/a", "TRAIN squashes; the card slides up and away; the camera starts toward the pen's Workshop",
             "UI only", "UIClick (existing) + LaunchWhoosh (soft)", "One tap from the popup to the flap game",
             [E("bg", v="hub"), E("dim", c="#0c121e", al=.2, to={"al": 0}, a=.4), E("offer", x=.5, y=.3, w=.74, h=.5, kf={"press": [[0, 0], [.2, 1], [.35, 0]], "y": [[0, .3], [.35, .3], [.8, -.4]]}),
              E("cursor", x=.7, y=.62, touch=1, clicks=1, at=.15), snd("UIClick", .15), snd("LaunchWhoosh (soft)", .4, 1)]),
    ],
)


# ------------------------------------------------------------------------------------------------------------------
# v2-08 the Sky Tree's Tailwind, and the "locked until tier N" state
# ------------------------------------------------------------------------------------------------------------------
SKY = dict(x=.365, y=.56, w=.67, h=.74)
CAP_LV = (6, 4, 3)
B8 = dict(
    id="tailwind-and-locks", file="v2-08-tailwind-and-locks.html", step="Task 7 (SkyTreeScreen Tailwind label; WorkshopScreen locked state), Task 3 (caps on the server)",
    name="8. Tailwind in the Sky Tree, and \"locked until tier N\"",
    trigger="Opening the Sky Tree; a Workshop stat at its tier's cap; buying the next wing tier",
    code="Plan Task 7: src/client/UI/SkyTreeScreen.luau (Training branch shown as \"Tailwind\"; the data key stays Training), src/client/UI/OfferCard.luau, src/client/UI/ScreenKit.luau (Kit.trainUpgrade text); WorkshopScreen locked state. Task 3: WorkshopConfig.Cap(tier) on the server",
    verdict="Answers the owner (\"make sure those features mesh well and dont overlap with our skill tree\"): money buys the Sky Tree (pens and pets, plus Tailwind, how fast you earn Wing Power); Wing Power buys the Workshop (wings and flight). And each wing tier you buy raises every stat's cap, so the Workshop never makes the next wing pointless.",
    now="Today the Sky Tree's Wings branch is called TRAINING, the same word as the flap game; Wing Power can't be spent.",
    plan="The branch keeps its 15 levels and values and reads TAILWIND everywhere a player sees it (tree, side card, offer card, upgrade toast). In the Workshop a stat at the cap shows LOCKED UNTIL TIER N; buying that wing tier opens the next level of all three stats.",
    beats=[
        beat("The split", 1.3, "A planning card", "UI", "n/a", "n/a",
             "Two columns: MONEY buys the SKY TREE (your pens and pets): Income, Luck, Bag, Space, and TAILWIND. WING POWER buys the WORKSHOP (your wings and flight): Wing Size, Top Speed, Glide, and the effects. An arrow: Tailwind earns Wing Power faster",
             "none", "none", "No overlap: one currency, one shop each",
             [E("bg", v="ui"),
              E("slab", x=.255, y=.53, w=.44, h=.8, f="#3cc85a", f2="#1f8a3a", depth=.02), E("slab", x=.745, y=.53, w=.44, h=.8, depth=.02),
              E("tsr", v="MONEY", x=.255, y=.21, s=.065, c="lime", glow="#d8ff6a"), E("tsr", v="SKY TREE", x=.255, y=.31, s=.08, c="white"),
              E("tsr", v="your pens and pets", x=.255, y=.39, s=.04, c="white"),
              *[E("chip", v=v, x=.255, y=.48 + i * .085, s=.042, c=c) for i, (v, c) in enumerate((("INCOME", "lime"), ("LUCK", "purple"), ("BAG \u00b7 SPACE", "purple"), ("TAILWIND", "blue")))],
              E("tsr", v="WING POWER", x=.745, y=.21, s=.065, c="gold", glow="#ffe066"), E("tsr", v="WORKSHOP", x=.745, y=.31, s=.08, c="white"),
              E("tsr", v="your wings and flight", x=.745, y=.39, s=.04, c="white"),
              *[E("chip", v=v, x=.745, y=.48 + i * .085, s=.042, c=c) for i, (v, c) in enumerate((("WING SIZE", "gold"), ("TOP SPEED", "red"), ("GLIDE", "sky"), ("5 EFFECTS", "pink")))],
              E("arrow", x=.36, y=.735, x2=.56, y2=.22, cv=-.25, c="#7fd8ff", lw=2, al=0, to={"al": 1}, a=.4, b=.7),
              E("tsr", v="earns Wing Power faster", x=.5, y=.62, s=.035, c="sky", rot=-30, al=0, to={"al": 1}, a=.5, b=.8)]),
        beat("Sky Tree: the branch's new name", 1.0, "The Sky Tree screen", "UI", "n/a", "n/a",
             "The Wings branch's label TRAINING is struck and replaced by TAILWIND (a pop); its node, 3 / 15, is unchanged",
             "UI", "UIClick (existing)", "\"Training\" now names only the flap game",
             [E("bg", v="hub"), E("dim", c="#0c121e", al=.72), E("skytree", **SKY, rn=0, to={"rn": 1}, b=.8),
              E("tsr", v="Sky Tree", x=.035, y=.1, s=.085, c="sky", glow="#bff3ff", rot=-3, align="left"), E("wpill", v="$49K", x=.37, y=.19, s=.045)]),
        beat("The Tailwind card", 0.9, "The Sky Tree screen", "UI", "n/a", "n/a",
             "Pick the node: the side card reads TAILWIND \u00b7 WINGS UPGRADE \u00b7 LEVEL 3 / 15 \u00b7 UPDRAFT \u203a THERMAL \u00b7 +8/s \u203a +16/s \u00b7 Wing Power a second while you train \u00b7 BUY $9K (ShopConfig values unchanged)",
             "UI: the card slides in", "UIClick (existing)", "Same values as today; only the name changes",
             [E("bg", v="hub"), E("dim", c="#0c121e", al=.72), E("skytree", **SKY, rn=1, hl="tail"), E("tsr", v="Sky Tree", x=.035, y=.1, s=.085, c="sky", glow="#bff3ff", rot=-3, align="left"),
              E("wpill", v="$49K", x=.37, y=.19, s=.045), E("tcard", x=1.2, to={"x": .845}, b=.45, e="out", y=.53, w=.25, h=.74, rot=2),
              E("cursor", x=.5, y=.7, to={"x": .37, "y": .3}, b=.4, clicks=1, at=.4)]),
        beat("At the cap: locked until tier 7", 1.0, "The Workshop screen", "UI",
             "In the live frame: looks at the locked card, a small shrug (sigh)", "On the stand: \u00d71.15 (Wing Size 6, the cap for tier 6)",
             "WING SIZE at 6 / 6 on tier 6: pips 7-12 dark; the button is replaced by a lock: LOCKED UNTIL TIER 7. Top Speed (4 / 6) and Glide (3 / 6) still buy",
             "UI only", "UIError (existing, soft) on a tap of the lock", "The cap is visible, with the way past it",
             [E("bg", v="hub"), *screen(lv=CAP_LV, total=13, live_kw=dict(pose="sigh", face="sad", look=-.8, sws=SCALE(6))),
              E("cursor", x=.3, y=.95, to={"x": .2, "y": .64}, b=.5, clicks=1, at=.7), snd("UIError (soft)", .7)]),
        beat("The tip", 0.8, "The Workshop screen", "UI", "In the live frame: looks toward the Wing Shop (gaze screen right)", "Unchanged",
             "A tip by the lock: \"Buy Magma Core Wings (tier 7) to raise every stat's cap to 7\"", "UI", "none",
             "The cap points to the wing ladder, the main goal",
             [E("bg", v="hub"), *screen(lv=CAP_LV, total=13, live_kw=dict(look=.9, face="smile", sws=SCALE(6))),
              E("slab", x=.23, y=.53, w=.42, h=.13, depth=.01, f="#2b1b5e", f2="#22164c", sc=.3, to={"sc": 1}, b=.4, e="back"),
              E("tsr", v="Buy Magma Core Wings (tier 7)", x=.23, y=.505, s=.036, c="gold", al=0, to={"al": 1}, a=.3, b=.5),
              E("tsr", v="to raise every stat's cap to 7", x=.23, y=.555, s=.032, c="white", al=0, to={"al": 1}, a=.35, b=.55)]),
        beat("Buy tier 7", 0.8, "The Wing Shop screen (today's)", "UI", "n/a", "Magma Core Wings (crystal, tier 7)",
             "The tier 7 card's buy: $1.1B, then EQUIPPED (unchanged flow)", "UI", "Purchase (existing)", "The wing tier stays the big purchase",
             [E("bg", v="hub"), E("dim", c="#0c121e", al=.72), E("slab", x=.5, y=.55, w=.9, h=.72, depth=.02),
              E("tsr", v="Wings", x=.06, y=.12, s=.085, c="white", rot=-3, align="left"),
              E("wcard", x=.2, y=.55, w=.25, h=.62, tier=6, eq=1, on=[0, .55]), E("wcard", x=.2, y=.55, w=.25, h=.62, tier=6, own=1, on=[.55, 1]),
              E("wcard", x=.5, y=.55, w=.25, h=.62, tier=7, press=0, kf={"press": [[0, 0], [.3, 1], [.45, 0]]}, on=[0, .55]),
              E("wcard", x=.5, y=.55, w=.25, h=.62, tier=7, eq=1, on=[.55, 1]), E("wcard", x=.8, y=.55, w=.25, h=.62, tier=8),
              E("cursor", x=.6, y=.95, touch=1, clicks=1, at=.25, to={"x": .52, "y": .82}, b=.25), snd("Purchase", .3)]),
        beat("The caps rise", 1.2, "The Workshop screen", "UI",
             "In the live frame: wearing the new wings, cheers (arms up)", "On the stand: Magma Core Wings (crystal) at \u00d71.15",
             "Back in the Workshop: across the three cards the 7th pip unlocks one card after another (the lock breaks with a small burst); WING SIZE reads 6 / 7 and its UPGRADE returns",
             "UI: lock bursts. WORLD (live frame): the new wings", "GateShatter (existing, light) per lock",
             "Buying a wing tier always opens more Workshop levels",
             [E("bg", v="hub"), *screen(lv=CAP_LV, cap=7, total=13, card_kw={i: dict(cap=6, kf={"cap": [[0, 6], [a, 6], [a + .01, 7]]}) for i, a in enumerate((.25, .45, .65))},
                                       live_kw=dict(tier=7, pose="cheer", face="grin", sws=SCALE(6), cap1="Magma Core Wings")),
              *[E("burst", x=x, y=.56, r=.12, c="#ffd23f", a=a, b=a + .3, on=[a, a + .3]) for x, a in ((.155, .25), (.365, .45), (.575, .65))],
              E("chip", v="CAPS 7", x=.37, y=.94, s=.04, c="gold", sc=0, to={"sc": 1}, a=.7, b=.95, e="back"), snd("GateShatter (light) \u00d73", .25)]),
    ],
)

BOARDS = [B1, B2, B3, B4, B5, B6, B7, B8]


def card(b, page, js):
    e = html.escape
    ctrl = v1.controls(b)
    ctrl["guides"] = {"type": "toggle", "label": "Guides: camera map, notes, sounds, part callouts", "value": True}
    ctrl.update(b.get("controls", {}))
    head = "<!--CONTROLS\n" + json.dumps(ctrl, indent=1) + "\n-->\n"
    spec = {"id": b["id"], "name": b["name"], "bg": "hub", "zone": v2.ZONE_NAMES[0], "beats": b["beats"], "tiers": TIERS,
            "picks": {k: v["value"] for k, v in b.get("controls", {}).items()}}
    for key, val in {"NAME": e(b["name"]), "STATUS": e(b["status"]), "CLS": v1.STATUS[b["status"]], "TRIGGER": e(b["trigger"]),
                     "AREA": "Wing Workshop (training remake)", "CODE": e(b["code"]), "VERDICT": e(b["verdict"]), "NOW": e(b["now"]),
                     "PLAN": e(b["plan"]), "NOWTITLE": "TODAY (FROM THE CODE)"}.items():
        page = page.replace("{{" + key + "}}", val)
    return head + page.replace("__SPEC__", json.dumps(spec).replace("</", "<\\/")).replace("__JS__", js)


def check_controls(path):
    """Every CONTROLS header parses, and each control is a range, toggle or select with a value it allows."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"<!--CONTROLS\n(.*?)\n-->\n", text, re.S)
    assert m, f"{path.name}: no CONTROLS header"
    ctrl = json.loads(m[1])
    for k, c in ctrl.items():
        if c["type"] == "range":
            assert c["min"] <= c["value"] <= c["max"] and c["step"] > 0, f"{path.name}: {k} out of range"
        elif c["type"] == "toggle":
            assert isinstance(c["value"], bool), f"{path.name}: {k} not a bool"
        elif c["type"] == "select":
            assert c["value"] in c["options"], f"{path.name}: {k} value not an option"
        else:
            raise AssertionError(f"{path.name}: {k} has type {c['type']}")
    return len(ctrl)


def check_extra(boards):
    errors = []
    for b in boards:
        for i, bt in enumerate(b["beats"], 1):
            for k in ("lens", "wings", "why"):
                if not bt.get(k):
                    errors.append(f"{b['id']} beat {i}: missing {k}")
    return errors


CALLS = [
    "Example player on every board: Galaxy Starlight Wings (tier 6, feather), so each stat's cap is 6; Wing Size 3, Top Speed 3, Glide 2 (8 of 36), Wing Power 48.2K. Costs are the plan's placeholder 100 \u00d7 4^(level - 1) until Task 3's sim.",
    "The Workshop window's right card is a live frame: a cut-out in the backdrop where the camera frames the pen's real wing stand, because effects (ParticleEmitters) don't render in a ViewportFrame. It keeps TSR's grid-left, card-right layout.",
    "One Wing Size level is only 2.5 %, so its beat swells the wings to \u00d71.3 for 0.15 s and settles, with the old size as a dashed outline. Top Speed's beat shows the new speed lines past the old (dashed) length; Glide's beat shows a clock ring round the player.",
    "Facts in each beat: level, then the value (Wing Size adds stamina as a third). The window slides off left and right for the beat and back after it, like the Sky Tree's buy scene.",
    "v2-05 shows Glide 12 (3.0 s) on Astral Glass Wings (tier 12, the only tier that reaches it) so the glide reads at full length; the facts use distance = glide seconds \u00d7 top speed \u00d7 0.7 = +1,029 m.",
    "The glide-out hands over to the storm-gust board's first shot unchanged (sputter, thunder, letterbox), with the empty glide bar in place of the stamina bar.",
    "Effects per family: feathers, sparks, shards; Mythic Plumage is a glowing edge on all; Wing Aura uses the shop's feather-glow look the owner liked. They sit on top of the tier's own thin trail.",
    "The forge stands where the Star Climb mast stood (6.4 studs behind the vent); marble wings spread from its shoulders, and a gold bracket from its chimney holds the glowing feather (TrainTowerPrize) 14 studs over the vent, inside the prize star's gold setting; the HUD's gust tube keeps the prize star as its goal.",
    "Gauges are three quills in a gold rack (12 pips each). The wing stand's plinth takes the pen colour (the Tint), because forge 9 + stand 1 + quills 3 + sign 12 + root 1 would be 27 parts a pen with a separate Tint; 26 is the cap.",
    "The station sign reads WING WORKSHOP and its prompt opens the Workshop screen; the flap game and its +N / FLAP sign stay.",
    "The Tailwind card keeps the Training icon and values; level names (Updraft, Thermal...) come from ShopConfig.Training.Names. The lock's tip names the next wing tier, and the Wing Shop flow is unchanged.",
]


def index_md():
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    lines = [
        "# Wing Workshop storyboards (v2, design 2026-12-19)",
        "",
        "The owner's gate for the Wing Workshop (training remake): nothing is built in the game until these boards are OK.",
        "Play each card, retime any beat with its slider, turn Guides off for a clean frame, switch the three wing selects on",
        "v2-06 to see any tier of each family, and mark Needs edit on any beat.",
        "",
        "Design: `docs/superpowers/specs/2026-12-19-wing-workshop-design.md`. Plan: `docs/superpowers/plans/2026-12-19-wing-workshop.md`",
        "(Task 1). Rebuild the cards with `python tools/workshop_boards.py` (it reuses `tools/storyboard_cards.py` and `tools/storyboard_v2.py`).",
        "Wing tiers and families are read from `WingsConfig.luau` and `WingMotion.luau` STYLE when the cards are built.",
        "",
        "| # | Board | What happens | Length | Plan task that builds it |",
        "|---|-------|--------------|--------|--------------------------|",
    ]
    for b in BOARDS:
        total = sum(x["d"] for x in b["beats"])
        lines.append(f"| {b['file'].split('-')[1]} | `{b['file']}`: {cell(b['name'])} | {cell(', '.join(x['n'] for x in b['beats']))} | {total:.1f} s | {cell(b['step'])} |")
    lines += ["", "Each beat's table gives the shot and camera, the character's pose and gaze, the wings, the UI on that beat, the",
              "VFX and where they render (UI layer or world), the sound, and how the beat answers the owner.", "",
              "## Calls made where the design left a choice", ""] + [f"- {c}" for c in CALLS] + [""]
    return "\n".join(lines)


def main():
    page, js = build_page()
    for b in BOARDS:
        b["status"] = STATUS
        b.setdefault("area", "Wing Workshop")
    errors = v1.check(BOARDS) + check_extra(BOARDS)
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    OUT.mkdir(parents=True, exist_ok=True)
    paths = []
    for b in BOARDS:
        p = OUT / b["file"]
        p.write_text(card(b, page, js), encoding="utf-8")
        paths.append(p)
    n = sum(check_controls(p) for p in paths)
    (OUT / "v2-index.md").write_text(index_md(), encoding="utf-8")
    print(f"wrote {len(paths)} Workshop cards + v2-index.md to {OUT.relative_to(ROOT)}; {n} controls parsed")
    if "--no-smoke" not in sys.argv and not v1.smoke(paths):
        sys.exit(1)


if __name__ == "__main__":
    main()
