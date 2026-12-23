"""Coordinator only (starts and stops Play): training in the Wind Tunnel (Flight/WindTunnel), flown the way a player flies it.
    python tools/tunnel_shots.py pc|phone [part ...]        (default: every part of that device)
On the PC the pointer steers, on the phone a dragging finger; both are real input events, and LEAVE is a real click. Parts:
  visit  a first visit, filmed (30 s): the walk into the ring, the way in, feathers, a gust, gates, LEAVE, the landing
  gates  the three gates, a shut one, a storm cloud, ten seconds of standing still, a window opened over the flight, the keys
  thumb  the finger lifts and lands elsewhere      lost   the answer to a purchase never comes
  wings  another pair of wings is put on in the air, and they are gone for a moment
  grown  a level that lets the Workshop grow: its film on the way out      gears  a picture of each of the wind's six gears
  leaks  ten visits      refused  the server says no to a gate      film   a stat's first level: its film, and back into the tunnel
  dying  he dies, or is taken away, in every phase
  pay    a minute at the highest gear against ShopConfig.TrainCeiling      calm   a visit under Reduced Motion
The parts of one line of PLAYS share a Play and a save. Every check prints PASS or FAIL with its numbers; clip and pictures go to
qa/tunnel/. Seams of TrainingClient (Studio only): QATrain = "auto" flies by itself, QATunnelGate = the stat whose gate to take (or
Storm), QATunnel = what it tells about the flight, ten times a second."""
import json, os, pathlib, re, shutil, sys, threading, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, studio_win, ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT, LOCK = ROOT / "qa" / "tunnel", ROOT / "qa" / ".play_lock"
SAVE = {"WingPower": 2500000, "WingTier": 5, "EquippedWingTier": 5, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True,
        "FtueStep": 6, "BestZone": 6, "Workshop": {"WingSize": 2, "TopSpeed": 2, "Glide": 4}}
LOW = {**SAVE, "WingPower": 300, "WingTier": 4, "EquippedWingTier": 4, "Workshop": {"WingSize": 1, "TopSpeed": 0, "Glide": 0}}
FULL = {**SAVE, "WingPower": 9000000, "WingTier": 6, "EquippedWingTier": 6, "Workshop": {"WingSize": 6, "TopSpeed": 6, "Glide": 5}}
PLAYS = [("pc phone", SAVE, ["visit", "gates", "thumb", "lost", "wings"]), ("pc", FULL, ["grown", "gears", "pay"]), ("pc", LOW, ["leaks", "refused", "film", "dying"]),
         ("pc phone", {**SAVE, "Settings": {"ReducedMotion": True, "InvertY": True}}, ["calm"])]
DEVICE = "phone" if "phone" in sys.argv[1:] else "pc"
MOVED = 160 if DEVICE == "phone" else 180  # the budget was set for a phone, which draws 0.7 of the wind; a PC reached 166 at 16.7 ms a frame
LP = """local Players, RS, Http = game:GetService('Players'), game:GetService('ReplicatedStorage'), game:GetService('HttpService')
local p = Players.LocalPlayer
local function facts() local s = p:GetAttribute('QATunnel') return type(s) == 'string' and Http:JSONDecode(s) or {} end
"""
SP = "local p = game:GetService('Players'):GetPlayers()[1] local S = game:GetService('ServerStorage') "
# for other tools (text_shots.py, hud_shot.py): onto the own spot in two hops, so that the server has seen him near it before his client asks to
# train; and a click in the middle of the screen
STEP_IN = ("local p = game:GetService('Players').LocalPlayer local WC = require(game:GetService('ReplicatedStorage').Config.WorldConfig) "
           "local i = tonumber(p:GetAttribute('AssignedPlotIndex')) or 0 if not WC.Plots[i] or not p.Character then return 'no plot' end "
           "p.Character:PivotTo(WC.TrainSpot(i) * CFrame.new(0, 3.4, -6)) task.wait(1.5) p.Character:PivotTo(WC.TrainSpot(i) + Vector3.new(0, 3.4, 0)) return 'plot ' .. i")
TAP = ("local vi = game:GetService('UserInputService'):CreateVirtualInput() local at = workspace.CurrentCamera.ViewportSize / 2 "
       "vi:SendMouseButton(at, Enum.UserInputType.MouseButton1, true) task.wait(0.05) vi:SendMouseButton(at, Enum.UserInputType.MouseButton1, false) return 1")
PEN = """local WC = require(RS.Config.WorldConfig)
local spot = WC.TrainSpot(tonumber(p:GetAttribute('AssignedPlotIndex')) or 0)
"""

