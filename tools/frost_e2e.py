"""Coordinator only (one Play, about five minutes; starts and stops it). A whole visit of Boreas (docs/FROSTFALL.md) on a returning
player's save, the way a player meets it: the window while he is away, his arrival with its film, the free gift, frosty pets traded in and every
reward (the trade, Freeze a Pet and the Olympus Potion with REAL clicks in the window), a flight, the golden cloud picked with a REAL click,
and his farewell.
    python tools/studio_lock.py main -- python tools/frost_e2e.py [phone_20x9] [window]
window = only the window and the Shop's potion (a minute and a half): a trade, one thing bought, the potion's receipt and its film, and the purchase
window that a tap on its card opens. While its product has no number that of 2x Luck is put in its place, in the running game alone.
Pictures and the report go to qa/frost_e2e/. Every check prints PASS / FAIL with its evidence."""
import json, os, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
WINDOW = "window" in sys.argv
sys.argv = [x for x in sys.argv if x != "window"]  # the tools imported below read their own words from it
import pick_probe, studio, studio_win, ui_sweep  # noqa: E402
import workshop_e2e as W  # noqa: E402

DEVICE = next((d for d in ui_sweep.DEVICES if d[0] in sys.argv[1:]), None)
OUT = studio.ROOT / "qa" / "frost_e2e"
sys.argv = [sys.argv[0], str(OUT)]  # cine_clip reads its folder from it
import cine_clip as C  # noqa: E402  real clicks that land where they are aimed, beside a phone's notch too
SAVE = {"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "Landings": 30, "TutorialDone": True, "IntroDone": True,
        "FtueStep": 6, "BestZone": 3, "ClaimedMilestones": {str(z): True for z in range(1, 13)},
        "OwnedPets": {f"u{i}": {"SpeciesId": s, "Rarity": r, "SizeTier": "Normal", "SizeMult": 1, "MutMod": "None", "Level": 1, "AcquiredUnix": 1, "Locked": False}
                      for i, (s, r) in enumerate((("SkyChick", "Common"), ("WindBunny", "Uncommon"), ("CloudPuppy", "Rare"), ("GoldenRobin", "Epic"), ("BalloonPiglet", "Legendary")))}}
COLD = {f"f{i}": {"SpeciesId": s, "Rarity": r, "SizeTier": z, "SizeMult": 1, "MutMod": m, "Level": 1, "AcquiredUnix": 1, "Locked": i == 7}
        for i, (s, r, z, m) in enumerate((("SkyChick", "Common", "Normal", "Flurry"), ("WindBunny", "Uncommon", "Normal", "Flurry"), ("CloudPuppy", "Rare", "Big", "Blizzard"), ("GoldenRobin", "Epic", "Gargantuan", "Flurry"),
                                          ("BalloonPiglet", "Legendary", "Normal", "Borealis"), ("SkyChick", "Common", "Huge", "Blizzard"), ("WindBunny", "Uncommon", "Normal", "Flurry"), ("CloudPuppy", "Rare", "Normal", "Flurry")))}
SAVE["OwnedPets"].update(COLD)  # f7 is a favourite: not for trade
SAVE["PlotSlots"] = [{"PetUid": f"u{i}", "PendingStardust": 0} for i in (4, 3, 2, 1)]  # the pen is full of others
RARE = ("Mythic", "Sacred", "Divine", "Celestial", "Eternal", "Cosmic", "Supreme", "Secret", "Ascended", "Primordial")
AWAY = 50  # seconds until he comes, counted from the loaded profile
LP, check, grab = W.LP, W.check, W.grab

