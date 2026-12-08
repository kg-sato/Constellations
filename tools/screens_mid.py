"""Coordinator only (starts and stops Play itself). Mid-game save captures for the review kit: grant wings and a pet collection through the Studio-only TestWing /
TestPet seams, then capture Pets, Index, Wings, Odds, Auto Delete, the Pets stats card and its delete / pedestal / merge dialogs,
and every tab of Shop, Index, Pets and Odds per device into qa/screens_mid (an empty save hid tile badge and
Index name clipping).
    python tools/screens_mid.py [label ...]"""
import sys, time, pathlib  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, screens_sweep
LP = "local p = game:GetService('Players').LocalPlayer "
PETS = ["SkyChick:Normal", "WindBunny:Normal", "CloudPuppy:Giant", "GoldenRobin:Normal:Golden", "CloudSlime:Normal",
        "PrismFox:Normal", "SkyUnicorn:Giant", "SparkWolf:Normal", "ThunderOwl:Normal:Rainbow", "LightningGriffin:Normal",
        "OrbitDrone:Normal", "StarHamster:Normal", "RainbowPegasus:Normal",
        "LightningGriffin:Normal", "LightningGriffin:Normal", "StormDragon:Colossal"]
# three Griffins for the merge confirm; TestPet equips each grant in turn, so the last one (Storm Dragon) stays equipped
# paths (under PlayerGui) of the open screen's tab buttons, comma separated
TABS = ("local out = {} for _, b in p.PlayerGui.Screens.Dim.Panel.Body:GetDescendants() do if b:IsA('GuiButton') and "
        "string.sub(b.Name, 1, 4) == 'Tab_' then table.insert(out, (string.gsub(b:GetFullName(), '^.-PlayerGui%.', ''))) end end "
        "return table.concat(out, ',')")
WANT = sys.argv[1:]  # device labels from tools/ui_sweep.py DEVICES (default: all)
screens_sweep.BUTTONS = {k: screens_sweep.BUTTONS.get(k, "") for k in ("Pets", "Index", "Wings", "Odds", "AutoDelete")}
screens_sweep.OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "screens_mid"
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(3)
    print("before", studio.run("local pl = game:GetService('Players'):GetPlayers()[1] return tostring(pl:GetAttribute('WingTier')) .. ' ' .. tostring(pl:GetAttribute('PetCount'))", "Server").strip()[-40:])
    print("wing", studio.run("game:GetService('ServerStorage'):SetAttribute('TestWing', '3:4200') return 1", "Server")[-10:])
    for s in PETS:
        # blank first, in its own call: the same value twice in a row fires no change (the second Griffin was lost)
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestPet', '') return 1", "Server")
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestPet', '{s}') return 1", "Server")
        time.sleep(0.6)
    time.sleep(3)
    sys.argv = ["x"] + (WANT or [d[0] for d in __import__("ui_sweep").DEVICES])
    screens_sweep.main()
    # the stats card with a pet selected (the phone overlay card has its own layout): Studio-only QAPetSelect seam
    import json, os, ui_sweep  # noqa: E401
    rep_path = screens_sweep.OUT / "report.json"
    rep = json.loads(rep_path.read_text(encoding="utf-8"))
    for label, dev, w, h in ui_sweep.DEVICES:
        if label not in sys.argv[1:]:
            continue
        ui_sweep.set_device(dev, w, h, "Client")
        time.sleep(1.0)
        studio.run(LP + "p:SetAttribute('QAOpenScreen', 'Pets') return 1", "Client")
        time.sleep(2.0)
        # the card, then the dialogs its buttons open (Rainbow Pegasus: the longest rarity tag; Sky Chick: never on a
        # pedestal, so Pedestal opens the slot picker; Lightning Griffin x3: the longest merge question)
        for shot, pet, action in (("Pets_card", "StormDragon", ""), ("Pets_delete", "RainbowPegasus", "Delete"), ("Pets_slots", "SkyChick", "Pedestal"),
                                   ("Pets_merge", "LightningGriffin", "Merge")):
            studio.run(LP + f"p:SetAttribute('QAPetSelect', '{pet}') p:SetAttribute('QAPetAction', '{action}') return 1", "Client")
            time.sleep(1.5)
            probe = studio.run(ui_sweep.PROBE, "Client")
            j = json.loads(probe.split("UIPROBE ", 1)[1].strip()) if "UIPROBE " in probe else {"raw": probe[-300:]}
            os.environ["STUDIO_SHOT"] = str(screens_sweep.OUT / label / f"{shot}.png")
            studio.call("screen_capture", {"capture_id": f"{label}_{shot}"})
            # reopen the screen: it drops the dialog and the selection
            studio.run(LP + "p:SetAttribute('QAPetSelect', '') p:SetAttribute('QAPetAction', '') p:SetAttribute('QAOpenScreen', '') return 1", "Client")
            time.sleep(0.8)
            studio.run(LP + "p:SetAttribute('QAOpenScreen', 'Pets') return 1", "Client")
            time.sleep(2.0)
            rep[f"{label}/{shot}"] = j
            print(label, shot, json.dumps(j.get("counts", j.get("raw", ""))))
        studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
        time.sleep(0.8)
        # every tab of the tabbed screens, pressed through the Studio-only QAPress seam (taps miss under emulation)
        for scr in ("Shop", "Index", "Pets", "Odds"):
            studio.run(LP + f"p:SetAttribute('QAOpenScreen', '{scr}') return 1", "Client")
            time.sleep(2.0)
            tabs = studio.run(LP + TABS, "Client").strip().splitlines()[-1].split(",")
            for path in [t for t in tabs if t]:
                studio.run(LP + f"p:SetAttribute('QAPress', '') p:SetAttribute('QAPress', '{path}') return 1", "Client")
                time.sleep(1.2)
                shot = scr + "_" + path.rsplit(".", 1)[-1].replace("Tab_", "")
                probe = studio.run(ui_sweep.PROBE, "Client")
                j = json.loads(probe.split("UIPROBE ", 1)[1].strip()) if "UIPROBE " in probe else {"raw": probe[-300:]}
                os.environ["STUDIO_SHOT"] = str(screens_sweep.OUT / label / f"{shot}.png")
                studio.call("screen_capture", {"capture_id": f"{label}_{shot}"})
                rep[f"{label}/{shot}"] = j
                print(label, shot, json.dumps(j.get("counts", j.get("raw", ""))))
            studio.run(LP + "p:SetAttribute('QAPress', '') p:SetAttribute('QAOpenScreen', '') return 1", "Client")
            time.sleep(0.8)
    studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
    rep_path.write_text(json.dumps(rep, indent=1), encoding="utf-8")
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
