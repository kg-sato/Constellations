"""The speed help in the real game: flights steered by a child's hands (tools/flight_reach.py's child: knows a ring 0.45 s after it is
drawn, turns to the next one in 0.25 s, aims 4 studs wrong, swerves round a storm cloud that would cost him), counted and filmed.
    python tools/studio_lock.py <name> -- python tools/flight_wind.py <tag> [<tier>:<top speed level>:<best section> ...] [phone] [forge] [keys] [calm] [half] [dry]
One flight a spec (default 2:0:3 and 12:12:12), each in a Play of its own: a landing plays a minute of film. Prints per flight what the game did: speed, rings and coins passed and
caught, storm clouds in his way, blown apart and hit, dashes and what the ring on the dash's beat said, frame rate, and the server's
distance and pay. forge = every ring he misses is claimed all the same, and claims for rings far ahead, made-up ones and a cloud: prints
what the server believed, no film. blind = no film (the frame rate without the recorder). keys = the first dash and its ring are real key presses (E, E too early, E on the beat). calm = Reduced Motion; half = only from the ninth second on.
In qa/flight/: <tag>_t<tier>.mp4 with a sheet of the whole flight. dry = no Play: only the sheets again."""
import json, os, pathlib, re, shutil, subprocess, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import review_play, studio, studio_win, ui_sweep  # noqa: E401,E402
import flight_feel_lib as fl  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "flight"
FF = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
A = sys.argv[1:]
TAG = A[0]
SPECS = [tuple(int(x) for x in a.split(":")) for a in A[1:] if re.fullmatch(r"\d+:\d+:\d+", a)] or [(2, 0, 3), (12, 12, 12)]
LP = "local p = game:GetService('Players').LocalPlayer "
SAVE = {"WingPower": 900000, "WingTier": 12, "EquippedWingTier": 12, "Stardust": 88000, "TotalFlights": 40, "TutorialDone": True, "IntroDone": True,
        "FtueStep": 6, "BestZone": 12, "Settings": {"ReducedMotion": "calm" in A}}
