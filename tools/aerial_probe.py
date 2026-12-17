"""Coordinator only (starts and stops Play). Day 3 aerial rescue probe: plays the Icarus freefall -> Saved by Pets reveal
per rarity tier through the Studio-only QAReveal seam (400 studs over the hub, character restored after) and captures
the beats. Captures, console errors and report.json in qa/day3_p5/.
    python tools/aerial_probe.py [case ...]   (cases: common legendary mythic secret multi; default all)"""
import sys, time, os, json, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "day3_p5"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
SCRUB = lambda s: re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", s)
def pet(sp, rar, size="Normal", scale=1, mut="None"):
    return {"Uid": "", "SpeciesId": sp, "Rarity": rar, "SizeTier": size, "Scale": scale, "MutMod": mut, "IsNew": True}
REW = {"Stardust": 1234, "WingPower": 56}
CASES = {  # payload, capture seconds after the reveal starts
    "common": ([pet("SkyChick", "Common")], [0.6, 1.3, 2.0, 3.2]),
    "legendary": ([pet("CosmicLion", "Legendary")], [1.0, 1.8, 2.4, 3.4, 4.6]),
    "mythic": ([pet("StormDragon", "Mythic", "Massive", 1.75)], [1.2, 2.2, 3.1, 4.2, 5.6]),
    "secret": ([pet("NebulaDragon", "Secret")], [1.5, 3.0, 4.0, 4.6, 6.0, 8.0]),
    "multi": ([pet("SkyChick", "Common"), pet("ThunderOwl", "Rare", mut="Cosmic"), pet("CosmicLion", "Legendary")], [0.5, 1.3, 3.0, 5.0, 6.5]),
}
want = sys.argv[1:] or list(CASES)
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
rep = {}
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(2)
    for case in want:
        pets, times = CASES[case]
        pl = {"FinalS": 2000, "ZoneId": 4, "RolledPets": pets, "NewIndexIds": [p["SpeciesId"] for p in pets], "Breakthrough": None, "Rewards": REW}
        studio.run(LP + "p:SetAttribute('QAReveal', '') p:SetAttribute('ActiveState', 'Landing') return 1", "Client")
        raw = json.dumps(pl)
        studio.run(LP + f"task.delay(0.3, function() p:SetAttribute('QAReveal', '{raw}') end) return 1", "Client")
        t0 = time.time() + 0.3
        for t in times:
            time.sleep(max(0, t0 + t - time.time()))
            n = f"{case}_{t:04.1f}s"
            os.environ["STUDIO_SHOT"] = str(OUT / f"{n}.png")
            studio.call("screen_capture", {"capture_id": n})
            print(n)
        time.sleep(max(0, t0 + times[-1] + 1.5 - time.time()))
        rep[case] = studio.run(LP + "local c = p.Character local h = c and c:FindFirstChild('HumanoidRootPart') return tostring(h and h.Position) .. ' fx=' .. tostring(workspace:FindFirstChild('AerialFX') ~= nil)", "Client").splitlines()[-1]
        studio.run(LP + "p:SetAttribute('ActiveState', 'Hub') return 1", "Client")
        time.sleep(4)
        rep[case + "_after"] = studio.run(LP + "local c = p.Character local h = c and c:FindFirstChild('HumanoidRootPart') return tostring(h and h.Position) .. ' fx=' .. tostring(workspace:FindFirstChild('AerialFX') ~= nil)", "Client").splitlines()[-1]
        print(case, rep[case], "|", rep[case + "_after"])
    con = studio.call("get_console_output", {})
    lines = [SCRUB(x) for x in con.splitlines()]
    rep["errors"] = [x for x in lines if re.search(r"error|Error|stack|Stack Begin|attempt to|failed", x) and "TeamCreate" not in x][-30:]
    print("errors", len(rep["errors"]), rep["errors"][:10])
finally:
    (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
