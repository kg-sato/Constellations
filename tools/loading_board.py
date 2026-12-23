"""Loading screen v7 -> a playable review card. Owner, 2026-12-21, on v6: "Make the fly and save pets character on the bottom
be 3D in terms of how he flys. and when it fully loads he approaches the player and flies into them". So the player now flies
a path in depth: he comes in from far off, weaves nearer and farther as he climbs, banks into his turns and is seen from the
side the camera really faces (tools/flyer_sprite.py captures him from a grid of directions), and at 100% he turns toward the
camera and flies into it. Before that, on v5: Owner, 2026-12-21, on v5: "what is that loop? Looks very poor and not high
quality. Do research". What the top games' screens share (Bubble Gum Simulator Infinity, Pet Simulator 99, Blox Fruits, the
Fishing Master sheet in the vault): a sculpted logo is the one big thing, a soft lit picture with depth behind it, and one well
made bar. So: the logo (tools/art/logo_v6.py), the player's real avatar climbing the sky as the game loads
(tools/flyer_sprite.py), clouds rushing past in depth (tools/art/block_puffs.py), the bar with the percent. No loop, no dashes.
    python tools/loading_board.py <folder of cloud_*.png> <folder of flyer_sprite.py's views> <folder of logo text.png, wing.png>"""
import base64
import io
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import distance_transform_edt

FONT = next((pathlib.Path.home() / "AppData/Local/Roblox/Versions").glob("*/content/fonts/FredokaOne-Regular.ttf"))  # the game's own font
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "canvas" / "8-loading-screen" / "v7-3d-flight.html"
CLOUDS, FLYER, LOGO = map(pathlib.Path, sys.argv[1:4])
INK = (14, 28, 96)
EDGE = 4  # the dark edge round the player, in pixels of a capture at 45 pixels per stud


def webp(im, q=88):
    b = io.BytesIO()
    im.save(b, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def box(im, t=8):
    return im.getchannel("A").point(lambda v: 255 * (v > t)).getbbox()


def cloud(name, w, haze=0.0, blur=0.0, melt=False):
    """a cloud lit by the sun behind the logo: warm white on top, a blue-violet belly; `haze` mixes in the sky's own colour for
    distance, `blur` puts it out of focus, `melt` lets its flat foot fade into the haze"""
    im = Image.open(CLOUDS / f"cloud_{name}.png").convert("RGBA")
    im = im.crop(box(im))
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    lum = a[..., :3].mean(2) / 255
    k = np.clip((lum - .72) / .28, 0, 1)[..., None]
    y = np.linspace(0, 1, a.shape[0])[:, None, None]
    shade, light = np.array([104, 156, 244.]), np.array([255, 253, 247.])
    rgb = shade + (light - shade) * k
    rgb = rgb * (1 - .22 * y * (1 - k)) + np.array([120, 160, 250.]) * .22 * y * (1 - k)
    rgb = rgb * (1 - haze) + np.array([176, 224, 255.]) * haze
    if melt:
        a[..., 3] *= np.clip((1 - y[..., 0]) / .55, 0, 1) ** .8
    out = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a[..., 3]]).astype("uint8"), "RGBA")
    if blur:
        p = round(blur * 3)
        big = Image.new("RGBA", (out.width + 2 * p, out.height + 2 * p), (*[int(v) for v in rgb.reshape(-1, 3).mean(0)], 0))
        big.paste(out, (p, p))
        out = Image.fromarray(np.dstack([np.asarray(big.filter(ImageFilter.GaussianBlur(blur)))]), "RGBA")
    return out


