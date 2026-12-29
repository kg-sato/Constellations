"""Coordinator only (one Play, about four minutes; starts and stops it). The three things of 2026-12-25 on a section 12 player's save:
the warp launch (to a new section, then to a known one), hands off, the landing's pay, and
the pet airship (an old save, crates from the time away, trips, crew, crates and upgrades with REAL clicks, the refusals), on PC and then on a phone.
    python tools/studio_lock.py main -- python tools/warp_ship_e2e.py
Pictures and the report go to qa/warp_ship/. Every check prints PASS / FAIL with its evidence."""
import json, re, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, studio_win, ui_sweep, frost_e2e as F, workshop_e2e as W  # noqa: E402

OUT = F.OUT = studio.ROOT / "qa" / "warp_ship"
PETS = (("SkyChick", "Common"), ("WindBunny", "Uncommon"), ("CloudPuppy", "Rare"), ("GoldenRobin", "Epic"), ("BalloonPiglet", "Legendary"),
        ("SkyChick", "Common"), ("GoldenRobin", "Epic"), ("CloudPuppy", "Rare"))
SAVE = {"WingPower": 4000000000, "WingTier": 14, "EquippedWingTier": 14, "Stardust": 2e13, "TotalFlights": 60, "Landings": 60, "TutorialDone": True, "IntroDone": True,
        "FtueStep": 6, "BestZone": 12, "SeenZone": 12, "ClaimedMilestones": {str(z): True for z in range(1, 13)}, "BagCapacity": 60,
        "Workshop": {"WingSize": 4, "TopSpeed": 4, "Glide": 4},
        "OwnedPets": {f"u{i}": {"SpeciesId": s, "Rarity": r, "SizeTier": "Normal", "SizeMult": 1, "MutMod": "None", "Level": 1, "AcquiredUnix": 1, "Locked": False}
                      for i, (s, r) in enumerate(PETS)},
        "PlotSlots": {"1": {"PetUid": "u4", "PendingStardust": 0, "LastTickUnix": 1}, "2": {"PetUid": "u3", "PendingStardust": 0, "LastTickUnix": 1}}}
check, client, attr, wait, shot, press, screen = W.check, F.client, F.attr, F.wait, F.shot, F.press, F.screen

LISTEN = """
RS.Remotes.HubActionResult.OnClientEvent:Connect(function(a, ok, info)
	if string.sub(a, 1, 7) == 'Airship' or a == 'SetPedestals' or a == 'DeletePet' then
		p:SetAttribute('QAShip', a .. ' ' .. tostring(ok) .. ' ' .. Http:JSONEncode(info or {}))
		p:SetAttribute('QAShipN', (p:GetAttribute('QAShipN') or 0) + 1)
	end
end)
RS.Remotes.ProfileSnapshot.OnClientEvent:Connect(function(s) if type(s) == 'table' and s.Airship then p:SetAttribute('QASnap', Http:JSONEncode(s.Airship)) end end)
RS.Remotes.LaunchConfirmed.OnClientEvent:Connect(function(...)
	local a = table.pack(...)
	p:SetAttribute('QAConf', Http:JSONEncode({ Speed = a[3], Base = a[4], Hard = a[5], Intro = a[7] }))
end)
-- every frame of a flight: when, where, how far behind the camera is
local CM = require(RS.Shared.CorridorMath)
local log, t0
game:GetService('RunService').RenderStepped:Connect(function()
	local h = p.Character and p.Character:FindFirstChild('HumanoidRootPart')
	if p:GetAttribute('ActiveState') ~= 'Flying' or not h then
		if log and #log > 10 then
			local out, back, far, jump = {}, 0, 0, 0
			for i, e in log do
				if i > 1 then back = math.max(back, log[i - 1][2] - e[2]) end
				far = math.max(far, e[3])
				if i % math.max(1, #log // 40) == 0 then table.insert(out, { math.floor(e[1] * 100) / 100, math.floor(e[2]), math.floor(e[3]), math.floor(e[4]), math.floor(e[5]) }) end
			end
			p:SetAttribute('QAFlight', Http:JSONEncode({ Frames = #log, Back = back, Far = far, Log = out }))
		end
		log = nil
		return
	end
	if not log then log, t0 = {}, os.clock() end
	local s, ox, oy = CM.toCorridor(h.Position)
	table.insert(log, { os.clock() - t0, s, (workspace.CurrentCamera.CFrame.Position - h.Position).Magnitude, ox, oy })
end)
RS.Remotes.HubAction:FireServer('RequestSnapshot', nil)
return 'LISTEN'"""


