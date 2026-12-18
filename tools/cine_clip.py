"""Coordinator only (starts and stops Play). Film the Day 12 Cinematics scenes (docs/DAY12_PLAN.md B.10) with Studio's
video_capture and cut each clip into a contact sheet:
    python tools/cine_clip.py <tag> [case ...] [dev=<label>] [step=0.25] [film=0]
cases: pop wings wings6 unbox unbox3 grand merge colossal index index6 (default: pop wings unbox merge index)
film=0 plays the scenes without filming (a quick check: marks and console errors only).
Each case is played through the Studio-only QACine seam on the LocalPlayer, standing in the open hub, and the run waits
for CineState to go back to "". Clips (*.mp4, local only) and sheets land in qa/cine/; marks and errors in qa/cine/<tag>.json."""
import json, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep, review_play  # noqa: E402
import studio_win  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "cine"
FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
LP = "local p = game:GetService('Players').LocalPlayer "
args = sys.argv[1:]
TAG = args[0] if args else "run"
opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
DEV = opts.get("dev", "pc_16x9")
STEP = float(opts.get("step", 0.25))
FILM = opts.get("film", "1") != "0"
SCALE = {"Normal": 1, "Massive": 1.75, "Giant": 1.75, "Colossal": 2.5}


def pet(sp, rar, size="Normal"):
    return {"Uid": "", "SpeciesId": sp, "Rarity": rar, "SizeTier": size, "Scale": SCALE[size], "MutMod": "None", "IsNew": True}


TILES = [{"Icon": "icon_stardust", "Text": "+1.2K", "Color": None}, {"Icon": "icon_overdrive", "Text": "+25% OVERDRIVE", "Color": None}]
CASES = {
    "pop": {"Kind": "Pop", "Data": {"Title": "5 MIN GIFT", "Icon": "icon_gift", "Tiles": TILES}},
    "wings": {"Kind": "Wings", "Data": {"Tier": 3}},
    "wings6": {"Kind": "Wings", "Data": {"Tier": 6}},
    "unbox": {"Kind": "Unbox", "Data": {"Skin": "Gift", "Title": "PLAYTIME GIFT", "Pets": [pet("CloudPuppy", "Rare")], "Tiles": TILES[:1]}},
    "unbox3": {"Kind": "Unbox", "Data": {"Skin": "Gift", "Title": "x3 GIFTS", "Pets": [pet("SkyChick", "Common"), pet("ThunderOwl", "Rare"), pet("CosmicLion", "Legendary")]}},
    "grand": {"Kind": "Unbox", "Data": {"Skin": "Grand", "Title": "DAY 7 GRAND REWARD", "Pets": [pet("CosmicLion", "Legendary")], "Tiles": TILES[:1]}},
    "merge": {"Kind": "Merge", "Data": {"SpeciesId": "SkyChick", "SizeTier": "Massive", "From": "Normal", "MutMod": "None"}},
    "colossal": {"Kind": "Merge", "Data": {"SpeciesId": "NebulaDragon", "SizeTier": "Colossal", "MutMod": "None"}},
    "index": {"Kind": "Index", "Data": {"ZoneId": 1, "Reward": "Pedestal", "Stardust": 1000}},
    "index6": {"Kind": "Index", "Data": {"ZoneId": 6, "Reward": "Speed", "Stardust": 4e7}},
}
for c in CASES.values():  # Color None -> leave out (Cinematics picks the kind's colour)
    for t in c["Data"].get("Tiles", []):
        t.pop("Color", None)
want = [a for a in args[1:] if a in CASES] or ["pop", "wings", "unbox", "merge", "index"]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if FILM:
        studio_win.run("big")
    label, dev, w, h = [d for d in ui_sweep.DEVICES if d[0] == DEV][0]
    print("device", ui_sweep.set_device(dev, w, h, "Edit").strip()[-14:])
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
    report = {"tag": TAG, "dev": DEV, "cases": {}}
    try:
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        # Day 22: Play starts a new save, whose first run (intro flight, fall, rescue) refuses QACine: wait for the hub
        for _ in range(60):
            st = studio.run(LP + "return tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p:GetAttribute('IntroPending')) "
                            ".. '|' .. tostring(p:GetAttribute('CineState'))", "Client").strip().splitlines()[-1:]
            if st and st[0].startswith("Hub|") and "|true" not in st[0]:
                break
            time.sleep(3)
        time.sleep(3)
        # off the launch pad, into the open plaza (ui_shots does the same)
        studio.run("local p = game:GetService('Players'):GetPlayers()[1] p.Character:PivotTo(CFrame.new(60, 6, -60)) return 1", "Server")
        time.sleep(2)
        studio.run(LP + "p:SetAttribute('QACineFresh', true) return 1", "Client")
        for case in want:
            q = json.dumps(CASES[case])
            if FILM:
                review_play.front()
                studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            t0 = time.time()
            raw = studio.run(LP + "p:SetAttribute('QACineMarks', '') p:SetAttribute('QACine', '') task.wait(0.2) "
                             f"p:SetAttribute('QACine', {q!r}) local t = os.clock() local began = false "
                             "while os.clock() - t < 20 do local s = p:GetAttribute('CineState') if s ~= '' and s ~= nil then began = true "
                             "elseif began then break end task.wait(0.05) end task.wait(0.4) "
                             "local cam = workspace.CurrentCamera local h = p.Character and p.Character:FindFirstChildOfClass('Humanoid') "
                             "local rv = workspace:FindFirstChild('PetVisuals') and workspace.PetVisuals:FindFirstChild('Reveal') "
                             "return string.format('began=%s marks=%s cam=%s walk=%s reveal=%d aerial=%s', tostring(began), tostring(p:GetAttribute('QACineMarks')), "
                             "tostring(cam.CameraType), tostring(h and h.WalkSpeed), rv and #rv:GetChildren() or -1, tostring(workspace:FindFirstChild('AerialFX') ~= nil))",
                             "Client").strip().splitlines()[-1]
            secs = round(time.time() - t0, 1)
            print(case, secs, "s;", raw, flush=True)
            report["cases"][case] = {"seconds": secs, "state": raw}
            if FILM:
                r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
                m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
                if not m:
                    print("NO VIDEO", r[-300:])
                else:
                    clip = OUT / f"{TAG}_{DEV}_{case}.mp4"
                    shutil.copyfile(m.group(1).replace("\\\\", "\\"), clip)
                    sheet = OUT / f"{TAG}_{DEV}_{case}.jpg"
                    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(clip), "-vf", f"tpad=stop_mode=clone:stop_duration=30,fps={1 / STEP:.4f},scale=480:-2,tile=5x5",
                                    "-frames:v", "1", "-q:v", "4", str(sheet)], check=False)
                    print("sheet", sheet, flush=True)
            time.sleep(1.5)
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if re.search(r"error|Stack Begin|attempt to|\[Cinematics\]", x, re.I) and "TeamCreate" not in x and "QACine" not in x]
        errs = [re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x) for x in errs]
        report["errors"] = errs[-20:]
        print("errors", len(errs), errs[-8:])
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
        (OUT / f"{TAG}.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
        time.sleep(2)
        print("device", studio.run('local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("hd_1080") '
                                   'task.wait(1) return tostring(s:GetResolutionAsync())', "Edit").strip()[-12:])


if __name__ == "__main__":
    main()
