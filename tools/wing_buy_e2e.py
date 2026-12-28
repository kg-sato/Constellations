"""One Play, about five minutes; starts and stops it. New wings bought the way a player buys them: a walk to the Wing Shop, the E key, a REAL
click on the price. A watcher in the client writes down, frame by frame, which pair can be seen on his back, from the click until he is
home again (owner, 2026-12-28: "you could see the upgraded wings before the cutscene begins").
    python tools/studio_lock.py <name> -- python tools/wing_buy_e2e.py [case ...] [film]
cases (all of them without a name): whole = tier 3 to 4, the whole film; short = 2 to 6, tiers skipped, the short cut; brief = 10 to 11
right after it, the form without clouds; waits = 4 to 5 while he jumps, so the film has to wait for the window; launch = 8 to 9 and off into
the sky at once; late = 10 to 11, the whole film. film = Studio records every case, and a strip of the first four seconds is cut from it.
What has to be true: until the film's clouds are shut he wears the old pair and no frame shows the new one; the film begins with the pair he
really wore; at home he wears the new one; without a film he has it within two seconds, and a flight starts with it.
Report, clips and strips: qa/wing_buy/."""
import json, re, shutil, subprocess, sys, time, pathlib  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
args, sys.argv[1:] = sys.argv[1:], []  # the tools it borrows from read the command line too
import studio, studio_win, frost_e2e as F, workshop_e2e as W  # noqa: E401,E402

OUT = F.OUT = studio.ROOT / "qa" / "wing_buy"
CASES = {"whole": (3, 4), "short": (2, 6), "brief": (10, 11), "waits": (4, 5), "launch": (8, 9), "late": (10, 11)}
want = [c for c in CASES if c in args] or list(CASES)
FILM = "film" in args
MONEY = 90000000000000
SAVE = {"WingPower": 4000000, "WingTier": 3, "EquippedWingTier": 3, "Stardust": MONEY, "TotalFlights": 30, "Landings": 30, "TutorialDone": True, "IntroDone": True,
        "FtueStep": 6, "BestZone": 3, "SeenZone": 3, "ClaimedMilestones": {str(z): True for z in range(1, 13)}}
check, client, wait = W.check, F.client, F.wait

