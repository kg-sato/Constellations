"""Motion storyboards -> review canvas cards.

Reads every docs/storyboards/*.json (in file-name order) and writes one self-contained live card per storyboard to
qa/canvas/10-motion-storyboards/ (v1-<NN>-<id>.html, plus v0-index.md), where the Canvas Studio server picks them up.
A card is an animatic: numbered panels drawn on <canvas> from each beat's `draw` list, a play button and scrubber,
and per beat time, length, shot, action, VFX, SFX and UI. Its CONTROLS header has one slider per beat length plus
playback speed, so the owner can retime beats on the canvas.

    python tools/storyboard_cards.py            # check the specs, write the cards, smoke-run each card in node
    python tools/storyboard_cards.py --no-smoke # skip the node run

Spec format (one file = {"area": "...", "boards": [...]}), board keys:
    id, name, code, trigger, status (OK | WEAK | BAD - remake | REMADE Day 22), verdict, now, plan, bg, beats
    beat = {n, d (seconds), shot, act, vfx, sfx, ui, bg?, draw: [element, ...]}
    element = {t: <type>, ...}; x / y are fractions of the panel (0..1), sizes fractions of its height.
      Any numeric prop moves to `to: {prop: value}` over the beat (or over its window a..b, ease e: lin out in io back);
      `on: [a, b]` shows it only in that part of the beat; `kf: {prop: [[k, v], ...]}` keyframes a prop.
"""
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPECS = ROOT / "docs" / "storyboards"
OUT = ROOT / "qa" / "canvas" / "10-motion-storyboards"
STATUS = {"OK": "ok", "WEAK": "weak", "BAD - remake": "bad", "REMADE Day 22": "remade"}
TYPES = {"bg", "player", "pet", "bubble", "frame", "cam", "orbit", "arrow", "streaks", "bits", "ring", "burst", "flash",
         "dim", "vignette", "bars", "text", "ui", "pill", "box", "beam", "rays", "dust", "cursor", "shake", "wings",
         "bar", "note", "pad", "cloud", "mast", "bands", "lids", "sheen"}
BGS = {"sky", "petal", "space", "storm", "hub", "meadow", "black", "white", "ui", "dusk"}
XY = ("x", "y")
NEEDS = {"player": XY, "pet": XY, "bubble": XY, "text": XY, "ui": XY, "pill": XY, "box": XY, "ring": XY, "burst": XY,
         "dust": XY, "cursor": XY, "cam": XY, "orbit": XY, "mast": XY, "bands": XY, "bar": XY, "wings": XY, "pad": XY,
         "cloud": XY, "rays": XY, "arrow": ("x", "y", "x2", "y2"), "beam": ("x",), "note": ("v",)}
BOARD_KEYS = ("id", "name", "code", "trigger", "status", "verdict", "now", "plan", "beats")
BEAT_KEYS = ("n", "d", "shot", "act", "vfx", "sfx", "ui", "draw")
EASES = {"lin", "out", "in", "io", "back"}


def load():
    boards = []
    for f in sorted(SPECS.glob("*.json")):
        spec = json.loads(f.read_text(encoding="utf-8"))
        for b in spec["boards"]:
            b.setdefault("area", spec.get("area", f.stem))
            b["_file"] = f.name
            boards.append(b)
    return boards


def check(boards):
    errors, seen = [], set()
    for b in boards:
        where = f"{b.get('_file')}:{b.get('id', '?')}"
        for k in BOARD_KEYS:
            if not b.get(k):
                errors.append(f"{where}: missing {k}")
        if b.get("id") in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(b.get("id"))
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(b.get("id", ""))):
            errors.append(f"{where}: id must be lower-case-with-dashes")
        if b.get("status") not in STATUS:
            errors.append(f"{where}: status {b.get('status')!r} not in {list(STATUS)}")
        if b.get("bg", "sky") not in BGS:
            errors.append(f"{where}: bg {b.get('bg')!r}")
        for i, beat in enumerate(b.get("beats") or [], 1):
            bw = f"{where} beat {i}"
            for k in BEAT_KEYS:
                if k not in beat:
                    errors.append(f"{bw}: missing {k}")
            if not isinstance(beat.get("d"), (int, float)) or beat["d"] <= 0:
                errors.append(f"{bw}: d must be > 0")
            if beat.get("bg", "sky") not in BGS:
                errors.append(f"{bw}: bg {beat.get('bg')!r}")
            for el in beat.get("draw") or []:
                t = el.get("t")
                if t not in TYPES:
                    errors.append(f"{bw}: unknown element {t!r}")
                for p in NEEDS.get(t, ()):
                    if p not in el:
                        errors.append(f"{bw}: {t} needs {p}")
                if t == "bg" and el.get("v") not in BGS:
                    errors.append(f"{bw}: bg {el.get('v')!r}")
                if "to" in el and not isinstance(el["to"], dict):
                    errors.append(f"{bw}: {t}.to must be an object")
                if "on" in el and not (isinstance(el["on"], list) and len(el["on"]) == 2):
                    errors.append(f"{bw}: {t}.on must be [a, b]")
                if "e" in el and el["e"] not in EASES:
                    errors.append(f"{bw}: {t}.e {el['e']!r}")
                for prop, keys in (el.get("kf") or {}).items():
                    if not all(isinstance(p, list) and len(p) == 2 for p in keys):
                        errors.append(f"{bw}: {t}.kf.{prop} must be [[k, v], ...]")
    return errors


def controls(b):
    out = {}
    for i, beat in enumerate(b["beats"], 1):
        d = float(beat["d"])
        out[f"b{i}"] = {"type": "range", "label": f"{i}. {beat['n']}"[:28], "min": round(max(0.02, d * 0.25), 2),
                        "max": round(max(d * 3, d + 1.0), 2), "step": 0.01, "value": d, "unit": "s"}
    out["speed"] = {"type": "range", "label": "Playback speed", "min": 0.25, "max": 2, "step": 0.05, "value": 1,
                    "unit": "x"}
    return out


def card(b):
    e = html.escape
    spec = {k: b[k] for k in ("id", "name", "bg") if k in b}
    spec["beats"] = b["beats"]
    remade = b["status"].startswith("REMADE")
    head = ("<!--CONTROLS\n" + json.dumps(controls(b), indent=1) + "\n-->\n")
    page = PAGE
    for key, val in {
        "NAME": e(b["name"]), "STATUS": e(b["status"]), "CLS": STATUS[b["status"]], "TRIGGER": e(b["trigger"]),
        "AREA": e(b["area"]), "CODE": e(b["code"]), "VERDICT": e(b["verdict"]), "NOW": e(b["now"]),
        "PLAN": e(b["plan"]), "NOWTITLE": "OLD VERSION (WHY IT WAS REMADE)" if remade else "NOW (FROM THE CODE)",
    }.items():
        page = page.replace("{{" + key + "}}", val)
    return head + page.replace("__SPEC__", json.dumps(spec).replace("</", "<\\/")).replace("__JS__", JS)


def index_md(boards, files):
    count = {s: sum(b["status"] == s for b in boards) for s in STATUS}
    lines = [
        "# Motion storyboards (Day 22)",
        "",
        "One card per transition, cutscene and animation in Fly & Save Pets!. Each card plays its PLANNED version as an animatic:",
        "press Play or drag the scrubber, click a panel to jump to it, and retime any beat with its slider. Mark a card",
        "OK or Needs edit and comment; the beat sliders' values come back with the review.",
        "",
        "Standard (owner, Day 22, from the wing-upgrade exemplar): the character acts (gaze, head turns, poses, emotion);",
        "the camera follows that acting; every piece of UI is revealed one at a time on an action beat, in the world or",
        "next to the thing it describes, with its own animation. In each card's beat table: CAMERA, CHARACTER, and UI ON",
        "THIS BEAT.",
        "",
        "Specs live in `docs/storyboards/*.json`; rebuild the cards with `python tools/storyboard_cards.py`.",
        "",
        "Status: " + ", ".join(f"{n} {s}" for s, n in count.items() if n),
        "",
        "| # | Card | Area | Where in code | Status | Verdict |",
        "|---|------|------|---------------|--------|---------|",
    ]
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
    for n, (b, f) in enumerate(zip(boards, files), 1):
        lines.append(f"| {n:02d} | {cell(b['name'])} (`{f}`) | {cell(b['area'])} | {cell(b['code'])} | "
                     f"**{b['status']}** | {cell(b['verdict'])} |")
    lines += ["", "Not covered yet (small or no motion worth a board): Sky Salute button, Major Sky Event skies",
              "(EventSky), Daily and Index window contents beyond the shared window open, Playtime screen, tutorial",
              "objective banner.", ""]
    return "\n".join(lines)


def smoke(paths):
    """Runs every card's script in node with a stub DOM and canvas, through the whole timeline and every beat."""
    node = shutil.which("node")
    if not node:
        print("smoke: node not found, skipped")
        return True
    harness = SMOKE.replace("__FILES__", json.dumps([str(p) for p in paths]))
    r = subprocess.run([node, "-e", harness], capture_output=True, text=True)
    print(r.stdout.strip())
    if r.returncode:
        print(r.stderr.strip())
    return r.returncode == 0


