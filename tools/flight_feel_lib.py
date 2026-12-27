"""Shared bits of flight_feel.py and flight_clip.py: wait for the profile, put a test wing on."""
import pathlib, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

LP = "local p = game:GetService('Players').LocalPlayer "
M1 = (pathlib.Path(__file__).resolve().parent / "gates" / "m1_start.luau").read_text(encoding="utf-8")
POWER = {1: 0, 2: 600, 3: 4200, 4: 9000, 5: 30000, 6: 90000, 7: 180000, 8: 300000, 9: 400000, 10: 550000, 11: 700000, 12: 900000, 13: 1200000, 14: 1600000, 15: 2000000, 16: 2500000}
# on the server: a pet on every place of every pen (attributes only, no game data); SIZES = false: Normal ones, true: all nine sizes
FILL = """
local P = require(game:GetService('ReplicatedStorage').Config.PetsConfig)
local i, sizes = 0, {}
for id in P.Sizes do table.insert(sizes, id) end
table.sort(sizes, function(a, b) return P.Sizes[a].Rank < P.Sizes[b].Rank end)
for pl = 1, 8 do
	for k = 1, 10 do
		local d = workspace.Plots['Plot_' .. pl]['Pedestal_' .. k]
		local def = P.List[i % #P.List + 1]
		local size = if SIZES then sizes[i * 4 % #sizes + 1] else 'Normal'
		i += 1
		d:SetAttribute('Unlocked', true) d:SetAttribute('PetScale', P.Sizes[size].Scale) d:SetAttribute('PetSize', size) d:SetAttribute('PetMut', 'None')
		d:SetAttribute('PetRarity', def.Rarity) d:SetAttribute('IncomePerSec', 5) d:SetAttribute('PetSpecies', def.Id)
	end
end
return i"""


def ready():
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            return
        time.sleep(2)


def wing(tier):
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{tier}:{POWER[tier]}') return 1", "Server")
    for _ in range(20):
        if studio.run(LP + "return tostring(p:GetAttribute('EquippedWingTier'))", "Client").strip().endswith(str(tier)):
            break
        time.sleep(1)
    time.sleep(1.5)
