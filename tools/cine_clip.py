"""Coordinator only (starts and stops Play). Film the Day 12 Cinematics scenes (docs/DAY12_PLAN.md B.10) with Studio's
video_capture and cut each clip into a contact sheet:
    python tools/cine_clip.py <tag> [case ...] [dev=<label>] [step=0.25] [film=0]
cases: pop popday popchest wings wings6 wings9 wings11 wings12 unbox unbox3 grand merge colossal index index6 (default: pop wings unbox merge index).
callback callback1 callbacklong callbackbig: the pets that ran away come back (Cine/SetsCallBack): two of them, one, a whale and a serpent, a Colossal one.
pop popday popchest and giftpet giftpets daily7 eventpet freeze bundle bundle2 backpets: a present as the server sends it: the picture without a pet, or its own film
(bundle, bundle2: Cine/SetsBundle) and for some the rarity's reveal (Pets/RevealFilm), of several the rarest one's and all of them after it (Pets/AllOfThem). The clip holds their first 30 s; with _s he had such pets before.
A name plus _s plays a film's short cut (wings_s merge_s unbox_s; an index page has none; index2 to index16 = the pages of those sections), _k skips it 3 s in (a pop at once) with a mouse click on the picture, _r plays it under Reduced Motion,
_d plays it without filming: put it first, so that what only a first play loads is over before the camera rolls.
One more on top, also of a real_ case: _t presses the film's quick-time button (UI/QteUI) with real clicks as a player would, _e with the real
E key, _x clicks it and then beside it once more, which has to skip the film; without them nobody presses. A case may be named more than once.
real_wings real_wings2 real_merge real_merge2 real_index real_gift real_gift2 real_gift_all real_pop: the real trigger instead, a mouse click on the
window's own button, answered by the server (the 2 is the second of its kind, the short cut).
nocut leaves the sheets for a second call with cut (no Studio needed, so outside the lock).
trace prints the camera and the character frame by frame where a film starts and ends, and every time the character is moved. It also
writes down where the gift, its lid and bow, the pet, the hammer, the hero and the camera are in every frame, or the pieces of a reward pop
(<tag>_<dev>_<case>.curve); the cut draws how fast each of them goes (..._speed.png) and lists every stop between two moves and every jolt.
against=<tag> puts the same case of an older run behind it in grey.
film=0 plays the scenes without filming (a quick check: marks and console errors only).
fast plays them with the player's setting Fast Cutscenes on.
Play starts on a seeded save past the first flight (ProfileManager's Studio seam TestOldSave). Each case is played through the
Studio-only QACine seam on the LocalPlayer, standing in the open hub, and the run waits
for CineState to go back to "". A film (docs/FILM_PLAN.md) gets a sheet of every shot at its first, middle and last tenth,
and its printed line: length, shot lengths, frame time, most particles a second. Clips (*.mp4, local only) and sheets land in
qa/cine/; marks and errors in qa/cine/<tag>.json."""
import json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep, review_play  # noqa: E402
import studio_win  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "cine"
FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
LP = "local p = game:GetService('Players').LocalPlayer "
args = sys.argv[1:]
if not args or args[0].startswith("-"):  # asked for help: say so before anything touches Studio
    raise SystemExit(__doc__)
TAG = args[0]
opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
DEV = opts.get("dev", "pc_16x9")
STEP = float(opts.get("step", 0.25))
FILM = opts.get("film", "1") != "0"
SCALE = {"Normal": 1, "Big": 1.35, "Large": 1.75, "Massive": 2.9, "Giant": 2.9, "Colossal": 7}  # as in PetsConfig.Sizes


def pet(sp, rar, size="Normal"):
    return {"Uid": "", "SpeciesId": sp, "Rarity": rar, "SizeTier": size, "Scale": SCALE[size], "MutMod": "None", "IsNew": True}


def tile(icon, text, count=None):
    return {"Icon": f"icon_{icon}", "Text": text, **({"Count": count} if count else {})}