# counts what the server tells this client, from the start
LISTEN = LP + """
local function put(k, v) p:SetAttribute(k, v) end
RS.Remotes.WorldEventUpdate.OnClientEvent:Connect(function(m) put('QAEvent', tostring(m.activeEvent)) put('QAEnds', m.endsAtUnix) end)
RS.Remotes.HubActionResult.OnClientEvent:Connect(function(a, ok, info)
	if a == 'FrostBuy' or a == 'FrostGift' or a == 'FrostTrail' or a == 'FrostTrade' then
		put('QAFrost', a .. ' ' .. tostring(ok) .. ' ' .. Http:JSONEncode(info or {}))
		put('QAFrostN', (p:GetAttribute('QAFrostN') or 0) + 1)
	end
end)
RS.Remotes.PetDropReveal.OnClientEvent:Connect(function(m, _, _, _, _, _, offer)
	if type(m) ~= 'table' then
		for i, s in if type(offer) == 'table' then offer.Slots or {} else {} do if s.God then put('QAGod', i) end end
	elseif m.Phase == 'Result' then
		local out = {}
		for i, q in m.Pets do table.insert(out, string.format('%d %s %s%s', i, tostring(q.SpeciesId), tostring(q.Rarity), if q.Saved then ' saved' else '')) end
		put('QAPickPets', table.concat(out, ', '))
	end
end)
RS.Remotes.ProfileSnapshot.OnClientEvent:Connect(function(s) if type(s) == 'table' and s.Snowflakes ~= nil then put('QASnow', s.Snowflakes) end end)
RS.Remotes.HubAction:FireServer('RequestSnapshot', nil)
return 'LISTEN'"""
# a button on the screen by the words in it: the middle of the first one that is really on screen
FIND = LP + """
local want = string.lower('__WORDS__')
local function shown(g) while g and not g:IsA('LayerCollector') do if g:IsA('GuiObject') and not g.Visible then return false end g = g.Parent end return g ~= nil and g.Enabled end
local vp = workspace.CurrentCamera.ViewportSize
for _, b in p.PlayerGui:GetDescendants() do
	if b:IsA('GuiButton') and b.AbsoluteSize.X > 8 and shown(b) then
		local text = { b:GetFullName() }
		for _, t in b:GetDescendants() do if t:IsA('TextLabel') or t:IsA('TextButton') then table.insert(text, t.Text) end end
		if b:IsA('TextButton') then table.insert(text, b.Text) end
		local at = b.AbsolutePosition + b.AbsoluteSize / 2
		if string.find(string.lower(table.concat(text, ' ')), want, 1, true) and at.X > 0 and at.Y > 0 and at.X < vp.X and at.Y < vp.Y then
			return string.format('AT %d %d %s', at.X, at.Y, b:GetFullName())
		end
	end
end
return 'AT none'"""


# the window's list, scrolled to the row of one card
SCROLL = """for _, l in p.PlayerGui:GetDescendants() do
	local c = l:IsA('ScrollingFrame') and l:FindFirstChild('__CARD__', true)
	if c then l.CanvasPosition += Vector2.new(0, c.AbsolutePosition.Y - l.AbsolutePosition.Y - 8) end
end return 1"""


def client(code):
    return (studio.run(LP + code, "Client").strip().splitlines() or [""])[-1]


def server(code):
    return studio.run(code, "Server").strip()[-300:]


def attr(name):
    return client(f"return tostring(p:GetAttribute('{name}'))")


def wait(cond, seconds):
    """until the Luau condition holds on the client; True when it did"""
    return client(f"local t = os.clock() while os.clock() - t < {seconds} do if {cond} then return 'YES' end task.wait(0.1) end return 'NO'").endswith("YES")


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def click(x, y):
    studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
        {"action": "moveTo", "x": x, "y": y}, {"action": "wait", "wait_time_ms": 200}, {"action": "mouseButtonClick", "mouse_button": "left"}]})


def press(words):
    at = client(FIND.replace(LP, "").replace("__WORDS__", words))
    m = re.search(r"AT (\d+) (\d+) (.+)", at)
    if m:
        C.tap(int(m[1]), int(m[2]))
    return at


def screen(name):
    client(f"p:SetAttribute('QAOpenScreen', '{name}') return 1")
    time.sleep(1.6)


def scroll(card):
    client(SCROLL.replace("__CARD__", card))
    time.sleep(0.5)