def main():
    boards = load()
    errors = check(boards)
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    OUT.mkdir(parents=True, exist_ok=True)
    files, paths = [], []
    for n, b in enumerate(boards, 1):
        name = f"v1-{n:02d}-{b['id']}.html"
        p = OUT / name
        p.write_text(card(b), encoding="utf-8")
        files.append(name)
        paths.append(p)
    for old in OUT.glob("v1-[0-9][0-9]-*.html"):  # cards of boards since renamed or removed (only this tool writes v1-NN-)
        if old.name not in files:
            old.unlink()
    (OUT / "v0-index.md").write_text(index_md(boards, files), encoding="utf-8")
    print(f"wrote {len(files)} cards + v0-index.md to {OUT.relative_to(ROOT)}")
    if "--no-smoke" not in sys.argv and not smoke(paths):
        sys.exit(1)


PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{{NAME}} - storyboard</title>
<style>
:root { --bg:#14161c; --panel:#1e2129; --panel2:#272b35; --line:rgba(255,255,255,.09); --text:#e9edf5; --mute:#98a1b3;
        --lime:#9dff3c; --gold:#ffd23f; --red:#ff5a5a; --cyan:#5ee6ff; }
* { box-sizing: border-box; }
html, body { margin: 0; background: var(--bg); color: var(--text); font: 12px/1.38 "Segoe UI", system-ui, sans-serif; }
.wrap { padding: 8px; display: flex; flex-direction: column; gap: 8px; }
.panel { background: var(--panel); border-radius: 10px; box-shadow: inset 0 0 0 1px var(--line), 0 1px 0 rgba(0,0,0,.45); }
header { padding: 8px 11px; }
h1 { margin: 0; font-size: 15px; font-weight: 800; display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.st { font-size: 10px; font-weight: 900; letter-spacing: .06em; padding: 2px 8px; border-radius: 999px; color: #101216; }
.st.ok { background: var(--lime); } .st.weak { background: var(--gold); } .st.bad { background: var(--red); }
.st.remade { background: var(--cyan); }
.meta { color: var(--mute); margin-top: 3px; font-size: 11px; } .meta b { color: var(--text); }
.code { font-family: Consolas, monospace; font-size: 10px; }
.verdict { margin-top: 5px; font-weight: 600; }
.notes { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.notes .panel { padding: 7px 11px; } .notes p { margin: 0; color: #d3d9e6; }
.notes h3 { margin: 0 0 3px; font-size: 10px; letter-spacing: .07em; color: var(--gold); }
.notes .plan h3 { color: var(--lime); }
main { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(170px, 1fr); gap: 8px; }
@media (max-width: 540px) { main, .notes { grid-template-columns: 1fr; } }
.stagebox { padding: 6px; display: flex; flex-direction: column; gap: 6px; min-width: 0; }
#stage { width: 100%; aspect-ratio: 16 / 9; display: block; border-radius: 7px; background: #000; }
.transport { display: flex; align-items: center; gap: 7px; }
button { background: var(--panel2); color: var(--text); border: 0; border-radius: 7px; box-shadow: inset 0 0 0 1px var(--line);
         padding: 3px 10px; font: 800 11px "Segoe UI", system-ui, sans-serif; cursor: pointer; min-width: 52px; }
button:hover { box-shadow: inset 0 0 0 1px var(--lime); }
input[type=range] { flex: 1; accent-color: var(--lime); min-width: 0; }
#clock { font-variant-numeric: tabular-nums; color: var(--mute); min-width: 88px; text-align: right; font-size: 11px; }
#strip { display: flex; gap: 5px; overflow-x: auto; padding-bottom: 3px; }
.th { flex: 0 0 auto; width: 96px; cursor: pointer; border-radius: 7px; padding: 3px; background: var(--panel2);
      box-shadow: inset 0 0 0 1px var(--line); }
.th.on { box-shadow: inset 0 0 0 2px var(--lime); }
.th canvas { width: 100%; aspect-ratio: 16 / 9; display: block; border-radius: 4px; background: #000; }
.th div { font-size: 10px; color: var(--mute); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-top: 2px; }
aside { padding: 8px 11px; overflow: auto; min-width: 0; }
aside h2 { margin: 0 0 6px; font-size: 13px; }
aside dl { margin: 0; display: grid; grid-template-columns: auto 1fr; gap: 4px 9px; }
aside dt { color: var(--lime); font-weight: 800; font-size: 10px; letter-spacing: .05em; padding-top: 1px; }
aside dd { margin: 0; }
.tbl { padding: 4px 6px; overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 11px; }
th, td { text-align: left; vertical-align: top; padding: 4px 5px; border-bottom: 1px solid var(--line); }
th { color: var(--mute); font-size: 10px; letter-spacing: .05em; font-weight: 700; }
tbody tr { cursor: pointer; } tr.on td { background: rgba(157,255,60,.08); }
td.n { color: var(--lime); font-weight: 800; white-space: nowrap; } td.tm { white-space: nowrap; color: var(--mute); }
</style>
</head>
<body>
<div class="wrap">
  <header class="panel">
    <h1><span class="st {{CLS}}">{{STATUS}}</span>{{NAME}}</h1>
    <div class="meta">Trigger: <b>{{TRIGGER}}</b> &middot; Length: <b id="tot">-</b> &middot; {{AREA}}</div>
    <div class="meta code">{{CODE}}</div>
    <div class="verdict">{{VERDICT}}</div>
  </header>
  <section class="notes">
    <div class="panel now"><h3>{{NOWTITLE}}</h3><p>{{NOW}}</p></div>
    <div class="panel plan"><h3>PLANNED VERSION</h3><p>{{PLAN}}</p></div>
  </section>
  <main>
    <section class="panel stagebox">
      <canvas id="stage"></canvas>
      <div class="transport"><button id="play">Pause</button><input id="scrub" type="range" min="0" max="1000" value="0"><span id="clock">0.00 s</span></div>
      <div id="strip"></div>
    </section>
    <aside class="panel" id="beat"></aside>
  </main>
  <section class="panel tbl">
    <table>
      <thead><tr><th>#</th><th>TIME</th><th>BEAT</th><th>CAMERA</th><th>CHARACTER</th><th>UI ON THIS BEAT</th><th>VFX</th><th>SFX</th></tr></thead>
      <tbody id="rows"></tbody>
    </table>
  </section>
</div>
<script>
const SB = __SPEC__;
__JS__
</script>
</body>
</html>
"""

JS = r"""
// The host supplies window.P (beat lengths b1..bN in seconds, speed); opened on its own the spec's values are used.
const P = window.P || (window.P = {});
SB.beats.forEach((b, i) => { if (typeof P['b' + (i + 1)] !== 'number') P['b' + (i + 1)] = b.d; });
if (typeof P.speed !== 'number') P.speed = 1;

const W = 320, H = 180, PI = Math.PI;
const FONT = '"Segoe UI", "Arial Black", system-ui, sans-serif';
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const rnd = (i) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const EASE = {
  lin: (u) => u, out: (u) => 1 - Math.pow(1 - u, 3), in: (u) => u * u * u,
  io: (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2),
  back: (u) => { const c = 2.4, y = u - 1; return 1 + (c + 1) * y * y * y + c * y * y; },
};
const fmt = (n) => Math.round(n).toLocaleString('en-US');
function hexA(c, a) {
  if (typeof c !== 'string' || c[0] !== '#' || c.length !== 7) return c || '#ffffff';
  const n = parseInt(c.slice(1), 16);
  return 'rgba(' + ((n >> 16) & 255) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a + ')';
}
function shade(c, k) { // k > 0 toward white, < 0 toward black
  if (typeof c !== 'string' || c[0] !== '#' || c.length !== 7) return c;
  const n = parseInt(c.slice(1), 16), to = k > 0 ? 255 : 0, a = Math.abs(k);
  const ch = (v) => Math.round(v + (to - v) * a);
  return 'rgb(' + ch((n >> 16) & 255) + ',' + ch((n >> 8) & 255) + ',' + ch(n & 255) + ')';
}
function rr(ctx, x, y, w, h, r) { ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); else ctx.rect(x, y, w, h); }
function ell(ctx, x, y, rx, ry) { ctx.beginPath(); ctx.ellipse(x, y, Math.max(0.01, rx), Math.max(0.01, ry), 0, 0, PI * 2); }
function star4(ctx, x, y, r, rot) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot || 0); ctx.beginPath();
  for (let i = 0; i < 8; i++) { const rr2 = i % 2 ? r * 0.34 : r, a = i * PI / 4; ctx.lineTo(Math.cos(a) * rr2, Math.sin(a) * rr2); }
  ctx.closePath(); ctx.fill(); ctx.restore();
}
function label(ctx, text, x, y, size, fill, stroke, align) {
  ctx.font = '900 ' + size + 'px ' + FONT; ctx.textAlign = align || 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.lineWidth = Math.max(2, size * 0.22); ctx.strokeStyle = stroke || '#14161c'; ctx.strokeText(text, x, y);
  ctx.fillStyle = fill; ctx.fillText(text, x, y);
}
function track(keys, k) {
  if (k <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (k <= keys[i][0]) { const a = keys[i - 1], b = keys[i]; return lerp(a[1], b[1], (k - a[0]) / Math.max(1e-6, b[0] - a[0])); }
  return keys[keys.length - 1][1];
}
// An element's props at beat progress k: its own window a..b, the eased move toward `to`, keyframes `kf`.
function props(el, k) {
  const o = Object.assign({}, el), a = el.a == null ? 0 : el.a, b = el.b == null ? 1 : el.b;
  const raw = clamp((k - a) / Math.max(1e-6, b - a));
  o.u = (EASE[el.e] || (el.to ? EASE.io : EASE.lin))(raw);
  if (el.to) for (const key in el.to) {
    const v0 = el[key], v1 = el.to[key];
    o[key] = typeof v0 === 'number' && typeof v1 === 'number' ? v0 + (v1 - v0) * o.u : (o.u >= 0.5 ? v1 : v0);
  }
  if (el.kf) for (const key in el.kf) o[key] = track(el.kf[key], k);
  o.k = k;
  return o;
}

const R = {};
R.bg = (ctx, o, t) => {
  const v = o.v || 'sky';
  if (v === 'black' || v === 'white') { ctx.fillStyle = v === 'black' ? '#000' : '#fff'; ctx.fillRect(0, 0, W, H); return; }
  const G = { sky: ['#3ea6ff', '#cdeeff'], petal: ['#ff8fc8', '#ffe6f2'], space: ['#04071a', '#20155a'], storm: ['#22263a', '#5d6383'],
    hub: ['#43aaf6', '#d8f2ff'], meadow: ['#5cb6ff', '#e4f7ff'], ui: ['#181b22', '#252933'], dusk: ['#ff9a6b', '#4a2f86'] }[v] || ['#3ea6ff', '#cdeeff'];
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, G[0]); g.addColorStop(1, G[1]);
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  if (v === 'space' || v === 'dusk') for (let i = 0; i < 40; i++) {
    ctx.globalAlpha = 0.35 + 0.65 * Math.abs(Math.sin(t * (0.6 + rnd(i)) + i)); ctx.fillStyle = '#ffffff';
    ctx.fillRect(rnd(i + 3) * W, rnd(i + 7) * H * (v === 'dusk' ? 0.6 : 1), 1.2, 1.2);
  }
  ctx.globalAlpha = 1;
  if (v === 'sky' || v === 'petal' || v === 'hub' || v === 'meadow' || v === 'storm') {
    const col = v === 'storm' ? 'rgba(70,74,104,.9)' : v === 'petal' ? 'rgba(255,240,248,.9)' : 'rgba(255,255,255,.9)';
    for (let i = 0; i < 4; i++) {
      const s = 0.6 + (i % 3) * 0.25, x = ((i * 97 + t * (3 + i)) % (W + 120)) - 60, y = 18 + (i * 37) % 60;
      cloud(ctx, x, y, 70 * s, col);
    }
  }
  if (v === 'storm' && Math.sin(t * 1.7) > 0.985) { ctx.fillStyle = 'rgba(220,235,255,.35)'; ctx.fillRect(0, 0, W, H); }
  if (v === 'hub' || v === 'meadow') {
    const gy = H * 0.64, gg = ctx.createLinearGradient(0, gy, 0, H);
    gg.addColorStop(0, v === 'hub' ? '#7dd85f' : '#8be06a'); gg.addColorStop(1, v === 'hub' ? '#4fb045' : '#4ea84a');
    ctx.fillStyle = gg; ctx.fillRect(0, gy, W, H - gy);
    ctx.fillStyle = 'rgba(255,255,255,.08)';
    if (v === 'hub') for (let j = 0; j < 6; j++) ctx.fillRect(0, gy + 6 + j * j * 2.2, W, 1);
    else for (let i = 0; i < 26; i++) { ctx.fillStyle = ['#fff6a8', '#ffffff', '#ffb3d9'][i % 3]; ctx.fillRect(rnd(i) * W, gy + 4 + rnd(i + 5) * (H - gy - 6), 1.6, 1.6); }
    ctx.fillStyle = v === 'hub' ? '#5aa860' : '#4f9a58';
    ctx.beginPath(); ctx.moveTo(0, gy); for (let x = 0; x <= W; x += 20) ctx.lineTo(x, gy - 6 - 5 * Math.sin(x * 0.05)); ctx.lineTo(W, gy); ctx.fill();
  }
  if (v === 'ui') for (let i = 0; i < 5; i++) { ctx.fillStyle = ['rgba(94,230,255,.07)', 'rgba(157,255,60,.05)', 'rgba(255,210,63,.05)'][i % 3]; ell(ctx, rnd(i) * W, rnd(i + 2) * H, 70, 50); ctx.fill(); }
};
function cloud(ctx, x, y, s, col) {
  ctx.fillStyle = col;
  ell(ctx, x, y, s * 0.5, s * 0.22); ctx.fill(); ell(ctx, x - s * 0.25, y + s * 0.03, s * 0.3, s * 0.16); ctx.fill();
  ell(ctx, x + s * 0.28, y + s * 0.04, s * 0.32, s * 0.15); ctx.fill(); ell(ctx, x + s * 0.05, y - s * 0.1, s * 0.28, s * 0.2); ctx.fill();
}
R.cloud = (ctx, o) => { ctx.globalAlpha = o.al == null ? 1 : clamp(o.al); cloud(ctx, o.x * W, o.y * H, (o.s || 0.3) * W, o.c || '#ffffff'); };

// lean, arm L, arm R, leg L, leg R (degrees from straight down, + = outward), crouch (0..1)
const POSE = {
  stand: [0, 12, 12, 4, 4, 0], crouch: [10, 35, 35, 30, 30, 0.38], leap: [20, 150, 140, 40, 15, 0.05], reach: [22, 172, 70, 25, 5, 0],
  cheer: [0, 160, 160, 8, 8, 0], arms: [0, 95, 95, 6, 6, 0], fly: [0, 170, 170, 4, 4, 0], glide: [0, 100, 100, 6, 6, 0],
  fall: [0, 140, 130, 28, 22, 0], lie: [0, 15, 15, 3, 3, 0], sit: [-5, 25, 25, 80, 80, 0.45], kneel: [5, 20, 20, 55, 12, 0.3],
  wave: [0, 12, 160, 4, 4, 0], whistle: [0, 15, 150, 4, 4, 0],
  touch: [-6, 14, 168, 4, 4, 0], hips: [0, 38, 38, 8, 8, 0], point: [0, 14, 95, 5, 5, 0], hug: [18, 70, 70, 30, 30, 0.38],
  sad: [14, 4, 4, 3, 3, 0], gasp: [-4, 150, 150, 5, 5, 0], show: [0, 14, 175, 6, 6, 0], flex: [0, 115, 115, 10, 10, 0],
};
const CENTRED = { fly: 1, fall: 1, glide: 1, lie: 1 };
function wingPair(ctx, cx, cy, size, color, open, t, flap, seg) {
  const n = seg == null ? 3 : clamp(seg, 0, 3), beat = flap ? Math.sin(t * 9) * 0.35 : 0;
  for (const side of [-1, 1]) {
    // open 0 = folded down along the back, 0.55 = level, 1 = raised high
    const ang = (-55 + 100 * clamp(open + beat, -0.2, 1.2)) * PI / 180, dx = Math.cos(ang) * side, dy = -Math.sin(ang);
    for (let i = 0; i < 3; i++) {
      const vis = clamp(n - i); if (vis <= 0) break;
      const d = size * (0.2 + 0.3 * i), b = size * (0.3 - 0.06 * i) * vis;
      ctx.save(); ctx.translate(cx + dx * d, cy + dy * d + i * size * 0.05); ctx.rotate(-side * ang * 0.5);
      // leading-edge block plus a lighter trailing feather block under it, so the pair reads as wings, not a cube chain
      ctx.fillStyle = shade(color, -0.12); ctx.fillRect(-b * 0.42, b * 0.55, b * 0.84, b * 0.9);
      ctx.strokeStyle = 'rgba(0,0,0,.28)'; ctx.lineWidth = 0.8; ctx.strokeRect(-b * 0.42, b * 0.55, b * 0.84, b * 0.9);
      ctx.fillStyle = i === 0 ? color : shade(color, 0.18 * i); ctx.fillRect(-b / 2, -b / 2, b, b * 1.15);
      ctx.strokeRect(-b / 2, -b / 2, b, b * 1.15); ctx.restore();
    }
  }
}
function limb(ctx, x0, y0, len, deg, side, col, lw) {
  const a = deg * PI / 180; ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0 + side * Math.sin(a) * len, y0 + Math.cos(a) * len); ctx.stroke();
}
R.player = (ctx, o, t) => {
  const L = (o.s || 0.38) * H, p = (POSE[o.pose] || POSE.stand).slice();
  if (o.pose === 'fall') { p[1] += Math.sin(t * 9) * 15; p[2] -= Math.sin(t * 9 + 1) * 15; }
  if (o.pose === 'wave') p[2] += Math.sin(t * 10) * 15;
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  const centred = CENTRED[o.pose];
  ctx.translate(o.x * W, o.y * H - (centred ? 0 : L * 0.5));
  ctx.rotate(((o.rot || 0) + (o.pose === 'lie' ? 90 : 0)) * PI / 180);
  if (o.flip) ctx.scale(-1, 1);
  ctx.translate(0, L * 0.5);
  const leg = 0.36 * L, torso = 0.32 * L, head = 0.21 * L, arm = 0.3 * L, lw = 0.1 * L, hipY = -leg * (1 - p[5]);
  // legs: thigh to the knee, shin to the foot (on the ground when crouched)
  for (const side of [-1, 1]) {
    const a = (side < 0 ? p[3] : p[4]) * PI / 180, hx = side * lw * 0.45;
    const kx = hx + side * Math.sin(a) * leg * 0.5, ky = hipY + Math.cos(a) * leg * 0.5;
    const fx = p[5] > 0 ? hx + side * lw * 0.6 : hx + side * Math.sin(a) * leg, fy = p[5] > 0 ? 0 : hipY + Math.cos(a) * leg;
    ctx.strokeStyle = '#2d3b6b'; ctx.lineWidth = lw; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(hx, hipY); ctx.lineTo(kx, ky); ctx.lineTo(fx, fy); ctx.stroke();
  }
  ctx.translate(0, hipY); ctx.rotate(p[0] * PI / 180);
  const sh = -torso;
  const wings = () => { if (o.wings) wingPair(ctx, 0, sh + torso * 0.3, L * 0.8, o.wings, o.open == null ? 0.7 : o.open, t, o.flap, o.seg); };
  if (!o.back) wings(); // seen from the front the wings are behind the body, from the back over it
  rr(ctx, -lw * 1.1, sh, lw * 2.2, torso, lw * 0.5); ctx.fillStyle = o.c || '#4aa8ff'; ctx.fill();
  ctx.strokeStyle = 'rgba(0,0,0,.3)'; ctx.lineWidth = 0.8; ctx.stroke();
  limb(ctx, -lw * 1.1, sh + lw * 0.4, arm, p[1], -1, '#ffd2a6', lw * 0.85);
  limb(ctx, lw * 1.1, sh + lw * 0.4, arm, p[2], 1, '#ffd2a6', lw * 0.85);
  const lk = (o.look || 0) * head * 0.22, up = (o.up || 0) * head * 0.12;
  ctx.save(); ctx.translate(lk * 0.5, 0); ctx.rotate((o.look || 0) * 0.12);
  rr(ctx, -head / 2, sh - head * 1.02, head, head, head * 0.25); ctx.fillStyle = '#ffd2a6'; ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#3b2a20'; rr(ctx, -head / 2 - (o.back ? 0 : lk * 0.4), sh - head * 1.06, head, head * (o.back ? 0.95 : 0.3), head * 0.2); ctx.fill();
  if (!o.back) {
    ctx.fillStyle = '#1a1a1a'; ctx.fillRect(-head * 0.24 + lk, sh - head * 0.55 - up, head * 0.1, head * 0.16); ctx.fillRect(head * 0.14 + lk, sh - head * 0.55 - up, head * 0.1, head * 0.16);
    if (o.face) {
      ctx.strokeStyle = ctx.fillStyle = '#1a1a1a'; ctx.lineWidth = Math.max(0.8, head * 0.06); const mx = lk * 0.8, my = sh - head * 0.26 - up;
      if (o.face === 'o') { ell(ctx, mx, my, head * 0.08, head * 0.1); ctx.fill(); }
      else { ctx.beginPath(); ctx.arc(mx, my + (o.face === 'sad' ? head * 0.1 : -head * 0.06), head * 0.12, o.face === 'sad' ? PI * 1.15 : PI * 0.15, o.face === 'sad' ? PI * 1.85 : PI * 0.85); ctx.stroke(); }
    }
  }
  ctx.restore();
  if (o.back) wings();
};
R.wings = (ctx, o, t) => { ctx.globalAlpha = o.al == null ? 1 : clamp(o.al); wingPair(ctx, o.x * W, o.y * H, (o.s || 0.25) * H, o.c || '#7fd8ff', o.open == null ? 1 : o.open, t, o.flap, o.seg); };
function petAt(ctx, x, y, S, c, sil, t, noshadow) {
  const d = sil ? '#0b0d14' : shade(c, -0.25), body = sil ? '#0b0d14' : c;
  if (!noshadow) { ctx.fillStyle = 'rgba(0,0,0,.18)'; ell(ctx, x, y, S * 0.55, S * 0.1); ctx.fill(); }
  ctx.save(); ctx.translate(x, y);
  ctx.lineWidth = 1.1; ctx.strokeStyle = sil ? 'rgba(200,230,255,.75)' : 'rgba(0,0,0,.28)';
  ctx.fillStyle = d; for (const lx of [-0.32, -0.12, 0.12, 0.32]) { rr(ctx, lx * S - S * 0.06, -S * 0.22, S * 0.12, S * 0.22, 2); ctx.fill(); ctx.stroke(); }
  ctx.fillStyle = body;
  ctx.save(); ctx.translate(-S * 0.42, -S * 0.5); ctx.rotate(-0.8 + Math.sin(t * 6) * 0.25); rr(ctx, -S * 0.06, -S * 0.3, S * 0.12, S * 0.32, 3); ctx.fill(); ctx.stroke(); ctx.restore();
  rr(ctx, -S * 0.48, -S * 0.62, S * 0.9, S * 0.44, S * 0.12); ctx.fill(); ctx.stroke();
  rr(ctx, S * 0.1, -S * 0.98, S * 0.46, S * 0.42, S * 0.1); ctx.fill(); ctx.stroke();
  for (const ex of [0.16, 0.4]) { ctx.beginPath(); ctx.moveTo(ex * S, -S * 0.94); ctx.lineTo((ex + 0.05) * S, -S * 1.12); ctx.lineTo((ex + 0.13) * S, -S * 0.95); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  ctx.fillStyle = sil ? '#ffffff' : '#1a1a1a'; ell(ctx, S * 0.43, -S * 0.8, S * 0.035, S * 0.05); ctx.fill();
  ctx.restore();
}
R.pet = (ctx, o, t) => {
  const S = (o.s || 0.18) * H, y = o.y * H - (o.hop ? Math.abs(Math.sin(t * 7 + o.x * 5)) * S * 0.25 : 0);
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x * W, 0); if (o.flip) ctx.scale(-1, 1); ctx.translate(-o.x * W, 0);
  petAt(ctx, o.x * W, y, S, o.c || '#ffb347', o.sil, t, o.noshadow);
};
R.bubble = (ctx, o, t) => {
  const x = o.x * W, y = o.y * H, r = (o.r == null ? 0.12 : o.r) * H; if (r < 0.5) return;
  const wob = Math.sin(t * 3 + o.x * 9) * 0.04, st = o.state || 'idle';
  const rim = st === 'gold' ? '#ffd23f' : st === 'grey' ? '#9aa0aa' : '#bfefff';
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.fillStyle = 'rgba(0,0,0,.16)'; ell(ctx, x, (o.gy == null ? o.y + (o.r || 0.12) * 1.6 : o.gy) * H, r * 0.75, r * 0.16); ctx.fill();
  if (o.pet !== false) petAt(ctx, x - r * 0.05, y + r * 0.45, r * 0.95, '#000000', true, t, true);
  ctx.save(); ctx.translate(x, y); ctx.scale(1 + wob, 1 - wob);
  const g = ctx.createRadialGradient(-r * 0.3, -r * 0.35, r * 0.1, 0, 0, r);
  g.addColorStop(0, 'rgba(255,255,255,.32)'); g.addColorStop(0.7, hexA(rim, 0.1)); g.addColorStop(1, hexA(rim, 0.55));
  if (st === 'gold') { ctx.shadowColor = '#ffd23f'; ctx.shadowBlur = 12 + 6 * Math.sin(t * 6); }
  ell(ctx, 0, 0, r, r); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = st === 'gold' ? 2.2 : 1.4; ctx.strokeStyle = rim; ctx.stroke();
  ctx.shadowBlur = 0;
  const hue = ctx.createLinearGradient(-r, -r, r, r); // the shimmer: a thin rainbow film turning round the edge
  hue.addColorStop(0, 'rgba(255,120,220,.0)'); hue.addColorStop((Math.sin(t * 1.3) + 1) / 2 * 0.8 + 0.1, 'rgba(120,255,240,.35)'); hue.addColorStop(1, 'rgba(255,240,120,.0)');
  ctx.lineWidth = 2; ctx.strokeStyle = hue; ell(ctx, 0, 0, r * 0.93, r * 0.93); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.arc(0, 0, r * 0.72, PI * 1.08, PI * 1.42); ctx.stroke();
  ctx.fillStyle = '#ffffff'; ell(ctx, -r * 0.42, -r * 0.5, r * 0.07, r * 0.07); ctx.fill();
  ctx.restore();
};
R.frame = (ctx, o) => {
  const w = (o.w || 0.8) * W, h = (o.h || 0.8) * H, x = (o.x == null ? 0.5 : o.x) * W - w / 2, y = (o.y == null ? 0.5 : o.y) * H - h / 2;
  ctx.strokeStyle = 'rgba(255,255,255,.7)'; ctx.lineWidth = 0.8; ctx.setLineDash([3, 3]); ctx.strokeRect(x, y, w, h); ctx.setLineDash([]);
  ctx.lineWidth = 2; ctx.strokeStyle = '#ffffff'; const c = 7;
  for (const [cx, cy, sx, sy] of [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]]) { ctx.beginPath(); ctx.moveTo(cx + sx * c, cy); ctx.lineTo(cx, cy); ctx.lineTo(cx, cy + sy * c); ctx.stroke(); }
  if (o.v) label(ctx, o.v, x + 4, y + 7, 7, '#ffffff', '#14161c', 'left');
};
R.cam = (ctx, o) => {
  ctx.translate(o.x * W, o.y * H);
  if (o.v) label(ctx, o.v, 0, 12, 6.5, '#ffffff', '#14161c');
  ctx.rotate((o.ang || 0) * PI / 180);
  rr(ctx, -8, -5, 11, 10, 2); ctx.fillStyle = '#e8edf7'; ctx.fill(); ctx.strokeStyle = '#14161c'; ctx.lineWidth = 1; ctx.stroke();
  ctx.beginPath(); ctx.moveTo(3, -3); ctx.lineTo(10, -6); ctx.lineTo(10, 6); ctx.lineTo(3, 3); ctx.closePath(); ctx.fillStyle = '#9aa6c0'; ctx.fill(); ctx.stroke();
};
R.orbit = (ctx, o, t) => {
  const cx = o.x * W, cy = o.y * H, rx = (o.r || 0.3) * H * 1.3, ry = rx * 0.32, dir = o.dir || 1;
  ctx.strokeStyle = o.c || 'rgba(255,255,255,.85)'; ctx.lineWidth = 1.4; ctx.setLineDash([5, 4]); ctx.lineDashOffset = -t * 20 * dir;
  ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, 0, 0.25, PI * 1.85); ctx.stroke(); ctx.setLineDash([]);
  const a = dir > 0 ? PI * 1.85 : 0.25, px = cx + Math.cos(a) * rx, py = cy + Math.sin(a) * ry;
  ctx.save(); ctx.translate(px, py); ctx.rotate(a + (dir > 0 ? PI / 2 : -PI / 2)); ctx.fillStyle = o.c || '#ffffff';
  ctx.beginPath(); ctx.moveTo(5, 0); ctx.lineTo(-3, -4); ctx.lineTo(-3, 4); ctx.closePath(); ctx.fill(); ctx.restore();
  if (o.v) label(ctx, o.v, cx, cy + ry + 8, 6.5, '#ffffff', '#14161c');
};
R.arrow = (ctx, o, t) => {
  const x1 = o.x * W, y1 = o.y * H, x2 = o.x2 * W, y2 = o.y2 * H, cv = o.cv == null ? 0.2 : o.cv;
  const cx = (x1 + x2) / 2 - (y2 - y1) * cv, cy = (y1 + y2) / 2 + (x2 - x1) * cv;
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.strokeStyle = o.c || '#ffffff'; ctx.lineWidth = o.lw || 1.6; ctx.setLineDash([5, 4]); ctx.lineDashOffset = -t * 25;
  ctx.beginPath(); ctx.moveTo(x1, y1); ctx.quadraticCurveTo(cx, cy, x2, y2); ctx.stroke(); ctx.setLineDash([]);
  const a = Math.atan2(y2 - cy, x2 - cx);
  ctx.save(); ctx.translate(x2, y2); ctx.rotate(a); ctx.fillStyle = o.c || '#ffffff';
  ctx.beginPath(); ctx.moveTo(4, 0); ctx.lineTo(-5, -4.5); ctx.lineTo(-5, 4.5); ctx.closePath(); ctx.fill(); ctx.restore();
};
R.streaks = (ctx, o, t) => {
  const n = o.n || 18, len = (o.len || 0.25) * H, sp = o.sp || 1.4, dir = o.dir || 'up';
  ctx.strokeStyle = o.c || '#ffffff'; ctx.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    ctx.globalAlpha = (o.al == null ? 0.6 : o.al) * (0.35 + 0.65 * rnd(i + 3)); ctx.lineWidth = 0.6 + rnd(i + 9) * 1.6;
    const f = t * sp * (0.6 + rnd(i + 5)); ctx.beginPath();
    if (dir === 'in') {
      const a = rnd(i) * PI * 2, d = (f * 0.5 + rnd(i + 1)) % 1, r0 = d * d * W * 0.75, cx = (o.x == null ? 0.5 : o.x) * W, cy = (o.y == null ? 0.5 : o.y) * H;
      ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0 * 0.7); ctx.lineTo(cx + Math.cos(a) * (r0 + len * d), cy + Math.sin(a) * (r0 + len * d) * 0.7);
    } else if (dir === 'up' || dir === 'down') {
      const x = rnd(i) * W, y = (f * H + rnd(i + 1) * (H + 2 * len)) % (H + 2 * len) - len, yy = dir === 'up' ? H - y : y;
      ctx.moveTo(x, yy); ctx.lineTo(x, yy + (dir === 'up' ? len : -len));
    } else {
      const y = rnd(i) * H, x = (f * W + rnd(i + 1) * (W + 2 * len)) % (W + 2 * len) - len, xx = dir === 'left' ? W - x : x;
      ctx.moveTo(xx, y); ctx.lineTo(xx + (dir === 'left' ? len : -len), y);
    }
    ctx.stroke();
  }
};
const BIT = { petal: '#ff9fd0', star: '#fffbe0', cube: '#7fd8ff', rain: '#bfe3ff', feather: '#ffffff', coin: '#ffd23f', drop: '#c8f2ff', shard: '#e8f6ff', spark: '#fff6b0', smoke: '#c9ccd6' };
function bit(ctx, kind, x, y, s, rot, c) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.fillStyle = c;
  if (kind === 'petal') { ell(ctx, 0, 0, s, s * 0.55); ctx.fill(); }
  else if (kind === 'star') star4(ctx, 0, 0, s, 0);
  else if (kind === 'cube') { ctx.fillRect(-s / 2, -s / 2, s, s); ctx.strokeStyle = 'rgba(0,0,0,.3)'; ctx.lineWidth = 0.6; ctx.strokeRect(-s / 2, -s / 2, s, s); }
  else if (kind === 'rain') ctx.fillRect(-0.4, -s, 0.8, s * 2);
  else if (kind === 'feather') { ell(ctx, 0, 0, s * 0.35, s); ctx.fill(); }
  else if (kind === 'coin') { ell(ctx, 0, 0, s * 0.7, s * 0.7); ctx.fill(); ctx.strokeStyle = '#b07a00'; ctx.lineWidth = 0.8; ctx.stroke(); }
  else if (kind === 'shard') { ctx.beginPath(); ctx.moveTo(0, -s); ctx.lineTo(s * 0.6, s * 0.6); ctx.lineTo(-s * 0.5, s * 0.4); ctx.closePath(); ctx.fill(); }
  else if (kind === 'smoke') { ctx.globalAlpha *= 0.5; ell(ctx, 0, 0, s, s); ctx.fill(); }
  else { ell(ctx, 0, 0, s * 0.45, s * 0.45); ctx.fill(); }
  ctx.restore();
}
R.bits = (ctx, o, t) => {
  const n = o.n || 12, kind = o.kind || 'spark', c = o.c || BIT[kind] || '#ffffff', s0 = (o.sz || 0.03) * H, dir = o.dir || 'float';
  const cx = (o.x == null ? 0.5 : o.x) * W, cy = (o.y == null ? 0.5 : o.y) * H, R0 = (o.r || 0.3) * H, base = o.al == null ? 1 : o.al;
  for (let i = 0; i < n; i++) {
    const a = rnd(i + 1), b = rnd(i + 17), sp = 0.5 + rnd(i + 33); let x, y;
    ctx.globalAlpha = base;
    if (dir === 'up') { x = a * W; y = H + 20 - ((t * sp * 130 + b * (H + 40)) % (H + 40)); }
    else if (dir === 'down') { x = a * W; y = -20 + ((t * sp * 50 + b * (H + 40)) % (H + 40)); }
    else if (dir === 'left') { y = b * H; x = W + 20 - ((t * sp * 170 + a * (W + 40)) % (W + 40)); }
    else if (dir === 'right') { y = b * H; x = -20 + ((t * sp * 170 + a * (W + 40)) % (W + 40)); }
    else if (dir === 'swirl') {
      const ang = a * PI * 2 + t * (1.2 + sp), rad = R0 * (0.45 + 0.55 * b) * (o.conv ? 1 - 0.85 * o.u : 1);
      x = cx + Math.cos(ang) * rad * 1.3; y = cy + Math.sin(ang) * rad * 0.45 - (o.rise || 0) * H * o.u - b * R0 * 0.3;
    } else if (dir === 'out') {
      const ang = a * PI * 2, d = R0 * (0.3 + 0.7 * b) * EASE.out(o.u);
      x = cx + Math.cos(ang) * d * 1.2; y = cy + Math.sin(ang) * d * 0.8 + (o.grav == null ? 30 : o.grav) * o.u * o.u;
      ctx.globalAlpha = base * (1 - o.u * 0.85);
    } else if (dir === 'in') {
      const ang = a * PI * 2, d = R0 * (0.4 + 0.6 * b) * (1 - EASE.in(o.u));
      x = cx + Math.cos(ang) * d * 1.2; y = cy + Math.sin(ang) * d * 0.8;
    } else { x = cx + (a - 0.5) * R0 * 2.4 + Math.sin(t * 0.8 + i) * 6; y = cy + (b - 0.5) * R0 * 1.4 + Math.cos(t * 0.7 + i) * 4; }
    bit(ctx, kind, x, y, s0 * (0.7 + 0.6 * rnd(i + 51)), t * (1 + a * 3) + i, c);
  }
};
R.ring = (ctx, o) => {
  const r = (o.r == null ? 0.2 : o.r) * H, fade = o.fade ? 1 - o.u : 1;
  ctx.globalAlpha = clamp((o.al == null ? 1 : o.al) * fade); ctx.strokeStyle = o.c || '#ffffff'; ctx.lineWidth = (o.lw || 2.5) * (o.fade ? 1 - o.u * 0.6 : 1);
  if (o.glow) { ctx.shadowColor = o.c || '#ffffff'; ctx.shadowBlur = 10; }
  ell(ctx, o.x * W, o.y * H, r * (o.flat ? 1.3 : 1), r * (o.flat ? 0.32 : 1)); ctx.stroke();
};
R.burst = (ctx, o) => {
  const n = o.n || 14, R0 = (o.r || 0.2) * H, cx = o.x * W, cy = o.y * H;
  for (let i = 0; i < n; i++) {
    const a = rnd(i) * PI * 2, d = R0 * (0.3 + 0.7 * rnd(i + 9)) * EASE.out(o.u);
    ctx.globalAlpha = clamp(1 - o.u); ctx.fillStyle = i % 3 ? '#fff6b0' : (o.c || '#ffffff');
    star4(ctx, cx + Math.cos(a) * d, cy + Math.sin(a) * d * 0.8, (2 + rnd(i + 4) * 4) * (1 - o.u * 0.5), a + o.u * 3);
  }
};
R.flash = (ctx, o) => { ctx.globalAlpha = clamp((o.al == null ? 0.8 : o.al) * (o.hold ? 1 : 1 - o.u)); ctx.fillStyle = o.c || '#ffffff'; ctx.fillRect(0, 0, W, H); };
R.dim = (ctx, o) => { ctx.globalAlpha = clamp(o.al == null ? 0.5 : o.al); ctx.fillStyle = o.c || '#000000'; ctx.fillRect(0, 0, W, H); };
R.vignette = (ctx, o) => {
  const s = clamp(o.al == null ? 0.5 : o.al), inner = W * (0.62 - 0.55 * s), outer = inner + W * (0.32 - 0.14 * s);
  const g = ctx.createRadialGradient(W / 2, H / 2, Math.max(1, inner), W / 2, H / 2, outer);
  g.addColorStop(0, hexA(o.c || '#000000', 0)); g.addColorStop(1, hexA(o.c || '#000000', 1)); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
};
R.bars = (ctx, o) => { const h = (o.h == null ? 0.09 : o.h) * H; ctx.globalAlpha = o.al == null ? 1 : clamp(o.al); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, h); ctx.fillRect(0, H - h, W, h); };
R.text = (ctx, o, t) => {
  let v = o.v || '';
  if (o.cf != null) v = (o.pre || '') + fmt(Math.exp(Math.log(o.cf) + (Math.log(o.ct) - Math.log(o.cf)) * Math.pow(o.u, 1.6))) + (o.suf || '');
  let sc = o.sc == null ? 1 : o.sc; if (o.pulse) sc *= 1 + 0.06 * Math.sin(t * 9);
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x * W, o.y * H); ctx.rotate((o.rot || 0) * PI / 180); ctx.scale(Math.max(0.01, sc), Math.max(0.01, sc));
  label(ctx, v, 0, 0, (o.s || 0.08) * H, o.c || '#ffffff', o.k2 || '#14161c');
};
R.ui = (ctx, o) => {
  const w = (o.w || 0.3) * W, h = (o.h || 0.2) * H, sc = o.sc == null ? 1 : o.sc, r = Math.min(8, h * 0.25);
  if (w < 0.5 || h < 0.5) return;
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x * W, o.y * H); ctx.rotate((o.rot || 0) * PI / 180); ctx.scale(Math.max(0.01, sc), Math.max(0.01, sc));
  rr(ctx, -w / 2, -h / 2, w, h, r); ctx.fillStyle = o.fill || '#23262f'; ctx.fill();
  const hh = o.c ? Math.max(6, h * (o.hh || 0.3)) : 0;
  if (o.c) {
    ctx.save(); rr(ctx, -w / 2, -h / 2, w, h, r); ctx.clip(); ctx.fillStyle = o.c; ctx.fillRect(-w / 2, -h / 2, w, hh);
    ctx.strokeStyle = 'rgba(255,255,255,.18)'; ctx.lineWidth = 2.5;
    for (let sx = -w / 2 - hh; sx < w / 2; sx += 8) { ctx.beginPath(); ctx.moveTo(sx, -h / 2 + hh); ctx.lineTo(sx + hh, -h / 2); ctx.stroke(); }
    ctx.restore();
  }
  rr(ctx, -w / 2 + 1, -h / 2 + 1, w - 2, h - 2, r - 1); ctx.strokeStyle = 'rgba(255,255,255,.15)'; ctx.lineWidth = 1; ctx.stroke();
  rr(ctx, -w / 2, -h / 2, w, h, r); ctx.strokeStyle = 'rgba(0,0,0,.6)'; ctx.stroke();
  const fs = Math.min(o.c ? hh * 0.62 : h * 0.34, (o.fs || 0.055) * H);
  if (o.v) label(ctx, o.v, 0, o.c ? -h / 2 + hh / 2 : (o.sub ? -h * 0.14 : 0), fs, o.tc || '#ffffff', '#14161c');
  if (o.sub) label(ctx, o.sub, 0, o.c ? hh / 2 : h * 0.18, fs * 0.8, '#d8deea', '#14161c');
};
R.pill = (ctx, o) => {
  const fs = (o.s || 0.05) * H, sc = o.sc == null ? 1 : o.sc;
  ctx.font = '900 ' + fs + 'px ' + FONT; const tw = Number(ctx.measureText(o.v || '').width) || fs * 4;
  const w = tw + fs * 1.4, h = fs * 1.75;
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  ctx.translate(o.x * W, o.y * H); ctx.rotate((o.rot || 0) * PI / 180); ctx.scale(Math.max(0.01, sc), Math.max(0.01, sc));
  rr(ctx, -w / 2, -h / 2, w, h, h / 2); ctx.fillStyle = o.fill || 'rgba(20,22,28,.88)'; ctx.fill();
  ctx.strokeStyle = o.c || 'rgba(255,255,255,.35)'; ctx.lineWidth = 1.2; ctx.stroke();
  label(ctx, o.v || '', 0, 0.5, fs, o.tc || o.c || '#ffffff', '#14161c');
};
R.box = (ctx, o, t) => {
  const S = (o.s || 0.14) * H, c = o.c || '#ff5fa2', lid = o.lid || 0;
  ctx.translate(o.x * W, o.y * H); ctx.rotate((o.rot || 0) * PI / 180);
  if (o.glow) { ctx.shadowColor = o.glow; ctx.shadowBlur = 14; }
  rr(ctx, -S / 2, -S * 0.8, S, S * 0.8, 2); ctx.fillStyle = c; ctx.fill(); ctx.shadowBlur = 0;
  ctx.fillStyle = '#ffd23f'; ctx.fillRect(-S * 0.08, -S * 0.8, S * 0.16, S * 0.8);
  ctx.save(); ctx.translate(0, -S * 0.8 - lid * S * 1.3); ctx.rotate(lid * 1.1);
  rr(ctx, -S * 0.58, -S * 0.24, S * 1.16, S * 0.24, 2); ctx.fillStyle = shade(c, 0.15); ctx.fill();
  ctx.fillStyle = '#ffd23f'; ctx.fillRect(-S * 0.08, -S * 0.24, S * 0.16, S * 0.24); ctx.restore();
};
R.beam = (ctx, o, t) => {
  const x = o.x * W, w = (o.w || 0.12) * W, yb = (o.y == null ? 0.78 : o.y) * H, c = o.c || '#ffd23f';
  const g = ctx.createLinearGradient(x - w / 2, 0, x + w / 2, 0);
  g.addColorStop(0, hexA(c, 0)); g.addColorStop(0.5, '#ffffff'); g.addColorStop(1, hexA(c, 0));
  ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = clamp((o.al == null ? 0.8 : o.al) * (0.88 + 0.12 * Math.sin(t * 20)));
  ctx.fillStyle = g; ctx.fillRect(x - w / 2, 0, w, yb); ctx.fillStyle = hexA(c, 0.6); ell(ctx, x, yb, w, w * 0.25); ctx.fill();
};
R.rays = (ctx, o, t) => {
  ctx.translate(o.x * W, o.y * H); ctx.rotate(t * 0.4); ctx.globalAlpha = clamp(o.al == null ? 0.25 : o.al); ctx.fillStyle = o.c || '#ffffff';
  const r = (o.r || 0.6) * H;
  for (let i = 0; i < 12; i++) { ctx.rotate(PI / 6); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-r * 0.09, -r); ctx.lineTo(r * 0.09, -r); ctx.closePath(); ctx.fill(); }
};
R.dust = (ctx, o) => {
  const r = (o.r || 0.15) * H, cx = o.x * W, cy = o.y * H; ctx.fillStyle = o.c || '#efe4c8';
  for (let i = 0; i < 9; i++) {
    const a = i / 9 * PI * 2, d = r * EASE.out(o.u); ctx.globalAlpha = 0.75 * (1 - o.u);
    ell(ctx, cx + Math.cos(a) * d * 1.4, cy + Math.sin(a) * d * 0.3, r * 0.22 * (1 + o.u), r * 0.14 * (1 + o.u)); ctx.fill();
  }
};
R.cursor = (ctx, o) => {
  const x = o.x * W, y = o.y * H, n = o.clicks || 0;
  for (let j = 0; j < n; j++) {
    const p0 = (o.at == null ? 0.2 : o.at) + j * 0.2, q = (o.k - p0) / 0.35;
    if (q >= 0 && q < 1) { ctx.globalAlpha = 1 - q; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1.5; ell(ctx, x, y, 3 + q * 14, 3 + q * 14); ctx.stroke(); }
  }
  ctx.globalAlpha = 1;
  if (o.touch) { ctx.fillStyle = 'rgba(255,255,255,.85)'; ell(ctx, x, y, 5, 5); ctx.fill(); ctx.strokeStyle = '#14161c'; ctx.lineWidth = 1; ctx.stroke(); return; }
  ctx.translate(x, y); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 13); ctx.lineTo(3.5, 9.5); ctx.lineTo(6.5, 15); ctx.lineTo(8.5, 14); ctx.lineTo(5.6, 8.6); ctx.lineTo(10, 8.6); ctx.closePath();
  ctx.fillStyle = '#ffffff'; ctx.fill(); ctx.strokeStyle = '#14161c'; ctx.lineWidth = 1; ctx.stroke();
};
R.shake = () => {};
R.bar = (ctx, o) => {
  const w = (o.w || 0.03) * W, h = (o.h || 0.3) * H, x = o.x * W - w / 2, y = o.y * H - h / 2, f = clamp(o.f == null ? 0.5 : o.f);
  ctx.globalAlpha = o.al == null ? 1 : clamp(o.al);
  rr(ctx, x, y, w, h, Math.min(w, h) / 2); ctx.fillStyle = 'rgba(10,12,18,.8)'; ctx.fill(); ctx.strokeStyle = 'rgba(255,255,255,.3)'; ctx.lineWidth = 1; ctx.stroke();
  ctx.fillStyle = o.c || '#9dff3c';
  if (o.glow) { ctx.shadowColor = o.c || '#9dff3c'; ctx.shadowBlur = 8; }
  if (h > w) rr(ctx, x + 1.5, y + 1.5 + (h - 3) * (1 - f), w - 3, (h - 3) * f, (w - 3) / 2); else rr(ctx, x + 1.5, y + 1.5, (w - 3) * f, h - 3, (h - 3) / 2);
  ctx.fill(); ctx.shadowBlur = 0;
  if (o.v) label(ctx, o.v, x + w / 2, h > w ? y - 6 : y - 5, 6.5, '#ffffff', '#14161c');
};
R.note = (ctx, o) => {
  ctx.font = '800 7px ' + FONT; const tw = Number(ctx.measureText(o.v || '').width) || 40, x = 5, y = H - 17 - (o.row || 0) * 13;
  rr(ctx, x, y, tw + 10, 12, 3); ctx.fillStyle = 'rgba(10,12,18,.82)'; ctx.fill(); ctx.strokeStyle = 'rgba(157,255,60,.6)'; ctx.lineWidth = 0.8; ctx.stroke();
  ctx.fillStyle = '#ffffff'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(o.v || '', x + 5, y + 6.5);
};
R.pad = (ctx, o, t) => {
  const rx = (o.s || 0.4) * W / 2, ry = rx * 0.3, x = o.x * W, y = o.y * H;
  ell(ctx, x, y, rx, ry); ctx.fillStyle = '#3b4a66'; ctx.fill();
  ctx.strokeStyle = 'rgba(94,230,255,' + (0.55 + 0.3 * Math.sin(t * 3)) + ')'; ctx.lineWidth = 2; ctx.stroke();
  ctx.fillStyle = 'rgba(94,230,255,.7)';
  for (let i = -1; i <= 1; i++) { ctx.beginPath(); ctx.moveTo(x + i * rx * 0.35, y - ry * 0.5); ctx.lineTo(x + i * rx * 0.35 + 6, y + ry * 0.1); ctx.lineTo(x + i * rx * 0.35 - 6, y + ry * 0.1); ctx.closePath(); ctx.fill(); }
};
R.mast = (ctx, o, t) => {
  const x = o.x * W, y = o.y * H, h = (o.s || 0.6) * H, lit = o.lit || 0;
  ell(ctx, x, y, 22, 6); ctx.fillStyle = '#5ee6ff'; ctx.globalAlpha = 0.6; ctx.fill(); ctx.globalAlpha = 1;
  ctx.fillStyle = '#c9b48a'; ctx.fillRect(x - 2, y - h, 4, h);
  ctx.fillStyle = '#ffd23f'; star4(ctx, x, y - h * 0.62 + Math.sin(t * 2) * 2, 7, t);
  for (let i = 0; i < 5; i++) { ctx.fillStyle = i < lit ? '#ffd23f' : '#34405f'; star4(ctx, x - 16 + i * 8, y - h - 4 - Math.sin(i / 4 * PI) * 5, 3.6, 0); }
};
R.bands = (ctx, o, t) => {
  const h = (o.h || 0.6) * H, w = h * 0.16, x = o.x * W - w / 2, y = o.y * H - h / 2;
  const cols = ['#ff4b4b', '#ff9b3b', '#ffe04a', '#b8ff4a', '#3cff7a'], cuts = [0, 0.34, 0.68, 0.78, 0.88, 1];
  ctx.save(); rr(ctx, x, y, w, h, w / 2); ctx.clip();
  for (let i = 0; i < 5; i++) { ctx.fillStyle = cols[i]; ctx.fillRect(x, y + h * (1 - cuts[i + 1]), w, h * (cuts[i + 1] - cuts[i])); }
  ctx.restore(); rr(ctx, x, y, w, h, w / 2); ctx.strokeStyle = '#14161c'; ctx.lineWidth = 1.5; ctx.stroke();
  const m = o.ping ? 1 - Math.abs(((t / 0.5) % 2) - 1) : clamp(o.m == null ? 0.5 : o.m);
  rr(ctx, x - 3, y + h * (1 - m) - 2.5, w + 6, 5, 2.5); ctx.fillStyle = '#ffffff'; ctx.fill(); ctx.stroke();
};
R.lids = (ctx, o) => {
  const open = clamp(o.open == null ? 0 : o.open), gap = open * H * 0.62;
  ctx.fillStyle = '#000';
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(W, 0); ctx.lineTo(W, H / 2 - gap); ctx.quadraticCurveTo(W / 2, H / 2 - gap - open * H * 0.3, 0, H / 2 - gap); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(0, H); ctx.lineTo(W, H); ctx.lineTo(W, H / 2 + gap); ctx.quadraticCurveTo(W / 2, H / 2 + gap + open * H * 0.3, 0, H / 2 + gap); ctx.closePath(); ctx.fill();
};
R.sheen = (ctx, o) => {
  const w = (o.w || 0.6) * W, h = (o.h || 0.6) * H, x = (o.x == null ? 0.5 : o.x) * W - w / 2, y = (o.y == null ? 0.5 : o.y) * H - h / 2;
  ctx.save(); rr(ctx, x, y, w, h, 8); ctx.clip();
  const bx = lerp(x - w * 0.5, x + w * 1.2, o.u), g = ctx.createLinearGradient(bx - 30, 0, bx + 30, 0);
  g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.translate(bx, y + h / 2); ctx.rotate(0.35); ctx.translate(-bx, -(y + h / 2)); ctx.fillRect(bx - 30, y - h, 60, h * 3); ctx.restore();
};

