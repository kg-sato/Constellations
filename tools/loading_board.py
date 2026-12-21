"""Loading screen v5 (owner, 2026-12-21, on v4: "its no longer a loading screen but a thumbnail instead, the model for the cloud is
terrible, needs a full redo. And the main avatar literally looks disgusting") -> a playable review card. Only what a loading screen
needs: the name, the sky, and the player flying a looping trail that is the loading bar (the owner's own idea of Day 20: "its a
person flying and it represents the loading but its diagonal", "take the whole page, use the users character, less linear").
Clouds from tools/art/cloud_v5.py, the avatar in the game's flight pose from tools/flyer_sprite.py.
    python tools/loading_board.py <folder of cloud_*.png> <folder of flyer_*.png>"""
import base64
import io
import json
import pathlib
import sys

from PIL import Image

FONT = next((pathlib.Path.home() / "AppData/Local/Roblox/Versions").glob("*/content/fonts/FredokaOne-Regular.ttf"))  # the game's own font
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "canvas" / "8-loading-screen" / "v5-sky-loop.html"
CLOUDS, FLYER = map(pathlib.Path, sys.argv[1:3])


def webp(im, q=88):
    b = io.BytesIO()
    im.save(b, "WEBP", quality=q)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def cloud(name, w):
    im = Image.open(CLOUDS / f"cloud_{name}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda v: 255 * (v > 8)).getbbox())
    return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)


def far(im):
    """the bank on the horizon: the same cloud with sky in front of it, not see-through"""
    r = Image.blend(im.convert("RGB"), Image.new("RGB", im.size, (126, 208, 255)), .52)
    r.putalpha(im.getchannel("A"))
    return r


def flyer():
    """the eight poses of one wing beat, cut to one common box and put side by side"""
    ims = [Image.open(FLYER / f"flyer_{i}.png").convert("RGBA") for i in range(1, 9)]
    boxes = [im.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox() for im in ims]
    x0, y0, x1, y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
    print("flyer box", (x0, y0, x1, y1), "of", ims[0].size)
    w, h = x1 - x0, y1 - y0
    out = Image.new("RGBA", (w * 8, h))
    for i, im in enumerate(ims):
        out.paste(im.crop((x0, y0, x1, y1)), (w * i, 0))
    return out


CONTROLS = {"seconds": {"type": "range", "label": "Load time in this preview", "min": 3, "max": 15, "step": 0.5, "value": 8, "unit": "s"},
            "size": {"type": "range", "label": "Avatar size", "min": 0.7, "max": 1.5, "step": 0.05, "value": 1},
            "phone": {"type": "toggle", "label": "Phone shape (20:9)", "value": False}}
PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Loading screen v5</title>
<style>@font-face{font-family:Fredoka;src:url(__FONT__)}html,body{margin:0;height:100%;background:#0b1030;overflow:hidden}canvas{display:block;width:100%;height:100%}</style></head>
<body><canvas id="c"></canvas><script>
const P = window.P || { seconds: 8, size: 1, phone: false };
const cv = document.getElementById('c'), x = cv.getContext('2d'), IM = {};
for (const [k, v] of Object.entries(__LAYERS__)) { IM[k] = new Image(); IM[k].src = v; }
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), io = (k) => k * k * (3 - 2 * k), back = (k) => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);
document.fonts.load('20px Fredoka');
const T0 = performance.now(), INK = '#0b1a55';
// the trail: in from the lower left, once round a loop, out at the upper right. Points in heights, x from the screen's left
function trail(A) {
  const pts = [], cx = A * 0.49, cy = 0.545, r = 0.175, dr = 0.07;
  const bez = (a, b, c, d, n) => { for (let i = 0; i < n; i++) { const t = i / n, u = 1 - t; pts.push([u * u * u * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t * t * t * d[0], u * u * u * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t * t * t * d[1]]); } };
  const lo = [cx - dr, cy + r], hi = [cx + dr, cy + r];
  bez([-0.06, 0.58], [A * 0.14, 0.83], [lo[0] - A * 0.12, lo[1] + 0.012], lo, 60);
  for (let i = 0; i < 90; i++) { const a = i / 90 * Math.PI * 2; pts.push([cx + r * Math.sin(a) + dr * (2 * i / 90 - 1), cy + r * Math.cos(a)]); }
  bez(hi, [hi[0] + A * 0.13, hi[1] - 0.012], [A * 0.84, 0.64], [A + 0.16, 0.24], 60);
  pts.push([A + 0.16, 0.24]);
  const len = [0]; for (let i = 1; i < pts.length; i++) len.push(len[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return { pts, len, all: len[len.length - 1], top: len[105] };
}
function at(T, s) { let i = 1; while (i < T.len.length - 1 && T.len[i] < s) i++; const a = T.pts[i - 1], b = T.pts[i], k = (s - T.len[i - 1]) / (T.len[i] - T.len[i - 1]); return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]; }
function stretch(T, a, b, H) { x.beginPath(); const p = at(T, a); x.moveTo(p[0] * H, p[1] * H); for (let i = 0; i < T.pts.length; i++) if (T.len[i] > a && T.len[i] < b) x.lineTo(T.pts[i][0] * H, T.pts[i][1] * H); const q = at(T, b); x.lineTo(q[0] * H, q[1] * H); }
const DRIFT = [ // [picture, x, y of its foot, width, speed, opacity], in heights: far ones slow and pale, near ones quick
  ['bank', 0.1, 0.90, 1.35, 0.006, 1], ['bank', 1.45, 0.91, 1.3, 0.006, 1],
  ['small', 0.35, 0.40, 0.26, 0.012, 1], ['mid', 1.35, 0.47, 0.36, 0.014, 1], ['small', 1.0, 0.33, 0.2, 0.011, 1], ['small', 1.75, 0.62, 0.24, 0.014, 1],
  ['mid', 0.05, 0.98, 0.62, 0.03, 1], ['big', 0.95, 1.03, 0.75, 0.034, 1], ['mid', 1.75, 1.0, 0.66, 0.03, 1]];
const NEAR = [['big', -0.1, 1.12, 0.95, 0.075, 1], ['big', 1.5, 1.14, 1.0, 0.075, 1]];
function draw(now) {
  const dpr = Math.min(2, devicePixelRatio || 1), cw = innerWidth, ch = innerHeight;
  if (cv.width !== cw * dpr || cv.height !== ch * dpr) { cv.width = cw * dpr; cv.height = ch * dpr; }
  const A = P.phone ? 20 / 9 : 16 / 9, W = Math.min(cw, ch * A), H = W / A, t = window.HOLD_T ?? (now - T0) / 1000;
  x.setTransform(dpr, 0, 0, dpr, 0, 0); x.fillStyle = '#0b1030'; x.fillRect(0, 0, cw, ch);
  x.save(); x.translate((cw - W) / 2, (ch - H) / 2); x.beginPath(); x.rect(0, 0, W, H); x.clip();
  const cyc = P.seconds + 2.2, c = t % cyc, load = cl((c - 0.3) / P.seconds), out = cl((c - P.seconds - 0.3) / 0.7);
  const p = load < 0.3 ? load * 1.35 : load < 0.55 ? 0.405 + (load - 0.3) * 0.5 : load < 0.9 ? 0.53 + (load - 0.55) * 1.2 : 0.95 + (load - 0.9) * 0.5; // a load's own uneven pace
  const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0a5cf5'); g.addColorStop(0.55, '#2ea6ff'); g.addColorStop(1, '#a9e6ff'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  const clouds = (L) => { for (const [n, cx0, foot, w, v, a] of L) { const im = IM[n]; if (!im.complete || !im.width) continue; const span = A + w + 0.5, px = ((cx0 + w - v * t) % span + span) % span - w, h = w * im.height / im.width; x.globalAlpha = a; x.drawImage(im, px * H, (foot - h) * H, w * H, h * H); } x.globalAlpha = 1; };
  clouds(DRIFT);
  // the trail is the loading bar: white dashes ahead, a gold ribbon behind the flyer. Two halves, so the way out passes over the way in
  const T = trail(A), s = T.all * (0.05 + 0.80 * p + 0.15 * out * out), w = 0.042 * H; x.lineJoin = 'round'; x.lineCap = 'butt';
  x.save(); x.lineCap = 'round'; x.strokeStyle = 'rgba(255,255,255,.8)'; x.lineWidth = w * 0.3; x.setLineDash([w * 0.55, w * 0.95]); x.lineDashOffset = 0; if (s < T.all - 0.02) { x.beginPath(); stretch(T, 0, T.all, H); x.save(); x.stroke(); x.restore(); } x.restore();
  for (const [a, b] of [[0, T.top], [T.top, T.all]]) if (s > a) { const e = Math.min(b, s), line = (c, k, dy) => { x.save(); x.translate(0, w * dy); x.strokeStyle = c; x.lineWidth = w * k; x.stroke(); x.restore(); };
    stretch(T, a, e, H); line(INK, 1, 0); stretch(T, Math.max(0, a - 0.01), e, H); line('#ff9d1c', 0.68, 0); line('#ffd22e', 0.48, -0.07); line('#fff6b8', 0.12, -0.17); }
  // the player: the real avatar in the game's own flight pose, its body along the trail
  const im = IM.flyer;
  if (im.complete && im.width) { const q = at(T, Math.min(T.all, s)), u = at(T, Math.max(0, s - 0.05)), v = at(T, Math.min(T.all, s + 0.05)), dir = Math.atan2(v[1] - u[1], v[0] - u[0]);
    const fw = im.width / 8, fh = im.height, k = 0.40 * H * P.size / fh, f = Math.floor(t / 0.072) % 8;
    x.save(); x.translate(q[0] * H, (q[1] + 0.006 * Math.sin(t * 3)) * H); x.rotate(dir + 0.5); x.imageSmoothingQuality = 'high'; x.drawImage(im, f * fw, 0, fw, fh, -fw * k * __HX__, -fh * k * __HY__, fw * k, fh * k); x.restore(); }
  clouds(NEAR);
  // the name: one line in the middle, Tap Simulator's look: one dark outline, a gradient, a soft glow behind the word
  const fs = H * 0.155, off = io(out), words = [['Fly & Save ', ['#ffffff', '#a8ecff']], ['Pets!', ['#fff36b', '#ff9a1f']]]; x.font = fs + 'px Fredoka, sans-serif'; x.textBaseline = 'middle'; x.lineJoin = 'round';
  const full = x.measureText('Fly & Save Pets!').width; let q = W / 2 - full / 2, n = 0; const y = H * (0.185 - 0.45 * off);
  x.save(); x.filter = 'blur(' + fs * 0.28 * dpr + 'px)'; x.fillStyle = 'rgba(150,235,255,' + 0.55 * cl(c / 1.1) + ')'; x.beginPath(); x.ellipse(W / 2, y, full * 0.47, fs * 0.36, 0, 0, 7); x.fill(); x.restore();
  const L = []; for (const [s0, col] of words) for (const l of s0) { L.push([l, q, col, n++]); q += x.measureText(l).width; }
  for (const pass of [0, 1]) for (const [l, lx, col, i] of L) { const k = cl((c - 0.05 * i) / 0.35); if (k <= 0) continue; const ly = y - (1 - back(k)) * H * 0.3 + Math.sin(t * 2 + i * 0.45) * H * 0.0035;
    if (!pass) { x.strokeStyle = INK; x.lineWidth = fs * 0.2; x.strokeText(l, lx, ly + fs * 0.05); x.strokeText(l, lx, ly); } else { const gr = x.createLinearGradient(0, ly - fs * 0.4, 0, ly + fs * 0.4); col.forEach((v, j) => gr.addColorStop(j, v)); x.fillStyle = gr; x.fillText(l, lx, ly); } }
  // how far it is: the only other text
  const ps = H * 0.085, pc = Math.round(p * 100) + '%', py = H * (0.92 + 0.25 * off); x.font = ps + 'px Fredoka, sans-serif'; x.textAlign = 'center'; x.strokeStyle = INK; x.lineWidth = ps * 0.22; x.strokeText(pc, W / 2, py + ps * 0.05); x.strokeText(pc, W / 2, py); x.fillStyle = '#fff'; x.fillText(pc, W / 2, py); x.textAlign = 'left';
  // the way out: a cloud bank sweeps over the picture, then the game
  const wh = io(cl((c - P.seconds - 0.75) / 0.4)) * (1 - cl((c - P.seconds - 1.6) / 0.6)); if (wh > 0) { x.fillStyle = 'rgba(255,255,255,' + wh + ')'; x.fillRect(0, 0, W, H); }
  x.restore(); requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
</script></body></html>
"""
FL = flyer()
layers = {"bank": webp(far(cloud("bank", 1500))), "big": webp(cloud("big", 1000)), "mid": webp(cloud("mid", 800)), "small": webp(cloud("small", 420)), "flyer": webp(FL, 90)}
PAGE = PAGE.replace("__HX__", ".6").replace("__HY__", ".62")  # where the body's middle is in the flyer's box
OUT.write_text("<!--CONTROLS\n" + json.dumps(CONTROLS, indent=1) + "\n-->\n" + PAGE.replace("__FONT__", "data:font/ttf;base64," + base64.b64encode(FONT.read_bytes()).decode()).replace("__LAYERS__", json.dumps(layers)), encoding="utf-8", newline="\n")
print(OUT.name, OUT.stat().st_size // 1024, "KB")
