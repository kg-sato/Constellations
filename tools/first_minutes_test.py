"""A new player's first minutes in the running game, with real clicks (audit of 2 January 2027): at his very first pet only PUT IN PEN, the one quiet line that says
the next step (UI/NextStep), no "Train" card right after a training, the world's signs fade behind the numbers of a phone, one way off the launch pad. Starts and stops
Play itself, about two and a half minutes.
    python tools/studio_lock.py <name> -- python tools/first_minutes_test.py [pc_16x9 | phone_20x9 | phone_16x9 | ipad_4x3] [out=<folder>] [wait | signs]
signs = only the signs and the launch pad, on a grown save; wait = nobody presses PUT IN PEN: how long it stands, and that he comes home all the same. Pictures: <out>/<device>_<n>_<what>.png (default qa/first_minutes)."""
import os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
WHERE = next((a for a in sys.argv[1:] if a[:2] in ("pc", "ph", "ip")), "pc_16x9")
OUT = pathlib.Path(next((a[4:] for a in sys.argv[1:] if a.startswith("out=")), ROOT / "qa" / "first_minutes"))
STAY, SIGNS = "wait" in sys.argv, "signs" in sys.argv
sys.argv = [sys.argv[0], str(OUT)]  # egg_test, cine_clip and pick_probe read theirs from it
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402
from egg_test import client, server  # noqa: E402
from pick_probe import WAIT  # noqa: E402

bad, shots, small = 0, 0, set()
TRAIN = "Train at your pen!"
FLY = "Step on the Launch Pad!"
PEN = "Put your pet in the pen!"
WINGS = "New wings at the Wing Shop!"
SEEN = """local function seen(o) while o and not o:IsA('ScreenGui') do if o:IsA('GuiObject') and not o.Visible then return false end o = o.Parent end return o ~= nil and o.Enabled end """
# every change of what he is told: seconds | the line | the big button's word | the card | training | near a window or a film
LOG = SEEN + """local t0, was, rows = os.clock(), '', {}
task.spawn(function() while task.wait(0.05) do
  local g = p.PlayerGui local h = g:FindFirstChild('HUD')
  local line, b, c = h and h:FindFirstChild('Coach'), h and h:FindFirstChild('PlaceButton'), h and h:FindFirstChild('OfferCard')
  local function word(o, l) return o and l and seen(o) and o.AbsoluteSize.X > 4 and l.Text or '-' end
  local s = word(line, line and line:FindFirstChild('Text', true)) .. '|' .. word(b, b and b:FindFirstChild('Label', true)) .. '|' .. word(c, c and c:FindFirstChild('Title', true)) .. '|' .. tostring(p:GetAttribute('Training') == true)
  if s ~= was then was = s table.insert(rows, string.format('%.1f|%s', os.clock() - t0, s)) p:SetAttribute('QAFirst', table.concat(rows, '~')) end
end end) return 1"""


def say(what, ok, more=""):
    global bad
    bad += not ok
    print("PASS" if ok else "FAIL", what, "|", more, flush=True)


