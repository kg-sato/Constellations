--!strict
-- LightingFx (S2 helper for CorridorVFXClient + CutsceneClient): client-local Lighting/Atmosphere snapshots and
-- tweens. One shared tween set: a new TweenTo cancels the previous one, so the reveal darkening pauses zone tweens.
-- ClockTime takes the short way round the clock (18.2 -> 0.5 goes forward through night, not back through noon).
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local LightingFx = {}

export type Snapshot = { [string]: any }

local LIGHT_PROPS = { "Ambient", "OutdoorAmbient", "FogEnd", "Brightness", "ExposureCompensation", "ColorShift_Top" }
local ATMO_PROPS = { AtmosphereDensity = "Density", AtmosphereColor = "Color", AtmosphereDecay = "Decay" }

local active: { Tween } = {}
local clockValue: NumberValue? = nil
-- EventSky holds a daytime clock while a sky event runs (the engine darkens a custom skybox at night); TweenTo then
-- remembers the clock it was asked for and goes back to it when the hold ends
local clockHold: number? = nil
local lastWant: number? = nil
-- Day 4: the Mythic and Secret reveals turn the sky to night under a held clock (section skyboxes hold an afternoon
-- clock): while suspended, TweenTo moves the clock where it is asked and the hold comes back when the suspension ends
local holdSuspended = false
-- the same for the haze colour: zone hazes are tinted (zone 1 sky blue), which washed an event skybox out near the
-- horizon, so events hold their own AtmosphereColor / AtmosphereDecay and TweenTo remembers what the zones asked for
local atmoHold: { [string]: any }? = nil
local atmoWant: { [string]: any } = {}
local atmoTween: Tween? = nil
-- Performance Mode draws no shadows. The engine then lights everything with Ambient and leaves OutdoorAmbient out, so
-- Ambient wears OutdoorAmbient's colour meanwhile; asked = the Ambient that comes back with the shadows
local shaded = true
local asked: Color3? = nil
local last: { target: { [string]: any }, done: number }? = nil -- the newest TweenTo and when it is there

local function atmosphere(): Atmosphere?
	return Lighting:FindFirstChildOfClass("Atmosphere")
end

local function clock(): NumberValue
	local v = clockValue
	if not v then
		local nv = Instance.new("NumberValue")
		nv.Name = "ConstellationClockTween"
		nv.Changed:Connect(function(x: number)
			Lighting.ClockTime = x % 24
		end)
		nv.Parent = script
		clockValue = nv
		return nv
	end
	return v
end

function LightingFx.Cancel()
	for _, t in active do
		t:Cancel()
	end
	table.clear(active)
	last = nil
end

-- short way round the clock; returns the tween (nil when instant)
local function tweenClock(to: number, info: TweenInfo, instant: boolean): Tween?
	local from = Lighting.ClockTime
	local d = (to - from) % 24
	if d > 12 then
		d -= 24
	end
	if instant or math.abs(d) < 0.01 then
		Lighting.ClockTime = to % 24
		return nil
	end
	local v = clock()
	v.Value = from
	local t = TweenService:Create(v, info, { Value = from + d })
	t:Play()
	return t
end

function LightingFx.Capture(): Snapshot
	local snap: Snapshot = { ClockTime = if clockHold then (lastWant or Lighting.ClockTime) else Lighting.ClockTime }
	for _, k in LIGHT_PROPS do
		snap[k] = (Lighting :: any)[k]
	end
	snap.Ambient = asked or snap.Ambient
	local atmo = atmosphere()
	if atmo then
		for key, prop in ATMO_PROPS do
			snap[key] = if atmoHold and atmoHold[key] ~= nil then (atmoWant[key] or (atmo :: any)[prop]) else (atmo :: any)[prop]
		end
	end
	return snap
end

-- the values as they are to be written now; whoever writes Ambient and OutdoorAmbient without TweenTo asks here first
function LightingFx.Fit(values: { [string]: any }): { [string]: any }
	if shaded or not (values.Ambient or values.OutdoorAmbient) then
		return values
	end
	asked = values.Ambient or asked
	local out = table.clone(values)
	out.Ambient = values.OutdoorAmbient or Lighting.OutdoorAmbient
	return out
end