# a script put into the running game shares its modules (a Studio command gets copies of its own)
CHILD = """
local RunService, RS = game:GetService('RunService'), game:GetService('ReplicatedStorage')
local Http = game:GetService('HttpService')
local p, PS = game:GetService('Players').LocalPlayer, script.Parent
local State, Flight, Qte = require(PS:WaitForChild('ClientState')), require(PS:WaitForChild('FlightClient')), require(PS:WaitForChild('UI'):WaitForChild('QteUI'))
local VFX, Plan = require(PS:WaitForChild('CorridorVFXClient')), require(RS.Shared.SpawnPlan)
local REACT, SWITCH, AIM = 0.45, 0.25, 4
local rng = Random.new(5)
local items, clouds, r, n = {}, {}, nil, nil
local ptr, cptr, tgt, act, ax, ay, lx, ly, readyAt, dashed, frames, slow, worst, t0 = 1, 1, nil, 0, 0, 0, 0, 0, nil, 0, 0, 0, 0, 0
local got, seen, claims = {}, {}, {}
local function bySort(a, b) return a.S < b.S end
local shatter = VFX.ShatterCloud
VFX.ShatterCloud = function(c, harmless, wind)
	if n then n[if wind then 'Blown' else 'Mist'] += 1 table.insert(n.At, string.format('%.1f cloud', os.clock() - t0)) end
	return shatter(c, harmless, wind)
end
State.Signals.RunStarted:Connect(function(run)
	r, items, clouds = run, table.clone((Plan.Build(run.PickupSeed))), table.clone(Plan.StormClouds())
	table.sort(items, bySort) table.sort(clouds, bySort)
	ptr, cptr, tgt, readyAt, frames, slow, worst, t0 = 1, 1, nil, nil, 0, 0, 0, os.clock()
	got, seen, claims, lx, ly = {}, {}, {}, run.Ox, run.Oy
	n = { Speed = run.MaxSpeed, Rings = 0, Caught = 0, Coins = 0, CoinsCaught = 0, InWay = 0, Blown = 0, Mist = 0, Hit = 0, Dashes = 0, Tricks = {}, At = {} }
end)
State.Signals.PickupCollected:Connect(function(it) if n and not got[it.Id] then got[it.Id] = true n[if it.Kind == 'Ring' then 'Caught' else 'CoinsCaught'] += 1 end end)
State.Signals.CloudHit:Connect(function() if n then n.Hit += 1 end end)
RS.Remotes.PickupResult.OnClientEvent:Connect(function(_, id, ok) if claims[id] and claims[id].Ok == nil then claims[id].Ok = ok end end)
local function claim(id, note) claims[id] = { Note = note } RS.Remotes.PickupClaim:FireServer(r.RunId, id) end
local steering = false
RunService.RenderStepped:Connect(function(dt)
	if not (r and n) or State.Run ~= r or State.FlightState ~= 'Flying' then
		if steering then
			steering = false
			p:SetAttribute('QASteerX', nil) p:SetAttribute('QASteerY', nil)
			n.Seconds, n.Fps, n.Slow, n.Worst, n.S = os.clock() - t0, frames / (os.clock() - t0), slow, worst * 1000, r.S
			n.Claims = {}
			for id, c in claims do table.insert(n.Claims, string.format('%s %s %s', if c.Ok then 'BELIEVED' elseif c.Ok == false then 'refused' else 'no answer', id, c.Note)) end
			table.sort(n.Claims)
			p:SetAttribute('WindLog', Http:JSONEncode(n))
			n = nil
		end
		return
	end
	steering = true
	if HALF and os.clock() - t0 > 9 then State.Settings.ReducedMotion = true end
	frames += 1 worst = math.max(worst, dt) if dt > 1 / 40 then slow += 1 end
	local now, s, ox, oy, v = os.clock(), r.S, r.Ox, r.Oy, r.MaxSpeed
	local vx, vy = (ox - lx) / math.max(dt, 1e-3), (oy - ly) / math.max(dt, 1e-3)
	lx, ly = ox, oy
	while items[ptr] and items[ptr].S <= s do
		local it = items[ptr]
		n[if it.Kind == 'Ring' then 'Rings' else 'Coins'] += 1
		if FORGE and it.Kind == 'Ring' and not got[it.Id] and not claims[it.Id] then
			claim(it.Id, string.format('%03.0f studs off his line at %.0f studs/s, touch %.0f', math.sqrt((it.Ox - ox) ^ 2 + (it.Oy - oy) ^ 2), v, Plan.HitRadius(it, v)))
		end
		ptr += 1
	end
	while clouds[cptr] and clouds[cptr].S <= s do
		local c = clouds[cptr]
		if math.sqrt((c.Ox - ox) ^ 2 + (c.Oy - oy) ^ 2) <= c.Radius then n.InWay += 1 end
		cptr += 1
	end
	if FORGE and not n.Forged and now - t0 > 3 then
		n.Forged = true
		for j = ptr, #items do if items[j].S > s + 3 * v and items[j].Kind == 'Ring' then claim(items[j].Id, 'three seconds ahead of him') break end end
		claim('ring-9999', 'made up') claim(clouds[cptr].Id, 'a storm cloud')
	end
	-- the dash 1.5 s after it is ready, and the press on its ring's beat
	local untilThen = State.DashUntil or 0
	if (p:GetAttribute('FlightCharge') or 0) >= 100 and now > untilThen then
		readyAt = readyAt or now
		if now - readyAt > 1.5 and not (KEYS and n.Dashes == 0) and Flight.Dash() then
			task.delay(0.9 + (rng:NextNumber() - 0.5) * 0.2, Qte.Press)
		end
	end
	if State.DashUntil and State.DashUntil > now and State.DashUntil ~= dashed then
		readyAt, dashed = nil, State.DashUntil n.Dashes += 1
		table.insert(n.At, string.format('%.1f dash', now - t0))
		local k = n
		p:SetAttribute('QAQteLast', nil)
		task.delay(1.6, function() table.insert(k.Tricks, p:GetAttribute('QAQteLast') or 'no ring') end)
	end
	if p:GetAttribute('FilmName') then p:SetAttribute('QASteerX', nil) p:SetAttribute('QASteerY', nil) return end
	local steer, view = math.clamp(v * 0.6, 46, 146), math.max(450, 2.5 * v)
	if not tgt or tgt < ptr then
		local first, coin = nil, nil
		for j = ptr, math.min(ptr + 13, #items) do
			local it = items[j]
			local ds = it.S - s
			local left = ds / v
			local room, reach = math.max(0, left - SWITCH - 0.1) * steer * 0.9, Plan.HitRadius(it, v) * 0.7
			local dx, dy = math.abs(it.Ox - ox), math.abs(it.Oy - oy)
			if ds <= view - v * REACT and left > SWITCH and dx <= room + reach and dy <= room * 0.7 + reach then
				first = first or j
				if not coin and it.Kind ~= 'Ring' and left < math.max(dx, dy / 0.7) / steer + 0.7 then coin = j end
			end
		end
		local j = coin or first
		if j ~= tgt then act = now + SWITCH end
		tgt = j
		if j then ax, ay = items[j].Ox + rng:NextNumber(-1, 1) * AIM * 1.5, items[j].Oy + rng:NextNumber(-1, 1) * AIM * 1.5 end
	end
	local gx, gy, go = ox, oy, false
	if tgt and now >= act then gx, gy, go = ax, ay, true end
	if v < Plan.WIND_SPEED then
		for j = cptr, math.min(cptr + 2, #clouds) do
			local c = clouds[j]
			local tc = (c.S - s) / v
			if c.ZoneId >= (p:GetAttribute('WindCostly') or 12) and tc * v < 450 then
				local px, py = ox + math.clamp(gx - ox, -steer * tc, steer * tc), oy + math.clamp(gy - oy, -steer * 0.7 * tc, steer * 0.7 * tc)
				local dx, dy = px - c.Ox, py - c.Oy
				local d = math.max(0.5, math.sqrt(dx * dx + dy * dy))
				if d < c.Radius + 4 then
					seen[c.Id] = seen[c.Id] or now
					if now - seen[c.Id] > REACT then gx, gy, go = c.Ox + dx / d * (c.Radius + 12), c.Oy + dy / d * (c.Radius + 12), true break end
				end
			end
		end
	end
	p:SetAttribute('QASteerX', if go then math.clamp((gx - ox - 0.08 * vx) / 8, -0.9, 0.9) else 0)
	p:SetAttribute('QASteerY', if go then math.clamp((gy - oy - 0.08 * vy) / 8, -0.9, 0.9) else 0)
end)
"""
LEVELS = """
local SS, Players = game:GetService('ServerStorage'), game:GetService('Players')
local pm = require(game:GetService('ServerScriptService').Core.ProfileManager)
SS:GetAttributeChangedSignal('TestTop'):Connect(function()
	local top, best = string.match(tostring(SS:GetAttribute('TestTop')), '^(%d+):(%d+)')
	local p = Players:GetPlayers()[1]
	local d = pm.GetData(p)
	d.Workshop.TopSpeed, d.BestZone = tonumber(top), tonumber(best)
	pm.SyncAttributes(p)
end)
"""