WATCH = """
local tierOf, twice = {}, 0
for _, def in require(RS.Config.WingsConfig).List do
	local src = RS.Assets.Wings:FindFirstChild(def.Id)
	for _, d in if src then src:GetDescendants() else {} do
		if d:IsA('MeshPart') and d:GetAttribute('Kind') == 'segment' then
			if tierOf[d.MeshId] and tierOf[d.MeshId] ~= def.Tier then twice += 1 end
			tierOf[d.MeshId] = def.Tier
		end
	end
end
local parts, hero = {}, nil
local function look(d)
	if d:IsA('MeshPart') and tierOf[d.MeshId] then parts[d] = tierOf[d.MeshId] elseif d.Name == 'FilmHero' then hero = d end
end
for _, d in workspace:GetDescendants() do look(d) end
workspace.DescendantAdded:Connect(look)
local rows, t0, click = nil, 0, nil
game:GetService('UserInputService').InputBegan:Connect(function(i)
	if rows and not click and i.UserInputType == Enum.UserInputType.MouseButton1 then click = os.clock() rows = {} end
end)
RS.Remotes.HubActionResult.OnClientEvent:Connect(function(a, ok, info)
	if a == 'BuyWing' then p:SetAttribute('QABought', tostring(ok) .. ' ' .. Http:JSONEncode(info or {})) if click then p:SetAttribute('QAPaid', os.clock() - click) end end
end)
local Light = game:GetService('Lighting')
-- after everything else of the frame, so it sees what is drawn
RunService:BindToRenderStep('QAWings', Enum.RenderPriority.Last.Value + 10, function()
	local on = p:GetAttribute('QAWatch')
	if on == 'on' and not rows then rows, click = {}, nil end
	if not rows or not click then return end
	local char, seen, there = p.Character, {}, {}
	local set = hero and hero.Parent
	for d, tier in parts do
		if d.Parent == nil then continue end
		if char and d:IsDescendantOf(char) or set and set ~= workspace and set:IsDescendantOf(workspace) and d:IsDescendantOf(set) then
			there[tier] = true
			if d.Transparency < 0.95 and d.LocalTransparencyModifier < 0.95 then seen[tier] = true end
		end
	end
	local function list(s) local l = {} for k in s do table.insert(l, k) end table.sort(l) return table.concat(l, '+') end
	local dim = p.PlayerGui:FindFirstChild('Screens') and p.PlayerGui.Screens:FindFirstChild('Dim')
	local row = { Pair = list(seen), There = list(there), Shop = dim ~= nil and dim.Visible, Cine = p:GetAttribute('CineState') or '', Set = Light:FindFirstChild('FilmSky') ~= nil, State = p:GetAttribute('ActiveState') or 'Hub' }
	local last = rows[#rows]
	if last and last.Pair == row.Pair and last.There == row.There and last.Cine == row.Cine and last.Set == row.Set and last.State == row.State and last.Shop == row.Shop then
		last.N += 1
	else
		row.T, row.N = math.floor((os.clock() - click) * 1000) / 1000, 1
		table.insert(rows, row)
	end
	if on == 'end' then
		table.insert(rows, { T = os.clock() - click, N = 0, Pair = row.Pair, There = row.There, Shop = row.Shop, Cine = row.Cine, Set = row.Set, State = row.State })
		p:SetAttribute('QAWatch', Http:JSONEncode(rows))
		rows, click = nil, nil
	end
end)
return 'WATCH ' .. twice"""
WALK = """
local h, r = p.Character.Humanoid, p.Character.HumanoidRootPart
local shop = require(RS.Config.WorldConfig).StationCFrame('WingShop')
local goal = (shop * CFrame.new(0, 0, -8)).Position
local from, t0 = r.Position, os.clock()
for _, leg in { Vector3.new(goal.X, goal.Y, goal.Z + 34), goal } do -- round the launch pad, which keeps whoever steps on it
	local path = game:GetService('PathfindingService'):CreatePath({ AgentRadius = 2, AgentHeight = 5, AgentCanJump = true })
	path:ComputeAsync(r.Position, leg)
	for _, w in if (r.Position - goal).Magnitude > 10 then path:GetWaypoints() else {} do
		while os.clock() - t0 < 25 and ((r.Position - w.Position) * Vector3.new(1, 0, 1)).Magnitude > 2 do
			h:MoveTo(w.Position) if w.Action == Enum.PathWaypointAction.Jump then h.Jump = true end
			task.wait()
		end
	end
end
return string.format('walked %.0f studs, %.1f from the stand', (r.Position - from).Magnitude, ((r.Position - shop.Position) * Vector3.new(1, 0, 1)).Magnitude)"""
# the price button of one tier, its card brought into the strip's view: its middle on the screen
BUTTON = """
local t0, last = os.clock(), nil
while os.clock() - t0 < 8 do
	local scr = p.PlayerGui:FindFirstChild('Screens')
	local card = scr and scr:FindFirstChild('Wing__T__', true)
	local b = card and card:FindFirstChild('Action', true)
	local strip = b and b:FindFirstAncestorWhichIsA('ScrollingFrame')
	if strip then
		local mid = b.AbsolutePosition.X + b.AbsoluteSize.X / 2
		if mid < strip.AbsolutePosition.X + 60 or mid > strip.AbsolutePosition.X + strip.AbsoluteWindowSize.X - 60 then
			strip.CanvasPosition += Vector2.new(mid - strip.AbsolutePosition.X - strip.AbsoluteWindowSize.X / 2, 0)
		elseif last and math.abs(last - mid) < 0.5 then
			return string.format('AT %d %d', mid, b.AbsolutePosition.Y + b.AbsoluteSize.Y / 2)
		end
		last = mid
	end
	task.wait(0.3)
end
return 'AT none'"""


