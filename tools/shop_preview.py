"""Pictures, without Studio, of every place that shows a boost, cash, Save All or Sky Event card with its own sign in rows: the Shop, the event
shop, the offer card, the cards of the bar of effects, CALL THEM BACK and the Time Away window's 2x. tools/ui_paint.py runs the real HUD.
    python tools/shop_preview.py <out folder> [name ...]"""
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import ui_paint
from PIL import Image

PC, PHONE = ((1920, 1080), False), ((915, 412), True)  # a 20 : 9 phone in the engine's own px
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
local function boost(key, slot)
	State.Profile[key] = os.time() + 760
	RUN(1.5)
	PLAYERGUI.HUD.Effects:FindFirstChild(slot, true).MouseEnter:Fire()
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
    "shop_1_top": 'open("Shop", 0)', "shop_2_boosts": 'open("Shop", 0.42)', "shop_3_passes": 'open("Shop", 1)',
    "shop_4_save_all": 'open("Shop", 0) RUN(5.2)', "shop_5_sky_event": 'open("Shop", 0) RUN(15.4)',
    "event_shop": 'open("Frost", 1)', "offer_upgrade": 'offer("Level")', "offer_train": 'offer("Train")', "offer_wings": 'offer("Wing")',
    "tip_training": 'boost("TrainBoostExpiresUnix", "Training")', "tip_money": 'boost("MoneyBoostExpiresUnix", "Money")', "tip_luck": 'boost("PotionLuckExpiresUnix", "Luck")',
    "call_back": 'LP:SetAttribute("ActiveState", "Hub") require(LP.PlayerScripts.UI.RescueUI).ShowCallBack(8, { Pets = {}, Buy = function() end }) RUN(1.2)',
}


def shot(job):
    name, (size, touch), out = job
    tag = "phone" if touch else "pc"
    dumps, rest = ui_paint.run(HUD + SHOTS[name] + '\nDUMP("a")', size, touch)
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
