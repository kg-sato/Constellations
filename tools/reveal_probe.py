"""Coordinator only (starts and stops Play). Probe the hatch reveal card and the landing summary per device: a held Mythic
reveal with the longest name and tags, then a three-pet landing with a section breakthrough and new Index entries, through
the Studio-only QA_RevealHold / QAReveal seams. Captures and report.json in qa/state_probes/reveal.
    python tools/reveal_probe.py [device label ...]   (labels from tools/ui_sweep.py DEVICES)"""
import sys, time, os, json, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep
WANT = sys.argv[1:] or ["phone_16x9", "phone_20x9", "pc_16x9", "ipad_4x3"]
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "state_probes" / "reveal"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
def pet(uid, sp, rar, size, scale, mut):
    return {"Uid": uid, "SpeciesId": sp, "Rarity": rar, "SizeTier": size, "Scale": scale, "MutMod": mut, "IsNew": True, "OneIn": 1234567 if rar == "Mythic" else 420.4, "Guaranteed": rar == "Mythic"}
CASES = {
    "mythic": ({"FinalS": 2650, "ZoneId": 6, "RolledPets": [pet("q1", "StarlightPhoenix", "Mythic", "Colossal", 2.5, "Rainbow")],
                "NewIndexIds": ["StarlightPhoenix"], "Breakthrough": None, "Rewards": {"Stardust": 123456, "WingPower": 7890}}, [3, 9]),
    "landing": ({"FinalS": 1500, "ZoneId": 3, "RolledPets": [pet("q2", "LightningGriffin", "Epic", "Massive", 1.75, "Golden"),
                 pet("q3", "SkyChick", "Common", "Normal", 1, "None"), pet("q4", "ThunderOwl", "Rare", "Normal", 1, "Cosmic")],
                 "NewIndexIds": ["LightningGriffin", "ThunderOwl"],
                 "Breakthrough": {"ZoneId": 3, "Name": "Thunder Spire", "GuaranteedRarityMin": "Rare", "UnlockAutoDelete": True},
                 "Rewards": {"Stardust": 98765, "WingPower": 4321}}, [1.5, 3.5, 6, 8, 10, 12]),
}
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
rep = {}
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(3)
    studio.run(LP + "p:SetAttribute('QA_RevealHold', 12) return 1", "Client")
    for label, dev, w, h in ui_sweep.DEVICES:
        if label not in WANT:
            continue
        ui_sweep.set_device(dev, w, h, "Client")
        time.sleep(1.5)
        for case, (pl, times) in CASES.items():
            studio.run(LP + "p:SetAttribute('QAReveal', '') return 1", "Client")
            # the summary closes at once in the Hub state: hold it with a local (client-only) Landing state
            studio.run(LP + f"p:SetAttribute('ActiveState', '{'Landing' if case == 'landing' else 'Hub'}') return 1", "Client")
            raw = json.dumps(pl)
            studio.run(LP + f"task.delay(0.3, function() p:SetAttribute('QAReveal', '{raw}') end) return 1", "Client")
            t0 = time.time() + 0.3
            for t in times:
                time.sleep(max(0, t0 + t - time.time()))
                out = studio.run(ui_sweep.PROBE, "Client")
                j = json.loads(out.split("UIPROBE ", 1)[1].strip()) if "UIPROBE " in out else {"raw": out[-200:]}
                n = f"{label}_{case}_{t}"
                os.environ["STUDIO_SHOT"] = str(OUT / f"{n}.png")
                studio.call("screen_capture", {"capture_id": n})
                rep[n] = j
                print(n, json.dumps(j.get("counts", j.get("raw"))), [re.sub(r"^.*?PlayerGui\.", "", x) for x in j.get("clipped", []) + j.get("overlaps", []) + j.get("smallText", [])][:4])
            studio.run(LP + "p:SetAttribute('ActiveState', 'Hub') return 1", "Client")
            time.sleep(max(0, t0 + 16 - time.time()))
    studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
finally:
    (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
