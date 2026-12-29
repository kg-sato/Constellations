"""Clips of a folding pair of wings in the game (60 frames a second): on the ground from behind and from the side, a whole flight from the player's camera
and one from beside him, and the ground with Reduced Motion. Then what the wings cost. Starts and stops Play.
    python tools/studio_lock.py <name> -- python tools/fold_clips.py [tier = 7] [folder = qa/progress/fold] [parts: ground,flight,calm,cost]
    python tools/studio_lock.py <name> -- python tools/fold_clips.py all qa/progress/fold8 [1,5,6]      two clips of every pair (or of these) for the review page: "T05 ground", "T05 flight"."""
import json, pathlib, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, clip_recorder as C, flight_feel_lib as fl  # noqa: E401,E402

a = sys.argv[1:]
TIER = int(a[0]) if a and a[0] != "all" else 7
PAIRS = [int(x) for x in (a[2].split(",") if len(a) > 2 else range(1, 17))] if a and a[0] == "all" else []
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = pathlib.Path(a[1]) if len(a) > 1 else ROOT / "qa" / "progress" / "fold"
PARTS = [] if PAIRS else (a[2] if len(a) > 2 else "ground,flight,calm,cost").split(",")
SS, LP = "game:GetService('ServerStorage')", fl.LP
SAVE = {"WingPower": 900000, "WingTier": 12, "EquippedWingTier": TIER, "Stardust": 100, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6, "BestZone": 6}
# where the lens is: behind him as the game's own camera, or beside him
LENS = LP + """local RS, cam = game:GetService('RunService'), workspace.CurrentCamera
RS:UnbindFromRenderStep('FoldLens')
local view, dir = '%s', nil
if view == 'game' then return 1 end
RS:BindToRenderStep('FoldLens', 3000, function(dt)
  local root = p.Character and p.Character:FindFirstChild('HumanoidRootPart')
  if not root then return end
  local look = root.CFrame.LookVector * Vector3.new(1, 0, 1)
  look = if look.Magnitude > 0.1 then look.Unit else Vector3.zAxis
  dir = if dir then dir:Lerp(look, 1 - math.exp(-5 * dt)) else look
  local side = dir:Cross(Vector3.yAxis)
  local eye = if view == 'behind' then -dir * 15 + Vector3.new(0, 4.5, 0) elseif view == 'air' then side * 19 - dir * 5 + Vector3.new(0, 3, 0) else Vector3.new(1.5, 2.2, 15)
  cam.CFrame = CFrame.lookAt(root.Position + eye, root.Position + Vector3.new(0, if view == 'air' then 0 else 0.6, 0))
end) return 1"""
# what he does on the ground: { seconds, what, x, z }
PLAN = LP + """local RS = game:GetService('RunService')
local hum, n, since, t0 = p.Character.Humanoid, 0, 0, os.clock()
local plan = { %s }
RS:BindToRenderStep('FoldPlan', Enum.RenderPriority.Input.Value + 1, function()
  while n == 0 or plan[n] and os.clock() - t0 - since >= plan[n][1] do
    since += if n == 0 then 0 else plan[n][1]
    n += 1
    hum.Jump = plan[n] ~= nil and plan[n][2] == 'jump'
  end
  local s, u = plan[n] or {}, 2.4 * (os.clock() - t0 - since)
  p:Move(if s[2] == 'circle' then Vector3.new(math.sin(u), 0, -math.cos(u)) else Vector3.new(s[3] or 0, 0, s[4] or 0), false)
end)
while plan[math.max(n, 1)] do RS.Heartbeat:Wait() end
RS:UnbindFromRenderStep('FoldPlan') p:Move(Vector3.zero, false) return 1"""
STAND = "{%g, 'stand'}"
BACK = LP + """local c = p.Character local r, h = c.HumanoidRootPart, c.Humanoid local w = c.ConstellationWings.Root
local function turn(n) local b = c.ConstellationWings:FindFirstChild(n, true) local _, a = b.Transform:ToAxisAngle() return math.deg(a) end
local say = {}
for i = 1, 4 do
  table.insert(say, string.format('%.2f %.2f elbow %.0f hand %.0f f4 %.0f', w.Position.Y - (r.Position.Y - r.Size.Y / 2 - h.HipHeight), -w.CFrame.LookVector.Y, turn('WingR_Fore'), turn('WingR_Hand'), turn('WingR_F4_1')))
  task.wait(0.8)
end
return table.concat(say, ' | ')"""
MOVES = ("{2.4, 'walk', 0.5, 0}, {0.8, 'stand'}, {1.5, 'run', -1, 0}, {1.4, 'run', 1, 0}, {1.4, 'stand'}, {2.6, 'circle'}, {1.2, 'stand'}, {0.05, 'jump'}, {1.9, 'stand'}, "
         "{0.6, 'run', -1, 0}, {0.05, 'jump', -1, 0}, {0.8, 'run', -1, 0}, {1.6, 'stand'}")
