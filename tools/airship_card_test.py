"""The airship's first card (src/client/UI/AirshipCard.luau) in Play: that it comes by itself and once, that its button opens the ship's window and a tap beside it
only closes it (real clicks), and clips and pictures of it on every device. Refuses while Studio is in Play.
    python tools/studio_lock.py <name> -- python tools/airship_card_test.py <out folder> [once] [show] [calm] [land] [device ...]
once: an old save of section 12 joins, sees it, joins again.   show: the clips and pictures.   calm: under Reduced Motion it stands still from the start.
land: a save of section 9 flies to section 10 (all four without a word)"""
import json, os, pathlib, re, shutil, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402
ARGS, sys.argv = sys.argv, sys.argv[:1]  # a module it brings along reads them, too
import warp_ship_e2e as E  # noqa: E402  its save, its flight
sys.argv = ARGS

OUT = E.F.OUT = pathlib.Path(sys.argv[1]).resolve()
client, wait, shot, attr = E.client, E.wait, E.shot, E.attr
SHOWN = "p.PlayerGui.AirshipVeil.Enabled"
# from the start of a Play: when each thing that covers the screen came and went
WATCH = """
local g, log, was, t0 = p.PlayerGui, {}, {}, os.clock()
local function on(name, v) if v ~= was[name] and (v or was[name] ~= nil) then table.insert(log, string.format('%.1f %s %s', os.clock() - t0, name, v and 'on' or 'off')) p:SetAttribute('QACovers', table.concat(log, ' | ')) end was[name] = v end
game:GetService('RunService').Heartbeat:Connect(function()
	local s, a, m, h = g:FindFirstChild('SectionVeil'), g:FindFirstChild('AirshipVeil'), g:FindFirstChild('Screens'), g:FindFirstChild('HUD')
	on('section', s and s.Milestone.Visible or false) on('airship', a and a.Enabled or false) on('window', m and m:FindFirstChild('Dim') ~= nil or false)
	on('offer', h and h:FindFirstChild('OfferCard') and h.OfferCard.Visible and h.Enabled or false) on('film', p:GetAttribute('FilmName') ~= nil or p:GetAttribute('FilmShot') ~= nil)
	on('hub', p:GetAttribute('ActiveState') == 'Hub') on('callback', p:GetAttribute('CallBack') == true)
end)
RS.Remotes.ProfileSnapshot.OnClientEvent:Connect(function(s) if type(s) == 'table' and s.Airship then p:SetAttribute('QANew', tostring(s.Airship.New)) end end)
RS.Remotes.HubAction:FireServer('RequestSnapshot', nil)
p:SetAttribute('QAShipCard', 'Wait') return 1"""
BUTTON = "local b = p.PlayerGui.AirshipVeil:FindFirstChild('SeeShip', true) local m = b.AbsolutePosition + b.AbsoluteSize / 2 return string.format('AT %d %d high %d', m.X, m.Y, b.AbsoluteSize.Y)"
WINDOW = "p:GetAttribute('UIModalOpen') == true and p.PlayerGui.Screens:FindFirstChild('Tab_Trips', true) ~= nil"
CLOSE = "p:SetAttribute('QAOpenScreen', 'x') p:SetAttribute('QAOpenScreen', '') p:SetAttribute('QAShipCard', 'Wait') return 1"
bad = []


def check(name, ok, said=""):
    print("PASS" if ok else "FAIL", name, "|", said, flush=True)
    if not ok:
        bad.append(name)


def begin(save):
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(save))}) return 1", "Edit")
    studio.call("start_stop_play", {"is_start": True})
    for _ in range(40):
        if "|true|Hub|" in client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|'"):
            break
        time.sleep(1.5)
    client(WATCH)


def end():
    for line in studio.call("get_console_output", {}).splitlines():
        if re.search(r"AirshipCard|AirshipScreen|HUDController|attempt to|Stack Begin", line):
            print("LOG", line[:240])
    studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
    studio.call("start_stop_play", {"is_start": False})
    time.sleep(2)
    C.seed(False)


def press():
    at = re.search(r"AT (-?\d+) (-?\d+) high (\d+)", client(BUTTON))
    C.tap(int(at[1]), int(at[2]))
    return int(at[3])


