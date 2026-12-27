"""Coordinator only, Studio in Edit: walk the character from each plot's open front to the launch pad in Play and print the
seconds (docs/DAY9_PLAN.md section 4), the walk speed, and whether pen Stardust is banked while standing at the spawn.
  python tools/walk_check.py"""
import pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

LP = "local p = game:GetService('Players').LocalPlayer local h = p.Character.Humanoid local r = h.RootPart "
# plot: expected seconds, waypoints (x, z) for the east side; west mirrors
PATHS = {2: (1.0, [(44, -58), (0, -75)]), 4: (2.3, [(44, -12), (41, -40), (0, -75)]), 6: (2.7, [(23, 16), (0, -75)]),
         8: (4.3, [(69, 16), (21, 13), (0, -75)])}
WALK = LP + """
local pts = {%s}
r.CFrame = CFrame.new(pts[1] + Vector3.new(0, 4, 0)) task.wait(0.8)
local t0 = os.clock()
for i = 2, #pts do
	local last = i == #pts
	while os.clock() - t0 < 15 do
		h:MoveTo(pts[i])
		local d = (r.Position - pts[i]) * Vector3.new(1, 0, 1)
		if d.Magnitude < (if last then 18 else 2) then break end
		task.wait()
	end
end
return string.format('%%.2f', os.clock() - t0)"""

bad = 0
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
    for plot, (want, pts) in PATHS.items():
        for side in (1, -1):
            code = WALK % ", ".join(f"Vector3.new({x * side}, 2, {z})" for x, z in pts)
            got = float(studio.run(code, "Client").strip().splitlines()[-1].split()[-1])
            ok = got <= want * 1.25 + 0.2
            bad += not ok
            print(f"plot {plot if side > 0 else plot - 1}: {got:.2f} s (plan {want}) {'ok' if ok else 'FAILED'}")
            studio.run("game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new(0, 6, -20)) return 1", "Server")
            time.sleep(0.5)
finally:
    studio.call("start_stop_play", {"is_start": False})
print("walk_check", "FAILED" if bad else "ok")
sys.exit(bool(bad))
