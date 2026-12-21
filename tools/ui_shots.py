"""Coordinator only (starts and stops Play itself). Pictures of any HUD state or window, and every error it raised:
  python tools/ui_shots.py <out folder under qa/> [--dev pc_16x9,phone_20x9] [--wing 3:5000:250000] [--luau file.luau] step ...
step = <Screen>[@<scroll 0..1>]        open the window (Shop, Wings, Pets, Index, Daily, Settings, Odds), scroll its first list
     | banner:<Species>:<Size>:<Mut>:<oneIn>[:own]   send that RareDrop from the server
     | offer:<Wing|Level|Train>       hold that offer card up
     | toast:<kind>:<text>             a toast
     | summary:<boosts|plain|break>    the rewards card with that content (QASummary seam)
     | hud                             nothing open
     | server:<file> / client:<file>   run that luau file there and print what it returns (no picture)
--old = start from an old save (TestOldSave seam), so no intro flight. --wing = TestWing seam, --luau = a file run on the server first (fill a profile)."""
import argparse, json, os, pathlib, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E401

ROOT = pathlib.Path(__file__).resolve().parents[1]
LP = "local p = game:GetService('Players').LocalPlayer "
SP = "local p = game:GetService('Players'):GetPlayers()[1] "


def attr(name, v):
    studio.run(LP + f"p:SetAttribute('{name}', {v}) return 1", "Client")


def do(step):
    kind, _, rest = step.partition(":")
    if kind == "banner":
        f = rest.split(":")
        uid = "p.UserId" if f[-1] == "own" else "-5"
        studio.run(SP + "local N = game:GetService('ReplicatedStorage').Remotes.Notify local D = require(game:GetService('ReplicatedStorage').Config.PetsConfig) "
                   f"N:FireClient(p, 'RareDrop', {{ UserId = {uid}, PlayerName = {'p.DisplayName' if f[-1] == 'own' else repr('SkyFan')}, SpeciesId = '{f[0]}', "
                   f"Rarity = D.Get('{f[0]}').Rarity, SizeTier = '{f[1]}', MutMod = '{f[2]}', OneIn = {f[3]} }}) return 1", "Server")
        time.sleep(1.6)
    elif kind == "offer":
        attr("QAOffer", f"'{rest}'")
        time.sleep(1.6)
    elif kind == "summary":
        attr("QASummary", f"'{rest}'")
        time.sleep(1.4)
    elif kind in ("server", "client"):
        print(step, "->", studio.run(pathlib.Path(rest).read_text(encoding="utf-8"), kind.capitalize())[-400:])
        time.sleep(1.2)
        return False
    elif kind == "toast":
        k, _, text = rest.partition(":")
        text = text.replace("_", " ")
        studio.run(SP + f"game:GetService('ReplicatedStorage').Remotes.Notify:FireClient(p, '{k}', {{ Text = {text!r} }}) return 1", "Server")
        time.sleep(0.2)
        return False
    elif kind != "hud":
        name, _, at = step.partition("@")
        attr("QAOpenScreen", f"'{name}'")
        time.sleep(2.6)
        if at:
            studio.run(LP + "local s = p.PlayerGui.Screens:FindFirstChildWhichIsA('ScrollingFrame', true) "
                       f"s.CanvasPosition = Vector2.new(0, (s.AbsoluteCanvasSize.Y - s.AbsoluteWindowSize.Y) * {at}) return 1", "Client")
            time.sleep(0.6)
    return True


def undo(step):
    if step.startswith("offer"):
        attr("QAOffer", "nil")
    elif step.startswith("summary"):
        attr("QASummary", "''")
    elif step.startswith("banner"):
        time.sleep(4.5)
    elif not step.startswith(("hud", "server:", "client:")):
        attr("QAOpenScreen", "''")
    time.sleep(0.8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("steps", nargs="+")
    ap.add_argument("--dev", default="pc_16x9")
    ap.add_argument("--wing")
    ap.add_argument("--luau")
    ap.add_argument("--old", action="store_true")
    a = ap.parse_args()
    out = ROOT / "qa" / a.out
    out.mkdir(parents=True, exist_ok=True)
    shots = []
    if a.old:
        old = {"WingPower": 100000, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 400000, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6}
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(old))}) return 1", "Edit")
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
    try:
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        time.sleep(3)
        if a.wing:
            studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{a.wing}') return 1", "Server")
        # off the launch pad: standing on it puts the HUD in launch mode, which hides banners and offer cards
        studio.run(SP + "p.Character:PivotTo(CFrame.new(60, 6, -60)) return 1", "Server")
        if a.luau:
            print(studio.run(pathlib.Path(a.luau).read_text(encoding="utf-8"), "Server")[-300:])
        time.sleep(1.5)
        for label, dev, w, h in ui_sweep.DEVICES:
            if label not in a.dev.split(","):
                continue
            if label != "pc_16x9" or a.dev != "pc_16x9":
                ui_sweep.set_device(dev, w, h, "Client")
                time.sleep(1.5)
            for i, step in enumerate(a.steps):
                if do(step):
                    f = out / f"{label}_{i:02d}_{step.split(':')[0].replace('@', '_')}.png"
                    os.environ["STUDIO_SHOT"] = str(f)
                    studio.call("screen_capture", {"capture_id": f.stem})
                    shots.append(f)
                    undo(step)
        log = studio.run("local out = {} for _, e in game:GetService('LogService'):GetLogHistory() do if e.messageType == Enum.MessageType.MessageError "
                         "or e.messageType == Enum.MessageType.MessageWarning then table.insert(out, string.sub(e.message, 1, 260)) end end "
                         "return #out .. ' warnings and errors\\n' .. table.concat(out, '\\n', math.max(1, #out - 25))", "Client")
        print("LOG", log[-5000:])
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
        if a.old:
            print(studio.run("local S = game:GetService('ServerStorage') S:SetAttribute('TestOldSave', nil) return 'seed ' .. tostring(S:GetAttribute('TestOldSave'))", "Edit")[-20:])
    for f in shots:
        print(f.relative_to(ROOT), f.exists())


if __name__ == "__main__":
    main()
