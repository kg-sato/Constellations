"""One Play run of the two reward windows (qa/canvas/11-rewards v5, owner 2026-12-21): Daily and the playtime Gifts on
PC 16:9 and a 20:9 phone, claimed with real clicks and real taps, with what the server saved after each.
Checks per window: ui_probe + UIValidate, OUTSIDE (every visible piece whose turned box leaves the window and no group cuts),
LEAK (the world behind painted flat magenta: pixels the lights change outside the window, also during a claim burst),
STILL (what still moves under Reduced Motion), the console's errors. All in <out folder>/report.json; films as .mp4.
The part "shapes" (only when named) repeats the still checks on a 4:3 tablet, a 16:9 phone and a 21:9 monitor, takes the
phone's quiet states (no gift ready, every chest cooling) and compares what the windows cost to draw with the shop.
The part "gate" (only when named): a gift after the free first one, tapped by a player who has not liked the game nor joined the group yet.
The part "cost" (only when named) hides one kind of piece at a time and reads what each kind costs to draw.
Holds qa/.play_lock (daily_shots.py's helpers, same folder); refuses while Studio is in Play.
    python tools/studio_lock.py <name> -- python tools/rewards_shots.py <out folder> [--ship] [daily|gifts|shapes|cost|gate ...]
                                                              (--ship syncs the reward scripts first)
    python tools/rewards_shots.py <out folder> canvas         (the review cards from its captures; no Studio)"""
import json, os, re, shutil, subprocess, sys, tempfile, time

import daily_shots as D  # reads the same <out folder> from argv
from daily_shots import LP, ROOT, studio


def live(argv, timeout):
    """One studio_live call with a time limit: with several workers polling Studio, a call has gone unanswered for
    minutes (sky_tree_shots.py saw it too). One that runs out is asked again, three times in all."""
    out = "timeout"
    for _ in range(3):
        try:
            r = subprocess.run([sys.executable, str(studio.LIVE), *argv], capture_output=True, text=True, encoding="utf-8", timeout=timeout)
            out = ((r.stdout or "") + (r.stderr or "")).strip()
            if "StudioMCP closed" not in out:
                return out
        except subprocess.TimeoutExpired:
            print("  Studio gave no answer in", timeout, "s, asking again:", argv[0], flush=True)
        time.sleep(3)
    return out


def run(code, dm="Edit"):
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as t:
        t.write(code)
    try:
        return live(["execute_luau", "--file", t.name, "code", json.dumps({"datamodel_type": dm})], 60)
    finally:
        os.unlink(t.name)


def shot(name):
    os.environ["STUDIO_SHOT"] = str(D.OUT / f"{name}.png")
    live(["screen_capture", json.dumps({"capture_id": name, "datamodel_type": "Client"})], 45)


studio.run, D.shot = run, shot  # daily_shots' probe, attr and device, and ui_sweep, go through these