def page(name):
    """a tab of the window, clicked"""
    at = press(f".tab_{name}holder.")
    time.sleep(1.2)
    lit = client("local t = {} for _, k in { 'Trade', 'Rewards' } do local f = p.PlayerGui.Screens:FindFirstChild('Body', true):FindFirstChild(k) if f and f.Visible then table.insert(t, k) end end return 'PAGE ' .. table.concat(t, ' ')")
    check(f"a click on the tab opens the page {name}", lit.lower().endswith(name), f"{at[-70:]} | {lit}")


def trade(chosen):
    """taps these pets and the button, with real clicks; checks what he gets against the game's own rule"""
    want = client("local T, P = require(RS.Shared.FrostTrade), nil local f, m = 0, 0 for _, v in {" + ",".join(W.lua({k: COLD[c][k] for k in ("SpeciesId", "SizeTier", "MutMod")}) for c in chosen)
                  + "} do local a, b = T.Worth(v, 1, 1) f += a m += b end return f .. ' ' .. m").split()
    for c in chosen:
        press(f".{c}.tile")
        time.sleep(0.4)
    shot("t_chosen")
    had, cash, pets, n = float(attr("QASnow")), float(attr("Stardust")), int(float(attr("PetCount"))), attr("QAFrostN")
    at = press(".tradeholder.")
    wait(f"tostring(p:GetAttribute('QAFrostN')) ~= '{n}'", 5)
    a = attr("QAFrost")
    time.sleep(0.35)
    shot("t_traded")
    time.sleep(0.8)
    got = float(attr("QASnow")) - had, float(attr("Stardust")) - cash, pets - int(float(attr("PetCount")))
    check(f"{len(chosen)} frosty pets traded with real clicks: the Snowflakes and the money on their cards", "FrostTrade true" in a and got[0] == float(want[0]) and got[1] >= float(want[1]) and got[2] == len(chosen),
          f"{at[-60:]} | {a} | {got} for {want}")  # (the pen's own money comes on top)


def answer(action, payload):
    n = attr("QAFrostN")
    client(f"RS.Remotes.HubAction:FireServer('{action}', {W.lua(payload) if payload else 'nil'}) return 1")
    wait(f"tostring(p:GetAttribute('QAFrostN')) ~= '{n}'", 5)
    return attr("QAFrost")


def shift(seconds):
    """his clock: the next visit (or this one's end) comes in so many seconds"""
    return server("local E = require(game:GetService('ReplicatedStorage').Config.EventsConfig) local now = os.time() + (tonumber(workspace:GetAttribute('FrostShift')) or 0) "
                  f"local s = E.FrostState(os.time()) local to = if s.Active then s.EndsAt else s.NextAt local move = to - os.time() - {seconds} "
                  "workspace:SetAttribute('FrostShift', (tonumber(workspace:GetAttribute('FrostShift')) or 0) + move) return 'moved ' .. move")


