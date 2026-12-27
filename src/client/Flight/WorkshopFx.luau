--!strict
-- WorkshopFx (client; Flight/WingMotion calls it): the Wing Workshop's five cosmetic wing effects, unlocked by total
-- Workshop levels (docs/superpowers/specs/2026-12-19-wing-workshop-design.md, board qa/canvas/9-training/v2-06-effects.html).
-- Each is drawn per wing family (WingMotion STYLE kind: feather wings shed feathers, jets sparks, crystal wings shards) in
-- the tier's Trail colour, on top of the tier's own trail and tip particles, never in their place:
--   FeatherTrail (3)    a thick ribbon off each Top Outer tip, shedding the family's bits; in flight only (Fly)
--   FlapBurst (9)       a puff of bits off both wings on launch and on each training flap (Flap)
--   WingAura (18)       a soft breathing glow round the wings with turning sparkles: the world version of the shop's
--                       feather-glow halo (ScreenKit Kit.halo); wide on the ground, close and faint in flight
--   HaloWake (27)       at a Star Ring a ring in a deeper shade of the trail colour is left where the flyer passed and
--                       grows and fades, with bits round it (Ring; one per 0.7 s)
--   MythicPlumage (36)  a glowing edge in the trail colour round the wings (a Highlight outline), pulsing slowly; on the
--                       own wing and at most PLUME_OTHERS other wings at a time
-- and a sixth that has nothing to do with the levels:
--   Snow                Frostfall's Snow Trail (docs/FROSTFALL.md; the player attribute SnowTrail): snowflakes let go of the outer
--                       wings and sink; in flight more of them stream out behind (Fly)
-- Every instance hangs under the wing model, so a re-equip, a respawn or a leave takes it away with the wings; Apply's
-- cleanup takes it away at once when the list changes. Rates stay low: about 20 particles a second per flyer.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local FXKit = require(script.Parent:WaitForChild("FXKit", 10) :: ModuleScript) :: any
local WingRig = require(script.Parent:WaitForChild("WingRig", 10) :: ModuleScript) :: any
local WorkshopConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("WorkshopConfig", 10) :: ModuleScript) :: any

local T = FXKit.T
local WHITE = Color3.new(1, 1, 1)
local IS_STUDIO = RunService:IsStudio()
local BIT: { [string]: string? } = { feather = T.feather, jet = T.ember or T.spark, crystal = T.shard } -- what each family sheds
-- at top speed Star Rings come 2-3 a second: a halo for each stacked into a white-out over the course (captures
-- 2026-12-19), so a halo waits this long after the last one
local RING_GAP = 0.7
-- Mythic Plumage is a Highlight and a client draws only 31 (pets take up to 24, CorridorVFX and the rescue cages some):
-- the own wing always gets one, other wings share PLUME_OTHERS.
-- shortcut: first come, first served; a refused wing gets one at its next re-attach or effect change, not when a slot frees
local PLUME_OTHERS = 2
local plumes: { Highlight } = {}

type Set = { fly: { any }, still: { ParticleEmitter }, flap: { ParticleEmitter }, ring: { { e: ParticleEmitter, n: number } }, ringAt: number, made: { Instance }, tweens: { Tween } }
local sets: { [Model]: Set } = setmetatable({}, { __mode = "k" }) :: any

local WorkshopFx = {}

-- The effects `plr` shows on wing tier `tier`: unlocked by the levels in their Workshop attribute ("size,speed,glide",
-- each capped at the tier), minus their WorkshopFxOff list (unknown ids are ignored), and the Snow Trail; none when calm
-- (Reduced Motion). Studio QA seam: the attribute QAWorkshopFx (a comma list) replaces the list, so a
-- capture can show all of them on any wing family.
function WorkshopFx.For(plr: Player, tier: number, calm: boolean): { string }
	if calm then
		return {}
	end
	local qa = if IS_STUDIO then plr:GetAttribute("QAWorkshopFx") else nil
	if type(qa) == "string" then
		return if qa == "" then {} else string.split(qa, ",")
	end
	local cap, total = WorkshopConfig.Cap(tier), 0
	for _, s in string.split(tostring(plr:GetAttribute("Workshop") or ""), ",") do
		total += math.clamp(math.floor(tonumber(s) or 0), 0, cap)
	end
	local off = string.split(tostring(plr:GetAttribute("WorkshopFxOff") or ""), ",")
	local ids = {}
	for _, id in WorkshopConfig.Unlocked(total) do
		if not table.find(off, id) then
			table.insert(ids, id)
		end
	end
	if plr:GetAttribute("SnowTrail") == true then
		table.insert(ids, "Snow")
	end
	return ids
end

