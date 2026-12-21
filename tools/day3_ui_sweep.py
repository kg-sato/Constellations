"""Coordinator only (starts and stops Play). Day 3 P7 UI sweep on all 7 aspects (tools/ui_sweep.py DEVICES):
hub HUD -> qa/ui_sweep/hub, the Launchpad scene (Step Off beside LAUNCH) -> qa/ui_sweep/pad (and the first-launch
scene of a profile that has never flown -> qa/ui_sweep/pad_first), the aerial reveal summary
(QAReveal, held on "Tap to continue") -> qa/ui_sweep/aerial_summary, then every sidebar screen -> qa/screens/<label>.
Each folder gets ui_probe counts in report.json.
    python tools/day3_ui_sweep.py [hub pad ladder summary milestone screens]   (default: all but milestone)
Day 4: "ladder" sweeps the reveal's rarity ladder -> qa/ui_sweep/reveal_ladder."""
import json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep, screens_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
LP = "local p = game:GetService('Players').LocalPlayer "
ALL = [d[0] for d in ui_sweep.DEVICES]
SUMMARY_DEVS = [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("dev=")]  # dev=<label>: limit the summary and pad devices
want = [a for a in sys.argv[1:] if not a.startswith("dev=")] or ["hub", "pad", "ladder", "summary", "screens"]


def sweep(sub):
    ui_sweep.OUT = ROOT / "qa" / "ui_sweep" / sub
    sys.argv = [sys.argv[0]]
    ui_sweep.main()


