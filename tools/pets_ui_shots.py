"""Coordinator only (starts and stops Play; Studio must be in Edit): the Pets screen and the reveal's two unlock popups on
each device. Grants 10 test pets, places the best in the pen, opens Pets (QAOpenScreen), picks pets (QAPetSelect), then
shows the section card (QAMilestone) and the pet name plates (QAPet). Runs UIValidate and tools/gates/ui_probe.luau with
the Pets screen open and lists the session's script errors. Holds qa/.play_lock while it plays.
    python tools/pets_ui_shots.py [device labels ...]   (default pc_16x9 phone_20x9; writes qa/d22_pets)"""
import json, os, pathlib, re, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
WANT = sys.argv[1:] or ["pc_16x9", "phone_20x9"]
OUT = ROOT / "qa" / "d22_pets"
LOCK = ROOT / "qa" / ".play_lock"
PETS = ["SkyChick:Normal", "SkyChick:Normal:Golden", "PrismFox:Massive", "StormDragon:Normal:Rainbow", "ThunderOwl:Colossal",
        "SkyChick:Massive:Diamond", "RainbowPegasus:Normal:Cosmic", "SparkWolf:Normal", "LightningGriffin:Colossal:Golden", "BalloonPiglet:Massive:Ruby"]
LP = "local p = game:GetService('Players').LocalPlayer "
GRANT = """local SS = game:GetService('ServerStorage')
for _, id in game:GetService('HttpService'):JSONDecode('%s') do
  SS:SetAttribute('TestPet', '') task.wait(0.05)
  SS:SetAttribute('TestPet', id) task.wait(0.15)
end
SS:SetAttribute('TestPet', '')
return 'GRANTED'"""
VALIDATE = LP + """local V = require(game:GetService('ReplicatedStorage').Shared.UI.UIValidate)
local out = {}
for _, n in { 'Screens', 'RevealUI' } do
  local g = p.PlayerGui:FindFirstChild(n)
  local bad = g and V(g) or { n .. ' missing' }
  table.insert(out, n .. ' ' .. #bad .. (bad[1] and (' first: ' .. bad[1]) or ''))
end
return 'VALIDATE ' .. table.concat(out, ' | ')"""
ERR = re.compile(r"error|Stack Begin|attempt to|infinite yield", re.I)


def attr(name, value):
    v = f"'{value}'" if isinstance(value, str) else str(value)
    studio.run(LP + f"p:SetAttribute('{name}', {v}) return 1", "Client")


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    try:
        LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: try again later")
    OUT.mkdir(parents=True, exist_ok=True)
    rep = {}
    try:
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        # a new save flies the intro and gets its first rescue: wait until it is back in the hub with no rescue on screen
        for _ in range(60):
            if studio.run(LP + "return tostring(p:GetAttribute('ActiveState') == 'Hub' and p.PlayerGui:FindFirstChild('RescueTags') == nil and (p:GetAttribute('PetCount') or 0) > 0)", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(2)
        print(studio.run(GRANT % json.dumps(PETS), "Server").strip().splitlines()[-1], flush=True)
        time.sleep(1.5)
        studio.run("require(game:GetService('ReplicatedStorage').Shared.Remotes).Get('HubAction'):FireServer('PlaceBest') return 1", "Client")
        time.sleep(1.5)
        for label, dev, w, h in ui_sweep.DEVICES:
            if label not in WANT:
                continue
            ui_sweep.set_device(dev, w, h, "Client")
            time.sleep(1.5)
            attr("QAOpenScreen", "Pets")
            time.sleep(0.45)
            shot(f"{label}_pets_opening")           # mid-open: the card still sliding in
            time.sleep(2.2)
            shot(f"{label}_pets")                    # opened on the best pet
            attr("QAPetSelect", "")
            attr("QAPetSelect", "PrismFox")
            time.sleep(0.12)
            shot(f"{label}_pets_flip")               # the card springing open, the meters still empty
            time.sleep(1.6)
            shot(f"{label}_pets_fox")
            rep[label + " validate"] = studio.run(VALIDATE, "Client").strip().splitlines()[-1]
            pr = studio.run(ui_sweep.PROBE, "Client")
            full = json.loads(pr.split("UIPROBE ", 1)[1].strip().splitlines()[0]) if "UIPROBE " in pr else {"raw": pr[-200:]}
            rep[label + " probe"] = full.get("counts", full.get("raw"))
            rep[label + " detail"] = {k: full.get(k) for k in ("offscreen", "smallTargets", "clipped", "lowContrast", "overlaps", "smallText")}
            print(label, rep[label + " validate"], json.dumps(rep[label + " probe"]), flush=True)
            attr("QAPetSelect", "")
            time.sleep(0.8)
            shot(f"{label}_pets_empty")              # nothing picked: no rays, no shadow
            attr("QAOpenScreen", "")
            time.sleep(1.2)
            # the other windows share ScreenManager's chrome (the X on the corner, the raised panel): probe them too
            for scr in ("Shop", "Daily", "Index"):
                attr("QAOpenScreen", scr)
                time.sleep(2.0)
                pr = studio.run(ui_sweep.PROBE, "Client")
                full = json.loads(pr.split("UIPROBE ", 1)[1].strip().splitlines()[0]) if "UIPROBE " in pr else {}
                rep[f"{label} {scr}"] = {"counts": full.get("counts"), "offscreen": full.get("offscreen"), "smallTargets": full.get("smallTargets")}
                print(label, scr, json.dumps(full.get("counts")), json.dumps(full.get("offscreen"))[:300], flush=True)
                shot(f"{label}_other_{scr}")
                attr("QAOpenScreen", "")
                time.sleep(1.0)
            for zone in (3, 6):
                attr("QAMilestone", zone)
                time.sleep(0.5)
                if zone == 3:
                    shot(f"{label}_section_in")      # mid-entrance
                time.sleep(1.6)
                shot(f"{label}_section_{zone}")
                attr("QAMilestone", 0)
                time.sleep(0.5)
            for n in ("one", "three"):
                attr("QAPet", n)
                time.sleep(1.5)
                shot(f"{label}_pet_{n}")
            attr("QAPet", "")
            time.sleep(0.8)
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if ERR.search(x) and "TeamCreate" not in x]
        rep["errors"] = errs[:20]
        print("errors", len(errs), *errs[:12], sep="\n  ", flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        LOCK.rmdir()
        (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
