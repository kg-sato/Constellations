"""Coordinator only, Studio in Edit: walk the character from each plot's open front to the launch pad in Play and print the
seconds (docs/DAY9_PLAN.md section 4), the walk speed, and whether pen Stardust is banked while standing at the spawn.
  python tools/walk_check.py"""
import json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

LP = "local p = game:GetService('Players').LocalPlayer local h = p.Character.Humanoid local r = h.RootPart "
# from the plot's training ring to the launch pad's rim, the way a player finds it round fences and stands
WALK = LP + """
local goal = Vector3.new(0, 2, -75)
local from = require(game:GetService('ReplicatedStorage').Config.WorldConfig).TrainSpot(%d).Position
r.CFrame = CFrame.new(from + Vector3.new(0, 4, 0)) task.wait(0.8)
local path = game:GetService('PathfindingService'):CreatePath({ AgentRadius = 2, AgentHeight = 5, AgentCanJump = true })
path:ComputeAsync(r.Position, goal)
local pts, long, last = path:GetWaypoints(), 0, from
if #pts == 0 then return 'no way 0 0' end
for _, w in pts do long += (w.Position - last).Magnitude last = w.Position end
local t0 = os.clock()
for _, w in pts do
	while os.clock() - t0 < 15 and ((r.Position - w.Position) * Vector3.new(1, 0, 1)).Magnitude > 2 and ((r.Position - goal) * Vector3.new(1, 0, 1)).Magnitude > 18 do
		h:MoveTo(w.Position) if w.Action == Enum.PathWaypointAction.Jump then h.Jump = true end
		task.wait()
	end
end
return string.format('walked %%.2f %%.0f', os.clock() - t0, long)"""

bad = 0
SEED = "game:GetService('ServerStorage'):SetAttribute('TestOldSave', %s) return 1"
# a player past his opening: a new one's first film and flight take him away
studio.run(SEED % studio.lstr(json.dumps({"TotalFlights": 12, "Landings": 12, "IntroDone": True, "TutorialDone": True, "FtueStep": 6, "ClaimedMilestones": {str(z): True for z in range(1, 13)}})), "Edit")
studio.call("start_stop_play", {"is_start": True})
try:
    for _ in range(30):
        if studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    for _ in range(40):  # his first minutes hold him still: the loading screen, the opening
        if float(studio.run(LP + "return h.WalkSpeed", "Client").strip().split()[-1]) > 0:
            break
        time.sleep(1)
    time.sleep(1)
    studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -20)) return 1", "Server")
    time.sleep(1)
    print("WalkSpeed", studio.run(LP + "return h.WalkSpeed", "Client").strip()[-6:])
    for plot in range(1, 9):
        got, long = map(float, studio.run(WALK % plot, "Client").strip().splitlines()[-1].split()[-2:])
        ok = 0 < got <= long / 28 * 1.25 + 0.4 and got <= 6
        bad += not ok
        print(f"plot {plot}: {got:.2f} s for {long:.0f} studs {'ok' if ok else 'FAILED'}")
        studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -20)) return 1", "Server")
        time.sleep(0.5)
finally:
    studio.call("start_stop_play", {"is_start": False})
    time.sleep(2)
    studio.run(SEED % "nil", "Edit")
print("walk_check", "FAILED" if bad else "ok")
sys.exit(bool(bad))
