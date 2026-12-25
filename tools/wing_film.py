"""Films every pair of wings at 60 frames a second, a clip a pair: he stands (the camera goes round him), then runs, turns, jumps and
walks (the fixed walk of tools/wing_shots.py). For the owner to look at, 2026-12-25 ("make our wings more animated").
Coordinator only, starts and stops Play:
    python tools/studio_lock.py main -- python tools/wing_film.py [tiers, all] [folder = qa/progress/wings]"""
import json, pathlib, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, clip_recorder as C  # noqa: E401,E402

a = sys.argv[1:]
ROOT = pathlib.Path(__file__).resolve().parents[1]
TIERS = [int(v) for v in a[0].split(",")] if a else list(range(1, 13))
OUT = pathlib.Path(a[1]) if len(a) > 1 else ROOT / "qa" / "progress" / "wings"
sys.argv = [sys.argv[0], str(OUT)]
import wing_shots as W  # noqa: E402
STAND = 11
ROUND = W.ts.LP + f"""local RS, cam, root, t0 = game:GetService('RunService'), workspace.CurrentCamera, p.Character.HumanoidRootPart, os.clock()
RS:BindToRenderStep('WingLife', 3000, function()
  local a = root.Orientation.Y / 57.3 + math.pi + 0.5 + (os.clock() - t0) * 0.42
  cam.CFrame = CFrame.lookAt(root.Position + Vector3.new(math.sin(a) * 15, 3.5, math.cos(a) * 15), root.Position + Vector3.new(0, 1.4, 0))
end)
task.wait({STAND}) RS:UnbindFromRenderStep('WingLife') return 1"""


def main():
    names = json.loads("[" + studio.run("local o = {} for _, w in require(game:GetService('ReplicatedStorage').Config.WingsConfig).List do table.insert(o, '\"' .. w.Name .. '\"') end return table.concat(o, ',')", "Edit").strip().splitlines()[-1].strip() + "]")
    studio.run(f"{W.SS}:SetAttribute('TestOldSave', {studio.lstr(json.dumps(W.SAVE))}) return 1", "Edit")
    studio.run(C.DEVICE, "Edit")
    studio.call("start_stop_play", {"is_start": True})
    rec, wanted = C.Recorder(OUT.with_suffix(".mkv")), []
    try:
        for _ in range(25):
            if studio.run(W.ts.LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(1.5)
        time.sleep(8)
        t0 = rec.start()
        for t in TIERS:
            studio.run(W.HERE.replace("0, 6, -26", "-21, 6, -32"), "Server")  # open ground
            W.wear(t)
            time.sleep(1)  # the film runs a little behind the clock
            t1 = time.time() - t0
            studio.run(ROUND, "Client")
            r = studio.run(W.WALK, "Client").strip().splitlines()[-1].strip('"')
            wanted.append((t1, time.time() - t0, f"Wings {t} {names[t - 1]}"))
            print(t, names[t - 1], "tips, studs a frame: largest step, largest and mean change:", r, flush=True)
        print("errors", [x[:200] for x in studio.call("get_console_output", {}).splitlines() if W.ts.ERR.search(x)][:8])
    finally:
        rec.stop()
        studio.call("start_stop_play", {"is_start": False})
        studio.run(f"{W.SS}:SetAttribute('TestOldSave', nil) game:GetService('StudioDeviceSimulatorService'):SetDeviceAsync('hd_1080') return 1", "Edit")
    print(len(C.cut(rec.raw, 0, wanted, OUT)), "clips in", OUT)


if __name__ == "__main__":
    main()
