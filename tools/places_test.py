"""The big button of the places in the world and the running money, in the running game (owner, 2027-01-01: "tap to claim physical button is hard to see
and register for mobile", "our money is to be incremented per second but it currently isnt"). He is put beside every place; there the button has to
stand, big enough, clear of the thumbstick, the jump button and the rest of the HUD; one real click on it has to do what the place does. Then a click on
the place's own sign, and the middle between two places, where the button may not flicker. Starts and stops Play itself, about two minutes.
    python tools/studio_lock.py <name> -- python tools/places_test.py [phone_20x9 | phone_16x9 | pc_16x9 ...]      pictures: qa/places/"""
import os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
WHERE = next((a for a in sys.argv[1:] if "_" in a), "phone_20x9")
ONLY = [a for a in sys.argv[1:] if "_" not in a]
sys.argv = [sys.argv[0], "qa/places"]  # egg_test and cine_clip read their folder from it
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402
from egg_test import client  # noqa: E402
import save3_test as S  # noqa: E402
from save3_test import attr, quiet, say, shot  # noqa: E402

S.OUT, S.WHERE = ROOT / "qa" / "places", WHERE
PLACES = ["DailyChest", "WingShop", "FrostStall", "PenIncome", "PenSlot", "Airship", "Train", "LaunchPad", "SkyTree"]  # (its first visit is a film, so it is last)
SIGNS = ["DailyChest", "WingShop", "FrostStall", "LaunchPad"]
FIND = """local plot = tonumber(p:GetAttribute('AssignedPlotIndex'))
local function at(station)
  for _, d in workspace:GetDescendants() do if d:IsA('ProximityPrompt') and d:GetAttribute('Station') == station then
    local i = d:GetAttribute('PlotIndex') or d.Parent:GetAttribute('PlotIndex')
    if (i == nil or i == plot) and (station ~= 'PenSlot' or d.Parent:GetAttribute('PetSpecies') == '') then return d, d.Parent:IsA('Attachment') and d.Parent.WorldPosition or d.Parent:GetPivot().Position end
  end end
end
local function stand(x, z, tx, tz) local r = p.Character.HumanoidRootPart r.AssemblyLinearVelocity = Vector3.zero
  p.Character:PivotTo(CFrame.lookAt(Vector3.new(x, 7, z), Vector3.new(tx, 7, tz))) workspace.CurrentCamera.CFrame = CFrame.lookAt(Vector3.new(x, 16, z) - (Vector3.new(tx - x, 0, tz - z)).Unit * 18, Vector3.new(tx, 6, tz)) end
"""
GO = FIND + """local d, pos = at('%s') if not pos then return 'no such place' end
local far = %s local way = (Vector3.new(0, pos.Y, -20) - pos) * Vector3.new(1, 0, 1)
if way.Magnitude < 1 then way = Vector3.zAxis end
local to = pos + way.Unit * far stand(to.X, to.Z, pos.X, pos.Z) return 'there ' .. math.floor(d.MaxActivationDistance)"""
BUTTON = """local b = p.PlayerGui.HUD:FindFirstChild('PlaceButton') if not (b and b.Visible and p.PlayerGui.HUD.Enabled) then return 'NO BUTTON' end
local a, s = b.AbsolutePosition, b.AbsoluteSize local hits = {}
local function over(n, g) local q, z = g.AbsolutePosition, g.AbsoluteSize if z.X > 2 and z.Y > 2 and a.X < q.X + z.X and q.X < a.X + s.X and a.Y < q.Y + z.Y and q.Y < a.Y + s.Y then table.insert(hits, n) end end
local t = p.PlayerGui:FindFirstChild('TouchGui') local j = t and t:FindFirstChild('JumpButton', true) if j and j.Visible then over('jump button', j) end
for _, g in p.PlayerGui.HUD:GetChildren() do if g:IsA('GuiObject') and g.Visible and g ~= b and g.Name ~= 'EventTip' then
  if g.Name == 'Currency' or g.Name == 'Sidebar' then for _, k in g:GetChildren() do if k:IsA('GuiObject') and k.Visible then over(g.Name .. '.' .. k.Name, k) end end else over(g.Name, g) end end end
local v = p.PlayerGui.HUD.AbsoluteSize
if t and a.X < 0.4 * v.X then table.insert(hits, 'thumbstick') end
return string.format('BUTTON %%d %%d %%d %%d | %%s | %%s | over: %%s', a.X + s.X / 2, a.Y + s.Y / 2, s.X, s.Y, b.Face.Label.Text, b.Face.Price.Visible and b.Face.Price.Text or '-', table.concat(hits, ', '))""".replace("%%", "%")
DONE = """local names, scr = {}, p.PlayerGui:FindFirstChild('Screens')
if p:GetAttribute('UIModalOpen') == true then for _, d in scr:GetDescendants() do if d:IsA('TextLabel') and d.Name == 'Title' and d.Text ~= '' then table.insert(names, d.Text) break end end table.insert(names, 'WINDOW') end
if p:GetAttribute('Training') == true then table.insert(names, 'TRAINS') end
if p:GetAttribute('FilmName') or p:GetAttribute('FilmShot') then table.insert(names, 'FILM') end
local l = p.PlayerGui:FindFirstChild('LaunchUI') local pad = (p.Character.HumanoidRootPart.Position - Vector3.new(0, 2, -75)) * Vector3.new(1, 0, 1)
if pad.Magnitude < 3 then table.insert(names, 'ON THE PAD') end
local plot = workspace.Plots['Plot_' .. p:GetAttribute('AssignedPlotIndex')]
table.insert(names, 'pen ' .. tostring(plot:GetAttribute('PenLevel')))
return 'NOW ' .. table.concat(names, ', ')"""
WANT = {"WingShop": "WINDOW", "DailyChest": "WINDOW", "SkyTree": "WINDOW|FILM", "FrostStall": "WINDOW", "PenIncome": "pen 1", "PenSlot": "WINDOW", "Airship": "WINDOW", "Train": "TRAINS", "LaunchPad": "ON THE PAD"}
# the money, every frame for a while: does it grow every second, never back, never more than a second ahead of the server
MONEY = """local l, t0 = p.PlayerGui.HUD.Currency.Stardust:FindFirstChildWhichIsA('TextLabel', true), os.clock()
local UNIT = { K = 1e3, M = 1e6, B = 1e9, T = 1e12 }
local function read() local s = string.gsub(l.Text, '[$,]', '') local n, u = string.match(s, '^([%d%.]+)(%a*)$') return (tonumber(n) or 0) * (UNIT[u] or 1) end
local last, back, ahead, secs, grew, from = read(), 0, 0, {}, 0, read()
while os.clock() - t0 < 8 do
  local v, has, pen = read(), p:GetAttribute('Stardust'), p:GetAttribute('PenPerSec') or 0
  if v < last then back += 1 end ahead = math.max(ahead, (v - has) / math.max(pen, 0.01))
  secs[math.floor(os.clock() - t0)] = v last = v task.wait()
end
for i = 1, 7 do if secs[i] > secs[i - 1] then grew += 1 end end
return string.format('MONEY %s, %.1f a second, grew in %d of 7 seconds, back %d times, ahead %.2f s at most, %g -> %g', l.Text, p:GetAttribute('PenPerSec'), grew, back, ahead, from, last)"""
FLICKER = FIND + """local a, pa = at('%s') local b, pb = at('%s') local m = (pa + pb) / 2 stand(m.X + 0.01, m.Z + 3, m.X, m.Z) task.wait(1)
local w, seen, last, t0 = p.PlayerGui.HUD.PlaceButton, 0, nil, os.clock()
while os.clock() - t0 < 3 do local n = w.Visible and w.Face.Label.Text or 'none' if last and n ~= last then seen += 1 end last = n task.wait() end
return string.format('FLICKER %%d changes, %%s, %%.0f studs apart', seen, last, (pa - pb).Magnitude)"""
SIGN = """for _, root in { workspace.HubIsland, workspace.Plots } do for _, s in root:GetDescendants() do if s:IsA('BillboardGui') and s.Name == 'Sign' and s.Enabled then
  local n, hit = s.Parent while n and n ~= workspace do local q = n:FindFirstChild('Prompt') if n.Name == '%s' or q and q:IsA('ProximityPrompt') and q:GetAttribute('Station') == '%s' then hit = true break end n = n.Parent end
  if hit then local a = s.Adornee or s.Parent if a:IsA('Model') then a = a.PrimaryPart elseif a:IsA('Attachment') then a = a.Parent end
    local cam = workspace.CurrentCamera local v, on = cam:WorldToScreenPoint(a.Position + s.StudsOffsetWorldSpace + cam.CFrame:VectorToWorldSpace(s.StudsOffset))
    return string.format('SIGN %%d %%d %%s, %%d x %%d', v.X, v.Y, tostring(on), s.AbsoluteSize.X, s.AbsoluteSize.Y) end
end end end return 'no sign'"""


