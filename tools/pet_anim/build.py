"""Builds the pet animation storyboards into qa/canvas/15-pet-animations/ (one self-contained HTML card per board).

    python tools/pet_anim/build.py             # write every board and v1-index.md, then smoke-run each card in node
    python tools/pet_anim/build.py --no-smoke  # skip the node run

The board specs (beats, per-joint notes, effects and sounds) live in boards.py; the motion lives in lib.js (renderer,
rig, springs), verbs.js (shared moves and effects) and scenes/*.js (one director per board type).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "qa" / "canvas" / "15-pet-animations"
sys.path.insert(0, str(HERE))
import boards as B  # noqa: E402

BASE_CONTROLS = {
    "speed": {"type": "range", "label": "Playback speed", "min": 0.25, "max": 2, "step": 0.05, "value": 1, "unit": "x"},
    "amp": {"type": "range", "label": "Motion amount", "min": 0.3, "max": 1.6, "step": 0.05, "value": 1, "unit": "x"},
    "loose": {"type": "range", "label": "Spring looseness (ears, tail, accessory)", "min": 0.5, "max": 2.5, "step": 0.05, "value": 1, "unit": "x"},
    "vfx": {"type": "range", "label": "Effect strength", "min": 0, "max": 2, "step": 0.05, "value": 1, "unit": "x"},
    "layers": {"type": "toggle", "label": "Show where each effect renders (UI / 3D / WORLD tags)", "value": True},
    "labels": {"type": "toggle", "label": "Show joint callouts", "value": True},
}


def controls(b):
    c = {}
    for i, beat in enumerate(b["beats"]):
        d = beat["d"]
        c["b%d" % (i + 1)] = {"type": "range", "label": "Beat %d: %s" % (i + 1, beat["n"]), "min": round(max(0.1, d * 0.3), 2),
                              "max": round(max(d * 3, d + 1), 2), "step": 0.05, "value": d, "unit": "s"}
    c.update(BASE_CONTROLS)
    c.update(b.get("controls", {}))
    return c


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def card(b):
    ctl = controls(b)
    page = (HERE / "page.html").read_text(encoding="utf-8")
    js = "\n".join((HERE / f).read_text(encoding="utf-8") for f in ("lib.js", "verbs.js"))
    js += "\nconst CFG = " + json.dumps(b.get("cfg", {})) + ";\n" + (HERE / "scenes" / b["scene"]).read_text(encoding="utf-8")
    meta = {"beats": b["beats"], "name": b["name"]}
    tier = b.get("tier")
    pill = ""
    if tier:
        pill = '<span class="tier" style="background:%s">%s</span>' % (B.TIER_CSS[tier], esc(B.TIER_NAME[tier]))
    rep = {
        "{{NAME}}": esc(b["name"]), "{{TIERPILL}}": pill, "{{WHERE}}": esc(b["where"]), "{{SUBJECT}}": esc(b.get("subject", "")),
        "{{CODE}}": esc(b["code"]), "{{FIX}}": esc(b["fix"]), "{{RIG}}": esc(b["rig"]), "{{NOW}}": esc(b["now"]), "{{PLAN}}": esc(b["plan"]),
        "{{EXTRA}}": b.get("extra", ""),
        "{{DEF}}": json.dumps({k: v["value"] for k, v in ctl.items()}), "{{META}}": json.dumps(meta), "{{JS}}": js,
    }
    for k, v in rep.items():
        page = page.replace(k, v)
    assert "</script>" not in js, "a script closer inside the JS would end the card's script early"
    return "<!--CONTROLS\n" + json.dumps(ctl, indent=1) + "\n-->\n" + page


def check(boards):
    names = set()
    for b in boards:
        assert b["file"] not in names, b["file"]
        names.add(b["file"])
        assert (HERE / "scenes" / b["scene"]).exists(), b["scene"]
        keys = [x["k"] for x in b["beats"]]
        assert len(keys) == len(set(keys)), (b["file"], keys)
        for x in b["beats"]:
            for f in ("k", "n", "d", "frame", "joints", "vfx", "sfx"):
                assert f in x, (b["file"], x.get("k"), f)
        for f in ("name", "where", "code", "fix", "rig", "now", "plan", "index"):
            assert b.get(f), (b["file"], f)


def index_md(boards):
    lines = ["# Pet animations: v1 storyboards", "",
             "Built by `python tools/pet_anim/build.py` (specs in `tools/pet_anim/boards.py`). Each board is a live card: play it, scrub it, "
             "drag the sliders (beat lengths, motion amount, spring looseness, effect strength), and mark Needs edit on anything.", "",
             "| Board | Where | Loop | What it shows |", "|---|---|---|---|"]
    for b in boards:
        total = sum(x["d"] for x in b["beats"])
        lines.append("| [%s](%s) | %s | %.1f s, %d beats | %s |" % (b["name"], b["file"], b["where"], total, len(b["beats"]), b["index"]))
    lines += ["", B.INDEX_FOOTER, ""]
    return "\n".join(lines)


SMOKE = r"""
const fs = require('fs');
const files = __FILES__;
const stub = () => { let p; const f = function () { return p; };
  p = new Proxy(f, { get: (t, k) => k === Symbol.toPrimitive ? () => 0 : (k === 'then' || k === Symbol.iterator ? undefined : p), set: () => true, apply: () => p, construct: () => p });
  return p; };
