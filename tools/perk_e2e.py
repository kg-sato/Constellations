"""Coordinator only (one Play, about five minutes; starts and stops it). Every pass, product, bundle and level of the Sky Tree, given the game's
own way (the Studio seam TestGrantAllPasses = "VIP,AutoLaunch", the real receipt code with a made-up receipt, the real BuyLevel) and
measured by the real rules before and after.
    python tools/studio_lock.py main -- python tools/perk_e2e.py [case ...]      all of them without a name
    python tools/perk_e2e.py check      without Studio: is there a test for every key of ShopConfig, does all the Luau compile, and does
                                        the test's steering fly past enough rings
  join      the boosts of the last visit run on and end; the time away is paid, and once more by its 2x
  passes    in the training: each pass alone, nothing else moves by it; 2x Training; and without them all is as before
  flights   five flights: 2x Money, 2x Wing Power and Sky Magnet in the air; Save All 3 and Always Save All 3 bought before, during and after
            the choice; the Starter Bundle bought in mid-flight; the bag is full all the time
  products  the boosts, cash packs, bundles and the sky event in the lobby
  tree      all levels of all five ladders
  auto      Auto-Launch by a real click: flies, lands, saves the rarest, comes home and flies again
A line each: PASS or FAIL, before -> after. The report goes to qa/perk_e2e/report.json. Not to be seen with one player: what another
player's screen shows, and a real leave and join (the save comes from the seam TestOldSave)."""
import ast, json, pathlib, re, subprocess, sys, tempfile, time, traceback  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
ARGS, sys.argv = sys.argv[1:], sys.argv[:1]  # first_run_shots reads argv as it is imported
import econ_local, studio, studio_win, frost_e2e as F, workshop_e2e as W  # noqa: E402,E401

OUT = studio.ROOT / "qa" / "perk_e2e"
CASES = ("join", "passes", "flights", "products", "tree", "auto")
COVER = {"MultiPet": "flights", "VIP": "passes", "DoubleStardust": "passes", "DoubleWingPower": "passes", "Training4": "passes", "Training8": "passes", "Training16": "passes", "AutoLaunch": "auto", "LuckyWings": "passes", "SkyMagnet": "flights",
         "LuckPotion15": "products", "StarterBundle": "flights", "ServerSkyEvent": "products", "SaveAllThree": "flights", "CashPack": "products", "CashPackBig": "products",
         "CashPackHuge": "products", "TrainBoost15": "passes", "MoneyBoost15": "products", "ReleaseBundle": "products", "ExplorerBundle": "products", "DoubleBundle": "products",
         "PartyBoost": "products", "DoubleOffline": "join", "Income": "tree", "Luck": "tree"}
AWAY, BOOSTS = 3 * 3600, 85  # seconds away before the visit; seconds from the seeding on that the last visit's boosts still run
SPEED, SECS = 290, 5  # of a test flight: from this speed on the storm clouds cost nothing
S = {"n": 0, "landed": 0.0}  # what the cases keep: a counter, when the last flight landed, the config, the pets
client, server, attr, wait = F.client, F.server, F.attr, F.wait

# the stick of a test flight: first through the middles of the rings, from run.Turn on past them on one side, half the Sky Magnet's
# reach outside of where a ring counts without it
STEER = """
local function stick(run, s, ox, oy, vx, vy)
	local full = math.clamp(run.V * 0.6, 46, 146)
	for j = run.K, #run.Items do
		local it = run.Items[j]
		local t = (it.S - s) / run.V
		if it.Kind == 'Ring' and t > 0.12 then
			local tx = it.Ox
			if it.S > run.Turn then
				run.Side = run.Side or (if it.Ox > 0 then -1 else 1)
				tx += run.Side * (SP.HitRadius(it, run.V) + REACH / 2)
			end
			local d = (1 - math.exp(-7 * t)) / 7
			return math.clamp((tx - ox - vx * d) / (full * (t - d)), -1, 1), math.clamp((it.Oy - oy - vy * d) / (full * 0.7 * (t - d)), -1, 1)
		end
	end
	return 0, 0
end
"""

# the luck of a roll in a section, asked as the odds page did; the server answers four times a second
LUCK = """
local function luckOf(zone)
	for _ = 1, 12 do
		local a = RS.Remotes.GetDropRates:InvokeServer('Zone' .. zone)
		if type(a) == 'table' then return a.luck end
		task.wait(0.3)
	end
	return 0
end
"""

