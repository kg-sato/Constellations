--!strict
-- Impact (Day 12, owner: reveals and upgrades should feel more dramatic): one call for a big moment. A camera shake and
-- a short FOV punch-in (Signals.CameraShake / FovPunch: CameraController drops both under ReducedMotion, the shake also
-- with the CameraShake setting off) plus radial speed lines that rush in from the screen edges on ScreenGui "ImpactFX"
-- (DisplayOrder 51: over the reveal and scene layers (50), whose flash hid them at 48; they stay in the outer third of
-- the screen and last under half a second; none under ReducedMotion).
--   Hit(power 0..1, color?)    shake + punch-in + lines (at most one every 0.25 s)
--   Lines(power 0..1, color?)  the lines alone (for a scene that shakes the camera itself)
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local Impact = {}

local state: any = nil
local function getState(): any
	if not state then
		local m = script.Parent.Parent:FindFirstChild("ClientState")
		state = if m and m:IsA("ModuleScript") then require(m) :: any else nil
	end
	return state
end

local function reduced(): boolean
	local s = getState()
	return s ~= nil and s.Settings ~= nil and s.Settings.ReducedMotion == true
end

local gui: ScreenGui? = nil
local function overlay(): ScreenGui?
	if gui and gui.Parent then
		return gui
	end
	local lp = Players.LocalPlayer
	local pg = lp and lp:FindFirstChildOfClass("PlayerGui")
	if not pg then
		return nil
	end
	local g = Instance.new("ScreenGui")
	g.Name = "ImpactFX"
	g.ScreenInsets = Enum.ScreenInsets.None -- the streaks are placed by the whole viewport, notch included
	g.ResetOnSpawn = false
	g.DisplayOrder = 51
	g.Parent = pg
	gui = g
	return g
end

-- along a streak (its X axis points out from the screen centre): the inner tip fades to nothing
local FADE = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.55, 0.35), NumberSequenceKeypoint.new(1, 0) })

function Impact.Lines(power: number, color: Color3?)
	if reduced() then
		return
	end
	local g = overlay()
	local cam = workspace.CurrentCamera
	if not g or not cam then
		return
	end
	local vp = cam.ViewportSize
	if vp.X < 10 or vp.Y < 10 then
		return
	end
	local p = math.clamp(power, 0, 1)
	local n = math.floor(18 + 18 * p)
	-- coloured, not white: white streaks vanished on the bright pastel hub and reveal floors (measured in a capture)
	local col = (color or Color3.fromRGB(110, 200, 255)):Lerp(Color3.new(1, 1, 1), 0.12)
	local deep = col:Lerp(Color3.new(0, 0, 0), 0.3)
	local d = 0.35 + 0.2 * p
	local mid = vp / 2
	for i = 1, n do
		local a = (i - 1 + math.random() * 0.7) / n * 2 * math.pi
		local dir = Vector2.new(math.cos(a), math.sin(a))
		-- distance from the centre to the screen edge along dir: each streak crosses the edge, the middle stays clear
		local e = math.min(mid.X / math.max(math.abs(dir.X), 1e-3), mid.Y / math.max(math.abs(dir.Y), 1e-3))
		local len = e * (0.3 + 0.22 * math.random()) * (0.75 + 0.45 * p)
		local r = e * (0.92 + 0.12 * math.random())
		local f = Instance.new("Frame")
		f.Name = "Streak"
		f.AnchorPoint = Vector2.new(0.5, 0.5)
		f.BorderSizePixel = 0
		f.BackgroundColor3 = if i % 3 == 0 then deep else col
		f.BackgroundTransparency = 0
		f.Size = UDim2.fromOffset(len, math.max(3, vp.Y * (0.005 + 0.007 * math.random())))
		local at = mid + dir * r
		f.Position = UDim2.fromOffset(at.X, at.Y)
		f.Rotation = math.deg(a)
		local grad = Instance.new("UIGradient")
		grad.Transparency = FADE
		grad.Parent = f
		f.Parent = g
		local to = mid + dir * (r - e * (0.1 + 0.1 * p))
		TweenService:Create(f, TweenInfo.new(d, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Position = UDim2.fromOffset(to.X, to.Y), BackgroundTransparency = 1 }):Play()
		task.delay(d + 0.05, function()
			f:Destroy()
		end)
	end
end

local last = 0
function Impact.Hit(power: number, color: Color3?)
	local now = os.clock()
	if now - last < 0.25 then
		return
	end
	last = now
	local p = math.clamp(power, 0, 1)
	local s = getState()
	if s and s.Signals then
		s.Signals.CameraShake:Fire(0.35 + 1.25 * p, 0.22 + 0.22 * p)
		local cam = workspace.CurrentCamera
		if cam then
			s.Signals.FovPunch:Fire(cam.FieldOfView - (3 + 6 * p), 0.12)
		end
	end
	Impact.Lines(p, color)
end

return Impact