# stays for the whole Play: keeps the facts of a recording (QARec "on" / "off"), and steers with real input while QABot is set
EYES = LP + """local RunS, vi = game:GetService('RunService'), game:GetService('UserInputService'):CreateVirtualInput()
local f, rows, dts, on, t0 = {}, {}, {}, false, 0
local go, left, finger, down = Vector2.zero, 0, nil, false
local function touch(state) vi:SendTouch(7, Enum.UserInputState[state], finger) end
local out = nil
RS.Remotes.HubActionResult.OnClientEvent:Connect(function(a, ok, info) if a == 'Train' then p:SetAttribute('QASaid', tostring(ok) .. ' ' .. Http:JSONEncode(info or {})) end end)
p:GetAttributeChangedSignal('QATunnel'):Connect(function()
  f = facts()
  if f.Phase == 'drop' or f.Phase == 'film' then out = out or os.clock() end
  if not f.Phase then p:SetAttribute('QAOut', out and os.clock() - out) end
  if not f.Phase or f.Phase == 'fly' then out = nil end
  if f.Phase and f.WantX then
    go, left = Vector2.new(f.WantX - f.AimX, f.AimY - f.WantY) * (workspace.CurrentCamera.ViewportSize.Y / 85 / 5), 5
  end
  if on and f.Phase then
    local row = { At = os.clock() - t0, Tilt = workspace.CurrentCamera.CFrame.RightVector.Y }
    for k, x in f do row[k] = x end
    for k, x in row do row[k] = if type(x) == 'number' then math.floor(x * 1000 + 0.5) / 1000 else x end
    table.insert(rows, row)
  end
end)
RunS.RenderStepped:Connect(function(dt) if on then table.insert(dts, dt) end end)
p:GetAttributeChangedSignal('QARec'):Connect(function()
  if p:GetAttribute('QARec') == 'on' then rows, dts, on, t0 = {}, {}, true, os.clock() return end
  on = false
  table.sort(dts)
  local n = #dts
  p:SetAttribute('QARecOut', Http:JSONEncode({ Rows = rows, Frames = n, Mid = n > 0 and dts[math.ceil(n / 2)] * 1000 or 0, Slow = n > 0 and dts[math.ceil(n * 0.98)] * 1000 or 0 }))
end)
RunS.Heartbeat:Connect(function()
  local mode = p:GetAttribute('QABot')
  if not mode or f.Phase ~= 'fly' or f.Paused or not f.WantX then
    if down then down = false touch('End') end
    return
  end
  local size = workspace.CurrentCamera.ViewportSize
  if mode == 'mouse' then
    pcall(vi.SendMousePosition, vi, size * Vector2.new(0.5 + f.WantX / (2.3 * 17), 0.5 - f.WantY / (2.3 * 11))) -- it may not go over Roblox's own buttons
  elseif not down then
    finger, down, left = size * 0.5, true, 0
    touch('Begin')
  elseif left > 0 then
    left -= 1
    finger += go
    touch('Change')
    if finger.X < size.X * 0.15 or finger.X > size.X * 0.85 or finger.Y < size.Y * 0.2 or finger.Y > size.Y * 0.8 then down = false touch('End') end
  end
end)
return 'eyes open'"""

# how the player stands in the hub: what a visit must give back
LOOK = LP + """local cam, ch = workspace.CurrentCamera, p.Character
local h = ch and ch:FindFirstChildOfClass('Humanoid')
if not h or not h.RootPart then return 'LOOK {}' end
local was, a = ch:GetPivot(), cam.CFrame.Position
ch:PivotTo(was * CFrame.new(0, 0, -3)) task.wait(0.3) -- forward: a post of the bar stands on either side of him
local free = (cam.CFrame.Position - a).Magnitude > 0.5 or string.format('camera %.1f, he %.1f studs, %s', (cam.CFrame.Position - a).Magnitude, (ch:GetPivot().Position - was.Position).Magnitude, cam.CameraType.Name)
ch:PivotTo(was * CFrame.new(0, 0, -8)) task.wait(0.2) -- not back into the ring: it would take him up again
local pg, hud, hidden, stray = p.PlayerGui, {}, 0, {}
for _, n in { 'HUD', 'TopbarHUD', 'TunnelUI', 'CloudCover' } do local g = pg:FindFirstChild(n) if g and g.Enabled then table.insert(hud, n) end end
for _, n in { 'Right', 'Sidebar', 'Currency' } do local g = pg.HUD:FindFirstChild(n) if g and g.Visible then table.insert(hud, n) end end
for _, d in ch:GetDescendants() do if d:IsA('BasePart') and d.Name ~= 'HumanoidRootPart' and d.LocalTransparencyModifier > 0.5 then hidden += 1 end end
if workspace:FindFirstChild('WindTunnel') then table.insert(stray, 'WindTunnel') end
local room, kept = workspace:FindFirstChild('ClientFlightFilm'), 0
for _, d in (if room then room:GetChildren() else {}) do if d.Name == 'FlightDouble' then kept += 1 end end -- one is built on the way to the ring
if kept > 1 then table.insert(stray, kept .. ' copies') end
local L = game:GetService('Lighting') local sky = L:FindFirstChildOfClass('Sky')
return 'LOOK ' .. Http:JSONEncode({ free = free, walk = h.WalkSpeed, jump = h.JumpHeight, power = h.JumpPower, hip = math.floor(h.HipHeight * 50 + 0.5) / 50, turns = h.AutoRotate, touch = game:GetService('GuiService').TouchControlsEnabled,
  hud = table.concat(hud, ' '), training = p:GetAttribute('Training') == true, hidden = hidden, stray = table.concat(stray, ' '), sky = sky and sky.SkyboxFt or '', clock = math.floor(L.ClockTime * 10 + 0.5) / 10,
  wings = ch:FindFirstChild('ConstellationWings') ~= nil })"""
COUNT = LP + """local out, n = {}, 0
for _, c in workspace:GetChildren() do local k = #c:GetDescendants() + 1 out[c.Name] = (out[c.Name] or 0) + k n += k end
return 'COUNT ' .. Http:JSONEncode({ n = n, by = out })"""

results, base = [], {}


def last(code, where="Client"):
    return (studio.run(code, where).strip().splitlines() or [""])[-1]


def grab(code, where="Client"):
    m = re.search(r"\w+ (\{.*\}|\[.*\])$", last(code, where))
    return json.loads(m.group(1)) if m else {}


