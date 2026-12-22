--!strict
-- ClientState (Wave 0, FROZEN): shared client table. Holds the merged ProfileSnapshot, the current run and the
-- cross-controller signals. Only ClientBootstrap writes Profile; FlightClient writes Run. Everyone else reads/subscribes.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local SettingsConfig = require(ReplicatedStorage:WaitForChild("Config"):WaitForChild("SettingsConfig"))
local Signal = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Signal"))

export type Run = {
	RunId: string,
	PickupSeed: number,
	MaxSpeed: number,
	BaseMaxS: number,
	HardMaxS: number,
	StaminaSeconds: number,
	StartClock: number,
	S: number, -- current corridor distance (written every frame by FlightClient)
	Ox: number,
	Oy: number,
	Stamina: number, -- seconds left
	StaminaMax: number,
	ZoneId: number,
	Timing: string, -- "Perfect" | "Good" | "Miss"
}

local ClientState = {}

ClientState.Player = Players.LocalPlayer
ClientState.Profile = {} :: { [string]: any } -- keys = ProfileTemplate fields (subset sent by the server)
ClientState.Run = nil :: Run?
-- FlightState: "Hub" | "Aiming" | "Timing" | "Launching" | "Flying" | "Diving" | "Revealing"
ClientState.FlightState = "Hub"
ClientState.WorldEvent = nil :: any -- the last WorldEventUpdate
ClientState.Settings = table.clone(SettingsConfig.Defaults) :: { [string]: any } -- SettingsConfig keys

ClientState.Signals = {
	ProfileChanged = Signal.new(), -- (changedKeys: { string })
	FlightStateChanged = Signal.new(), -- (newState: string, oldState: string)
	LaunchResolved = Signal.new(), -- (timing: "Perfect" | "Good" | "Miss", signedOffset: number, streak: number)
	RunStarted = Signal.new(), -- (run: Run)
	PickupCollected = Signal.new(), -- (item: SpawnPlan.Item, effect: table?)
	CloudHit = Signal.new(), -- (item: SpawnPlan.Item)
	ZoneEntered = Signal.new(), -- (zoneId: number, firstTime: boolean)
	StaminaLow = Signal.new(), -- () fired once when stamina < 20%
	RunEnded = Signal.new(), -- (finalS: number, reason: string)
	RevealStarted = Signal.new(), -- (reveal: { finalS, zoneId, rolledPets, newIndexIds, breakthroughReward })
	RevealFinished = Signal.new(), -- ()
	Sfx = Signal.new(), -- (key: string, opts: { [string]: any }?) -> AudioController
	Duck = Signal.new(), -- (on: boolean) -> AudioController (-6 dB music duck)
	Toast = Signal.new(), -- (kind: string, data: { [string]: any }) -> HUD toasts (server Notify + local)
	OpenScreen = Signal.new(), -- (screen: string, args: { [string]: any }?) -> HUDController
	HubActionResult = Signal.new(), -- (action: string, ok: boolean, info: { [string]: any }?)
	WorldEvent = Signal.new(), -- (eventState)
	Saluted = Signal.new(), -- (sourcePlayer: Player, boosted: boolean)
	SettingsChanged = Signal.new(), -- (settings)
	CameraShake = Signal.new(), -- (magnitude: number, duration: number) -> CameraController
	FovPunch = Signal.new(), -- (targetFov: number, duration: number) -> CameraController
}

function ClientState.PlaySfx(key: string, opts: { [string]: any }?)
	ClientState.Signals.Sfx:Fire(key, opts)
end

function ClientState.Toast(kind: string, data: { [string]: any }?)
	ClientState.Signals.Toast:Fire(kind, data or {})
end

function ClientState.SetFlightState(state: string)
	local old = ClientState.FlightState
	if old == state then
		return
	end
	ClientState.FlightState = state
	ClientState.Signals.FlightStateChanged:Fire(state, old)
end

function ClientState.Attr(name: string): any
	return ClientState.Player:GetAttribute(name)
end

return ClientState