def once():
    save = dict(E.SAVE, Airship={"Trip": "Money", "Crew": ["u0", "u1"], "Since": int(time.time()) - 60, "Hold": [], "Speed": 1, "Cargo": 1, "Cabin": 1, "Treasures": {}})
    begin(save)
    try:
        C.aim()
        check("an old save of section 12 sees it", wait(SHOWN, 60), attr("QACovers"))
        time.sleep(0.5)
        check("the server has kept it", wait("p:GetAttribute('QANew') == 'nil'", 5), attr("QANew"))
        time.sleep(4)
        high = press()
        check("the button opens the ship's window", wait(WINDOW, 5) and not wait(SHOWN, 0.2), f"{high} px high")
        time.sleep(1)
        shot("window")
        client(CLOSE)
        check("it does not come again in this visit", not wait(SHOWN, 14), attr("QACovers"))
        client("p:SetAttribute('QAShipCard', 'Show') return 1")
        time.sleep(4)
        w, h = map(float, client("local v = workspace.CurrentCamera.ViewportSize return string.format('%d %d', v.X, v.Y)").split()[-2:])
        C.tap(w * 0.93, h * 0.6)
        time.sleep(1)
        check("a tap beside it closes it and opens nothing", not wait(SHOWN, 0.2) and not wait(WINDOW, 0.2), attr("QACovers")[-60:])
    finally:
        end()
    save["Airship"]["Seen"] = True
    begin(save)
    try:
        check("he joins again: it does not come", not wait(SHOWN, 30), attr("QACovers") + " New " + attr("QANew"))
    finally:
        end()


def show(want):
    begin(dict(E.SAVE, Airship={"Trip": "Money", "Crew": [], "Since": 0, "Hold": [], "Speed": 1, "Cargo": 1, "Cabin": 1, "Treasures": {}, "Seen": True}))
    try:
        time.sleep(4)
        for label, dev, w, h in ui_sweep.DEVICES:
            if label not in want:
                continue
            ui_sweep.set_device(dev, w, h, "Client")
            time.sleep(2.5)
            C.aim()
            studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            time.sleep(0.6)
            client("p:SetAttribute('QAShipCard', 'Show') task.wait(5.5) return 1")
            r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
            m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
            if m:
                shutil.copy(m[1].replace("\\\\", "/"), OUT / f"card_{label}{pathlib.Path(m[1]).suffix}")
            else:
                print("no clip", r[:200])
            shot(f"card_{label}")
            check(f"{label}: the button is high enough", int(client(BUTTON).split()[-1]) >= 44 or label.startswith("pc"), client(BUTTON))
            press()
            check(f"{label}: it opens the window", wait(WINDOW, 5))
            client(CLOSE)
            time.sleep(1.2)
    finally:
        end()


def calm():
    begin(dict(E.SAVE, Settings={"ReducedMotion": True}, Airship={"Trip": "Money", "Crew": [], "Since": 0, "Hold": [], "Speed": 1, "Cargo": 1, "Cabin": 1, "Treasures": {}, "Seen": True}))
    try:
        time.sleep(3)
        said = client("""p:SetAttribute('QAShipCard', 'Show')
local t = os.clock() while not p.PlayerGui.AirshipVeil.Enabled and os.clock() - t < 8 do task.wait() end
local c = p.PlayerGui.AirshipVeil.AirshipCard.Panel
local function at() local out = {} for _, n in { 'ShipPlace', 'SeeShipHolder' } do local g = c:FindFirstChild(n, true) table.insert(out, tostring(g.Position) .. ' ' .. g.Rotation .. ' ' .. tostring(g.Visible)) end
	for i = 1, 3 do table.insert(out, tostring(c.Deck['Fact' .. i].Visible)) end return tostring(c.Position) .. table.concat(out, ' ') end
local a = at() task.wait(1.5) local b = at() return (a == b and 'still ' or 'MOVES ') .. a .. ' / ' .. b""")
        shot("calm")
        check("under Reduced Motion all of it is there at once and stands still", said.startswith("still") and "false" not in said, said)
    finally:
        end()


def land():
    begin(dict(E.SAVE, BestZone=9, SeenZone=9, ClaimedMilestones={str(z): True for z in range(1, 10)}, Airship={"Trip": "Money", "Crew": [], "Since": 0, "Hold": [], "Speed": 1, "Cargo": 1, "Cabin": 1, "Treasures": {}}))
    try:
        check("before section 10 it does not come", not wait(SHOWN, 12), attr("QACovers"))
        client(E.LISTEN)
        E.fly("land")
        check("after the landing at section 10 or beyond it comes", wait(SHOWN, 60), attr("BestZone"))
        time.sleep(4)
        shot("land_card")
        said = attr("QACovers")
        order = [re.sub(r"^[\d.]+ ", "", s) for s in said.split(" | ")]
        after = [s for s in order[order.index("section off") + 1:] if not s.startswith("callback")] if "section off" in order else []  # CALL THEM BACK! runs out after ten seconds: it comes first
        check("... right after the section's card, before any offer", after[:1] == ["airship on"], said)
    finally:
        end()


def main():
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    OUT.mkdir(parents=True, exist_ok=True)
    args = sys.argv[2:]
    parts = [a for a in args if a in ("once", "show", "calm", "land")] or ["once", "show", "calm", "land"]
    want = [a for a in args if a not in ("once", "show", "calm", "land")] or ["pc_16x9", "ipad_4x3", "phone_16x9", "phone_20x9"]
    for part in parts:
        show(want) if part == "show" else {"once": once, "calm": calm, "land": land}[part]()
    print("AIRSHIP CARD", "FAIL: " + "; ".join(bad) if bad else "PASS", flush=True)


if __name__ == "__main__":
    main()