SHIP = ["DailyScreen", "GiftGate", "PlaytimeScreen", "RewardFx", "UIAssetIds"]  # --ship syncs these first
NEEDS = ["TierArt", "TierScene"]  # another worker's: synced only when the place does not have them
FFMPEG = shutil.which("ffmpeg") or r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
# a seasoned save, so Play starts in the hub and not in the first flight; no gift or chest taken yet
SAVE = {"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6, "LikedGame": True}
FIRE = "local R = require(game:GetService('ReplicatedStorage').Shared.Remotes) R.Get('HubAction'):FireServer(%s) return 1"
# the server's own record: PetCount and the profile's OwnedPets (uid=species)
PETS = """local pm = require(game:GetService('ServerScriptService').Core.ProfileManager)
local p = game:GetService('Players'):GetPlayers()[1]
local d = p and pm.GetData(p)
local list = {}
if d and type(d.OwnedPets) == 'table' then
  for uid, pet in d.OwnedPets do table.insert(list, tostring(uid) .. '=' .. tostring(pet.SpeciesId)) end
end
table.sort(list)
return 'PETS count=' .. tostring(p and p:GetAttribute('PetCount')) .. ' data=' .. tostring(d ~= nil) .. ' owned=' .. #list .. ' ' .. table.concat(list, ',')"""
# the claim's answer, kept on an attribute by a listener set up before the claim
HOOK = LP + """local H = game:GetService('HttpService')
local R = require(game:GetService('ReplicatedStorage').Shared.Remotes)
p:SetAttribute('QAGiftResult', '')
local c c = R.Get('HubActionResult').OnClientEvent:Connect(function(a, ok, info)
  if a == 'ClaimPlaytime' then
    c:Disconnect()
    p:SetAttribute('QAGiftResult', H:JSONEncode({ ok = ok, info = info }))
  end
end)
p:SetAttribute('QAOwnedPets', '')
local s s = R.Get('ProfileSnapshot').OnClientEvent:Connect(function(snap)
  if type(snap) == 'table' and type(snap.OwnedPets) == 'table' then
    s:Disconnect()
    local list = {}
    for uid, pet in snap.OwnedPets do table.insert(list, tostring(uid) .. '=' .. tostring(type(pet) == 'table' and pet.SpeciesId)) end
    table.sort(list)
    p:SetAttribute('QAOwnedPets', table.concat(list, ','))
  end
end)
return 1"""
# where the day stops sit (centre x,y and size in px): the climb
DAYS = LP + """local sky = p.PlayerGui.Screens:FindFirstChild('Sky', true)
local out = {}
for i = 1, 7 do
  local c = sky and sky:FindFirstChild('Day' .. i)
  if c then table.insert(out, i .. '@' .. math.floor(c.AbsolutePosition.X + c.AbsoluteSize.X / 2) .. ',' .. math.floor(c.AbsolutePosition.Y + c.AbsoluteSize.Y / 2) .. ' ' .. math.floor(c.AbsoluteSize.X) .. 'x' .. math.floor(c.AbsoluteSize.Y)) end
end
return 'DAYS ' .. table.concat(out, ' | ')"""
# the gift cards: size, how far each pet rises over its card, whether it reaches another card or the bar, text heights
GIFTS = LP + """local scr = p.PlayerGui.Screens
local g1 = scr:FindFirstChild('Gift1', true)
local out = {}
if g1 then
  local body = g1.Parent
  local cards = {}
  for i = 1, 12 do cards[i] = body:FindFirstChild('Gift' .. i) end
  local bar = body:FindFirstChild('Bar')
  local function hits(a, b)
    return a.AbsolutePosition.X < b.AbsolutePosition.X + b.AbsoluteSize.X and b.AbsolutePosition.X < a.AbsolutePosition.X + a.AbsoluteSize.X
      and a.AbsolutePosition.Y < b.AbsolutePosition.Y + b.AbsoluteSize.Y and b.AbsolutePosition.Y < a.AbsolutePosition.Y + a.AbsoluteSize.Y
  end
  table.insert(out, 'card ' .. tostring(g1.AbsoluteSize))
  for i, c in cards do
    local pet = c:FindFirstChild('Pet')
    local view = pet and pet:FindFirstChild('View')
    if view then
      local over = {}
      for j, o in cards do if j ~= i and hits(view, o) then table.insert(over, 'Gift' .. j) end end
      if bar and hits(view, bar) then table.insert(over, 'Bar') end
      table.insert(out, 'Gift' .. i .. '.pet ' .. math.floor(view.AbsoluteSize.X) .. 'x' .. math.floor(view.AbsoluteSize.Y) .. ' rises=' .. math.floor(c.AbsolutePosition.Y - view.AbsolutePosition.Y)
        .. ' picture=' .. tostring(pet:FindFirstChild('Picture') ~= nil) .. ' model=' .. tostring(view:FindFirstChildOfClass('Model') ~= nil) .. ' over=' .. (if #over > 0 then table.concat(over, ',') else 'none'))
    end
  end
  for _, i in { 1, 3, 7, 12 } do
    for _, l in cards[i]:GetDescendants() do
      if l:IsA('TextLabel') and l.Text ~= '' and l.Name ~= 'Fill' and l.Visible then
        local v, a = true, l.Parent
        while a and a ~= cards[i] do if a:IsA('GuiObject') and not a.Visible then v = false end a = a.Parent end
        if v then table.insert(out, 'Gift' .. i .. '.' .. l.Name .. ' ' .. l.Text .. ' h=' .. math.floor(l.AbsoluteSize.Y) .. ' tb=' .. math.floor(l.TextBounds.Y)) end
      end
    end
  end
end
return 'GIFTS ' .. table.concat(out, ' | ')"""


# what the server holds after a claim (the attributes it sets; its profile module cannot be reached from a command), and
# every answer it gave to a claim since LISTEN
STATE = """local p = game:GetService('Players'):GetPlayers()[1]
return 'STATE cash=' .. tostring(p:GetAttribute('Stardust')) .. ' pets=' .. tostring(p:GetAttribute('PetCount')) .. ' gifts=' .. tostring(p:GetAttribute('GiftsClaimed'))"""
ANSWERS = LP + "return 'ANSWERS ' .. tostring(p:GetAttribute('QAAnswers'))"
# WIN = the open window's parts: panel (its dark frame), body; both windows draw their light in the groups named here
WIN = LP + """local scr = p.PlayerGui.Screens
local gift, day = scr:FindFirstChild('Gift1', true), scr:FindFirstChild('Day1', true) -- a tier's scene has a piece named Sky too
local body = if gift then gift.Parent elseif day then day.Parent.Parent else nil
if not body then return 'NONE no reward window is open' end
local panel = body.Parent
"""
OUTSIDE = WIN + """local out = {}
local P0, P1 = panel.AbsolutePosition, panel.AbsolutePosition + panel.AbsoluteSize
local function shown(g)
  local a = g
  while a and a:IsA('GuiObject') do if not a.Visible then return false end a = a.Parent end
  return true
end
local function drawn(g)
  if (g:IsA('ImageLabel') or g:IsA('ImageButton')) and g.Image ~= '' and g.ImageTransparency < 0.98 then return true end
  if g:IsA('ViewportFrame') then return false end -- a pet's view is mostly empty room to hop in: LEAK looks at its pixels
  return g.BackgroundTransparency < 0.98
end
local n, worst = 0, 0
for _, g in panel:GetDescendants() do
  if g:IsA('GuiObject') and drawn(g) and shown(g) then
    n += 1
    local r = math.rad(g.AbsoluteRotation)
    local c, s = math.abs(math.cos(r)), math.abs(math.sin(r))
    local half = Vector2.new(g.AbsoluteSize.X * c + g.AbsoluteSize.Y * s, g.AbsoluteSize.X * s + g.AbsoluteSize.Y * c) / 2
    local mid = g.AbsolutePosition + g.AbsoluteSize / 2
    local a, b = mid - half, mid + half
    local q, flat = g.Parent, math.abs(g.AbsoluteRotation % 90) < 0.01
    while q and q ~= panel.Parent do -- a group cuts everything in it, a clipping frame only what is not turned
      if q:IsA('CanvasGroup') or (q:IsA('GuiObject') and q.ClipsDescendants and flat and math.abs(q.AbsoluteRotation) < 0.01) then
        local q0, q1 = q.AbsolutePosition, q.AbsolutePosition + q.AbsoluteSize
        a, b = Vector2.new(math.max(a.X, q0.X), math.max(a.Y, q0.Y)), Vector2.new(math.min(b.X, q1.X), math.min(b.Y, q1.Y))
      end
      q = q.Parent
    end
    local over = math.max(P0.X - a.X, P0.Y - a.Y, b.X - P1.X, b.Y - P1.Y)
    if b.X > a.X and b.Y > a.Y and over > 2 and not (body:FindFirstChild('Streak') and (g:IsDescendantOf(body.Streak) or g:IsDescendantOf(body.Clock) or g == body.Streak or g == body.Clock)) then
      worst = math.max(worst, over)
      if #out < 12 then table.insert(out, string.sub(g:GetFullName(), #panel:GetFullName() + 2) .. string.format(' %.0f px', over)) end
    end
  end
end
return string.format('OUTSIDE %d of %d drawn pieces leave the window (worst %.0f px) ', #out, n, worst) .. table.concat(out, ' | ')"""
# everything that shines or is scenery, on or off, and the screen's dim turned into a flat magenta wall
LIGHTS = WIN + """local wall = scr:FindFirstChild('QAWall')
if %s then
  if not wall then
    wall = Instance.new('Frame')
    wall.Name, wall.Size, wall.Position, wall.ZIndex, wall.BorderSizePixel = 'QAWall', UDim2.fromScale(1.4, 1.4), UDim2.fromScale(-0.2, -0.2), -50, 0
    wall.BackgroundColor3 = Color3.fromRGB(255, 0, 255)
    wall.Parent = scr
  end
elseif wall then
  wall:Destroy()
end
for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') and g ~= scr and g:GetAttribute('QAWas') == nil and %s then g:SetAttribute('QAWas', g.Enabled) g.Enabled = false
  elseif g:IsA('ScreenGui') and g:GetAttribute('QAWas') ~= nil and not %s then g.Enabled = g:GetAttribute('QAWas') g:SetAttribute('QAWas', nil) end end
local SHOWN = { Art = true, Backdrop = true, Burst = true, TierScene = true, TierFront = true, Swirl = true, Shine = true, Glow = true, Rays = true, Trail = true }
local n = 0
for _, g in panel:GetDescendants() do if g:IsA('GuiObject') and SHOWN[g.Name] and (g.Name ~= 'Shine' or g:IsA('ImageLabel')) then
  if %s then if g:GetAttribute('QAWas') ~= nil then g.Visible = g:GetAttribute('QAWas') g:SetAttribute('QAWas', nil) end
  else g:SetAttribute('QAWas', g.Visible) g.Visible = false n += 1 end end end
return 'LIGHTS ' .. n"""
# what still moves: every piece of the window read twice, 0.7 s apart
STILL = WIN + """local a = {}
local function key(g) return tostring(g.Position) .. tostring(g.Size) .. tostring(g.Rotation) .. tostring(g.BackgroundTransparency) .. (if g:IsA('ImageLabel') then tostring(g.ImageTransparency) .. tostring(g.ImageRectOffset) else '') end
for _, g in panel:GetDescendants() do if g:IsA('GuiObject') then a[g] = key(g) end end
task.wait(0.7)
local n, out = 0, {}
for g, k in a do if g.Parent and key(g) ~= k then n += 1 if #out < 8 then table.insert(out, string.sub(g:GetFullName(), #panel:GetFullName() + 2)) end end end
return 'STILL ' .. n .. ' pieces moved in 0.7 s ' .. table.concat(out, ' | ')"""
# where a button is (the middle, in the px of the client's own input events) and its path
SPOT = LP + """local scr = p.PlayerGui.Screens
local o = scr:FindFirstChild('%s', true)
local g = o and (if '%s' ~= '' then o:FindFirstChild('%s') else o)
if not g then return 'SPOT none' end
local m = g.AbsolutePosition + g.AbsoluteSize / 2
return string.format('SPOT %%.1f %%.1f ', m.X, m.Y) .. g:GetFullName()"""
# what the player's own clicks and taps hit (pick_probe's listener), and what the server answered
LISTEN = LP + """if p:GetAttribute('QATaps') then return 1 end
p:SetAttribute('QATaps', 'none')
p:SetAttribute('QAAnswers', '')
require(game:GetService('ReplicatedStorage').Shared.Remotes).Get('HubActionResult').OnClientEvent:Connect(function(a, ok, info)
  if string.find(tostring(a), 'Claim') then
    p:SetAttribute('QAAnswers', p:GetAttribute('QAAnswers') .. a .. ' ' .. tostring(ok) .. ' ' .. string.sub(game:GetService('HttpService'):JSONEncode(info or {}), 1, 160) .. '; ')
  end
end)
game:GetService('UserInputService').InputBegan:Connect(function(i)
  if i.UserInputType ~= Enum.UserInputType.MouseButton1 and i.UserInputType ~= Enum.UserInputType.Touch then return end
  local over = {}
  for _, g in p.PlayerGui:GetGuiObjectsAtPosition(i.Position.X, i.Position.Y) do if g:IsA('GuiButton') then table.insert(over, g.Parent.Name .. '.' .. g.Name) end end
  p:SetAttribute('QATaps', string.format('%s %.1f %.1f %s', i.UserInputType.Name, i.Position.X, i.Position.Y, table.concat(over, ',')))
end)
return 1"""


def last(code, dm="Client"):
    return (studio.run(code, dm).strip().splitlines() or [""])[-1]


def screen(name, wait=2.8):
    D.attr("QAOpenScreen", "")
    time.sleep(0.5)
    D.attr("QAOpenScreen", name)
    time.sleep(wait)


def take(rep, key, extra=None):
    D.shot(key)
    rep[key] = D.probe()
    rep[key + " outside"] = last(OUTSIDE)
    if extra:
        rep[key + " dims"] = [last(x) for x in extra]
    ours = [x for x in rep[key].get("validateSample") or [] if ".RevealUI." not in x]  # the reveal's card is another worker's
    print(key, json.dumps(rep[key]["counts"]), rep[key + " outside"][:200], "| UIValidate without RevealUI:", len(ours), *ours[:3], flush=True)


OFF = [0.0, 0.0]  # what must be added to a GUI px so a phone tap lands there (the emulator's frame), found by the first tap


def tap(name, child="Hit", touch=False):
    """A real click (PC: on the button's path) or tap (phone: at its middle; the emulator turns a click into a touch).
    Returns what the client's own input event says it hit."""
    for _ in range(3):
        spot = last(SPOT % (name, child, child)).split(None, 3)
        if len(spot) < 4:
            return f"no {name}.{child}"
        x, y = float(spot[1]), float(spot[2])
        D.attr("QATaps", "none")
        at = {"x": round(x + OFF[0]), "y": round(y + OFF[1])} if touch else {"instance_path": "game." + spot[3]}
        live(["user_mouse_input", json.dumps({"datamodel_type": "Client", "actions": [
            {"action": "moveTo", **at}, {"action": "wait", "wait_time_ms": 120},
            {"action": "mouseButtonClick", "mouse_button": "left", **({} if touch else at)}]})], 45)
        hit = last(LP + "return tostring(p:GetAttribute('QATaps'))")
        m = re.match(r"\w+ (-?[\d.]+) (-?[\d.]+)", hit)
        if not touch or not m or (abs(float(m[1]) - x) < 8 and abs(float(m[2]) - y) < 8):
            return hit
        OFF[0], OFF[1] = OFF[0] + x - float(m[1]), OFF[1] + y - float(m[2])
    return hit


def after(rep, key):
    rep[key] = last(STATE, "Server") + " | " + last(ANSWERS)
    print(key, rep[key][-420:], flush=True)


def film(name, seconds, act):
    """Studio's own video of the game view while act() runs. False when it cannot be played (its encoder failed once)."""
    subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
    live(["video_capture", json.dumps({"is_start": True, "datamodel_type": "Client"})], 45)
    t0 = time.time()
    try:
        act()
        time.sleep(max(0, seconds - (time.time() - t0)))
    finally:
        r = live(["video_capture", json.dumps({"is_start": False, "datamodel_type": "Client"})], 60)
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        print("no film", name, r[-200:], flush=True)
        return False
    shutil.copyfile(m.group(1).replace("\\\\", "\\"), D.OUT / f"{name}.mp4")
    ok = subprocess.run([FFMPEG, "-v", "error", "-i", str(D.OUT / f"{name}.mp4"), "-frames:v", "1", "-f", "null", "-"], capture_output=True).returncode == 0
    print("film", name, round(time.time() - t0, 1), "s", "" if ok else "CANNOT BE PLAYED", flush=True)
    return ok


def leak(rep, key, act=None):
    """Pixels outside the window that its lights change. The world behind becomes a flat magenta wall; a picture with
    everything lit hidden shows which pixels are wall, and with the lights on they must still be. act: a claim; then every
    frame of a film of its burst is looked at too, and the worst one kept."""
    import numpy as np
    from PIL import Image, ImageFilter
    last(LIGHTS % ("true", "true", "true", "false"))
    time.sleep(0.4)
    D.shot(key + "_dark")
    last(LIGHTS % ("true", "true", "true", "true"))
    time.sleep(0.4)
    D.shot(key + "_lit")
    pics = [D.OUT / f"{key}_lit.png"]
    if act:
        film(key, 4.5, lambda: (time.sleep(0.8), act()))
        cut = D.OUT / f"{key}_frames"
        shutil.rmtree(cut, ignore_errors=True)
        cut.mkdir()
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(D.OUT / f"{key}.mp4"), "-vf", "fps=10", str(cut / "%03d.png")], check=False)
        pics += sorted(cut.glob("*.png"))
    last(LIGHTS % ("false", "false", "false", "true"))
    dark = Image.open(D.OUT / f"{key}_dark.png").convert("RGB")
    a = np.asarray(dark).astype(int)
    wall = abs(a - (255, 0, 255)).max(axis=2) < 40  # the wall alone: the luck tiles are painted in magentas too
    wall = np.asarray(Image.fromarray((wall * 255).astype("uint8")).filter(ImageFilter.MinFilter(9))) > 0  # a film blurs edges
    worst = (0, "", "")
    for f in pics:
        bad = wall & (abs(np.asarray(Image.open(f).convert("RGB").resize(dark.size)).astype(int) - a).max(axis=2) > 40)
        if bad.sum() > worst[0]:
            ys, xs = np.nonzero(bad)
            worst = (int(bad.sum()), f.name, f"box {xs.min()},{ys.min()} to {xs.max()},{ys.max()}")
            shutil.copyfile(f, D.OUT / f"{key}_worst.png")
    if act:
        shutil.rmtree(cut, ignore_errors=True)
    rep[key] = f"LEAK {worst[0]} of {int(wall.sum())} px outside the window changed, {len(pics)} pictures {worst[1]} {worst[2]}"
    print(key, rep[key], flush=True)