# what is in them is what the server gives (EventsConfig: Playtime, Daily, Chests), as Cinematics.Offer writes it on the tiles
CASES = {
    "wings": {"Kind": "Wings", "Data": {"Tier": 3}},
    "wings6": {"Kind": "Wings", "Data": {"Tier": 6}},
    "wings9": {"Kind": "Wings", "Data": {"Tier": 9}},
    "wings11": {"Kind": "Wings", "Data": {"Tier": 11}},
    "wings12": {"Kind": "Wings", "Data": {"Tier": 12}},
    "unbox": {"Kind": "Unbox", "Data": {"Skin": "Gift", "Title": "5 MIN GIFT", "Pets": [pet("BalloonPiglet", "Legendary")]}},
    "unbox3": {"Kind": "Unbox", "Data": {"Skin": "Gift", "Title": "x3 GIFTS", "Pets": [pet("SkyChick", "Common"), pet("ThunderOwl", "Rare"), pet("CosmicLion", "Legendary")]}},
    "unbox_all": {"Kind": "Unbox", "Data": {"Skin": "Gift", "Title": "x12 GIFTS", "Pets": [pet("CosmicLion", "Legendary"), pet("KaleidoChameleon", "Mythic"), pet("ThunderOwl", "Rare"), pet("SkyChick", "Common")],
        "Tiles": [tile("cash", "+$42K", 42000), tile("potion", "x2 LUCK\n12 MIN"), tile("cash_sack", "x2 MONEY\n5 MIN"), tile("wingpower", "x2 TRAINING\n10 MIN")]}},  # everything at once: four pets, four other rewards
    "grand": {"Kind": "Grand", "Data": {"Skin": "Grand", "Title": "DAY 7 GRAND REWARD", "Pets": [pet("CosmicLion", "Sacred")], "Tiles": [tile("cash", "+$15K", 15000), tile("cash_sack", "x2 MONEY\n60 MIN"), tile("luck", "x5 LUCK")]}},
    "merge": {"Kind": "Merge", "Data": {"SpeciesId": "SkyChick", "SizeTier": "Massive", "From": "Normal", "MutMod": "None"}},
    "colossal": {"Kind": "Merge", "Data": {"SpeciesId": "NebulaDragon", "SizeTier": "Colossal", "MutMod": "None"}},
    "callback": {"Kind": "CallBack", "Data": {"Pets": [pet("SkyChick", "Common"), pet("GoldenRobin", "Epic")], "With": [pet("CloudPuppy", "Rare")]}},
    "callback1": {"Kind": "CallBack", "Data": {"Pets": [pet("WindBunny", "Uncommon", "Big")], "With": [pet("CloverLadybug", "Common"), pet("ZeusEagle", "Eternal")]}},
    "callbacklong": {"Kind": "CallBack", "Data": {"Pets": [pet("CrystalWhale", "Celestial"), pet("SingularitySerpent", "Divine", "Large")], "With": [pet("SkyChick", "Common")]}},
    "callbackbig": {"Kind": "CallBack", "Data": {"Pets": [pet("NebulaDragon", "Celestial", "Colossal"), pet("CloverLadybug", "Common")], "With": [pet("CloudPuppy", "Rare", "Big")]}},
    "index": {"Kind": "Index", "Data": {"ZoneId": 1, "Reward": "Pedestal", "Stardust": 1000}},
    **{f"index{z}": {"Kind": "Index", "Data": {"ZoneId": z, "Reward": "Speed", "Stardust": 4e7}} for z in range(2, 17)},
}
# the small presents, and every way a pet comes with a reward: the server's own answer goes in (Cinematics' QACine: Result, Toast)
GIFTS = [{"Index": 3, "Kind": "Pet", "Pet": pet("CosmicLion", "Legendary")}, {"Index": 4, "Kind": "Money", "Minutes": 5}, {"Index": 5, "Kind": "Stardust", "Stardust": 3000},
         {"Index": 6, "Kind": "Pet", "Pet": pet("StormDragon", "Mythic")}, {"Index": 9, "Kind": "Pet", "Pet": pet("CircuitCobra", "Sacred")}, {"Index": 12, "Kind": "Pet", "Pet": pet("PhotonMantis", "Divine")}]
REWARDS = {
    "pop": {"Result": "ClaimPlaytime", "Info": {"Opened": GIFTS[2:3]}},
    "popday": {"Result": "ClaimDaily", "Info": {"Day": 1, "Stardust": 150, "LuckX": 2, "Opened": [{"Kind": "Train", "Minutes": 10}]}},
    "popchest": {"Result": "ClaimChest", "Info": {"Chest": "1h", "Opened": [{"Kind": "Potion", "Minutes": 10}, {"Kind": "Train", "Minutes": 10}]}},
    "giftpet": {"Result": "ClaimPlaytime", "Info": {"Opened": GIFTS[4:5]}},
    "giftpets": {"Result": "ClaimPlaytime", "Info": {"Opened": GIFTS}},
    "daily7": {"Result": "ClaimDaily", "Info": {"Day": 7, "Stardust": 5000, "LuckX": 5, "Opened": [{"Kind": "Pet", "Pet": {**pet("LunarWolf", "Divine", "Massive"), "MutMod": "Rainbow"}}, {"Kind": "Money", "Minutes": 60}]}},
    "daily2": {"Result": "ClaimDaily", "Info": {"Day": 2, "Stardust": 400, "LuckX": 2, "Opened": [{"Kind": "Pet", "Pet": {**pet("CloudPuppy", "Rare", "Large"), "MutMod": "Ruby"}}, {"Kind": "Money", "Minutes": 30}]}},
    "chest24": {"Result": "ClaimChest", "Info": {"Chest": "24h", "Opened": [{"Kind": "Pet", "Pet": {**pet("SunrisePeacock", "Legendary", "Big"), "MutMod": "Emerald"}}, {"Kind": "Potion", "Minutes": 45}, {"Kind": "Train", "Minutes": 45}]}},
    "eventpet": {"Result": "FrostBuy", "Info": {"Id": "Leopard", "Name": "Snow Leopard", "Pet": pet("SnowLeopard", "Starborn")}},
    "freeze": {"Result": "FrostBuy", "Info": {"Id": "Freeze", "Name": "Freeze a Pet", "Pet": {**pet("CloudPuppy", "Rare", "Massive"), "MutMod": "Flurry", "IsNew": False}}},
    "bundle": {"Toast": {"Text": "Starter Bundle!", "Key": "StarterBundle"}},
    "bundle2": {"Toast": {"Text": "Release Bundle!", "Key": "ReleaseBundle"}},
    "egg1": {"Kind": "Eggs", "Data": {"Pets": [pet("RimeWolf", "Starborn")]}},
    "egg3": {"Kind": "Eggs", "Data": {"Pets": [pet("RimeWolf", "Starborn"), pet("KrampusRam", "Starborn"), pet("SnowOwlKnight", "Starborn")]}},
    "egg10": {"Kind": "Eggs", "Data": {"Pets": [pet("RimeWolf", "Starborn")] * 4 + [pet("AuroraWyrm", "Starborn"), pet("SnowOwlKnight", "Starborn"), pet("KrampusRam", "Starborn"), pet("SnowOwlKnight", "Starborn"), pet("FrozenHydra", "Starborn"), pet("BlizzardTitan", "Starborn")]}},
    **{"boss_" + i: {"Kind": "Eggs", "Data": {"Pets": [pet(i, r)]}} for i, r in {"AuroraWyrm": "Starborn", "BlizzardTitan": "Starborn", "FrozenHydra": "Starborn", "AngelCapybara": "Starborn", "SunScarab": "Primordial",
                                                                               "SirenManatee": "Ascended", "RadiantLlama": "Ascended"}.items()},  # Cine/SetsBoss, only through tools/film_lab.py: it stands in for SetsEgg there
    "backpets": {"Kind": "Reveal", "Data": {"Title": "CALLED BACK!", "Only": True, "Pets": [{**pet("SkyChick", "Common"), "OneIn": 9.5}, {**pet("GoldenRobin", "Epic"), "OneIn": 280}]}},
}
for n, c in list(CASES.items()):  # the seam says whole or short itself, so the order of the cases does not matter
    for end in ("_k", "_r") if c["Kind"] == "Index" else ("_s", "_k", "_r"):
        CASES[n + end] = {"Kind": c["Kind"], "Data": {**c["Data"], "Short": end == "_s"}}
    c["Data"] = {**c["Data"], "Short": False}
    CASES[n + "_d"] = c
