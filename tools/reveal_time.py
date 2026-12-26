"""Coordinator only (starts and stops Play). Measure the reveal beats per rarity tier: plays each reveal through the
Studio-only QAReveal seam and reads the QARevealMarks attribute (CutsceneClient: seconds since the reveal started; the
0.45 s stall FlightClient plays before it is not included). Writes qa/reveal_time/<tag>.json.
    python tools/reveal_time.py [tag=run] [case ...]   (cases: common .. mythic, sacred .. supreme, secret, ascended, primordial, multi; default all)"""
import json, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
TAG = sys.argv[1] if len(sys.argv) > 1 else "run"
OUT = ROOT / "qa" / "reveal_time"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "


ODDS = {"Common": 0.55, "Uncommon": 0.26, "Rare": 0.12, "Epic": 0.05, "Legendary": 0.016, "Mythic": 0.0035, "Sacred": 1 / 500,
        "Divine": 1 / 900, "Celestial": 1 / 1600, "Eternal": 1 / 2800, "Cosmic": 1 / 4500, "Supreme": 1 / 7000, "Secret": 1 / 10000, "Ascended": 1 / 15000, "Primordial": 1 / 25000}


def pet(sp, rar):
    return {"Uid": "", "SpeciesId": sp, "Rarity": rar, "SizeTier": "Normal", "Scale": 1, "MutMod": "None", "IsNew": True, "OneIn": 1 / ODDS[rar]}


CASES = {
    "common": [pet("SkyChick", "Common")],
    "uncommon": [pet("PrismFox", "Uncommon")],
    "rare": [pet("ThunderOwl", "Rare")],
    "epic": [pet("LightningGriffin", "Epic")],
    "legendary": [pet("CosmicLion", "Legendary")],
    "mythic": [pet("StormDragon", "Mythic")],
    "secret": [pet("NebulaDragon", "Secret")],
    # Day 17: the new rungs, on stand-in species until their own pets exist
    "sacred": [pet("StormDragon", "Sacred")],
    "divine": [pet("StormDragon", "Divine")],
    "celestial": [pet("StormDragon", "Celestial")],
    "eternal": [pet("StormDragon", "Eternal")],
    "cosmic": [pet("NebulaDragon", "Cosmic")],
    "supreme": [pet("NebulaDragon", "Supreme")],
    "ascended": [pet("RelicPlesio", "Ascended")],
    "primordial": [pet("SunScarab", "Primordial")],
    "multi": [pet("SkyChick", "Common"), pet("ThunderOwl", "Rare"), pet("CosmicLion", "Legendary")],
}
want = sys.argv[2:] or list(CASES)
rep = {}
print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(2)
    for case in want:
        pl = {"FinalS": 2000, "ZoneId": 4, "RolledPets": CASES[case], "NewIndexIds": [p["SpeciesId"] for p in CASES[case]],
              "Breakthrough": None, "Rewards": {"Stardust": 1234, "WingPower": 56}}
        # one client call starts the reveal and waits for its last mark, so the MCP round trip does not blur the times
        raw = studio.run(LP + "p:SetAttribute('QARevealMarks', '') p:SetAttribute('QAReveal', '') task.wait(0.2) "
                         f"p:SetAttribute('QAReveal', '{json.dumps(pl)}') local t = os.clock() "
                         "while os.clock() - t < 45 do local m = p:GetAttribute('QARevealMarks') "
                         "if type(m) == 'string' and string.find(m, 'continue=', 1, true) then break end task.wait(0.1) end "
                         "return tostring(p:GetAttribute('QARevealMarks'))", "Client").strip().splitlines()[-1]
        rep[case] = {k: float(v) for k, v in re.findall(r"(\w+)=(-?[\d.]+)", raw)}
        print(case, raw, flush=True)
        time.sleep(5)  # the direct seam restores the character and cleans up
    con = studio.call("get_console_output", {})
    errs = [x for x in con.splitlines() if re.search(r"error|Stack Begin|attempt to", x, re.I) and "TeamCreate" not in x]
    rep["_errors"] = [re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x) for x in errs[-10:]]
    print("errors", len(errs), rep["_errors"][:5])
finally:
    (OUT / f"{TAG}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
