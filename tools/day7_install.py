"""Coordinator only, on the dev PC with Studio open on Constellation.rbxl (Edit mode): put the Day 7 work into the place
and check it, in one run. apply_day7.ps1 runs this after the Day 7 commits are on main.

  python tools/day7_install.py            all steps below; stops at the first failed upload or sync
  python tools/day7_install.py --no-play  skip the Play-based captures (HUD shots and reveal lengths)

Steps:
  1. Studio answers in Edit mode.
  2. tools/ui_upload.py     the redrawn icons (changed files only: size + mtime stamp)
  3. tools/vfx_upload.py    the Day 7 reveal textures (flipbooks, beams)
  4. tools/studio.py sync   the code
  5. tools/stud_pets_swap.py --sculpt   the 24 rebuilt pets (Open Cloud upload: needs ROBLOX_API_KEY), with their SeatY
  6. gate0 and compile_check
  7. Play: tools/hud_shots.py qa/ui_bare_day7_studio (pc_16x9, phone_20x9) and tools/reveal_time.py day7
  8. commit the regenerated asset ids and upload logs (kg-sato)
It does not save the place to Roblox (save_place) and does not push: apply_day7.ps1 pushes; the place save is the
owner's call. Everything printed goes to qa/day7_install.log as well."""
import datetime, json, os, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
LOG = ROOT / "qa" / "day7_install.log"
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
    say("Next: look at qa/ui_bare_day7_studio/*.png and play one reveal by hand (see docs/DAY7_BUILD_LOG.md, Checks).")
    sys.exit(code)


def main():
    LOG.parent.mkdir(parents=True, exist_ok=True)
    say(f"=== Day 7 install {datetime.datetime.now():%Y-%m-%d %H:%M}")
    play = "--no-play" not in sys.argv
    key = bool(os.environ.get("ROBLOX_API_KEY"))

    step("Studio reachable", [str(TOOLS / "studio.py"), "eval", 'return "studio ok"'], ok_if=lambda o: "studio ok" in o)
    step("UI icons upload", [str(TOOLS / "ui_upload.py")], ok_if=lambda o: "FAILED" not in o)
    step("VFX textures upload", [str(TOOLS / "vfx_upload.py")], ok_if=lambda o: "FAILED" not in o)
    # a sync prints one "<FullName> <chars>" line per script; a failed batch prints the Studio error instead
    step("Code sync", [str(TOOLS / "studio.py"), "sync"],
         ok_if=lambda o: "StarterPlayerScripts" in o and "error" not in o.lower().replace("errorhandler", ""))
    if key:
        step("Pets upload and install (24)", [str(TOOLS / "stud_pets_swap.py"), "--sculpt"],
             ok_if=lambda o: "UPLOAD FAILED" not in o, timeout=5400, fatal=False)
    else:
        say("\n== Pets upload: SKIPPED, ROBLOX_API_KEY is not set in this shell. Set it, then run "
            "python tools/stud_pets_swap.py --sculpt")
        results.append(("Pets upload and install (24)", "SKIPPED"))
    # the pets' SeatY again from the JSON (stud_pets_swap sets it too; this catches a pet whose stage step failed)
    step("Pet seats", [str(TOOLS / "pet_seats_apply.py")], fatal=False)
    step("gate0", [str(TOOLS / "studio.py"), "luau", "tools/gates/gate0.luau"], ok_if=lambda o: "GATE0 PASS" in o,
         fatal=False)
    step("Compile", [str(TOOLS / "studio.py"), "luau", "tools/gates/compile_check.luau"],
         ok_if=lambda o: ", 0 errors" in o, fatal=False)
    if play:
        step("HUD captures (bare icons)", [str(TOOLS / "hud_shots.py"), "ui_bare_day7_studio", "pc_16x9", "phone_20x9"],
             fatal=False, timeout=1800)
        step("Reveal lengths", [str(TOOLS / "reveal_time.py"), "day7"], fatal=False, timeout=2400)

    # record the new asset ids (and the captures) in the repository
    paths = ["assets/ui/uploads.json", "assets/uploads.json", "src/shared/UI/UIAssetIds.luau", "qa/ui_bare_day7_studio",
             "qa/reveal_time/day7.json", "qa/day7_install.log"]
    paths = [p for p in paths if (ROOT / p).exists()]
    subprocess.run(["git", "add", "--", *paths], cwd=ROOT)
    staged = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode != 0
    if staged:
        r = subprocess.run(["git", "-c", "user.name=kg-sato", "-c", "user.email=kg.sato.main@gmail.com", "commit", "-q",
                            "-m", "Record the asset ids of the Day 7 icons, reveal textures and pets, with the Studio "
                                  "captures and checks of the install run."], cwd=ROOT)
        results.append(("Commit asset ids", "ok" if r.returncode == 0 else "FAILED"))
    finish(0 if all(res == "ok" for _, res in results) else 2)


if __name__ == "__main__":
    main()