function inWin(el, k) { return !el.on || (k >= el.on[0] && k <= el.on[1]); }
function drawBeat(ctx, i, k, t) {
  const b = SB.beats[i];
  ctx.save(); ctx.beginPath(); ctx.rect(0, 0, W, H); ctx.clip();
  for (const el of b.draw) if (el.t === 'shake' && inWin(el, k)) {
    const o = props(el, k), a = (o.amp || 3) * (1 - o.u); ctx.translate(Math.sin(t * 71) * a, Math.cos(t * 53) * a);
  }
  if (!b.draw.length || b.draw[0].t !== 'bg') R.bg(ctx, { v: b.bg || SB.bg || 'sky' }, t);
  for (const el of b.draw) {
    if (!inWin(el, k) || !R[el.t]) continue;
    ctx.save(); R[el.t](ctx, props(el, k), t); ctx.restore();
  }
  ctx.restore();
}

const durs = () => SB.beats.map((b, i) => Math.max(0.01, Number(P['b' + (i + 1)]) || b.d));
const sum = (a) => a.reduce((x, y) => x + y, 0);
function locate(T) {
  const d = durs(); let s = 0;
  for (let i = 0; i < d.length; i++) { if (T < s + d[i] || i === d.length - 1) return { i, k: clamp((T - s) / d[i]), start: s }; s += d[i]; }
  return { i: 0, k: 0, start: 0 };
}
function fit(cv, ctx) {
  const dpr = Math.min(2, window.devicePixelRatio || 1), cw = cv.clientWidth || W, ch = cv.clientHeight || H;
  if (cv.width !== Math.round(cw * dpr) || cv.height !== Math.round(ch * dpr)) { cv.width = Math.round(cw * dpr); cv.height = Math.round(ch * dpr); }
  const s = Math.min(cv.width / W, cv.height / H);
  ctx.setTransform(s, 0, 0, s, (cv.width - W * s) / 2, (cv.height - H * s) / 2);
}