for n, c in REWARDS.items():
    had = json.loads(json.dumps(c).replace('"IsNew": true', '"IsNew": false'))
    CASES |= {n + end: had if end == "_s" else c for end in ("", "_s", "_k", "_r", "_d")}
# the real triggers: the window, then each button to click (its holder's name, its own)
REAL = {"real_wings": ("Wings", [("Wing3", "Action")]), "real_wings2": ("Wings", [("Wing4", "Action")]),
        **dict.fromkeys(("real_merge", "real_merge2"), ("Pets", [("p1|p2|p3|p4|p5|p6", "Tile"), ("Merge", ""), ("Confirm", "Yes")])),
        "real_index": ("Index", [("Claim", "")]), "real_gift": ("Gifts", [("Gift3", "Hit")]), "real_gift2": ("Gifts", [("Gift6", "Hit")]), "real_gift_all": ("Gifts", [("OpenAll", "")]),
        "real_pop": ("Gifts", [("Gift4", "Hit")])}
want = [a for a in args[1:] if re.sub("_[tex]$", "", a) in {**CASES, **REAL}] or ["pop", "wings", "unbox", "merge", "index"]
# a returning player: straight to the hub, no intro film and no hub tour. What the real triggers need: money, six pets of
# one kind, the pets of section 1 found; the playtime clock (TestSessionSeconds) at 16.5 minutes
SPECIES = ["SkyChick", "CloverLadybug", "WindBunny", "CloudPuppy", "GoldenRobin", "BalloonPiglet", "ZephyrDragonfly"]
SAVE = {"WingPower": 4200, "WingTier": 2, "EquippedWingTier": 2, "Stardust": 2e6, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6,
        "BestZone": 2, "PetUidCounter": 20, "UnlockedIndexIds": {k: True for k in SPECIES},
        "OwnedPets": {f"p{i}": {"SpeciesId": "SkyChick", "Rarity": "Common", "SizeTier": "Normal", "SizeMult": 1, "MutMod": "None", "Level": 1,
                                "AcquiredUnix": 1765000000, "Locked": False} for i in range(1, 7)}}
SAVE.update(json.loads(os.environ.get("QA_SAVE", "{}")))  # e.g. QA_SAVE={"WingTier": 7, "EquippedWingTier": 7}: the films with those wings on his back
if "fast" in args:
    SAVE["Settings"] = {"FastCutscenes": True}
# what the client does twice a second while a film plays: mean / worst frame, what the frame went on (render CPU, render GPU,
# physics, heartbeat ms), triangles and draw calls of the scene, assets still loading
PERF = LP + """local St, CP, RS = game:GetService('Stats'), game:GetService('ContentProvider'), game:GetService('RunService')
p:SetAttribute('QAPerf', nil)
task.spawn(function()
  local out, n, sum, worst, t0 = {}, 0, 0, 0, os.clock()
  local last = t0
  while p:GetAttribute('QAPerf') == nil and os.clock() - t0 < 120 do
    local dt = RS.RenderStepped:Wait()
    n += 1 sum += dt worst = math.max(worst, dt)
    if os.clock() - last > 0.5 then
      local row = string.format('%.1f %.0f/%.0f', os.clock() - t0, sum / n * 1000, worst * 1000)
      for _, k in { 'RenderCPUFrameTime', 'RenderGPUFrameTime', 'PhysicsStepTimeMs', 'HeartbeatTimeMs', 'SceneTriangleCount', 'SceneDrawcallCount' } do
        local ok, v = pcall(function() return St[k] end)
        row ..= if ok then string.format(' %.0f', v) else ' ?'
      end
      table.insert(out, row .. ' q' .. CP.RequestQueueSize)
      n, sum, worst, last = 0, 0, 0, os.clock()
    end
  end
  p:SetAttribute('QAPerf', table.concat(out, ' | '))
end)
return 1"""

# with trace: where the camera looks (yaw/pitch) and where the character stands, frame by frame around the start and the end of a film
TRACE = LP + """local RS, cam = game:GetService('RunService'), workspace.CurrentCamera
local ring, out, after, was, spot, t0 = {}, {}, nil, '', nil, os.clock()
p:SetAttribute('QATrace', nil)
RS:BindToRenderStep('QATrace', 3000, function()
  local r = p.Character and p.Character:FindFirstChild('HumanoidRootPart')
  if not r then return end
  local on, l, f = p:GetAttribute('CineState') or '', cam.CFrame.LookVector, r.CFrame.LookVector
  local row = string.format('%.3f [%s] %s look %.0f/%.0f cam %.1f,%.1f,%.1f root %.2f,%.2f,%.2f turned %.0f', os.clock() - t0, on, cam.CameraType.Name, math.deg(math.atan2(-l.X, -l.Z)),
    math.deg(math.asin(l.Y)), cam.CFrame.X, cam.CFrame.Y, cam.CFrame.Z, r.Position.X, r.Position.Y, r.Position.Z, math.deg(math.atan2(-f.X, -f.Z)))
  if spot and (r.Position - spot).Magnitude > 0.05 and not after and #out < 90 then table.insert(out, 'MOVED ' .. row) end
  spot = r.Position
  table.insert(ring, row)
  if #ring > 6 then table.remove(ring, 1) end
  if on ~= was then
    table.move(ring, 1, #ring, #out + 1, out)
    after, was = 10, on
  elseif after then
    table.insert(out, row)
    after = if after > 1 then after - 1 else nil
  end
  if p:GetAttribute('QATrace') == 'end' then
    RS:UnbindFromRenderStep('QATrace')
    p:SetAttribute('QATrace', table.concat(out, '\\n'))
  end
end)
return 1"""