# what the server tells this client, from the start, as JSON in attributes PK<name>, each with its count PK<name>N
LISTEN = LUCK + """
local SP, CM, LM = require(RS.Shared.SpawnPlan), require(RS.Shared.CorridorMath), require(RS.Shared.LuckMath)
local Shop, Zones, Wings, Events = require(RS.Config.ShopConfig), require(RS.Config.ZonesConfig), require(RS.Config.WingsConfig), require(RS.Config.EventsConfig)
local WS = require(RS.Config.WorkshopConfig)
local REACH, T = Shop.PassPerks.SkyMagnet.Reach, Shop.Training
""" + STEER + """
local n = {}
local function put(k, v)
	n[k] = (n[k] or 0) + 1
	p:SetAttribute('PK' .. k, Http:JSONEncode(v))
	p:SetAttribute('PK' .. k .. 'N', n[k])
end
local function state() return p:GetAttribute('ActiveState') or 'Hub' end
local buys = {}
RS.Remotes.HubActionResult.OnClientEvent:Connect(function(a, ok, info)
	info = if type(info) == 'table' then info else {}
	if a == 'Flap' then
		if ok then put('Flap', { Rate = info.Pay / info.Lift / (T.FlapPay + (if info.Mega then T.MegaPay else 0) + (if info.Jackpot then T.JackpotPay else 0)) }) end
	elseif a == 'BuyLevel' then
		table.insert(buys, { Ok = ok, Key = info.Key, Level = info.Level, Why = info.reason })
		put('Buys', buys)
	else
		put('Act' .. a, { Ok = ok, Info = info })
	end
end)
local snap = {}
RS.Remotes.ProfileSnapshot.OnClientEvent:Connect(function(s)
	if type(s) ~= 'table' then return end
	for k, v in s do snap[k] = v end
	local bought = {}
	for _, b in Shop.Bundles do
		for _, q in if b.Pet then snap.OwnedPets or {} else {} do
			if q.SpeciesId == b.Pet then bought[b.Pet] = { Serial = q.Serial, Locked = q.Locked } end
		end
	end
	put('Snap', { Levels = snap.Levels, Train = snap.TrainBoostExpiresUnix, Money = snap.MoneyBoostExpiresUnix, Potion = snap.PotionLuckExpiresUnix, Credits = snap.SaveAllCredits,
		Bundles = snap.Bundles, Offline = snap.Offline, Bought = bought })
end)
RS.Remotes.WorldEventUpdate.OnClientEvent:Connect(function(m) put('World', { Event = m.activeEvent, Ends = m.endsAtUnix }) end)
-- every change of his money
local was, bank = p:GetAttribute('Stardust') or 0, {}
p:GetAttributeChangedSignal('Stardust'):Connect(function()
	local now = p:GetAttribute('Stardust')
	table.insert(bank, { N = (n.Bank or 0) + 1, At = os.clock(), By = now - was })
	was = now
	if #bank > 40 then table.remove(bank, 1) end
	put('Bank', bank)
end)
local function watchWings(c)
	c.ChildAdded:Connect(function(x) if x.Name == 'ConstellationWings' then put('Wings', { State = state() }) end end)
end
if p.Character then watchWings(p.Character) end
p.CharacterAdded:Connect(watchWings)
-- a flight: what he passed and what of it counted, and the luck it was told beside the rule's (SpawnPlan.RingLuck)
local run
RS.Remotes.LaunchConfirmed.OnClientEvent:Connect(function(id, seed, v, base, _, _, intro, glide)
	put('Conf', { Warp = intro and intro.Warp })
	run = nil
	if p:GetAttribute('PKSteer') then
		local items = table.clone((SP.Build(seed)))
		table.sort(items, function(a, b) return a.S < b.S end)
		local by, from = {}, intro and intro.StartS or 0
		for _, it in items do by[it.Id] = it end
		run = { Id = id, V = v, K = 1, Items = items, By = by, Turn = from + (base - from) * 0.42, From = from, Till = base - v * 0.4, Near = {}, In = {}, Got = {}, Luck = 1, Points = 0, Picks = 0, Total = SP.RingsOn(seed, from, base - (glide or 0) * v * LM.GLIDE_PACE) }
	end
end)
RS.Remotes.PickupResult.OnClientEvent:Connect(function(id, item, ok, effect)
	if run and id == run.Id and ok and type(effect) == 'table' then
		run.Got[item] = true
		run.Luck = effect.Luck or run.Luck
		run.Points += if effect.Kind == 'Ring' then SP.RingPoints(effect.Streak) else 0
		run.Picks += if effect.Kind == 'RunLuck' then run.By[item].Amount else 0
	end
end)
local at, flying = nil, false
game:GetService('RunService').RenderStepped:Connect(function(dt)
	local h, r = p.Character and p.Character:FindFirstChild('HumanoidRootPart'), run
	if not r or not h then return end
	if state() ~= 'Flying' then
		if flying then
			flying, at = false, nil
			p:SetAttribute('QASteerX', nil)
			p:SetAttribute('QASteerY', nil)
			task.delay(0.6, function() -- the last answers are on their way
				local function got(list) local k = 0 for _, i in list do k += if r.Got[i] then 1 else 0 end return k end
				put('Fly', { Near = #r.Near, NearGot = got(r.Near), In = #r.In, InGot = got(r.In), Luck = r.Luck, Rule = LM.START_LUCK.Good + SP.RingLuck(r.Points, r.Total) - 1 + r.Picks })
			end)
		end
		return
	end
	local s, ox, oy = CM.toCorridor(h.Position)
	if s < r.From - 30 then return end -- his jump into the sky is not here yet
	flying = true
	local old = at or { s, ox, oy, 0, 0 }
	local a = math.min(1, dt * 12)
	at = { s, ox, oy, old[4] + ((ox - old[2]) / dt - old[4]) * a, old[5] + ((oy - old[3]) / dt - old[5]) * a }
	while r.K <= #r.Items and r.Items[r.K].S <= s do
		local it = r.Items[r.K]
		r.K += 1
		if it.S > old[1] and it.S < r.Till then -- the last ones may come after the server's end of the flight
			local u = (it.S - old[1]) / (s - old[1])
			local out = math.sqrt((old[2] + (ox - old[2]) * u - it.Ox) ^ 2 + (old[3] + (oy - old[3]) * u - it.Oy) ^ 2) - SP.HitRadius(it, r.V)
			if out < -1 then table.insert(r.In, it.Id) elseif out > 1 and out < REACH - 1 then table.insert(r.Near, it.Id) end
		end
	end
	local x, y = stick(r, s, ox, oy, at[4], at[5])
	p:SetAttribute('QASteerX', x)
	p:SetAttribute('QASteerY', y)
end)
-- a landing: Money and Power are what it paid beside the plain pay of this flight without passes and boosts
RS.Remotes.PetDropReveal.OnClientEvent:Connect(function(m, zone, _, _, _, rew, offer)
	if type(m) == 'table' then
		local pets = {}
		for i, q in m.Pets do pets[i] = { Saved = q.Saved, BagFull = q.BagFull, Rarity = q.Rarity, SpeciesId = q.SpeciesId } end
		put('Result', { How = m.How, Saved = m.Saved, Pets = pets })
		return
	end
	local z = Zones.List[zone]
	local surge = if luckOf(zone) > luckOf(#Zones.List) + 0.01 then Events.Surge.StardustMult else 1
	local plain = LM.LandingPay(m * z.StardustPerStud, p:GetAttribute('PKPen') or 0, m, rew.PrevBest) * surge
	put('Pay', { FinalS = m, Money = rew.LandingStardust / math.max(1, plain), Landing = rew.LandingStardust, Power = rew.WingPower / (WS.LANDING_SECONDS * Wings.List[p:GetAttribute('EquippedWingTier')].WingPowerMult * WS.WindOf(p:GetAttribute('BestZone')).Mult),
		RunId = offer and offer.RunId, MaxPicks = offer and offer.MaxPicks })
end)
RS.Remotes.HubAction:FireServer('RequestSnapshot', nil)
return 'LISTEN'"""

CONFIG = """
local Shop, Events, Zones, Wings = require(RS.Config.ShopConfig), require(RS.Config.EventsConfig), require(RS.Config.ZonesConfig), require(RS.Config.WingsConfig)
local mult, add = {}, {}
for i, w in Wings.List do mult[i] = w.WingPowerMult end
local winds = {}
for i, w in require(RS.Config.WorkshopConfig).Winds do winds[i] = w.Mult end
for _, m in Events.Major do add[m.Id] = m.LuckAdd end
local ladders = {}
for _, l in Shop.Ladders do ladders[l.Key] = l.Values end
return Http:JSONEncode({ Perks = { Vip = Shop.PassPerks.VIP, Lucky = Shop.PassPerks.LuckyWings, Magnet = Shop.PassPerks.SkyMagnet }, Money = Shop.PassPerks.DoubleStardust.StardustMult, Power = Shop.TrainPasses[1].Mult,
	Potion = Shop.LuckPotion, Train = Shop.TrainBoost, Boost = Shop.MoneyBoost, Bundles = Shop.Bundles, Ladders = ladders, Mult = mult, Winds = winds, Major = add, Cap = Events.LuckCap, Last = #Zones.List })"""

READ = LUCK + """
local r = { Roll = luckOf(__LAST__), Unix = workspace:GetServerTimeNow() }
for _, k in { 'PenPerSec', 'TrainRate', 'EffectiveLuck', 'BagCapacity', 'MaxPedestals', 'CatchReach', 'VIP', 'PassesOwned', 'Stardust', 'WingPower', 'PetCount', 'WingTier', 'EquippedWingTier', 'BestZone', 'Training', 'ActiveState', 'AutoFly' } do
	r[k] = p:GetAttribute(k)
end
return Http:JSONEncode(r)"""

# the wind over his own Workshop: he walks onto the spot, and a hand that never misses flaps
TRAIN = """
local WC = require(RS.Config.WorldConfig)
local i = tonumber(p:GetAttribute('AssignedPlotIndex')) or 0
if not WC.Plots[i] or not p.Character then return 'no plot' end
p.Character:PivotTo(WC.TrainSpot(i) * CFrame.new(0, 3.4, -6))
task.wait(1.5)
p.Character:PivotTo(WC.TrainSpot(i) + Vector3.new(0, 3.4, 0))
p:SetAttribute('QATrain', 'auto')
local n, t = p:GetAttribute('PKFlapN'), os.clock()
while os.clock() - t < 15 and (p:GetAttribute('Training') ~= true or p:GetAttribute('PKFlapN') == n) do task.wait(0.1) end
return 'training ' .. tostring(p:GetAttribute('Training'))"""

