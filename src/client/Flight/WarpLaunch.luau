--!strict
-- WarpLaunch (owner, 2026-12-25: "how do we speed it up so that when users reach like zone 14 they dont spend 1 min getting there"):
-- the way over the sections he knows, to just before the one his wings reach (FlightServer picks the place, LuckMath.WarpStart).
-- FlightClient calls Step every frame while State.Run.WarpTo is set, and Guard on every other flight. Since 2026-12-27 (owner: "your going so fast the map begins to
-- load slowly so theres a ... moment where everything is blank ... making it a cutscene and spawning you there") he does not rush past
-- the sections any more: he dives into the clouds (UI/CloudCover), which take on the light of one section after another, a tick for
-- each, higher every time; meanwhile he is set down at the goal, and they open on it as soon as it is whole (Flight/SectionReady).
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local ZonesConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("ZonesConfig")) :: any
local Flight = script.Parent :: any
local CloudCover = require(Flight.Parent:WaitForChild("UI"):WaitForChild("CloudCover")) :: any
local SectionReady = require(Flight:WaitForChild("SectionReady")) :: any

local WarpLaunch = {}

-- seconds: the clouds close; the lights of the sections, at most LIGHTS of them; the longest wait for a slow line (FlightServer
-- wants him there ARRIVE_BY = 10 s after the launch, the takeoff's 3.5 included); they open
local CLOSE, LIGHT, LIGHTS, MOST, OPEN = 0.45, 0.18, 6, 5, 0.7

local function clouds(State: any, r: any, from: number, to: number)
	CloudCover.Close(CLOSE)
	r.Warp = "shut"
	local t0 = os.clock()
	local n = math.clamp(to - from, 1, LIGHTS)
	for i = 1, n do
		local zone = math.round(from + (to - from) * i / n)
		CloudCover.Look(ZonesConfig.List[zone].Colors.Accent)
		State.PlaySfx("TimingTick", { Pitch = 0.8 + 0.07 * zone })
		task.wait(LIGHT)
	end
	local goal = math.min(to + 1, #ZonesConfig.List) -- he comes out just before its gate and sees into it
	while not (SectionReady.Is(to) and SectionReady.Is(goal)) and os.clock() - t0 < MOST do
		task.wait()
	end
	r.Warp = "there"
	State.PlaySfx("DiveWhoosh", { Volume = 0.5, Pitch = 1.3 })
	CloudCover.Open(OPEN)
	CloudCover.Look()
end

-- the corridor distance this frame, and whether he is there
function WarpLaunch.Step(State: any, r: any, s: number, dt: number): (number, boolean)
	if not r.Warp then
		r.Warp = "closing"
		State.PlaySfx("LaunchWhoosh", { Pitch = 0.8 })
		task.spawn(clouds, State, r, ZonesConfig.ZoneAt(s), ZonesConfig.ZoneAt(r.WarpTo)) -- by itself: a run that ends in between must not leave them shut
	end
	return if r.Warp == "closing" then s + r.MaxSpeed * dt else math.max(s, r.WarpTo), r.Warp == "there"
end

-- A flight on his own wings (owner, 2026-12-28: "if your speed becomes fast enough the map doesnt load in time ... it could be visual or
-- hardware"): the sections his wings reach are fetched while he stands in the hub, but a slow phone may not be done when he is there. Then
-- the clouds close before the section comes into sight and open as soon as it is whole. Asked once for each section; section 1 is seen from the hub.
local SIGHT, SOON, BLIND = 350, 1, 3 -- studs and seconds before its gate; seconds the clouds stay shut at most
function WarpLaunch.Guard(State: any, r: any, s: number)
	local zone = ZonesConfig.ZoneAt(s + math.max(SIGHT, SOON * r.MaxSpeed))
	if zone < 2 or zone == r.Asked then
		return
	end
	r.Asked = zone
	if SectionReady.Is(zone) or CloudCover.Covered() then
		return
	end
	task.spawn(function()
		State.PlaySfx("LaunchWhoosh", { Pitch = 0.8 })
		CloudCover.Look(ZonesConfig.List[zone].Colors.Accent)
		CloudCover.Close(CLOSE)
		local t0 = os.clock()
		while State.Run == r and not SectionReady.Is(r.Asked) and os.clock() - t0 < BLIND do
			task.wait()
		end
		CloudCover.Open(OPEN)
		CloudCover.Look()
	end)
end

return WarpLaunch