print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(3)
    if "hub" in want:
        studio.run(LP + "p.Character:PivotTo(CFrame.new(0, 7, -26)) return 1", "Client")
        time.sleep(1.5)
        sweep("hub")
    if "pad" in want:
        # Day 4: a profile that has never flown gets the short first-launch scene (no power card, a tap hint); Play starts
        # on a fresh profile, so that scene is swept first into qa/ui_sweep/pad_first
        # (leave the pad first: a fresh profile spawns in the scene, and a move inside it would skip the glide to the centre)
        studio.run(LP + "p.Character:PivotTo(CFrame.new(0, 7, -26)) return 1", "Client")
        time.sleep(2.5)
        studio.run(LP + "p.Character:PivotTo(CFrame.new(6, 7, -62)) return 1", "Client")
        time.sleep(2.5)
        ui_sweep.OUT = ROOT / "qa" / "ui_sweep" / "pad_first"
        sys.argv = [sys.argv[0]] + SUMMARY_DEVS
        ui_sweep.main()
        # then the usual scene: a client-only BestZone makes this client a returning player (the server keeps its own)
        studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "X"}]})
        studio.run(LP + "p:SetAttribute('BestZone', 1) p.Character:PivotTo(CFrame.new(0, 7, -26)) return 1", "Client")
        time.sleep(2.5)
        studio.run(LP + "p.Character:PivotTo(CFrame.new(6, 7, -62)) return 1", "Client")
        time.sleep(2.5)
        # the pad scene has no state attribute: report whether its LAUNCH! button (a candy button: the text is its Label) is on screen
        print("pad scene", studio.run(LP + "for _, g in p.PlayerGui:GetDescendants() do if g:IsA('TextLabel') and g.Text:upper() == 'LAUNCH!' "
                                      "and g:FindFirstAncestorOfClass('TextButton') and g:FindFirstAncestorOfClass('TextButton').Visible "
                                      "and g.AbsoluteSize.X > 0 then return 'LAUNCH shown' end end "
                                      "return 'no LAUNCH button'", "Client").splitlines()[-1])
        if SUMMARY_DEVS:
            ui_sweep.OUT = ROOT / "qa" / "ui_sweep" / "pad"
            rp = ui_sweep.OUT / "report.json"
            old = json.loads(rp.read_text(encoding="utf-8")) if rp.exists() else {}
            sys.argv = [sys.argv[0]] + SUMMARY_DEVS
            ui_sweep.main()
            old.update(json.loads(rp.read_text(encoding="utf-8")))
            rp.write_text(json.dumps(old, indent=1), encoding="utf-8")
        else:
            sweep("pad")
        studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "X"}]})
        studio.run(LP + "p.Character:PivotTo(CFrame.new(0, 7, -26)) return 1", "Client")
        time.sleep(2)
    if "summary" in want:
        # the summary camera frames the player left of the card for the viewport it starts on, so replay it per device
        pet = lambda sp, rar: {"Uid": "", "SpeciesId": sp, "Rarity": rar, "SizeTier": "Normal", "Scale": 1, "MutMod": "None", "IsNew": True}
        pl = {"FinalS": 2000, "ZoneId": 4, "RolledPets": [pet("SkyChick", "Common"), pet("ThunderOwl", "Rare"), pet("CosmicLion", "Legendary")],
              "NewIndexIds": ["SkyChick", "CosmicLion"], "Breakthrough": None, "Rewards": {"Stardust": 1234, "WingPower": 56}}
        devs = [d for d in ui_sweep.DEVICES if not SUMMARY_DEVS or d[0] in SUMMARY_DEVS]
        ui_sweep.OUT = ROOT / "qa" / "ui_sweep" / "aerial_summary"
        rep = {}
        for label, dev, w, h in devs:
            ui_sweep.set_device(dev, w, h, "Client")
            studio.run(LP + "p:SetAttribute('QAReveal', '') p:SetAttribute('ActiveState', 'Landing') return 1", "Client")
            studio.run(LP + f"task.delay(0.3, function() p:SetAttribute('QAReveal', '{json.dumps(pl)}') end) return 1", "Client")
            time.sleep(6)  # the summary is up by ~6 s; ui_sweep.main adds ~10 s more (with MCP jitter) before its capture, and PetVisualController clears reveal pets 25 s in (at 9 s one Mac capture lost them)
            sys.argv = [sys.argv[0], label]
            ui_sweep.main()
            rep.update(json.loads((ui_sweep.OUT / "report.json").read_text(encoding="utf-8")))
            studio.run(LP + "p:SetAttribute('QAReveal', '') p:SetAttribute('ActiveState', 'Hub') return 1", "Client")
            time.sleep(4)
        (ui_sweep.OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    if "ladder" in want:
        # Day 4: the rarity ladder of the reveal build-up (seven gems and the rarity name over the bottom letterbox bar),
        # held after its lock by the Studio-only QA_LadderHold
        pl = {"FinalS": 1500, "ZoneId": 3, "RolledPets": [{"Uid": "", "SpeciesId": "StormDragon", "Rarity": "Mythic", "SizeTier": "Normal",
              "Scale": 1, "MutMod": "None", "IsNew": True}], "NewIndexIds": [], "Rewards": {"Stardust": 1234, "WingPower": 56}, "Breakthrough": None}
        devs = [d for d in ui_sweep.DEVICES if not SUMMARY_DEVS or d[0] in SUMMARY_DEVS]
        ui_sweep.OUT = ROOT / "qa" / "ui_sweep" / "reveal_ladder"
        rep = {}
        for label, dev, w, h in devs:
            ui_sweep.set_device(dev, w, h, "Client")
            studio.run(LP + "p:SetAttribute('QA_LadderHold', 120) p:SetAttribute('QAReveal', '') p:SetAttribute('ActiveState', 'Landing') return 1", "Client")
            studio.run(LP + f"task.delay(0.3, function() p:SetAttribute('QAReveal', '{json.dumps(pl)}') end) return 1", "Client")
            time.sleep(6)  # the Mythic ladder locks 3.9 s in
            sys.argv = [sys.argv[0], label]
            ui_sweep.main()
            rep.update(json.loads((ui_sweep.OUT / "report.json").read_text(encoding="utf-8")))
            # the Studio-only "abort" payload ends the held reveal and puts the character back in the plaza
            studio.run(LP + "p:SetAttribute('QA_LadderHold', nil) p:SetAttribute('QAReveal', 'abort') p:SetAttribute('ActiveState', 'Hub') return 1", "Client")
            time.sleep(2)
        (ui_sweep.OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    if "milestone" in want:
        # the first-time section card in the aerial hover, held by the Studio-only QA_MilestoneHold
        pl = {"FinalS": 1500, "ZoneId": 3, "RolledPets": [{"Uid": "", "SpeciesId": "SkyChick", "Rarity": "Common", "SizeTier": "Normal",
              "Scale": 1, "MutMod": "None", "IsNew": True}], "NewIndexIds": [], "Rewards": {"Stardust": 1234, "WingPower": 56},
              "Breakthrough": {"ZoneId": 3, "Name": "Thunder Spire", "GuaranteedRarityMin": "Rare", "UnlockAutoDelete": True}}
        devs = [d for d in ui_sweep.DEVICES if not SUMMARY_DEVS or d[0] in SUMMARY_DEVS]
        ui_sweep.OUT = ROOT / "qa" / "ui_sweep" / "aerial_milestone"
        rep = {}
        for label, dev, w, h in devs:
            ui_sweep.set_device(dev, w, h, "Client")
            studio.run(LP + "p:SetAttribute('QA_MilestoneHold', 30) p:SetAttribute('QAReveal', '') p:SetAttribute('ActiveState', 'Landing') return 1", "Client")
            studio.run(LP + f"task.delay(0.3, function() p:SetAttribute('QAReveal', '{json.dumps(pl)}') end) return 1", "Client")
            time.sleep(7)
            sys.argv = [sys.argv[0], label]
            ui_sweep.main()
            rep.update(json.loads((ui_sweep.OUT / "report.json").read_text(encoding="utf-8")))
            studio.run(LP + "p:SetAttribute('QA_MilestoneHold', nil) p:SetAttribute('QAReveal', '') p:SetAttribute('ActiveState', 'Hub') return 1", "Client")
            time.sleep(4)
        (ui_sweep.OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    if "screens" in want:
        sys.argv = [sys.argv[0]] + ALL
        screens_sweep.main()
    con = studio.call("get_console_output", {})
    errs = [x for x in con.splitlines() if ("error" in x.lower() or "Stack Begin" in x or "attempt to" in x) and "TeamCreate" not in x]
    print("errors", len(errs), errs[-6:])
finally:
    try:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
    except Exception:
        pass
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
    # the simulator keeps the last device (ultrawide) into later Play sessions and capture scripts
    time.sleep(2)
    print("device", studio.run('local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("hd_1080") '
                               'task.wait(1) return tostring(s:GetResolutionAsync())', "Edit").strip()[-12:])