LEAVE = """
local t = os.clock()
while p:GetAttribute('Training') == true and os.clock() - t < 12 do
	p:SetAttribute('QATrain', 'leave')
	task.wait(0.2)
end
p:SetAttribute('QATrain', nil)
task.wait(1)
p.Character:PivotTo(require(RS.Config.WorldConfig).ReturnPoint * CFrame.new(0, 3, 0))
task.wait(0.5)
return tostring(p:GetAttribute('Training'))"""

# nothing plays, and he stands in the hub with the camera behind him
FREE = """
local t, ok = os.clock(), 0
while os.clock() - t < 2.5 do
	local h = p.Character and p.Character:FindFirstChild('HumanoidRootPart')
	local near = h and (h.Position - workspace.CurrentCamera.CFrame.Position).Magnitude < 60
	local film = (p:GetAttribute('CineState') or '') ~= '' or p:GetAttribute('FilmShot') or p:GetAttribute('FilmName')
	ok = if near and not film and p:GetAttribute('ActiveState') == 'Hub' then ok + 0.1 else 0
	if ok >= 0.8 then return 'FREE' end
	task.wait(0.1)
end
local v = workspace.CurrentCamera.ViewportSize
return if p:GetAttribute('FilmName') or p:GetAttribute('FilmShot') then string.format('FILM %d %d', v.X / 2, v.Y / 2) else 'BUSY'"""

RECEIPT = """
local SS = game:GetService('ServerStorage')
SS:SetAttribute('TestReceiptResult', nil)
SS:SetAttribute('TestReceipt', nil)
task.wait(0.1)
SS:SetAttribute('TestReceipt', '__KEY__:__ID__')
local t = os.clock()
while os.clock() - t < 12 and not string.find(tostring(SS:GetAttribute('TestReceiptResult')), '__ID__:', 1, true) do task.wait(0.05) end
return tostring(SS:GetAttribute('TestReceiptResult'))"""

# the pets of the save: the pen's, one for the bag, three to roll, of three rarities of the section where the test flights land (the rarest second), and all species for the index
PETS = """
local P = require(RS.Config.PetsConfig)
local pen, all, by = {}, {}, {}
for _, d in P.List do
	table.insert(all, d.Id)
	local tier = P.Rarities[d.Rarity].Tier
	if d.Section >= 6 and d.Section <= 8 and #pen < 5 then table.insert(pen, d.Id) end
	if d.Section == 5 then by[tier] = by[tier] or d.Id end
end
local roll = {}
for tier = 1, 20 do if by[tier] then table.insert(roll, by[tier]) end end
local HS = game:GetService('HttpService')
return 'SIM' .. HS:JSONEncode({ pen = pen, all = all, roll = { roll[1], roll[#roll], roll[2] } })"""

SIM = """
local SP, CM = require(RS.Shared.SpawnPlan), require(RS.Shared.CorridorMath)
local REACH = require(RS.Config.ShopConfig).PassPerks.SkyMagnet.Reach
""" + STEER + """
local least, lowest = math.huge, math.huge
for _, fps in { 60, 12 } do
	for seed = 1, 100 do
		local items = table.clone((SP.Build(seed * 7919)))
		table.sort(items, function(a, b) return a.S < b.S end)
		local run = { V = SPEED, K = 1, Items = items, Turn = 1000 + SPEED * SECS * 0.42 }
		local s, ox, oy, vx, vy, clock, near, through, dt = 1000, 0, 0, 0, 0, 0, 0, 0, 1 / fps
		while s < 1000 + SPEED * SECS - 1 do
			while items[run.K].S <= s do run.K += 1 end
			local ix, iy = stick(run, s, ox, oy, vx, vy)
			clock += dt
			local v, full, a = SPEED * (1 - (1 - math.clamp(clock / 0.4, 0, 1)) ^ 2), math.clamp(SPEED * 0.6, 46, 146), 1 - math.exp(-7 * dt)
			vx += (ix * full - vx) * a
			vy += (iy * full * 0.7 - vy) * a
			local x0, y0, s0 = ox, oy, s
			ox, oy, vx, vy = CM.softClampOffsets(ox + vx * dt, oy + vy * dt, vx, vy, dt)
			s = math.min(s + v * dt, 1000 + SPEED * SECS)
			for j = run.K, #items do
				local it = items[j]
				if it.S > s then break end
				local u = (it.S - s0) / (s - s0)
				local out = math.sqrt((x0 + (ox - x0) * u - it.Ox) ^ 2 + (y0 + (oy - y0) * u - it.Oy) ^ 2) - SP.HitRadius(it, SPEED)
				near += if out > 1 and out < REACH - 1 then 1 else 0
				through += if out < -1 then 1 else 0
			end
		end
		least, lowest = math.min(least, near), math.min(lowest, through)
	end
end
return 'SIM ' .. least .. ' ' .. lowest"""


# ------------------------------------------------------------------------------------------------ small helpers

def J(name):
    """the last thing LISTEN heard of that name"""
    v = attr("PK" + name)
    return json.loads(v) if v[:1] in "{[" else {}


def heard(name):
    v = attr(f"PK{name}N")
    return int(float(v)) if v != "nil" else 0


def news(name, since, seconds=6):
    """until LISTEN has heard more than `since` of that name; the last of it, or {}"""
    return J(name) if wait(f"(p:GetAttribute('PK{name}N') or 0) > {since}", seconds) else {}


def has(d, key):  # an empty Luau table comes as a list
    return isinstance(d, dict) and key in d


def show(v):
    if isinstance(v, float) and not v.is_integer():
        return f"{v:.3f}" if abs(v) < 100 else f"{v:,.0f}"
    return f"{int(v):,}" if isinstance(v, (int, float)) and not isinstance(v, bool) else str(v)


def line(name, before, after, ok, want=""):
    W.check(name, ok, f"{show(before)} -> {show(after)}" + (f" ({want})" if want else ""))


def near(a, b, part=0.01):
    return abs(a - b) <= part * max(1e-9, abs(b))


def read():
    return {"VIP": False, "PassesOwned": "", "Training": False, "AutoFly": False, **dict.fromkeys(NUMBERS, 0)} | json.loads(client(READ.replace("__LAST__", str(S["C"]["Last"]))))


def passes(*names):
    server(f"game:GetService('ServerStorage'):SetAttribute('TestGrantAllPasses', '{','.join(names)}') return 1")


def levels():
    return {k: int(v) for k, v in dict(J("Snap").get("Levels") or {}).items()}


def receipt(key, again=None, wait_s=12):
    """the real receipt code with a made-up receipt; again = the id of one that Roblox sends a second time. -> its id. It answers when the
    save is done; what was bought works before that (wait_s)"""
    S["n"] += 1
    rid = again or f"perk{int(S['t0'])}_{S['n']}"
    said = server(RECEIPT.replace("__KEY__", key).replace("__ID__", rid).replace("t < 12", f"t < {wait_s}"))
    if wait_s == 12 and "PurchaseGranted" not in said:
        W.check(f"{key}: the receipt is granted", False, said)
    return rid


def jumps(since):
    """the changes of his money after the bank's number `since`"""
    return [e for e in (J("Bank") or []) if e["N"] > since]


