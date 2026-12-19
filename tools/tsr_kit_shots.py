"""Coordinator or a UI worker holding qa/.play_lock (starts and stops Play; Studio must be in Edit): the Day 24 TSR kit
(UITheme.TSRButton, ScreenKit Kit.tsrTile / Kit.TEXT / Kit.tsrPill) on the screens it was applied to. Grants test
pets, then on PC 16:9 and phone 20:9 captures Pets (Prism Fox picked), Index and the unlock popups (QAMilestone,
QAPet), probes each (tools/gates/ui_probe.luau) and runs UIValidate, and lists the session's script errors.
    python tools/tsr_kit_shots.py            (writes qa/tsr_kit/*.png and qa/tsr_kit/report.json)
    python tools/tsr_kit_shots.py --others   (the screens that only took the TSR buttons, title and X: Shop, Wings,
                                              Gifts, Daily, Settings; writes qa/tsr_kit/report_others.json)
    python tools/tsr_kit_shots.py --canvas   (no Play: copies them to the feature folders as review cards with their
                                              json, plus one side-by-side jpg each next to the TSR reference)"""
import json, os, pathlib, re, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "tsr_kit"
LOCK = ROOT / "qa" / ".play_lock"
REF = ROOT / "References" / "H_Lobby_UI_Lock"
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
OTHERS = "--others" in sys.argv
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
    return {"counts": full.get("counts", full.get("raw")), **{k: full.get(k) for k in ("offscreen", "clipped", "lowContrast", "smallText")}}


def open_screen(scr, wait=2.4):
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
            for scr in (("Shop", "Wings", "Gifts", "Daily", "Settings") if OTHERS else ("Pets", "Index")):
                open_screen(scr)
                shot(f"{scr.lower()}_{label}")
                rep[f"{label} {scr}"] = probe()
                print(label, scr, json.dumps(rep[f"{label} {scr}"]["counts"]), flush=True)
            rep[f"{label} validate (screens open)"] = studio.run(VALIDATE, "Client").strip().splitlines()[-1]
            attr("QAOpenScreen", "")
            time.sleep(0.8)
            if OTHERS:
                continue
            attr("QAMilestone", 3)
            time.sleep(2.2)
            shot(f"section_{label}")
            rep[f"{label} section"] = probe()
            print(label, "section", json.dumps(rep[f"{label} section"]["counts"]), flush=True)
            attr("QAMilestone", 0)
            time.sleep(0.8)
            for qa in ("three", "one"):
                attr("QAPet", qa)
                time.sleep(2.4)
                shot(f"pet_{qa}_{label}")
                rep[f"{label} pet {qa}"] = probe()
                print(label, "pet", qa, json.dumps(rep[f"{label} pet {qa}"]["counts"]), flush=True)
                attr("QAPet", "")
                time.sleep(0.8)
            rep[f"{label} validate"] = studio.run(VALIDATE, "Client").strip().splitlines()[-1]
            print(label, rep[f"{label} validate"], flush=True)
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if ERR.search(x) and "TeamCreate" not in x]
        rep["errors"] = errs[:20]
        print("errors", len(errs), *errs[:12], sep="\n  ", flush=True)
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        LOCK.rmdir()
        (OUT / ("report_others.json" if OTHERS else "report.json")).write_text(json.dumps(rep, indent=1), encoding="utf-8")


def canvas():
    """Review cards in each feature's folder, and a side-by-side of ours (PC) next to the TSR reference."""
    from PIL import Image
    sets = [  # folder, version, (capture, card name, title), reference
        ("3-pets-screen", "v5", [("pets_pc_16x9", "pets-pc", "Pets on PC: TSR tiles, text and buttons"),
                                 ("pets_phone_20x9", "pets-phone", "Pets on a 20:9 phone")], "TSR-05_Pets_Inventory_Stats.png", "tsr05"),
        ("5-index", "v4", [("index_pc_16x9", "index-pc", "Index on PC: UI-08's light boxes and the TSR tiles"),
                           ("index_phone_20x9", "index-phone", "Index on a 20:9 phone")], "UI-08_TapSimReborn_Pet_Index.png", "ui08"),
        ("12-unlock-popups", "v2", [("section_pc_16x9", "section-pc", "Section unlocked on PC: glass box, no back plate"),
                                    ("section_phone_20x9", "section-phone", "Section unlocked on a 20:9 phone"),
                                    ("pet_three_pc_16x9", "pet-three-pc", "Three pet cards on PC: TSR plate with a foot"),
                                    ("pet_one_phone_20x9", "pet-one-phone", "One pet card on a 20:9 phone"),
                                    ("pet_three_phone_20x9", "pet-three-phone", "Three pet cards on a 20:9 phone (the long size + rarity tag still wraps and is cut, as before Day 24)")],
         "TSR-01_Updates_Modal.png", "tsr01"),
    ]
    for folder, ver, caps, ref, tag in sets:
        dest = ROOT / "qa" / "canvas" / folder
        dest.mkdir(parents=True, exist_ok=True)
        for src, name, title in caps:
            f = OUT / f"{src}.png"
            if not f.exists():
                print("missing", f)
                continue
            Image.open(f).convert("RGB").save(dest / f"{ver}-{name}.png", optimize=True)
            (dest / f"{ver}-{name}.json").write_text(json.dumps({"kind": "capture", "path": f"qa/canvas/{folder}/{ver}-{name}.png",
                                                                 "title": f"{ver} \u00b7 {title}"}), encoding="utf-8")
        ours = OUT / f"{caps[0][0]}.png"
        refs = sorted(REF.glob(ref.split("_")[0] + "_*.png"))
        if ours.exists() and refs:
            a = Image.open(ours).convert("RGB").resize((960, 540))
            b = Image.open(refs[0]).convert("RGB")
            b = b.resize((960, round(b.height * 960 / b.width)))
            sb = Image.new("RGB", (1920, max(540, b.height)), (20, 22, 30))
            sb.paste(a, (0, 0))
            sb.paste(b, (960, 0))
            sb.save(dest / f"{ver}-vs-{tag}.jpg", quality=88)
            (dest / f"{ver}-vs-{tag}.json").write_text(json.dumps({"kind": "capture", "path": f"qa/canvas/{folder}/{ver}-vs-{tag}.jpg",
                                                                  "title": f"{ver} \u00b7 ours (left) next to {refs[0].stem} (right)"}), encoding="utf-8")
        print("cards in", dest)


if __name__ == "__main__":
    canvas() if "--canvas" in sys.argv else main()