def home():
    client("local S = p.PlayerGui p:SetAttribute('QAOpenScreen', nil) p:SetAttribute('QAOpenScreen', '') if p:GetAttribute('Training') then game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('Train', { On = false }) end return 1")
    client(FIND + "stand(0, 20, 0, 0) return 1")
    time.sleep(0.8)
    quiet(20)
    t0 = time.time()  # (the Sky Tree's first film hides the signs: the next place waits for its end)
    while "FILM" in client(DONE) and time.time() - t0 < 40:
        time.sleep(1)


def main():
    S.OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    now = int(time.time())
    C.SAVE.update(BestZone=10, WingTier=4, EquippedWingTier=4, Stardust=60000, DailyStreak=5, LastDailyClaimUnix=now - 3600, IslandChestClaims={"1h": now, "6h": now, "24h": now},
                  PlotSlots=[{"PetUid": "p1", "PendingStardust": 0, "LastTickUnix": now}] + [{"PetUid": "", "PendingStardust": 0, "LastTickUnix": now}] * 9)
    try:
        C.seed(True)
        studio.call("start_stop_play", {"is_start": True})
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(60):
            if "|true|Hub|nil|" in client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p.PlayerGui:FindFirstChild('LoadingScreen')) .. '|'"):
                break
            time.sleep(1)
        dev = {d[0]: d for d in ui_sweep.DEVICES}[WHERE]
        ui_sweep.set_device(dev[1], dev[2], dev[3], "Client")
        quiet()
        C.aim()
        m = client(MONEY).strip()
        r = re.search(r"grew in (\d) of 7 seconds, back (\d+) times, ahead (-?[\d.]+)", m)
        say("the money grows every second, never back, never over a second ahead", bool(r) and int(r[1]) >= 6 and r[2] == "0" and float(r[3]) <= 1.1, m)
        for name in ONLY or PLACES:
            home()
            there = client(GO % (name, 20 if name == "LaunchPad" else 5)).strip()
            time.sleep(1)
            b = client(BUTTON).strip()
            at = re.search(r"BUTTON (-?\d+) (-?\d+) (\d+) (\d+) \| (.*?) \| (.*?) \| over:\s?(.*)", b)
            shot(name)
            if not at:
                say(f"{name}: a button", False, there + " " + b)
                continue
            say(f"{name}: a button, clear of the rest", at[7] == "" and (int(at[4]) >= 64 or "phone" not in WHERE), b)
            hit = C.tap(int(at[1]), int(at[2]))
            told, t0 = "", time.time()
            while time.time() - t0 < 3 and not re.search(WANT[name], told):
                told = client(DONE).strip()
            say(f"{name}: the first tap does it", bool(re.search(WANT[name], told)), f"{told} after {time.time() - t0:.1f} s, landed {hit}")
            shot(name + "_done")
        for name in SIGNS if not ONLY and "phone" in WHERE else []:
            home()
            client(GO % (name, 20 if name == "LaunchPad" else 24))
            time.sleep(1.2)
            s = client(SIGN % (name, name)).strip()
            at = re.search(r"SIGN (-?\d+) (-?\d+) true", s)
            if at:
                C.tap(int(at[1]), int(at[2]))
            time.sleep(0.8)
            told = client(DONE).strip()
            say(f"{name}: a tap on its sign does the same", bool(at) and bool(re.search(WANT[name], told)), s + " " + told)
        if not ONLY:
            home()
            f = client(FLICKER % ("WingShop", "SkyTree")).strip()
            say("between two places the button stands still", "FLICKER 0 " in f or "FLICKER 1 " in f, f)
            shot("between")
        errors = client("local n = {} for _, m in game:GetService('LogService'):GetLogHistory() do if m.messageType == Enum.MessageType.MessageError or string.find(m.message, 'PromptUI') then table.insert(n, string.sub(m.message, 1, 160)) end end return 'ERRORS ' .. #n .. ' ' .. table.concat(n, ' | ')")
        say("no errors", "ERRORS 0" in errors, errors.strip()[-500:])
    finally:
        studio.call("start_stop_play", {"is_start": False})
        C.seed(False)
    print("PLACES", "PASS" if not S.bad else f"FAIL {S.bad}")
    return 1 if S.bad else 0


if __name__ == "__main__":
    sys.exit(main())