const $ = (id) => document.getElementById(id);
const stage = $('stage'), sctx = stage.getContext('2d'), scrub = $('scrub'), clock = $('clock'), playBtn = $('play');
const thumbs = [], trs = [];
SB.beats.forEach((b, i) => {
  const tr = document.createElement('tr');
  [String(i + 1), '', b.n, b.shot, b.act, b.ui, b.vfx, b.sfx].forEach((v, j) => {
    const td = document.createElement('td'); td.textContent = v; if (j === 0) td.className = 'n'; if (j === 1) td.className = 'tm'; tr.appendChild(td);
  });
  tr.addEventListener('click', () => jump(i)); $('rows').appendChild(tr); trs.push(tr);
  const th = document.createElement('div'); th.className = 'th';
  const cv = document.createElement('canvas'), cap = document.createElement('div');
  th.appendChild(cv); th.appendChild(cap); th.addEventListener('click', () => jump(i)); $('strip').appendChild(th);
  thumbs.push({ th, cv, cap, tr });
});

let T = 0, playing = true, hold = 0, dragging = false, shown = -1, last = performance.now();
function refresh() {
  const d = durs(); let s = 0;
  thumbs.forEach((x, i) => {
    x.cap.textContent = (i + 1) + '. ' + SB.beats[i].n + ' \u00b7 ' + d[i].toFixed(2) + ' s';
    x.tr.children[1].textContent = s.toFixed(2) + ' s +' + d[i].toFixed(2);
    const c = x.cv.getContext('2d'); fit(x.cv, c); drawBeat(c, i, 0.6, 1.3 + i * 0.37); s += d[i];
  });
  $('tot').textContent = sum(d).toFixed(2) + ' s' + (Math.abs(sum(d) - sum(SB.beats.map((b) => b.d))) > 0.005 ? ' (spec ' + sum(SB.beats.map((b) => b.d)).toFixed(2) + ' s)' : '');
  shown = -1;
}
function showBeat(i) {
  if (i === shown) return; shown = i;
  thumbs.forEach((x, j) => { x.th.classList.toggle('on', j === i); x.tr.classList.toggle('on', j === i); });
  const b = SB.beats[i], d = durs(), box = $('beat'); box.textContent = '';
  const h = document.createElement('h2'); h.textContent = (i + 1) + ' / ' + SB.beats.length + '  ' + b.n; box.appendChild(h);
  const dl = document.createElement('dl');
  [['TIME', sum(d.slice(0, i)).toFixed(2) + ' s'], ['LENGTH', d[i].toFixed(2) + ' s'], ['CAMERA', b.shot], ['CHARACTER', b.act], ['UI', b.ui], ['VFX', b.vfx], ['SFX', b.sfx]].forEach(([k, v]) => {
    const dt = document.createElement('dt'), dd = document.createElement('dd'); dt.textContent = k; dd.textContent = v; dl.appendChild(dt); dl.appendChild(dd);
  });
  box.appendChild(dl);
  if (thumbs[i].th.scrollIntoView && playing) thumbs[i].th.scrollIntoView({ block: 'nearest', inline: 'nearest' });
}
function jump(i) { T = sum(durs().slice(0, i)) + 0.0001; hold = 0; render(performance.now()); }
function render(now) {
  const total = sum(durs()); T = clamp(T, 0, total);
  const at = locate(T); fit(stage, sctx); drawBeat(sctx, at.i, at.k, now / 1000);
  const name = (at.i + 1) + '/' + SB.beats.length + '  ' + SB.beats[at.i].n.toUpperCase();
  sctx.font = '800 7.5px ' + FONT; const tw = Number(sctx.measureText(name).width) || 60;
  rr(sctx, 5, 5, tw + 10, 13, 4); sctx.fillStyle = 'rgba(10,12,18,.78)'; sctx.fill();
  sctx.fillStyle = '#9dff3c'; sctx.textAlign = 'left'; sctx.textBaseline = 'middle'; sctx.fillText(name, 10, 12);
  clock.textContent = T.toFixed(2) + ' / ' + total.toFixed(2) + ' s';
  if (!dragging) scrub.value = String(Math.round(T / Math.max(0.001, total) * 1000));
  showBeat(at.i);
}
function frame(now) {
  const dt = Math.min(0.064, (now - last) / 1000); last = now;
  if (playing && !dragging) {
    if (hold > 0) { hold -= dt; if (hold <= 0) T = 0; }
    else { T += dt * clamp(Number(P.speed) || 1, 0.05, 4); if (T >= sum(durs())) { T = sum(durs()); hold = 1.0; } }
  }
  render(now);
  requestAnimationFrame(frame);
}
playBtn.addEventListener('click', () => { playing = !playing; playBtn.textContent = playing ? 'Pause' : 'Play'; });
scrub.addEventListener('pointerdown', () => { dragging = true; });
window.addEventListener('pointerup', () => { dragging = false; });
scrub.addEventListener('input', () => { T = Number(scrub.value) / 1000 * sum(durs()); hold = 0; });
window.addEventListener('params', refresh);
window.addEventListener('resize', refresh);
window.__sb = { drawBeat, beats: SB.beats, durs };
refresh();
requestAnimationFrame(frame);
"""

SMOKE = r"""
const fs = require('fs');
const files = __FILES__;
const stub = () => { let p; const f = function () { return p; };
  p = new Proxy(f, { get: (t, k) => k === Symbol.toPrimitive ? () => 0 : (k === 'then' || k === Symbol.iterator ? undefined : p), set: () => true, apply: () => p, construct: () => p });
  return p; };
