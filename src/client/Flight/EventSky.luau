--!strict
-- EventSky (client, started by CorridorVFXClient): the Major Sky Event look (REF-022 Solar, REF-023 Zeus Storm,
-- REF-024 Eclipse). A client-local ColorCorrectionEffect "EventTint" in Lighting fades to the event's grade while
-- WorldEventUpdate says the event is active, and back to neutral when it ends. Zeus Storm adds soft sky flashes every
-- 3-8 s (off with ReducedMotion). It never touches the Lighting / Atmosphere values LightingFx tweens per zone.
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local EventSky = {}

local NEUTRAL = { TintColor = Color3.new(1, 1, 1), Brightness = 0, Contrast = 0, Saturation = 0 }
local LOOKS: { [string]: { [string]: any } } = {
	Solar = { TintColor = Color3.fromRGB(255, 232, 196), Brightness = 0.04, Contrast = 0.06, Saturation = 0.18 },
	Storm = { TintColor = Color3.fromRGB(172, 182, 255), Brightness = -0.12, Contrast = 0.2, Saturation = 0 },
	Eclipse = { TintColor = Color3.fromRGB(210, 170, 255), Brightness = -0.16, Contrast = 0.18, Saturation = 0.1 },
}
local FADE = TweenInfo.new(2.5, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)

function EventSky.Start(State: any)
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Name = "EventTint"
	for k, v in NEUTRAL do
		(cc :: any)[k] = v
	end
	cc.Parent = Lighting

	local current: string? = nil
	local token = 0
	local function flashes(myToken: number)
		while token == myToken do
			task.wait(3 + math.random() * 5)
			if token ~= myToken then
				break
			end
			if State.Settings.ReducedMotion ~= true then
				local base = LOOKS.Storm.Brightness
				cc.Brightness = base + 0.22
				TweenService:Create(cc, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = base }):Play()
			end
		end
	end

	State.Signals.WorldEvent:Connect(function(ev: any)
		local active = if type(ev) == "table" and type(ev.activeEvent) == "string" and LOOKS[ev.activeEvent] then ev.activeEvent else nil
		if active == current then
			return
		end
		current = active
		token += 1
		TweenService:Create(cc, FADE, if active then LOOKS[active] else NEUTRAL):Play()
		if active == "Storm" then
			task.delay(FADE.Time, flashes, token)
		end
	end)
end

return EventSky