HERE = "game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(%g, %g, -32)) return 1"

def main():
    studio.run(f"{SS}:SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
    print(str(studio.sync(["Flight/WingStyles", "Flight/WingRig", "Flight/WingMotion"]))[-300:])
    studio.run(C.DEVICE, "Edit")
    studio.call("start_stop_play", {"is_start": True})
    rec, wanted = C.Recorder(OUT.with_suffix(".mkv")), []
    try:
        fl.ready()
        time.sleep(7)
        studio.run(f"{SS}:SetAttribute('TestWing', '{TIER}:900000') return 1", "Server")
        time.sleep(2)
        t0 = rec.start()

        def clip(title, act):
            t1 = time.time() - t0
            act()
            wanted.append((t1, time.time() - t0, title))
            print(title, "%.1f s" % (time.time() - t0 - t1), flush=True)

        def ground(view, stand, title):
            studio.run(HERE % (-21, 6), "Server")
            time.sleep(1.5)
            studio.run(LENS % view, "Client")
            time.sleep(1)

            def act():
                studio.run(PLAN % (STAND % stand + ", " + MOVES), "Client")
                studio.run(HERE % (-6, 46), "Server")                    # a fall from 40 studs
                time.sleep(4)
            clip(title, act)
            print("standing: back over the soles, its lean (sine), folded share of elbow and fan bones' turn:", studio.run(BACK, "Client").strip().splitlines()[-1], flush=True)
            studio.run(LENS % "game", "Client")

        def flight(view, title):
            studio.run(fl.M1, "Server")
            studio.run(LENS % view, "Client")
            clip(title, lambda: studio.run(LP + "local t = os.clock() while p:GetAttribute('ActiveState') ~= 'Flying' and os.clock() - t < 25 do task.wait() end while p:GetAttribute('ActiveState') == 'Flying' and os.clock() - t < 55 do task.wait() end task.wait(2.5) return 1", "Client"))
            studio.run(LENS % "game", "Client")
            studio.run("game:GetService('Players'):GetPlayers()[1]:LoadCharacter() return 1", "Server")
            time.sleep(4)
        if PAIRS:                                               # no popup before the wings
            studio.run(LP + "game:GetService('RunService'):BindToRenderStep('FoldBare', 3001, function() for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') then g.Enabled = false end end end) return 1", "Client")
        for n in PAIRS:
            studio.run(f"{SS}:SetAttribute('TestWing', '{n}:900000') return 1", "Server")
            time.sleep(1.5)
            studio.run(HERE % (-21, 6), "Server")
            time.sleep(1.5)
            studio.run(LENS % "behind", "Client")
            time.sleep(1)
            clip(f"T{n:02d} ground", lambda: studio.run(PLAN % "{2.2, 'stand'}, {2.4, 'walk', 0.5, 0}, {0.8, 'stand'}, {1.5, 'run', -1, 0}, {1.4, 'run', 1, 0}, {1.6, 'stand'}", "Client"))
            flight("game", f"T{n:02d} flight")
        if "ground" in PARTS:
            ground("behind", 10, "Ground from behind")
            ground("side", 10, "Ground from the side")
        if "flight" in PARTS:
            flight("game", "Flight from the players camera")
            flight("air", "Flight from beside him")
        if "calm" in PARTS:
            studio.run("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { ReducedMotion = true }) task.wait(1.5) return 1", "Client")
            ground("behind", 4, "Reduced Motion on the ground")
            flight("game", "Reduced Motion in flight")
        if "cost" in PARTS:
            print("cost", studio.run((ROOT / "tools" / "gates" / "wing_cost.luau").read_text(encoding="utf-8"), "Client")[-900:])
        import re
        print("errors", [x[:220] for x in studio.call("get_console_output", {}).splitlines() if re.search(r"error|attempt to|Infinite yield|Wing", x)][:10])
    finally:
        rec.stop()
        studio.call("start_stop_play", {"is_start": False})
        studio.run(f"{SS}:SetAttribute('TestOldSave', nil) game:GetService('StudioDeviceSimulatorService'):SetDeviceAsync('hd_1080') return 1", "Edit")
    print(len(C.cut(rec.raw, 0, wanted, OUT)), "clips in", OUT)


if __name__ == "__main__":
    main()
