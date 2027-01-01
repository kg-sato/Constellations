"""The warp launch's way (client/Flight/WarpLaunch), flown on this PC without Studio with the functions of the game's own file: for every pair of wings and every start
it begins where he is, never goes back, ends exactly where the server wants him, joins his own speed there, and takes LuckMath.WARP_SECONDS at most, WARP_WAIT more when
the goal never loads, also at 8 frames a second.
    python tools/warp_way_test.py"""
import os, re, subprocess, sys, tempfile  # noqa: E401
import econ_local as E

src = (E.ROOT / "src/client/Flight/WarpLaunch.luau").read_text(encoding="utf-8")
part = lambda a, b: src[src.index(a):src.index(b, src.index(a))]
code = "local LuckMath, ZonesConfig, WingsConfig = require(RS.Shared.LuckMath), require(RS.Config.ZonesConfig), require(RS.Config.WingsConfig)\nlocal WarpLaunch = {}\n" + \
    "local SECONDS, MORE = LuckMath.WARP_SECONDS, LuckMath.WARP_WAIT\n" + re.search(r"local LATE = [\d.]+", src)[0] + "\n" + part("local function placeOf", "-- the corridor distance this frame") + """
local n, longest, late = 0, 0, 0
for tier, w in WingsConfig.List do
	for level = 0, 16, 2 do
		local v, base = LuckMath.FlightBudget(tier, 1, "Good", { WingSize = level, TopSpeed = level, Glide = level }, 0)
		for seen = 1, #ZonesConfig.List do
			local goal = LuckMath.WarpStart(v, base, seen)
			for _, s0 in { 180, 490 } do
				if goal > s0 then
					for _, fps in { 60, 8 } do
						for _, ready in { true, false } do
							local W = plan(s0, goal, v)
							local s, t, speed = s0, 0, 0
							assert(math.abs(placeOf(W.Q0) - s0) < 0.01, "it begins where he is")
							while W.U < 1 do
								local dt = 1 / fps
								t += dt
								local was = s
								s = math.max(s, placeOf(WarpLaunch.Tick(W, dt, ready)))
								assert(placeOf(WarpLaunch.Way(W.U, W.Q0, W.Q1, W.M0, W.M1)) >= was - 0.01, "never back")
								speed = if W.U < 1 then (s - was) / dt else speed -- (the last frame is cut short)
							end
							assert(math.abs(s - goal) < 0.01, "it ends where the server wants him: " .. s .. " " .. goal)
							assert(t <= SECONDS + (if ready then 0 else MORE) + 2 / fps, "too long: " .. t)
							assert(not ready or fps < 60 or speed > 0.5 * v and speed < 2 * v, string.format("tier %d to %d: out at %.0f, his own %.0f", tier, goal, speed, v))
							n += 1
							if ready then longest = math.max(longest, t) else late = math.max(late, t) end
						end
					end
				end
			end
		end
	end
end
print(string.format("WARP WAY PASS %d dashes, the longest %.2f s, %.2f s when the goal never loads", n, longest, late))
"""
f = tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8", newline="\n")
f.write(E.bundle(code))
f.close()
try:
    sys.exit(subprocess.run([str(E.LUAU), "-O2", f.name], creationflags=0x4000).returncode)
finally:
    os.unlink(f.name)