def paid(since, amount):
    """the change that is this amount, or this and some of the pen's money in the same moment"""
    top = read()["PenPerSec"] * 7
    return next((e["By"] for e in jumps(since) if amount - 1 <= e["By"] <= amount + top), 0)


def bagged(since, full):
    """what a pet that did not fit into the bag paid: the change nearest to its plain pay or twice that"""
    return min((e["By"] for e in jumps(since)), key=lambda v: min(abs(v - full), abs(v - 2 * full)), default=0)


def act(action, payload="nil"):
    n = heard("Act" + action)
    client(f"RS.Remotes.HubAction:FireServer('{action}', {payload}) return 1")
    return news("Act" + action, n)


def free(limit=30):
    """until no window is open, no film plays and he stands in the hub"""
    client("p:SetAttribute('QAOpenScreen', nil) p:SetAttribute('QAOpenScreen', '') return 1")
    t0 = time.time()
    while time.time() - t0 < limit:
        said = client(FREE)
        if said == "FREE":
            return True
        m = re.match(r"FILM (\d+) (\d+)", said)
        if m:
            F.click(int(m[1]), int(m[2]))  # a click skips a film
    return False


def home(limit=25):
    """the way a player goes home: the setting Skip Pet Reveals, and a click on what still plays. Only if that does not end: the test's seam"""
    if free(limit):
        return
    S["n"] += 1
    server(f"local p = game:GetService('Players'):GetPlayers()[1] game:GetService('ServerStorage'):SetAttribute('TestRun', 'home{S['n']}') "
           "for _ = 1, 60 do if p:GetAttribute('ActiveState') == 'Hub' then break end task.wait(0.1) end return 1")
    free()


def train():
    said = client(TRAIN)
    if "true" not in said:
        W.check("he is in the training", False, said)


def flight(mid=None):
    """a flight of SECS seconds from the third section on; mid = what happens in the middle of it. -> (its landing, what he passed)"""
    time.sleep(max(0, S["landed"] + 9 - SECS - time.time()))  # the server pays one landing in eight seconds
    n, f = heard("Pay"), heard("Fly")
    S["n"] += 1
    client("p:SetAttribute('PKSteer', true) return 1")
    server(f"game:GetService('ServerStorage'):SetAttribute('TestRun', '{1000 + S['n']}:{SPEED}:{SECS}') return 1")
    if mid:
        time.sleep(1.5)
        mid()
    pay = news("Pay", n, 20)
    S["landed"] = time.time()
    client("p:SetAttribute('PKSteer', nil) return 1")
    if not pay.get("RunId"):
        W.check("the flight lands and offers its pets", False, json.dumps(pay) + " " + attr("ActiveState"))
    return pay, news("Fly", f)


def choose(pay, *slots):
    n = heard("Result")
    client(f"RS.Remotes.HubAction:FireServer('ChooseRescue', {{ RunId = '{pay.get('RunId')}', Slots = {{ {', '.join(repr(str(s)) for s in slots)} }} }}) return 1")
    return news("Result", n)


# ------------------------------------------------------------------------------------------------ the cases

def join():
    for _ in range(4):  # the server sends one snapshot in three seconds, and the game itself has just asked
        if J("Snap").get("Train"):
            break
        client("RS.Remotes.HubAction:FireServer('RequestSnapshot', nil) return 1")
        time.sleep(3.2)
    r, s = read(), J("Snap")
    ends = min(s.get(k) or 0 for k in ("Train", "Money", "Potion"))
    W.check("After joining: the last visit's three boosts still run", r["Unix"] < ends, f"{ends - r['Unix']:.0f} s left")
    offer, before = s.get("Offline") or {}, sum(levels().values())
    n, b = heard("ActClaimRestedBonus"), heard("Bank")
    got = act("ClaimRestedBonus").get("Info") or {}
    time.sleep(0.4)
    a, money = read(), got.get("Stardust") or 0
    grown = sum(levels().values())
    line("Time away: the money", offer.get("Money", 0), paid(b, money), money > 0 and near(money, offer.get("Money", 0), 0.02) and paid(b, money) > 0, "what the window shows is what he gets")
    line("Time away: the Wing Power", r["WingPower"], a["WingPower"], got.get("Power", 0) > 0 and near(a["WingPower"] - r["WingPower"], got["Power"]), f"+{show(got.get('Power', 0))}")
    line("Time away: the Sky Tree grows", before, grown, grown == before + len(got.get("Grown") or []) > before, "levels")
    b = heard("Bank")
    rid = receipt("DoubleOffline")
    twice = news("ActClaimRestedBonus", n + 1).get("Info") or {}
    time.sleep(0.4)
    c = read()
    line("2x Time-Away Bonus: the same money once more", money, paid(b, money), twice.get("Times") == 2 and paid(b, money) > 0)
    line("2x Time-Away Bonus: the same Wing Power once more", a["WingPower"], c["WingPower"], near(c["WingPower"] - a["WingPower"], got.get("Power", 0)))
    b = heard("Bank")
    receipt("DoubleOffline", rid)
    line("2x Time-Away Bonus: a receipt sent twice pays once", 0, paid(b, money), paid(b, money) == 0 and near(read()["WingPower"], c["WingPower"]))
    free()
    train()
    S["during"] = {**read(), "Ends": ends}


def boosts_end(within=9999):
    """the second half of join: its boosts end by themselves. Nothing before that has only `within` seconds left"""
    if "during" not in S or S["during"]["Ends"] - read()["Unix"] > within:
        return
    C, d = S["C"], S.pop("during")
    time.sleep(max(0, d["Ends"] - read()["Unix"]) + 2.2)
    r = read()
    line("The last visit's 2x Luck, and it ends", d["Roll"], r["Roll"], near(d["Roll"], r["Roll"] * (1 + C["Potion"]["LuckAdd"]), 0.03), "luck of a roll")
    line("The last visit's 2x Money, and it ends", d["PenPerSec"], r["PenPerSec"], near(d["PenPerSec"], r["PenPerSec"] * C["Money"]), "money a second")
    line("The last visit's 2x Training, and it ends", d["TrainRate"], r["TrainRate"], near(d["TrainRate"], r["TrainRate"] * C["Train"]["Mult"]), "Wing Power a second")


NUMBERS = {"PenPerSec": "money a second", "TrainRate": "Wing Power a second", "Roll": "luck of a roll", "BagCapacity": "bag", "MaxPedestals": "pen places", "CatchReach": "reach"}


def moved(a, b, but=()):
    return [f"{NUMBERS[k]} {show(a[k])} -> {show(b[k])}" for k in NUMBERS if k not in but and abs(a[k] - b[k]) > 0.02 + 0.002 * abs(a[k])]


def one(names, key, want, title):
    """these passes from now on: the number `key` before and after, and no other number may have moved. -> what was read after"""
    a = read()
    passes(*names)
    time.sleep(1.4)
    b = read()
    line(title, a[key], b[key], near(b[key], want(a[key])) and not moved(a, b, (key,)), "; ".join([NUMBERS[key], *("also moved: " + o for o in moved(a, b, (key,)))]))
    return b


def pen_pay(since):
    """the pen's money a second, by the times it was really paid (every five seconds) after the bank's number `since`"""
    wait(f"(p:GetAttribute('PKBankN') or 0) >= {since + 2}", 13)
    e = jumps(since)
    return e[-1]["By"] / (e[-1]["At"] - e[-2]["At"]) if len(e) > 1 else 0