def strip(clip, at, out):
    """the clip from half a second before the click, ten pictures a second"""
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, at - 0.5):.2f}", "-i", str(clip), "-frames:v", "1", "-vf", "fps=10,scale=384:-2,tile=6x7", str(out)])


def buy(name):
    old, new = CASES[name]
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{old}:4000000:{MONEY}') return 1", "Server")
    wait(f"p:GetAttribute('WingTier') == {old}", 5)
    print(name, client(WALK.replace(W.LP, "")), flush=True)
    time.sleep(1.5)
    studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "E"}]})
    raw = client(BUTTON.replace("__T__", str(new)))
    at = re.search(r"AT (\d+) (\d+)", raw)
    if not at:
        F.shot(f"{name}_no_button")
        check(f"{name}: the shop's button", False, raw)
        return
    client("p:SetAttribute('QABought', nil) p:SetAttribute('QAPaid', nil) p:SetAttribute('QAFilm', '') p:SetAttribute('QAWatch', 'on') return 1")
    if name == "waits":  # in the air from the click until the window counts as open for good
        client("local h = p.Character.Humanoid task.spawn(function() local t = os.clock() while os.clock() - t < 5 do h:ChangeState(Enum.HumanoidStateType.Jumping) task.wait(0.35) end end) return 1")
    if name == "launch":  # paid, then on the pad and off, as fast as a tool can
        client("task.spawn(function() local t = os.clock() while os.clock() - t < 20 and not p:GetAttribute('QAPaid') do task.wait() end "
               "p.Character:PivotTo(CFrame.new(require(RS.Config.WorldConfig).Hub.LaunchPad + Vector3.new(0, 4, 0))) task.wait(0.5) "
               "RS.Remotes.LaunchRequest:FireServer(0.3, 'Good') end) return 1")
    t0 = time.time()
    if FILM:
        studio_win.run("wake")
        studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
        t0 = time.time()
    clicked = time.time() - t0
    F.click(int(at[1]), int(at[2]))
    if name == "waits":
        time.sleep(4.5)
        client("p:SetAttribute('QAOpenScreen', 'x') p:SetAttribute('QAOpenScreen', '') return 1")  # he closes the window
    if name == "launch":
        time.sleep(4)
    else:
        wait("(p:GetAttribute('CineState') or '') ~= ''", 6)
        for _ in range(4):
            if wait("(p:GetAttribute('CineState') or '') == ''", 15):
                break
        time.sleep(1)
    client("p:SetAttribute('QAWatch', 'end') return 1")
    time.sleep(0.3)
    rows = json.loads(client("return p:GetAttribute('QAWatch')"))
    client("p:SetAttribute('QAWatch', nil) return 1")
    if FILM:
        m = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
        if m:
            clip = OUT / f"{name}.mp4"
            shutil.copyfile(m[1].replace("\\\\", "\\"), clip)
            strip(clip, clicked, OUT / f"{name}.jpg")
    bought, paid, film = client("return p:GetAttribute('QABought')"), client("return tostring(p:GetAttribute('QAPaid'))"), client("return p:GetAttribute('QAFilm')")
    print("  ", bought, "answered after", paid, "s;", film, flush=True)
    for r in rows:
        print("   ", f"{r['T']:7.3f} s {r['N']:5d} frames  sees {r['Pair'] or '-':6s} there {r['There'] or '-':6s} {r['State']} {r['Cine']} {'shop open' if r['Shop'] else ''} {'set' if r['Set'] else ''}", flush=True)
    W.rep.setdefault("rows", {})[name] = rows
    check(f"{name}: bought by a real click", bought.startswith("true"), bought)
    o, n = str(old), str(new)
    on = next((r["T"] for r in rows if r["Pair"] == n), None)  # since when he wears it, and nothing else
    if name in ("whole", "short", "late"):
        k = next((i for i, r in enumerate(rows) if r["Set"]), len(rows))
        early = sum(r["N"] for r in rows[:k] if n in r["Pair"].split("+"))
        check(f"{name}: from the click to the clouds no frame with the new pair", k < len(rows) and early == 0, f"{early} of {sum(r['N'] for r in rows[:k])} frames")
        check(f"{name}: ... and none without the old one", all(o in r["Pair"].split("+") for r in rows[:k]), "; ".join(sorted({r["Pair"] or "none" for r in rows[:k]})))
        first = next((r["Pair"] for r in rows[k:] if r["Pair"]), "none")
        check(f"{name}: the film begins with the pair he wore", first == o, f"tier {first}, he wore {o}")
    elif name in ("brief", "waits"):
        check(f"{name}: the new pair within two seconds", on is not None and on <= 2.05, f"{on} s after the click")
    else:
        up = [r for r in rows if r["State"] == "Flying"]
        check(f"{name}: he flies with the new pair from the first frame", any(r["Pair"] == n for r in up) and all(r["Pair"] in (n, "") for r in up), "; ".join(f"{r['T']:.2f} s: {r['Pair']}" for r in up[:4]) or "he never flew")
    seen = {x for r in rows for x in r["Pair"].split("+") if x}
    check(f"{name}: no other pair is ever seen on him", seen <= {o, n}, "+".join(sorted(seen)))
    check(f"{name}: at the end he wears the new one", rows[-1]["Pair"] == n and rows[-1]["There"] == n, f"sees {rows[-1]['Pair']}, has {rows[-1]['There']}")


