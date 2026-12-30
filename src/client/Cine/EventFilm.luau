--!nocheck
-- Cine/EventFilm (2026-12-22, docs/FILM_PLAN.md row 12): a Major Sky Event comes in over the hub: the Eclipse and Frost in 9 to 10 s, the
-- Solar Flare in 6.7 s and the Zeus Storm in 6 s (2026-12-27, owner: "Make it a big shorter", "Shorter"). This file asks whether there
-- is time and room for a film and measures the place; the Zeus Storm and the Eclipse then have films of their own (Cine/EventStorm,
-- Cine/EventEclipse, 2026-12-23, docs/FILM_VARIETY.md section 4), the Solar Flare's is here: close at his face as the
-- light goes off it; he draws himself together and shoots up past the lens; then from far away
-- through a long lens: he comes up small and dark before the huge sun, a held breath, it hits, and the
-- lens is torn wide open; from ahead and above him, the island under him: the front throws him head over heels and sweeps on over
-- the hub, he catches himself and dives; he comes in out of the depth of the picture to where he stood, and the lens is where
-- the player's own camera was.
-- Each event has a second film, Cine/EventWays (2026-12-24): within a session the two take turns, event by event.
-- What happens in the sky is Flight/EventArrival's; it runs on this film's clock (film.SkyClock), LEAD seconds behind it. A short film
-- leaves out LEAP seconds of its build-up, all at once behind the film's own cut (film.SkyCut): there the sky is simply further on.
-- Flight/EventSky asks for the film first and plays the arrival alone when there is none: in flight, on the training spot,
-- with a window or the chat open, in the air, in a corner without room for the lens, and before the first flight.
-- Measure is also what Cine/FrostIntro starts from.
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local FlightFilm = require(script.Parent:WaitForChild("FlightFilm"))
local Flight = script.Parent.Parent:WaitForChild("Flight")
local FXKit = require(Flight:WaitForChild("FXKit"))
local BodyPose = require(Flight:WaitForChild("BodyPose"))
local EventArrival = require(Flight:WaitForChild("EventArrival"))
local WorldConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorldConfig"))

local EventFilm = {}

local V = Vector3.new
local LEAD = 0.35 -- seconds at his face before the sky begins to change
local LEAP = { Solar = 1.5, Storm = 1.8 }
local BACK, JUMP, OVER = 0.65, 1.05, 1.45 -- the lens backs away from his face; he leaps; the cut to the far lens
local HANG = 0.7 -- seconds before the hit that he hangs still
local ZOOM = 0.3 -- after the hit: the far lens is wide open
-- seconds after the hit: the cut to ahead of him, the front at him, he folds, the cut to the ground, his feet, the end
local AHEAD, FRONT, FOLD, GROUND, DOWN, LAST = 0.75, 1.3, 1.75, 2.15, 2.8, 3.3
-- the pictures of light these films draw with: loaded only as they are drawn, the first bolt of a session is a blur
local LIGHTS = {}
for _, name in { "vfx_bolt_long", "aura_ray", "vfx_glow", "vfx_star4", "vfx_beam_long", "vfx_trail_long" } do
	table.insert(LIGHTS, FXKit.tex(name))
end
local HIGH = 126 -- where he hangs: over the gate and its windmill (their top is at 103)
local WHITE = Color3.new(1, 1, 1)

local RGB = Color3.fromRGB
-- Glow = the light on him; Day = the last daylight on his face; Beats = seconds of the film at which the sky lights him up;
-- Cue = the music. The far lens looks up the valley between the sections' walls, and everything in it stands in one line: Mm, Up =
-- how many degrees over the light's middle he hangs (the rainbow road reaches up to 6 under it), Mid = the same for the middle of the
-- picture. Dusk = the land's light until the hit, New = after it, until he is home. Act = what he does as the sky begins to change (one of
-- BodyPose's reactions): at the glare his hands fly to his head. The lens is close before him: only a reaction that leaves his
-- face free. Eyes = how many degrees his head goes back meanwhile: with his hands at his head it stays level, or the sleeves lie
-- over his eyes
local LOOK = {
	Solar = { Act = "handsOnHead", Eyes = -10, Glow = RGB(255, 190, 96), Day = RGB(255, 238, 208), Beats = { 1.15, 1.55 }, Cue = "CueEpic", Mm = 46, Up = -4.2, Mid = 0.6,
		Dusk = { Brightness = 1.5, OutdoorAmbient = RGB(146, 108, 96), Ambient = RGB(108, 82, 80) }, New = { Brightness = 2.3, OutdoorAmbient = RGB(178, 134, 104), Ambient = RGB(128, 94, 76) } },
}

local function pose(p)
	for k, v in p do
		if k ~= "RootDrop" then
			p[k] = v * math.rad(1)
		end
	end
	return p