def daily(rep):
    for label in ("pc", "phone"):
        D.device(label)
        screen("Daily")
        take(rep, f"daily_{label}_ready", [D.DIMS, DAYS])
    leak(rep, "daily_phone_leak")
    screen("Daily")
    last(LISTEN)
    rep["tap warm-up"] = tap("Streak", "", True)  # finds the emulator's offset on a plaque that does nothing
    rep["tap day 1 (phone)"] = tap("Day1", touch=True)
    D.shot("daily_phone_claim_moment")
    time.sleep(2.2)
    after(rep, "after day 1")
    take(rep, "daily_phone_claimed")
    D.device("pc")
    screen("Daily")

    def chest():
        time.sleep(3.2)
        rep["click chest 1h (pc)"] = tap("Chest1h")

    film("daily_chest", 8.5, chest)
    time.sleep(16)  # the chest's film, 20 s, or it covers the other chests
    screen("Daily")
    after(rep, "after chest 1h")
    take(rep, "daily_pc_claimed")
    leak(rep, "daily_pc_leak", lambda: rep.__setitem__("click chest 24h (pc)", tap("Chest24h")))
    time.sleep(16)
    after(rep, "after chest 24h")
    calm(rep, "Daily", "daily_pc_calm")
    for k in rep:
        if k.startswith(("tap", "click")):
            print(k, rep[k], flush=True)


