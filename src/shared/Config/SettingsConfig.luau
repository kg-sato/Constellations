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
	{ Key = "SfxVolume", Section = "Sound", Text = "Sound Effects", Hint = "Game sounds", Type = "Slider", Default = 1, Min = 0, Max = 1, Step = 0.1 },
	{ Key = "AmbienceVolume", Section = "Sound", Text = "Wind Sounds", Hint = "Wind and world", Type = "Slider", Default = 1, Min = 0, Max = 1, Step = 0.1 },
	{ Key = "ShowOtherPets", Section = "Pets", Text = "Show Other Players' Pets", Hint = "Turn off if the game is slow", Type = "Toggle", Default = true },
	{ Key = "NormalSizePets", Section = "Pets", Text = "Pets Normal Size", Hint = "Big pets shrink", Type = "Toggle", Default = false },
	{ Key = "DropAlerts", Section = "Pets", Text = "Rare Pet Alerts", Hint = "Others' rare finds", Type = "Choice", Default = "All",
		Options = { { Value = "All", Text = "ALL" }, { Value = "Big", Text = "RAREST" }, { Value = "Off", Text = "OFF" } } },
	{ Key = "AutoSkip", Section = "Cutscenes", Text = "Skip Pet Reveals", Hint = "Skip to your pets", Type = "Toggle", Default = false },
	{ Key = "CameraShake", Section = "Cutscenes", Text = "Camera Shake", Hint = "Big moments shake", Type = "Toggle", Default = true },
	{ Key = "ReducedMotion", Section = "Cutscenes", Text = "Reduced Motion", Hint = "No flashes or spins", Type = "Toggle", Default = false },
	{ Key = "FastCutscenes", Section = "Cutscenes", Text = "Fast Cutscenes", Hint = "Films play twice as fast", Type = "Toggle", Default = false }, -- also the round button in a film's black bar (Cine/FilmSpeed)
	{ Key = "SteerSpeed", Section = "Flying", Text = "Steering Speed", Hint = "Sky movement speed", Type = "Slider", Default = 1, Min = 0.5, Max = 1, Step = 0.1 },
	{ Key = "InvertY", Section = "Flying", Text = "Invert Up and Down", Hint = "Up flies down", Type = "Toggle", Default = false },
	{ Key = "AimAssist", Section = "Flying", Text = "Aim Assist", Hint = "Helps you steer", Type = "Toggle", Default = true }, -- in flight and in the training
	{ Key = "HudMode", Section = "Screen", Text = "Hide Buttons When Idle", Hint = "Fade until you move", Type = "Toggle", Default = "Standard" }, -- saved as "Standard" / "Dynamic" since Day 1
	{ Key = "LowEffects", Section = "Screen", Text = "Performance Mode", Hint = "Less lag, simpler look", Type = "Toggle", Default = false }, -- "Fewer Effects" until 2026-12-24, saved values count on (client/PerformanceMode)
	-- who switched Performance Mode, no row of its own: "Auto" = the game, on a slow phone; after "Player" the game never does it again
	{ Key = "PerfBy", Section = "", Text = "", Hint = "", Type = "Choice", Default = "None",
		Options = { { Value = "None", Text = "" }, { Value = "Auto", Text = "" }, { Value = "Player", Text = "" } } },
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