end
local POSES = BodyPose.POSES
POSES.eventCrouch = pose({ RootDrop = V(0.26, 0, 0), Waist = V(-34, 0, 0), Neck = V(52, 0, 0), LArm = V(-64, 0, -30), RArm = V(-64, 0, 30), LElbow = V(16, 0, 0), RElbow = V(16, 0, 0),
	LLeg = V(62, 0, -7), RLeg = V(62, 0, 7), LKnee = V(-104, 0, 0), RKnee = V(-104, 0, 0) })
POSES.eventShot = pose({ Waist = V(6, 0, 0), Neck = V(40, 0, 0), LArm = V(-22, 0, -10), RArm = V(168, 0, 8), LElbow = V(6, 0, 0), RElbow = V(5, 0, 0), LLeg = V(-10, 0, -4), RLeg = V(30, 0, 5), LKnee = V(-6, 0, 0), RKnee = V(-58, 0, 0) })
POSES.eventHang = pose({ Waist = V(8, 0, 0), Neck = V(20, 0, 0), LArm = V(-8, 0, -42), RArm = V(-8, 0, 42), LElbow = V(20, 0, 0), RElbow = V(20, 0, 0), LLeg = V(-8, 0, -7), RLeg = V(24, 0, 7), LKnee = V(-14, 0, 0), RKnee = V(-56, 0, 0) })
POSES.eventWide = pose({ Waist = V(16, 0, 0), Neck = V(26, 0, 0), LArm = V(-14, 0, -96), RArm = V(-14, 0, 96), LElbow = V(10, 0, 0), RElbow = V(10, 0, 0), LLeg = V(-16, 0, -10), RLeg = V(8, 0, 10), LKnee = V(-22, 0, 0), RKnee = V(-44, 0, 0) })
POSES.eventBrace = pose({ Waist = V(-14, 0, 0), Neck = V(-16, 0, 6), LArm = V(104, 0, 18), RArm = V(112, 0, -18), LElbow = V(104, 0, 0), RElbow = V(96, 0, 0), LLeg = V(44, 0, -8), RLeg = V(20, 0, 8), LKnee = V(-70, 0, 0), RKnee = V(-50, 0, 0) })
POSES.eventReach = pose({ Waist = V(8, 0, 0), Neck = V(-12, 0, 0), LArm = V(-28, 0, -54), RArm = V(-28, 0, 54), LElbow = V(18, 0, 0), RElbow = V(18, 0, 0), LLeg = V(44, 0, -8), RLeg = V(20, 0, 8), LKnee = V(-34, 0, 0), RKnee = V(-50, 0, 0) })

local function smooth(u)
	u = math.clamp(u, 0, 1)
	return u * u * (3 - 2 * u)
end
local function out(u)
	u = math.clamp(u, 0, 1)
	return 1 - (1 - u) * (1 - u) * (1 - u)
end
local function curve(a, b, c, u)
	return a * ((1 - u) * (1 - u)) + b * (2 * u * (1 - u)) + c * (u * u)
end
local function flat(v, other)
	local f = v * V(1, 0, 1)
	return if f.Magnitude > 0.1 then f.Unit else other
end

-- where the end of a limb is in his root's space as he holds it now (names: its joints from the root on), and that limb's last part
local function tip(rig, names, more)
	local cf, last = CFrame.identity, nil
	for _, kind in names do
		local i = table.find(rig.kinds, kind)
		if i then
			cf, last = cf * rig.c0[i] * rig.motors[i].Transform * rig.c1[i], rig.parts[i]
		end
	end
	return if last then cf * V(0, -last.Size.Y / 2 - more, 0) else Vector3.zero, cf
end

-- his head follows a point in the world: called after the frame's poses; quick = how fast it turns, down / up = how far (degrees), add = on top
local function watcher()
	local now = nil
	return function(rig, at, quick, down, up, add)
		local i, me = table.find(rig.kinds, "Neck"), FlightFilm.Root()
		if not (i and me) then
			return
		end
		local _, trunk = tip(rig, { "Root", "Waist" }, 0)
		local chest = me.CFrame * trunk
		local d = chest:VectorToObjectSpace((at - chest * V(0, 1.4, 0)).Unit)
		local want = V(math.clamp(math.atan2(d.Y, math.max(-d.Z, 0.05)), -math.rad(down), math.rad(up)), math.asin(math.clamp(-d.X, -0.97, 0.97)), 0)
		now = if now then now:Lerp(want, 1 - math.exp(-quick)) else want
		local a = now + (add or Vector3.zero)
		rig.motors[i].Transform = rig.qi[i] * CFrame.Angles(a.X, a.Y, a.Z) * rig.q[i]
	end
end