def client(code):
    return studio.run(LP + code, "Client").strip()

def inject(kind, name, source, parent, where):
    studio.run(LP * (where == "Client") + f"local s = Instance.new('{kind}') s.Name = '{name}' s.Source = {studio.lstr(source)} s.Parent = {parent} return 1", where)

def fly(tier, top, best):
    studio.run(f"local ss = game:GetService('ServerStorage') ss:SetAttribute('TestWing', '{tier}:900000') task.wait(0.5) ss:SetAttribute('TestTop', '{top}:{best}:' .. os.clock()) return 1", "Server")
    for _ in range(20):
        if client("return tostring(p:GetAttribute('EquippedWingTier'))").endswith(str(tier)):
            break
        time.sleep(1)
    time.sleep(2)
    client(f"p:SetAttribute('WindLog', nil) p:SetAttribute('PerfReset', true) p:SetAttribute('WindCostly', {max(tier, best)}) return 1")
    review_play.front()
    film = "forge" not in A and "blind" not in A
    if film:
        studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    t0 = time.time()
    try:
        studio.run(fl.M1, "Server")
        client("local t = os.clock() while p:GetAttribute('ActiveState') ~= 'Flying' and os.clock() - t < 25 do task.wait() end return 1")
        start = time.time() - t0
        if "keys" in A:
            for _ in range(60):
                if client("local t = os.clock() local function ready() return (p:GetAttribute('FlightCharge') or 0) >= 100 and not p:GetAttribute('FilmName') end while not ready() and os.clock() - t < 1.5 do task.wait() end return tostring(ready())").endswith("true"):
                    studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "E"}] + [{"action": "wait", "wait_time_ms": 370}, {"action": "keyPress", "key_code": "E"}] * 2})
                    break
        for _ in range(160):
            log = client("local t = os.clock() while not p:GetAttribute('WindLog') and os.clock() - t < 1.5 do task.wait() end return tostring(p:GetAttribute('WindLog'))").splitlines()[-1]
            if log.startswith("{"):
                break
        time.sleep(1.5)
    finally:
        m = film and re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
        if m:
            shutil.copyfile(m.group(1).replace("\\\\", "\\"), OUT / f"{TAG}_t{tier}.mp4")
    n = json.loads(log)
    studio.run("local p, t = game:GetService('Players'):GetPlayers()[1], os.clock() while (p:GetAttribute('LastRunFinalS') or 0) == 0 and os.clock() - t < 15 do task.wait(0.1) end return 1", "Server")
    pay = studio.run("local p = game:GetService('Players'):GetPlayers()[1] return string.format('server: %.0f studs, section %d, %d pickups, %.4g money, ShadowScore %s', p:GetAttribute('LastRunFinalS') or 0, p:GetAttribute('LastRunZone') or 0, p:GetAttribute('LastRunPickups') or 0, p:GetAttribute('LastRunStardust') or 0, tostring(p:GetAttribute('ShadowScore')))", "Server").splitlines()[-1]
    perf = client("return string.format('client scripts %s ms a frame, p95 %s, top %s', tostring(p:GetAttribute('PerfClientAvgMs')), tostring(p:GetAttribute('PerfClientP95Ms')), tostring(p:GetAttribute('PerfClientTop')))").splitlines()[-1]
    print(f"\nwings {tier}, top speed {top}: {n['Speed']:.0f} studs/s, {n['Seconds']:.1f} s, rings {n['Caught']} of {n['Rings']} ({n['Caught'] / max(1, n['Rings']):.0%}), coins {n['CoinsCaught']} of {n['Coins']}, "
          f"storm clouds in his way {n['InWay']}, blown apart {n['Blown']}, harmless mist {n['Mist']}, hit {n['Hit']}\n   dashes {n['Dashes']} {n['Tricks']}\n   {n['Fps']:.0f} fps, {n['Slow']} frames over 25 ms, longest {n['Worst']:.0f} ms; {perf}\n   {pay}\n   seconds after the run began: {' | '.join(n['At'][:24])}", flush=True)
    side = [(int(m[2]), m[1]) for m in (re.match(r"(\S+) \S+ (\d+) studs off", c) for c in n.get("Claims", [])) if m]
    for word in ("BELIEVED", "refused", "no"):
        d = sorted(x for x, w in side if w == word)
        if d:
            print(f"   forged, rings beside his line: {len(d)} {word}, {d[0]} to {d[-1]} studs off, half of them within {d[len(d) // 2]}")
    for c in n.get("Claims", []):
        if "studs off" not in c:
            print("   forged:", c)
    (OUT / f"{TAG}_t{tier}.json").write_text(json.dumps({"start": start, "log": n}), encoding="utf-8")