def calm(rep, name, key):
    """Reduced Motion on: the window opens still."""
    studio.run(FIRE % "'SetSettings', { ReducedMotion = true }", "Client")
    time.sleep(1)
    screen(name)
    D.shot(key)
    rep[key] = last(STILL)
    print(key, rep[key], flush=True)
    studio.run(FIRE % "'SetSettings', { ReducedMotion = false }", "Client")
    time.sleep(0.6)


def clock(seconds):
    """This visit's gift clock, moved on to the given second."""
    studio.run("""local p = game:GetService('Players'):GetPlayers()[1]
local S = game:GetService('ServerStorage')
local was = tonumber(S:GetAttribute('TestSessionSeconds')) or 0
S:SetAttribute('TestSessionSeconds', math.floor(was + %d - (workspace:GetServerTimeNow() - (tonumber(p:GetAttribute('GiftStart')) or 0)))) return 1""" % seconds, "Server")
    time.sleep(1.2)


def gifts(rep):
    clock(990)  # 16.5 min: gifts 1 to 6 ready, the seventh on its way
    last(LISTEN)
    for label in ("pc", "phone"):
        D.device(label)
        screen("Gifts")
        take(rep, f"gifts_{label}_ready", [GIFTS])
    leak(rep, "gifts_phone_leak")
    screen("Gifts")
    rep["tap warm-up"] = tap("Count", "", True)
    rep["tap gift 4 (phone)"] = tap("Gift4", touch=True)
    D.shot("gifts_phone_claim_moment")
    time.sleep(2.5)
    after(rep, "after gift 4")
    take(rep, "gifts_phone")
    D.device("pc")
    screen("Gifts")

    def two(a, b):
        time.sleep(2.2)
        rep[f"click gift {a} (pc)"] = tap(f"Gift{a}")
        time.sleep(1.6)
        rep[f"click gift {b} (pc)"] = tap(f"Gift{b}")

    filmed = film("gifts_claim", 9.5, lambda: two(1, 2))
    after(rep, "after gifts 1, 2")
    time.sleep(5)  # the pop-ups of the two gifts have gone
    take(rep, "gifts_pc", [GIFTS])
    leak(rep, "gifts_pc_leak", lambda: rep.__setitem__("click gift 5 (pc)", tap("Gift5")))
    # gift 3 is a pet: a real click, and the server's record before and after
    screen("Gifts")
    rep["pets before"] = last(PETS, "Server")
    studio.run(HOOK, "Client")
    rep["click gift 3 (pc)"] = tap("Gift3")
    D.shot("gift_pet_claim_moment")
    time.sleep(1.2)
    D.shot("gift_pet_claim_reveal")
    time.sleep(6)
    rep["pets after"] = last(PETS, "Server")
    rep["claim answer"] = last(LP + "return 'ANSWER ' .. tostring(p:GetAttribute('QAGiftResult'))")
    rep["profile pushed"] = last(LP + "return 'OWNED ' .. tostring(p:GetAttribute('QAOwnedPets'))")
    print(rep["pets before"], rep["pets after"], rep["claim answer"][:400], rep["profile pushed"], sep="\n", flush=True)
    # what is left at once, on the hero's key; then nothing is ready and the small gift flies on
    screen("Gifts")
    rep["click OPEN ALL (pc)"] = tap("OpenAll", "")
    D.shot("gifts_pc_open_all")
    time.sleep(9)
    after(rep, "after OPEN ALL")
    screen("Gifts")
    take(rep, "gifts_pc_next")
    calm(rep, "Gifts", "gifts_pc_calm")
    if not filmed:  # again with two later gifts
        clock(51 * 60)
        screen("Gifts")
        film("gifts_claim", 9.5, lambda: two(8, 11))
    for k in rep:
        if k.startswith(("tap", "click")):
            print(k, rep[k], flush=True)