-- the player stands in the hub with nothing in their hands: no window, no chat, no other scene
local function free(State, char, hum)
	local lp = Players.LocalPlayer
	local auto, loading = lp:GetAttribute("AutoTest"), lp.PlayerGui:FindFirstChild("LoadingScreen")
	return State.FlightState == "Hub" and (lp:GetAttribute("ActiveState") or "Hub") == "Hub" and State.CineBusy == nil and State.DailyDue == nil and FlightFilm.Now() == nil
		and lp:GetAttribute("Training") ~= true and lp:GetAttribute("UIModalOpen") ~= true and lp:GetAttribute("IntroPending") ~= true
		and not (type(auto) == "string" and auto ~= "") and not (loading and loading:FindFirstChild("Root"))
		and UserInputService:GetFocusedTextBox() == nil and not GuiService.MenuIsOpen
		and FlightFilm.Get("CameraController").GetMode() == "Default"
		and hum.Health > 0 and not hum.Sit and hum.FloorMaterial ~= Enum.Material.Air and char:FindFirstChild("Head") ~= nil
end

-- the place of a film in the hub that begins and ends where he stands, for the light from F and its hit at K; nil = not now
function EventFilm.Measure(F, K)
	local State = FlightFilm.State
	local char = Players.LocalPlayer.Character
	local hum = char and char:FindFirstChildOfClass("Humanoid")
	local root = FlightFilm.Root()
	if not (hum and root) or not free(State, char, hum) then
		return nil
	end
	local cam = workspace.CurrentCamera
	local view, lens = cam.CFrame, 12 / math.tan(math.rad(cam.FieldOfView / 2)) -- the player's own camera: the film ends on it
	local P, rest = root.Position, root.CFrame.Rotation
	local eye = P + V(0, 1.5, 0) -- what the player's camera turns round
	local late = cam.Focus.Position - eye
	if late.Magnitude > 8 then -- he was moved this very moment and his camera has not followed yet: the same view, of where he is now
		view -= late
	end
	local tall = hum.HipHeight + root.Size.Y / 2
	local foot = P - V(0, if tall < 1.5 then 3 else tall, 0)
	local rays = RaycastParams.new()
	rays.FilterDescendantsInstances = { char, workspace:FindFirstChild("PetVisuals") }
	rays.RespectCanCollide = true
	local home = CFrame.lookAt(Vector3.zero, flat(view.Position - P, rest.LookVector)) -- he ends facing the lens
	F = F or home.LookVector
	-- the last picture starts where the player's own camera is, only lower, and never so far off or so close that one could not see him
	local back = V(-view.LookVector.X, math.max(-view.LookVector.Y, 0), -view.LookVector.Z).Unit
	local far = math.clamp((view.Position - eye).Magnitude, 10, 18)
	local wall = workspace:Raycast(eye, back * far, rays)
	local low = eye + back * (if wall then math.max(wall.Distance - 0.5, 1) else far)
	low += V(0, math.max(foot.Y + 1.2 - low.Y, -1.6), 0)
	local level = math.abs(foot.Y - WorldConfig.Hub.TopY) < 0.4 -- on the hub's own floor
	local function put(cf) -- the film moves him, not the engine
		local r = FlightFilm.Root()
		hum.PlatformStand = true
		r.CFrame = cf
		r.AssemblyLinearVelocity, r.AssemblyAngularVelocity = Vector3.zero, Vector3.zero
	end
	local function release() -- the end: he stands where he stood, on his own feet, and is the player's again
		State.CineWings = nil
		local r = FlightFilm.Root()
		if r and hum.Parent and hum.Health > 0 then
			r.CFrame = CFrame.new(P) * home
			hum.PlatformStand = false
			hum:ChangeState(Enum.HumanoidStateType.GettingUp)
		end
	end
	local function over(p) -- a place for the lens, never so low over a step or a kerb that a shake puts it inside
		local g = workspace:Raycast(p + V(0, 3, 0), V(0, -5, 0), rays)
		return if g then V(p.X, math.max(p.Y, g.Position.Y + 0.9), p.Z) else p
	end
	-- what stands in the valley before a light in the sky (since the sections have walls and gates, nothing is to be seen of the sun from the hub):
	-- Step() a few models a frame, long before the picture; Hide(on) while the lens looks up there. from = the lens, dir = to the light, wide = degrees left free round it
	local function clear(from, dir, wide)
		local away, todo = { Parts = {}, Fx = {} }, {}
		local painted = workspace:FindFirstChild("HubAmbience") and workspace.HubAmbience:FindFirstChild("SkyInTheGate")
		if painted then -- the painted sky behind the rainbow gate is for eyes on the lawn: from over the gate it is a board before the sun
			FlightFilm.Cover(away, painted)
		end
		local road = workspace:FindFirstChild("SkyCorridor")
		for _, name in { "SectionGates", "FloatingDecor", "StormClouds" } do
			local all = road and road:FindFirstChild(name)
			for _, m in if all then all:GetChildren() else {} do
				for _, q in if m:IsA("Model") then { m } else m:GetChildren() do
					for _, piece in if q.Name == "SectionWalls" then q:GetChildren() else { q } do
						if piece:IsA("Model") then
							table.insert(todo, piece)
						end
					end
				end
			end
		end
		return {
			Step = function()
				for _ = 1, math.min(#todo, 14) do
					local m = table.remove(todo)
					local cf, size = m:GetBoundingBox()
					local d = cf.Position - from
					if d.Magnitude > 1 and math.acos(math.clamp(d.Unit:Dot(dir.Unit), -1, 1)) < math.rad(wide) + math.atan(0.42 * math.max(size.X, size.Y) / d.Magnitude) then
						FlightFilm.Cover(away, m)
					end
				end
			end,
			Hide = function(on)
				FlightFilm.Hide(away, on)
			end,
		}
	end
	return { Clear = clear, State = State, Char = char, View = view, Lens = lens, F = F, P = P, Foot = foot, Tall = P.Y - foot.Y, Rays = rays, Home = home, Low = low, Level = level, K = K,
		Put = put, Land = release, Tip = tip, Watch = watcher(), Over = over }
end

local last = {} -- which of an event's two films this session has seen last: the next one is the other, the first is drawn (no two days begin alike); QAFilmWay = 1 or 2 picks one for a test

-- o: { Id = "Solar" | "Storm" | "Eclipse" }; nil = not now
function EventFilm.Play(o)
	local look = LOOK[o.Id]
	local D = EventArrival.DIR[o.Id] -- to where it happens in the sky
	local F = flat(D, -Vector3.zAxis)
	local R = F:Cross(Vector3.yAxis)
	local leap = LEAP[o.Id] or 0
	local K = LEAD + EventArrival.HIT[o.Id] - leap
	local L = K + LAST
	local place = EventFilm.Measure(F, K)
	if not place then
		return nil
	end
	task.spawn(FXKit.load, LIGHTS)
	local State, view, lens, P, foot, rays, home, low, level, put, release = place.State, place.View, place.Lens, place.P, place.Foot, place.Rays, place.Home, place.Low, place.Level, place.Put, place.Land
	local head = place.Char.Head.Position

	-- room for the lens before him, where nothing solid stands in between, and for him over his head
	if P.Z < WorldConfig.Hub.LaunchPad.Z - 12 or workspace:Raycast(head, V(0, 46, 0), rays) then -- under the gate or a roof
		return nil
	end
	local side, room = F, 0
	for _, a in { 0, 28, -28, 56, -56, 90, -90, 130, -130 } do
		local dir = CFrame.Angles(0, math.rad(a), 0) * F
		local hit = workspace:Raycast(head, dir * 13, rays)
		local d = if hit then hit.Distance - 1 else 12
		if d > room + 0.5 then
			side, room = dir, d
		end
		if d >= 12 then
			break
		end
	end
	if room < 6 then
		return nil
	end
	local function clocked(film)
		film.SkyClock = function() -- EventArrival's second; nil once the film is over
			return if FlightFilm.Now() == film then film.T - LEAD + (if film.T >= (film.SkyCut or 0) then leap else 0) else nil
		end
		film.SkyLeap = leap
		return film
	end
	local way = if last[o.Id] then 3 - last[o.Id] else math.random(2)
	if RunService:IsStudio() then
		way = Players.LocalPlayer:GetAttribute("QAFilmWay") or way
	end
	if way == 2 then -- looked up at each play: is it missing, broken or without the lawn it needs, the first film plays
		local ok, film = pcall(function()
			local ways = script.Parent:FindFirstChild("EventWays")
			local second = ways and require(ways)[o.Id]
			return second and second(place)
		end)
		if ok and film then
			last[o.Id] = 2
			return clocked(film)
		elseif not ok then
			warn("[EventFilm] EventWays." .. o.Id .. ": " .. tostring(film))
			local left = FlightFilm.Room():FindFirstChild("EventWays")
			if left then
				left:Destroy()
			end
		end
	end
	local own = script.Parent:FindFirstChild("Event" .. o.Id)
	if own then
		local film = require(own).Play(place)
		if not film then
			return nil
		end
		last[o.Id] = 1
		return clocked(film)
	end

	local film = nil
	local facing = CFrame.lookAt(Vector3.zero, F)
	local H = V(math.clamp(P.X * 0.75, -60, 60), HIGH, -58 + math.clamp((P.Z + 31) * 0.25, -12, 20)) -- each player at a place of their own
	local function reach(from, way, far) -- how far it is free that way, up to `far`
		local hit = workspace:Raycast(from, way * far, rays)
		return if hit then math.max(hit.Distance - 4, 0) else far
	end
	local BEND = V(P.X, HIGH * 0.72, P.Z):Lerp(V(H.X, HIGH * 0.72, H.Z), 0.25)
	local function hang(t) -- up from the ground and in the air until he folds
		if t < JUMP then
			return P
		end
		local u = math.clamp((t - JUMP) / (K - HANG - JUMP), 0, 1)
		local back = 2.5 * out((t - K) / 0.5) + 26 * out((t - K - FRONT) / 0.75)
		return curve(P, BEND, H, 1 - (1 - u) ^ 2.2) + V(0, 0.7 * math.sin((t - JUMP) * 2.1) * smooth(u) - back / 2.4, 0) - F * back
	end
	local TOP = hang(K + FOLD)
	local deep = (flat(view.LookVector, F) * 42 + V(0, 46, 0)) -- he comes home out of the depth of the player's own picture
	local TURN = P + deep.Unit * reach(P + V(0, 3, 0), deep.Unit, deep.Magnitude)
	local function hero(t)
		return if t < K + FOLD then hang(t) else curve(TOP, TURN, P, smooth((t - K - FOLD) / (DOWN - FOLD)))
	end
	local function stance(t) -- how his body is turned
		if t < K + FOLD then
			local tilt = -14 * smooth((t - JUMP) / 0.2) * (1 - smooth((t - JUMP - 0.7) / 0.7)) -- leaning into the climb
				+ 8 * smooth((t - K + HANG) / 0.5) + 12 * out((t - K) / 0.15) * (1 - smooth((t - K - 0.2) / 0.7))
				+ 360 * smooth((t - K - FRONT) / (FOLD - FRONT)) -- head over heels
			return facing * CFrame.Angles(math.rad(tilt), 0, 0)
		end
		local a, b = hero(t - 0.02), hero(t + 0.02)
		local way = if (b - a).Magnitude > 0.05 then (b - a).Unit else -Vector3.yAxis
		local dive = CFrame.lookAt(Vector3.zero, way, home.LookVector + V(0, 0.4, 0)) * CFrame.Angles(math.rad(-55), 0, 0)
		return (facing * CFrame.Angles(math.rad(8), 0, 0)):Lerp(dive, smooth((t - K - FOLD) / 0.34)):Lerp(home, smooth((t - K - DOWN + 0.32) / 0.28))
	end

	------------------------------------------------------------------------------------------------ the lens

	-- 1: close at his face, low; it backs away as he draws himself together, and turns up after him
	local function faceEye()
		local t = film.T
		local u = smooth((t - BACK) / 0.4)
		local far = 4.7 - 0.35 * math.min(t, 1)
		return head + side * (far + (room - far) * u) + V(0, -0.55 + (foot.Y + 1.1 - head.Y + 0.55) * u, 0)
	end
	local function faceLook()
		local t = film.T
		return head:Lerp(P, smooth((t - BACK - 0.05) / 0.35)):Lerp(hero(t), smooth((t - JUMP - 0.03) / 0.2))
	end
	-- 2: far behind and below him, on the line from the light through him, as he comes up into the picture; it creeps up on him
	local seat, mid = EventArrival.Aim(D, 0, look.Up), EventArrival.Aim(D, 0, look.Mid)
	local STAND = H + V(0, 1, 0) - seat * reach(H, -seat, 104)
	local valley = place.Clear(STAND, D, 13)
	local function farEye()
		return STAND + D * (7 * (film.T - OVER))
	end
	local function farLook()
		return farEye() + mid * 100
	end
	-- 3: before and above him, the island under him; as the front throws him the lens goes up and back
	local NEAR = hang(K + AHEAD) + F * 9 + V(0, 10, 0) + R * 3.5
	local function aheadEye()
		local t = film.T
		return NEAR - F * (1.5 * (t - K - AHEAD)) + (F * 5 + V(0, 30, 0) + R * 8) * smooth((t - K - FRONT + 0.02) / 0.8) + (hero(t) - TOP) * (0.4 * smooth((t - K - FOLD) / 0.3))
	end
	local function aheadLook()
		local t = film.T
		return hero(t) - V(0, 1.5, 0) * (1 - smooth((t - K - FRONT) / 0.4))
	end
	-- 4: where the player's own camera stands: he comes down out of the new sky
	local function homeLook()
		local t = film.T
		return (hero(t) + V(0, 1, 0)):Lerp(view.Position + view.LookVector * 12, smooth((t - K - DOWN + 0.1) / (LAST - DOWN)))
	end

	local shots = {
		{ At = 0, Cam = faceEye, Look = faceLook, Mm = { 37, 40 }, Hand = 0.3, Ease = "Linear" },
		{ At = BACK, Cam = faceEye, Look = faceLook, Mm = { 40, 21 }, Hand = 0.3, Ease = "InOut" },
		{ At = JUMP, Cam = faceEye, Look = faceLook, Mm = { 21, 46 }, Hand = 0.3, Ease = "In" },
		{ At = OVER, Cam = farEye, Look = farLook, Mm = { look.Mm * 0.9, look.Mm }, Hand = 0.12, Ease = "Linear" },
		{ At = K, Cam = farEye, Look = farLook, Mm = { look.Mm, 23 }, Hand = 0.5, Ease = "Out" },
		{ At = K + ZOOM, Cam = farEye, Look = farLook, Mm = { 23, 21 }, Hand = 0.35, Ease = "Linear" },
		{ At = K + AHEAD, Cam = aheadEye, Look = aheadLook, Mm = { 25, 21 }, Roll = { -5, 4 }, Hand = 0.3, Ease = "Linear" },
		{ At = K + GROUND, Cam = { low, view.Position }, Look = homeLook, Mm = { 24, lens }, Ease = "InOut" },
	}

	------------------------------------------------------------------------------------------------ light, effects, sound

	local lamp = Instance.new("Part")
	lamp.Name, lamp.Size, lamp.Transparency = "EventLight", V(0.2, 0.2, 0.2), 1
	lamp.Anchored, lamp.CanCollide, lamp.CanQuery, lamp.CanTouch = true, false, false, false
	local glow = Instance.new("PointLight")
	glow.Range, glow.Brightness, glow.Color, glow.Shadows = 15, 0, look.Glow, false
	glow.Parent = lamp
	lamp.Parent = FlightFilm.Room()
	local power = 0 -- the last beat still on him

	local cues = {}
	local function cue(at, c)
		c.At = at
		table.insert(cues, c)
	end
	local function wings(at, mode)
		cue(at, { Do = function() State.CineWings = mode end })
	end
	FlightFilm.GroundRing("EventDust", 5, true)
	FlightFilm.Fx("EventBurst", FXKit.layers(FXKit.recipe.ring(6, 40, 0.4, true, 0.3), FXKit.recipe.twinkles(8)))
	-- what the front tears past him, away from the light
	local T = FXKit.T
	local gale = FlightFilm.Fx("EventGale", FXKit.layers(
		if T.feather then { n = 9, spec = { tex = T.feather, life = NumberRange.new(1.2, 2), size = FXKit.seq({ 0.9, 1, 0.7 }, 0.3), alpha = FXKit.fade(0, 0.05, 0.7), color = FXKit.cs(WHITE), speed = NumberRange.new(22, 48),
			drag = 1.6, spread = Vector2.new(24, 24), accel = V(0, -6, 0), light = 0.2, influence = 0.6, spin = NumberRange.new(-160, 160), dir = Enum.NormalId.Back } } else nil))
	gale.part.Size = V(22, 14, 2)
	-- sparks of the sun that rain down behind the front: a bright head, a tail that thins out, and where each strikes the land it bursts
	FlightFilm.Fx("EventSpark", FXKit.layers(FXKit.recipe.embers(7, 20), FXKit.recipe.twinkles(2)))
	local rain, rnd, land = {}, Random.new(8), RaycastParams.new()
	land.FilterDescendantsInstances = rays.FilterDescendantsInstances -- (the hills, too, which nobody can walk on)
	local sky = Instance.new("Folder")
	sky.Name, sky.Parent = "EventSunRain", FlightFilm.Room()
	for i = 1, if FXKit.DeviceScale < 1 then 9 else 17 do
		local over = V(H.X + rnd:NextNumber(-125, 125), 150, H.Z + 50 + rnd:NextNumber(-60, 130))
		local hit = workspace:Raycast(over, V(0, -190, 0), land)
		if hit then
			local p, x = Instance.new("Part"), Instance.new("Beam")
			p.Size, p.Transparency, p.CFrame = V(0.2, 0.2, 0.2), 1, CFrame.new(hit.Position)
			p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.Parent = true, false, false, false, sky
			local a, b = Instance.new("Attachment"), Instance.new("Attachment")
			a.Parent, b.Parent = p, p
			x.Attachment0, x.Attachment1, x.Texture, x.TextureMode, x.TextureSpeed = a, b, T.trail or "", Enum.TextureMode.Stretch, 0
			x.Color, x.Transparency = ColorSequence.new(RGB(255, 246, 206), RGB(255, 140, 40)), FXKit.seqT({ 0, 0, 0.5, 0.3, 1, 1 })
			x.LightEmission, x.LightInfluence, x.Brightness, x.FaceCamera, x.Segments, x.Enabled, x.Parent = 1, 0, 3, true, 1, false, p
			table.insert(rain, { At = K + FRONT - 0.12 + 0.045 * i + rnd:NextNumber(0, 0.05), To = hit.Position, A = a, B = b, X = x, Wide = rnd:NextNumber(4, 6.5), Way = (-D * V(1, 0, 1) + V(rnd:NextNumber(-0.12, 0.12), -1.15, 0)).Unit, Done = false })
		end
	end
	local function shower(t)
		for _, q in rain do
			local left = (q.At + 0.4 - t) * 260 -- studs above the place where it strikes
			q.X.Enabled = t > q.At and left > -34
			if q.X.Enabled then
				local head, tail = math.max(left, 0), left + 34
				q.A.WorldPosition, q.B.WorldPosition = q.To - q.Way * head, q.To - q.Way * tail
				q.X.Width0, q.X.Width1 = q.Wide, 0.15 * q.Wide
				if left <= 0 and not q.Done then
					q.Done = true
					FlightFilm.Emit("EventSpark", CFrame.new(q.To + V(0, 0.6, 0)), look.Glow, 1)
				end
			end
		end
	end
	-- from up there one looks down past the island: the painted sky's clouds are only a blur there, so a real sea of block clouds lies below it
	local below = {}
	for _, q in { { "Sea", 1.6, 0, 420 }, { "Sea", 1.6, -480, 420 }, { "Sea", 1.6, 480, 420 }, { "SeaFar", 4, 0, 1240 }, { "SeaFar", 4, -1200, 1240 }, { "SeaFar", 4, 1200, 1240 } } do
		local p = FlightFilm.Cloud(q[1], q[2], CFrame.new(q[3], if q[1] == "Sea" then -78 else -170, q[4]) * CFrame.Angles(0, math.pi / 2 * (#below % 4), 0), RGB(255, 232, 204)) -- (pale: his sun colours it, and an orange one is rock)
		if p then
			p.Transparency, p.Parent = 1, sky
			table.insert(below, p)
		end
	end
	local jump = if level then FlightFilm.Quake(foot, { 4.4, 7 }, 2.1, 1.2, foot + side * room) else function() end
	local land = if level then FlightFilm.Quake(foot, { 4, 6.4 }, 2, 0.8, view.Position) else function() end

	cue(0.02, { Sfx = look.Cue, Opts = { Land = K, FadeIn = 0.4 } })
	cue(0.3, { Sfx = "ClothRush", Opts = { Volume = 0.45 } })
	wings(0.3, "flare")
	wings(BACK, "charge")
	cue(BACK + 0.05, { Sfx = "WingUnfurl", Opts = { Volume = 0.6 } })
	wings(JUMP, "launch")
	cue(JUMP, { Shake = { 0.9, 0.3 }, Do = function()
		jump()
		FlightFilm.Emit("EventDust", CFrame.lookAt(foot, foot - side) + V(0, 0.6, 0), nil, 1)
		FlightFilm.Emit("EventBurst", CFrame.new(foot + V(0, 0.5, 0)), look.Glow, 1)
		State.PlaySfx("WingFlapBig")
		State.PlaySfx("LaunchThump")
		FlightFilm.Lines(0.7, WHITE)
	end })
	cue(OVER - 0.1, { Sfx = "WhooshBig" })
	cue(OVER + 0.05, { Sfx = "GlideWind", Opts = { For = K - HANG - OVER, FadeOut = 1 } })
	cue(0.3, { Do = function() FlightFilm.Light(look.Dusk, K - 1) end })
	cue(K, { Do = function() FlightFilm.Light(look.New, 0.15) end })
	cue(K + DOWN - 0.15, { Do = function() FlightFilm.Day(0, LAST - DOWN + 0.1) end })
	wings(OVER + 0.2, "fly")
	wings(K - HANG, "hover")
	wings(K, "flare")
	wings(K + FRONT - 0.05, "freefall")
	cue(K + FRONT, { Do = function()
		FlightFilm.Emit("EventGale", CFrame.lookAt(hero(film.T) + F * 12, hero(film.T) + F * 40), look.Glow, 1)
		State.PlaySfx("ClothRush")
		power = 1.6
	end })
	wings(K + FRONT + 0.4, "flare")
	wings(K + FOLD, "launch")
	cue(K + FOLD, { Sfx = "DiveWhoosh" })
	wings(K + FOLD + 0.35, "fly")
	cue(K + GROUND, { Sfx = "WhooshBy" })
	wings(K + DOWN - 0.3, "flare")
	cue(K + DOWN - 0.02, { Shake = { 0.6, 0.25 }, Do = function()
		land()
		FlightFilm.Emit("EventDust", CFrame.lookAt(foot, foot - flat(view.Position - foot, side)) + V(0, 0.6, 0), nil, 0.8)
		State.PlaySfx("LandingBoom", { Volume = 0.6 })
	end })
	wings(K + DOWN + 0.35, nil)
	for i, at in look.Beats do
		cue(at, { Do = function() power = 0.8 + 0.3 * i end })
	end
	cue(K, { Do = function() power = 2 end })

	-- out of the way of the lens: his own pet, which goes round him as he turns, and the plaza's drifting stars
	local away = { Parts = {}, Fx = {} }
	local plaza = workspace:FindFirstChild("HubAmbience")
	if plaza and plaza:FindFirstChild("Motes") then
		FlightFilm.Cover(away, plaza.Motes)
		for _, e in away.Fx do
			e:Clear()
		end
	end
	local vis = workspace:FindFirstChild("PetVisuals")
	for _, m in if vis and vis:FindFirstChild("Followers") then vis.Followers:GetChildren() else {} do
		if m:IsA("Model") and (m:GetPivot().Position - P).Magnitude < 14 and m:GetAttribute("SpeciesId") == Players.LocalPlayer:GetAttribute("EquippedPetSpecies") then
			FlightFilm.Cover(away, m)
			break
		end
	end

	local mix, up = {}, {}
	film = FlightFilm.Play({
		Name = "SkyEvent",
		Mode = "Default",
		Hold = true,
		NoSigns = true,
		Busy = "SkyEvent",
		Skip = L - 0.02,
		Film = { Length = L, Shots = shots, Cues = cues, Slow = {
			{ At = K + 0.04, Speed = 0.3, For = 0.4, In = 0.05, Out = 0.25 },
			{ At = K + FRONT + 0.02, Speed = 0.3, For = 0.3, In = 0.05, Out = 0.25 },
		} },
		Step = function(f, dt)
			local t = f.T
			put(CFrame.new(hero(t)) * stance(t))
			FlightFilm.Hide(away, t < K + DOWN)
			valley.Step()
			valley.Hide(t > OVER and t < K + AHEAD)
			shower(t)
			for _, p in below do
				local clear = if t > K + AHEAD - 0.05 and t < K + GROUND then 0 else 1
				if p.Transparency ~= clear then
					p.Transparency = clear
				end
			end
			power = math.max(0, power - dt * f.Speed * 2.4)
			if t > OVER and t < K + DOWN then
				power = math.max(power, if t > K then 0.55 else 0) -- never lost in the dark on his way
			end
			local day = 2.2 * (1 - smooth((t - 0.4) / 0.7))
			glow.Color = if day > 0.02 then look.Day else look.Glow
			glow.Brightness = day + 4.5 * power
			lamp.CFrame = CFrame.new(hero(t) + (if t < OVER then side * 3.4 else F * 5) + V(0, 2.6, 0))
		end,
		Body = function(f, _dt, rig)
			local t = f.T
			local function go(name, w)
				if w > 0 then
					BodyPose.Apply(rig, BodyPose.Get(name, rig), math.min(w, 1))
				end
			end
			go("stand", 1)
			if t < JUMP then
				if t > 0.15 then -- his eyes go up to it
					up.RootMove = BodyPose.React(look.Act, t - 0.15, BodyPose.Get("stand", rig), mix)
					up.Neck = V(math.rad(look.Eyes) * smooth((t - 0.15) / 0.3), 0, 0)
					BodyPose.Apply(rig, mix, 1, up)
				end
				go("eventCrouch", smooth((t - JUMP + 0.4) / 0.34))
			elseif t < K + FOLD then
				BodyPose.Apply(rig, BodyPose.Mix(BodyPose.Get("eventCrouch", rig), BodyPose.Get("eventShot", rig), out((t - JUMP) / 0.12), mix), 1)
				go("eventHang", smooth((t - K + HANG + 0.25) / 0.5))
				go("eventWide", out((t - K) / 0.16))
				go("eventBrace", smooth((t - K - FRONT + 0.22) / 0.18) * (1 - smooth((t - K - FOLD + 0.24) / 0.22)))
				go("eventCrouch", 0.8 * smooth((t - K - FRONT - 0.08) / 0.2) * (1 - smooth((t - K - FOLD + 0.2) / 0.2)))
			else
				go("flight", 1)
				go("eventWide", 1 - smooth((t - K - FOLD) / 0.25))
				go("eventReach", smooth((t - K - DOWN + 0.34) / 0.26))
				local x = t - K - DOWN
				go("eventCrouch", 0.85 * out((x + 0.04) / 0.1))
				go("stand", smooth((x - 0.16) / 0.4))
			end
			if t < JUMP or t > K + DOWN - 0.05 then
				BodyPose.Ground(rig)
			end
		end,
		Done = function()
			lamp:Destroy()
			sky:Destroy()
			FlightFilm.Hide(away, false)
			valley.Hide(false)
			release()
		end,
	})
	if not film then
		lamp:Destroy()
		sky:Destroy()
		return nil
	end
	last[o.Id] = 1
	film.SkyCut = OVER
	return clocked(film)
end

return EventFilm
