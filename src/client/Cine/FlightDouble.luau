--!nocheck
-- Cine/FlightDouble (2026-12-22): the flyer in the films' pictures while the real character has to stay where the game needs it (the
-- server credits every stud the character itself moves, so no film may fly it ahead). It is Pets/RevealDouble's copy of the
-- character with its wings, flown by its root, with ribbons of light off its wing tips, a thin warm edge and a lamp on the lens'
-- side, so that the eye finds it against every sky.
--   FlightDouble.Ready()           builds the copy ahead of time (some milliseconds) and keeps it until a film takes it
--   FlightDouble.Take() -> D?      nil without a character. The real one is out of sight from D's first Put to its Swap
--   D.Put(cf, lens?)               its root, every frame before the camera; lens = where the picture is taken from (for the lamp)
--   D.Cut()                        it was just put into another place: the ribbons do not cross the gap
--   D.Rim(k)                       0 = the thin warm edge .. 1 = lit up by a storm, for a place as dark as his clothes
--   D.Swap()                       it is gone and the real character is back
--   D.Body(dt)                     in PreSimulation; FlightFilm calls it for a film whose def.Double is D, and destroys D at the end
--   D.Act D.Mark D.Wings D.Face D.Gaze D.Tremble D.HeadAt D.Model D.Root   as in Pets/RevealDouble; a mark goes on after the Swap
--   FlightDouble.Flyer(p, fwd, roll, lean) -> CFrame   a body in the air along fwd: lean 55 = the game's own flight, 0 = upright
local Players = game:GetService("Players")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Client = script.Parent.Parent
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit"))
local WingRig = require(Client:WaitForChild("Flight"):WaitForChild("WingRig"))
local RevealDouble = require(Client:WaitForChild("Pets"):WaitForChild("RevealDouble"))

local FlightDouble = {}

local V = Vector3.new
local AWAY = CFrame.new(0, 6000, 0) -- where the copy waits: in the world, so that its clothes are fitted before it is needed
local WHITE = Color3.new(1, 1, 1)
local GOLD = Color3.fromRGB(255, 208, 110)
local WARM = Color3.fromRGB(255, 236, 206)
local STORM = Color3.fromRGB(196, 236, 255)

function FlightDouble.Flyer(p, fwd, roll, lean)
	return CFrame.lookAt(p, p + fwd) * CFrame.Angles(0, 0, roll) * CFrame.Angles(-math.rad(lean), 0, 0)
end

-- a ribbon off the tip of each upper wing: the model's own Tip, else opposite the wrist joint, as Flight/WingMotion places its own
local function ribbons(model)
	local list = {}
	local wings = model:FindFirstChild("ConstellationWings")
	for _, d in if wings then wings:GetDescendants() else {} do
		local part = d:IsA("Motor6D") and d.Name == "Seg" and d.Part1
		if part and part:GetAttribute("Seg") == "Outer" and (part:GetAttribute("Layer") or "Top") == "Top" then
			local at = part:GetAttribute("Tip")
			local tip = if at then at * part.Size else -d.C1.Position * 0.9
			local across = if math.abs(tip.Unit.Y) < 0.9 then tip.Unit:Cross(Vector3.yAxis).Unit else Vector3.xAxis
			local a0, a1, t = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Trail")
			t.Name, t.Attachment0, t.Attachment1 = "FilmRibbon", a0, a1
			t.Texture, t.TextureMode, t.FaceCamera = FXKit.T.trail or "", Enum.TextureMode.Stretch, true
			t.Lifetime, t.MinLength, t.MaxLength = 0.6, 0.3, 90
			t.LightEmission, t.LightInfluence = 0.5, 0
			t.Color = FXKit.cs(WHITE, GOLD, GOLD)
			t.Transparency = FXKit.seqT({ 0, 0.05, 0.5, 0.35, 1, 1 })
			t.WidthScale = NumberSequence.new(1.2, 0.3)
			t.Enabled = false
			a0.Parent, a0.Position = WingRig.Hang(part, tip + across * 0.6)
			a1.Parent, a1.Position = WingRig.Hang(part, tip - across * 0.6)
			t.Parent = part
			table.insert(list, t)
		end
	end
	return list