def window():
    server("game:GetService('ServerStorage'):SetAttribute('TestFrost', 620) return 1")
    time.sleep(1)
    screen("Frost")
    shot("w_trade")
    press(".allholder.")
    time.sleep(0.5)
    shot("w_all")
    said = client("local t = {} for _, l in p.PlayerGui.Screens:GetDescendants() do if l:IsA('TextButton') and l.Parent.Name == 'TradeHolder' then table.insert(t, l.Label.Text) end end return table.concat(t)")
    check("choose all takes the seven that may go, not the favourite", "TRADE 7 PETS" in said.upper(), said)
    press(".allholder.")
    time.sleep(0.4)
    trade(["f2", "f3", "f4"])  # in sight on a phone, too
    page("rewards")
    shot("w_rewards")
    for card in ("Olympus", "SaveAll", "Luck"):
        scroll(card)
        shot(f"w_rewards_{card}")
    had, n = float(attr("QASnow")), attr("QAFrostN")
    press(".luck.")
    wait(f"tostring(p:GetAttribute('QAFrostN')) ~= '{n}'", 5)
    check("2x Luck bought with a real click", '"Id":"Luck"' in attr("QAFrost") and had - float(attr("QASnow")) == 150, attr("QAFrost")[:120])
    time.sleep(1.5)
    screen("")
    W.idle()
    # the potion's receipt in the Shop, and its film
    screen("Shop")
    client("local l = p.PlayerGui.Screens:FindFirstChild('List', true) local c = l:FindFirstChild('OlympusPotion', true) l.CanvasPosition += Vector2.new(0, c.AbsolutePosition.Y - l.AbsolutePosition.Y - 0.3 * l.AbsoluteSize.Y) return 1")
    time.sleep(0.8)
    shot("w_shop")
    server("game:GetService('ServerStorage'):SetAttribute('TestReceipt', 'OlympusPotion:e2e_1') return 1")
    time.sleep(3.5)
    shot("w_potion_film")
    film = attr("CineState") + " " + client("return tostring(p.PlayerGui.Screens:FindFirstChild('Window', true) == nil)")
    check("its receipt: one potion waits, the Shop closes", attr("GodLuck") == "1" and "true" in film, f"GodLuck {attr('GodLuck')}, {film}, " + server("return tostring(game:GetService('ServerStorage'):GetAttribute('TestReceiptResult'))"))
    W.idle()
    shot("w_golden")
    screen("")
    screen("Shop")
    client("local l = p.PlayerGui.Screens:FindFirstChild('List', true) local c = l:FindFirstChild('OlympusPotion', true) l.CanvasPosition += Vector2.new(0, c.AbsolutePosition.Y - l.AbsolutePosition.Y - 0.3 * l.AbsoluteSize.Y) "
           "RS.Remotes.HubActionResult.OnClientEvent:Connect(function(a, ok, i) if a == 'PromptPurchase' then p:SetAttribute('QASold', tostring(ok) .. ' ' .. tostring(i and (i.Key or i.reason))) end end) return 1")
    time.sleep(0.8)
    at = press(".olympuspotion.hit")
    wait("p:GetAttribute('QASold') ~= nil", 6)
    time.sleep(2)
    shot("w_purchase")
    check("a tap on the Shop's card opens Roblox's purchase window", attr("QASold") == "true OlympusPotion", f"{at[-60:]} | {attr('QASold')}")