# two seconds of the client's own counters, averaged
COST = """local S, R = game:GetService('Stats'), game:GetService('RunService')
local names = { 'FrameTime', 'HeartbeatTime', 'RenderCPUFrameTime', 'RenderGPUFrameTime', 'UI2DDrawcallCount', 'UI2DTriangleCount' }
local sum, n, t0 = {}, 0, os.clock()
while os.clock() - t0 < 2 do
  R.RenderStepped:Wait()
  n += 1
  for _, k in names do
    local ok, v = pcall(function() return S[k] end)
    sum[k] = (sum[k] or 0) + (if ok and type(v) == 'number' then v else 0 / 0)
  end
end
local out = {}
for _, k in names do table.insert(out, k .. string.format(' %.4g', sum[k] / n)) end
return 'COST ' .. n .. ' frames | ' .. table.concat(out, ' | ')"""


# the frame's render time without each kind of piece and, right after, with it again, as other work on the PC moves the
# numbers (sets: { label, pattern on the name or "parent.name" }; no pattern = text; "life" = the pets stand still)
ABLATE = WIN + """local S, R = game:GetService('Stats'), game:GetService('RunService')
local function mean()
  task.wait(0.4)
  local n, a, b, t0 = 0, 0, 0, os.clock()
  while os.clock() - t0 < 0.8 do
    R.RenderStepped:Wait()
    n += 1 a += S.RenderCPUFrameTime b += S.FrameTime
  end
  return string.format('%%.2f/%%.1f', a / n * 1000, b / n * 1000)
end
local out = { 'all ' .. mean() }
for _, s in { %s } do
  local was, pets = {}, {}
  for _, g in panel:GetDescendants() do
    if s[2] == 'life' then
      if g:IsA('Model') and g:GetAttribute('SpeciesId') then pets[g] = g:GetAttribute('SpeciesId') g:SetAttribute('SpeciesId', nil) end
    elseif g:IsA('GuiObject') and g.Visible and (if s[2] then string.match(g.Name, s[2]) or string.match(g.Parent.Name .. '.' .. g.Name, s[2]) else g:IsA('TextLabel')) then
      was[g] = true g.Visible = false
    end
  end
  table.insert(out, 'no ' .. s[1] .. ' ' .. mean())
  for g in was do g.Visible = true end
  for m, id in pets do m:SetAttribute('SpeciesId', id) end
  table.insert(out, 'with ' .. mean())
end
return 'ABLATE render CPU ms / frame ms | ' .. table.concat(out, ' | ')"""
KINDS = {
    "Daily": "{ 'pet', '^Pet$' }, { 'days', '^Day%d' }, { 'skies', '^Paint$' }, { 'swirls', '^Swirl$' }",
    "Gifts": "{ 'pets', '^Pet$' }, { 'ready pets', '^Gift[36]%.Pet$' }, { 'other pets', '^Gift[91]2?%.Pet$' }, { 'life', 'life' }, { 'worlds', '^World' }, { 'hero', '^Bar$' }, { 'tiles', '^Gift%d' }",
}