-- target keys: ClockTime, Ambient, OutdoorAmbient, FogEnd, Brightness, ExposureCompensation, ColorShift_Top, AtmosphereDensity,
-- AtmosphereColor, AtmosphereDecay (ZonesConfig zone.Lighting uses the same names). Missing keys are left alone.
function LightingFx.TweenTo(target: { [string]: any }, seconds: number)
	LightingFx.Cancel()
	if type(target) ~= "table" then
		return
	end
	last = { target = target, done = os.clock() + seconds }
	target = LightingFx.Fit(target)
	local instant = seconds <= 0
	local info = TweenInfo.new(math.max(seconds, 0.01), Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	local goals: { [string]: any } = {}
	local hasLight = false
	for _, k in LIGHT_PROPS do
		if target[k] ~= nil then
			goals[k] = target[k]
			hasLight = true
		end
	end
	if hasLight then
		if instant then
			local L: any = Lighting
			for k, v in goals do
				L[k] = v
			end
		else
			local t = TweenService:Create(Lighting, info, goals)
			table.insert(active, t)
			t:Play()
		end
	end
	local atmo = atmosphere()
	if atmo then
		local aGoals: { [string]: any } = {}
		local anyA = false
		for key, prop in ATMO_PROPS do
			if target[key] ~= nil then
				atmoWant[key] = target[key]
				aGoals[prop] = if atmoHold and atmoHold[key] ~= nil then atmoHold[key] else target[key]
				anyA = true
			end
		end
		if anyA then
			if instant then
				local A: any = atmo
				for k, v in aGoals do
					A[k] = v
				end
			else
				local t = TweenService:Create(atmo, info, aGoals)
				table.insert(active, t)
				t:Play()
			end
		end
	end
	local to = target.ClockTime
	if type(to) == "number" then
		lastWant = to
		local t = tweenClock(if holdSuspended then to else (clockHold or to), info, instant)
		if t then
			table.insert(active, t)
		end
	end
end

-- hold the clock at `hold` (nil releases it back to the last clock TweenTo was asked for)
function LightingFx.HoldClock(hold: number?, seconds: number)
	if hold and not clockHold and not lastWant then
		lastWant = Lighting.ClockTime
	end
	clockHold = hold
	local to = hold or lastWant
	if to and not (hold and holdSuspended) then
		tweenClock(to, TweenInfo.new(math.max(seconds, 0.01), Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), seconds <= 0)
	end
end

-- suspend (true) or resume (false) the clock hold; resuming tweens back to the held clock over `seconds`. Returns whether it was suspended before
function LightingFx.SuspendClockHold(on: boolean, seconds: number): boolean
	if holdSuspended == on then
		return on
	end
	holdSuspended = on
	if not on and clockHold then
		tweenClock(clockHold, TweenInfo.new(math.max(seconds, 0.01), Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), seconds <= 0)
	end
	return not on
end

-- hold the haze colours at `hold` ({ AtmosphereColor, AtmosphereDecay }; nil releases them back to the zone's)
function LightingFx.HoldAtmosphere(hold: { [string]: any }?, seconds: number)
	local atmo = atmosphere()
	if not atmo then
		atmoHold = hold
		return
	end
	local goals: { [string]: any } = {}
	for key, prop in ATMO_PROPS do
		if hold and hold[key] ~= nil then
			if not (atmoHold and atmoHold[key] ~= nil) then
				atmoWant[key] = atmoWant[key] or (atmo :: any)[prop]
			end
			goals[prop] = hold[key]
		elseif atmoHold and atmoHold[key] ~= nil and atmoWant[key] ~= nil then
			goals[prop] = atmoWant[key]
		end
	end
	atmoHold = hold
	if atmoTween then
		atmoTween:Cancel()
		atmoTween = nil
	end
	if seconds <= 0 then
		local A: any = atmo
		for k, v in goals do
			A[k] = v
		end
	elseif next(goals) then
		local t = TweenService:Create(atmo, TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut), goals)
		atmoTween = t
		t:Play()
	end
end

-- shadows on or off, at once, also in the middle of a tween
function LightingFx.Shadows(on: boolean)
	if on == shaded then
		return
	end
	shaded = on
	Lighting.GlobalShadows = on
	if on then
		Lighting.Ambient, asked = asked or Lighting.Ambient, nil
	else
		asked, Lighting.Ambient = Lighting.Ambient, Lighting.OutdoorAmbient
	end
	local now = last
	if now and now.done > os.clock() then
		LightingFx.TweenTo(now.target, now.done - os.clock())
	end
end

function LightingFx.Restore(snap: Snapshot?, seconds: number)
	if snap then
		LightingFx.TweenTo(snap, seconds)
	end
end

return LightingFx