let bad = 0;
for (const file of files) {
  const src = fs.readFileSync(file, 'utf8'), m = src.match(/<script>([\s\S]*)<\/script>/);
  const errs = [], queue = [], timers = [];
  let clock = 0;
  const g = { document: stub(), performance: { now: () => clock }, console, Math, JSON, Number, String, Object, Array, Symbol, Proxy, parseInt, isFinite };
  g.window = g; g.addEventListener = () => {}; g.devicePixelRatio = 1;
  g.requestAnimationFrame = (cb) => { queue.push(cb); return queue.length; };
  g.setTimeout = (cb) => { timers.push(cb); return timers.length; }; g.clearTimeout = () => {};
  try {
    new Function(...Object.keys(g), m[1])(...Object.values(g));
    timers.splice(0).forEach((cb) => cb());
    const total = g.__pa.total();
    for (clock = 0; clock < (total + 1.2) * 1000; clock += 50) { const q = queue.splice(0); q.forEach((cb) => cb(clock)); }
    const S = g.__pa.renderAll(stub());
    if (!S || !isFinite(S.t)) throw new Error('timeline did not reach the end');
    for (const a of S.actors) for (const k in (a.sp || {})) if (!isFinite(a.sp[k].x)) throw new Error('spring ' + k + ' of ' + a.name + ' is not finite');
  } catch (e) { errs.push(String(e && e.stack || e).split('\n').slice(0, 3).join(' | ')); }
  if (errs.length) { bad++; console.log('FAIL ' + file + ': ' + errs.join('; ')); }
}
console.log('smoke: ' + (files.length - bad) + '/' + files.length + ' cards ran every beat without a script error');
process.exit(bad ? 1 : 0);
"""


def smoke(paths):
    node = shutil.which("node")
    if not node:
        print("smoke: node not found, skipped (UNVERIFIED)")
        return True
    r = subprocess.run([node, "-e", SMOKE.replace("__FILES__", json.dumps([str(p) for p in paths]))], capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    return r.returncode == 0


def main():
    args = sys.argv[1:]
    boards = B.BOARDS
    check(boards)
    OUT.mkdir(parents=True, exist_ok=True)
    paths = []
    for b in boards:
        p = OUT / b["file"]
        p.write_text(card(b), encoding="utf-8", newline="\n")
        paths.append(p)
    (OUT / "v1-index.md").write_text(index_md(boards), encoding="utf-8", newline="\n")
    print("wrote %d boards and v1-index.md into %s" % (len(boards), OUT))
    if "--no-smoke" not in args and not smoke(paths):
        sys.exit(1)


if __name__ == "__main__":
    main()