def cost(rep):
    clock(990)
    for label in ("phone", "pc"):
        D.device(label)
        for name in ("", "Shop", "Daily", "Gifts"):
            screen(name)
            rep[f"cost {label} {name or 'no window'}"] = last(COST)
            if name in KINDS:
                rep[f"cost {label} {name} parts"] = last(ABLATE % KINDS[name])
        for k in [k for k in rep if k.startswith("cost " + label)]:
            print(k, rep[k], flush=True)


def shapes(rep):
    D.device("phone")
    clock(30)  # no gift is ready yet
    screen("Gifts")
    take(rep, "gifts_phone_next")
    clock(990)
    for label, dev, w, h in D.ui_sweep.DEVICES:
        if label not in ("ipad_4x3", "phone_16x9", "ultrawide_21x9"):
            continue
        D.ui_sweep.set_device(dev, w, h, "Client")
        time.sleep(1.5)
        for name in ("Daily", "Gifts"):
            screen(name)
            take(rep, f"{name.lower()}_{label}")
            leak(rep, f"{name.lower()}_{label}_leak")
    D.device("phone")
    screen("", 0)
    for chest in ("1h", "6h", "24h"):
        studio.run(FIRE % f"'ClaimChest', {{ Chest = '{chest}' }}", "Client")
        time.sleep(1)
    time.sleep(9)  # their pop-ups
    screen("Daily")
    take(rep, "daily_phone_resting")
    for label in ("phone", "pc"):
        D.device(label)
        for name in ("", "Shop", "Daily", "Gifts"):
            screen(name)
            key = f"cost {label} {name or 'no window'}"
            rep[key] = last(COST)
            print(key, rep[key], flush=True)