def gain():
    """the Wing Power a second that really comes in, over five seconds: as many flaps as one round of the gauge has"""
    return float(client("local a, t = p:GetAttribute('WingPower'), os.clock() task.wait(5) return tostring((p:GetAttribute('WingPower') - a) / (os.clock() - t))"))


def pass_case():
    C = S["C"]
    if "true" not in attr("Training"):
        free()
        train()
    boosts_end(12)
    one(["LuckyWings"], "Roll", lambda v: v * (1 + C["Perks"]["Lucky"]["LuckAdd"]), "Lucky Wings")
    one([], "Roll", lambda v: v / (1 + C["Perks"]["Lucky"]["LuckAdd"]), "Lucky Wings: gone with the pass")
    one(["SkyMagnet"], "CatchReach", lambda v: C["Perks"]["Magnet"]["Reach"], "Sky Magnet")
    boosts_end(12)
    a = read()  # VIP: luck, and a pen place more that really earns
    spare = f"{{ Uid = 'u5', Slot = {a['MaxPedestals'] + 1} }}"
    no = act("SetPedestals", spare)
    passes("VIP")
    time.sleep(1.4)
    v = read()
    line("VIP: a pen place more", a["MaxPedestals"], v["MaxPedestals"], v["MaxPedestals"] == a["MaxPedestals"] + C["Perks"]["Vip"]["Pedestals"] and no.get("Ok") is False and v["VIP"] is True, "pen places")
    line("VIP: luck", a["Roll"], v["Roll"], near(v["Roll"], a["Roll"] * (1 + C["Perks"]["Vip"]["LuckAdd"]), 0.03), "luck of a roll")
    yes = act("SetPedestals", spare)
    time.sleep(1.4)
    w = read()
    line("VIP: a pet in that place earns", v["PenPerSec"], w["PenPerSec"], yes.get("Ok") is True and w["PenPerSec"] > v["PenPerSec"] * 1.01, "money a second")
    passes()
    time.sleep(1.4)
    x = read()
    line("VIP: without it that pet is back in the bag", w["PenPerSec"], x["PenPerSec"], near(x["PenPerSec"], v["PenPerSec"]) and x["PetCount"] == v["PetCount"], "money a second")
    boosts_end()
    base, bank = read(), heard("Bank")
    f0, g0 = J("Flap").get("Rate", 0), gain()
    b = one(["DoubleWingPower"], "TrainRate", lambda v: v * C["Power"], "2x Wing Power: the training")
    f1, g1 = news("Flap", heard("Flap") + 1).get("Rate", 0), gain()
    for key, mult in (("Training4", 4), ("Training8", 8), ("Training16", 16)):  # the best one counts, they do not multiply
        passes("DoubleWingPower", key)
        time.sleep(1.4)
        now = read()["TrainRate"]
        line(f"{key}: the training", base["TrainRate"], now, near(now, base["TrainRate"] * mult), "Wing Power a second")
    passes("DoubleWingPower")
    time.sleep(1.4)
    line("2x Wing Power: a flap", f0, f1, near(f1, f0 * C["Power"]), "Wing Power of a plain flap, a second")
    line("2x Wing Power: what really comes in", g0, g1, 1.4 < g1 / max(1, g0) < 2.9, "Wing Power a second; every 25 seconds a jackpot")
    rid = receipt("TrainBoost15")
    time.sleep(1.2)
    c, ends = read(), J("Snap")["Train"]
    line("2x Training on top of 2x Wing Power", b["TrainRate"], c["TrainRate"], near(c["TrainRate"], b["TrainRate"] * C["Train"]["Mult"]), "Wing Power a second")
    line("2x Training: its time", 0, ends - c["Unix"], abs(ends - c["Unix"] - C["Train"]["Seconds"]) < 8, "seconds")
    receipt("TrainBoost15", rid)
    receipt("TrainBoost15")
    time.sleep(0.4)
    line("2x Training: bought again it adds its time, a receipt sent twice does not", ends, J("Snap")["Train"], J("Snap")["Train"] - ends == C["Train"]["Seconds"], "ends at")
    passes()
    time.sleep(1.4)
    calm, a = pen_pay(bank), read()
    b = one(["DoubleStardust"], "PenPerSec", lambda v: v * C["Money"], "2x Money: the pen")
    much = pen_pay(heard("Bank"))
    line("2x Money: what the pen really pays", calm, much, near(calm, a["PenPerSec"], 0.12) and near(much, b["PenPerSec"], 0.12), "money a second")
    passes()
    time.sleep(1.4)
    end = read()
    left = moved(base, {**end, "TrainRate": end["TrainRate"] / C["Train"]["Mult"]})
    W.check("Without the passes every number is as before", not left and not end["PassesOwned"], "; ".join(left) or "money, training, luck, bag, places, reach")