-- the family's bit (feather, spark or shard) in the trail colour, with `o` laid over it; nil while its texture is missing
local function bits(family: string, c: Color3, o: { [string]: any }): any?
	local tex = BIT[family] or T.feather
	if not tex then
		return nil
	end
	local s: { [string]: any } = { tex = tex, color = ColorSequence.new(WHITE:Lerp(c, 0.45), c), light = 0.5, influence = 0.3,
		life = NumberRange.new(0.9, 1.4), size = FXKit.seq({ 0.9, 0.7, 0.3 }, 0.3), alpha = FXKit.fade(0, 0.08, 0.65),
		speed = NumberRange.new(1, 3), drag = 1.2, accel = Vector3.new(0, -6, 0), spin = NumberRange.new(-180, 180) }
	if family == "jet" then -- sparks: white-hot, quick, weightless
		s.color, s.light, s.influence, s.accel = FXKit.hot(c), 1, 0, Vector3.zero
		s.life, s.size = NumberRange.new(0.35, 0.7), FXKit.seq({ 1.2, 0.6, 0 }, 0.3)
	elseif family == "crystal" then
		s.light, s.influence, s.spin = 0.8, 0.15, NumberRange.new(-280, 280)
	end
	for k, v in o do
		s[k] = v
	end
	return s
end

-- a free Mythic Plumage slot for another player's wing (as PetVisualController's takeHighlight)
local function takePlume(): boolean
	for i = #plumes, 1, -1 do
		if not plumes[i]:IsDescendantOf(workspace) then -- destroyed, or its wing streamed out
			table.remove(plumes, i)
		end
	end
	return #plumes < PLUME_OTHERS
end

-- each Top Outer segment and its tip in the part's space, as WingMotion's tip trails: its own Tip, else opposite the wrist
local function tips(wing: Model): { { p: BasePart, tip: Vector3, across: Vector3 } }
	local out = {}
	for _, d in wing:GetDescendants() do
		local p = if d:IsA("Motor6D") and d.Name == "Seg" then d.Part1 else nil
		if p and p:GetAttribute("Seg") == "Outer" and (p:GetAttribute("Layer") or "Top") == "Top" then
			local at = p:GetAttribute("Tip")
			local tip = if at then at * p.Size else -(d :: Motor6D).C1.Position * 0.9
			local across = if math.abs(tip.Unit.Y) < 0.9 then tip.Unit:Cross(Vector3.yAxis).Unit else Vector3.xAxis
			table.insert(out, { p = p, tip = tip, across = across })
		end
	end
	return out
end

