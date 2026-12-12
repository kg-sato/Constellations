"""Coordinator only, on the dev PC with Studio open on Constellation.rbxl (Edit mode): put the Day 8 work into the place
and check it, in one run. apply_day8.ps1 runs this after the Day 8 commits are on main.

  python tools/day8_install.py            all steps below; stops at the first failed upload or sync
  python tools/day8_install.py --no-play  skip the Play-based checks (HUD shots, reveal lengths, pet cost)

Steps:
  1. Studio answers in Edit mode.
  2. tools/ui_upload.py     the 9 redrawn icons (changed files only: size + mtime stamp)
  3. tools/vfx_upload.py    the 18 Day 8 effect textures (and any Day 7 one not yet uploaded)
  4. tools/studio.py sync   the code (FXKit, PetStyles and the reveal layers are new modules)
  5. gate0 and compile_check
  6. Play: tools/hud_shots.py qa/ui_day8_studio (pc_16x9, phone_20x9), tools/reveal_time.py day8 (the reveal lengths
     must match day7: the server auto-return is timed to them) and tools/pets_perf.py (80 pets, now with their styles)
  7. commit the regenerated asset ids and the captures (kg-sato)
No pet meshes change on Day 8, so there is no pet upload. It does not save the place to Roblox and does not push:
apply_day8.ps1 pushes; the place save is the owner's call. Everything printed goes to qa/day8_install.log as well."""
import datetime, json, os, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
LOG = ROOT / "qa" / "day8_install.log"
PY = sys.executable
results: list[tuple[str, str]] = []


def say(msg: str):
    print(msg, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")


def step(name: str, args: list[str], ok_if=None, fatal=True, timeout=3600) -> str:
    say(f"\n== {name}: {' '.join(args)}")
    try:
        r = subprocess.run([PY, *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout)
        out = ((r.stdout or "") + (r.stderr or "")).strip()
        code = r.returncode
    except subprocess.TimeoutExpired:
        out, code = f"timed out after {timeout} s", 1
    say(out[-4000:])
    good = code == 0 and (ok_if is None or ok_if(out))
    results.append((name, "ok" if good else "FAILED"))
    if not good and fatal:
        finish(1)
    return out


def finish(code: int):
    say("\n== summary")
    for name, res in results:
        say(f"  {res:7} {name}")
    say("Next: look at qa/ui_day8_studio/*.png, compare qa/reveal_time/day8.json with day7.json, and play an Epic,")
    say("Legendary, Mythic and Secret reveal by hand (docs/DAY8_BUILD_LOG.md, Studio checks).")
    sys.exit(code)


def main():
    LOG.parent.mkdir(parents=True, exist_ok=True)
    say(f"=== Day 8 install {datetime.datetime.now():%Y-%m-%d %H:%M}")
    play = "--no-play" not in sys.argv

    step("Studio reachable", [str(TOOLS / "studio.py"), "eval", 'return "studio ok"'], ok_if=lambda o: "studio ok" in o)
    step("UI icons upload", [str(TOOLS / "ui_upload.py")], ok_if=lambda o: "FAILED" not in o)
    step("VFX textures upload", [str(TOOLS / "vfx_upload.py")], ok_if=lambda o: "FAILED" not in o)
    # a sync prints one "<FullName> <chars>" line per script; a failed batch prints the Studio error instead
    step("Code sync", [str(TOOLS / "studio.py"), "sync"],
         ok_if=lambda o: "StarterPlayerScripts" in o and "error" not in o.lower().replace("errorhandler", ""))
    step("gate0", [str(TOOLS / "studio.py"), "luau", "tools/gates/gate0.luau"], ok_if=lambda o: "GATE0 PASS" in o,
         fatal=False)
    step("Compile", [str(TOOLS / "studio.py"), "luau", "tools/gates/compile_check.luau"],
         ok_if=lambda o: ", 0 errors" in o, fatal=False)
    if play:
        step("HUD captures (new icons)", [str(TOOLS / "hud_shots.py"), "ui_day8_studio", "pc_16x9", "phone_20x9"],
             fatal=False, timeout=1800)
        step("Reveal lengths", [str(TOOLS / "reveal_time.py"), "day8"], fatal=False, timeout=2400)
        step("Pet cost (80 pets)", [str(TOOLS / "pets_perf.py"), "80"], fatal=False, timeout=900)

    # record the new asset ids (and the captures) in the repository
    paths = ["assets/ui/uploads.json", "assets/uploads.json", "src/shared/UI/UIAssetIds.luau", "qa/ui_day8_studio",
             "qa/reveal_time/day8.json", "qa/pets_v5/perf.json", "qa/day8_install.log"]
    paths = [p for p in paths if (ROOT / p).exists()]
    subprocess.run(["git", "add", "--", *paths], cwd=ROOT)
    staged = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode != 0
    if staged:
        r = subprocess.run(["git", "-c", "user.name=kg-sato", "-c", "user.email=kg.sato.main@gmail.com", "commit", "-q",
                            "-m", "Record the asset ids of the Day 8 icons and effect textures, with the Studio "
                                  "captures and checks of the install run."], cwd=ROOT)
        results.append(("Commit asset ids", "ok" if r.returncode == 0 else "FAILED"))
    finish(0 if all(res == "ok" for _, res in results) else 2)


if __name__ == "__main__":
    main()