let bad = 0;
for (const file of files) {
  const src = fs.readFileSync(file, 'utf8'), m = src.match(/<script>([\s\S]*)<\/script>/);
  const errs = [], queue = [];
  const g = { document: stub(), performance: { now: () => clock }, console, Math, JSON, Number, String, Object, Array, Symbol, Proxy, parseInt };
  let clock = 0;
  g.window = g; g.addEventListener = () => {}; g.requestAnimationFrame = (cb) => { queue.push(cb); return queue.length; };
  try {
    new Function(...Object.keys(g), m[1])(...Object.values(g));
    const total = g.__sb.durs().reduce((a, b) => a + b, 0);
    for (clock = 0; clock < (total + 1.5) * 1000; clock += 33) { const q = queue.splice(0); q.forEach((cb) => cb(clock)); }
    const ctx = stub();
    g.__sb.beats.forEach((b, i) => [0, 0.25, 0.5, 0.75, 1].forEach((k) => g.__sb.drawBeat(ctx, i, k, 2.5)));
  } catch (e) { errs.push(String(e && e.stack || e).split('\n').slice(0, 3).join(' | ')); }
  if (errs.length) { bad++; console.log('FAIL ' + file + ': ' + errs.join('; ')); }
}
console.log('smoke: ' + (files.length - bad) + '/' + files.length + ' cards ran every beat without a script error');
process.exit(bad ? 1 : 0);
"""

if __name__ == "__main__":
    main()