def play():
    for _ in range(60):
        if "LOADED" in studio.run(W.LP + "local t0 = os.clock() while p:GetAttribute('DataLoaded') ~= true and os.clock() - t0 < 60 do task.wait(0.1) end return 'LOADED'", "Client"):
            break
        time.sleep(1)
    studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")  # the job before may have left a phone's screen
    studio_win.run("wake")
    W.idle()
    client("p:SetAttribute('QAOpenScreen', 'x') p:SetAttribute('QAOpenScreen', '') return 1")
    print(client(WATCH), "pairs share a mesh", flush=True)
    ended = 0
    for name in want:
        rest = {"short": 27, "late": 92}.get(name, 0) - (time.time() - ended)  # the second pair in 25 s is brief, in 90 s a short cut
        if name == "waits" or name == "launch":
            rest = 27 - (time.time() - ended)
        if ended and rest > 0:
            time.sleep(rest)
        buy(name)
        ended = time.time()
        if name == "launch":  # down, the pet picked and home, as warp_ship_e2e.py does it
            wait("p:GetAttribute('ActiveState') ~= 'Flying'", 60)
            client("p:SetAttribute('AutoTest', '1:Perfect') local t = os.clock() while os.clock() - t < 70 and p:GetAttribute('ActiveState') ~= 'Hub' do task.wait(0.2) end p:SetAttribute('AutoTest', nil) return 1")
            any(W.idle() for _ in range(3))


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        W.LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: try again later")
    t0, mine = time.time(), False
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
        studio.call("start_stop_play", {"is_start": True})
        mine = True
        play()
        err = W.errors()
        check("no errors on either side", not err["Server"] and not err["Client"], json.dumps(err)[:1500])
    finally:
        if mine:  # never stop a Play the owner began in the meantime
            studio.call("start_stop_play", {"is_start": False})
            time.sleep(2)
        W.clear_seed()
        W.LOCK.rmdir()
    bad = [c["check"] for c in W.rep["checks"] if not c["pass"]]
    (OUT / "report.json").write_text(W.scrub(json.dumps(W.rep, indent=1)), encoding="utf-8")
    print(f"WING BUY {'FAIL: ' + '; '.join(bad) if bad else 'PASS'} ({len(W.rep['checks'])} checks, {time.time() - t0:.0f} s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