# with trace: where everything that moves is, every frame, by the game's own frame time: a film's gift, lid, bow, pet, hammer, hero and lens in
# studs of its set, or a reward pop's pieces in screen heights. A click is marked, so the way from the click to the reward can be read off
CURVE = LP + """local RS, cam = game:GetService('RunService'), workspace.CurrentCamera
local SETS = { SetGift = Vector3.new(-9000, 3000, -6000), SetForge = Vector3.new(9000, 3000, 0) }
local PARTS = { box = 'GiftFloor', lid = 'GiftLid', bow = 'GiftBow', hammer = 'ForgeHammer', hero = 'FilmHero' }
local rows, t, clicked = {}, 0, false
local conn = game:GetService('UserInputService').InputBegan:Connect(function(i)
  clicked = clicked or i.UserInputType == Enum.UserInputType.MouseButton1 or i.UserInputType == Enum.UserInputType.Touch
end)
local function at(name, c, o)
  local x, y, z = c:ToOrientation()
  return string.format(' %s:%.3f,%.3f,%.3f,%.4f,%.4f,%.4f', name, c.X - o.X, c.Y - o.Y, c.Z - o.Z, x, y, z)
end
p:SetAttribute('QACurve', nil)
RS:BindToRenderStep('QACurve', 3001, function(dt)
  t += dt
  local row = ''
  for set, o in SETS do
    local f = workspace:FindFirstChild(set)
    if f and (cam.CFrame.Position - o).Magnitude < 3000 then
      row ..= at('cam', cam.CFrame, o) .. string.format(',%.2f', cam.FieldOfView)
      for name, part in PARTS do
        local m = f:FindFirstChild(part)
        if m then row ..= at(name, m:GetPivot(), o) end
      end
      local r = workspace:FindFirstChild('PetVisuals') and workspace.PetVisuals:FindFirstChild('Reveal')
      local pet = r and r:FindFirstChildWhichIsA('Model')
      if pet then row ..= at('pet', pet:GetPivot(), o) end
    end
  end
  local gui = p.PlayerGui:FindFirstChild('CinePop')
  local pop = gui and gui:FindFirstChild('Pop')
  for _, name in if pop then { 'Box', 'Lid', 'Bow', 'Tile1', 'Tile2', 'Tile3', 'Tile4', 'Head' } else {} do
    local g = pop:FindFirstChild(name, true)
    if g then
      local c, h, im = g.AbsolutePosition + g.AbsoluteSize / 2, gui.AbsoluteSize.Y, if g:IsA('ImageLabel') then g else g:FindFirstChildWhichIsA('ImageLabel')
      row ..= string.format(' %s:%.4f,%.4f,%.4f,%.4f,%.2f,%.2f', name, c.X / h, c.Y / h, g.AbsoluteSize.X / h, g.AbsoluteSize.Y / h, g.AbsoluteRotation, if im then im.ImageTransparency else 0)
    end
  end
  table.insert(rows, string.format('%.4f %s %d%s%s', t, if (p:GetAttribute('CineState') or '') == '' then '-' else p:GetAttribute('CineState'), p:GetAttribute('FilmShot') or 0, if clicked then ' CLICK' else '', row))
  clicked = false
  if p:GetAttribute('QACurve') == 'end' then
    RS:UnbindFromRenderStep('QACurve')
    conn:Disconnect()
    local all = table.concat(rows, '\\n')
    local n = math.ceil(#all / 40000)
    for i = 1, n do p:SetAttribute('QACurve' .. i, string.sub(all, 40000 * (i - 1) + 1, 40000 * i)) end
    p:SetAttribute('QACurve', tostring(n))
  end
end)
return 1"""


# what the server has on record for the player: money and pets (uid species rarity size). A script inside the game writes it down, because
# a ProfileManager that a tool's command requires is a second, empty one
RECORD = """local S = game:GetService('ServerStorage')
S:SetAttribute('QARecord', nil)
local s = Instance.new('Script')
s.Source = [[local d = require(game:GetService('ServerScriptService').Core.ProfileManager).GetData(game:GetService('Players'):GetPlayers()[1])
local l = {}
for uid, o in d.OwnedPets do table.insert(l, uid .. ' ' .. o.SpeciesId .. ' ' .. o.Rarity .. ' ' .. o.SizeTier) end
table.sort(l)
game:GetService('ServerStorage'):SetAttribute('QARecord', 'RECORD $' .. math.floor(d.Stardust) .. ', ' .. #l .. ' pets: ' .. table.concat(l, ', '))
script:Destroy()]]
s.Parent = game:GetService('ServerScriptService')
for _ = 1, 120 do if S:GetAttribute('QARecord') then break end task.wait() end
return S:GetAttribute('QARecord') or 'RECORD not readable'"""
# what is on the screen and in the world beside the player's own things: read before and after a film
AROUND = LP + """local l = {}
for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') and g.Enabled then table.insert(l, 'gui ' .. g.Name) end end
for _, r in { workspace, workspace.CurrentCamera, game:GetService('Lighting') } do for _, o in r:GetChildren() do table.insert(l, r.Name .. '/' .. o.Name) end end
return 'AROUND ' .. table.concat(l, '|')"""


def last(code, where="Client"):
    return (studio.run(code, where).strip().splitlines() or [""])[-1]


def seed(on):
    save = studio.lstr(json.dumps(SAVE)) if on else "nil"
    studio.run(f"local S = game:GetService('ServerStorage') S:SetAttribute('TestOldSave', {save}) S:SetAttribute('TestSessionSeconds', {990 if on else 'nil'}) return 1", "Edit")


OFF = [0, 0]  # what a click has to be moved by to land on a point of the client's screen


