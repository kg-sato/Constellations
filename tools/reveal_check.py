"""Coordinator: play staged reveals in a Play session through the Studio-only QAReveal seam (CutsceneClient) and
capture frames: Legendary / Mythic / Secret at Normal, Giant and Colossal size, plus one section milestone.
    python tools/reveal_check.py [Legendary Mythic Secret Milestone] [--sizes Normal Giant Colossal]
-> qa/reveal_v2/<case>_<size>_<n>.png and a contact sheet qa/reveal_v2/sheet.jpg; prints the console tail."""
import json, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "reveal_v2"
LP = "local p = game:GetService('Players').LocalPlayer "
PET = {"Legendary": "CosmicLion", "Mythic": "StormDragon", "Secret": "NebulaDragon"}
SCALE = {"Normal": 1, "Massive": 1.75, "Colossal": 2.5}
# capture times (s after start) per case: anticipation, establishing, push-in, climax / crack, after
# (the Legendary set shows for under 2 s: its old 2.8 / 3.9 s frames showed the hub after the cut back)
TIMES = {"Legendary": [0.6, 1.0, 1.4, 1.8], "Mythic": [0.8, 1.8, 3.4, 5.4], "Secret": [0.8, 2.2, 3.6, 4.6, 6.6],
         "Milestone": [1.0, 2.0, 3.2]}


def payload(case, size):
    if case == "Milestone":
        pets = [{"Uid": "qa0", "SpeciesId": "SkyChick", "Rarity": "Common", "SizeTier": "Normal", "Scale": 1,
                 "MutMod": "None", "IsNew": True}]
        bt = {"ZoneId": 3, "Name": "Thunder Spire", "GuaranteedRarityMin": "Rare", "UnlockAutoDelete": True}
    else:
        pets = [{"Uid": "qa1", "SpeciesId": PET[case], "Rarity": case, "SizeTier": size, "Scale": SCALE[size],
                 "MutMod": "None", "IsNew": True}]
        bt = None
    return {"FinalS": 1500, "ZoneId": 3, "RolledPets": pets, "NewIndexIds": [], "Breakthrough": bt,
            "Rewards": {"Stardust": 1234, "WingPower": 56}}


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name})


def main():
    args = sys.argv[1:]
    sizes = args[args.index("--sizes") + 1:] if "--sizes" in args else ["Normal", "Massive", "Colossal"]
    cases = [a for a in (args[:args.index("--sizes")] if "--sizes" in args else args)] or ["Legendary", "Mythic", "Secret", "Milestone"]
    OUT.mkdir(parents=True, exist_ok=True)
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
    names = []
    try:
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(3)
        for case in cases:
            for size in (sizes if case != "Milestone" else ["Normal"]):
                studio.run(LP + "p:SetAttribute('QAReveal', '') return 1", "Client")
                raw = json.dumps(payload(case, size)).replace("'", "\'")
                # deferred: the MCP resets a camera that changed during its own call (Scriptable -> Custom)
                studio.run(LP + f"task.delay(0.3, function() p:SetAttribute('QAReveal', '{raw}') end) return 1", "Client")
                t0 = time.time() + 0.3
                for i, t in enumerate(TIMES[case]):
                    time.sleep(max(0, t0 + t - time.time()))
                    n = f"{case}_{size}_{i}"
                    shot(n)
                    names.append(n)
                # in the hub ActiveState is already "Hub", so the summary ends by itself; let cleanup finish (at least
                # 7.4 s from the start: a case that started sooner was ignored while the last one was still closing)
                time.sleep(max(3.5, t0 + 7.4 - time.time()))
        print("console", studio.call("get_console_output", {})[-1500:])
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
    from PIL import Image
    ims = [Image.open(OUT / f"{n}.png").convert("RGB").resize((480, 270)) for n in names if (OUT / f"{n}.png").exists()]
    cols = 5
    sheet = Image.new("RGB", (480 * cols, 270 * ((len(ims) + cols - 1) // cols)))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * 480, (i // cols) * 270))
    sheet.save(OUT / "sheet.jpg", quality=85)
    print(len(ims), "frames")


if __name__ == "__main__":
    main()
