"""Coordinator only (starts and stops Play). Record staged reveals with Studio's video_capture and cut each clip into a
contact sheet, so the beats can be judged frame by frame (MCP screenshots drift by seconds).
    python tools/reveal_clip.py <tag> [case ...] [dev=<label>] [step=0.4] [size=Normal|Giant|Colossal] [zone=<1-6>]
at: studs along the corridor (and :height, default 0): the fall starts at that stall point, after the world round it
    has streamed in, instead of 400 studs over the hub.
zone: put that section's lighting and sky on first (the Studio-only QASection seam), to judge a reveal in a dark section.
cases: common uncommon rare epic legendary mythic secret multi (default: common legendary secret)
dev: a label from tools/ui_sweep.py DEVICES (default pc_16x9). Clips and sheets land in qa/day4_reveal/ (the clips are
local only: *.mp4 is not committed)."""
import json, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep, review_play  # noqa: E402
import studio_win  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "day4_reveal"
FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
LP = "local p = game:GetService('Players').LocalPlayer "
SCALE = {"Normal": 1, "Massive": 1.75, "Colossal": 2.5}
args = sys.argv[1:]
TAG = args[0] if args else "run"
opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
DEV = opts.get("dev", "pc_16x9")
STEP = float(opts.get("step", 0.4))
SIZE = opts.get("size", "Normal")


ODDS = {"Common": 1.8, "Uncommon": 3.8, "Rare": 8.3, "Epic": 20, "Legendary": 62, "Mythic": 286, "Secret": 2000}


def pet(sp, rar, size="Normal"):
    return {"Uid": "", "SpeciesId": sp, "Rarity": rar, "SizeTier": size, "Scale": SCALE[size], "MutMod": "None", "IsNew": True, "OneIn": ODDS[rar] * {"Normal": 1, "Massive": 8, "Colossal": 50}[size]}


CASES = {
    "common": [pet("SkyChick", "Common", SIZE)],
    "uncommon": [pet("PrismFox", "Uncommon", SIZE)],
    "rare": [pet("CloudPuppy", "Rare", SIZE)],
    "epic": [pet("GalaxyShark", "Epic", SIZE)],
    "legendary": [pet("CosmicLion", "Legendary", SIZE)],
    "mythic": [pet("StormDragon", "Mythic", SIZE)],
    "secret": [pet("NebulaDragon", "Secret", SIZE)],
    "multi": [pet("SkyChick", "Common"), pet("ThunderOwl", "Rare"), pet("CosmicLion", "Legendary", SIZE)],
}
want = [a for a in args[1:] if a in CASES] or ["common", "legendary", "secret"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    studio_win.run("big")  # maximised
    label, dev, w, h = [d for d in ui_sweep.DEVICES if d[0] == DEV][0]
    print("device", ui_sweep.set_device(dev, w, h, "Edit").strip()[-14:])
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
    try:
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(3)
        if "zone" in opts:
            print("zone", studio.run(f"workspace:SetAttribute('QASection', {int(opts['zone'])}) task.wait(1.5) return 'set'", "Client").strip()[-6:])
        if "at" in opts:
            s, oy = (opts["at"] + ":0").split(":")[:2]
            print("at", studio.run("local C = require(game.ReplicatedStorage.Shared.CorridorMath) local lp = game.Players.LocalPlayer "
                                   f"local w = C.worldPos({float(s)}, 0, {float(oy)}) lp:SetAttribute('QARevealAt', w) "
                                   "local r = lp.Character.HumanoidRootPart local t = os.clock() while os.clock() - t < 6 do r.CFrame = CFrame.new(w) "
                                   "r.AssemblyLinearVelocity = Vector3.zero task.wait() end return tostring(w)", "Client").strip()[-40:])
        for case in want:
            pl = {"FinalS": 2000, "ZoneId": int(opts.get("zone", 4)), "RolledPets": CASES[case], "NewIndexIds": [p["SpeciesId"] for p in CASES[case]],
                  "Breakthrough": None, "Rewards": {"Stardust": 1234, "WingPower": 56}}
            review_play.front()
            studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            t0 = time.time()
            raw = studio.run(LP + "p:SetAttribute('QARevealMarks', '') p:SetAttribute('QAReveal', '') task.wait(0.2) "
                             f"p:SetAttribute('QAReveal', '{json.dumps(pl)}') local t = os.clock() "
                             "while os.clock() - t < 26 do local m = p:GetAttribute('QARevealMarks') "
                             "if type(m) == 'string' and string.find(m, 'continue=', 1, true) then break end task.wait(0.1) end "
                             "return tostring(p:GetAttribute('QARevealMarks'))", "Client").strip().splitlines()[-1]
            r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
            m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
            print(case, round(time.time() - t0, 1), "s;", raw, flush=True)
            if not m:
                print("NO VIDEO", r[-300:])
                continue
            clip = OUT / f"{TAG}_{DEV}_{case}.mp4"
            shutil.copyfile(m.group(1).replace("\\\\", "\\"), clip)
            sheet = OUT / f"{TAG}_{DEV}_{case}.jpg"
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(clip), "-vf", f"tpad=stop_mode=clone:stop_duration=30,fps={1 / STEP:.4f},scale=480:-2,tile=6x8",
                            "-frames:v", "1", "-q:v", "4", str(sheet)], check=False)
            print("sheet", sheet, flush=True)
            time.sleep(4)
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if re.search(r"error|Stack Begin|attempt to", x, re.I) and "TeamCreate" not in x]
        print("errors", len(errs), [re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x) for x in errs[-6:]])
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
        time.sleep(2)
        print("device", studio.run('local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("hd_1080") '
                                   'task.wait(1) return tostring(s:GetResolutionAsync())', "Edit").strip()[-12:])


if __name__ == "__main__":
    main()
