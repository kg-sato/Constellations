"""Coordinator only (starts and stops Play; Studio must be in Edit): the window-chrome looks of UITheme.Looks side by side.
Grants test pets, then for each look sets the client's QAPanelLook attribute (UITheme.setLook) and captures Shop, Pets
(Prism Fox picked) and Daily on PC 16:9; probes every screen (UIValidate + tools/gates/ui_probe.luau) in the "before"
look and the default one on PC and phone 20:9, captures the default on the phone and the other windows and the section
popup on PC, and lists the session's script errors. Holds qa/.play_lock while it plays.
    python tools/panel_look_shots.py            (writes qa/panel_look/*.png and qa/panel_look/report.json)
    python tools/panel_look_shots.py --canvas   (no Play: copies them to qa/canvas/14-panel-look as v1-<variant>-* cards
                                                 with their json and a before-after jpg)"""
import json, os, pathlib, re, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "panel_look"
LOCK = ROOT / "qa" / ".play_lock"
LOOKS = ["tsr", "glass", "sky", "dusk"]  # tsr = the before
DEFAULT = "glass"  # = UITheme.PANEL_LOOK
CANVAS = ROOT / "qa" / "canvas" / "14-panel-look"
VARIANT = {"glass": "a", "sky": "b", "dusk": "c"}
NOTE = {"glass": "frosted sky glass, 30 % see-through", "sky": "bright sky blue, opaque", "dusk": "royal blue, 10 % see-through"}
SCREENS = ["Shop", "Pets", "Daily", "Index", "Gifts", "Wings", "Settings"]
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
for _, n in { 'Screens', 'RevealUI', 'HUD' } do
  local g = p.PlayerGui:FindFirstChild(n)
  if g then local bad = V(g) table.insert(out, n .. ' ' .. #bad .. (bad[1] and (' first: ' .. bad[1]) or '')) end
end
return 'VALIDATE ' .. table.concat(out, ' | ')"""
ERR = re.compile(r"error|Stack Begin|attempt to|infinite yield", re.I)


def attr(name, value):
    v = f"'{value}'" if isinstance(value, str) else str(value)
    studio.run(LP + f"p:SetAttribute('{name}', {v}) return 1", "Client")


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def probe():
    pr = studio.run(ui_sweep.PROBE, "Client")
    full = json.loads(pr.split("UIPROBE ", 1)[1].strip().splitlines()[0]) if "UIPROBE " in pr else {"raw": pr[-200:]}
    return {"counts": full.get("counts", full.get("raw")), **{k: full.get(k) for k in ("offscreen", "clipped", "lowContrast")}}


def open_screen(scr, wait=2.2):
    attr("QAOpenScreen", "")
    time.sleep(0.4)
    attr("QAOpenScreen", scr)
    time.sleep(wait)
    if scr == "Pets":
        attr("QAPetSelect", "")
        attr("QAPetSelect", "PrismFox")
        time.sleep(1.8)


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
            if label not in ("pc_16x9", "phone_20x9"):
                continue
            ui_sweep.set_device(dev, w, h, "Client")
            time.sleep(1.5)
            for look in LOOKS:
                if label != "pc_16x9" and look not in ("tsr", DEFAULT):
                    continue
                attr("QAPanelLook", look)
                time.sleep(0.3)
                for scr in SCREENS:
                    open_screen(scr)
                    if scr in ("Shop", "Pets", "Daily") and (label == "pc_16x9" or look == DEFAULT):
                        shot(f"{look}_{scr.lower()}_{label}")
                    elif look == DEFAULT and label == "pc_16x9":
                        shot(f"{look}_{scr.lower()}_{label}")
                    if label == "pc_16x9" or look in ("tsr", DEFAULT):
                        rep[f"{label} {look} {scr}"] = probe()
                        print(label, look, scr, json.dumps(rep[f"{label} {look} {scr}"]["counts"]), flush=True)
                attr("QAOpenScreen", "")
                time.sleep(0.8)
                if label == "pc_16x9" or look in ("tsr", DEFAULT):
                    rep[f"{label} {look} validate"] = studio.run(VALIDATE, "Client").strip().splitlines()[-1]
                    print(label, look, rep[f"{label} {look} validate"], flush=True)
            if label == "pc_16x9":
                attr("QAOpenScreen", "")
                attr("QAPanelLook", DEFAULT)
                attr("QAMilestone", 3)
                time.sleep(2.1)
                shot(f"{DEFAULT}_section_{label}")  # RevealUI builds at mount: the default look
                attr("QAMilestone", 0)
                time.sleep(0.6)
                shot(f"{DEFAULT}_hud_{label}")
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if ERR.search(x) and "TeamCreate" not in x]
        rep["errors"] = errs[:20]
        print("errors", len(errs), *errs[:12], sep="\n  ", flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        LOCK.rmdir()
        (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


def canvas():
    """The review cards: each variant's Shop / Pets / Daily on PC, the default's phone Pets and the other windows, and
    a before (tsr) / after (default) picture of Pets and Daily."""
    from PIL import Image
    CANVAS.mkdir(parents=True, exist_ok=True)

    def card(src, name, title):
        im = Image.open(OUT / src).convert("RGB")
        im.save(CANVAS / name, optimize=True)
        (CANVAS / (pathlib.Path(name).stem + ".json")).write_text(json.dumps(
            {"kind": "capture", "path": f"qa/canvas/14-panel-look/{name}", "title": title}), encoding="utf-8")

    for look, v in VARIANT.items():
        tag = " (the default)" if look == DEFAULT else ""
        for scr in ("shop", "pets", "daily"):
            card(f"{look}_{scr}_pc_16x9.png", f"v1-{v}-{look}-{scr}-pc.png", f"v1 {v} \u00b7 {look}: {NOTE[look]}{tag}, {scr.title()} on PC")
    v = VARIANT[DEFAULT]
    card(f"{DEFAULT}_pets_phone_20x9.png", f"v1-{v}-{DEFAULT}-pets-phone.png", f"v1 {v} \u00b7 {DEFAULT} (the default), Pets on a 20:9 phone")
    for scr in ("index", "gifts", "wings", "settings", "section", "hud"):
        if (OUT / f"{DEFAULT}_{scr}_pc_16x9.png").exists():
            card(f"{DEFAULT}_{scr}_pc_16x9.png", f"v1-{v}-{DEFAULT}-{scr}-pc.png", f"v1 {v} \u00b7 {DEFAULT} (the default), {scr.title()} on PC")
    pairs = [Image.open(OUT / f"{lk}_{scr}_pc_16x9.png").convert("RGB").resize((960, 540)) for scr in ("pets", "daily") for lk in ("tsr", DEFAULT)]
    ba = Image.new("RGB", (1920, 1080))
    for i, im in enumerate(pairs):
        ba.paste(im, ((i % 2) * 960, (i // 2) * 540))
    ba.save(CANVAS / "v1-before-after.jpg", quality=88)
    (CANVAS / "v1-before-after.json").write_text(json.dumps({"kind": "capture", "path": "qa/canvas/14-panel-look/v1-before-after.jpg",
        "title": f"v1 \u00b7 before (left, Day 22 navy on a black-shaded world) and after (right, {DEFAULT}): Pets and Daily on PC"}), encoding="utf-8")
    print("canvas cards in", CANVAS)


if __name__ == "__main__":
    canvas() if "--canvas" in sys.argv else main()