def shot(name):
    global shots
    shots += 1
    os.environ["STUDIO_SHOT"] = str(OUT / f"{WHERE}_{shots:02d}_{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})
    if not WHERE.startswith("pc") and name != "train":
        small.update(re.findall(r'"Players\.\w+\.PlayerGui\.([^"]+ \d+x\d+)"', (studio.run(ui_sweep.PROBE, "Client").split('"smallTargets":[', 1) + [""])[1].split("]", 1)[0]))


def until(fn, seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        got = fn()
        if got:
            return got
        time.sleep(0.15)
    return None


def at(path):
    """the middle of a button a player can see, its height in px and its word"""
    m = re.search(r"AT (-?\d+) (-?\d+) (\d+) (.*)", client(SEEN + f"local b = p.PlayerGui for n in string.gmatch('{path}', '[^/]+') do b = b and b:FindFirstChild(n, true) end if not b or b.AbsoluteSize.X < 4 or not seen(b) then return 'gone' end "
                                                          "local m, l = b.AbsolutePosition + b.AbsoluteSize / 2, b:FindFirstChild('Label') return string.format('AT %d %d %d %s', m.X, m.Y, b.AbsoluteSize.Y, l and l.Text or '')"))
    return m and (int(m[1]), int(m[2]), int(m[3]), m[4].strip())


def press(path, what):
    b = until(lambda: at(path), 12)
    say(f"{what} is there", b is not None, b)
    if b:
        C.tap(b[0], b[1])
    return b


def told():
    rows = client("return '<' .. tostring(p:GetAttribute('QAFirst')) .. '>'").split("<", 1)[1].rsplit(">", 1)[0]
    return [(float(r[0]), *r[1:]) for r in (x.split("|") for x in rows.split("~")) if len(r) == 5]


def line(text, seconds=12):
    got = until(lambda: told()[-1][1].lower() == text.lower(), seconds)
    say(f"the line says: {text}", got is not None, told()[-1])
    return got


def stand(x, z, y=6):
    server(f"game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new({x}, {y}, {z})) return 1")


def attr(name):
    return client(f"return '<' .. tostring(p:GetAttribute('{name}')) .. '>'").split("<")[-1].split(">")[0]


def first_pet():
    pos = until(lambda: (lambda q: q if "none" not in q else None)(client(WAIT)), 120)
    bar = int(re.search(r"bar (\d+)", pos)[1])
    hit = {int(a): (int(x), int(y) - bar) for a, x, y in re.findall(r"(\d):(-?\d+):(-?\d+)", pos)}
    C.aim()
    C.tap(*hit[2])
    time.sleep(0.8)
    press("RescueUI/SavePet", "SAVE THIS PET")
    b = until(lambda: at("PenOffer/PutInPen"), 60)
    began = time.time()
    arrow = client("local g = p.PlayerGui:FindFirstChild('FilmSpeed') return 'ARROW ' .. tostring(g ~= nil and g.Enabled)")
    say("PUT IN PEN stands alone", b is not None and at("PenOffer/Continue") is None, b)
    say("no arrow under it", arrow.endswith("false"), arrow)
    time.sleep(0.6)
    shot("first_pet")
    if STAY:
        gone = until(lambda: at("PenOffer/PutInPen") is None, 90)
        say("he comes home though he never pressed it", gone is not None and until(lambda: attr("ActiveState") == "Hub", 20), f"it stood {time.time() - began:.0f} s")
        return
    time.sleep(11)
    say("it waits for him", at("PenOffer/PutInPen") is not None, f"{time.time() - began:.0f} s")
    b = at("PenOffer/PutInPen")
    C.tap(b[0], b[1])
    say("the pen earns", until(lambda: float(attr("PenPerSec")) > 0, 5) is not None, attr("PenPerSec"))


def hub():
    until(lambda: attr("ActiveState") == "Hub" and attr("FilmName") == "nil" and attr("FilmShot") == "nil", 40)
    time.sleep(1)
    home = told()[-1]
    print("home:", home, client("return tostring(p.Character:GetPivot().Position)")[-60:], flush=True)
    if STAY:
        line(PEN, 20)
        return shot("pen_line")
    line(TRAIN, 20)
    shot("train_line")
    server("local plr = game:GetService('Players'):GetPlayers()[1] local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig) plr.Character:PivotTo(W.TrainSpot(plr:GetAttribute('AssignedPlotIndex')) + Vector3.new(0, 3.2, 0)) return 1")
    say("he trains", until(lambda: attr("Training") == "true", 8) is not None)
    time.sleep(7)
    for _ in range(6):
        shot("train")
    press("TunnelUI/LeaveButton", "the X of the training")
    until(lambda: attr("Training") != "true", 8)
    time.sleep(1.5)
    left = told()[-1][0]
    server("game:GetService('ServerStorage'):SetAttribute('TestWing', '1:40:0') return 1")  # (his first flights may have paid for the next wings already)
    stand(0, -32)
    line(FLY)
    shot("fly_line")
    stand(0, -50)
    say("beside the big button it is silent", until(lambda: told()[-1][1] == "-" and told()[-1][2].lower() == "fly!", 6) is not None, told()[-1])
    time.sleep(5)
    shot("fly_button")
    client("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetPedestals', { Slot = 1, Uid = '' }) return 1")
    line(PEN)
    time.sleep(1.2)
    shot("pen_line")
    press("Sidebar/Pets", "the Pets button")
    time.sleep(2.5)
    shot("pets_window")
    press("Screens/Pen", "PLACE IN PEN")
    until(lambda: float(attr("PenPerSec")) > 0, 5)
    press("Screens/CloseHolder/Close", "the X of the window")
    say("it is in, the line is gone", until(lambda: told()[-1][1].lower() != PEN.lower(), 6) is not None and float(attr("PenPerSec")) > 0, told()[-1])
    stand(0, -32)
    server("game:GetService('ServerStorage'):SetAttribute('TestWing', '1:0:900000') return 1")
    line(WINGS, 30)
    shot("wings_line")
    wait = left + 62 - float(client("return 'T ' .. tostring(p:GetAttribute('QANow'))").split()[-1])
    if wait > 0:
        time.sleep(wait)
    rows = told()
    early = [r for r in rows if left <= r[0] < left + 60 and "farther" in r[3].lower()]
    say("no Train card in the minute after the training", not early, early)
    both = [r for r in rows if r[1] not in ("-", "") and r[1].lower() != PEN.lower() and r[2] != "-"]
    worst = [r for i, r in enumerate(rows) if r in both and (rows[i + 1][0] if i + 1 < len(rows) else r[0]) - r[0] > 0.6]
    say("the line never stands beside the big button (longer than the change takes)", not worst, worst)
    server("game:GetService('ServerStorage'):SetAttribute('TestWing', '2:0:0') return 1")
    say("trained and bought wings: the line is over", until(lambda: told()[-1][1] == "-", 5) is not None and not time.sleep(7) and told()[-1][1] == "-", told()[-1])


# holds the camera where the launch pad's sign stands behind the numbers of the HUD (or in the open, right of the middle)
TURN = """local sign for _, d in workspace.HubIsland:GetDescendants() do if d.Name == 'Sign' and d:IsA('BillboardGui') and d:FindFirstChild('Title') and string.upper(d.Title.Text) == 'LAUNCH PAD' then sign = d end end
local part, cam, box, RS = sign.Adornee or sign.Parent, workspace.CurrentCamera, p.PlayerGui.HUD.Currency, game:GetService('RunService')
if part:IsA('Model') then part = part.PrimaryPart or part:FindFirstChildWhichIsA('BasePart', true) end
local to = if %s then box.AbsolutePosition + box.AbsoluteSize / 2 else cam.ViewportSize * Vector2.new(0.62, 0.42)
local eye, best, far = Vector3.new(0, 9, -22), nil, math.huge
for yaw = -60, 60, 1 do for pitch = -24, 24, 2 do
  cam.CFrame = CFrame.new(eye) * CFrame.Angles(0, math.rad(yaw), 0) * CFrame.Angles(math.rad(pitch), 0, 0)
  local q = cam:WorldToScreenPoint(part.Position + sign.StudsOffsetWorldSpace + cam.CFrame:VectorToWorldSpace(sign.StudsOffset))
  local off = (Vector2.new(q.X, q.Y) - to).Magnitude
  if q.Z > 0 and off < far then best, far = cam.CFrame, off end
end end
RS:BindToRenderStep('QASign', 3000, function() cam.CameraType = Enum.CameraType.Scriptable cam.CFrame = best end)
task.wait(1)
return string.format('SIGN %%.2f, %%d px beside it', sign.Title.TextTransparency, far)"""


def signs():
    stand(0, -20)
    until(lambda: told()[-1][3] != "-", 4)
    until(lambda: told()[-1][3] == "-", 12)  # no card before the signs
    if WHERE.startswith("pc"):  # its numbers stand low at the left
        return
    got = client(TURN % "true")
    shot("sign_behind")
    say("the sign behind the numbers is gone", "SIGN 1.00" in got, got)
    got = client(TURN % "false")
    shot("sign_open")
    say("and back beside them", "SIGN 0.00" in got, got)
    client("game:GetService('RunService'):UnbindFromRenderStep('QASign') workspace.CurrentCamera.CameraType = Enum.CameraType.Custom return 1")


def pad():
    stand(0, -62)
    b = until(lambda: at("LaunchUI/StepOff"), 10)
    time.sleep(1.2)
    shot("launch")
    say("one way off the pad", b is not None and at("LaunchUI/CloseHolder") is None, b)
    press("LaunchUI/StepOff", "STEP OFF")
    say("he is off it", until(lambda: at("LaunchUI/StepOff") is None, 5) is not None)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    dev = {d[0]: d for d in ui_sweep.DEVICES}[WHERE]
    try:
        C.seed(SIGNS)
        ui_sweep.set_device(dev[1], dev[2], dev[3], "Edit")
        studio.call("start_stop_play", {"is_start": True})
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        until(lambda: "|true|" in client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|'"), 40)
        client(LOG)
        client("task.spawn(function() local t0 = os.clock() while task.wait(0.2) do p:SetAttribute('QANow', os.clock() - t0) end end) return 1")
        if SIGNS:
            until(lambda: "|Hub|nil|" in client("return '|' .. tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p.PlayerGui:FindFirstChild('LoadingScreen')) .. '|'"), 40)
            time.sleep(3)
            C.aim()
        else:
            first_pet()
            hub()
        if not STAY:
            signs()
            pad()
        for r in told():
            print("    ", *r, flush=True)
        say("no button under 44 px", not small, sorted(small))
        errors = client("local n = {} for _, m in game:GetService('LogService'):GetLogHistory() do if m.messageType == Enum.MessageType.MessageError or m.messageType == Enum.MessageType.MessageWarning and string.find(m.message, '^%[%a+%] ') then "
                        "table.insert(n, string.sub(m.message, 1, 200)) end end return 'ERRORS ' .. #n .. ' ' .. table.concat(n, ' | ')")
        say("no errors", "ERRORS 0" in errors, errors.strip()[-600:])
    finally:
        studio.call("start_stop_play", {"is_start": False})
        C.seed(False)
        ui_sweep.set_device(*ui_sweep.DEVICES[0][1:], "Edit")
    print("FIRST MINUTES", WHERE, "PASS" if not bad else f"FAIL {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