def flights():
    C, roll = S["C"], S["pets"]["roll"]
    if "true" in attr("Training"):
        client(LEAVE)
    passes()
    server(f"game:GetService('ServerStorage'):SetAttribute('TestRoll', '{','.join(roll)}') return 1")
    time.sleep(1.4)
    full = float(client(f"return tostring(math.floor(require(RS.Shared.LuckMath).PedestalIncome({{ SpeciesId = '{roll[0]}', SizeTier = 'Normal', MutMod = 'None' }}, 0, 0) * 60 + 0.5))"))
    free()
    r = read()
    client(f"p:SetAttribute('PKPen', {r['PenPerSec']}) return 1")
    W.check("the bag is full for the flights", r["PetCount"] >= r["BagCapacity"], f"{r['PetCount']} of {r['BagCapacity']}")

    # 1: no pass. One pet picked, then Save All 3 bought: the other two come back
    pay1, fly1 = flight()
    b = heard("Bank")
    choose(pay1, 1)
    time.sleep(0.3)
    full1, a, n = bagged(b, full), read(), heard("Result")
    rid = receipt("SaveAllThree")
    got = news("Result", n)
    time.sleep(0.3)
    c = read()
    line("Save All 3, bought after the choice: the other two come back", a["PetCount"], c["PetCount"], got.get("How") == "CallBack" and len(got.get("Saved") or []) == 2 and c["PetCount"] == a["PetCount"] + 2, "pets, into a full bag")
    receipt("SaveAllThree", rid)
    time.sleep(0.3)
    line("Save All 3: a receipt sent twice gives nothing", c["PetCount"], read()["PetCount"], read()["PetCount"] == c["PetCount"] and not J("Snap").get("Credits"), "pets")
    home()

    # 2: 2x Money, 2x Wing Power, Sky Magnet. One picked, then Always Save All 3 bought: the other two come back
    three = ("DoubleStardust", "DoubleWingPower", "SkyMagnet")
    passes(*three)
    pay2, fly2 = flight()
    b = heard("Bank")
    choose(pay2, 1)
    time.sleep(0.3)
    full2, a, n = bagged(b, full), read(), heard("Result")
    passes(*three, "MultiPet")
    got = news("Result", n)
    time.sleep(0.3)
    line("Always Save All 3, bought after the choice: the other two come back", a["PetCount"], read()["PetCount"], len(got.get("Saved") or []) == 2 and read()["PetCount"] == a["PetCount"] + 2, "pets")
    line("2x Money: a landing", pay1.get("Money", 0), pay2.get("Money", 0), near(pay1.get("Money", 0), 1, 0.02) and near(pay2.get("Money", 0), C["Money"], 0.02), "times its plain pay")
    for f in (fly1, fly2):
        line("The golden rings: the run's luck", f.get("Rule", 0), f.get("Luck", 0), near(f.get("Luck", 0), f.get("Rule", 0), 0.02), "times his luck by the rule, and told")
    line("2x Money: a pet that does not fit into the bag", full1, full2, near(full1, full) and near(full2, full * C["Money"]), f"its plain pay is {show(full)}")
    line("2x Wing Power: a flight", pay1.get("Power", 0), pay2.get("Power", 0), near(pay1.get("Power", 0), 1, 0.04) and near(pay2.get("Power", 0), 1, 0.04), "times its plain Wing Power: the pass multiplies the training alone")
    home()

    # 3: Always Save All 3 bought with the choice open
    passes("SkyMagnet")
    pay3, fly3 = flight()
    a, n = read(), heard("Result")
    passes("SkyMagnet", "MultiPet")
    got = news("Result", n)
    time.sleep(0.3)
    line("Always Save All 3, bought at the choice: all three at once", a["PetCount"], read()["PetCount"], len(got.get("Saved") or []) == 3 and read()["PetCount"] == a["PetCount"] + 3, "pets")
    home()

    # 4: Always Save All 3 and the Starter Bundle bought in mid-flight
    passes()
    a, w, b, got4 = read(), heard("Wings"), heard("Bank"), {}

    def mid():
        passes("MultiPet")
        receipt("StarterBundle", wait_s=0.6)
        got4.update(read(), Wings=heard("Wings"))
    pay4, fly4 = flight(mid)
    line("Always Save All 3, bought in the air: this landing saves three", pay1.get("MaxPicks"), pay4.get("MaxPicks"), pay1.get("MaxPicks") == 1 and pay4.get("MaxPicks") == 3, "pets he may pick")
    cash = cash_of("CashPack", a)
    line("Starter Bundle: the Cash Pack", 0, paid(b, cash), paid(b, cash) > 0, f"{show(cash)} money")
    pet = C["Bundles"]["StarterBundle"]["Pet"]
    line("Starter Bundle: its pet, into a full bag", a["PetCount"], got4.get("PetCount"), got4.get("PetCount") == a["PetCount"] + 1 and has(J("Snap").get("Bought"), pet), pet)
    got = choose(pay4, 1, 2, 3)
    line("Always Save All 3: he picks all three", 0, len(got.get("Saved") or []), len(got.get("Saved") or []) == 3, "pets saved")
    home()
    state = J("Wings").get("State")
    line("Starter Bundle: the next wings, on his back only after the landing", a["EquippedWingTier"], read()["EquippedWingTier"], read()["EquippedWingTier"] == a["WingTier"] + 1 and got4.get("Wings") == w and heard("Wings") > w and state == "Hub",
         f"wings {w} times put on before, {got4.get('Wings')} in the air, {heard('Wings')} after it, in: {state}")

    # 5: Save All 3 bought in the hub waits for the next landing
    passes()
    a = read()
    receipt("SaveAllThree")
    time.sleep(0.3)
    line("Save All 3, bought in the lobby: kept for the next landing", 0, J("Snap").get("Credits"), J("Snap").get("Credits") == 1, "kept")
    pay5, fly5 = flight()
    got = choose(pay5, 1)
    time.sleep(0.3)
    line("Save All 3: that landing saves all three and uses it up", a["PetCount"], read()["PetCount"], pay5.get("MaxPicks") == 3 and len(got.get("Saved") or []) == 3 and read()["PetCount"] == a["PetCount"] + 3 and not J("Snap").get("Credits"), "pets")
    home()

    without, magnet = [[sum(f.get(k, 0) for f in fs) for k in ("NearGot", "Near", "InGot", "In")] for fs in ((fly1, fly4, fly5), (fly2, fly3))]
    line("Sky Magnet: rings and pickups just out of reach", f"{without[0]} of {without[1]}", f"{magnet[0]} of {magnet[1]}", without[0] <= 0.15 * without[1] and without[1] >= 3 and magnet[1] >= 3 and magnet[0] >= 0.9 * magnet[1], "caught without and with it")
    line("Rings and pickups in reach count either way", f"{without[2]} of {without[3]}", f"{magnet[2]} of {magnet[3]}", without[2] >= 0.9 * without[3] > 0 and magnet[2] >= 0.9 * magnet[3] > 0, "caught without and with it")
    server("game:GetService('ServerStorage'):SetAttribute('TestRoll', nil) return 1")


def cash_of(key, r):
    """what a cash pack pays now, by the rule the Shop's card uses"""
    return float(client(f"return tostring(require(RS.Config.EventsConfig).Gift(require(RS.Config.ShopConfig).CashPacks.{key}, p:GetAttribute('BestZone'), {r['PenPerSec']}))"))


def products():
    C = S["C"]
    if "true" in attr("Training"):
        client(LEAVE)
    passes()
    time.sleep(1.4)

    def timed(key, field, seconds, rid=None):
        """a receipt, and by how much the end of that boost moved"""
        was = max(J("Snap").get(field) or 0, int(read()["Unix"]))
        rid = receipt(key, rid)
        time.sleep(0.3)
        return rid, was, J("Snap").get(field) or 0, abs((J("Snap").get(field) or 0) - was - seconds) <= 3

    # luck first: nothing else changes the luck until the sky event
    a = read()
    rid, _, ends, ok = timed("LuckPotion15", "Potion", C["Potion"]["Seconds"])
    time.sleep(1.2)
    b = read()
    line("2x Luck", a["Roll"], b["Roll"], near(b["Roll"], a["Roll"] * (1 + C["Potion"]["LuckAdd"])) and ok, f"luck of a roll, for {C['Potion']['Seconds']} s")
    receipt("LuckPotion15", rid)
    _, was, now, ok = timed("LuckPotion15", "Potion", C["Potion"]["Seconds"])
    line("2x Luck: bought again it adds its time and no luck, a receipt sent twice nothing", was, now, ok and was == ends and near(read()["Roll"], b["Roll"]), "ends at")

    for key in ("CashPack", "CashPackBig", "CashPackHuge"):
        r, n = read(), heard("Bank")
        want, rid = cash_of(key, r), receipt(key)
        time.sleep(0.3)
        got, m = paid(n, want), heard("Bank")
        receipt(key, rid)
        time.sleep(0.3)
        line(f"{key}: once", 0, got, got > 0 and paid(m, want) == 0, f"{show(want)} money; the receipt sent twice: {show(paid(m, want))}")

    a = read()
    rid, _, ends, ok = timed("MoneyBoost15", "Money", C["Boost"]["Seconds"])
    time.sleep(1.2)
    b = read()
    line("15 minutes of 2x Money", a["PenPerSec"], b["PenPerSec"], near(b["PenPerSec"], a["PenPerSec"] * C["Money"]) and ok, "money a second")
    receipt("MoneyBoost15", rid)
    _, was, now, ok = timed("MoneyBoost15", "Money", C["Boost"]["Seconds"])
    line("15 minutes of 2x Money: bought again it adds its time, a receipt sent twice nothing", was, now, ok and was == ends, "ends at")
    one(["DoubleStardust"], "PenPerSec", lambda v: v, "2x Money, the pass on top of the boost: still two times")
    passes()

    t = J("Snap").get("Train") or 0
    _, was, now, ok = timed("PartyBoost", "Money", C["Boost"]["Seconds"])
    line("Party Boost: 2x Money for longer", was, now, ok, "ends at")
    was, now = max(t, int(read()["Unix"])), J("Snap").get("Train") or 0
    line("Party Boost: 2x Training for longer", was, now, abs(now - was - C["Train"]["Seconds"]) <= 3, "ends at")

    for key in ("ExplorerBundle", "ReleaseBundle"):
        B, r, n, w = C["Bundles"][key], read(), heard("Bank"), heard("Wings")
        left = attr_of_storage(f"Left_{key}")
        want = cash_of(B["Cash"], r)
        rid, was, now, ok = timed(key, "Train", B["TrainSeconds"])
        time.sleep(0.8)
        a = read()
        line(f"{key}: the cash", 0, paid(n, want), paid(n, want) > 0, f"{show(want)} money")
        line(f"{key}: 2x Training", was, now, ok, f"ends {B['TrainSeconds']} s later")
        if B.get("Wings"):
            line(f"{key}: the next wings, on his back", r["EquippedWingTier"], a["EquippedWingTier"], a["EquippedWingTier"] == r["WingTier"] + 1 and heard("Wings") > w, "tier")
        if B.get("Pet"):
            q = (J("Snap").get("Bought") or {}).get(B["Pet"]) or {}
            line(f"{key}: its pet, with a number and locked", r["PetCount"], a["PetCount"], a["PetCount"] == r["PetCount"] + 1 and q.get("Serial") and q.get("Locked") is True, f"{B['Pet']} number {q.get('Serial')}")
            line(f"{key}: one less in the world", left, attr_of_storage(f"Left_{key}"), float(left) - 1 == float(attr_of_storage(f"Left_{key}")), "left")
        receipt(key, rid)
        time.sleep(0.3)
        c = read()
        line(f"{key}: a receipt sent twice gives nothing", a["PetCount"], c["PetCount"], c["PetCount"] == a["PetCount"] and c["WingTier"] == a["WingTier"] and J("Snap").get("Train") == now, "pets")

    a = read()
    receipt("DoubleBundle")
    time.sleep(1.2)
    b = read()
    line("2x Bundle: both passes for ever", a["PassesOwned"] or "none", b["PassesOwned"], set(C["Bundles"]["DoubleBundle"]["Passes"]) <= set((b["PassesOwned"] or "").split(",")), "")

    a, was = read(), J("World")
    receipt("ServerSkyEvent")
    time.sleep(1.3)
    b, now = read(), J("World")
    more = (1 + C["Major"].get(now.get("Event") or "", 0)) / (1 + C["Major"].get(was.get("Event") or "", 0))
    line("Server Sky Event", was.get("Event") or "none", now.get("Event") or "none", bool(now.get("Event")) and near(b["Roll"], a["Roll"] * more) and now["Ends"] > max(was.get("Ends") or 0, b["Unix"]) + 60,
         f"luck of a roll {show(a['Roll'])} -> {show(b['Roll'])}, for {now.get('Ends', 0) - b['Unix']:.0f} s")
    free(40)


