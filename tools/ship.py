"""Coordinator only, Studio open on the cloud place in Edit mode: every repeated install and check step in one quiet run.
Edit and rerun this instead of calling Studio MCP tools one by one. Replaces the per-day dayN_install.py scripts.

  python tools/ship.py [filter ...] [flags]
    filter      only sync src paths containing this text (default: the whole tree)
  before sync:  --ui (changed icons)  --vfx (changed textures)
  always:       sync, gate0, compile, smoke (15 s of Play, 0 script errors)      skip Play with --no-smoke
  after sync:   --pets (24 pets, slow, needs ROBLOX_API_KEY)
  after smoke:  --sweep (open every menu on PC and phone, in a Play of its own)
  after checks: --hud  --reveal  --petcost  --flight  --soak  --leak
  last:         --save (save_place to the cloud place, only if nothing failed)

Prints one line per step, plus the last lines of a step that failed. Full output: qa/ship.log (not committed)."""
import argparse, datetime, pathlib, re, subprocess, sys, time

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import studio  # noqa: E402

ROOT = TOOLS.parent
LOG = ROOT / "qa" / "ship.log"
LP = "local p = game:GetService('Players').LocalPlayer "
TAG = f"ship_{datetime.date.today():%m%d}"
ERR = re.compile(r"error|Stack Begin|attempt to|infinite yield", re.I)
SEASONED = ('{"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": true, '
            '"IntroDone": true, "FtueStep": 6, "BestZone": 6}')  # past the first flight: a new save's films would play over the windows
SEEDS = "{ 'TestOldSave', 'TestWing', 'TestPet', 'TestRoll' }"  # QA attributes on ServerStorage
failed: list[str] = []

# name: (argv, text the output must have or None, text it must not have or None, stop the run on failure)
STEPS = {
    "ui": (["ui_upload.py"], None, "FAILED", True),
    "vfx": (["vfx_upload.py"], None, "FAILED", True),
    "sync": (["studio.py", "sync"], None, "rror", True),
    "world": (["build_world.py", "Hub", "Plots"], "OK in", "FAILED", True),  # Day 15: rebake the hub and plots in Edit
    "pets": (["stud_pets_swap.py", "--sculpt"], None, "UPLOAD FAILED", True),
    "seats": (["pet_seats_apply.py"], None, None, False),
    "tables": (["gates/section_tables.py"], "SECTION TABLES OK", None, False),  # Day 17: a row per section everywhere
    "ids": (["asset_ids.py"], ", 0 problems", None, False),  # 2026-12-21: every asset ID is logged, every sky is whole
    "gate0": (["studio.py", "luau", "tools/gates/gate0.luau"], "GATE0 PASS", None, False),
    "compile": (["studio.py", "luau", "tools/gates/compile_check.luau"], ", 0 errors", None, False),
    "hud": (["hud_shots.py", TAG, "pc_16x9", "phone_20x9"], None, None, False),
    "reveal": (["reveal_time.py", TAG], "errors 0", None, False),
    "petcost": (["pets_perf.py", "80"], "after", None, False),
    "flight": (["flight_full.py"], None, None, False),
    "leak": (["leak_probe.py"], None, None, False),
    "sweep": (["screens_sweep.py"], None, None, False),
    "soak": (["soak_runs.py", "1"], None, None, False),
}


def verdict(code, out, need, ban):
    return code == 0 and (need is None or need in out) and (ban is None or ban not in out)


def report(name, good, secs, out, note=""):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"\n== {name} {'ok' if good else 'FAILED'} {secs:.0f}s\n{out}\n")
    print(f"{'ok    ' if good else 'FAILED'} {name:8} {secs:4.0f}s {note}", flush=True)
    if not good:
        failed.append(name)
        print("\n".join("    " + x[:220] for x in out.splitlines()[-12:]), flush=True)


def step(name, extra=()):
    argv, need, ban, fatal = STEPS[name]
    t = time.time()
    try:
        r = subprocess.run([sys.executable, str(TOOLS / argv[0]), *argv[1:], *extra], cwd=ROOT, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=5400)
        out, code = ((r.stdout or "") + (r.stderr or "")).strip(), r.returncode
    except subprocess.TimeoutExpired:
        out, code = "timed out", 1
    good = verdict(code, out.replace("ErrorHandler", ""), need, ban)
    report(name, good, time.time() - t, out)
    if fatal and not good:
        sys.exit(1)


def smoke(sweep=False):
    t, loaded, out = time.time(), False, ""
    if sweep:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(SEASONED)}) return 1", "Edit")
    studio.call("start_stop_play", {"is_start": True})
    try:
        for _ in range(30):
            loaded = studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true")
            if loaded:
                break
            time.sleep(2)
        time.sleep(15)
        if sweep and loaded:
            step("sweep")  # screens_sweep needs Play already running
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if ERR.search(x) and "TeamCreate" not in x]
        out = "\n".join(errs) if loaded else "player data never loaded\n" + con[-2000:]
    finally:
        studio.call("start_stop_play", {"is_start": False})
        if sweep:
            studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")
    report("windows" if sweep else "smoke", loaded and not out, time.time() - t, out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("filters", nargs="*")
    for f in ("ui", "vfx", "world", "pets", "hud", "reveal", "petcost", "flight", "leak", "sweep", "soak", "save", "no-smoke", "selftest"):
        ap.add_argument(f"--{f}", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        assert verdict(0, "GATE0 PASS", "GATE0 PASS", None) and not verdict(0, "GATE0 FAIL", "GATE0 PASS", None)
        assert not verdict(1, "ok", None, None) and not verdict(0, "x FAILED", None, "FAILED")
        assert all((TOOLS / s[0][0]).exists() for s in STEPS.values())
        return print("selftest ok")
    LOG.parent.mkdir(exist_ok=True)
    LOG.write_text(f"ship {datetime.datetime.now():%Y-%m-%d %H:%M} {sys.argv[1:]}\n", encoding="utf-8")
    if "studio ok" not in studio.run('return "studio ok"'):
        sys.exit("Studio does not answer in Edit mode: open the cloud place (85351115603442) and stop Play")
    for name in ("ui", "vfx"):
        if getattr(a, name):
            step(name)
    step("sync", a.filters)
    if a.world:
        step("world")
    if a.pets:
        step("pets")
        step("seats")
    step("tables")
    step("ids")
    step("gate0")
    step("compile")
    if not a.no_smoke:
        smoke()
    if a.sweep:
        smoke(True)
    for name in ("hud", "reveal", "petcost", "flight", "leak", "soak"):
        if getattr(a, name):
            step(name)
    if a.save and not failed:
        t = time.time()
        # a QA seed left in Edit would be saved into the live place
        seeds = studio.run("local S, o = game:GetService('ServerStorage'), '' for _, k in " + SEEDS + " do "
                           "local v = S:GetAttribute(k) if v ~= nil and v ~= '' then o ..= k .. ' ' end end return 'SEEDS[' .. o .. ']'")
        if "SEEDS[]" not in seeds:
            report("save", False, time.time() - t, seeds, "refused: clear the QA attributes on ServerStorage first")
            sys.exit("not saved")
        out = studio.call("save_place", {})
        report("save", "rror" not in out, time.time() - t, out, out[:120])
    print("all ok" if not failed else f"FAILED: {', '.join(failed)} (qa/ship.log)" + (", not saved" if a.save else ""))
    sys.exit(bool(failed))


if __name__ == "__main__":
    main()