-- Puts the effects `fx` (WorkshopConfig.Effects ids) on `wing`, a character's wing model with HubServer.AttachWing's
-- rig; returns the cleanup. `character` is the wing's owner: the own wing always gets its Mythic Plumage.
function WorkshopFx.Apply(character: Model, wing: Model, fx: { string }, family: string, trailColor: Color3): () -> ()
	local set: Set = { fly = {}, still = {}, flap = {}, ring = {}, ringAt = -10, made = {}, tweens = {} }
	local c = trailColor
	local soft = ColorSequence.new(c:Lerp(WHITE, 0.3), c) -- the trail colour, lightened at the start only (whiter read as plain white)
	local root = wing.PrimaryPart
	local list = tips(wing)
	local function on(id: string): boolean
		return table.find(fx, id) ~= nil
	end
	local function att(parent: Instance, name: string, pos: Vector3): Attachment
		local a = Instance.new("Attachment")
		local host, at = parent, pos
		if parent:IsA("MeshPart") then -- on a folding wing it moves with the nearest bone
			host, at = WingRig.Hang(parent, pos)
		end
		a.Name, a.Position, a.Parent = name, at, host
		table.insert(set.made, a)
		return a
	end
	local function emit(parent: Instance, spec: any?): ParticleEmitter?
		return if spec and spec.tex then FXKit.emitter(parent, spec) else nil
	end
	-- the wings' middle (in the Root's frame) and span: the box the auras and the halo are sized to
	local mid, span = Vector3.zero, 12
	if root then
		local cf, size = wing:GetBoundingBox()
		mid, span = root.CFrame:PointToObjectSpace(cf.Position), math.max(size.X, size.Y)
		local open = if WingRig.Is(wing) then WingRig.Span(wing) else nil
		if open then -- a folding pair's boxes are those of the half open wing
			mid, span = Vector3.new(0, (open.Low + open.High) / 2 * wing:GetScale(), mid.Z), open.Wide * wing:GetScale()
		end
	end

	if on("FeatherTrail") then
		for _, t in list do
			local tr = Instance.new("Trail")
			tr.Name = "WsTrail"
			tr.Attachment0 = att(t.p, "WsTrailA", t.tip + t.across * 1.25) -- 2.5 studs wide: the tier's own ribbon is 0.9
			tr.Attachment1 = att(t.p, "WsTrailB", t.tip - t.across * 1.25)
			tr.Color = soft
			if T.trail then
				tr.Texture = T.trail
				tr.TextureMode = Enum.TextureMode.Stretch
			end
			tr.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.15), NumberSequenceKeypoint.new(0.5, 0.5), NumberSequenceKeypoint.new(1, 1) })
			tr.WidthScale = NumberSequence.new(1, 0.25)
			tr.Lifetime, tr.MinLength, tr.MaxLength = 0.6, 0.2, 34
			tr.LightEmission, tr.LightInfluence, tr.FaceCamera = 1, 0, true
			tr.Enabled = false
			tr.Parent = t.p
			table.insert(set.made, tr)
			table.insert(set.fly, tr)
			local e = emit(att(t.p, "WsShed", t.tip), bits(family, c, { rate = 7, name = "WsShed" }))
			if e then
				table.insert(set.fly, e)
			end
		end
	end

	if on("FlapBurst") then
		-- locked to the wing, so the flyer's own chase camera sees the puff too (a world puff is behind it in 0.1 s)
		for _, t in list do
			local e = emit(att(t.p, "WsBurst", t.tip * 0.45), bits(family, c, { speed = NumberRange.new(8, 16), drag = 3.5, locked = true,
				life = NumberRange.new(0.6, 1.1), size = FXKit.seq({ 1.1, 0.9, 0 }, 0.3), accel = Vector3.new(0, -10, 0), name = "WsBurst" }))
			if e then
				table.insert(set.flap, e)
			end
		end
	end

	if on("WingAura") and root then
		-- the glow sits behind the flyer (ZOffset away from the camera), so the body and wings stand in front of it
		local a = att(root, "WsAura", mid)
		-- in flight about the wings' own size and faint (2-3 overlap): bigger or brighter, it washed the course out;
		-- standing, wider and mostly normal-blended, so the colour shows round the wings in the bright hub (Fly swaps them)
		-- (owner, 2026-12-23, "Make it weaker": at 0.62 clear it lay over the whole hub like a pale veil)
		local glow = emit(a, T.glow and { tex = T.glow, rate = 1.2, life = NumberRange.new(2, 2.4), size = FXKit.seq({ 0.8 * span, 0.95 * span, 0.9 * span }),
			alpha = FXKit.fade(0.84, 0.35, 0.65), color = ColorSequence.new(c), light = 0.6, locked = true, zoff = -3, rot = NumberRange.new(0), name = "WsAuraGlow" })
		if glow then
			table.insert(set.fly, glow)
		end
		local wide = emit(a, T.glow and { tex = T.glow, rate = 1.2, life = NumberRange.new(2, 2.4), size = FXKit.seq({ 1.3 * span, 1.55 * span, 1.45 * span }),
			alpha = FXKit.fade(0.86, 0.35, 0.65), color = ColorSequence.new(c), light = 0.25, locked = true, zoff = -3, rot = NumberRange.new(0), name = "WsAuraWide" })
		if wide then
			wide.Enabled = true
			table.insert(set.still, wide)
		end
		local spots: { Instance } = { a }
		for _, t in list do
			table.insert(spots, att(t.p, "WsAuraTip", t.tip * 0.6))
		end
		for _, s in spots do
			local e = emit(s, T.twinkle and { tex = T.twinkle, book = "loop", rate = 2, life = NumberRange.new(1.4, 2), size = FXKit.seq({ 0, 1.1, 0 }, 0.3),
				alpha = FXKit.fade(0, 0.2, 0.7), color = ColorSequence.new(WHITE, c), locked = true, speed = NumberRange.new(2, 5), drag = 2,
				spin = NumberRange.new(-90, 90), name = "WsAuraSpark" })
			if e then
				e.Enabled = true
			end
		end
	end

	if on("HaloWake") and root then
		-- not locked: each ring stays in the world where the flyer passed the Star Ring, grows and fades behind them, in a
		-- deeper shade of the trail colour (a pale trail read as plain white; a grey one stays grey, its hue is a meaningless red); the particles end with their life
		local h, sat, v = c:ToHSV()
		local deep = Color3.fromHSV(h, if sat < 0.1 then sat else math.min(1, sat * 1.4 + 0.2), v * 0.85)
		local a = att(root, "WsHalo", mid)
		if T.ring then
			table.insert(set.ring, { n = 1, e = FXKit.emitter(a, { tex = T.ring, life = NumberRange.new(1), size = FXKit.seqT({ 0, 0.6 * span, 1, 2 * span }),
				alpha = FXKit.seqT({ 0, 0.25, 0.4, 0.45, 1, 1 }), color = ColorSequence.new(deep), light = 0.4, rot = NumberRange.new(0), name = "WsHaloRing" }) })
		end
		if T.ringHd then -- the second, fainter ring a beat behind
			table.insert(set.ring, { n = 1, e = FXKit.emitter(a, { tex = T.ringHd, life = NumberRange.new(1.2), size = FXKit.seqT({ 0, 0.4 * span, 1, 2.4 * span }),
				alpha = FXKit.seqT({ 0, 1, 0.16, 0.45, 0.6, 0.7, 1, 1 }), color = ColorSequence.new(deep), light = 0.4, rot = NumberRange.new(0), name = "WsHaloRing2" }) })
		end
		local b = emit(a, bits(family, deep, { speed = NumberRange.new(8, 14), drag = 2.5, life = NumberRange.new(0.7, 1),
			accel = Vector3.zero, name = "WsHaloBits" }))
		if b then
			table.insert(set.ring, { n = 8, e = b })
		end
	end

	local own = character == Players.LocalPlayer.Character
	if on("MythicPlumage") and (own or takePlume()) then
		local h = Instance.new("Highlight")
		h.Name = "WsPlumage"
		h.Adornee = wing
		h.DepthMode = Enum.HighlightDepthMode.Occluded
		h.FillTransparency = 1 -- the edge only: a fill washed the pale tiers out
		h.OutlineColor, h.OutlineTransparency = c:Lerp(WHITE, 0.15), 0
		h.Parent = wing
		table.insert(set.made, h)
		if not own then
			table.insert(plumes, h)
		end
		local tw = TweenService:Create(h, TweenInfo.new(1.3, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true),
			{ OutlineTransparency = 0.4 })
		tw:Play()
		table.insert(set.tweens, tw)
	end

	if on("Snow") and T.snow then
		for _, t in list do
			for i, rate in { 3, 8 } do -- the second one only in flight
				local e = FXKit.emitter(t.p, { tex = T.snow, rate = rate * FXKit.DeviceScale, shape = Enum.ParticleEmitterShape.Box,
					color = ColorSequence.new(WHITE, Color3.fromRGB(176, 224, 255)), light = 0.6, life = NumberRange.new(1.6, 2.4),
					size = FXKit.seq({ 0, 0.75, 0.65, 0 }, 0.35), alpha = FXKit.fade(0, 0.1, 0.75), speed = NumberRange.new(0.5, 2),
					drag = 1, accel = Vector3.new(0, -3.5, 0), spin = NumberRange.new(-70, 70), name = "WsSnow" })
				e.VelocityInheritance = 0.75 -- flakes that stay where they were are behind the flyer's own camera in 0.1 s
				table.insert(set.made, e)
				if i == 1 then
					e.Enabled = true
				else
					table.insert(set.fly, e)
				end
			end
		end
	end

	sets[wing] = set
	return function()
		if sets[wing] == set then
			sets[wing] = nil
		end
		for _, tw in set.tweens do
			tw:Cancel()
		end
		for _, x in set.made do
			x:Destroy()
		end
	end
