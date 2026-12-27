--!strict
-- WarpLaunch (owner, 2026-12-25: "how do we speed it up so that when users reach like zone 14 they dont spend 1 min getting there"):
-- the way over the sections he knows, to just before the one his wings reach (FlightServer picks the place, LuckMath.WarpStart).
-- FlightClient calls Step every frame while State.Run.WarpTo is set. He really flies there, so the gates he knows and the
-- section strip of the HUD rush past; nothing is caught or hit on the way, and he arrives at his own speed. A tick for every
-- section, higher each time, and speed lines in its colour (Impact leaves them out with Reduced Motion). No flashes: up to
-- fifteen sections pass in two seconds. With Reduced Motion they do not pass at all: the clouds close (UI/CloudCover), and he is there when they open.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig")) :: any
local LuckMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LuckMath")) :: any
local Impact = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("Impact")) :: any
local CloudCover = require(script.Parent.Parent:WaitForChild("UI"):WaitForChild("CloudCover")) :: any

local WarpLaunch = {}

-- how far along the way at u = 0..1 of its time: it starts and ends at m, the flight's own speed as a share of the way
function WarpLaunch.Along(u: number, m: number): number
	return (3 - 2 * u) * u * u + m * (u - 3 * u * u + 2 * u * u * u)
end

-- the corridor distance this frame, and whether he is there
function WarpLaunch.Step(State: any, r: any, s: number, dt: number): (number, boolean)
	if State.Settings.ReducedMotion == true then
		if not r.WarpCalm then
			r.WarpCalm = "closing"
			State.PlaySfx("LaunchWhoosh", { Pitch = 0.8 })
			task.spawn(function() -- by itself: a run that ends in between must not leave them shut
				CloudCover.Close(0.5)
				r.WarpCalm = "shut"
				task.wait(0.4) -- the new sky and the first clouds of the section come in
				CloudCover.Open(0.7)
			end)
		end
		return if r.WarpCalm == "shut" then math.max(s, r.WarpTo) else s, r.WarpCalm == "shut"
	end
	if not r.WarpFrom then
		r.WarpFrom, r.WarpU, r.WarpZone = s, 0, ZonesConfig.ZoneAt(s)
		State.PlaySfx("LaunchWhoosh", { Pitch = 0.8 })
		State.Signals.FovPunch:Fire(104, LuckMath.WARP_SECONDS)
		Impact.Lines(1, ZonesConfig.List[r.WarpZone].Colors.Accent)
	end
	local way = r.WarpTo - r.WarpFrom
	r.WarpU = math.min(1, r.WarpU + dt / LuckMath.WARP_SECONDS)
	if way <= 0 or r.WarpU >= 1 then
		State.PlaySfx("DiveWhoosh", { Volume = 0.5, Pitch = 1.3 })
		return math.max(s, r.WarpTo), true
	end
	local at = r.WarpFrom + way * WarpLaunch.Along(r.WarpU, math.min(1, r.MaxSpeed * LuckMath.WARP_SECONDS / way))
	local z = ZonesConfig.ZoneAt(at)
	if z ~= r.WarpZone then
		r.WarpZone = z
		State.PlaySfx("TimingTick", { Pitch = 0.8 + 0.07 * z })
		Impact.Lines(1, ZonesConfig.List[z].Colors.Accent)
	end
	return at, false
end

return WarpLaunch