def attr(name, value):
    last(LP + f"p:SetAttribute('{name}', {value}) return 1")


def srv(code):
    return last(SP + code, "Server")


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}", flush=True)
    return ok


def until(cond, secs=10):
    """seconds until `cond` (Luau; f = the flight's facts, p = the player) is true, or None"""
    m = re.match(r"MET ([\d.]+)", last(LP + f"""local t = os.clock()
while os.clock() - t < {secs} do
  local f = facts()
  if {cond} then return string.format('MET %.2f', os.clock() - t) end
  task.wait()
end
return 'NEVER'"""))
    return float(m.group(1)) if m else None


def facts():
    return grab(LP + "return 'F ' .. Http:JSONEncode(facts())")


def count():
    return grab(LP + "return 'N ' .. tostring(p:GetAttribute('QATrainCount'))")


def levels():
    return last(LP + "return 'L ' .. tostring(p:GetAttribute('Workshop')) .. ' ' .. tostring(p:GetAttribute('WingPower'))")[2:].split()


def rec(on):
    attr("QARec", "'on'" if on else "'off'")
    if on:
        return None
    n = int(last(LP + "task.wait(0.2) return 'N ' .. #tostring(p:GetAttribute('QARecOut'))")[2:])
    text = "".join(last(LP + f"return '<' .. string.sub(p:GetAttribute('QARecOut'), {i + 1}, {i + 15000}) .. '>'")[1:-1] for i in range(0, n, 15000))
    return json.loads(text)


def camera(name=None):
    """Studio's own recorder: camera() starts it, camera(name) ends it (30 s at the most) and says whether the clip has a picture"""
    if not name:
        studio_win.run("wake")
        studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
        return None
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        print("   no clip:", r[:200], flush=True)
        return False
    clip = OUT / f"{DEVICE}_{name}.mp4"
    shutil.copyfile(m.group(1).replace("\\\\", "\\"), clip)
    return b"avc1" in clip.read_bytes()


def shot(name):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{DEVICE}_{name}.png")
    studio.call("screen_capture", {"capture_id": f"tunnel_{name}", "datamodel_type": "Client"})


def key(code, ms=0):
    acts = [{"action": "keyPress", "key_code": code}] if not ms else [{"action": "keyDown", "key_code": code}, {"action": "wait", "wait_time_ms": ms}, {"action": "keyUp", "key_code": code}]
    studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": acts})


def click(path):
    """a real click on a button; on the phone a finger, because clicks miss there"""
    if DEVICE == "phone":
        return last(LP + f"""local b, vi = p.PlayerGui.{path}, game:GetService('UserInputService'):CreateVirtualInput()
vi.ScreenInsets = Enum.ScreenInsets.CoreUISafeInsets
local at = b.AbsolutePosition + b.AbsoluteSize / 2
vi:SendTouch(3, Enum.UserInputState.Begin, at) task.wait(0.08) vi:SendTouch(3, Enum.UserInputState.End, at) task.wait(0.05) return 'tapped'""")
    name = last(LP + "return p.Name")
    return studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
        {"action": "mouseButtonClick", "mouse_button": "left", "instance_path": f"game.Players.{name}.PlayerGui.{path}"}]})


def bot(on, gate=None):
    attr("QATunnelGate", f"'{gate}'" if gate else "nil")
    attr("QABot", ("'touch'" if DEVICE == "phone" else "'mouse'") if on else "nil")


def enter(auto=True, gate=None):
    """a visit without the walk; returns the seconds from the server's yes to the tunnel"""
    attr("QATrain", "'auto'" if auto else "nil")
    attr("QATunnelGate", f"'{gate}'" if gate else "nil")
    for wait in (0.7, 4):  # Studio's server sees a moved avatar late at times, and refuses who is not at his pen: the second try gives it time
        last(LP + PEN + f"p.Character:PivotTo(spot + Vector3.new(0, 3.4, 0)) task.wait({wait}) RS.Remotes.HubAction:FireServer('Train', {{ On = true }}) return 1")
        time.sleep(0.5)  # a snippet that runs while the game changes the camera's type sets it back at its end (Studio's own tool does)
        if until("f.Phase == 'fly'", 6) is not None:
            return facts().get("Age")
        print("   no flight, the server said:", last(LP + "return tostring(p:GetAttribute('QASaid'))"), facts(), flush=True)
    return None


def leave(by="key"):
    """seconds he was on the way out (the part of it that had begun by then), or None"""
    attr("QAOut", "nil")
    if by == "key":
        key("X")
    else:
        click("TunnelUI.Leave.Inner.LeaveButton")
    for _ in range(14):
        time.sleep(1)
        out = last(LP + "return 'OUT ' .. tostring(p:GetAttribute('QAOut'))")[4:]
        if out != "nil":
            return float(out)
    return None


def given_back(name):
    """he stands in the hub again as he did before the first visit"""
    if last(LP + """local n = 0 for _, m in game:GetService('LogService'):GetLogHistory() do if string.find(m.message, 'changed camera type', 1, true) then n += 1 end end
if n == (p:GetAttribute('QAReset') or 0) then return 'untouched' end
p:SetAttribute('QAReset', n) task.delay(0.3, function() workspace.CurrentCamera.CameraType = Enum.CameraType.Custom end) return 'reset'""") == "reset":
        time.sleep(0.6)  # Studio's own tool took the camera out of the game's hands (see enter)
    for _ in range(5):  # the clouds are still opening
        if last(LP + "local g = p.PlayerGui:FindFirstChild('CloudCover') return tostring(g ~= nil and g.Enabled)") != "true":
            break
        time.sleep(0.4)
    now = grab(LOOK)
    odd = {k: (base.get(k), now.get(k)) for k in base if base.get(k) != now.get(k)}
    return check(name, now and not odd, "camera, walking, HUD, sky and avatar as before" if not odd else f"(before, now) {odd}")


