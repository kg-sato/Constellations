"""Pictures, without Studio, of every place that shows a boost, cash, Save All or Sky Event card with its own sign in rows: the Shop, the event
shop, the offer card, the cards of the bar of effects, CALL THEM BACK and the Time Away window's 2x. tools/ui_paint.py runs the real HUD.
    python tools/shop_preview.py <out folder> [name ...]"""
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import ui_paint
from PIL import Image

PC, PHONE = ((1920, 1080), False), ((780, 341), True)  # the 20 : 9 phone of the Play tests in the engine's own px, its lower inset taken off
HUD = ui_paint.STATE + """
LP:SetAttribute("Stardust", 0) LP:SetAttribute("TutorialDone", true)
local State = require(LP.PlayerScripts.ClientState)
local ctx = { State = State, Get = function() return nil end }
local HUD = require(LP.PlayerScripts.HUDController)
task.spawn(function() HUD.Init(ctx) end)
RUN(1)
task.spawn(function() HUD.Start(ctx) end)
local function open(name, y)
	task.spawn(function() require(LP.PlayerScripts.UI.ScreenManager).Open(name) end)
	RUN(2)
	local list = PLAYERGUI.Screens:FindFirstChildWhichIsA("ScrollingFrame", true)
	if y and list then
		list.CanvasPosition = Vector2.new(0, y * (list.AbsoluteCanvasSize.Y - list.AbsoluteWindowSize.Y))
		RUN(1.5)
	end
end
-- Frostfall's window with n frosty pets to trade, so many Snowflakes, k of them chosen, on this page
local function frost(n, flakes, k, tab, more)
	local P, ids = require(game:GetService("ReplicatedStorage").Config.PetsConfig), State.Profile
	local looks, sizes = { "Flurry", "Flurry", "Blizzard", "Flurry", "Borealis" }, { "Normal", "Normal", "Huge", "Normal", "Gargantuan", "Big", "Normal" }
	local long = {} -- the longest names first
	for _, def in P.List do table.insert(long, def) end
	table.sort(long, function(a, b) return if #a.Name ~= #b.Name then #a.Name > #b.Name else a.Id < b.Id end)
	ids.OwnedPets, ids.PlotSlots, ids.EquippedPets, ids.Airship = {}, {}, {}, { Crew = {} }
	for i = 1, n do
		local def = long[(i - 1) * (if more then 1 else 9) % #long + 1]
		ids.OwnedPets["p" .. i] = { SpeciesId = def.Id, Rarity = def.Rarity, SizeTier = sizes[i % #sizes + 1], MutMod = looks[i % #looks + 1] }
	end
	ids.Snowflakes, ids.FrostBought = flakes, if more then { Mammoth = 1e9, Leopard = 1e9, Trail = 1 } else {}
	if more then ids.Trails = { Snow = true } LP:SetAttribute("PassesOwned", "DoubleStardust,MultiPet") end
	open("Frost")
	local function press(name) for _, b in PLAYERGUI.Screens:GetDescendants() do if b.Name == name and b:IsA("TextButton") then b.Activated:Fire() break end end RUN(0.6) end
	RUN(1)
	if tab then press("Tab_" .. tab) RUN(1.5) end
	if k == 0 then press("All") end
	for i = 1, k or 0 do press("Tile") break end
end
local function here() -- Boreas is in the hub, for four minutes more
	local E = require(game:GetService("ReplicatedStorage").Config.EventsConfig)
	local was = E.FrostState
	E.FrostState = function(now, start)
		local st = was(now, start)
		st.Active, st.EndsAt = true, now + 240
		return st
	end
end
local function down(y)
	local list for _, l in PLAYERGUI.Screens:GetDescendants() do if l:IsA("ScrollingFrame") and l.Name == "List" then list = l end end
	list.CanvasPosition = Vector2.new(0, y * (list.AbsoluteCanvasSize.Y - list.AbsoluteWindowSize.Y)) RUN(1.5)
end
local function boost(key, slot)
	State.Profile[key] = os.time() + 760
	RUN(1.5)
	PLAYERGUI.HUD.Events:FindFirstChild(slot, true).MouseEnter:Fire()
	RUN(0.6)
end
local function offer(kind)
	local OfferCard = require(LP.PlayerScripts.UI.OfferCard)
	LP:SetAttribute("QAOffer", kind)
	game:GetService("RunService").IsStudio = function() return true end
	RUN(1.5)
end
"""
SHOTS = {
    "shop_1_top": 'open("Shop", 0)', "shop_1b_featured": 'open("Shop", 0.24)', "shop_2_boosts": 'open("Shop", 0.42)', "shop_3_passes": 'open("Shop", 1)',
    "shop_4_save_all": 'open("Shop", 0) RUN(5.2)', "shop_5_sky_event": 'open("Shop", 0) RUN(15.4)',
    "frost_1_trade": 'frost(9, 245, 1)', "frost_2_empty": 'frost(0, 0)', "frost_2b_here": 'here() frost(0, 0)', "frost_4b_here": 'here() frost(3, 620, nil, "Rewards")', "frost_3_worst": 'frost(40, 12345, 0, nil, true)',
    "frost_4_rewards": 'frost(3, 620, nil, "Rewards")', "frost_5_potion": 'frost(3, 620, nil, "Rewards") down(0.5)', "frost_6_end": 'frost(3, 620, nil, "Rewards") down(1)',
    "frost_7_owned": 'frost(3, 12345, nil, "Rewards", true) down(0.5)', "frost_8_owned_end": 'frost(3, 12345, nil, "Rewards", true) down(1)',
    "offer_upgrade": 'offer("Level")', "offer_train": 'offer("Train")', "offer_wings": 'offer("Wing")',
    "tip_training": 'boost("TrainBoostExpiresUnix", "Training")', "tip_money": 'boost("MoneyBoostExpiresUnix", "Money")', "tip_luck": 'boost("PotionLuckExpiresUnix", "Luck")',
    "call_back": 'LP:SetAttribute("ActiveState", "Hub") require(LP.PlayerScripts.UI.RescueUI).ShowCallBack(8, { Pets = {}, Buy = function() end }) RUN(1.2)',
}


def shot(job):
    name, (size, touch), out = job
    tag = "phone" if touch else "pc"
    dumps, rest = ui_paint.run(HUD + SHOTS[name] + '\nDUMP("a")', size, touch, safe=47 if touch else 0)
    lines = [f"{tag}_{name}: {r}" for r in rest[:6]]
    if "a" in dumps:
        p = ui_paint.Painter(size)
        im = p.paint(dumps["a"])
        (im.resize((size[0] * 2, size[1] * 2), Image.LANCZOS) if touch else im).save(out / f"{tag}_{name}.png")
    return "\n".join(lines)


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    names = [n for n in SHOTS if not sys.argv[2:] or any(a in n for a in sys.argv[2:])]
    with ThreadPoolExecutor(6) as pool:
        for text in pool.map(shot, [(n, d, out) for n in names for d in (PC, PHONE)]):
            if text:
                print(text)