end

local function build(char)
	local hum = char:FindFirstChildOfClass("Humanoid")
	local room = Instance.new("Folder") -- the marks round his head stay in it when he has given way to the real one
	room.Name, room.Parent = "FlightDouble", FlightFilm.Room()
	local D = RevealDouble.New(CFrame.identity, room, FlightFilm.State.Settings.ReducedMotion == true)
	if not (D and hum) then
		room:Destroy()
		return nil
	end
	D.Model.Name = "FlightDouble"
	local up = (if hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + D.Root.Size.Y / 2
	local feet = CFrame.new(0, -up, 0)
	local trails = ribbons(D.Model)
	local edge = Instance.new("Highlight")
	edge.Name, edge.FillTransparency, edge.OutlineTransparency, edge.OutlineColor, edge.DepthMode = "FilmEdge", 1, 0.3, WARM, Enum.HighlightDepthMode.Occluded
	edge.Parent = D.Model
	local lamp, light = Instance.new("Attachment"), Instance.new("PointLight")
	local reach = 13 -- the lamp's, studs
	light.Color, light.Range, light.Brightness, light.Shadows = WARM, reach, 1.3, false
	light.Parent, lamp.Parent = lamp, D.Root
	local real = nil -- what hides with the real character, taken when the double steps in: by then its trails may be on
	local rest, gone = 2, false

	function D.Put(cf, lens)
		if gone then
			return
		end
		real = real or FlightFilm.Cover({ Parts = {}, Fx = {} }, char)
		FlightFilm.Hide(real, true)
		D.At(cf * feet)
		D.Step(0)
		if lens then
			local to = (lens - cf.Position).Unit
			local back = FlightFilm.Behind(cf, to)
			lamp.WorldPosition = cf.Position + to * (4 + 5 * back) + V(0, 2.5, 0)
			light.Range = reach + 6 * back
		end
		if rest > 0 then -- two frames in the new place before the ribbons start again
			rest -= 1
			for _, t in trails do
				t.Enabled = rest == 0
			end
		end
	end
	function D.Rim(k)
		edge.OutlineTransparency, edge.OutlineColor = 0.3 * (1 - k), WARM:Lerp(STORM, k)
		edge.FillTransparency, edge.FillColor = 1 - 0.24 * k, STORM -- a lamp does nothing for black clothes
		light.Brightness, reach = 1.3 + 1.1 * k, 13 + 4 * k
	end
	function D.Cut()
		rest = 2
		for _, t in trails do
			t.Enabled = false
			t:Clear()
		end
	end
	function D.Swap()
		if not gone then
			gone = true
			D.Model:Destroy()
			if real then
				FlightFilm.Hide(real, false)
			end
		end
	end
	function D.Body(dt) -- the joints, and the marks round his head: Put does not know how long a frame is
		D.Pose(dt)
		D.Step(dt)
	end
	function D.Destroy()
		D.Swap()
		room:Destroy()
	end
	D.At(AWAY)
	D.Step(0)
	return D
end

local kept = nil -- { D, Char, Wings, Full }
local function fresh(char)
	return kept ~= nil and kept.Char == char and kept.D.Model.Parent ~= nil and kept.Wings == char:FindFirstChild("ConstellationWings") and kept.Full == Players.LocalPlayer:HasAppearanceLoaded()
end
function FlightDouble.Ready()
	local char = Players.LocalPlayer.Character
	if not char or fresh(char) then
		return
	end
	if kept then
		kept.D.Destroy()
		kept = nil
	end
	local D = build(char)
	if D then
		kept = { D = D, Char = char, Wings = char:FindFirstChild("ConstellationWings"), Full = Players.LocalPlayer:HasAppearanceLoaded() }
	end
end

function FlightDouble.Take()
	FlightDouble.Ready()
	local D = kept and kept.D
	kept = nil
	return D
end

return FlightDouble