def killed(how):
    if how == "dies":
        srv("p.Character.Humanoid.Health = 0 return 1")
        last(LP + "local c = p.Character local t = os.clock() while p.Character == c and os.clock() - t < 12 do task.wait(0.1) end return 1")
        time.sleep(2.5)
    else:
        srv("p.Character:PivotTo(p.Character:GetPivot() + Vector3.new(0, 4, 46)) return 1")
        time.sleep(2)


# --------------------------------------------------------------------------------------------------- the parts

flown = []  # a Play's first visit has the long way in


def visit():
    flown.append(1)
    last(LP + PEN + "p.Character:PivotTo(spot * CFrame.new(-1.5, 3.4, -10) * CFrame.Angles(0, math.pi, 0)) return 1")
    time.sleep(1.6)
    camera()
    t0 = time.time()
    rec(True)
    last(LP + PEN + "p.Character.Humanoid:MoveTo(spot.Position) return 1")
    time.sleep(1.5)
    in_s = until("f.Phase == 'fly'", 9)
    age = facts().get("Age", 0)
    hand = LP + "local h = p.PlayerGui.TunnelUI.Hand return tostring(h.Visible)"
    time.sleep(1.5)
    hint = last(hand)
    bot(True)
    time.sleep(2.5)
    hint += " " + last(hand)
    beats = 0
    while time.time() - t0 < 23.5:
        if until("f.Beat ~= ''", 24 - (time.time() - t0)) is None:
            break
        beats += 1
        until("f.Beat == ''", 4)
    n, f = count(), facts()
    bot(False)
    out_s = leave("click")
    time.sleep(max(0, 29.4 - (time.time() - t0)))
    seen = camera("visit")
    data = rec(False)
    if not seen:
        print("   Studio's recorder made a clip without a picture (it does so for some minutes after one of its files broke off): pictures instead", flush=True)
        enter()
        for i in range(12):
            shot(f"still_{i:02d}")
            time.sleep(0.6)
        leave()
    rows = [x for x in data.get("Rows", []) if x["Phase"] == "fly"]
    check("walking into the ring starts the flight, a first visit in about 2.5 s", in_s is not None and 1.9 <= age <= 3.4, f"{age:.2f} s from the server's yes to the tunnel")
    check("the hand shows on a first visit until he steers", hint == "true false", f"visible before and after: {hint}")
    if not rows:
        return check("he flies", False, f"{data and data.get('Frames')} frames, no facts")
    secs = rows[-1]["At"] - rows[0]["At"]
    off = sorted(((x["AimX"] - x["WantX"]) ** 2 + (x["AimY"] - x["WantY"]) ** 2) ** 0.5 for x in rows)
    check(f"real {'drags' if DEVICE == 'phone' else 'pointer moves'} steer him", off[len(off) // 2] < 6, f"half the time within {off[len(off) // 2]:.1f} studs of where the hand wants him")
    check("feathers are caught and paid", n.get("Flaps", 0) > 1.3 * secs, f"{n} in {secs:.0f} s, gear {f.get('Gear')}, {f.get('Hits')} storm clouds")
    first = [x for x in rows if x["At"] - rows[0]["At"] < 20]
    check("no storm cloud in the first 20 s of a first visit", first and first[-1]["Hits"] == 0, f"{first[-1]['Hits']} hits")
    check("a gust turns the wind up and gates come", f.get("Gear", 1) > 1 and beats > 0, f"gear {f.get('Gear')}, {beats} levels bought, levels {levels()}")
    real = [x for x in rows if x["At"] > rows[0]["At"] + 2]
    check("the real one is held over his Workshop meanwhile", real and max(abs(x["High"] - x["Rise"]) for x in real) < 1.2 and max(x["Off"] for x in real) < 1.5,
          f"{min(x['High'] for x in real):.1f} to {max(x['High'] for x in real):.1f} studs over the floor (wanted {real[-1]['Rise']:.1f}), at most {max(x['Off'] for x in real):.1f} beside his spot, {real[-1]['Off']:.1f} at the end")
    check("LEAVE (a real click) brings him back", out_s is not None, f"{out_s and round(out_s, 1)} s")
    check(f"at most {MOVED} parts move in a frame", max(x["Moved"] for x in rows) <= MOVED, f"{max(x['Moved'] for x in rows)}")
    check("the frames hold", data["Mid"] < 18.5, f"{data['Frames']} frames, middle {data['Mid']:.1f} ms, slowest fiftieth {data['Slow']:.1f} ms (Studio, in the background)")
    given_back("after the visit")


def gates():
    age = enter(False)
    if flown:
        check("a later visit takes about 0.8 s", age is not None and age < 1.7, f"{age and round(age, 2)} s to the tunnel, clouds and all")
    seen = grab(LP + "local h = {} for _, g in p.PlayerGui.HUD:GetChildren() do if g:IsA('GuiObject') and g.Visible then table.insert(h, g.Name) end end return 'H ' .. Http:JSONEncode(h)")
    # the Tailwind card of the old training screen
    wallet = LP + "local g = p.PlayerGui.TunnelUI local function px(b) return math.floor(math.min(b.AbsoluteSize.X, b.AbsoluteSize.Y)) end " \
                  "return 'W ' .. Http:JSONEncode({ dust = p:GetAttribute('Stardust'), rate = p:GetAttribute('TrainRate'), card = g.Upgrade.Visible, buy = px(g.Upgrade.Inner.Card.UpgradeButton), leave = px(g.Leave.Inner.LeaveButton) })"
    a = grab(wallet)
    shot("card")
    click("TunnelUI.Upgrade.Inner.Card.UpgradeButton")
    time.sleep(1.2)
    b = grab(wallet)
    check("its card sells the next Tailwind to a real click", a.get("card") and b.get("dust", 0) < a["dust"] and b["rate"] > a["rate"], f"money {a.get('dust')} to {b.get('dust')}, a second in the wind {a.get('rate')} to {b.get('rate')}")
    if DEVICE == "phone":
        check("both buttons are big enough for a thumb", min(a.get("buy", 0), a.get("leave", 0)) >= 44, f"smaller side in pixels: BUY {a.get('buy')}, LEAVE {a.get('leave')}")
    check("the HUD's columns are away while he flies", not {"Right", "Sidebar", "Currency"} & set(seen), f"left: {seen}")
    for stat in ("WingSize", "TopSpeed", "Glide"):
        was = levels()
        bot(True, stat)
        t = until(f"f.Beat == '{stat}'", 40)
        if t is not None:
            time.sleep(0.55)
            shot("gate_" + stat)
            until("f.Beat == ''", 4)
        now = levels()
        k = ("WingSize", "TopSpeed", "Glide").index(stat)
        ups = [int(b) - int(a) for a, b in zip(was[0].split(","), now[0].split(","))]
        check(f"the {stat} gate buys one level", t is not None and ups == [int(i == k) for i in range(3)] and float(now[1]) < float(was[1]), f"after {t} s; levels and power {was} to {now}")
    # Glide is at the cap of tier 5 now: its gate is shut
    was = levels()
    bot(True, "Glide")
    rec(True)
    t = until("f.Left > 0 and f.Left < 330", 40)
    camera()
    if until("f.Left > 0 and f.Left < 150", 6) is not None:
        shot("gate_shut")
        until("f.Left < 0", 6)
        time.sleep(0.6)
    rows = rec(False)["Rows"]
    near = [x for x in rows if 0 <= x["Left"] < 40]
    now = levels()
    check("a shut gate sells nothing and lets him through", t is not None and was[0] == now[0] and near and not any(x["Asked"] for x in near) and abs(near[-1]["X"] - 17) < 6,
          f"levels {was[0]} to {now[0]}, he was at x {near and round(near[-1]['X'], 1)}")
    # a storm cloud
    bot(True, "Storm")
    f0 = facts()
    rec(True)
    t = until(f"f.Hits > {f0.get('Hits', 0)}", 18)
    if t is not None:
        time.sleep(0.15)
        shot("storm")
    time.sleep(1.2)
    camera("shut_and_storm")
    rows = [f0] + rec(False)["Rows"]
    i = next((k for k, x in enumerate(rows) if x["Hits"] > f0.get("Hits", 0)), None)
    check("a storm cloud costs a gear and three feathers", i and rows[i]["Gear"] == max(rows[i - 1]["Gear"] - 1, 1) and rows[i]["Queue"] <= max(rows[i - 1]["Queue"] - 2, 0),
          i and f"gear {rows[i - 1]['Gear']} to {rows[i]['Gear']}, waiting feathers {rows[i - 1]['Queue']} to {rows[i]['Queue']}")
    # a window over it
    bot(True)
    time.sleep(1)
    attr("QAOpenScreen", "'Shop'")
    time.sleep(1.6)
    a = facts()
    time.sleep(2)
    b = facts()
    ui = last(LP + "return tostring(p.PlayerGui.TunnelUI.Enabled)")
    attr("QAOpenScreen", "''")
    until("not f.Paused", 4)
    time.sleep(1.5)
    d = facts()
    check("a window stops the wind, and it goes on after it", a.get("Paused") and b["S"] - a["S"] < 4 and b["Hits"] == a["Hits"] and ui == "false" and d["S"] - b["S"] > 60 and not d["Paused"],
          f"{b['S'] - a['S']:.1f} studs in 2 s under the window, tunnel screen {ui}, then {d['S'] - b['S']:.0f} studs in 1.5 s")
    # the keys
    bot(False)
    time.sleep(0.3)
    got = {}
    for k, axis, way in (("A", "AimX", -1), ("Right", "AimX", 1), ("W", "AimY", 1), ("Down", "AimY", -1)):
        key({"A": "D", "Right": "Left", "W": "S", "Down": "Up"}[k], 300)  # away from the edge first
        a = facts()
        key(k, 250)
        b = facts()
        got[k] = round(way * (b[axis] - a[axis]), 1)
    check("W A S D and the arrows steer", all(v > 3 for v in got.values()), f"studs in a quarter of a second {got}")
    # standing still
    until("not f.Idle", 1)
    rec(True)
    t = until("f.Idle", 12)
    until("f.Queue == 0", 5)  # what he had caught before still goes out
    time.sleep(0.5)
    a = count()
    time.sleep(4)
    b = count()
    rows = [x for x in rec(False)["Rows"] if x["Idle"]]
    shot("idle")
    check("after 8 s without a hand on it the wind calms and nothing is sent", t is not None and 6.5 < t < 9 and a == b and rows[-1]["Fly"] < 60, f"after {t} s; flaps {a.get('Flaps')} and {b.get('Flaps')}, wind {rows and round(rows[-1]['Fly'])}")
    key("D", 150)
    check("a key wakes it", until("not f.Idle", 1) is not None, "")
    check("LEAVE", leave("click") is not None, "")
    given_back("after the gates")


def thumb():
    if DEVICE != "phone":
        return
    enter(False)
    time.sleep(1)
    r = grab(LP + """local vi, size = game:GetService('UserInputService'):CreateVirtualInput(), workspace.CurrentCamera.ViewportSize
local out = {}
local function tell(n) task.wait(0.25) local f = facts() out[n] = { math.floor(f.AimX * 10 + 0.5) / 10, math.floor(f.AimY * 10 + 0.5) / 10 } end
local function t(s, x, y) vi:SendTouch(9, Enum.UserInputState[s], size * Vector2.new(x, y)) end
tell('Start') t('Begin', 0.3, 0.7) tell('Down') t('Change', 0.35, 0.7) tell('Dragged') t('End', 0.35, 0.7) tell('Up')
t('Begin', 0.75, 0.3) tell('Elsewhere') t('Change', 0.7, 0.3) tell('Back') t('End', 0.7, 0.3)
return 'T ' .. Http:JSONEncode(out)""")
    k = r and r["Dragged"][0] - r["Start"][0]
    check("a finger moves him only by its drag, wherever it lands", r and r["Down"] == r["Start"] and k > 2 and r["Elsewhere"] == r["Dragged"] and abs(r["Back"][0] - r["Start"][0]) < 0.6, json.dumps(r))
    leave("click")


def lost():
    enter(gate="WingSize" if int(levels()[0].split(",")[0]) < 5 else "TopSpeed")
    was = levels()
    if until("f.Left > 0 and f.Left < 160", 40) is None:
        return check("no answer to a purchase", False, "no gate came")
    rec(True)
    # the server drops what comes faster than twelve requests a second: the purchase is lost among these
    last(LP + "local t = os.clock() while os.clock() - t < 4.6 do for _ = 1, 6 do RS.Remotes.HubAction:FireServer('Nope') end task.wait() end return 1")
    time.sleep(1)
    rows = rec(False)["Rows"]
    asked = [x["At"] for x in rows if x["Asked"]]
    after = [x for x in rows if asked and x["At"] > asked[-1] + 1.4]
    now = levels()
    check("no answer to a purchase: he waits two seconds at the most, flies on, and nothing was bought", asked and asked[-1] - asked[0] < 2.3 and after and after[0]["Fly"] > 70 and was[0] == now[0] and not any(x["Beat"] for x in rows),
          f"asked for {asked and round(asked[-1] - asked[0], 2)} s, then {after and round(after[0]['Fly'])} studs a second, levels {was[0]} to {now[0]}")
    leave()


def wings():
    enter()
    time.sleep(1)
    rec(True)
    srv("S:SetAttribute('TestWing', '7:2000000') return 1")
    t = until("f.Tier == 7", 6)
    time.sleep(0.6)
    shot("new_wings")
    srv("local w = p.Character:FindFirstChild('ConstellationWings') if w then w:Destroy() end return 1")
    time.sleep(1.2)
    srv("S:SetAttribute('TestWing', '6:5000000') return 1")
    t2 = until("f.Tier == 6", 6)
    rows = rec(False)["Rows"]
    check("a new pair of wings is on him in the air, and he is never without", t is not None and t2 is not None and all(x["Wings"] for x in rows), f"after {t} s and {t2} s, {sum(not x['Wings'] for x in rows)} of {len(rows)} looks without wings")
    leave()


def grown():
    see = LP + "local r = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')].TrainRig for _, x in r:GetChildren() do local q = x:FindFirstChild(x.Name) if q and q.Transparency < 1 then return 'SEE ' .. x.Name end end return 'SEE none'"
    was = last(see)
    enter(gate="Glide")
    t = until("f.Beat == 'Glide'", 40)
    until("f.Beat == ''", 4)
    mid = last(see)
    attr("QAOut", "nil")
    camera()
    key("X")
    t2 = until("f.Phase == 'film'", 4)
    time.sleep(4)
    shot("grown_film")
    t3 = None
    for _ in range(20):
        time.sleep(1.5)
        out = last(LP + "return 'OUT ' .. tostring(p:GetAttribute('QAOut'))")[4:]
        if out != "nil":
            t3 = float(out)
            break
    camera("grown")
    now = last(see)
    check("a level that lets the Workshop grow has its film on the way out", None not in (t, t2, t3) and was == mid and now != was, f"{was}, {mid} in the tunnel, {now} after the film ({t3 and round(t3, 1)} s), levels {levels()[0]}")
    given_back("after that film")


def gears():
    """after grown() every level waits for the next wing tier, so no gate comes in between"""
    enter()
    got = []
    for n in range(1, 7):
        if until(f"f.Look == {n}", 14) is None:
            break
        if n == 3:
            camera()
        time.sleep(1.2)
        shot(f"gear{n}")
        got.append(n)
    if len(got) > 2:
        camera("gears")
    check("six gears, each in a sky of its own", len(got) == 6, f"{got}")
    puffs = last(LP + """local n, was, t = 0, {}, os.clock()
while os.clock() - t < 3 do
	for _, s in game:GetService('SoundService'):GetChildren() do
		if s.Name == 'Sfx_FxFlapBurst' then
			local at = if s.IsPlaying then s.TimePosition else -1
			if at >= 0 and at < (was[s] or -1) + (if (was[s] or -1) < 0 then 9 else 0) then n += 1 end
			was[s] = at
		end
	end
	game:GetService('RunService').Heartbeat:Wait()
end
return 'PUFFS ' .. n""")
    check("the Workshop's Flap Burst sounds with the feathers", int(puffs.split()[-1]) >= 3, f"{puffs} in 3 s")
    leave()


def leaks():
    n = [grab(COUNT)]
    for i in range(10):
        if enter() is None or time.sleep(0.6) or leave() is None:
            return check("ten visits", False, f"visit {i + 1} did not end")
        if i in (0, 9):
            time.sleep(1)
            n.append(grab(COUNT))
    odd = {k: (n[1]["by"].get(k), v) for k, v in n[2]["by"].items() if n[1]["by"].get(k) != v}
    check("ten visits leave nothing behind", abs(n[2]["n"] - n[1]["n"]) <= 0 or not odd, f"{n[0]['n']} things in the world before the first, {n[1]['n']} after it, {n[2]['n']} after the tenth {odd}")
    given_back("after ten visits")


def refused():
    """the wallet on this screen says yes and the server says no"""
    enter(gate="WingSize")
    was = levels()[0]
    last(LP + "local function rich() if p:GetAttribute('QARich') and p:GetAttribute('WingPower') < 1e12 then p:SetAttribute('WingPower', 1e12) end end "
              "p:SetAttribute('QARich', true) p:GetAttributeChangedSignal('WingPower'):Connect(rich) rich() return 1")
    rec(True)
    t = until("f.Asked", 45)
    if t is not None:
        time.sleep(0.3)
        shot("gate_refused")
    time.sleep(2.2)
    rows = rec(False)["Rows"]
    attr("QARich", "nil")
    asked = [x["At"] for x in rows if x["Asked"]]
    after = [x for x in rows if asked and x["At"] > asked[-1] + 1.6]
    check("the server's no: the gate shuts, nothing is bought, he flies on", asked and asked[-1] - asked[0] < 1.2 and not any(x["Beat"] for x in rows) and levels()[0] == was and after and after[0]["Fly"] > 70,
          f"asked for {asked and round(asked[-1] - asked[0], 2)} s, then {after and round(after[0]['Fly'])} studs a second, levels {was} to {levels()[0]}")
    leave()


def film():
    was = levels()
    enter(gate="TopSpeed")
    if until("f.Left > 0 and f.Left < 160", 45) is not None:
        camera()
    a = facts()
    t = until("f.Phase == 'film'", 45)
    time.sleep(3)
    shot("film")
    t2 = until("f.Phase == 'fly'", 40)
    b = facts()
    time.sleep(0.8)
    shot("after_film")
    check("a stat's first level plays its film and the flight goes on in the same wind", None not in (t, t2) and b.get("Gear") == a.get("Gear"), f"gate after {t} s, film {t2 and round(t2 + 3, 1)} s, gear {a.get('Gear')} and {b.get('Gear')}, levels {was[0]} to {levels()[0]}")
    time.sleep(1.5)
    f = facts()
    camera("film")
    check("he flies again after it", f.get("Phase") == "fly" and f.get("Fly", 0) > 60, f"{f.get('Fly') and round(f['Fly'])} studs a second")
    leave()
    given_back("after the film")


def dying():
    srv("S:SetAttribute('TestWing', '4:950') return 1")
    time.sleep(1)
    for how, phase, cond, gate in (("dies", "on the way in", None, None), ("dies", "in flight", "f.Phase == 'fly' and f.Age > 2", None), ("dies", "at a gate", "(f.Left or -1) > 0 and f.Left < 70", "WingSize"),
                                   ("dies", "in a film", "f.Phase == 'film'", "Glide"), ("dies", "falling out", "f.Phase == 'drop'", None), ("dies", "landing", "f.Phase == 'out'", None),
                                   ("is taken away", "on the way in", None, None), ("is taken away", "in flight", "f.Phase == 'fly' and f.Age > 2", None)):
        attr("QATrain", "'auto'")
        attr("QATunnelGate", f"'{gate}'" if gate else "nil")
        last(LP + PEN + "p.Character:PivotTo(spot + Vector3.new(0, 3.4, 0)) task.wait(1) RS.Remotes.HubAction:FireServer('Train', { On = true }) return 1")
        t = until("f.Phase == 'in'", 5) if not cond else None
        if phase in ("falling out", "landing"):
            until("f.Phase == 'fly' and f.Age > 1.6", 6)
            key("X")
        if cond:
            t = until(cond, 45)
        if phase == "in a film":
            time.sleep(2.5)
        killed(how)
        if t is None:
            check(f"he {how} {phase}", False, f"that phase never came: {facts()}")
        given_back(f"he {how} {phase}")
        if until("not f.Phase", 1) is None:
            leave()


def pay():
    srv("S:SetAttribute('TestWing', '1:0') return 1")  # grown() has bought a level of every stat, and each next one waits for a wing tier: no gate comes
    time.sleep(1.5)
    enter()
    t = until("f.Gear == 6", 80)
    get = LP + "return 'P ' .. Http:JSONEncode({ power = p:GetAttribute('WingPower'), rate = p:GetAttribute('TrainRate'), most = require(RS.Config.ShopConfig).TrainCeiling(), at = os.clock() })"
    a, n0 = grab(get), count()
    rec(True)
    time.sleep(8)
    shot("gear6")
    time.sleep(52 - 8)
    b, n1 = grab(get), count()
    data = rec(False)
    secs = b["at"] - a["at"]
    flaps, rates = n1["Flaps"] - n0["Flaps"], (b["power"] - a["power"]) / (a["rate"] * secs)
    check("a minute in the highest wind pays no more than the ceiling", t is not None and rates <= a["most"] * 1.02, f"{rates:.2f} AFK rates of at most {a['most']}, {secs:.0f} s, {t} s to gear 6, power {a['power']} to {b['power']} at a rate of {a['rate']} to {b['rate']}")
    check("and at least 80 % of three flaps a second", flaps / secs >= 0.8 * 3, f"{flaps / secs:.2f} a second, {n1['Refused'] - n0['Refused']} refused")
    check(f"at most {MOVED} parts move in a frame", max(x.get("Moved", 999) for x in data["Rows"]) <= MOVED, f"{max(x.get('Moved', 999) for x in data['Rows'])}; frames: middle {data['Mid']:.1f} ms, slowest fiftieth {data['Slow']:.1f} ms")
    leave()


def calm():
    age = enter()
    rec(True)
    t = until("f.Beat ~= ''", 40)
    time.sleep(0.6)
    shot("calm_gate")
    until("f.Beat == ''", 4)
    turn = last(LP + """local r = workspace:FindFirstChild('RingB_Tint', true) if not r then return 'TURN none' end
local a = r.CFrame.UpVector task.wait(0.5) return string.format('TURN %.3f', (r.CFrame.UpVector - a).Magnitude)""")
    shot("calm")
    rows = [x for x in rec(False)["Rows"] if x["Phase"] == "fly"]
    tilt = max(abs(x["Tilt"]) for x in rows) if rows else 9
    check("Reduced Motion: the view never tilts, the rings stand still", age is not None and t is not None and tilt < 0.004 and turn == "TURN 0.000", f"tilt {tilt:.3f}, {turn}")
    attr("QATrain", "nil")
    key("W", 300)
    a = facts()
    key("S", 250)
    b = facts()
    check("the setting Invert Up and Down holds here too", b.get("AimY", 0) - a.get("AimY", 0) > 3, f"S moves him from {a.get('AimY')} to {b.get('AimY')}")
    check("LEAVE", leave() is not None, "")
    given_back("after a calm visit")


# --------------------------------------------------------------------------------------------------- one Play

def seed(save):
    studio.run(f"local S = game:GetService('ServerStorage') S:SetAttribute('TestOldSave', {studio.lstr(json.dumps(save)) if save else 'nil'}) S:SetAttribute('TestWing', nil) return 1", "Edit")


def log(where):
    bad = grab("local out = {} for _, m in game:GetService('LogService'):GetLogHistory() do if m.messageType == Enum.MessageType.MessageError or m.messageType == Enum.MessageType.MessageWarning then "
               "table.insert(out, string.sub(m.message, 1, 260)) end end return 'E ' .. game:GetService('HttpService'):JSONEncode(out)", where)
    # not ours: Studio's own tools, three pictures of the corridor that no longer load, and the junk that lost() sends
    return sorted({x.replace("\n", " ") for x in bad if not re.search(r"Assistant|changed camera type|TeamCreate|DataStore|StudioAccessToApis|do_not_fallback_to_baseline|HubAction rejected", x)})


def play(save, parts):
    seed(save)
    try:
        studio.call("start_stop_play", {"is_start": True})
        t0 = time.time()
        ui_sweep.set_device(*next(d for d in ui_sweep.DEVICES if d[0] == ("phone_20x9" if DEVICE == "phone" else "pc_16x9"))[1:], "Client")
        while time.time() - t0 < 70 and last(LP + "return tostring(p:GetAttribute('ActiveState')) .. tostring(p:GetAttribute('DataLoaded')) .. tostring(p:GetAttribute('IntroPending') == true)") != "Hubtruefalse":
            time.sleep(1)
        time.sleep(4)
        last(EYES)
        last(LP + PEN + "p.Character:PivotTo(spot * CFrame.new(-1.5, 3.4, -10)) task.wait(1.5) return 1")
        base.clear()
        base.update(grab(LOOK))
        print(f"--- {DEVICE}, in the hub after {time.time() - t0:.0f} s: {json.dumps(base)}", flush=True)
        for part in parts:
            t1 = time.time()
            try:
                globals()[part]()
            except Exception as e:  # the other parts still run
                check(part, False, f"the probe stopped: {type(e).__name__} {e}; {facts()}")
            attr("QATrain", "nil")
            bot(False)
            if until("not f.Phase", 0.1) is None and leave() is None:
                print("   still in the tunnel:", facts(), flush=True)
            print(f"    ({part}: {time.time() - t1:.0f} s)", flush=True)
        for where in ("Server", "Client"):
            bad = log(where)
            check(f"no errors or warnings on the {where.lower()}", not bad, " | ".join(bad[-12:]))
    finally:
        studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
        studio.call("start_stop_play", {"is_start": False})
        time.sleep(2)
        seed(None)


def main():
    want = [a for a in sys.argv[1:] if a not in ("pc", "phone")]
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    OUT.mkdir(parents=True, exist_ok=True)
    LOCK.mkdir()
    studio_win.run("show")  # a minimized Studio draws nothing and films nothing
    try:
        for devices, save, parts in PLAYS:
            parts = [x for x in parts if x in want or not want]
            if parts and DEVICE in devices.split():
                play(save, parts)
    finally:
        LOCK.rmdir()
    print(f"{'PASS' if all(results) else 'FAIL'}  tunnel_shots {DEVICE}: {sum(results)} of {len(results)} checks")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