def attr_of_storage(name):
    return client(f"return tostring(RS:GetAttribute('{name}'))")


def tree():
    C, L = S["C"], S["C"]["Ladders"]
    free()
    train()
    a, have = read(), levels()
    first = {k: have.get(k, 0) for k in L}
    at = dict(first)
    n = a["PetCount"]
    server(TEST_PET.replace("__PET__", S["pets"]["pen"][4]))
    line("Bag: a gift that does not fit", n, read()["PetCount"], n < a["BagCapacity"] or read()["PetCount"] == n, "pets")
    want = {"Income": lambda lv: a["PenPerSec"] * L["Income"][lv] / L["Income"][first["Income"]],
            "Luck": lambda lv: a["Roll"] * L["Luck"][lv] / L["Luck"][first["Luck"]]}
    key_of = {"Income": "PenPerSec", "Luck": "Roll"}
    rate = C["Mult"][a["EquippedWingTier"] - 1] * C["Winds"][max(a["BestZone"], 1) - 1] * (C["Power"] if "DoubleWingPower" in (a["PassesOwned"] or "") else 1) * (C["Train"]["Mult"] if (J("Snap").get("Train") or 0) > a["Unix"] + 60 else 1)
    line("Training: the wings, the wind, the passes and the boost", rate, a["TrainRate"], near(a["TrainRate"], rate), "Wing Power a second by the rule, and read")
    while True:
        up = [k for k in L if at[k] < len(L[k]) - 1]
        if not up:
            break
        b = heard("Buys")
        client(" ".join(f"RS.Remotes.HubAction:FireServer('BuyLevel', {{ Key = '{k}' }})" for k in up) + " return 1")
        said = {e.get("Key"): e for e in (news("Buys", b + len(up) - 1) or [])[-len(up):]}
        time.sleep(1.15)
        r = read()
        sold = [k for k in up if said.get(k, {}).get("Ok") is True]
        if len(sold) < len(up):
            W.check(f"The pen and the tree sell their next levels ({', '.join(up)})", False, json.dumps(said))
            break
        for k in sold:
            was, at[k] = want[k](at[k]), at[k] + 1
            ok = near(r[key_of[k]], want[k](at[k]), 0.004)
            line(f"{k} level {at[k]}", was, r[key_of[k]], ok, NUMBERS[key_of[k]] + ("" if ok else f"; wanted {show(want[k](at[k]))}, bought: {json.dumps(said.get(k))}"))
    b, r = heard("Buys"), read()
    client(" ".join(f"RS.Remotes.HubAction:FireServer('BuyLevel', {{ Key = '{k}' }})" for k in L) + " return 1")
    last = (news("Buys", b + len(L) - 1) or [])[-len(L):]
    time.sleep(0.4)
    W.check("Above the last level nothing is sold", len(last) == len(L) and all(e["Ok"] is False for e in last) and read()["Stardust"] >= r["Stardust"], "; ".join(sorted({str(e.get("Why")) for e in last})))
    r = read()
    server(TEST_PET.replace("__PET__", S["pets"]["pen"][4]))
    time.sleep(1.4)
    e = read()
    line("Better Pen: its bag and its one space more: now that gift fits, and earns in the new pen place", r["PetCount"], e["PetCount"], e["PetCount"] == r["PetCount"] + 1 and e["PenPerSec"] > r["PenPerSec"] * 1.01, f"pets; money a second {show(r['PenPerSec'])} -> {show(e['PenPerSec'])}")
    client(LEAVE)


# a gift through the seam TestPet: into the first free pen place, or money if the bag is full
TEST_PET = """
local SS = game:GetService('ServerStorage')
SS:SetAttribute('TestPet', nil)
task.wait(0.1)
SS:SetAttribute('TestPet', '__PET__:Normal')
task.wait(0.4)
return 1"""


def auto():
    if "true" in attr("Training"):
        client(LEAVE)
    passes()
    server(f"game:GetService('ServerStorage'):SetAttribute('TestRoll', '{','.join(S['pets']['roll'])}') return 1")
    no = act("AutoFly", "{ On = true }")
    passes("AutoLaunch")
    free()
    line("Auto-Launch: the server takes the switch only with the pass", no.get("Ok"), "AutoLaunch" in (read()["PassesOwned"] or ""), no.get("Ok") is False and "AutoLaunch" in (read()["PassesOwned"] or ""), json.dumps(no.get("Info")))
    conf, res = heard("Conf"), heard("Result")
    client("p.Character:PivotTo(CFrame.new(require(RS.Config.WorldConfig).Hub.LaunchPad + Vector3.new(0, 4, 0))) return 1")
    time.sleep(2)
    at = F.press("auto: off")
    on = wait("p:GetAttribute('AutoFly') == true", 4)
    line("Auto-Launch: a click on its switch", "off", "on" if on else "off", on, at[-70:])
    up = news("Conf", conf, 15)
    line("Auto-Launch: it launches by itself", conf, heard("Conf"), bool(up) or heard("Conf") > conf, "launches")
    got = news("Result", res, 60)
    saved = [q["SpeciesId"] for q in got.get("Pets") or [] if q.get("Saved")]
    line("Auto-Launch: it lands and saves the rarest", ", ".join(q["SpeciesId"] for q in got.get("Pets") or []), ", ".join(saved), S["pets"]["roll"][1] in saved, f"{got.get('How')}; the rarest is {S['pets']['roll'][1]}")
    again = wait(f"(p:GetAttribute('PKConfN') or 0) > {conf + 1}", 45)
    line("Auto-Launch: it comes home and launches again", conf + 1, heard("Conf"), again, "launches")
    passes()