def play():
    for _ in range(60):
        if "LOADED" in studio.run(LP + "local t0 = os.clock() while p:GetAttribute('DataLoaded') ~= true and os.clock() - t0 < 60 do task.wait(0.1) end return 'LOADED'", "Client"):
            break
        time.sleep(1)
    wide = None
    if DEVICE:
        res = ui_sweep.set_device(*DEVICE[1:4], "Client").strip()[-60:]
        print(res)
        wide = int(re.search(r"(\d+), \d+\s*$", res)[1])
    studio_win.run("wake")
    client(LISTEN.replace(LP, ""))
    W.idle()
    C.aim()
    if WINDOW:
        return window()
    # --- while he is away
    print(shift(AWAY))
    server("game:GetService('ServerStorage'):SetAttribute('TestFrost', 20000) return 1")
    time.sleep(1.5)
    check("20,000 test Snowflakes arrive", attr("QASnow") == "20000", attr("QASnow"))
    check("the stand is in the world", client("return tostring(workspace:FindFirstChild('FrostStall', true) ~= nil)") == "true", "FrostStall")
    a = answer("FrostGift", None)
    check("no gift while he is away", "false" in a, a)
    screen("Frost")
    shot("1_window_away")
    trade(["f2", "f4"])
    page("rewards")
    shot("1_rewards_away")
    screen("")
    server("game:GetService('ServerStorage'):SetAttribute('TestFrost', 20000) return 1")
    # --- he comes
    came = wait("p:GetAttribute('QAEvent') == 'Frost'", AWAY + 20)
    check("he comes when his clock says so", came, attr("QAEvent"))
    time.sleep(3)
    shot("2_arrival")
    time.sleep(5)
    shot("3_film")
    W.idle()
    time.sleep(1)
    shot("4_hub_in_snow")
    before = float(attr("QASnow"))
    a = answer("FrostGift", None)
    check("the free gift", "FrostGift true" in a and float(attr("QASnow")) == before + 25, f"{a}, {attr('QASnow')} Snowflakes")
    a = answer("FrostGift", None)
    check("... once a visit", "false" in a, a)
    leopard = "none"
    for reward, price in (("Mammoth", 7500), ("Leopard", 3750), ("Frozen", 500), ("Trail", 1000), ("Money", 400), ("Training", 400), ("Luck", 150), ("SaveAll", 250)):
        had = int(float(attr("QASnow")))
        a = answer("FrostBuy", {"Id": reward})
        time.sleep(0.4)
        left = int(float(attr("QASnow")))
        check(f"buy {reward}", "FrostBuy true" in a and had - left == price, f"{had} -> {left}, {a[:160]}")
        if reward == "Leopard" and '"Uid":"' in a:
            leopard = re.search(r'"Uid":"([^"]+)"', a)[1]
    a = answer("FrostBuy", {"Id": "Mammoth"})
    check("one mammoth a season", "false" in a, a)
    on = attr("SnowTrail")
    answer("FrostTrail", {"On": False})
    off = attr("SnowTrail")
    answer("FrostTrail", {"On": True})
    check("the snow trail is on once bought, and goes off and on", (on, off, attr("SnowTrail")) == ("true", "false", "true"), f"{on}, {off}, {attr('SnowTrail')}")
    # --- the stand, its window, a pet frozen and the potion bought with real clicks
    any(W.idle() for _ in range(5))  # the reveals of the three pets come first, and the rest is shown
    client("local s = workspace:FindFirstChild('FrostStall', true) local c = s:GetPivot() workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable "
           "workspace.CurrentCamera.CFrame = CFrame.lookAt((c * CFrame.new(4, 7, -20)).Position, (c * CFrame.new(0, 5.5, 3)).Position) return 1")
    time.sleep(1)
    shot("4_stand")
    client("task.delay(0.3, function() workspace.CurrentCamera.CameraType = Enum.CameraType.Custom end) return 1")
    time.sleep(0.8)
    screen("Frost")
    shot("5_window_here")
    page("rewards")
    scroll("SaveAll")
    shot("5_window_end")
    scroll("Freeze")
    shot("5_window_middle")
    press(".freeze.")
    time.sleep(1.2)
    shot("5_pick")
    press(f".{leopard}.")
    time.sleep(0.4)
    shot("5_picked")
    n = attr("QAFrostN")
    at = press(".yes")
    wait(f"tostring(p:GetAttribute('QAFrostN')) ~= '{n}'", 5)
    a = attr("QAFrost")
    check("Freeze a Pet, picked and bought with real clicks", '"Id":"Freeze"' in a and "true" in a and f'"Uid":"{leopard}"' in a, f"{at[-80:]} | {a[:200]}")
    time.sleep(2)
    shot("5_frozen")
    screen("")
    W.idle()
    screen("Frost")
    page("rewards")
    n = attr("QAFrostN")
    scroll("Olympus")
    at = press(".olympus.")
    wait(f"tostring(p:GetAttribute('QAFrostN')) ~= '{n}'", 5)
    a = attr("QAFrost")
    check("the Olympus Potion, bought with a real click", '"Id":"Olympus"' in a and "true" in a and attr("GodLuck") == "1", f"{at[-80:]} | {a}")
    time.sleep(3)
    shot("6_potion_film")
    time.sleep(3)
    shot("7_potion_luck")
    check("the scene ends and gives him back", W.idle(), attr("CineState"))
    shot("8_golden_glow")
    # --- a flight, the golden cloud, the landing
    client("p.Character:PivotTo(CFrame.new(require(RS.Config.WorldConfig).Hub.LaunchPad + Vector3.new(0, 4, 0))) task.wait(1.5) p:SetAttribute('AutoTest', '1:Perfect') return 1")
    flew = wait("p:GetAttribute('ActiveState') == 'Flying'", 25)
    time.sleep(6)
    shot("9_flight_in_snow")
    client("p:SetAttribute('AutoTest', nil) return 1")  # from here on the player picks
    check("a flight during the visit", flew, attr("ActiveState"))
    pos = "POS none"
    for _ in range(4):
        pos = client(pick_probe.WAIT.replace(pick_probe.LP, ""))
        if not pos.endswith("POS none"):
            break
    god = attr("QAGod")
    shot("10_golden_cloud")
    check("one of the three clouds is the potion's", god in ("1", "2", "3"), f"slot {god}")
    m = re.search(rf"\b{god}:(-?\d+):(-?\d+)", pos)
    if m:
        x, y = int(m[1]), int(m[2]) - int(re.search(r"bar (\d+)", pos)[1])
        if wide:  # clicks count from the screen's edge, the camera's view from the notch inset
            x += (wide - int(re.search(r"vp (\d+)", pos)[1])) // 2
        click(x, y)
        time.sleep(1.2)
        C.go_on()  # the green button
    done = wait("p:GetAttribute('QAPickPets') ~= nil", 30)
    pets = attr("QAPickPets")
    mine = next((x for x in pets.split(", ") if x.startswith(f"{god} ")), "")
    check("its pet is Mythic or rarer, and it is the one he saved", done and any(r in mine for r in RARE) and "saved" in mine, pets)
    check("the potion is used up", wait("p:GetAttribute('GodLuck') == 0", 5), attr("GodLuck"))
    time.sleep(0.5)
    for i in range(4):  # the summary with the landing's pay
        time.sleep(3.5)
        shot(f"11_landing_{i}")
    client("local t = os.clock() while os.clock() - t < 60 and p:GetAttribute('ActiveState') ~= 'Hub' do task.wait(0.2) end return 1")
    W.idle()
    # --- he leaves, by the server's clock
    left = client("return tostring((p:GetAttribute('QAEnds') or 0) - workspace:GetServerTimeNow())")
    print("he stays", left, "s more")
    time.sleep(max(0.0, min(float(left) + 1.5, 300)))
    shot("12_farewell")
    check("he leaves when his clock says so", wait("p:GetAttribute('QAEvent') ~= 'Frost'", 15), attr("QAEvent"))
    time.sleep(6)
    shot("13_hub_after")
    # --- hostile messages at the end, with an empty purse: they pay nothing
    server("game:GetService('ServerStorage'):SetAttribute('TestFrost', 0) return 1")
    time.sleep(1)
    snow = attr("QASnow")
    text = studio.run((studio.ROOT / "tools" / "gates" / "fuzz_remotes.luau").read_text(encoding="utf-8"), "Client")
    m = re.search(r"FUZZ (\{.*\})", text)
    got = json.loads(m[1]) if m else {}
    check("hostile messages gain nothing", bool(got) and got["inGame"] and not got["gained"] and attr("QASnow") == snow, W.scrub(text.strip()[-260:]))


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        W.LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: try again later")
    t0 = time.time()
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
        if WINDOW:
            studio.run("local s = game:GetService('ReplicatedStorage').Config.ShopConfig s.Source = string.gsub(s.Source, '(Key = \"OlympusPotion\", Id = )0,', '%13755204195,') return 1", "Edit")
        studio.call("start_stop_play", {"is_start": True})  # a quarter of an hour from both visits (studio.call)
        play()
        err = W.errors()
        check("no errors on either side", not err["Server"] and not err["Client"], json.dumps(err)[:1500])
    finally:
        if DEVICE:
            studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
        studio.call("start_stop_play", {"is_start": False})
        time.sleep(2)
        W.clear_seed()
        if WINDOW:
            print(studio.sync(["ShopConfig"])[-60:])
        W.LOCK.rmdir()
    bad = [c["check"] for c in W.rep["checks"] if not c["pass"]]
    (OUT / "report.json").write_text(W.scrub(json.dumps(W.rep, indent=1)), encoding="utf-8")
    print(f"FROST E2E {'FAIL: ' + '; '.join(bad) if bad else 'PASS'} ({len(W.rep['checks'])} checks, {time.time() - t0:.0f} s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
