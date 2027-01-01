--!strict
-- WakeReveal: the landing told as one story. Out of power, the player falls at once (Pets/FallFilm: he and his
-- three pets, all four burning, and the crash; about 4 s, the same at every landing)
-- and stands in the crater before three small storm clouds (Pets/StormClouds). From there the lens leaves him, through the clouds to the pick (Pets/PickStage,
-- 31 December 2026; owner: "Remove the users character from the frame and have the 3 pets as the main attraction"): the three pets as giants in the eye of
-- the storm. Their colours and shapes go slowly from throne to throne, and which pet he gets is the server's draw (owner, 2026-12-27; PetGachaServer.DrawOrder).
-- A tap chooses, the green button under them (or Enter) confirms; until then another one can be tapped (owner, 2027-01-01: "Add a confirmation button
-- for choosing the pet"). The reveal after it is Pets/RevealFilm once that module has its Play; until then it is the clear below (v3-07): the
-- player hops over and swipes the storm away (a tap or swipe anywhere is one swipe, 1.5 s without one swipes by itself): one
-- swipe for a Common, a swipe and a backhand for a Rare, and a held push for an Epic, a third swipe for a Legendary, and now
-- and then a fake-out where the cloud swells and its lightning climbs past the true colour while the player shields, then
-- settles back before the last swipe (never a different final rarity). The freed pet lands in front and its name, odds and
-- size come up one by one.
-- When more than one was saved, all of them stand there together at the end of the first one's film (Pets/AllOfThem).
--
-- THE WAY HOME (2026-12-26, owner: "the post reveal cutscene like the one in the intro shouldnt be longer than 3 seconds to get back"):
-- one flowing move, the same at every landing and by turns told in several ways. Seconds by the clock since the end of the reveal, which is
-- the button he presses under its last picture, PUT IN PEN or CONTINUE (UI/PenOffer; payload.Since):
--   0.00   the cards go; the pet jumps to him (Pets/GreetWays); the server is asked for the way home at once (env.home), so its
--          answer (the trip there and back, 0.1 to 0.3 s, and nothing it waits for itself: FlightServer.returnToHub) hides under the leave
--   0.38   both shoot up, the lens turns up after them
--   0.45   the block clouds close over them (RISE, SHUT)
--   0.83   closed. RevealFilm's set, sky and light go; Run returns; CutsceneClient puts the hub back and starts Cine/HomecomingFilm
--   0.90   the clouds open on the hub: he comes down out of the evening sun (HomecomingFilm has the time line from here on)
--   1.8    he lands before the lens
--   2.95   he has the stick; his pets still come down behind him, the money of the run flies into the HUD
-- After a reveal he has tapped through there is no jump: the clouds close in 0.3 s, and the film at the hub begins
-- that much further in. It makes up for whatever was late, a slow server, a slow device: it ends at 2.95 s and only its last 0.3 s are
-- always shown. If the server has not answered after 2.6 s (CutsceneClient HUB_WAIT) the clouds open all the same. Fast Cutscenes halve it all.
-- The pets he did not pick are gone when he has picked; CALL THEM BACK stands in the hub (payload.BackUntil), and so does the card of
-- a section reached for the first time (both CutsceneClient's).
-- The owner's standard (the Wing Forge's admire sequence): the body acts and looks, the camera follows the acting, the
-- facts come one by one on their beats. Reduce Shakes: no shake, roll or flash.
-- CutsceneClient owns the token, the offer's result, the purchase and the way home: it calls Step(dt) in its render
-- step and Pose() in PreSimulation, and runs Run(), which returns under the full wind wipe (then ReturnToHub).
-- Set space (WakeSets): origin = the crater's floor, -Z away from the camera, +X the clouds' side.
-- 2026-12-25 (owner: "Shorter films"): landing 1 (offer.Landing) plays whole. From the 2nd a click takes the film to the pick, and a
-- click in the clear ends everything up to the hub, without CALL THEM BACK.
-- 2026-12-26 (owner, after Snipe For Animals: short every time, long when he is lucky): pets he knows already get the
-- quick clear (RevealFilm Quick), but for a section's rarest, a Huge one and one with a rare mutation. The pick waits for him, except on Auto-Launch (env.hurry), which takes the rarest one.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = ReplicatedStorage:WaitForChild("Config")
local PetsConfig = require(Config:WaitForChild("PetsConfig") :: ModuleScript) :: any
local ZonesConfig = require(Config:WaitForChild("ZonesConfig") :: ModuleScript) :: any
local LuckMath = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("LuckMath") :: ModuleScript) :: any
local UITheme = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("UI"):WaitForChild("UITheme") :: ModuleScript) :: any
local Client = (script.Parent :: Instance).Parent :: Instance
local BodyPose = require(Client:WaitForChild("Flight"):WaitForChild("BodyPose") :: ModuleScript) :: any
local FXKit = require(Client:WaitForChild("Flight"):WaitForChild("FXKit") :: ModuleScript) :: any
local FilmSpeed = require(Client:WaitForChild("Cine"):WaitForChild("FilmSpeed") :: ModuleScript) :: any
local RescueUI = require(Client:WaitForChild("UI"):WaitForChild("RescueUI") :: ModuleScript) :: any
local CloudCover = require(Client:WaitForChild("UI"):WaitForChild("CloudCover") :: ModuleScript) :: any
local WakeSets = require((script.Parent :: Instance):WaitForChild("WakeSets", 10) :: ModuleScript) :: any
local StormClouds = require((script.Parent :: Instance):WaitForChild("StormClouds", 10) :: ModuleScript) :: any
local RevealBeats = require((script.Parent :: Instance):WaitForChild("RevealBeats", 10) :: ModuleScript) :: any
local SizeBeat = require((script.Parent :: Instance):WaitForChild("SizeBeat", 10) :: ModuleScript) :: any
-- the reveal after the pick, once its module is there and whole
local RevealFilm: any = nil
do
	local ms = (script.Parent :: Instance):FindFirstChild("RevealFilm")
	local ok, mod = pcall(function()
		return if ms and ms:IsA("ModuleScript") then (require(ms) :: any) else nil
	end)
	if ok and type(mod) == "table" and type(mod.Play) == "function" then
		RevealFilm = mod
	elseif not ok then
		warn("[WakeReveal] RevealFilm failed to load: " .. tostring(mod))
	end
end

-- the falls of this session, and has he come into a section he did not know since the last one? Then the clouds close over the fall and the way home; at every
-- other landing, and always round the pick, it is a gust of wind (UI/CloudCover; owner, 2027-01-01: "Too many cloud cutscenes that become repetitive later on")
local STORY = 2
local falls, fresh, listens = 0, false, false

local M = {}

local rad, sin, cos, clamp, PI = math.rad, math.sin, math.cos, math.clamp, math.pi
local UP, WHITE = Vector3.yAxis, Color3.new(1, 1, 1)
local STORM = Color3.fromRGB(120, 134, 178) -- the light on the clouds before and after the pick
-- the boards' lenses (mm) as vertical fields of view
local MM = { [20] = 62, [24] = 53, [28] = 46, [35] = 38, [50] = 27, [65] = 21, [85] = 16 }
local QUICK_SIZE, QUICK_MUT = 4, 6 -- a pet he has already gets the quick reveal under this size (Huge) and a mutation this rare (Shown)
local LEAVE = 0.44 -- seconds from the fall's last picture until the clouds before the pick are shut
local RISE, SHUT = 0.45, 0.38 -- the way home: seconds of the leave before the clouds begin to close, and until they are closed
local LENS42 = 2 * math.deg(math.atan(12 / 42)) -- the boards' push from 35 to 42 mm (a held push, a fake-out)
local VIS = 1 - 2 * 0.09 -- the frame's height between RevealUI's letterbox bars (BAR_H 0.09 top and bottom)
-- the most of the frame's height a freed pet's burst may fill (PetVFX's cover): 2026-12-20, a Legendary landing 9 studs
-- from the two-shot's lens threw its fireball and gold stars across the whole frame for half a second
local COVER = 0.6
-- words only where the scene needs an input (owner, 2026-12-21: no text that explains what is on screen)
local SAY = { clear = "Swipe!" }
local CRACKLE = { 1, 1, 1.2, 1.2, 1.4, 1.4 } -- CloudCrackle's pitch by tier (StormClouds' own)

-- the rarity a tier stands for
local byTier: { [number]: any } = {}
for name, r in PetsConfig.Rarities do
	byTier[r.Tier] = { name = name, r = r }
end
local function rarityOf(tier: number): (string, any)
	local e = byTier[math.floor(tier)] or byTier[1]
	return e.name, e.r
end

local function smooth(x: number): number
	x = clamp(x, 0, 1)
	return x * x * (3 - 2 * x)
end
local function outCubic(x: number): number
	return 1 - (1 - clamp(x, 0, 1)) ^ 3
end
local function outBack(x: number): number -- a little past the goal and back
	x = clamp(x, 0, 1) - 1
	return 1 + 2 * x * x * x + x * x