def act(action, payload):
    n = attr("QAShipN")
    client(f"RS.Remotes.HubAction:FireServer('{action}', {W.lua(payload)}) return 1")
    wait(f"tostring(p:GetAttribute('QAShipN')) ~= '{n}'", 5)
    return attr("QAShip")


def tap(words, answer=True):
    n = attr("QAShipN")
    at = press(words)
    if answer:
        wait(f"tostring(p:GetAttribute('QAShipN')) ~= '{n}'", 5)
    return at[-60:] + " | " + attr("QAShip")


def ship():
    return json.loads(attr("QASnap"))


def fly(tag, shots=(0.9, 2.6)):
    """a launch with a real click on the button, hands off until he lands; -> (what the server confirmed, the flight)"""
    client("p:SetAttribute('QAFlight', nil) p:SetAttribute('QAConf', nil) p:SetAttribute('AutoTest', nil) "
           "p.Character:PivotTo(CFrame.new(require(RS.Config.WorldConfig).Hub.LaunchPad + Vector3.new(0, 4, 0))) return 1")
    time.sleep(2.2)
    if tag:
        shot(tag + "_aim")
    at = press(".launch ")
    flew = wait("p:GetAttribute('ActiveState') == 'Flying'", 8)
    if not flew:
        print("no launch by click:", at)
        return {}, {}
    t0 = time.time()
    for i, t in enumerate(shots):
        time.sleep(max(0, t0 + t - time.time()))
        shot(f"{tag}_{i}")
    wait("p:GetAttribute('ActiveState') ~= 'Flying'", 60)
    client("p:SetAttribute('AutoTest', '1:Perfect') return 1")  # picks the pet and goes home
    wait("p:GetAttribute('QAFlight') ~= nil", 5)
    conf, log = json.loads(attr("QAConf")), json.loads(attr("QAFlight"))
    client("local t = os.clock() while os.clock() - t < 70 and p:GetAttribute('ActiveState') ~= 'Hub' do task.wait(0.2) end p:SetAttribute('AutoTest', nil) return 1")
    any(W.idle() for _ in range(4))
    return conf, log


def flight_checks(name, conf, log, most=17, slow=0):
    intro = conf.get("Intro") or {}
    L = log.get("Log") or []
    start = intro.get("StartS") or 0
    there = next((e[0] for e in L if e[1] >= start - 1), None)
    end = L[-1] if L else [0, 0, 0, 0, 0]
    check(f"{name}: it warps, forward only", bool(intro.get("Warp")) and log.get("Back", 9) < 2, f"start {start:.0f}, back {log.get('Back')}")
    check(f"{name}: there within 6.5 s, the takeoff and all", there is not None and 1.8 <= there <= 6.5 + slow, str(there))
    check(f"{name}: the whole flight takes 8 to {most} s", 8 <= end[0] <= most, f"{end[0]} s")
    final = float(re.sub("nil", "0", attr("LastRunFinalS")))
    check(f"{name}: he gets as far as his wings", abs(final - conf.get("Base", 0)) < 0.03 * conf.get("Base", 1), f"{final:.0f} of {conf.get('Base')}")
    print("   camera at most", log.get("Far"), "studs away; log", L[:40:3])
    return final