def cut(tier):
    clip, note = OUT / f"{TAG}_t{tier}.mp4", OUT / f"{TAG}_t{tier}.json"
    if clip.exists() and note.exists():
        d = json.loads(note.read_text(encoding="utf-8"))
        at = max(0, d["start"] - 1)
        long = min(d["log"]["Seconds"] + 1, 29.5 - at)  # Studio's recorder stops by itself after 30 s
        subprocess.run([FF, "-y", "-loglevel", "error", "-ss", f"{at:.2f}", "-i", str(clip), "-map", "0:v:0", "-vf", f"fps={48.5 / long:.3f},scale=380:-2,tile=6x8",
                        "-frames:v", "1", "-q:v", "3", str(OUT / f"{TAG}_t{tier}.jpg")], check=False)
        print("sheet", OUT / f"{TAG}_t{tier}.jpg", flush=True)

def play(spec):
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
    studio.call("start_stop_play", {"is_start": True})
    try:
        fl.ready()
        inject("Script", "WindLevels", LEVELS, "game:GetService('ServerScriptService')", "Server")
        inject("LocalScript", "WindChild", CHILD.replace("FORGE", str("forge" in A).lower()).replace("KEYS", str("keys" in A).lower()).replace("HALF", str("half" in A).lower()), "p.PlayerScripts", "Client")
        if "phone" in A:
            name, w, h = next(d[1:] for d in ui_sweep.DEVICES if d[0] == "phone_20x9")
            ui_sweep.set_device(name, w, h, "Client")
        time.sleep(4)
        fly(*spec)
        log = studio.call("get_console_output", {}).splitlines()
        bad = [i for i, x in enumerate(log) if re.search(r"error|Stack Begin|attempt to|infinite yield|failed", x, re.I) and "TeamCreate" not in x]
        print("   script errors", len(bad), *(re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x) for i in bad[:4] for x in log[max(0, i - 1):i + 4]), sep="\n   ", flush=True)
        for x in [x for x in log if "rejected" in x][:6]:
            print("   ", re.sub(r"\] \S+ \(\d+\)", "] player", x)[:200])
    finally:
        if "phone" in A:
            studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        studio.call("start_stop_play", {"is_start": False})
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    if "dry" not in A:
        if studio.playing():
            raise SystemExit("Studio is in Play: someone is playtesting")
        studio_win.run("show")
        for spec in SPECS:
            play(spec)
    for t in sorted({s[0] for s in SPECS}):
        cut(t)