RUN = dict(zip(CASES, (join, pass_case, flights, products, tree, auto)))


# ------------------------------------------------------------------------------------------------ the save, the run, the check without Studio

def save(cases):
    now, pets = int(time.time()), S["pets"]
    own = [*pets["pen"][:4], pets["roll"][0], pets["pen"][4], *([pets["roll"][0]] * 44)]  # u0 .. u3 in the pen, u5 for the place more; 50 of 50
    data = {"WingPower": 1e6, "WingPowerLifetime": 1e11, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 1e15, "TotalFlights": 60, "Landings": 60, "TutorialDone": True, "IntroDone": True,
            "FtueStep": 6, "BestZone": 8, "SeenZone": 8, "BestDistance": 30000, "ClaimedMilestones": {str(z): True for z in range(1, 9)}, "BagCapacity": 50, "MaxPedestals": 4,
            "Workshop": {"WingSize": 16, "TopSpeed": 16, "Glide": 16}, "Settings": {"AutoSkip": True, "ReducedMotion": True}, "UnlockedIndexIds": {i: True for i in pets["all"]},
            "OwnedPets": {f"u{i}": {"SpeciesId": s, "Rarity": "Common", "SizeTier": "Normal", "SizeMult": 1, "MutMod": "None", "Level": 1, "AcquiredUnix": 1, "Locked": False} for i, s in enumerate(own)},
            "PlotSlots": {str(i + 1): {"PetUid": f"u{i}", "PendingStardust": 0, "LastTickUnix": 1} for i in range(4)}}
    if "join" in cases:
        data |= {"LastLogoutUnix": now - AWAY, **{k: now + BOOSTS for k in ("PotionLuckExpiresUnix", "TrainBoostExpiresUnix", "MoneyBoostExpiresUnix")}}
    return json.dumps(data)


def main(cases):
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    S["pets"] = json.loads(econ_local.run(PETS).split("SIM", 1)[1])
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        W.LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: try again later")
    S["t0"], mine = time.time(), False
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(save(cases))}) return 1", "Edit")
        studio.call("start_stop_play", {"is_start": True})
        mine = True
        for _ in range(60):
            if "LOADED" in studio.run(W.LP + "local t = os.clock() while p:GetAttribute('DataLoaded') ~= true and os.clock() - t < 60 do task.wait(0.1) end return 'LOADED'", "Client"):
                break
            time.sleep(1)
        studio_win.run("wake")
        if client(LISTEN) != "LISTEN":
            sys.exit("the test's ears do not work: " + studio.run(W.LP + LISTEN, "Client")[-400:])
        S["C"] = json.loads(client(CONFIG))
        wait("p:GetAttribute('PKSnap') ~= nil and p:GetAttribute('PenPerSec') ~= nil", 8)
        for c in cases:
            t = time.time()
            print(f"--- {c}", flush=True)
            try:
                RUN[c]()
                if c == "join" and "passes" not in cases:
                    boosts_end()
            except Exception:  # one case that breaks off must not cost the others
                W.check(f"{c}: the test runs to its end", False, W.scrub(traceback.format_exc()[-900:]))
                passes()
                home(5)
            print(f"    {time.time() - t:.0f} s", flush=True)
        err = W.errors()
        W.check("no errors on either side", not err["Server"] and not err["Client"], json.dumps(err)[:1500])
    finally:
        if mine:  # never stop a Play the owner began in the meantime
            studio.call("start_stop_play", {"is_start": False})
            time.sleep(2)
        W.clear_seed()
        W.LOCK.rmdir()
    bad = [c["check"] for c in W.rep["checks"] if not c["pass"]]
    (OUT / "report.json").write_text(W.scrub(json.dumps(W.rep, indent=1)), encoding="utf-8")
    print(f"PERKS {'FAIL: ' + '; '.join(bad) if bad else 'PASS'} ({len(W.rep['checks'])} checks, {time.time() - S['t0']:.0f} s)")
    sys.exit(1 if bad else 0)


def text_of(node):
    """the Luau text of an argument in this file; a value filled in at run time reads as x1"""
    if isinstance(node, ast.Constant):
        return str(node.value)
    if isinstance(node, ast.JoinedStr):
        return "".join("x1" if isinstance(v, ast.FormattedValue) else v.value for v in node.values)
    if isinstance(node, ast.BinOp):
        a, b = text_of(node.left), text_of(node.right)
        return a and b and a + b
    return None


def offline():
    bad = []
    keys = set(json.loads(econ_local.run("""
local S, HS, out = require(RS.Config.ShopConfig), game:GetService('HttpService'), {}
for _, list in { S.Passes, S.Products, S.Ladders } do for _, d in list do table.insert(out, d.Key) end end
return 'SIM' .. HS:JSONEncode(out)""").split("SIM", 1)[1]))
    if keys != set(COVER):
        bad.append(f"without a test: {sorted(keys - set(COVER))}; no longer in ShopConfig: {sorted(set(COVER) - keys)}")
    code = {n: v for n, v in globals().items() if n.isupper() and isinstance(v, str) and "local " in v and n not in ("SIM", "PETS")}
    for node in ast.walk(ast.parse(pathlib.Path(__file__).read_text(encoding="utf-8"))):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") in ("client", "server") and text_of(node.args[0]):
            code[f"line {node.lineno}"] = text_of(node.args[0])
    for name, text in code.items():
        with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as t:
            t.write(W.LP + re.sub(r"__[A-Z]+__", "1", text))
        r = subprocess.run([str(econ_local.LUAU.with_name("luau-compile.exe")), "--binary", t.name], capture_output=True)
        pathlib.Path(t.name).unlink()
        if r.returncode:
            bad.append(f"{name}: {(r.stderr + r.stdout)[-200:]}")
    pets = json.loads(econ_local.run(PETS).split("SIM", 1)[1])
    if len(pets["pen"]) < 5 or len(set(pets["roll"])) < 3:
        bad.append(f"too few pets for the save: {pets['pen']} {pets['roll']}")
    near_, through = map(int, econ_local.run(SIM.replace("SPEED", str(SPEED)).replace("SECS", str(SECS))).split("SIM ")[1].split())
    if near_ < 1 or through < 5:
        bad.append(f"the steering passes only {near_} rings just out of reach and {through} in reach")
    print("\n".join(bad) or f"PERKS CHECK PASS: {len(keys)} keys, {len(code)} Luau texts; a flight passes at least {near_} rings just out of reach and {through} in reach")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    want = ARGS
    if want == ["check"]:
        offline()
    if set(want) - set(CASES):
        sys.exit(f"cases: {' '.join(CASES)}, or check")
    main([c for c in CASES if not want or c in want])