GATE = "return 'LikedGame ' .. tostring(p:GetAttribute('LikedGame')) .. ', InGroup ' .. tostring(p:GetAttribute('InGroup')) .. ', opened ' .. tostring(p:GetAttribute('GiftsClaimed'))"


def gate(rep):
    """Every playtime gift but the first of his life asks for a like and the group (UI/GiftGate): as a new player who is not in it (ServerStorage
    TestNoGroup). The free one is taken first."""
    clock(990)
    last(LISTEN)
    studio.run(FIRE % "'ClaimPlaytime', { Index = 1 }", "Client")
    time.sleep(8)
    new = """local p = game:GetService('Players'):GetPlayers()[1]
game:GetService('ServerStorage'):SetAttribute('TestNoGroup', true)
p:SetAttribute('LikedGame', false) p:SetAttribute('InGroup', nil) return 1"""

    def say(what):
        rep[what] = last(LP + GATE)
        print(what, "|", rep[what], flush=True)
    try:
        D.device("phone")
        for k in range(4):  # the first tap on the popup must count, every time
            last(new, "Server")
            screen("Gifts")
            if k == 0:
                tap("Count", "", True)
            tap("Gift3", touch=True)
            time.sleep(1.2)
            hit = tap("LikeButton", "", True)
            time.sleep(1.2)
            say(f"phone, like at the first tap {k + 1}")
            print("  ", hit, flush=True)
        for label, gift, touch in (("phone", 4, True), ("pc", 2, False)):
            D.device(label)
            last(new, "Server")
            screen("Gifts")
            studio.run(FIRE % ("'ClaimPlaytime', { Index = %d }" % gift), "Client")
            time.sleep(1)
            say(f"{label}: asked past the window")
            if touch:
                tap("Count", "", True)
            tap(f"Gift{gift}", touch=touch)
            time.sleep(1.5)
            take(rep, f"gate_{label}")
            print("like:", tap("LikeButton", "", touch), flush=True)
            time.sleep(1.2)
            say(f"{label}: liked")
            print("join:", tap("JoinButton", "", touch), flush=True)
            time.sleep(1.5)
            D.shot(f"gate_{label}_join")
            say(f"{label}: joined, Roblox still says no")
            last("game:GetService('ServerStorage'):SetAttribute('TestNoGroup', nil) return 1", "Server")
            time.sleep(10.5)
            say(f"{label}: Roblox says yes")
            D.shot(f"gate_{label}_open")
            time.sleep(4)
    finally:
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestNoGroup', nil) return 1", "Edit")


