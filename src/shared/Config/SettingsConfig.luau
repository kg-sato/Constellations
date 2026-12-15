--!strict
-- SettingsConfig (Day 11): every player setting once. The server fills missing ones from Default and only accepts values
-- listed here (HubServer SetSettings), the Settings screen is built from List in this order.
--   Toggle: true / false.  Slider: Min .. Max in steps of Step, shown as a percent.  Choice: one of Options.
export type SettingDef = {
	Key: string, Section: string, Text: string, Hint: string, Type: "Toggle" | "Slider" | "Choice", Default: any,
	Min: number?, Max: number?, Step: number?,
	Options: { { Value: string, Text: string } }?,
}

local SettingsConfig = {}

SettingsConfig.Sections = { "Sound", "Pets", "Cutscenes", "Flying", "Screen" }
SettingsConfig.List = {
	{ Key = "MusicVolume", Section = "Sound", Text = "Music", Hint = "Background music", Type = "Slider", Default = 1, Min = 0, Max = 1, Step = 0.1 },
	{ Key = "SfxVolume", Section = "Sound", Text = "Sound Effects", Hint = "Wings, pets, rewards and buttons", Type = "Slider", Default = 1, Min = 0, Max = 1, Step = 0.1 },
	{ Key = "AmbienceVolume", Section = "Sound", Text = "Ambience", Hint = "Wind and world sounds", Type = "Slider", Default = 1, Min = 0, Max = 1, Step = 0.1 },
	{ Key = "ShowMyPet", Section = "Pets", Text = "Show My Pet", Hint = "The pet that follows you", Type = "Toggle", Default = true },
	{ Key = "ShowOtherPets", Section = "Pets", Text = "Show Other Players' Pets", Hint = "Off can help a slow device", Type = "Toggle", Default = true },
	{ Key = "NormalSizePets", Section = "Pets", Text = "Pets Normal Size", Hint = "Giant pets stop blocking the view", Type = "Toggle", Default = false },
	{ Key = "DropAlerts", Section = "Pets", Text = "Rare Pet Alerts", Hint = "When another player finds a rare pet", Type = "Choice", Default = "All",
		Options = { { Value = "All", Text = "ALL" }, { Value = "Big", Text = "RAREST" }, { Value = "Off", Text = "OFF" } } },
	{ Key = "AutoSkip", Section = "Cutscenes", Text = "Skip Pet Reveals", Hint = "Go straight to your new pets", Type = "Toggle", Default = false },
	{ Key = "CameraShake", Section = "Cutscenes", Text = "Camera Shake", Hint = "Shaking on big moments", Type = "Toggle", Default = true },
	{ Key = "ReducedMotion", Section = "Cutscenes", Text = "Reduced Motion", Hint = "No flashes, spins or zooms", Type = "Toggle", Default = false },
	{ Key = "SteerSpeed", Section = "Flying", Text = "Steering Speed", Hint = "How fast you move in the sky", Type = "Slider", Default = 1, Min = 0.5, Max = 1, Step = 0.1 },
	{ Key = "InvertY", Section = "Flying", Text = "Invert Up and Down", Hint = "Up flies down, like a plane", Type = "Toggle", Default = false },
	{ Key = "HudMode", Section = "Screen", Text = "Hide Buttons When Idle", Hint = "Buttons fade until you move", Type = "Toggle", Default = "Standard" }, -- saved as "Standard" / "Dynamic" since Day 1
	{ Key = "LowEffects", Section = "Screen", Text = "Fewer Effects", Hint = "Less sparkle, more speed", Type = "Toggle", Default = false },
} :: { SettingDef }

SettingsConfig.ByKey = {} :: { [string]: SettingDef }
SettingsConfig.Defaults = { MusicOn = true } :: { [string]: any } -- MusicOn: the Day 1 switch, kept in step with MusicVolume
for _, d in SettingsConfig.List do
	SettingsConfig.ByKey[d.Key] = d
	SettingsConfig.Defaults[d.Key] = d.Default
end

-- The value to save for an untrusted one, or nil when it does not fit the setting.
function SettingsConfig.Clean(key: string, v: any): any
	local d = SettingsConfig.ByKey[key]
	if not d then
		return nil
	elseif key == "HudMode" then
		return if v == "Standard" or v == "Dynamic" then v else nil
	elseif d.Type == "Toggle" then
		return if type(v) == "boolean" then v else nil
	elseif d.Type == "Slider" then
		if type(v) ~= "number" or v ~= v then
			return nil
		end
		local step = d.Step :: number
		return math.clamp(math.floor(v / step + 0.5) * step, d.Min :: number, d.Max :: number)
	end
	for _, o in d.Options :: any do
		if o.Value == v then
			return v
		end
	end
	return nil
end

return SettingsConfig
