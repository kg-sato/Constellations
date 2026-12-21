"""Loading screen v4 (owner, 2026-12-21: "too generic, not high quality enough, and looks weak") -> a playable review card.
Layers rendered by tools/art/concepts_v4.py (key_sky, key_boss, key_hero).   python tools/loading_board.py <folder of the PNGs>"""
import base64
import io
import json
import pathlib
import sys

from PIL import Image

FONT = next((pathlib.Path.home() / "AppData/Local/Roblox/Versions").glob("*/content/fonts/FredokaOne-Regular.ttf"))  # the game's own font
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "canvas" / "8-loading-screen" / "v4-key-art.html"


def layer(name):
    im = Image.open(pathlib.Path(sys.argv[1]) / f"{name}.png").convert("RGBA").resize((1280, 720), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=86)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


CONTROLS = {"seconds": {"type": "range", "label": "Load time in this preview", "min": 3, "max": 15, "step": 0.5, "value": 7, "unit": "s"},
            "motion": {"type": "range", "label": "Movement", "min": 0, "max": 2, "step": 0.05, "value": 1},
            "phone": {"type": "toggle", "label": "Phone shape (20:9)", "value": False}}
PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Loading screen v4</title>
<style>@font-face{font-family:Fredoka;src:url(__FONT__)}html,body{margin:0;height:100%;background:#0b1030;overflow:hidden}canvas{display:block;width:100%;height:100%}</style></head>
<body><canvas id="c"></canvas><script>
const P = window.P || { seconds: 7, motion: 1, phone: false };
const cv = document.getElementById('c'), x = cv.getContext('2d'), IM = {};
for (const [k, v] of Object.entries(__LAYERS__)) { IM[k] = new Image(); IM[k].src = v; }
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), io = (k) => k * k * (3 - 2 * k), back = (k) => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);
const F = Array.from({ length: 26 }, (_, i) => ({ a: (i * 137.5) % 360 * Math.PI / 180, s: 0.25 + (i * 37 % 60) / 100, o: (i * 53 % 100) / 100, r: i }));
function rr(a, b, w, h, r) { x.beginPath(); x.roundRect(a, b, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); }
document.fonts.load('20px Fredoka');
const T0 = performance.now();
function draw(now) {
  const dpr = Math.min(2, devicePixelRatio || 1), cw = innerWidth, ch = innerHeight;
  if (cv.width !== cw * dpr || cv.height !== ch * dpr) { cv.width = cw * dpr; cv.height = ch * dpr; }
  const ar = P.phone ? 20 / 9 : 16 / 9, W = Math.min(cw, ch * ar), H = W / ar, t = (now - T0) / 1000, m = P.motion;
  x.setTransform(dpr, 0, 0, dpr, 0, 0); x.fillStyle = '#0b1030'; x.fillRect(0, 0, cw, ch);
  x.save(); x.translate((cw - W) / 2, (ch - H) / 2); x.beginPath(); x.rect(0, 0, W, H); x.clip();
  const cyc = P.seconds + 1.9, c = t % cyc, load = cl(c / P.seconds), out = cl((c - P.seconds - 0.25) / 0.75), wh = cl((c - P.seconds - 0.65) / 0.35) * (1 - cl((c - P.seconds - 1.35) / 0.5));
  const p = load < 0.3 ? load * 1.35 : load < 0.55 ? 0.405 + (load - 0.3) * 0.5 : load < 0.9 ? 0.53 + (load - 0.55) * 1.2 : 0.95 + (load - 0.9) * 0.5; // a load's own uneven pace
  const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#265cff'); g.addColorStop(0.62, '#60beff'); g.addColorStop(1, '#ffd6aa'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  // cover the frame with a 16:9 layer, scaled about (ax, ay)
  const put = (im, s, dx, dy, rot = 0, ax = 0.5, ay = 0.5) => { if (!im.complete) return; const k = Math.max(W / 1280, H / 720) * s, w = 1280 * k, h = 720 * k; x.save(); x.translate(W * ax + dx * H, H * ay + dy * H); x.rotate(rot); x.drawImage(im, -w * ax, -h * ay - (P.phone ? H * 0.02 : 0), w, h); x.restore(); };
  x.save(); x.translate(W * 0.42, H * 0.62); x.rotate(t * 0.05 * m); x.globalAlpha = 0.13; x.fillStyle = '#fff'; for (let i = 0; i < 12; i++) { x.beginPath(); x.moveTo(0, 0); x.arc(0, 0, W, i * Math.PI / 6, i * Math.PI / 6 + 0.2); x.fill(); } x.restore(); x.globalAlpha = 1;
  put(IM.key_sky, 1.08 + 0.05 * p, Math.sin(t * 0.25) * 0.012 * m, 0.01 + 0.03 * p);
  const rise = io(cl((p - 0.12) / 0.4)), flash = Math.max(0, Math.sin(t * 2.1)) ** 40;
  if (flash > 0.02) { x.fillStyle = 'rgba(210,190,255,' + flash * 0.35 + ')'; x.fillRect(0, 0, W, H); }
  put(IM.key_boss, 0.94 + 0.14 * p, (1 - rise) * 0.12, (1 - rise) * 0.75 + Math.sin(t * 1.4) * 0.012 * m, Math.sin(t * 0.9) * 0.02 * m, 0.77, 0.32);
  x.strokeStyle = 'rgba(255,255,255,.75)'; x.lineCap = 'round'; // wind from the middle outwards
  for (const f of F) { const k = (f.o + t * f.s * 0.9 * (1 + out * 4)) % 1, r0 = W * (0.12 + 0.75 * k * k), r1 = r0 + W * 0.05 * k * (1 + out * 5); x.globalAlpha = 0.5 * k * (1 - k) * 4 * 0.6; x.lineWidth = H * 0.004 * (0.4 + k); x.beginPath(); x.moveTo(W * 0.42 + Math.cos(f.a) * r0, H * 0.6 + Math.sin(f.a) * r0 * 0.7); x.lineTo(W * 0.42 + Math.cos(f.a) * r1, H * 0.6 + Math.sin(f.a) * r1 * 0.7); x.stroke(); }
  x.globalAlpha = 1;
  put(IM.key_hero, 1.0 + 0.03 * p + out * out * 2.4, Math.sin(t * 1.1) * 0.008 * m, Math.sin(t * 1.9) * 0.014 * m, Math.sin(t * 0.8) * 0.012 * m, 0.42, 0.66);
  // the name: letters drop in, then rest; Tap Simulator's look (one dark outline, gradient, soft glow behind the word)
  const fs = H * (P.phone ? 0.19 : 0.165), rows = ['Fly & Save', 'Pets!']; x.textBaseline = 'middle'; x.lineJoin = 'round'; x.font = fs + 'px Fredoka, sans-serif';
  const off = out * out * (3 - 2 * out); // they slide off: a fade would show each letter's outline twice
  x.save(); x.translate(W * 0.045, H * (0.17 - 0.7 * off)); x.rotate(-0.045);
  rows.forEach((s, ri) => { let q = ri ? fs * 0.5 : 0; const y0 = ri * fs * 0.98, sz = ri ? 1.35 : 1; x.save(); x.scale(sz, sz); const yy = y0 / sz + (ri ? fs * 0.1 : 0); q /= sz;
    const tw = x.measureText(s).width; x.save(); x.shadowColor = ri ? 'rgba(255,190,40,.9)' : 'rgba(40,200,255,.9)'; x.shadowBlur = fs * 0.9 * dpr; x.fillStyle = 'rgba(255,255,255,.16)'; x.beginPath(); x.ellipse(q + tw / 2, yy, tw * 0.45, fs * 0.28, 0, 0, 7); x.fill(); x.restore();
    [...s].forEach((l, i) => { const k = cl((c - 0.08 * (i + ri * 10)) / 0.35), w = x.measureText(l).width; if (k > 0) { x.save(); x.translate(q + w / 2, yy - (1 - back(k)) * -H * 0.25 + Math.sin(t * 2.2 + i * 0.5) * H * 0.004 * m); x.textAlign = 'center';
      x.strokeStyle = '#0a1240'; x.lineWidth = fs * 0.2; x.strokeText(l, 0, fs * 0.055); x.strokeText(l, 0, 0); const gr = x.createLinearGradient(0, -fs * 0.4, 0, fs * 0.4); (ri ? ['#fff36b', '#ff9a1f'] : ['#ffffff', '#7fe4ff']).forEach((v, j) => gr.addColorStop(j, v)); x.fillStyle = gr; x.fillText(l, 0, 0); x.restore(); } q += w; }); x.restore(); });
  x.restore();
  // the bar: thick, glossy, a winged badge rides its end; the percent is the only other text
  const bw = W * 0.5, bh = H * 0.062, bx = (W - bw) / 2, by = H * (0.885 + 0.3 * off), pad = bh * 0.13;
  x.fillStyle = 'rgba(10,18,64,.35)'; rr(bx, by + bh * 0.16, bw, bh, bh / 2); x.fill(); x.fillStyle = '#0a1240'; rr(bx, by, bw, bh, bh / 2); x.fill();
  const fw = Math.max(bh - pad * 2, (bw - pad * 2) * p), gy = x.createLinearGradient(0, by, 0, by + bh); gy.addColorStop(0, '#fff06a'); gy.addColorStop(0.5, '#ffc21f'); gy.addColorStop(1, '#ff8a1a');
  x.save(); rr(bx + pad, by + pad, fw, bh - pad * 2, bh / 2); x.fillStyle = gy; x.fill(); x.clip(); x.fillStyle = 'rgba(255,255,255,.28)'; for (let i = -2; i < 40; i++) { const sx = bx + i * bh * 1.1 + (t * bh * 0.9) % (bh * 1.1); x.beginPath(); x.moveTo(sx, by + bh); x.lineTo(sx + bh * 0.5, by); x.lineTo(sx + bh * 0.95, by); x.lineTo(sx + bh * 0.45, by + bh); x.fill(); } x.fillStyle = 'rgba(255,255,255,.55)'; rr(bx + pad * 2, by + pad * 1.7, Math.max(0, fw - pad * 2), bh * 0.17, bh); x.fill(); x.restore();
  const ex = bx + pad + fw - bh * 0.3, ey = by + bh / 2, fl = Math.sin(t * 11) * 0.3;
  for (const s of [-1, 1]) { x.save(); x.translate(ex, ey); x.scale(s, 1); x.rotate(-0.25 + fl * 0.5); for (let i = 0; i < 3; i++) { x.save(); x.rotate(-0.5 + i * 0.42); x.fillStyle = i % 2 ? '#bfeaff' : '#fff'; x.strokeStyle = '#0a1240'; x.lineWidth = bh * 0.09; x.beginPath(); x.ellipse(bh * 0.95, 0, bh * (0.62 - i * 0.1), bh * 0.2, 0, 0, 7); x.stroke(); x.fill(); x.restore(); } x.restore(); }
  x.fillStyle = '#0a1240'; x.beginPath(); x.arc(ex, ey, bh * 0.66, 0, 7); x.fill(); const gb = x.createLinearGradient(0, ey - bh * 0.5, 0, ey + bh * 0.5); gb.addColorStop(0, '#ff9ad2'); gb.addColorStop(1, '#ff3d9a'); x.fillStyle = gb; x.beginPath(); x.arc(ex, ey, bh * 0.54, 0, 7); x.fill();
  x.fillStyle = '#fff'; x.beginPath(); x.ellipse(ex, ey + bh * 0.13, bh * 0.2, bh * 0.16, 0, 0, 7); x.fill(); for (const [a, b] of [[-0.24, -0.06], [-0.09, -0.22], [0.09, -0.22], [0.24, -0.06]]) { x.beginPath(); x.arc(ex + a * bh, ey + b * bh, bh * 0.085, 0, 7); x.fill(); }
  x.font = bh * 0.95 + 'px Fredoka, sans-serif'; x.textAlign = 'left'; x.strokeStyle = '#0a1240'; x.lineWidth = bh * 0.2; const pc = Math.round(p * 100) + '%'; x.strokeText(pc, bx + bw + bh * 0.7, ey); x.fillStyle = '#fff'; x.fillText(pc, bx + bw + bh * 0.7, ey);
  x.globalAlpha = 1; if (wh > 0) { x.fillStyle = 'rgba(255,255,255,' + wh + ')'; x.fillRect(0, 0, W, H); }
  x.restore(); requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
</script></body></html>
"""
OUT.write_text("<!--CONTROLS\n" + json.dumps(CONTROLS, indent=1) + "\n-->\n" + PAGE.replace("__FONT__", "data:font/ttf;base64," + base64.b64encode(FONT.read_bytes()).decode()).replace("__LAYERS__", json.dumps({n: layer(n) for n in ("key_sky", "key_boss", "key_hero")})), encoding="utf-8", newline="\n")
print(OUT.name, OUT.stat().st_size // 1024, "KB")