def play():
    for _ in range(60):
        if "LOADED" in studio.run(W.LP + "local t0 = os.clock() while p:GetAttribute('DataLoaded') ~= true and os.clock() - t0 < 60 do task.wait(0.1) end return 'LOADED'", "Client"):
            break
        time.sleep(1)
    studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")  # the job before may have left a phone's screen
    studio_win.run("wake")
    client(LISTEN)
    W.idle()
    for _ in range(5):
        client("RS.Remotes.HubAction:FireServer('RequestSnapshot', nil) return 1")
        if wait("p:GetAttribute('QASnap') ~= nil", 4):
            break
    # --- the airship
    s = ship()
    check("the old save becomes the new ship", s["Speed"] == 2 and s["Cabin"] == 2 and s["Trip"] == "Money", json.dumps(s))
    check("its one crate and two more from the time away", s["Crates"] == 3 and s.get("NextAt") and attr("ShipCrates") == "3" and attr("ShipSailing") == "true", json.dumps(s))
    check("the crew stands on the attribute", attr("ShipCrew") == "SkyChick:None,WindBunny:None" and attr("ShipLook") == "1", attr("ShipCrew"))
    shot("1_hub")
    a = act("SetPedestals", {"Uid": "u0"})
    check("a pet aboard stays out of the pen", "false" in a, a)
    a = act("DeletePet", {"Uids": ["u0"]})
    check("... and out of the bin", "false" in a, a)
    for name, crew in (("a pet of the pen", ["u4"]), ("five in four places", ["u0", "u1", "u2", "u5", "u6"]), ("one twice", ["u0", "u0"]), ("one he has not", ["zz"])):
        a = act("AirshipCrew", {"Crew": crew})
        check(f"no crew: {name}", "false" in a, a)
    for name, action, payload in (("an unknown trip", "AirshipTrip", {"Trip": "Nowhere"}), ("a trip of section 16", "AirshipTrip", {"Trip": "Rainbow"}), ("no trip", "AirshipTrip", {}),
                                  ("an unknown upgrade", "AirshipUpgrade", {"Key": "Level"}), ("no upgrade", "AirshipUpgrade", {})):
        a = act(action, payload)
        check(f"refused: {name}", "false" in a, a)
    # the dock: the camera at its pier, the prompt opens the window
    dock = client("local d = workspace.HubIsland:FindFirstChild('Airship') local b = d and d:FindFirstChild('AirshipBerth', true) if not b then return 'NONE' end "
                  "local at = d:GetPivot().Position p.Character:PivotTo(CFrame.new(RS.Config.WorldConfig and require(RS.Config.WorldConfig).StationCFrame('Airship') * CFrame.new(0, 4, -5).Position)) "
                  "local out = (at - b.Position) * Vector3.new(1, 0, 1) local from = CFrame.lookAt(at + out.Unit * 7 + Vector3.new(0, 19, 0), at:Lerp(b.Position, 0.5) + Vector3.new(0, 3, 0)) game:GetService('RunService'):BindToRenderStep('QADock', 3000, function() workspace.CurrentCamera.CFrame = from end) p:SetAttribute('ShipSailing', false) return 'DOCK'")  # (his crew is aboard: the ship is away, call it in)
    time.sleep(6)
    shot("1_dock")
    seen = client("local n = 0 for _, m in workspace:GetDescendants() do if m:IsA('Model') and m.Name == 'AirshipCrate' then n += 1 end end return n")
    check("three crates lie on the pier", dock == "DOCK" and seen == "3", f"{dock}, {seen}")
    deck = client("local n, f = 0, workspace:FindFirstChild('OwnAirship') for _, m in f and f:GetDescendants() or {} do if m:IsA('Model') and (m.Name == 'SkyChick' or m.Name == 'WindBunny') then n += 1 end end return n")
    check("its crew stands on the deck", deck == "2", deck)
    client("game:GetService('RunService'):UnbindFromRenderStep('QADock') p:SetAttribute('ShipSailing', true) task.wait(1) for _, x in workspace.HubIsland.Airship:GetDescendants() do if x:IsA('ProximityPrompt') then x:InputHoldBegin() task.wait(x.HoldDuration + 0.2) x:InputHoldEnd() end end return 1")
    check("the pier's prompt opens the window", wait("p.PlayerGui.Screens:FindFirstChild('Dim') ~= nil and p.PlayerGui.Screens.Dim:FindFirstChild('Trips', true) ~= nil", 4), "Screens.Dim")
    time.sleep(1.4)
    shot("2_window")
    a = tap(".trips.list.luck.")
    check("another trip by a real click", "AirshipTrip true" in a and ship()["Trip"] == "Luck", a)
    check("a trip not reached yet does nothing", "Tab_" in press(".tab_trips ") and act("AirshipTrip", {"Trip": "Pet"}).count("false") == 1 and ship()["Trip"] == "Luck", ship()["Trip"])
    time.sleep(0.9)
    shot("2_lucky")
    press(".tab_crew ")
    time.sleep(0.8)
    a = tap(".best ")
    check("Best Crew by a real click", "AirshipCrew true" in a and len(ship()["Crew"]) == 4, a)
    time.sleep(0.6)
    shot("3_best_crew")
    a = tap(".place1.tile ")
    check("a tap on a pet takes it off", "AirshipCrew true" in a and len(ship()["Crew"]) == 3, a)
    time.sleep(0.8)
    a = tap(".grid.")
    check("a tap in the bag puts one aboard", "AirshipCrew true" in a and len(ship()["Crew"]) == 4, a)
    time.sleep(0.8)
    aboard = ship()["Crew"]
    screen("Pets")
    a = press(f".{aboard[0]}.")
    time.sleep(0.6)
    said = client("for _, t in p.PlayerGui.Screens:GetDescendants() do if t:IsA('TextLabel') and string.upper(t.Text) == 'ON THE AIRSHIP' then return 'yes' end end return 'no'")
    check("the Pets window says who is aboard", said == "yes", a)
    shot("3_pets")
    screen("Airship")
    a = tap(".open ")
    got = re.findall(r'"M":([0-9]+)', a)
    check("all three crates by one real click", "AirshipOpen true" in a and len(got) == 3 and ship()["Crates"] == 0, a)
    boosts = ship()["Boosts"]
    check("... are three boosts for the next flights", [str(b["M"]) for b in boosts] == got and all(b["M"] >= 2 for b in boosts), json.dumps(boosts))
    shot("4_crates")
    time.sleep(3.2)
    shot("5_crates_open")
    tap(".go ", False)
    time.sleep(0.6)
    a = act("AirshipOpen", {"All": True})
    check("no fourth", "false" in a, a)
    press(".tab_upgrade ")
    time.sleep(0.8)
    shot("6_upgrade")
    cash = float(attr("Stardust"))
    a = tap(".cargo.")
    check("an upgrade by a real click", "AirshipUpgrade true" in a and ship()["Cargo"] == 3 and float(attr("Stardust")) < cash, a)
    time.sleep(0.8)
    shot("6_upgraded")
    press(".tab_treasures ")
    time.sleep(0.8)
    shot("6_treasures")
    screen("")
    W.idle()
    time.sleep(1)
    shot("6_pill")
    if "--dock" in sys.argv:
        return
    # --- flights
    conf, log = fly("7_new_section", (0.7, 1.7, 3.4, 7))
    flight_checks("to a section he has not seen", conf, log, 31, 3.5)  # with the takeoff's first, longer film and that section's
    left = ship()["Boosts"]
    paid, pen = float(attr("LastRunStardust")), float(attr("PenPerSec") or 0)
    check("... and uses one of the airship's boosts, which multiplies its pay", len(left) == len(boosts) - 1 and paid >= 0.9 * boosts[0]["M"] * 60 * pen, f"{len(left)} left, paid {paid:.4g}, a flight's pen {60 * pen:.4g}, x{boosts[0]['M']}")
    time.sleep(8)  # the window of the new section
    any(W.idle() for _ in range(4))
    check("... it starts before that section's gate", 10300 < (conf.get("Intro") or {}).get("StartS", 0) < 11850, str(conf.get("Intro")))
    conf, log = fly("8_known", (1.2, 3))
    flight_checks("to sections he knows, hands off", conf, log)
    # --- a phone
    res = ui_sweep.set_device(*next(d for d in ui_sweep.DEVICES if d[0] == "phone_20x9")[1:4], "Client").strip()[-60:]
    print(res)
    time.sleep(2)
    screen("Airship")
    shot("10_phone_window")
    screen("")
    conf, log = fly("12_phone", (1.0, 2.8))
    flight_checks("on a phone", conf, log)


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        W.LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: try again later")
    t0, mine = time.time(), False
    SAVE["Airship"] = {"Level": 2, "Crew": ["u0", "u1"], "Since": int(t0) - 600, "Crates": 1, "Load": 0.4}  # the first ship's save (2026-12-25)
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(SAVE))}) return 1", "Edit")
        studio.call("start_stop_play", {"is_start": True})
        mine = True
        play()
        err = W.errors()
        check("no errors on either side", not err["Server"] and not err["Client"], json.dumps(err)[:1500])
    finally:
        if mine:  # never stop a Play the owner began in the meantime
            studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
            studio.call("start_stop_play", {"is_start": False})
            time.sleep(2)
        W.clear_seed()
        W.LOCK.rmdir()
    bad = [c["check"] for c in W.rep["checks"] if not c["pass"]]
    (OUT / "report.json").write_text(W.scrub(json.dumps(W.rep, indent=1)), encoding="utf-8")
    print(f"WARP SHIP {'FAIL: ' + '; '.join(bad) if bad else 'PASS'} ({len(W.rep['checks'])} checks, {time.time() - t0:.0f} s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