def tap(x, y):
    """a real left click (the phone simulator turns it into a touch) aimed at a point of the interface; returns where the client's own
    input event says it landed"""
    studio.run(LP + "p:SetAttribute('QAHit', nil) return 1", "Client")
    studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": round(x + OFF[0]), "y": round(y + OFF[1])}, {"action": "wait", "wait_time_ms": 120},
                                                                             {"action": "mouseButtonClick", "mouse_button": "left"}]})
    hit = re.search(r"HIT (-?[\d.]+) (-?[\d.]+)", studio.run(LP + "task.wait(0.1) local h = p:GetAttribute('QAHit') return h and string.format('HIT %.1f %.1f', h.X, h.Y) or 'no HIT'", "Client"))
    return hit and (float(hit[1]), float(hit[2]))


def aim():
    """one harmless click on the open hub before any window is there: beside a phone's notch clicks land beside their point"""
    studio.run(LP + """game:GetService('UserInputService').InputBegan:Connect(function(i)
  if i.UserInputType == Enum.UserInputType.Touch or i.UserInputType == Enum.UserInputType.MouseButton1 then p:SetAttribute('QAHit', Vector2.new(i.Position.X, i.Position.Y)) end
end) return 1""", "Client")
    w, h = map(float, studio.run(LP + "local v = workspace.CurrentCamera.ViewportSize return string.format('%d %d', v.X, v.Y)", "Client").split()[-2:])
    hit = tap(w / 2, h * 0.4)
    if hit:
        OFF[0], OFF[1] = w / 2 - hit[0], h * 0.4 - hit[1]
    print("a click lands", hit, "for", (w / 2, h * 0.4), flush=True)


def press(ring, key):
    """real clicks on the film's quick-time button once it is there, or the E key: a fast player's on a Mash, one at the right moment on a Ring"""
    at = re.search(r"QTE (\d+) (\d+)", studio.run(LP + f"""local t = os.clock()
while os.clock() - t < 20 do
  local g = p.PlayerGui:FindFirstChild('QteUI')
  if g and g.Enabled then
    task.wait({0.72 if ring else 0.1})
    local b = g.Button
    return string.format('QTE %d %d', b.AbsolutePosition.X + b.AbsoluteSize.X / 2, b.AbsolutePosition.Y + b.AbsoluteSize.Y / 2)
  end
  task.wait()
end
return 'none'""", "Client"))
    if not at:
        print("   no quick-time button", flush=True)
        return
    if key:
        hit = [{"action": "keyPress", "key_code": "E"}, {"action": "wait", "wait_time_ms": 60}]
        studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": hit * (1 if ring else 13)})
        return
    hit = [{"action": "mouseButtonClick", "mouse_button": "left"}, {"action": "wait", "wait_time_ms": 60}]
    studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": round(int(at[1]) + OFF[0]), "y": round(int(at[2]) + OFF[1])}] + hit * (1 if ring else 13)})


def click(holder, name):
    """a real left click on a button of the open window, once it is there and has stopped moving; holder "a|b" = the first that is there"""
    path = studio.run(LP + f"""local t, last = os.clock(), nil
while os.clock() - t < 8 do
  local scr = p.PlayerGui:FindFirstChild('Screens')
  local o = nil
  for n in ('{holder}'):gmatch('[^|]+') do o = o or scr and scr:FindFirstChild(n, true) end
  local g = o and ({'o' if not name else f"o:FindFirstChild('{name}', true)"})
  if g and g.AbsoluteSize.X > 4 then
    if last and (g.AbsolutePosition - last).Magnitude < 0.5 then
      local c = g.AbsolutePosition + g.AbsoluteSize / 2
      return string.format('PATH %.1f %.1f %s', c.X, c.Y, g:GetFullName())
    end
    last = g.AbsolutePosition
  end
  task.wait(0.25)
end
return 'PATH none'""", "Client").strip().splitlines()[-1][5:]
    if path == "none":
        print("   no button", holder, name, flush=True)
        return False
    x, y, path = path.split(" ", 2)
    hit = tap(float(x), float(y))
    print("   clicked", path.split(".PlayerGui.")[-1], f"at {x},{y}, it landed at", hit, flush=True)
    return True


def go_on():
    """one click that takes a landing on: the green button that saves the pet, the one that goes on (at his first pet there is only PUT IN PEN), or the middle of the picture"""
    at = last(LP + """local v = workspace.CurrentCamera.ViewportSize for _, n in { 'SavePet', 'Continue', 'PutInPen' } do local b = p.PlayerGui:FindFirstChild(n, true)
if b and b.AbsoluteSize.X > 4 and b.Parent.Visible then local m = b.AbsolutePosition + b.AbsoluteSize / 2 return string.format('AT %d %d', m.X, m.Y) end end return string.format('AT %d %d', v.X / 2, v.Y * 0.45)""").split()
    tap(int(at[-2]), int(at[-1]))