end
-- the clear by the cleared cloud's tier (boards v3-07a/b/c), seconds from the wind-up: hits = when each swipe starts (a
-- swipe waits for the player's tap or swipe, 1.5 s at most, while the scene's clock holds; it lands 0.14 s later),
-- hold = a held push (Epic, a Legendary without a fake-out, Mythic and up), climb / stall / settle = a fake-out (the cloud
-- swells and its lightning climbs to the next tier's colour, stalls, settles back on the true one before the last swipe),
-- pop = the cloud bursts, freed = the pet lands in front, name, odds (slam = the number lands), size, done = all facts in;
-- lens = the two-shot's push to the pop (fov)
local function planFor(tier: number, fake: boolean, build: number, extra: number): any
	local p: any
	if fake then -- Rare to Legendary, now and then (fakeOut): three swipes round the fake-out (v3-07c)
		p = { hits = { 0.45, 0.9, 3.0 }, climb = 1.35, stall = 2.05, settle = 2.55, pop = 3.14, freed = 3.45, name = 4.15, odds = 4.65,
			slam = 5.1, size = 5.25, done = 5.75, lens = { MM[35], LENS42 } }
	elseif tier >= 5 then -- Legendary and up: a swipe, a backhand, the held push and a third swipe
		p = { hits = { 0.45, 0.9, 1.95 }, hold = 1.35, pop = 2.09, freed = 2.45, name = 3.1, odds = 3.6, slam = 4.05, size = 4.2, done = 4.7,
			lens = { MM[35], LENS42 } }
	elseif tier == 4 then -- Epic: a swipe, a backhand and the held push that bursts it (v3-07b)
		p = { hits = { 0.45, 0.9 }, hold = 1.35, pop = 1.95, freed = 2.35, name = 2.85, odds = 3.35, slam = 3.7, size = 3.85, done = 4.35,
			lens = { MM[35], LENS42 } }
	elseif tier == 3 then -- Rare: a swipe and a backhand
		p = { hits = { 0.45, 0.9 }, pop = 1.04, freed = 1.35, name = 1.85, odds = 2.35, slam = 2.7, size = 2.85, done = 3.35,
			lens = { MM[35], MM[35] } }
	else -- Common, Uncommon: one swipe (v3-07a)
		p = { hits = { 0.45 }, pop = 0.54, freed = 0.75, name = 1.35, odds = 1.85, slam = 2.2, size = 2.35, done = 2.85, lens = { MM[35], MM[35] } }
	end
	if build > 0 then -- Mythic and up: the RevealBeats set piece builds over the count and plays out after it lands
		p.slam = p.odds + math.max(p.slam - p.odds, build)
		p.size = p.slam + math.max(0.25, extra - 0.4)
		p.done = p.slam + math.max(0.65, extra)
	end
	return p
end

-- about one landing in four of Rare to Legendary fakes out, the same for a run every time (Studio: QA_FakeOut forces it)
local function fakeOut(runId: string, tier: number): boolean
	if tier < 3 or tier > 5 then
		return false
	end
	if RunService:IsStudio() then
		local qa = Players.LocalPlayer:GetAttribute("QA_FakeOut")
		if type(qa) == "boolean" then
			return qa
		end
	end
	local h = 0
	for i = 1, #runId do
		h = (h * 31 + string.byte(runId, i)) % 1000003
	end
	return h % 4 == 0
end

export type Pet = { data: any, model: Model, ext: Vector3, len: number, slot: number, rar: any, fly: any?, hidden: boolean }
export type Env = {
	state: any, pvc: any, stage: any, camera: any, fc: any, ui: (string, ...any) -> (), direct: boolean,
	from: Vector3, spot: CFrame, band: () -> (number, number), mark: (string) -> (),
	wait: (seconds: number, stop: any?) -> boolean, -- false = another reveal has taken over
	hold: number, skipped: () -> boolean, clearSkip: () -> (), light: (rarity: any?, seconds: number) -> (),
	-- result = the rescue offer's result once the server has sent it (nil until then); choose sends the pick (slots as
	-- strings); home asks the server for the way back to the hub; auto = the AutoTest flight picks by itself
	result: (runId: string) -> any?, choose: (runId: string, slots: { string }) -> (), home: () -> (), auto: () -> boolean,
	vel: Vector3?, -- how he flew when his stamina ended
}

