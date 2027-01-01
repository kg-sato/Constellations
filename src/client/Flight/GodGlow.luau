--!strict
-- Flight/GodGlow (2026-12-24, docs/FROSTFALL.md): whoever has drunk the OLYMPUS POTION shines softly gold until their next rescue, in
-- the hub and in flight, for every player to see: a warm light on the back with the wings and one on the front, and a few gold motes
-- that rise off them. The server says who: the player attribute GodLuck (how many).
-- The local player's own waits for the gold of Cine/PotionFilm (State.GodLit): the server sets GodLuck before the film begins.
local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")

local FXKit = require((script.Parent :: Instance):WaitForChild("FXKit") :: ModuleScript) :: any

local M = {}

local GOLD = Color3.fromRGB(255, 204, 104)
local LIGHTS = { { At = Vector3.new(0, 1.8, 4.4), Power = 2.6 }, { At = Vector3.new(0, 1, -4.2), Power = 1.5 } } -- behind the wings, before the chest
local WAIT = 0.6 -- seconds after the purchase in which the film has begun, or there is none
local FADE = 0.7

type Glow = { Root: BasePart, Lights: { PointLight }, Motes: ParticleEmitter? }
local glows: { [Player]: Glow } = {}
local since: { [Player]: number } = {}

local function light(root: BasePart): Glow
	local g: Glow = { Root = root, Lights = {}, Motes = nil }
	for _, l in LIGHTS do
		local at, p = Instance.new("Attachment"), Instance.new("PointLight")
		at.Name, at.Position, at.Parent = "GodGlow", l.At, root
		p.Color, p.Range, p.Shadows, p.Brightness, p.Parent = GOLD, 9, false, 0, at
		TweenService:Create(p, TweenInfo.new(FADE), { Brightness = l.Power }):Play()
		table.insert(g.Lights, p)
	end
	if FXKit.T.twinkle then
		g.Motes = FXKit.emitter(root, { name = "GodMotes", tex = FXKit.T.twinkle, book = "loop", rate = 6 * FXKit.DeviceScale, color = FXKit.cs(Color3.fromRGB(255, 240, 190), GOLD),
			life = NumberRange.new(1.2, 2), size = FXKit.seq({ 0.2, 0.7, 0.1 }, 0.35), alpha = FXKit.fade(0.1, 0.2, 0.65), speed = NumberRange.new(1, 2.4), drag = 0.6, accel = Vector3.new(0, 2.2, 0),
			shape = Enum.ParticleEmitterShape.Box, spin = NumberRange.new(-60, 60) })
		if g.Motes then
			g.Motes.Enabled = true
		end
	end
	return g
end

local function dark(g: Glow)
	for _, p in g.Lights do
		TweenService:Create(p, TweenInfo.new(FADE), { Brightness = 0 }):Play()
		task.delay(FADE, function()
			if p.Parent then
				p.Parent:Destroy()
			end
		end)
	end
	local m = g.Motes
	if m then
		m.Enabled = false
		task.delay(2, m.Destroy, m) -- the last ones rise to their end
	end
end

local function rootOf(p: Player, State: any): BasePart? -- who shines now, and on what
	if (tonumber(p:GetAttribute("GodLuck")) or 0) <= 0 then
		since[p] = nil
		return nil
	end
	since[p] = since[p] or os.clock()
	if p == Players.LocalPlayer and not State.GodLit and (State.CineBusy == "Potion" or os.clock() - since[p] < WAIT) then
		return nil
	end
	local r = p.Character and p.Character:FindFirstChild("HumanoidRootPart")
	return if r and r:IsA("BasePart") then r else nil
end

function M.Start(State: any)
	Players.PlayerRemoving:Connect(function(p)
		glows[p], since[p] = nil, nil
	end)
	task.spawn(function()
		while true do
			for _, p in Players:GetPlayers() do
				local root, g = rootOf(p, State), glows[p]
				if g and g.Root ~= root then
					dark(g)
					glows[p] = nil
				end
				if root and not glows[p] then
					glows[p] = light(root)
				end
			end
			task.wait(0.2)
		end
	end)
end

return M