def film_start(clip):
    """the second of the clip in which the film begins: the black bars come in, he leaps, and clouds close the whole picture; the
    film starts under them, so it is the end of the evenest moment within a second and a half of the bars"""
    raw = subprocess.run([FFMPEG, "-loglevel", "error", "-i", str(clip), "-vf", "fps=20,scale=32:18,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8)
    f = f[: len(f) // 576 * 576].reshape(-1, 18, 32).astype(float)
    bar = f[:, 0].max(axis=1) < 12
    std = f[:, 2:16].std(axis=(1, 2))
    for i in range(1, len(f) - 32):
        if bar[i] and bar[i + 1] and not bar[i - 1]:
            k = low = i + 8 + int(std[i + 8:i + 30].argmin())
            while std[k + 1] < std[low] + 2:
                k += 1
            return (k + 1) / 20
    return None


def shot_sheet(clip, line, out, t0=None):
    """three frames of every shot side by side, from the lengths in the film's own line"""
    m = re.search(r"\[([\d. ]+)\]", line)
    t0 = film_start(clip) if t0 is None else t0
    if not m or t0 is None:
        print("no shot sheet:", line, t0)
        return
    t, cells = t0, []
    for n, d in enumerate(float(x) for x in m.group(1).split()):
        for k in (0.1, 0.5, 0.9):
            cells.append((n + 1, t + d * k))
        t += d
    ims = []
    for n, at in cells:
        raw = subprocess.run([FFMPEG, "-loglevel", "error", "-ss", f"{at:.3f}", "-i", str(clip), "-map", "0:v:0", "-frames:v", "1", "-vf", "scale=640:-2", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout
        im = Image.open(__import__("io").BytesIO(raw)).convert("RGB") if raw else Image.new("RGB", (640, 360))
        ImageDraw.Draw(im).text((6, 4), f"shot {n}  {at - t0:.2f} s", fill=(255, 255, 0))
        ims.append(im)
    w, h = ims[0].size
    for page in range(0, len(ims), 21):  # seven shots a page
        part = ims[page:page + 21]
        sheet = Image.new("RGB", (w * 3, h * ((len(part) + 2) // 3)))
        for i, im in enumerate(part):
            sheet.paste(im, (i % 3 * w, i // 3 * h))
        name = out.with_name(f"{out.stem}_{page // 21 + 1}.jpg")
        sheet.save(name, quality=82)
        print("shots", name, flush=True)


def speeds(f):
    """a .curve file -> {piece: [(second, how fast its fastest corner goes, how hard that speed changed since the frame before)]}
    and the seconds of the clicks and shot changes. Corners, so that a turn, a squash and a tilt of the lens count as motion too.
    A frame that spans a cut is left out for the lens, and a piece that goes round a whole turn in it"""
    was, out, clicks, shots, last = {}, {}, [], [], None
    for row in f.read_text(encoding="utf-8").split("\n"):
        t, _, shot, *rest = row.split(" ")
        t = float(t)
        cut, last = last not in (None, shot), shot
        if cut:
            shots.append(t)
        for x in rest:
            if x == "CLICK":
                clicks.append(t)
                continue
            name, v = x.split(":")
            v = [float(q) for q in v.split(",")]
            if name[0].isupper():  # a pop's piece: middle, size, turn, how clear it is
                if v[5] > 0.97:
                    was.pop(name, None)
                    continue
                a = np.radians(v[4])
                c = np.array([[v[0] + sx * v[2] / 2 * np.cos(a) - sy * v[3] / 2 * np.sin(a), v[1] + sx * v[2] / 2 * np.sin(a) + sy * v[3] / 2 * np.cos(a)] for sx in (-1, 1) for sy in (-1, 1)])
            else:  # a thing of the set: its place and three points on its axes, or for the lens what it looks at
                (cx, cy, cz), (sx, sy, sz) = np.cos(v[3:6]), np.sin(v[3:6])
                axes = np.array([[cy * cz + sy * sx * sz, -cy * sz + sy * sx * cz, sy * cx], [cx * sz, cx * cz, -sx], [-sy * cz + cy * sx * sz, sy * sz + cy * sx * cz, cy * cx]]).T
                c = np.array(v[:3]) + (np.vstack([0 * axes[0], -40 * axes[2]]) if name == "cam" else np.vstack([0 * axes[0], 4 * axes]))
            old = was.get(name)
            was[name] = (t, c, None)
            if old and t - old[0] < 0.05 and not (cut and name == "cam"):
                d = (c - old[1]) / (t - old[0])
                was[name] = (t, c, d)
                jolt = 0 if old[2] is None else np.linalg.norm(d - old[2], axis=1).max()
                out.setdefault(name, []).append((t, np.linalg.norm(d, axis=1).max(), jolt))
    return out, clicks, shots


def faults(rows):
    """what the eye sees as "one thing, then the next": (stops of 3 frames and more between two moves, frames in which more than half of the speed around them comes or goes at once)"""
    t, v, a = (np.array(x) for x in zip(*rows))
    stops, jolts, from_ = [], [], None
    for i in range(len(t)):
        near = v[np.abs(t - t[i]) < 0.3].max()
        if near > 0.05 * v.max() and v[i] < 0.03 * near:
            from_ = i if from_ is None else from_
            continue
        if from_ and i - from_ >= 3 and near > 0.05 * v.max():
            stops.append((t[from_ - 1], t[i - 1]))
        from_ = None
        if a[i] > 0.5 * near and a[i] > 0.12 * v.max():
            jolts.append(t[i])
    return stops, jolts


def speed_sheet(name):
    runs = [(tag, OUT / f"{tag}_{DEV}_{name}.curve") for tag in (opts.get("against"), TAG) if tag]
    runs = [(tag, *speeds(f)) for tag, f in runs if f.exists()]
    if not runs:
        return
    pieces = [p for p in ("Box", "Lid", "Bow", "Tile1", "Tile2", "Tile3", "Head", "box", "lid", "bow", "pet", "hammer", "hero", "cam") if any(p in r[1] for r in runs)]
    zero = [r[2][0] if r[2] else min(rows[0][0] for rows in r[1].values()) for r in runs]  # seconds count from the click, or from the first thing that is there
    end = max(max(rows[-1][0] for rows in r[1].values()) - z for r, z in zip(runs, zero))
    big, small = (ImageFont.truetype(f"C:/Windows/Fonts/{n}", s) for n, s in (("segoeuib.ttf", 26), ("segoeui.ttf", 20)))
    W, H, L, R = 1800, 210, 150, 30
    im = Image.new("RGB", (W, H * len(pieces) + 110), "#ffffff")
    d = ImageDraw.Draw(im)
    x = lambda t: L + (W - L - R) * t / end  # noqa: E731
    d.text((L, 10), f"{name}: how fast each piece moves, second by second", fill="#191919", font=big)
    for i, (tag, *_) in enumerate(runs):
        d.line([(L + 900 + 300 * i, 28), (L + 940 + 300 * i, 28)], fill="#257de0" if tag == TAG else "#a8a8a8", width=4)
        d.text((L + 950 + 300 * i, 14), "now" if tag == TAG and len(runs) > 1 else "before" if tag != TAG else tag, fill="#191919", font=small)
    for s in range(int(end) + 1):
        d.line([(x(s), 60), (x(s), 60 + H * len(pieces))], fill="#e8e8e8")
        d.text((x(s) - 6, 66 + H * len(pieces)), f"{s} s", fill="#666666", font=small)
    for k, p in enumerate(pieces):
        y0 = 60 + H * (k + 1) - 14
        top = max(np.percentile([q[1] for q in r[1][p]], 99.5) for r in runs if p in r[1]) or 1
        d.line([(L, y0), (W - R, y0)], fill="#c8c8c8")
        d.text((12, y0 - H / 2 - 14), p, fill="#191919", font=big)
        for (tag, got, _, shots), z in zip(runs, zero):
            rows = got.get(p, [])
            part = []
            for i, q in enumerate(rows):
                if i and q[0] - rows[i - 1][0] > 0.05:
                    d.line(part, fill="#257de0" if tag == TAG else "#a8a8a8", width=4 if tag == TAG else 3, joint="curve")
                    part = []
                part.append((x(q[0] - z), y0 - (H - 40) * min(q[1] / top, 1.08)))
            if len(part) > 1:
                d.line(part, fill="#257de0" if tag == TAG else "#a8a8a8", width=4 if tag == TAG else 3, joint="curve")
            if rows:
                stops, jolts = faults(rows)
                print(f"   {tag} {name} {p}: fastest {max(q[1] for q in rows):.1f}; stands still between two moves {len(stops)}x", " ".join(f"{a - z:.2f}-{b - z:.2f}" for a, b in stops),
                      f"; jolts {len(jolts)}x", " ".join(f"{t - z:.2f}" for t in jolts[:24]), "; cuts" if p == "cam" else "", " ".join(f"{t - z:.2f}" for t in shots) if p == "cam" else "", flush=True)
    out = OUT / f"{TAG}_{DEV}_{name}_speed.png"
    im.save(out)
    print("speeds", out, flush=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if FILM:
        studio_win.run("show")
    label, dev, w, h = [d for d in ui_sweep.DEVICES if d[0] == DEV][0]
    print("device", ui_sweep.set_device(dev, w, h, "Edit").strip()[-14:])
    if studio.playing():
        raise SystemExit("Studio is in Play: someone is playtesting")
    seed(True)
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
    report = {"tag": TAG, "dev": DEV, "cases": {}}
    sheets = []  # cut after Play has stopped: others wait for Studio
    try:
        for _ in range(30):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(2)
        # in the hub, no other film or tour running
        for _ in range(60):
            st = studio.run(LP + "return tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p:GetAttribute('IntroPending')) "
                            ".. '|' .. tostring(p:GetAttribute('CineState'))", "Client").strip().splitlines()[-1:]
            if st and st[0].startswith("Hub|") and "|true" not in st[0]:
                print("hub", st[0], flush=True)
                break
            time.sleep(3)
        time.sleep(3)
        # off the launch pad, into the open plaza (ui_shots does the same)
        studio.run("local p = game:GetService('Players'):GetPlayers()[1] p.Character:PivotTo(CFrame.new(60, 6, -60)) return 1", "Server")
        time.sleep(2)
        if any(c in REAL or c[-2:] in ("_t", "_e", "_x") for c in want):
            aim()
        for name in want:
            case = re.sub("_[tex]$", "", name)
            q = json.dumps(CASES.get(case))
            filming = FILM and not case.endswith("_d")
            # a repeat within seconds plays the brief form, except for a real trigger, which follows the game's own rule
            studio.run(LP + f"p:SetAttribute('QACineFresh', {'nil' if case in REAL else 'true'}) p:SetAttribute('QAQteLast', nil) return 1", "Client")
            around = set(last(AROUND)[7:].split("|"))
            if case in REAL:
                print("  ", last(RECORD, "Server"), flush=True)
                if case.startswith("real_wings"):  # the server sells wings only at the shop
                    studio.run("local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig) local p = game:GetService('Players'):GetPlayers()[1] local s = W.Hub.WingShop "
                               "s = if typeof(s) == 'CFrame' then s.Position else s p.Character:PivotTo(CFrame.new(s.X * 0.8, 6, s.Z + 9)) return 1", "Server")
                    time.sleep(1)
                studio.run(LP + f"p:SetAttribute('QAOpenScreen', '') task.wait(0.3) p:SetAttribute('QAOpenScreen', '{REAL[case][0]}') return 1", "Client")
                time.sleep(2)
            if filming:
                review_play.front()
                studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            t0 = time.time()
            if case.endswith("_r"):
                studio.run(LP + "p:SetAttribute('QAReduced', true) return 1", "Client")
            studio.run(PERF, "Client")
            if "trace" in args:
                studio.run(TRACE, "Client")
                studio.run(CURVE, "Client")
            studio.run(LP + "p:SetAttribute('QACineMarks', '') p:SetAttribute('QAFilm', '') p:SetAttribute('QACine', '') task.wait(0.2) "
                       + ("" if case in REAL else f"p:SetAttribute('QACine', {q!r}) ") + "return 1", "Client")
            for b in REAL.get(case, (0, []))[1]:
                click(*b)
            began, skipped, pressed = False, False, False
            while time.time() - t0 < 120:
                s = studio.run(LP + "return '<' .. tostring(p:GetAttribute('CineState')) .. '>'", "Client")
                on = "<>" not in s and "<nil>" not in s
                if on and not began:
                    began, t1 = True, time.time()
                elif began and not on or not began and time.time() - t0 > 12:
                    break
                if began and not pressed:
                    pressed = True
                    if case in REAL:
                        print("   the film starts:", last(RECORD, "Server"), flush=True)
                    if name != case:
                        press("merge" in case or "colossal" in case, name.endswith("_e"))
                        print("   pressed:", last(LP + "for i = 1, 60 do if p:GetAttribute('QAQteLast') then break end task.wait(0.1) end return tostring(p:GetAttribute('QAQteLast')) .. ', film ' .. tostring(p:GetAttribute('CineState'))"), flush=True)
                        time.sleep(0.9)
                if began and not skipped and (name.endswith("_x") or case.endswith("_k") and time.time() - t1 > (0 if case.startswith("pop") else 3)):
                    skipped = True
                    x, y = studio.run(LP + "local v = workspace.CurrentCamera.ViewportSize return string.format('%d %d', v.X / 2, v.Y * 0.4)", "Client").split()[-2:]
                    studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": int(x), "y": int(y)},
                                                                                             {"action": "mouseButtonClick", "mouse_button": "left"}]})
                time.sleep(0.4)
            raw = studio.run(LP + "task.wait(0.4) p:SetAttribute('QAReduced', nil) "
                             "local cam = workspace.CurrentCamera local h = p.Character and p.Character:FindFirstChildOfClass('Humanoid') "
                             "local r = p.Character and p.Character:FindFirstChild('HumanoidRootPart') local L = game:GetService('Lighting') "
                             "local rv = workspace:FindFirstChild('PetVisuals') and workspace.PetVisuals:FindFirstChild('Reveal') "
                             "local sky = L:FindFirstChildOfClass('Sky') local wings = p.Character and p.Character:FindFirstChild('ConstellationWings') "
                             "return string.format('film=[%s] fxpeak=%s marks=%s cam=%s walk=%s reveal=%d sky=%s clock=%.1f wings=%s held=%s at=%s', tostring(p:GetAttribute('QAFilm')), tostring(p:GetAttribute('QAFxPeak')), tostring(p:GetAttribute('QACineMarks')), "
                             "tostring(cam.CameraType), tostring(h and h.WalkSpeed), rv and #rv:GetChildren() or -1, tostring(sky and sky.Name), L.ClockTime, tostring(wings ~= nil), tostring(p.Character and p.Character:FindFirstChild('ConstellationWingsHeld') ~= nil), tostring(r and r.Position))",
                             "Client").strip().splitlines()[-1]
            raw = f"began={began} " + raw
            now = set(last(AROUND)[7:].split("|"))
            print("   quick-time:", last(LP + "return tostring(p:GetAttribute('QAQteLast'))"), "; left behind:", sorted(now - around) or "nothing", "; gone:", sorted(around - now) or "nothing", flush=True)
            if case in REAL:
                print("   after it:", last(RECORD, "Server"), flush=True)
            perf = studio.run(LP + "p:SetAttribute('QAPerf', 'end') task.wait(0.3) return 'PERF ' .. tostring(p:GetAttribute('QAPerf'))", "Client").strip().splitlines()[-1]
            if "trace" in args:
                print(studio.run(LP + "p:SetAttribute('QATrace', 'end') task.wait(0.3) return p:GetAttribute('QATrace')", "Client"), flush=True)
                n = int(last(LP + "p:SetAttribute('QACurve', 'end') task.wait(0.5) return p:GetAttribute('QACurve')"))
                parts = [re.search(r"<<(.*)>>", studio.run(LP + f"local s = p:GetAttribute('QACurve{i}') p:SetAttribute('QACurve{i}', nil) return '<<' .. s .. '>>'", "Client"), re.S)[1] for i in range(1, n + 1)]
                (OUT / f"{TAG}_{DEV}_{name}.curve").write_text("".join(parts), encoding="utf-8")
            if case in REAL:
                studio.run(LP + "p:SetAttribute('QAOpenScreen', '') return 1", "Client")
            secs = round(time.time() - t0, 1)
            print(name, secs, "s;", raw, flush=True)
            if case.endswith("_d") or case in REAL:
                print("  ", perf[:2600], flush=True)
            report["cases"][name] = {"seconds": secs, "state": raw, "perf": perf}
            if filming:
                r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
                m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
                if not m:
                    print("NO VIDEO", r[-300:])
                else:
                    clip = OUT / f"{TAG}_{DEV}_{name}.mp4"
                    shutil.copyfile(m.group(1).replace("\\\\", "\\"), clip)
                    sheet = OUT / f"{TAG}_{DEV}_{name}.jpg"
                    line = re.search(r"film=\[(.*?\].*?)\] fxpeak", raw)
                    sheets.append((clip, line and line.group(1), sheet))
            time.sleep(1.5)
        con = studio.call("get_console_output", {})
        rows = [x for x in con.splitlines() if x.strip()]
        for i, x in enumerate(rows):  # a stack trace says nothing without the line above it; traces of tool commands (another helper's side lane) are not the game's
            if x.strip() == "Stack Begin":
                tool = "AssistantCommand" in " ".join(rows[i + 1:i + 2])
                rows[i] = "" if tool else "Stack Begin: " + rows[i - 1]
        errs = [x for x in rows if re.search(r"error|Stack Begin|attempt to|unknown sound|\[Cinematics\]", x, re.I) and "TeamCreate" not in x and "QACine" not in x]
        errs = [re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x) for x in errs]
        report["errors"] = errs[-20:]
        print("errors", len(errs), errs[-8:])
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
        (OUT / f"{TAG}.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
        time.sleep(2)
        seed(False)
        print("device", studio.run('local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("hd_1080") '
                                   'task.wait(1) return tostring(s:GetResolutionAsync())', "Edit").strip()[-12:])
    (OUT / f"{TAG}_todo.json").write_text(json.dumps([[str(a), b, str(c)] for a, b, c in sheets]), encoding="utf-8")


def cut():
    """the sheets of the last run of <tag>; needs no Studio, so it can run outside the lock"""
    for clip, line, sheet in json.loads((OUT / f"{TAG}_todo.json").read_text(encoding="utf-8")):
        if line:
            shot_sheet(pathlib.Path(clip), line, pathlib.Path(sheet))
        else:
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", clip, "-vf", f"tpad=stop_mode=clone:stop_duration=30,fps={1 / STEP:.4f},scale=480:-2,tile=5x5",
                            "-frames:v", "1", "-q:v", "4", sheet], check=False)
            print("sheet", sheet, flush=True)
    for name in want:
        speed_sheet(name)


if __name__ == "__main__":
    if "cut" in args[1:]:
        cut()
    else:
        main()
        if "nocut" not in args[1:]:
            cut()