def main():
    D.OUT.mkdir(parents=True, exist_ok=True)
    want = [a for a in sys.argv[2:] if a in ("daily", "gifts", "shapes", "cost", "gate")] or ["daily", "gifts"]
    for _ in range(20):
        try:
            D.LOCK.mkdir()
        except FileExistsError:
            print("lock held, waiting", flush=True)
            time.sleep(15)
            continue
        if not studio.playing():
            break
        D.LOCK.rmdir()  # the owner may be playtesting: give the lock back and wait
        print("Studio is in Play, waiting", flush=True)
        time.sleep(15)
    else:
        sys.exit("qa/.play_lock stayed held (or Studio stayed in Play) for 5 minutes")
    rep = {}
    try:
        if "--ship" in sys.argv:  # sync the reward scripts while holding the lock, so no other worker's Play comes between
            ui = "game:GetService('StarterPlayer').StarterPlayerScripts.UI"
            more = [n for n in NEEDS if last(f"return tostring({ui}:FindFirstChild('{n}') ~= nil)", "Edit") != "true"]
            out = subprocess.run([sys.executable, str(ROOT / "tools" / "ship.py"), *SHIP, *more, "--no-smoke"], capture_output=True, text=True, encoding="utf-8")
            print("also synced (missing in the place):", more, (out.stdout or "")[-1500:], (out.stderr or "")[-400:], flush=True)
        if want == ["gate"]:  # a player who has not liked it yet and is not in the group; with other parts he has done both
            SAVE["LikedGame"] = False
            studio.run("game:GetService('ServerStorage'):SetAttribute('TestNoGroup', true) return 1", "Edit")
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', '{json.dumps(SAVE)}') return 1", "Edit")
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        for _ in range(60):
            if last(LP + "return tostring(p:GetAttribute('DataLoaded') == true and p:GetAttribute('ActiveState') == 'Hub')").endswith("true"):
                break
            time.sleep(2)
        time.sleep(5)
        for part in want:
            {"daily": daily, "gifts": gifts, "shapes": shapes, "cost": cost, "gate": gate}[part](rep)
        rep["validate"] = last(D.VALIDATE)
        print(rep["validate"], flush=True)
    finally:
        con = live(["get_console_output", "{}"], 60)
        con = con.splitlines()
        errs = [" | ".join(con[max(i - 1, 0):i + 2]) for i, x in enumerate(con) if D.ERR.search(x) and "TeamCreate" not in x]  # with the line that names it
        rep["errors"] = errs[:30]
        print("errors", len(errs), *errs[:15], sep="\n  ", flush=True)
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return "stopped"', "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")
        D.LOCK.rmdir()
        (D.OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")


def canvas():
    """The v5 review cards in qa/canvas/11-rewards: each capture as a jpg with its json, and the two films."""
    from PIL import Image
    cv = ROOT / "qa" / "canvas" / "11-rewards"

    def card(im, name, title):
        im.convert("RGB").save(cv / f"{name}.jpg", quality=90, optimize=True)
        (cv / f"{name}.json").write_text(json.dumps({"kind": "capture", "path": f"qa/canvas/11-rewards/{name}.jpg", "title": title}), encoding="utf-8")

    def png(n):
        return Image.open(D.OUT / f"{n}.png")

    def row(ims, h):
        ims = [i.convert("RGB").resize((round(i.width * h / i.height), h)) for i in ims]
        out = Image.new("RGB", (sum(i.width for i in ims) + 8 * (len(ims) - 1), h), (20, 20, 28))
        x = 0
        for i in ims:
            out.paste(i, (x, 0))
            x += i.width + 8
        return out

    dot = " \u00b7 "
    card(png("daily_pc_ready"), "v5-daily-pc", "v5" + dot + "Daily on PC: every day has a sky of its own, the chests stand on carved altars on a marble terrace, all light stays in the window")
    card(png("daily_pc_claimed"), "v5-daily-claimed-pc", "v5" + dot + "Daily on PC after day 1 and the hourly chest were claimed: that chest rests, the other two are ready")
    card(row([png("daily_phone_ready"), png("daily_phone_claimed")], 720), "v5-daily-phone", "v5" + dot + "Daily on a phone: ready (left) and day 1 claimed (right)")
    card(png("gifts_pc_ready"), "v5-gifts-ready-pc", "v5" + dot + "Playtime gifts on PC, six ready: the winged gift hops open on its cloud, a small one flies to the next stop")
    card(png("gifts_pc"), "v5-gifts-pc", "v5" + dot + "Playtime gifts on PC, three opened: every tile its own painted colours, pets in their tier's moving world")
    card(row([png("gifts_phone_ready"), png("gifts_phone")], 720), "v5-gifts-phone", "v5" + dot + "Playtime gifts on a phone: six ready (left) and one opened (right)")
    tsr = Image.open(ROOT / "References" / "H_Lobby_UI_Lock" / "TSR-02_Shop_Featured_Layout.png")
    card(row([png("gifts_pc_ready"), tsr], 720), "v5-gifts-vs-tsr02", "v5" + dot + "our playtime gifts (left) next to TSR-02's shop (right)")
    for clip, name, start in (("daily_chest", "v5-daily-chest-clip", "3.4"), ("gifts_claim", "v5-gifts-claim-clip", "2.8")):  # just before the click
        if (D.OUT / f"{clip}.mp4").exists():
            subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", start, "-i", str(D.OUT / f"{clip}.mp4"), "-vf", "scale=1280:-2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                            "-crf", "22", "-preset", "slow", "-an", "-movflags", "+faststart", str(cv / f"{name}.mp4")], check=True)
    print("canvas cards in", cv)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "canvas":
        canvas()
    else:
        main()