def outlined(im, ink, white=0):
    """the logo's sticker edge: an even dark line round the whole silhouette, and its soft shadow below"""
    a = np.asarray(im).astype(float)
    pad = ink + 26
    big = np.zeros((a.shape[0] + 2 * pad, a.shape[1] + 2 * pad, 4))
    big[pad:-pad, pad:-pad] = a
    al = big[..., 3:] / 255
    edge = np.clip(ink + .5 - distance_transform_edt(big[..., 3] < 128), 0, 1)[..., None]
    sh = np.asarray(Image.fromarray((np.roll(edge[..., 0], 12, 0) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(9))).astype(float)[..., None] / 255 * .42
    al2 = edge + sh * (1 - edge)
    rgb = np.array(INK, float) * edge + np.array([6, 40, 130.]) * (1 - edge)
    rgb = big[..., :3] * al + rgb * (1 - al)
    return Image.fromarray(np.dstack([rgb, np.maximum(al, al2)[..., 0] * 255]).astype("uint8"), "RGBA"), pad


def logo():
    """the letters and one wing, both rendered by the same camera; returns pictures and their places in the 1920-wide render"""
    out = {}
    for n, ink in (("text", 11), ("wing", 8)):
        im = Image.open(LOGO / f"{n}.png").convert("RGBA")
        b = box(im)
        pic, pad = outlined(im.crop(b), ink)
        out[n] = (pic, [b[0] - pad - 960, b[1] - pad, pic.width, pic.height])
    return out


def pose(im, edge, pad):
    """one pose cut out: the white feathers in shadow lifted to sky light (the game's own light is flat), small gaps in hair
    and feathers closed, and the even dark edge round it"""
    a = np.asarray(im).astype(float)
    rgb = a[..., :3] / 255
    grey = (rgb.max(2) - rgb.min(2) < .12) & (rgb.mean(2) > .45)
    lift = np.where(grey[..., None], rgb ** .62 * np.array([.97, .99, 1.04]), rgb ** .9)
    al = np.pad(a[..., 3], pad) / 255
    solid = distance_transform_edt(distance_transform_edt(al < .5) < 3) > 3
    ring = np.clip(edge + .5 - distance_transform_edt(~solid), 0, 1)
    rgb = np.pad(np.clip(lift, 0, 1) * 255, ((pad, pad), (pad, pad), (0, 0))) * al[..., None] + np.array(INK, float) * (1 - al[..., None])
    return Image.fromarray(np.dstack([rgb, np.maximum(al, ring) * 255]).astype("uint8"), "RGBA")


def flyer():
    """every view of the player as a strip of the eight poses of one wing beat, cut to one box per view; with each, where the
    body's centre sits in a pose and the capture's pixels per stud. Also his height in studs, which sets his size on screen."""
    meta = json.loads((FLYER / "views.json").read_text())
    out, fig = {}, 8.0
    for name, m in meta.items():
        ims = [Image.open(FLYER / f"{name}_{i}.png").convert("RGBA") for i in range(1, 9)]
        bs = [box(im, 20) for im in ims]
        for i, (im, b) in enumerate(zip(ims, bs)):
            assert b and b[0] > 0 and b[1] > 0 and b[2] < im.width and b[3] < im.height, f"{name} pose {i + 1} is cut off: {b} of {im.size}"
        x0, y0, x1, y1 = min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)
        edge = max(2, round(EDGE * m["scale"] / 45))
        pad = edge + 4
        w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
        sheet = Image.new("RGBA", (w * 8, h))
        for i, im in enumerate(ims):
            sheet.paste(pose(im.crop((x0, y0, x1, y1)), edge, pad), (w * i, 0))
        out[name] = {"th": m["th"], "ph": m["ph"], "sc": m["scale"], "w": w, "h": h, "cx": m["centre"][0] - x0 + pad, "cy": m["centre"][1] - y0 + pad, "sheet": webp(sheet, 88)}
        if name == "t30p8":
            fig = (y1 - y0) / m["scale"]
        print(name, "box", (x0, y0, x1, y1), "edge", edge, len(out[name]["sheet"]) // 1024, "KB")
    return out, fig


def sky():
    """the picture behind everything: deep blue above, pale and warm at the horizon, the sun's glow behind the logo with soft
    rays, thin high cloud, and a fine grain so the gradients do not band"""
    W, H = 1600, 900
    y, x = np.mgrid[0:H, 0:W].astype(float)
    y, x = y / H, x / H
    stops = [(0, (14, 88, 226)), (.3, (38, 138, 250)), (.62, (112, 200, 255)), (.84, (196, 236, 255)), (1, (226, 246, 255))]
    im = np.dstack([np.interp(y, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)])
    cx, cy = W / H / 2, .30
    r, an = np.hypot(x - cx, (y - cy) * 1.05), np.arctan2(y - cy, x - cx)
    glow = np.exp(-(r / .36) ** 2) * .62 + np.exp(-(r / .85) ** 2) * .30
    rng = np.random.default_rng(4)
    ph = rng.uniform(0, 6.28, 5)
    rays = sum(np.sin(an * k + p) for k, p in zip((7, 11, 16, 23, 31), ph)) / 5
    glow += np.clip(rays, 0, 1) ** 1.2 * .42 * np.exp(-(r / .8) ** 2) * np.clip(r / .2, 0, 1)
    n = np.zeros((H, W))
    for o in range(5):  # thin cloud: noise pulled out sideways
        g = rng.random((3 * 2 ** o + 2, 3 * 2 ** o + 2))
        n += np.asarray(Image.fromarray((g * 255).astype("uint8")).resize((W, H), Image.BICUBIC)).astype(float) / 255 / 1.8 ** o
    n = (n - n.min()) / (n.max() - n.min())
    wisp = np.clip((n - .52) / .4, 0, 1) * .5 * np.clip(1.1 - y * 1.1, 0, 1)
    lit = np.clip(glow + wisp, 0, 1)[..., None]
    im = im * (1 - lit) + np.array([255, 252, 236.]) * lit
    im += rng.normal(0, 1.1, im.shape)
    return Image.fromarray(np.clip(im, 0, 255).astype("uint8"))


CONTROLS = {"seconds": {"type": "range", "label": "Load time in this preview", "min": 3, "max": 15, "step": 0.5, "value": 8, "unit": "s"},
            "size": {"type": "range", "label": "Avatar size", "min": 0.7, "max": 1.4, "step": 0.05, "value": 1},
            "phone": {"type": "toggle", "label": "Phone shape (20:9)", "value": False}}
PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Loading screen v7</title>
<style>@font-face{font-family:Fredoka;src:url(__FONT__)}html,body{margin:0;height:100%;background:#0b1030;overflow:hidden}canvas{display:block;width:100%;height:100%}</style></head>
<body><canvas id="c"></canvas><script>
const P = window.P || { seconds: 8, size: 1, phone: false };
const cv = document.getElementById('c'), x = cv.getContext('2d'), IM = {}, AT = __AT__;
for (const [k, v] of Object.entries(__LAYERS__)) { IM[k] = new Image(); IM[k].src = v; }
let dpr = 1;
const ok = (n) => IM[n] && IM[n].complete && IM[n].width;
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), io = (k) => k * k * (3 - 2 * k), back = (k) => 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2);
document.fonts.load('20px Fredoka');
const pace = (l) => l < 0.3 ? l * 1.35 : l < 0.55 ? 0.405 + (l - 0.3) * 0.5 : l < 0.9 ? 0.53 + (l - 0.55) * 1.2 : 0.95 + (l - 0.9) * 0.5; // a load's own uneven pace
// ---- the player's flight, in 3D. The camera sits at the origin and looks down -z; x is right, y up. A point at depth d shows
// at (A/2 + x/d, HY - y/d) in screen heights, and the player is G/d screen heights per stud there.
const V = __VIEWS__, FIG = __FIG__, TH = [-30, 0, 30, 60, 90], PH = [-14, 8, 30], HY = .5, DREF = 1.75, RUSH_T = 1.7;
let A = 16 / 9;
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const nrm = (a) => mul(a, 1 / (Math.hypot(a[0], a[1], a[2]) || 1)), Y = [0, 1, 0];
const world = (sx, sy, d) => [(sx - A / 2) * d, (HY - sy) * d, -d];
// the climb as the game loads: from the lower left, under the name, up past it on the right; nearer and farther as he goes
function climb(c) {
  const u = pace(cl((c - .5) / P.seconds)), k = 1 - u, b = [k * k * k, 3 * k * k * u, 3 * k * u * u, u * u * u];
  let sx = A * [.03, .45, .95, .87].reduce((n, v, i) => n + v * b[i], 0), sy = [.72, .74, .80, .31].reduce((n, v, i) => n + v * b[i], 0) + .012 * Math.sin(c * 2.1);
  let d = DREF + .45 * Math.sin(6.283 * 1.3 * u + .3);
  const e = io(cl(c / .9)); d += 6 * (1 - e) * (1 - e); sx -= .3 * (1 - e); // he comes in from far off
  return world(sx, sy, d);
}
// at 100% he levels out, turns toward the camera and flies into it: a curve that starts along his flight and ends on the line to the lens
function pos(c) {
  const F = c - P.seconds - .5;
  if (F <= 0) return climb(c);
  const P0 = climb(P.seconds + .5), T0 = sub(P0, climb(P.seconds + .45)), P1 = add(P0, mul(nrm([T0[0], T0[1] * .3, T0[2]]), .5)), P3 = world(A / 2 + .04, .56, .035), P2 = mul(P3, 1.1 / .035);
  const s = cl(F / RUSH_T), q = .55 * s + .45 * s ** 4, k = 1 - q;
  return add(add(mul(P0, k * k * k), mul(P1, 3 * k * k * q)), add(mul(P2, 3 * k * q * q), mul(P3, q * q * q)));
}
const head = (c) => nrm(sub(pos(c + .03), pos(c - .03)));
function flight(c, t, H) {
  const at = pos(c), d = -at[2], h = head(c);
  const level = (q) => { const v = head(q); return nrm([v[0], 0, v[2]]); };
  const bank = cl(-.22 * crs(level(c - .08), level(c + .08))[1] / .16, -.75, .75); // into the turn, as a bird leans
  const r0 = nrm(crs(h, Y)), u0 = crs(r0, h), cb = Math.cos(bank), sb = Math.sin(bank);
  const right = sub(mul(r0, cb), mul(u0, sb)), up = add(mul(u0, cb), mul(r0, sb));
  const los = nrm(mul(at, -1)), a = dot(los, right), b = dot(los, h), e = dot(los, up);
  const flip = a < 0, th = Math.atan2(b, Math.abs(a)) * 180 / Math.PI, ph = Math.asin(cl(e, -1, 1)) * 180 / Math.PI;
  const v = mul(los, -1), ir = nrm(crs(v, Y)), iu = crs(ir, v), roll = Math.atan2(dot(up, ir), dot(up, iu));
  const F = c - P.seconds - .5, beat = F > 0 ? .05 : .072;
  return { sx: (A / 2 + at[0] / d) * H, sy: (HY - at[1] / d) * H, d, pps: .30 * DREF / FIG * P.size * H / d, th, ph, flip, roll, f: Math.floor(t / beat) % 8, rush: cl((F - RUSH_T + .5) / .5), gone: F > RUSH_T };
}
// the two captured views nearest to the side the camera sees, the nearer one solid and the other faded over it
function pick(th, ph) {
  const i = cl((th + 30) / 30, 0, 3.999), j = ph < 8 ? cl((ph + 14) / 22, 0, 1) : 1 + cl((ph - 8) / 22, 0, .999);
  const i0 = Math.floor(i), j0 = Math.floor(j), fi = i - i0, fj = j - j0;
  const c4 = [[i0, j0, (1 - fi) * (1 - fj)], [i0 + 1, j0, fi * (1 - fj)], [i0, j0 + 1, (1 - fi) * fj], [i0 + 1, j0 + 1, fi * fj]].filter((q) => q[0] < 5 && q[1] < 3).sort((p, q) => q[2] - p[2]);
  const r = c4[1] ? c4[1][2] / (c4[0][2] + c4[1][2]) : 0, sm = (k) => k * k * (3 - 2 * k);
  return [[`t${TH[c4[0][0]]}p${PH[c4[0][1]]}`, 1], ...(c4[1] ? [[`t${TH[c4[1][0]]}p${PH[c4[1][1]]}`, sm(cl((r - .15) / .35)) * .5]] : [])];
}
function drawFlyer(g) {
  if (g.d < .03 || g.gone) return; // past the lens: only the white is left
  const views = pick(g.th, g.ph), front = cl((g.th - 60) / 20) * cl((g.pps / V.t90p8.sc - 1) / .6);
  if (front > 0) views.push(['big', front]); // close up he is drawn from the larger capture of his front
  x.save(); x.translate(g.sx, g.sy); x.rotate(g.roll); if (g.flip) x.scale(-1, 1);
  views.forEach(([n, al], i) => {
    const v = V[n], im = IM['v_' + n]; if (!ok('v_' + n) || al <= 0) return;
    const k = g.pps / v.sc, dw = v.w * k, dh = v.h * k, sx = g.f * v.w;
    if (i === 0) { x.shadowColor = 'rgba(20,70,190,.30)'; x.shadowBlur = Math.min(dh * .08, 60) * dpr; x.shadowOffsetY = Math.min(dh * .03, 24) * dpr; }
    if (i === 0 && g.rush > 0) for (let gh = 3; gh > 0; gh--) { x.globalAlpha = .2 * g.rush / gh; const s = 1 - .08 * gh; x.drawImage(im, sx, 0, v.w, v.h, -v.cx * k * s, -v.cy * k * s, dw * s, dh * s); } // the rush blurs him
    x.globalAlpha = al; x.drawImage(im, sx, 0, v.w, v.h, -v.cx * k, -v.cy * k, dw, dh); x.shadowColor = 'transparent';
  });
  x.restore();
}
const T0 = performance.now(), INK = '#0e1c60';
// [picture, place, height, width, speed], in screen heights. All of them slide down and to the left, because the player climbs to
// the right: far ones slow, near ones quick and out of focus
const FAR = [['bankF', 0, .80, 1.5, .010], ['bankF', 1.25, .83, 1.6, .010], ['smallF', .2, .56, .26, .016], ['smallF', 1.5, .62, .30, .016], ['midF', .95, .66, .34, .018]];
const MID = [['mid', .1, .97, .62, .045], ['big', .85, 1.03, .74, .05], ['mid', 1.75, .98, .6, .045]];
const FRONT = [['big', -.2, 1.20, 1.0, .11], ['big', 1.15, 1.23, 1.1, .11]];
const RUSH = [['near', .3, 1.16, 1.3, .55], ['near', 1.9, 1.18, 1.5, .62]]; // only along the bottom edge: never over the name or the player
function draw(now) {
  dpr = Math.min(2, devicePixelRatio || 1); const cw = innerWidth, ch = innerHeight;
  if (cv.width !== Math.round(cw * dpr) || cv.height !== Math.round(ch * dpr)) { cv.width = Math.round(cw * dpr); cv.height = Math.round(ch * dpr); }
  A = P.phone ? 20 / 9 : 16 / 9; const W = Math.min(cw, ch * A), H = W / A, t = window.HOLD_T ?? (now - T0) / 1000;
  x.setTransform(dpr, 0, 0, dpr, 0, 0); x.fillStyle = '#0b1030'; x.fillRect(0, 0, cw, ch); x.imageSmoothingQuality = 'high';
  x.save(); x.translate((cw - W) / 2, (ch - H) / 2); x.beginPath(); x.rect(0, 0, W, H); x.clip();
  const cyc = P.seconds + .5 + RUSH_T + .5, c = t % cyc, load = cl((c - 0.5) / P.seconds), out = cl((c - P.seconds - 0.5) / 0.8);
  const p = pace(load);
  if (ok('sky')) x.drawImage(IM.sky, 0, 0, W, H);
  const clouds = (L, slope) => { for (const [n, cx0, foot, w, v] of L) { if (!ok(n)) continue; const im = IM[n], span = A + w + .3, d = ((cx0 + w - v * t) % span + span) % span, px = d - w, h = w * im.height / im.width; x.drawImage(im, px * H, (foot - h + (A / 2 - px - w / 2) * slope) * H, w * H, h * H); } };
  clouds(FAR, .02);
  // haze over the far clouds, so the near ones stand in front of air
  const hz = x.createLinearGradient(0, H * .6, 0, H); hz.addColorStop(0, 'rgba(214,240,255,0)'); hz.addColorStop(.62, 'rgba(222,243,255,.92)'); hz.addColorStop(1, 'rgba(230,247,255,1)'); x.fillStyle = hz; x.fillRect(0, H * .6, W, H * .4);
  clouds(MID, .05);
  const fig = flight(c, t, H, W), top = c > P.seconds + .7; // in the end he flies in front of everything
  if (!top) drawFlyer(fig);
  // the logo: wings behind, letters in front; it breathes, the wings beat slowly
  if (ok('text') && ok('wing')) { const z = __ZOOM__ * H / 1080, inn = cl((c - .05) / .55), pop = back(inn) * (1 + .010 * Math.sin(t * 1.9)), y0 = .262 * H; // the name stays to the end (owner, 2026-12-21: "Keep the title screen text there")
    x.save(); x.globalAlpha = cl(inn * 4); x.translate(W / 2, y0 + H * .004 * Math.sin(t * 1.9 + 1)); x.scale(pop, pop);
    const open = back(cl((c - .35) / .6)), beat = (1 - open) * .9 + .055 * Math.sin(t * 2.6);
    for (const m of [1, -1]) { const [wx, wy, ww, wh] = AT.wing; x.save(); x.scale(m, 1); x.translate(__SX__ * z, __SY__ * z); x.rotate(beat); x.scale(.55 + .45 * open, 1); x.drawImage(IM.wing, (wx - __SX__) * z, (wy - __MY__ - __SY__) * z, ww * z, wh * z); x.restore(); }
    const [tx, ty, tw, th] = AT.text; x.drawImage(IM.text, tx * z, (ty - __MY__) * z, tw * z, th * z);
    // a shine runs over the letters now and then
    const sh = ((t + 1.2) % 3.4) / .9; if (sh < 1 && c > 1) { const g = IM.shine ??= document.createElement('canvas'); if (g.width !== tw) { g.width = tw; g.height = th; } const y = g.getContext('2d'); y.globalCompositeOperation = 'source-over'; y.clearRect(0, 0, tw, th); const at = (sh * 1.5 - .25) * tw, lg = y.createLinearGradient(at - 110, 0, at + 110, 60); lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(.5, 'rgba(255,255,255,.75)'); lg.addColorStop(1, 'rgba(255,255,255,0)'); y.fillStyle = lg; y.fillRect(0, 0, tw, th); y.globalCompositeOperation = 'destination-in'; y.drawImage(IM.mask, 0, 0, tw, th); x.drawImage(g, tx * z, (ty - __MY__) * z, tw * z, th * z); }
    x.restore(); }
  clouds(FRONT, .07);
  clouds(RUSH, .05);
  // the bar: a dark well, a gold fill with its own light, and the percent, the only other text
  const bw = Math.min(.74 * H, W * .5), bh = .058 * H, bx = W / 2 - bw / 2, by = H * (.895 + .25 * io(out)) + (1 - io(cl((c - .3) / .5))) * H * .2, rr = (a, b, w, h, r) => { x.beginPath(); x.roundRect(a, b, w, h, Math.min(r, w / 2, h / 2)); };
  x.save(); x.shadowColor = 'rgba(10,40,130,.45)'; x.shadowBlur = bh * .5 * dpr; x.shadowOffsetY = bh * .16 * dpr; x.fillStyle = '#ffffff'; rr(bx - bh * .22, by - bh * .22, bw + bh * .44, bh * 1.44, bh); x.fill(); x.restore();
  x.fillStyle = INK; rr(bx - bh * .09, by - bh * .09, bw + bh * .18, bh * 1.18, bh); x.fill();
  const well = x.createLinearGradient(0, by, 0, by + bh); well.addColorStop(0, '#142a7e'); well.addColorStop(1, '#2b56c8'); x.fillStyle = well; rr(bx, by, bw, bh, bh); x.fill();
  const fl = Math.max(bh, bw * p), gd = x.createLinearGradient(0, by, 0, by + bh); gd.addColorStop(0, '#ffe95a'); gd.addColorStop(.5, '#ffc21f'); gd.addColorStop(1, '#ff8a12');
  x.save(); rr(bx, by, fl, bh, bh); x.clip(); x.fillStyle = gd; x.fillRect(bx, by, fl, bh);
  x.fillStyle = 'rgba(255,255,255,.20)'; for (let i = -2; i < 40; i++) { const sx = bx + (i + (t * .5) % 1) * bh * 1.1; x.beginPath(); x.moveTo(sx, by + bh); x.lineTo(sx + bh * .5, by + bh); x.lineTo(sx + bh, by); x.lineTo(sx + bh * .5, by); x.fill(); }
  x.fillStyle = 'rgba(255,255,255,.55)'; rr(bx + bh * .28, by + bh * .13, fl - bh * .56, bh * .2, bh); x.fill();
  const tip = x.createRadialGradient(bx + fl, by + bh / 2, 0, bx + fl, by + bh / 2, Math.min(bh * 1.6, fl * .5)); tip.addColorStop(0, 'rgba(255,255,230,.9)'); tip.addColorStop(1, 'rgba(255,255,230,0)'); x.fillStyle = tip; x.fillRect(bx, by, fl, bh); x.restore();
  const ps = bh * .86, pc = Math.round(p * 100) + '%'; x.font = ps + 'px Fredoka, sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.lineJoin = 'round'; x.strokeStyle = INK; x.lineWidth = ps * .24; x.strokeText(pc, W / 2, by + bh * .56); x.fillStyle = '#fff'; x.fillText(pc, W / 2, by + bh * .56); x.textAlign = 'left';
  if (top) drawFlyer(fig);
  // the way out: he flies into the camera, the picture goes white, then the game
  const F = c - P.seconds - .5, wh = io(cl((F - RUSH_T + .2) / .2)); // white until the next loop fades in from it, as the game would
  if (wh > 0) { x.fillStyle = 'rgba(255,255,255,' + wh + ')'; x.fillRect(0, 0, W, H); }
  if (c < .35 && t > cyc) { x.fillStyle = 'rgba(255,255,255,' + (1 - c / .35) + ')'; x.fillRect(0, 0, W, H); }
  x.restore(); requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
</script></body></html>
"""
if __name__ == "__main__":
    LG = logo()
    face = Image.open(LOGO / "text.png").convert("RGBA")  # where the shine may show: the letters, not their outline
    mx, my, mw, mh = LG["text"][1]
    mask = Image.new("RGBA", (mw, mh))
    mask.paste(face.crop((mx + 960, my, mx + 960 + mw, my + mh)), (0, 0))
    layers = {"sky": webp(sky(), 92), "bankF": webp(cloud("bank", 1500, .5, 1.5, True)), "smallF": webp(cloud("small", 420, .42, .8)), "midF": webp(cloud("mid", 520, .4, .8)),
              "mid": webp(cloud("mid", 900, .08)), "big": webp(cloud("big", 1300)), "near": webp(cloud("mid", 620, 0, 16)),
              "text": webp(LG["text"][0], 92), "wing": webp(LG["wing"][0], 90), "mask": webp(mask, 60)}
    views, fig = flyer()
    for n, v in views.items():
        layers["v_" + n] = v.pop("sheet")
    for a, b in {"__VIEWS__": json.dumps(views), "__FIG__": f"{fig:.3f}", "__ZOOM__": ".69", "__MY__": "490", "__SX__": "330", "__SY__": "60", "__AT__": json.dumps({k: v[1] for k, v in LG.items()}),
                 "__FONT__": "data:font/ttf;base64," + base64.b64encode(FONT.read_bytes()).decode(), "__LAYERS__": json.dumps(layers)}.items():
        PAGE = PAGE.replace(a, b)
    OUT.write_text("<!--CONTROLS\n" + json.dumps(CONTROLS, indent=1) + "\n-->\n" + PAGE, encoding="utf-8", newline="\n")
    print(OUT.name, OUT.stat().st_size // 1024, "KB", {k: v[1] for k, v in LG.items()})