function M.New(env: Env): any
	local State, set = env.state, env.spot
	local calm = false -- Reduce Shakes leaves the films whole (2027-01-01): CameraController, Cine/Film and the flashes ask for it themselves
	falls += 1
	local story = falls <= STORY or fresh
	fresh = false
	if not listens then
		listens = true
		State.Signals.ZoneEntered:Connect(function(_, new)
			fresh = fresh or new == true
		end)
	end
	-- Studio QA seam (tools/save_shots.py): QATap "skip" is the player's skip, on the client's own clock
	local qaSkipped = false
	if RunService:IsStudio() then
		local skipped, clearSkip = env.skipped, env.clearSkip
		env.skipped = function(): boolean
			return qaSkipped or skipped()
		end
		env.clearSkip = function()
			qaSkipped = false
			clearSkip()
		end
	end
	local char = Players.LocalPlayer.Character :: Model
	local root = char:FindFirstChild("HumanoidRootPart") :: BasePart
	local hum = char:FindFirstChildOfClass("Humanoid")
	local rig = BodyPose.Bind(char)
	local standY = (if hum and hum.RigType == Enum.HumanoidRigType.R15 then hum.HipHeight else 2) + root.Size.Y / 2
	local W: any = { Phase = "cover" }
	local t, total = 0, 0
	local dead = false
	local function at(v: Vector3): Vector3
		return set * v
	end
	local function sfx(key: string, opts: any?)
		State.PlaySfx(key, opts)
	end
	local kZoom, kGlow, kLift, kFlash = {}, {}, {}, {} -- UITheme.animate keeps one running tween per key

	-- cues: things that happen once, when the phase's clock passes their time ----------------------------------------------
	local cues: { { any } } = {}
	local function sortCues()
		table.sort(cues, function(a: { any }, b: { any }): boolean
			return (a[1] :: number) < (b[1] :: number)
		end)
	end
	local function run(list: { { any } })
		cues = table.clone(list)
		sortCues()
	end
	local function cue(when: number, fn: () -> ())
		table.insert(cues, { when, fn })
		sortCues()
	end

	-- the body ---------------------------------------------------------------------------------------------------------------
	local from: any, cur: any, goal: any = {}, table.clone(BodyPose.Get("sputter", rig)), BodyPose.Get("sputter", rig)
	local pT, pDur, pEase = 1, 1, smooth
	local add: any = {}
	local function pose(name: any, seconds: number, ease: ((number) -> number)?) -- one of BodyPose's, or a pose itself (Pets/FallPoses)
		from, goal = table.clone(cur), if type(name) == "table" then name else BodyPose.Get(name, rig)
		pT, pDur, pEase = 0, math.max(seconds, 0.01), if calm then smooth else ease or smooth
	end
	-- where the body is: "hold" as the flight left it, "film" where FallFilm puts it, "ground" kneeling, standing
	-- (standAt = set space, y = the ground under it; turn 0 faces the camera, +Z)
	local mode = "hold"
	local F: any = nil -- FallFilm
	local standAt, lift = Vector3.zero, 0
	local turn, turnFrom, turnTo, turnT, turnDur = 0, 0, 0, 1, 1
	local hopFrom, hopTo, hopAt, hopDur, hopH = Vector3.zero, Vector3.zero, -1, 1, 0
	local blendFrom: CFrame?, blendT, blendDur = nil, 1, 1
	local bodyCF = root.CFrame
	local function setMode(m: string, seconds: number)
		mode = m
		blendFrom, blendT, blendDur = if seconds > 0 then bodyCF else nil, 0, math.max(seconds, 0.01)
	end
	local function turnTowards(a: number, seconds: number)
		turnFrom, turnTo, turnT, turnDur = turn, a, 0, math.max(seconds, 0.01)
	end
	local function faceDir(dx: number, dz: number, seconds: number) -- turn the shortest way to face (dx, dz), set space
		local want = math.atan2(-dx, -dz) - PI
		turnTowards(turn + ((want - turn + PI) % (2 * PI) - PI), seconds)
	end
	local function hop(to: Vector3, seconds: number, h: number)
		hopFrom, hopTo, hopAt, hopDur, hopH = standAt, to, total, seconds, h
		standAt = to
	end
	local function place(to: Vector3, face: Vector3?) -- a cut: the body is there at once
		standAt, hopAt = to, -1
		if face then
			faceDir(face.X - to.X, face.Z - to.Z, 0)
			turn = turnTo
			turnT = turnDur
		end
		setMode("ground", 0)
	end
	-- the moving layers on the pose: the film's wind on the limbs, breath, the head's gaze, the wave
	local waveAt = math.huge
	local gazeFn: (() -> Vector3?)? = nil
	local gY, gP = 0, 0
	local breath = 0 -- breaths taken since the crash
	local filmGaze: (() -> Vector3?)? = nil -- what the head turns to in the film (a world point)
	local function layers()
		table.clear(add)
		local R = rad(1)
		if calm then
			return
		end
		if mode == "film" then
			-- a flutter while gliding, flailing in the blast and the fall; a reach stays readable
			local k = F.Flail
			local a, l = sin(2 * PI * 2.6 * total), sin(2 * PI * 2.1 * total)
			add.LArm = Vector3.new(40 * a, 0, 18 * sin(2 * PI * 1.7 * total)) * R * k
			add.RArm = Vector3.new(-40 * a, 0, -18 * sin(2 * PI * 1.5 * total + 1)) * R * k
			add.LLeg, add.RLeg = Vector3.new(-30 * l * R * k, 0, 0), Vector3.new(30 * l * R * k, 0, 0)
			-- the head turns to a point whatever way the body lies: the neck's own turn takes over from the pose's
			add.Neck = Vector3.new(8 * sin(2 * PI * 1.2 * total), 14 * sin(2 * PI * 0.8 * total), 0) * R * k + Vector3.new(gP, gY, 0)
		elseif mode == "ground" then
			-- after the crash his back, shoulders and head go up and down (2026-12-22, owner: "have more human expression / visuals")
			local k, b = if F then F.Breath else 0, R * sin(2 * PI * breath)
			add.Waist = Vector3.new((1.2 + 8 * k) * b, 0, 0)
			add.Neck = Vector3.new(5 * k * b, 0, 0)
			add.LArm, add.RArm = Vector3.new(0, 0, -5 * k * b), Vector3.new(0, 0, 5 * k * b)
			if total > waveAt then
				add.RElbow = Vector3.new(18 * R * sin(2 * PI * 3 * (total - waveAt)), 0, 0)
			end
			if gY ~= 0 or gP ~= 0 then
				add.Neck = (add.Neck or Vector3.zero) + Vector3.new(gP, 0.7 * gY, 0)
				add.Waist = (add.Waist or Vector3.zero) + Vector3.new(0, 0.3 * gY, 0)
			end
		end
	end
	local function headPos(): Vector3
		local h = char:FindFirstChild("Head")
		return if h and h:IsA("BasePart") then h.Position else bodyCF.Position + UP * 1.5
	end

	-- the picture's own effects, the feathers -------------------------------------------------------------------------------------
	local white: Frame? = nil -- for a flash
	local dof: DepthOfFieldEffect? = nil
	local function effects(on: boolean) -- only this player sees them
		for _, e in { white and white.Parent or false, dof or false } :: { any } do
			if e then
				e:Destroy()
			end
		end
		white, dof = nil, nil
		local cam, pg = workspace.CurrentCamera, Players.LocalPlayer:FindFirstChildOfClass("PlayerGui")
		if on and cam and pg then
			local g, f, d = Instance.new("ScreenGui"), Instance.new("Frame"), Instance.new("DepthOfFieldEffect")
			g.Name, g.DisplayOrder, g.IgnoreGuiInset, g.ScreenInsets, g.ResetOnSpawn = "WakeFlash", 48, true, Enum.ScreenInsets.None, false -- under RevealBars
			f.Name, f.Size, f.BorderSizePixel, f.BackgroundTransparency, f.BackgroundColor3 = "Flash", UDim2.fromScale(1, 1), 0, 1, WHITE
			f.Parent, g.Parent = g, pg
			d.Name, d.Enabled, d.Parent = "WakeDoF", false, cam
			white, dof = f, d
		end
	end
	local feathers: ParticleEmitter? = nil
	local featherHost: Attachment? = nil
	local function shed(n: number)
		if calm or n <= 0 then
			return
		end
		if not feathers then
			local tor = char:FindFirstChild("UpperTorso") or char:FindFirstChild("Torso") or root
			local img = UITheme.asset("vfx_feather")
			if not (tor and img) then
				return
			end
			local col = WHITE
			local wings = char:FindFirstChild("ConstellationWings")
			for _, d in if wings then wings:GetDescendants() else {} do
				if d:IsA("BasePart") and d.Transparency < 0.5 then
					col = d.Color
					break
				end
			end
			local a = Instance.new("Attachment")
			a.Name = "WakeFeathers"
			a.Position = Vector3.new(0, 0.3, 0.6)
			a.Parent = tor
			local e = Instance.new("ParticleEmitter")
			e.Texture = img
			e.Color = ColorSequence.new(col:Lerp(WHITE, 0.35), col)
			e.LightEmission, e.LightInfluence = 0.15, 0.5
			e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 0.4) })
			e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.75, 0.15), NumberSequenceKeypoint.new(1, 1) })
			e.Lifetime, e.Speed = NumberRange.new(1.2, 2), NumberRange.new(5, 11)
			e.SpreadAngle = Vector2.new(75, 75)
			e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-300, 300)
			e.Acceleration, e.Drag = Vector3.new(0, 5, 0), 2.5
			e.Rate = 0
			e.Parent = a
			feathers, featherHost = e, a
		end
		(feathers :: ParticleEmitter):Emit(n)
	end
	-- the crash site, the clouds, the pets ---------------------------------------------------------------------------------------
	local site: any = nil
	local J: any = nil -- StormClouds: the three small clouds of the fall
	local P: any = nil -- PickStage: the pick
	local slots: { any } = {}
	-- the clouds he did not pick: back out of the way as the player walks to the picked one (total)
	local drift: { [number]: { back: number, side: number? } } = {}
	local pets: { Pet } = {}
	local function cloudPlace(i: number): Vector3
		return if J and J.Place[i] then J.Place[i] else Vector3.new(2.2 + 3.8 * (i - 1), 0, 6)
	end
	-- a drifting cloud also leaves the player's line (2026-12-20: in the v6 whisk the one beside the cleared cloud hung
	-- straight behind the player and the freed pet): the clouds left of cloud h go further left, the others a little right
	local function driftSide(s: number, h: number): number
		return if cloudPlace(s).X < cloudPlace(h).X then -4.6 else 1.2
	end
	local function tierOf(i: number): number
		return math.max(1, math.floor(tonumber(slots[i] and slots[i].Tier) or 1))
	end
	local function crackPitch(i: number): number
		return CRACKLE[math.min(tierOf(i), #CRACKLE)] or 1.4
	end
	local function petOf(slot: number): Pet?
		for _, p in pets do
			if p.slot == slot then
				return p
			end
		end
		return nil
	end
	local function feetOf(p: Pet): Vector3
		return p.model:GetPivot().Position
	end
	-- how high a pet's top stands over the set's ground: a flyer hovers over its pivot, so its box, never less than ext.Y
	-- (2026-12-20: the v6 sheets cut a hovering Golden Robin's head at the top edge in the facts and the greeting)
	local function topOf(p: Pet): number
		local ok, cf, size = pcall(function()
			return p.model:GetBoundingBox()
		end)
		local top = if ok then set:PointToObjectSpace(cf.Position).Y + 0.5 * size.Y else 0
		return math.max(p.ext.Y, top + 0.2)
	end
	local function spawnPet(data: any, slot: number, cf: CFrame): Pet?
		if not (env.pvc and type(env.pvc.SpawnAerialPet) == "function") then
			return nil
		end
		data = table.clone(data)
		data.Scale = PetsConfig.BesideScale(data.SpeciesId, tonumber(data.Scale) or 1) -- its true size was RevealFilm's to show
		local ok, m = pcall(env.pvc.SpawnAerialPet, data, cf, 0, { Walk = true, GroundY = set.Y, MinSpan = math.min(3.6, 10 / data.Scale) })
		if not ok or not m then
			warn("[WakeReveal] pet did not spawn: " .. tostring(m))
			return nil
		end
		local _, ext = m:GetBoundingBox()
		local p: Pet = { data = data, model = m, ext = ext, len = math.max(ext.X, ext.Z), slot = slot, hidden = false,
			rar = PetsConfig.Rarities[data.Rarity] or PetsConfig.Rarities.Common }
		table.insert(pets, p)
		return p
	end
	-- a flight: from where the pet is to `goal` (set space, on the ground) over `dur`, `h` studs over the straight line,
	-- spinning `spin` turns; landing = what happens on arrival
	local function flyTo(p: Pet, goal: CFrame, dur: number, h: number, spin: number, landing: (() -> ())?)
		p.fly = { from = p.model:GetPivot(), goal = goal, at = total, dur = math.max(dur, 0.05), h = h, spin = spin, landing = landing }
	end
	local function stepFlights()
		for _, p in pets do
			local f = p.fly
			if not f or p.hidden then
				continue
			end
			local u = clamp((total - f.at) / f.dur, 0, 1)
			local goal = set * f.goal
			local pos = f.from.Position:Lerp(goal.Position, smooth(u)) + UP * (f.h * 4 * u * (1 - u))
			local yaw = (1 - u) * f.spin * 2 * PI
			local fw = goal.LookVector
			local cf = CFrame.lookAt(pos, pos + Vector3.new(fw.X, 0, fw.Z)) * CFrame.Angles(0, yaw, 0)
			env.pvc.MoveRevealPet(p.model, cf, true)
			if u >= 1 then
				p.fly = nil
				env.pvc.MoveRevealPet(p.model, goal, false)
				if f.landing then
					f.landing()
				end
			end
		end
	end

	-- the camera ---------------------------------------------------------------------------------------------------------------
	-- view() -> (CFrame, fov) is this shot; a new one eases over from the last picture over `seconds` (0 = a cut)
	local view: (() -> (CFrame, number))? = nil
	local vFrom: CFrame?, vFov, vT, vDur = nil, 70, 1, 1
	local last: CFrame?, lastFov = nil, 70
	local shakeAmp, shakeAt, shakeFor, shaken, shakeLess = 0, 0, 1, 0, 1 -- shaken: its own clock; where the pictures come slowly it takes short steps and there is less of it (CameraController)
	local frozenUntil = -1 -- hitstop: the picture and the body hold
	local bodyPos = env.from
	local function look(fn: () -> (CFrame, number), seconds: number)
		view = fn
		vFrom = if seconds > 0 and last then last else nil
		vFov, vT, vDur = lastFov, 0, math.max(seconds, 0.01)
	end
	local function shake(amp: number, seconds: number)
		if not FXKit.calm(State) and State.Settings.CameraShake ~= false then
			shakeAmp, shakeAt, shakeFor, shaken = amp, total, seconds, 0
		end
	end
	local function hitstop(seconds: number)
		if not calm then
			frozenUntil = total + seconds
			last = nil -- it holds the next picture: at a cut it held the last one of the shot before (2026-12-23)
		end
	end
	local function flash(strength: number)
		-- its own sheet: RevealUI's flash stops at a phone's safe area and greys the bars
		local f = if FXKit.calm(State) then nil else white
		if f then
			UITheme.animate(kFlash, 0.4, function(u: number)
				f.BackgroundTransparency = 1 - math.min(strength, 0.3) * (1 - u) ^ 2
			end)
		end
	end
	local function drive(): (CFrame, number)
		if total < frozenUntil and last then
			return last, lastFov
		end
		local cf, fov = (view :: any)()
		if vFrom and vT < vDur then
			local u = smooth(vT / vDur)
			cf = vFrom:Lerp(cf, u)
			fov = vFov + (fov - vFov) * u
		end
		local s = total - shakeAt
		if shakeAmp > 0 and s < shakeFor then
			local k = shakeAmp * (1 - s / shakeFor) ^ 2 * shakeLess
			cf *= CFrame.new(0.35 * k * sin(shaken * 47), 0.3 * k * sin(shaken * 39 + 1), 0) * CFrame.Angles(0, 0, rad(1.6) * k * sin(shaken * 31 + 2))
		end
		last, lastFov = cf, fov
		return cf, fov
	end
	local function aspect(): number
		local cam = workspace.CurrentCamera
		local vp = if cam then cam.ViewportSize else Vector2.new(16, 9)
		return if vp.Y > 0 then vp.X / vp.Y else 16 / 9
	end
	-- the slide (studs to the camera's right) that puts the subject at `x` of the screen width from `dist` away
	local function slideFor(dist: number, fov: number, x: number?): number
		return if x and x ~= 0.5 then (0.5 - x) * 2 * dist * math.tan(rad(fov) / 2) * aspect() else 0
	end
	-- a shot from `eye` at `aim` (set space), slid sideways so its subject sits at `x` of the screen width (0.5 = centre)
	local function framed(eye: Vector3, aim: Vector3, fov: number, x: number?): CFrame
		local cf = CFrame.lookAt(eye, aim)
		return set * (cf + cf.RightVector * slideFor((aim - eye).Magnitude, fov, x))
	end

	-- the fall's last picture (v3-06), how the lens leaves it for the pick, and the clear's (v3-07) ----------------------------
	local function shotPick(): (CFrame, number)
		return set * CFrame.lookAt(site.Pick, site.PickAim), site.Fov
	end
	local leftAt = 0
	local function shotLeave(): (CFrame, number) -- up past his shoulder and over him, to where the storm hangs: he is out of the picture before the clouds are shut
		local u = if calm then 0 else ((total - leftAt) / LEAVE) ^ 1.7
		return set * CFrame.lookAt(site.Pick:Lerp(site.Player + Vector3.new(3.4, 13, -7), u), site.PickAim:Lerp(Vector3.new(4, 34, -60), math.min(1.5 * u, 1.2))), site.Fov
	end
	-- the clear's two-shot of cloud i: at chest height, the player left and the cloud right, 9 studs or more from both,
	-- seen from FRONT degrees in front of side on (2026-12-20 fix round: side on, or from behind where a column turned the
	-- camera, the near wing, folded or open, sat between the lens and the player and swung at it on every swipe; from the
	-- front it stays behind them); tall = the freed pet's height (it lands in front, between them) for its head room
	local FRONT = 40
	local zoomFov = MM[35]
	local function clearSpot(i: number): Vector3 -- where the player stands to clear cloud i, 3.6 from it, facing it
		return cloudPlace(i) + Vector3.new(-3.6, 0, 0.3)
	end
	local function twoEye(i: number, tall: number?): (Vector3, Vector3)
		local c, s, turn = cloudPlace(i), clearSpot(i), rad(FRONT)
		local pt = tall or 0
		local mid = (s + c) / 2 + Vector3.new(0, math.max(2.4, 0.5 * standY + 1, 0.5 * pt + 0.3), 0)
		-- the frame's height at the subject (2026-12-20: 9 at least, as the spread wings filled a 7.2 frame in the v6 swipe)
		local h = math.max(9, 1.75 * standY + 1.5, 1.3 * pt + 1.4)
		local d = math.max(10.5, h / VIS / (2 * math.tan(rad(MM[35]) / 2)))
		return mid + Vector3.new(d * math.sin(turn), 0.4, d * math.cos(turn)), mid
	end
	local function shotTwo(i: number, tall: number?): () -> (CFrame, number)
		local eye, mid = twoEye(i, tall)
		return function()
			return framed(eye, mid, zoomFov, 0.42), zoomFov
		end
	end
	-- SizeBeat's grow, close while the copy is small, pulled back as it grows (the old fit)
	local function shotGrow(p: Pet): () -> (CFrame, number)
		return function()
			local f = SizeBeat.Grown()
			local c = set:PointToObjectSpace(feetOf(p)) + UP * (0.5 * p.ext.Y * f)
			local h = (p.ext.Y * 1.15 + 0.6) * f + 1
			local d = h / (2 * math.tan(rad(MM[35]) / 2)) + p.len * 0.3
			return framed(c + Vector3.new(0.4, 0.2, 1).Unit * d, c, MM[35], 0.42), MM[35]
		end
	end
	-- Mythic and up: the pet's shot moved by its RevealBeats keys (`at` = when its odds land)
	local function shotBeat(p: Pet, beat: any, atT: number): () -> (CFrame, number)
		return function()
			local yaw, up, zoom, fov, roll, liftK = RevealBeats.Cam(beat, t - atT, calm)
			local c = set:PointToObjectSpace(feetOf(p)) + UP * ((0.5 + liftK) * p.ext.Y)
			local a = rad(20 + yaw)
			local d = ((p.ext.Y * 1.15 + 0.6) * zoom) / (2 * math.tan(rad(fov) / 2)) + p.len * 0.4
			local eye = c + Vector3.new(sin(a) * cos(rad(up)), sin(rad(up)), cos(a) * cos(rad(up))) * d
			return framed(eye, c, fov, 0.42) * CFrame.Angles(0, 0, if FXKit.calm(State) then 0 else rad(roll)), fov
		end
	end
	local function kitOf(p: Pet): any -- what a RevealBeats set piece needs from the scene
		local def = PetsConfig.ById[p.data.SpeciesId]
		local cols = if def then def.Colors else nil
		local toCam = (if last then last.Position else at(Vector3.new(0, 2, 10))) - feetOf(p)
		return { model = p.model, feet = feetOf(p), toCam = Vector3.new(toCam.X, 0, toCam.Z).Unit, tall = p.ext.Y, len = p.len, calm = calm,
			P = if cols then cols.Primary else p.rar.Color, S = if cols then cols.Secondary else WHITE,
			A = if cols then cols.Accent else p.rar.Color, R = p.rar.Color, stage = env.stage, sfx = sfx, ui = env.ui, pvc = env.pvc }
	end

	local function takeCamera()
		if env.camera and type(env.camera.SetCutsceneShot) == "function" then
			env.camera.SetCutsceneShot({ Focus = env.from, Yaw = 0, Distance = 12, Height = 4, Drive = drive })
		end
	end

	-- the wind wipe (RescueUI.Wipe), eased every frame toward wipeGoal
	local wipe, wipeGoal, wipeRate, spin = 0, 0, 4, 0
	local function wipeTo(goal: number, seconds: number)
		wipeGoal, wipeRate = goal, 1 / math.max(seconds, 0.01)
	end

	-- every frame, before the character and the camera are drawn --------------------------------------------------------------
	local clockCap: number? = nil -- the clear's clock stops here until the server's answer has come
	local gate: number? = nil -- the clear's clock stops here until the next swipe
	local pressureFn: (() -> number)? = nil
	local function airFace(pos: Vector3): CFrame -- a cloud at a world point, turned like the landed ones (StormClouds)
		local fw = set:VectorToWorldSpace(Vector3.new(-0.3, 0, 1))
		return CFrame.lookAt(pos, pos + Vector3.new(fw.X, 0, fw.Z))
	end
	function W.Step(dt: number)
		if dead then
			return
		end
		total += dt
		shakeLess = math.min(1, 1 / math.max(30 * dt, 0.001))
		shaken += dt * shakeLess
		vT += dt
		blendT += dt
		local frozen = total < frozenUntil
		local scene = dt -- the scene's own time: the film's slow motion slows every body with it
		if W.Phase == "film" then
			scene = if frozen then 0 else F.Step(dt)
		elseif F then
			F.Idle(dt)
		end
		breath += scene * (0.3 + 0.55 * (if F then F.Breath else 0))
		local cap = math.min(clockCap or math.huge, gate or math.huge)
		if t + dt > cap then
			t = math.max(t, cap)
		else
			t += dt
		end
		while cues[1] and cues[1][1] <= t do
			local c = table.remove(cues, 1) :: any
			c[2]()
		end
		if not frozen then
			pT = math.min(pDur, pT + scene)
			BodyPose.Mix(from, goal, pEase(pT / pDur), cur)
		end
		local gk = math.min(1, dt * 7)
		local gt = if gazeFn and not calm and mode == "ground" then gazeFn() else nil
		local ft = if filmGaze and mode == "film" then filmGaze() else nil
		if ft then -- as angles of the neck: the point seen from the body, less the pose's own bend
			local d = bodyCF:VectorToObjectSpace(ft - headPos())
			local own = cur.Neck or Vector3.zero
			gY += (clamp(math.atan2(-d.X, -d.Z), -1.15, 1.15) - own.Y - gY) * gk
			gP += (clamp(math.atan2(d.Y, Vector3.new(d.X, 0, d.Z).Magnitude), -0.6, 1.0) - own.X - gP) * gk
		elseif gt then
			local d = gt - Vector3.new(standAt.X, standAt.Y + standY + 1.4, standAt.Z)
			local yaw = (math.atan2(-d.X, -d.Z) - (turn - PI) + PI) % (2 * PI) - PI
			gY += (clamp(yaw, -1.1, 1.1) - gY) * gk
			gP += (clamp(math.atan2(d.Y, Vector3.new(d.X, 0, d.Z).Magnitude), -0.45, 0.45) - gP) * gk
		else
			gY, gP = gY * (1 - gk), gP * (1 - gk)
		end
		layers()
		-- the body
		local cf: CFrame
		if mode == "hold" then
			cf = bodyCF
		elseif mode == "film" then
			cf = F.Body or bodyCF
		else
			turnT = math.min(turnDur, turnT + dt)
			turn = turnFrom + (turnTo - turnFrom) * smooth(turnT / turnDur)
			local o = standAt
			if total >= hopAt and total < hopAt + hopDur then
				local u = (total - hopAt) / hopDur
				o = hopFrom:Lerp(hopTo, smooth(u)) + UP * (hopH * 4 * u * (1 - u))
			end
			cf = set * CFrame.new(o.X, o.Y + standY + lift, o.Z) * CFrame.Angles(0, PI + turn, 0)
		end
		if blendFrom and blendT < blendDur then
			cf = (blendFrom :: CFrame):Lerp(cf, smooth(blendT / blendDur))
		end
		if frozen then
			cf = bodyCF
		end
		bodyCF = cf
		bodyPos = cf.Position
		if env.direct then
			root.CFrame = cf
			root.AssemblyLinearVelocity = Vector3.zero
		else
			env.fc.SetHold(cf)
		end
		if wipe ~= wipeGoal then
			wipe = if wipe < wipeGoal then math.min(wipeGoal, wipe + dt * wipeRate) else math.max(wipeGoal, wipe - dt * wipeRate)
			spin += dt * 4
			RescueUI.Wipe(wipe, spin)
		elseif wipe > 0 then
			spin += dt * 4
			RescueUI.Wipe(wipe, spin)
		end
		if W.Phase == "reveal" then
			return -- the picture, the stage and the pets are RevealFilm's; it steps them itself
		end
		-- the clouds: where the film has them, on their places, taken by the wind
		if J then
			for i = 1, #slots do
				local w = drift[i]
				if w then
					local back = smooth((total - w.back) / 0.8)
					local p = cloudPlace(i) + Vector3.new((0.5 + (w.side or 0)) * back, 1 + 0.4 * back, -3.6 * back)
					J.Air(i, airFace(at(p)) * (if calm then CFrame.new() else CFrame.Angles(0, 0, 0.12 * sin(total * 2.3 + i))))
				end
			end
			if F or not P then -- (in the pick they are out of the world)
				J.Step(scene)
			end
		end
		if P then
			P.Pressure(if pressureFn then pressureFn() else 0)
			P.Step(dt)
		end
		-- the pets: their flights, their heads to the player
		if #pets > 0 or mode == "film" then
			stepFlights()
			local h = headPos()
			for _, p in pets do
				if not p.fly then
					env.pvc.SetRevealLook(p.model, h)
				end
			end
			env.pvc.StepReveal(scene)
		end
		if dof and dof.Enabled and P then
			local d, r, k = P.Focus()
			dof.FocusDistance, dof.InFocusRadius, dof.NearIntensity, dof.FarIntensity = d, r, 0.5 * k, k
		end
		local cam = workspace.CurrentCamera
		if mode == "ground" and W.Phase ~= "film" and cam and site then -- props and clouds between the camera and whoever it looks at step aside
			local seeing = { bodyPos }
			for _, p in pets do
				if not p.hidden then
					table.insert(seeing, feetOf(p) + UP * (0.5 * p.ext.Y))
				end
			end
			local eye = if last then (last :: CFrame).Position else cam.CFrame.Position
			if J then
				J.Clear(eye, seeing, if vT < 0.1 then 1 else dt)
			end
			WakeSets.Clear(eye, seeing, if vT < 0.1 then 1 else dt)
		end
		WakeSets.Step(dt)
		RevealBeats.Step(dt)
		SizeBeat.Step(dt)
		if env.stage then
			env.stage.Step(scene, if mode == "ground" then at(Vector3.new(2, 3, -2)) else bodyPos, if mode == "film" then F.Wind else 0)
		end
	end

	-- the joints: in PreSimulation, after the Animator's own write
	function W.Pose()
		if not dead and rig then
			BodyPose.Apply(rig, cur, smooth(total / 0.2), add)
			if mode == "ground" and lift < 0.05 then
				BodyPose.Ground(rig)
			end
		end
	end

	-- the beats -------------------------------------------------------------------------------------------------------------------
	local payload: any = nil
	local offer: any = nil
	local landing = 1
	local function canSkip(): boolean
		return landing >= 2
	end
	-- 2026-12-25 (owner: "Shorter films"): Auto-Launch flies while he does something else, so it hurries through all of this
	local function hurried(): boolean
		return canSkip() and env.hurry ~= nil and env.hurry()
	end
	local function skips(): boolean -- a tap, or the setting "Skip Pet Reveals"
		return canSkip() and (env.skipped() or State.Settings.AutoSkip == true)
	end
	local function skipSign(on: boolean)
		env.ui("TapSkips", on)
		env.ui("SetSkipVisible", on)
		if not on then
			env.clearSkip()
		end
	end
	-- stamina 0: the fall begins in this very frame, where he was flying; which pets fall with him is not known yet
	local function fall(data: any)
		local run = State.Run
		F = (require((script.Parent :: Instance):WaitForChild("FallFilm") :: ModuleScript) :: any).New({
			env = env, set = set, zone = clamp(math.floor(tonumber(if data then data.ZoneId else run and run.ZoneId) or 1), 1, #ZonesConfig.List),
			from = if env.direct then CFrame.new(env.from) * CFrame.Angles(-rad(55), 0, 0) else bodyCF, vel = env.vel or Vector3.zero,
			pose = pose, sfx = sfx, shake = shake, hitstop = hitstop, flash = flash, shed = shed,
			wings = function(m: string?)
				State.WakePose = m
			end,
			gaze = function(fn: (() -> Vector3?)?)
				if mode == "film" then
					filmGaze = fn
				else
					gazeFn = if fn then function(): Vector3?
						local p = (fn :: any)()
						return if p then set:PointToObjectSpace(p) else nil
					end else nil
				end
			end,
			limb = function(name: string): BasePart?
				local p = char:FindFirstChild(name)
				return if p and p:IsA("BasePart") then p else nil
			end,
			land = function()
				filmGaze = nil
				-- his face to the clouds at once: as he turned to them, his wings went through the first one
				place(site.Player, (site.Clouds[1] + site.Clouds[2] + site.Clouds[3]) / 3)
			end,
		})
	end
	-- the data has come, in the middle of the fall: the crash plain, the clouds of the pick (not formed yet), his three pets. A picture is drawn between two of them: all in one
	-- frame stood still to be seen
	local function prepare(data: any): boolean -- false = another reveal has taken over
		local function breathe(): boolean
			return env.wait(0.01)
		end
		payload = data
		local zoneId = clamp(math.floor(tonumber(data.ZoneId) or 1), 1, #ZonesConfig.List)
		WakeSets.Show(zoneId, set, calm)
		WakeSets.Visible(false)
		site = WakeSets.Site()
		if not breathe() then
			return false
		end
		local o = data.Offer
		if type(o) == "table" and type(o.Slots) == "table" and #o.Slots > 0 and type(o.RunId) == "string" then
			offer = o
			landing = math.max(1, math.floor(tonumber(o.Landing) or 1))
			slots = {}
			for i, s in o.Slots do
				if i <= 3 then
					table.insert(slots, s)
				end
			end
			J = StormClouds.New(set, slots, site.Clouds, calm, sfx, env.pvc, { Size = site.CloudSize, Eye = site.Pick })
			for i = 1, #slots do
				J.Form(i, 0)
			end
			if not breathe() then
				return false
			end
			local open = false -- the Olympus Potion's pet is his: its golden throne shows itself, and the others show theirs
			for _, s in slots do
				open = open or s.God == true
			end
			P = (require((script.Parent :: Instance):WaitForChild("PickStage") :: ModuleScript) :: any).New({ Set = set, Zone = zoneId, Slots = slots, Landmark = WakeSets.Landmark(), Calm = calm, Sfx = sfx, Pvc = env.pvc, Open = open })
		else
			landing = 4 -- no offer (an old save's landing): nothing to pick, the skip sign may show
		end
		if not breathe() then
			return false
		end
		F.Cast({ J = J, slots = slots, site = site, rarityOf = rarityOf, full = landing <= 1 })
		return true
	end

	-- the pet's facts and the clear ----------------------------------------------------------------------------------------------
	local function nameOf(data: any): string
		local def = PetsConfig.ById[data.SpeciesId] or (type(PetsConfig.Get) == "function" and PetsConfig.Get(tostring(data.SpeciesId)))
		return if def then def.Name else tostring(data.SpeciesId)
	end
	local function shownOf(data: any): number?
		local n = tonumber(data.OneIn)
		if not n or data.Guaranteed then
			return nil
		end
		return LuckMath.ShownOneIn(n, data)
	end

	-- the clear's swipes so far (a tap or swipe anywhere: StormClouds' OnHit, or QA's "swipe"); allHits = the
	-- AutoTest or the timeout's own pick: the swipes come by themselves
	local taps = 0
	local allHits = false
	-- builds the clear's cues for hero cloud i (p = its plan), with `also` = other picked clouds that burst with it.
	-- dataOf(slot) = the result's pet for a slot (nil until the result has come: the burst waits for it).
	local heroPet: Pet? = nil
	local function clearCues(i: number, p: any, tier: number, dataOf: (number) -> any?, also: { number }): { { any } }
		local list: { { any } } = {}
		local function put(when: number, fn: () -> ())
			table.insert(list, { when, fn })
		end
		local _, rar = rarityOf(tier)
		local col = rar.Color
		local spot = clearSpot(i)
		local pitch = crackPitch(i)
		put(0, function()
			env.mark("clear")
			zoomFov = p.lens[1]
			look(shotTwo(i), 0)
			place(spot, cloudPlace(i))
			pose("stand", 0.15)
			-- the wings stay folded through the two-shot (2026-12-20: open, the near one reached for the lens and filled
			-- the left fifth of the frame in every wind-up); the arms alone carry the swipes
			State.WakePose = "ride"
			if J then
				J.Strain(i, 0.2)
				J.Show(i, nil, 1)
				J.Swipes(true)
			end
		end)
		put(0.02, function()
			RescueUI.Caption(SAY.clear)
		end)
		put(0.27, function() -- the wind-up: the arms rise, the folded wings rustle
			pose("swipeReady", 0.18, outCubic)
			sfx("WingFlap", { Volume = 0.2, Pitch = 0.9 })
		end)
		for k, when in p.hits do
			local back = k % 2 == 0 -- every second swipe is a backhand
			-- the last swipe's contact is the burst (after a held push too: a Legendary's third swipe)
			local contact = if k == #p.hits and (not p.hold or when > p.hold) then p.pop else when + 0.14
			put(when, function()
				env.mark("swipe" .. k)
				pose(if back then "swipeBack" else "swipe", 0.12, outCubic)
				sfx("Whirl", { Volume = 0.45, Pitch = 1.2 })
			end)
			if contact ~= p.pop then
				put(contact, function()
					if J then
						J.Dent(i, if back then -1 else 1)
						J.Strain(i, 0.35 + 0.25 * k)
					end
					sfx("CloudHit", { Volume = 0.45 + 0.1 * k })
					shake(0.25 + 0.1 * k, 0.25)
				end)
			end
			put(when + 0.15, function()
				pose("swipeFollow", 0.15)
			end)
			if k < #p.hits and not (p.climb and k == 2) and not (p.hold and when + 0.33 >= p.hold) then
				put(when + 0.33, function()
					pose("swipeReady", 0.15)
				end)
			end
		end
		local push = function(from: number, to: number) -- the two-shot pushes in to the pop (35 to 42 mm)
			if calm or p.lens[2] == p.lens[1] then
				return
			end
			local f0 = zoomFov
			UITheme.animate(kZoom, to - from, function(u: number)
				if not dead then
					zoomFov = f0 + (p.lens[2] - f0) * smooth(u)
				end
			end)
		end
		if p.hold then -- the held push: both arms into the cloud, the cloud straining
			put(p.hold, function()
				env.mark("hold")
				pose("push", 0.18, outCubic)
				if J then
					J.Strain(i, 1)
				end
				sfx("Charge", { Volume = 0.4 })
				sfx("CloudCrackle", { Volume = 0.7, Pitch = pitch })
				sfx("Heartbeat", { Volume = 0.5 })
				push(p.hold, p.pop)
			end)
			local nextHit = p.pop
			for _, h in p.hits do
				if h > p.hold then
					nextHit = math.min(nextHit, h)
				end
			end
			put(p.hold + 0.32, function()
				sfx("Heartbeat", { Volume = 0.55 })
			end)
			if nextHit < p.pop then -- a swipe still to come: ready for it
				put(nextHit - 0.18, function()
					pose("swipeReady", 0.15)
				end)
			end
		end
		if p.climb then -- the fake-out (v3-07c): the cloud swells and rises and its lightning climbs past the true colour while
			-- the player shields and steps back; it stalls, and settles back on the true colour before the last swipe
			local _, nxt = rarityOf(tier + 1)
			put(p.climb - 0.11, function()
				pose("shield", 0.15, outCubic)
				hop(spot + (spot - cloudPlace(i)).Unit * 0.6, 0.25, 0.2) -- a step back, away from the cloud
			end)
			put(p.climb, function()
				env.mark("fakeClimb")
				if J then
					J.Lift(i, 1.6)
					J.Strain(i, 1)
				end
				UITheme.animate(kGlow, 0.7, function(u: number)
					if not dead and J then
						J.Show(i, col:Lerp(nxt.Color, smooth(u)), 1)
					end
				end)
				sfx("CloudCrackle", { Volume = 0.75, Pitch = 1 }) -- a roar building
				sfx("Heartbeat", { Volume = 0.55, Pitch = 1.15 })
				push(p.climb, p.pop)
			end)
			put(p.climb + 0.3, function()
				sfx("Charge", { Volume = 0.4 })
			end)
			put(p.climb + 0.35, function()
				sfx("CloudCrackle", { Volume = 0.8, Pitch = 1.5 }) -- its pitch climbing
			end)
			put(p.stall, function()
				env.mark("fakeStall")
				if J then
					J.Strain(i, 0.4)
				end
				sfx("CloudCrackle", { Volume = 0.45, Pitch = 0.7 }) -- sputtering
			end)
			put(p.stall + 0.25, function() -- the shield comes down: a squint, a lean back in
				pose("leanListen", 0.2)
				hop(spot, 0.2, 0.1)
			end)
			put(p.settle, function()
				env.mark("fakeSettle")
				UITheme.animate(kGlow, 0.4, function(u: number)
					if not dead and J then
						J.Show(i, nxt.Color:Lerp(col, smooth(u)), 1)
					end
				end)
				if J then
					J.Lift(i, 0.3)
					J.Strain(i, 0.8)
				end
				sfx("CloudHit", { Volume = 0.7, Pitch = 0.6 }) -- the heavy thump back down
				sfx("CloudCrackle", { Volume = 0.6, Pitch = pitch })
				shake(0.5, 0.3)
			end)
			put(p.settle + 0.27, function()
				pose("swipeReady", 0.15)
			end)
		end
		put(p.pop, function()
			env.mark("pop")
			local power = if tier >= 5 then 3 elseif tier >= 4 then 2 else 1
			if J then
				J.Swipes(false)
				J.Lift(i, 0)
				J.Pop(i, power)
				for _, k in also do
					J.Pop(k, 1.5)
				end
			end
			RescueUI.Caption(nil)
			sfx("CloudShatter", { Volume = 0.5 + 0.1 * math.min(tier, 4) })
			sfx(if tier >= 5 then "RevealLegendary" else "RevealPop", if tier >= 5 then nil else { Volume = 0.5 })
			if p.hold and not p.climb and #p.hits < 3 then
				pose("stand", 0.12, outCubic) -- the push bursts it
			end
			if tier >= 4 then
				flash(0.25)
				shake(0.5, 0.35)
			end
			local core = if J then J.CoreAt(i) else at(cloudPlace(i) + UP * 2.2)
			if tier >= 5 then -- the gold pillar out of the cloud
				env.light(rar, 0.3)
				if env.stage then
					local away = (core - (if last then (last :: CFrame).Position else core + Vector3.zAxis)) * Vector3.new(1, 0, 1)
					away = if away.Magnitude > 0.1 then away.Unit else Vector3.zAxis
					env.stage.GoldRays(core, away)
					env.stage.GoldPillar(core, away)
					-- gone by the name: the two-shot looks through the pillar, and in the 2026-12-19 capture it washed the
					-- name beat out gold
					task.delay(math.max(0.8, p.name - p.pop - 0.45), function()
						if not dead and env.stage then
							env.stage.FadeBeams(0.45)
						end
					end)
				end
			end
			-- the pets out of their clouds, down in front of the player
			for k, slot in { i, table.unpack(also) } do
				local data = dataOf(slot)
				if type(data) ~= "table" then
					continue
				end
				local from = if J then J.CoreAt(slot) else at(cloudPlace(slot) + UP * 2.2)
				local pet = spawnPet(data, slot, CFrame.lookAt(from, from + set:VectorToWorldSpace(Vector3.new(-0.3, 0, 1))))
				if pet then
					if k == 1 then
						heroPet = pet
					end
					local to = cloudPlace(slot) + Vector3.new(-0.5 - 0.1 * pet.len, 0, 1.6 + 0.35 * pet.len)
					if k == 1 then
						-- v3-07 "the pet in front, between them": a step toward the two-shot's camera and beside the player on
						-- screen, where the cloud was (2026-12-20 fix round: halfway between them, the turned two-shot put it
						-- over the player)
						local eye, mid = twoEye(i, pet.ext.Y)
						local cd = (eye - mid) * Vector3.new(1, 0, 1)
						cd = if cd.Magnitude > 0.1 then cd.Unit else Vector3.zAxis
						to = spot + (-cd):Cross(UP) * (1.6 + 0.5 * pet.len) + cd * 1.2
					end
					to = Vector3.new(to.X, 0, to.Z)
					local dir = (spot - to) * Vector3.new(1, 0, 1)
					local goal = CFrame.lookAt(to, to + (if dir.Magnitude > 0.1 then dir.Unit else Vector3.zAxis))
					flyTo(pet, goal, p.freed - p.pop, 1.2 + 0.2 * pet.ext.Y, 0, function()
						env.pvc.RevealArrive(pet.model, set:VectorToWorldSpace(Vector3.new(0.5, 0, 1)), 1.2, COVER)
						pcall(env.pvc.PlayRevealBurst, feetOf(pet) + UP, pet.data.Rarity, COVER)
						env.pvc.SetRevealPose(pet.model, "hop")
					end)
				end
			end
		end)
		put(p.freed, function()
			env.mark("freed")
			sfx("PetGreet", { Volume = 0.35, Pitch = 1.15 })
		end)
		put(p.freed + 0.21, function() -- the wings stay folded for the facts (spread, the near one reaches for the lens)
			pose(if tier >= 4 then "gasp" else "stand", 0.25, outCubic)
		end)
		put(p.name, function()
			env.mark("name")
			local data = dataOf(i)
			if type(data) == "table" then
				local rName, r = rarityOf(tier)
				RescueUI.Fact("name", nameOf(data), tostring(data.Rarity or rName), (PetsConfig.Rarities[data.Rarity] or r).Color)
			end
			sfx("BannerDrop", { Volume = 0.5 })
			zoomFov = MM[35]
			look(shotTwo(i, if heroPet then topOf(heroPet) else nil), if calm or tier < 4 then 0 else 0.25)
			gazeFn = function(): Vector3?
				local h = heroPet
				return if h then set:PointToObjectSpace(feetOf(h)) + UP * (0.6 * h.ext.Y) else nil
			end
		end)
		put(p.odds, function()
			env.mark("odds")
			local data = dataOf(i)
			local n = if type(data) == "table" then shownOf(data) else nil
			if n then
				RescueUI.Fact("odds", n, p.slam - p.odds, function(k: number)
					sfx("TimingTick", { Pitch = 1.1 + 0.12 * k, Volume = 0.3 })
				end)
			end
		end)
		put(p.slam, function()
			env.mark("slam")
			sfx("BannerSlam", { Volume = 0.55 })
			if tier >= 5 then
				sfx("Fanfare", { Volume = 0.5 })
				pose("cheer", 0.25, outBack)
			elseif tier == 4 then
				pose("fistPump", 0.2, outBack)
			end
		end)
		put(p.size, function()
			env.mark("size")
			local data = dataOf(i)
			if type(data) == "table" then
				RescueUI.Fact("size", tostring(data.SizeTier or "Normal"))
			end
			sfx("UIClick", { Volume = 0.4 })
		end)
		put(p.done, function()
			env.mark("factsIn")
		end)
		return list
	end

	-- the way home begins (the time line in the header). leave = how they go, nil = they are not seen going. It leaves closed clouds behind;
	-- false = this landing is over
	local function goHome(payload: any, since: number, leave: (() -> ())?): boolean
		payload.Since = since
		W.Phase = "home"
		env.mark("leave")
		sfx("WindLoop", { Stop = true })
		local rate = FilmSpeed.Rate()
		if leave and not calm then
			env.clearSkip()
			env.ui("TapSkips", true) -- a click closes the clouds at once
			leave()
			if not env.wait(RISE / rate, env.skipped) then
				return false
			end
		end
		env.mark("wipe")
		if story then
			sfx("Whirl", { Volume = 0.55 })
		end
		CloudCover.Wind(not story)
		local shut = (if leave and not calm and not env.skipped() then SHUT else 0.3) / rate
		wipeTo(1, shut)
		return env.wait(shut + 0.2, function()
			return wipe >= 0.999
		end)
	end

	-- Studio QA seam (CutsceneClient QARescueTap, tools/save_shots.py): "n" taps cloud n, "double:n" double-taps it (picks
	-- it and takes it), "save" takes the chosen one, "hover:n" holds the mouse over it (0: off), "swipe" is one swipe of the clear
	-- ("uncork" and "save" from the older tools too), "skip" skips
	function W.QATap(v: string)
		local double = tonumber(string.match(v, "^double:(%d)$"))
		local hover = tonumber(string.match(v, "^hover:(%d)$") or string.match(v, "^peek:(%d)$")) -- peek: tools/rescue_probe.py
		local n = tonumber(v)
		if P and hover then
			P.ForceHover(if hover == 0 then nil else hover)
		elseif P and double and P.OnTap and P.OnTake then
			P.OnTap(double)
			P.OnTake()
		elseif P and n and P.OnTap then
			P.OnTap(n)
		elseif P and v == "save" and P.OnTake then
			P.OnTake()
		elseif v == "swipe" or v == "uncork" then
			taps += 1
		elseif v == "skip" then
			qaSkipped = true
		end
	end

	-- Run: the whole scene. payloadOf() = the run's data once it has come. Returns it under the full wind wipe (the way
	-- home is CutsceneClient's), nil when another reveal took over.
	function W.Run(payloadOf: () -> any): any
		-- 1. the fall, from the frame his stamina ends in: nothing covers it. A repeat landing may skip to the pick
		effects(true)
		if env.stage then
			env.stage.Ground(true) -- the pop's constellations are the hub's sky, not this one
		end
		fall(payloadOf())
		W.Phase = "film"
		setMode("film", 0)
		look(F.View, 0)
		env.mark("film")
		if not env.wait(40, function()
			return payloadOf() ~= nil
		end) then
			return nil
		end
		local data = payloadOf()
		if not data then
			return nil
		end
		if not prepare(data) then
			return nil
		end
		local skippable = false
		t = 0
		cues = {}
		if landing >= 2 then -- a new player's first landing plays whole
			cue(1, function() -- not sooner: a last flap of the flight must not take the film away
				env.clearSkip()
				skipSign(true)
				skippable = true
			end)
		end
		if not env.wait(50, function()
			return F.Done() or (skippable and env.skipped()) or hurried()
		end) then
			return nil
		end
		cues = {}
		local whole = F.Done()
		if not whole then
			env.mark("skipFilm")
		end
		CloudCover.Wind(true)
		if not whole and not P then
			skipSign(false)
			wipeTo(1, 0.2)
			if not env.wait(0.24) then
				return nil
			end
			F.Settle()
			CloudCover.Look()
			sfx("FilmEnd")
			wipeTo(0, 0.3)
		end
		skipSign(false)
		F.Leave()
		W.Phase = "pick"
		env.mark("pick")
		sfx("MusicReveal") -- the flight's tune goes over into the reveals' here
		look(shotPick, 0) -- the film's last picture

		-- 2. the pick (Pets/PickStage, 31 December 2026): never skipped, and he is not in it. The lens leaves him, up over his shoulder into the clouds, and comes out of
		-- them before the three pets. A tap chooses one (two of a two-pick offer), the button sends it. The wind is the fuse: what is chosen then is sent, and the
		-- server settles a pick that never came. With the pass or a banked Save All, the chosen one is revealed first and all three are sent.
		if P then
			CloudCover.Look(P.Cover)
			leftAt = total
			if whole then
				look(shotLeave, 0)
			end
			wipeTo(1, if whole then LEAVE else 0.2)
			cue(t + (if whole then 0.12 else 0), P.Sky)
			if not env.wait(1, function()
				return wipe >= 0.999
			end) then
				return nil
			end
			if not whole then
				F.Settle()
				sfx("FilmEnd")
			end
			F.Destroy() -- its light and its sky go back; the pick has its own
			F = nil
			J.Visible(false)
			mode, blendFrom, bodyCF = "hold", nil, set * CFrame.new(0, -380, 260) -- he, his wings, his shadow and his trail: far under and behind the lens
			local new = landing <= 1 or type(data.Breakthrough) == "table"
			for i = 1, #slots do
				new = new or tierOf(i) >= 7
			end
			WakeSets.Visible(false)
			P.On(new)
			look(P.View, 0)
			if not env.wait(if whole then 0.06 else 0.14) then
				return nil
			end
			wipeTo(0, 0.42)
			local into = if new and not calm then P.IN[2] - 0.5 else 0.45
			W.PickIn = into
		end
		local result: any = nil
		local resultAt: number? = nil -- when it came: the CALL BACK window runs from there
		local hero: number? = nil
		local also: { number } = {}
		local sent = false
		if offer then
			local maxPicks = math.clamp(math.floor(tonumber(offer.MaxPicks) or 1), 1, #slots)
			local need = if maxPicks == 2 then 2 else 1 -- three = all of them (the pass): the player still picks the one to clear
			local picks: { number } = {}
			local pickStart = os.clock()
			local life = tonumber(offer.Expires) or 30
			local deadline = if tonumber(payload.OfferAt) then (tonumber(payload.OfferAt) :: number) + life else pickStart + life
			pressureFn = function(): number
				return clamp((os.clock() - pickStart) / math.max(deadline - pickStart, 1), 0, 1)
			end
			env.ui("SetBars", false)
			cue(t + 0.14, function() -- as soon as they are to be seen
				if not sent then
					P.Awake(true)
				end
			end)
			cue(t + W.PickIn, function() -- when all three are in their places
				if not sent then
					RescueUI.Caption(if maxPicks >= 3 then "Tap one! All 3 are yours!" elseif need >= 2 then "Pick 2 pets!" else "Pick a pet!")
				end
			end)
			sfx("BannerSlam", { Volume = 0.45 })
			if dof then
				dof.Enabled = not calm and not UITheme.Motion.low and not FXKit.Phone
			end
			local function send()
				if sent or #picks == 0 then
					return
				end
				sent = true
				RescueUI.Pick(nil)
				local list: { string } = {}
				local order = table.clone(picks)
				table.sort(order, function(a: number, b: number): boolean
					return tierOf(a) > tierOf(b)
				end)
				hero = order[1]
				for _, s in order do
					table.insert(list, tostring(s))
				end
				if maxPicks >= 3 then -- the pass or a banked Save All: all three, the picked one first
					for s = 1, #slots do
						if not table.find(order, s) then
							table.insert(list, tostring(s))
						end
					end
				else
					for k = 2, #order do
						table.insert(also, order[k])
					end
				end
				env.choose(offer.RunId, list)
				env.mark("choiceSend")
				env.mark("tap")
				sfx("UIClick", { Volume = 0.5 })
			end
			local function pickCloud(i: number)
				if sent or not slots[i] or table.find(picks, i) then
					return
				end
				if #picks >= need then
					P.SetPicked(table.remove(picks, 1) :: number, false)
				end
				table.insert(picks, i)
				P.SetPicked(i, true)
				sfx("EggPick")
				env.mark("picked" .. i)
				if #picks >= need then
					RescueUI.Pick(if maxPicks >= 3 then "SAVE ALL 3 PETS" elseif need >= 2 then "SAVE THESE 2" else "SAVE THIS PET", send)
				end
			end
			P.OnTap = pickCloud
			P.OnTake = function()
				if #picks >= need then
					send()
				end
			end
			-- the fuse's last seconds: a heartbeat; a cloud already picked (one of two) is sent just before the server's timeout
			local beatAt = 0
			local autoAt = if env.auto() then pickStart + 2.5 elseif env.hurry and env.hurry() then pickStart + 0.8 else math.huge
			if not env.wait(life + 15, function(): boolean
				if dead then
					return true
				end
				local now = os.clock()
				local pr = (pressureFn :: any)()
				if pr > 0.83 and now >= beatAt and not sent then
					beatAt = now + 0.75 - 0.25 * pr
					sfx("Heartbeat", { Volume = 0.35 + 0.3 * pr })
				end
				if not sent and now >= autoAt and #picks >= need then
					allHits = true
					send()
				elseif not sent and now >= autoAt then -- QA / AutoTest and Auto-Launch: one after a look, and a moment later it is taken
					local order = {}
					for i = 1, #slots do
						order[i] = i
					end
					if not env.auto() then
						table.sort(order, function(a: number, b: number): boolean
							return if tierOf(a) ~= tierOf(b) then tierOf(a) > tierOf(b) else a < b
						end)
					end
					for i = 1, math.min(need, #order) do
						pickCloud(order[i])
					end
					autoAt = now + 0.5
				end
				if not sent and #picks > 0 and now >= deadline - 0.6 then
					send()
				end
				result = env.result(offer.RunId)
				if result and not resultAt then
					resultAt = now
				end
				return sent or result ~= nil
			end) then
				return nil
			end
			cues = {} -- the server's answer can be there before the pick has opened: nothing of it comes after the stage has gone
			P.Awake(false)
			P.OnTap, P.OnTake = nil, nil
			RescueUI.Pick(nil)
			pressureFn = nil
			if dof then
				dof.Enabled = false
			end
			env.ui("SetBars", true)
		end

		-- 3. the clear (v3-07): the plan by the cleared cloud's tier; the burst waits for the server's answer
		local function resultNow(): any?
			if not result and offer then
				result = env.result(offer.RunId)
			end
			if result and not resultAt then
				resultAt = os.clock()
			end
			return result
		end
		local function dataOf(slot: number): any?
			local r = resultNow()
			return if r and type(r.Pets) == "table" then r.Pets[slot] else nil
		end
		local function saved(slot: number): boolean
			local r = resultNow()
			if not r or type(r.Saved) ~= "table" then
				return false
			end
			for _, s in r.Saved do
				if tonumber(s) == slot then
					return true
				end
			end
			return false
		end
		if F then
			F.Calm() -- the clouds stop smoking
		end
		if env.pvc and not P then
			pcall(env.pvc.SpawnRevealPets, {}, set) -- its reveal pets go 70 s after this: the film and the pick have used most of that
		end
		if offer and not hero then -- the timeout (or a Save All bought in the pick): the rarest saved cloud is cleared
			local r = resultNow()
			local best, bestTier = nil, -1
			for _, s in if r and type(r.Saved) == "table" then r.Saved else {} do
				local n = tonumber(s)
				local d = n and dataOf(n)
				local tier = if d then (PetsConfig.Rarities[d.Rarity] or PetsConfig.Rarities.Common).Tier else 0
				if n and slots[n] and tier > bestTier then
					best, bestTier = n, tier
				end
			end
			hero = best
			allHits = true -- the wind's own pick: its swipes come by themselves
		end
		local heroTier = if hero then tierOf(hero :: number) else 1
		if hero and RevealFilm then
			-- the reveal is a film in its own place, and it leads home from there
			local h = hero :: number
			RescueUI.Caption(nil)
			P.Answer(h)
			W.RevealOpen = true
			pcall(RevealFilm.Prepare) -- the set, while the server answers
			CloudCover.Look(STORM)
			CloudCover.Wind(true)
			cue(t + 0.75 * P.ANSWER, function()
				wipeTo(1, 0.26)
			end)
			if not env.wait(40, function()
				return wipe >= 0.999 and dataOf(h) ~= nil
			end) then
				return nil
			end
			P.Destroy()
			P = nil
			for s = 1, #slots do -- what was in them
				local p = dataOf(s)
				if p then
					slots[s] = { Slot = s, SpeciesId = p.SpeciesId, SizeTier = p.SizeTier, Scale = p.Scale, Tier = (PetsConfig.Rarities[p.Rarity] or PetsConfig.Rarities.Common).Tier,
						God = slots[s].God }
				end
			end
			for s = 1, #slots do -- the rarest one he gets (of two; or he tapped in the last moment and the server had already chosen)
				if saved(s) and (not saved(h) or tierOf(s) > tierOf(h)) then
					h = s
				end
			end
			hero, heroTier = h, tierOf(h)
			pcall(RevealFilm.Prepare, slots[h].SpeciesId, (rarityOf(heroTier)))
			local d = dataOf(h)
			local with, all = { h }, { d }
			for s = 1, #slots do
				if s ~= h and saved(s) and dataOf(s) then
					table.insert(with, s)
					table.insert(all, dataOf(s))
				end
			end
			-- 2026-12-25 (owner: "Shorter films"): pets he has and that are nothing special only show themselves
			local plainOnes, best, find = true, heroTier, false
			for _, q in all do
				local tier = (PetsConfig.Rarities[q.Rarity] or PetsConfig.Rarities.Common).Tier
				best = math.max(best, tier)
				find = find or (tier >= 5 and q.IsNew ~= false)
				local mut = PetsConfig.Mutations[q.MutMod or "None"] or PetsConfig.Mutations.None
				plainOnes = plainOnes and q.IsNew == false and not PetsConfig.IsChase(q.SpeciesId, q.Zone) and (PetsConfig.Sizes[q.SizeTier] or PetsConfig.Sizes.Normal).Rank < QUICK_SIZE
					and mut.Shown < QUICK_MUT
			end
			local through = hurried() or (canSkip() and State.Settings.AutoSkip == true) -- he asked for it: no pictures at all
			local quick = canSkip() and (plainOnes or through) and not (hurried() and find) -- Auto-Launch found a new Legendary: that one is worth looking up for
			W.Phase, W.RevealOpen = "reveal", true
			local ok, film = pcall(RevealFilm.Play, { Pet = d, All = all, Zone = payload.ZoneId, God = slots[h].God, Quick = quick, Auto = hurried(), Open = function()
				wipeTo(0, 0.4)
			end })
			if not ok then
				warn("[WakeReveal] RevealFilm.Play failed: " .. tostring(film))
				film = {}
			end
			if dead then
				return nil
			end
			-- CALL THEM BACK: the server's window runs from its result; a purchase after it is banked for the next landing. After a tap,
			-- and after pets he knows with nothing rarer among those he lost, he only wants to be home
			if #with < #slots and offer.SaveAllOffered == true and offer.Tutorial ~= true and not (film.Skipped or through) then
				local rarer = false
				for s = 1, #slots do
					rarer = rarer or (not table.find(with, s) and tierOf(s) > best)
				end
				if rarer or not quick then
					payload.BackUntil = (resultAt or os.clock()) + PetsConfig.Rescue.CallBack - 0.5
				end
			end
			env.home() -- the player himself may go at once: the film has a double of him
			if not goHome(payload, film.Since or os.clock(), if film.Skipped then nil else film.Leave) then
				return nil
			end
			if film.Close then
				pcall(film.Close)
			end
			W.RevealOpen = false
			W.Phase = "done" -- Stop leaves the full wipe up: CutsceneClient unwinds it over the hub
			return payload
		elseif hero then
			local h = hero :: number
			if P then -- (only when RevealFilm is not there: he and the small clouds come back)
				P.Destroy()
				P = nil
				WakeSets.Visible(true)
				J.Visible(true)
			end
			-- the tap (v3-06): the player points, the others drift back on the wind, two hops to the cloud and the camera
			-- swings round to the two-shot
			local spot = clearSpot(h)
			W.Phase = "toCloud"
			t = 0
			cues = {}
			RescueUI.Caption(nil)
			for s = 1, #slots do
				if s ~= h then
					drift[s] = { back = total, side = if table.find(also, s) then 0 else driftSide(s, h) }
				end
			end
			local walk: { { any } } = {
				{ 0.5, function()
					env.mark("toCloud")
					pose("stand", 0.15)
					State.WakePose = "hop"
					hop(standAt:Lerp(spot, 0.5), 0.35, 0.5)
					faceDir(spot.X - standAt.X, spot.Z - standAt.Z, 0.2)
					look(shotTwo(h), if calm then 0 else 0.8)
					sfx("WingFlap", { Volume = 0.25, Pitch = 1.2 })
				end },
				{ 0.9, function()
					hop(spot, 0.35, 0.5)
					sfx("WingFlap", { Volume = 0.25, Pitch = 1.25 })
				end },
				{ 1.25, function()
					local c = cloudPlace(h)
					faceDir(c.X - spot.X, c.Z - spot.Z, 0.15)
					State.WakePose = "ride" -- folded for the two-shot (the clear)
				end },
			}
			if sent then
				table.insert(walk, { 0.13, function()
					pose("point", 0.15, outCubic)
				end })
			end
			run(walk)
			if not env.wait(1.3) then
				return nil
			end
			-- the swipes: a tap or swipe anywhere (StormClouds' OnHit) or QA's "swipe"
			W.Phase = "clear"
			t = 0
			cues = {}
			taps = if allHits then 99 else 0
			J.OnHit = function()
				taps += 1
			end
			-- the plan by the slot's own tier (the server's honest lightning): known before the result is here
			local beat = RevealBeats.For(dataOf(h) or { Rarity = (rarityOf(heroTier)), SpeciesId = slots[h].SpeciesId })
			local extra = (PetsConfig.Wake and PetsConfig.Wake.Extra and PetsConfig.Wake.Extra[heroTier]) or 0
			local plan = planFor(heroTier, fakeOut(offer.RunId, heroTier), if beat then beat.Build or 0 else 0, extra)
			run(clearCues(h, plan, heroTier, dataOf, also))
			if beat then -- Mythic and up: the set piece builds over the count and lands with it
				for _, c in RevealBeats.Cues(beat, plan.slam, function(): any
					return kitOf((heroPet or pets[1]) :: Pet)
				end) do
					table.insert(cues, c)
				end
				sortCues()
				cue(plan.slam - (beat.Build or 0), function()
					local hp = heroPet
					if hp then
						look(shotBeat(hp, beat, plan.slam), if calm then 1 else 0.6)
					end
				end)
			end
			if canSkip() and heroTier < 5 then -- after the burst: before it every tap is a swipe, and a tap would skip too
				cue(plan.pop + 0.1, function()
					skipSign(true)
				end)
			end
			-- the burst needs the result: until it has come the scene holds before it
			clockCap = if dataOf(h) then nil else plan.pop - 0.02
			local waitFrom: number? = nil
			if not env.wait(plan.done + 40, function(): boolean
				if clockCap and dataOf(h) then
					clockCap = nil
				end
				-- a swipe waits for the player (1.5 s at most, then the wind swipes): the clock holds just short of it
				local nxt = plan.hits[taps + 1]
				if nxt and t >= nxt - 0.002 then
					waitFrom = waitFrom or os.clock()
					if os.clock() - (waitFrom :: number) >= 1.5 then
						taps += 1
					end
				else
					waitFrom = nil
				end
				nxt = plan.hits[taps + 1]
				gate = if nxt then nxt - 0.001 else nil
				-- a skip waits for the burst and the pet
				return t >= plan.done or (heroTier < 5 and t >= plan.pop and skips() and dataOf(h) ~= nil)
			end) then
				return nil
			end
			clockCap, gate = nil, nil
			J.OnHit = nil
			J.Swipes(false)
			-- a skip: the end frame at once (the pet out, every fact in)
			if t < plan.done and skips() then
				env.mark("skipClear")
				wipeTo(1, 0.15)
				if not env.wait(0.18) then
					return nil
				end
				cues = {}
				RescueUI.Caption(nil)
				local d = dataOf(h)
				J.Pop(h, 1)
				for _, k in also do
					J.Pop(k, 1)
				end
				for _, slot in { h, table.unpack(also) } do
					local dd = dataOf(slot)
					if type(dd) == "table" and not petOf(slot) then
						local to = cloudPlace(slot) + Vector3.new(-0.9, 0, 2.2)
						local pet = spawnPet(dd, slot, set * CFrame.lookAt(Vector3.new(to.X, 0, to.Z), spot))
						if pet and slot == h then
							heroPet = pet
						end
					end
				end
				for _, p in pets do -- a pet still flying lands where it was going
					local f = p.fly
					if f and f.goal then
						p.fly = nil
						env.pvc.MoveRevealPet(p.model, set * f.goal, false)
					end
				end
				RescueUI.HideFacts()
				if type(d) == "table" then
					local rName, r = rarityOf(heroTier)
					RescueUI.Fact("name", nameOf(d), tostring(d.Rarity or rName), (PetsConfig.Rarities[d.Rarity] or r).Color)
					local n = shownOf(d)
					if n then
						RescueUI.Fact("odds", n, 0)
					end
					RescueUI.Fact("size", tostring(d.SizeTier or "Normal"))
				end
				zoomFov = MM[35]
				place(spot, cloudPlace(h))
				pose("stand", 0.01)
				State.WakePose = "ride" -- folded for the two-shot, as in the clear
				look(shotTwo(h, if heroPet then topOf(heroPet) else nil), 0)
				wipeTo(0, 0.25)
			end
			skipSign(false)
			-- a big pet grows out where it landed (SizeBeat), its own beat after the facts
			local hp = heroPet
			if hp and not calm then
				local g = SizeBeat.For(hp.data, calm)
				if g then
					SizeBeat.Play(g, { data = hp.data, model = hp.model, pvc = env.pvc, stage = env.stage, sfx = sfx, ui = env.ui, calm = calm })
					look(shotGrow(hp), 0.35)
					if not env.wait(g.Secs + 0.3) then
						return nil
					end
				end
			end
			-- the end frame holds a moment; a repeat landing may tap on
			if canSkip() then
				skipSign(true)
			end
			if not env.wait(if env.hold > 0 then env.hold else 0.7, function()
				return canSkip() and env.skipped()
			end) then
				return nil
			end
			skipSign(false)
			RevealBeats.Stop(0.5)
		elseif not offer then
			-- no offer (an old save's landing): the rolled pets come out where the clouds would be, to the player
			local list = if type(payload.RolledPets) == "table" then payload.RolledPets else {}
			State.WakePose = "idle"
			for k, d in list do
				if type(d) == "table" and type(d.SpeciesId) == "string" and k <= 3 then
					local spot = site.Clouds[k] + Vector3.new(-2, 0, 2)
					local pet = spawnPet(d, k, set * CFrame.lookAt(spot, site.Player))
					if pet then
						heroPet = heroPet or pet
						pcall(env.pvc.PlayRevealBurst, feetOf(pet) + UP, d.Rarity, COVER)
					end
				end
			end
			if not env.wait(1.2) then
				return nil
			end
		end

		-- 4. home, from the crater (without RevealFilm, or without an offer): a crouch, a launch
		RescueUI.HideFacts()
		gazeFn = nil
		if not goHome(payload, os.clock(), function()
			t = 0
			run({
				{ 0, function()
					pose("crouchPad", 0.12, outCubic)
					State.WakePose = "charge"
				end },
				{ 0.18, function()
					pose("flight", 0.12, outCubic)
					State.WakePose = "launch"
					sfx("LaunchWhoosh", { Volume = 0.5 })
					sfx("WingFlapBig", { Volume = 0.45 })
					UITheme.animate(kLift, 0.8, function(u: number)
						if not dead then
							lift = 24 * u * u
						end
					end)
					if env.stage then
						env.stage.Dust(at(standAt + UP * 0.2), Color3.fromRGB(212, 191, 255), 8, 3)
					end
				end },
			})
		end) then
			return nil
		end
		W.Phase = "done"
		return payload
	end

	function W.Stop()
		if dead then
			return
		end
		dead = true
		if W.RevealOpen and type(RevealFilm.Close) == "function" then
			pcall(RevealFilm.Close) -- stopped in the middle of it: its set, sky and camera go with the scene
		end
		effects(false)
		CloudCover.Look()
		RevealBeats.Stop(0)
		SizeBeat.Stop()
		if featherHost then
			featherHost:Destroy()
		end
		if F then
			F.Destroy()
			F = nil
		end
		if J then
			J.Destroy()
			J = nil
		end
		if P then
			P.Destroy()
			P = nil
		end
		WakeSets.Hide()
		RescueUI.Hide(true, W.Phase == "done")
		for _, k in { "FallWind", "GlideWind", "WindLoop", "WindHiss" } do
			sfx(k, { Stop = true })
		end
		State.WakePose, State.FallVel, State.BodyPosed, State.TrainFlapAt, State.TrainAmp = nil, nil, nil, nil, nil
		gazeFn = nil
		if rig then
			BodyPose.Release(rig)
		end
	end

	State.BodyPosed = true -- FlightClient's own pose lets go
	State.FallVel = Vector3.new(0, -45, 0) -- what the other players' games see (BodyMotion poses a falling body)
	local cam = workspace.CurrentCamera
	if cam then
		last, lastFov = cam.CFrame, cam.FieldOfView
	end
	-- the flight's last picture stands until the film cuts in
	local held, heldFov = last or CFrame.lookAt(env.from + Vector3.new(0, 4, 12), env.from), lastFov
	look(function(): (CFrame, number)
		return held, heldFov
	end, 0)
	takeCamera()
	return W
end

return M