end

-- Feather Trail and the small aura run in flight only, the wide aura out of it (WingMotion switches them with the tier's
-- own tip effects); the wide aura's glow goes at once, or it would hang round the launch for two seconds
function WorkshopFx.Fly(wing: Model, on: boolean)
	local set = sets[wing]
	if set then
		for _, x in set.fly do
			x.Enabled = on
		end
		for _, e in set.still do
			e.Enabled = not on
			if on then
				e:Clear()
			end
		end
	end
end

-- Flap Burst: one puff off both wings (the shared FXKit budget caps a run of them)
function WorkshopFx.Flap(wing: Model)
	local set = sets[wing]
	if set then
		for _, e in set.flap do
			local n = FXKit.take(FXKit.Global, math.floor(9 * FXKit.DeviceScale + 0.5))
			if n > 0 then
				e:Emit(n)
			end
		end
	end
end

-- Halo Wake: the ring at a Star Ring (none within RING_GAP of the last); true when one was drawn (WingMotion's sound)
function WorkshopFx.Ring(wing: Model): boolean
	local set = sets[wing]
	if not set or #set.ring == 0 or os.clock() - set.ringAt < RING_GAP then
		return false
	end
	set.ringAt = os.clock()
	for _, r in set.ring do
		local n = FXKit.take(FXKit.Global, math.max(1, math.floor(r.n * FXKit.DeviceScale + 0.5)))
		if n > 0 then
			r.e:Emit(n)
		end
	end
	return true
end

return WorkshopFx
