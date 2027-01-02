"""A new pet from its film to the pen, in the running game with the real server and real clicks (owner, 1 January 2027: "Add a confirmation button for choosing the
pet", "add a button whenever you gain a new pet to immediately equip it ... when its maxed it just says oen is full", "make it so that the final rng number reveal isnt
skippable"). Starts and stops Play itself, one or two minutes a case.
    python tools/studio_lock.py <name> -- python tools/new_pet_test.py <case[,case ...]> [pc_16x9 | phone_20x9] [out=<folder>] [pet=LightningGriffin:Huge:Golden] [fast]
land     a flight of four seconds, the fall, the pick: a click chooses, another one changes the choice, nothing is sent before the green button; a click skips the
         film to the count; three clicks in the count do not shorten it; PUT IN PEN puts that very pet there
full     the same with a full pen: "PEN IS FULL", a click on it changes nothing, CONTINUE goes home
keys     the same with the keyboard alone: arrow, Return, Return; Return at the two buttons
all      Save All 3: the chosen one first, then the row of three, then the button for all of them
first    a brand-new player: no save, his very first flight and landing by themselves, then as land (alone, not beside other cases)
two      a save that picks two (MultiPetTier 2): no button before the second one is chosen, "SAVE THESE 2", both counted, both into the pen
callback one is saved, CONTINUE, then a real receipt calls the other two back (one of them rare for the section; without such a one it would be kept for the next landing)
rungs    the reveal goes by the pet's rung in the section it was caught in (owner, 2027-01-02): landings in sections 3 and 16 with three pets of one rung each, how long
         from the pick to the buttons, how long the count, and CALL THEM BACK! only after the rare ones; bought after a low one it is kept for the next landing.
         only=mid1,mid3,mid8,mid16,rare3,low16,low3 some of them (default low16,low3)
brief    the gifts with "Skip Pet Reveals" on: the pets' cards in the hub, the buttons under them (with it, and with the word fast, `land` shows that
         neither that setting nor Faster Films shortens the count)
egg      a Winter Egg (a real receipt), egg3 and egg10 more of them, owl a Frost Owl out of it    gift  the playtime gifts with their pets    daily  day 2's pet    bundle  the Release Bundle's    merge  three Sky Chicks
         frozen, mammoth  Frostfall's frozen pet and Frost Mammoth, for Snowflakes    airship  three crates with a pet in each: the button beside DONE
numbers  the count alone, from 1 in 5 to thousands of millions of millions, through RevealFilm's Studio seam (no pet is given): a click skips to it, three clicks
         in it change nothing; pictures at its last stop and with the whole number
last     the last pictures (RevealWorlds/LastPictures) after a click has skipped to them, of the pet of pet=: in the count, and at the end with its size
         (pics=2,6 only those, the word whole: nobody clicks)
place    where he stands in the last picture of every reveal world: wholly in it, on his feet, clear of the pet, turned to it. only=Rare,Mythic those worlds,
         pics=1,2,6, sizes=Normal,Colossal; a picture of each that fails, or of all with the word all
Pictures: <out>/<case>_<device>_<n>_<what>.png (default qa/new_pet)."""
import json, os, pathlib, re, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
ARGS = [a for a in sys.argv[1:] if "=" not in a]
OPTS = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
CASES, WHERE = ARGS[0].split(","), next((a for a in ARGS[1:] if a[:2] in ("pc", "ph", "ip")), "pc_16x9")
OUT = pathlib.Path(OPTS.get("out", ROOT / "qa" / "new_pet"))
sys.argv = [sys.argv[0], str(OUT)]  # egg_test, cine_clip and pick_probe read theirs from it
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402
from egg_test import client, server  # noqa: E402
from pick_probe import WAIT  # noqa: E402

CASE = CASES[0]
PET = OPTS.get("pet", "LightningGriffin:Huge:Golden")
bad, shots = 0, 0
# which pet stands on which throne, by where they are in the picture
WHO = """local o, cam = {}, workspace.CurrentCamera
for _, m in workspace:GetDescendants() do if m:IsA('Model') and m:GetAttribute('SpeciesId') and (m:GetPivot().Position - cam.CFrame.Position).Magnitude < 90 then
local q = cam:WorldToViewportPoint(m:GetPivot().Position) table.insert(o, { q.X, m:GetAttribute('SpeciesId') }) end end
table.sort(o, function(a, b) return a[1] < b[1] end) local s = 'WHO' for _, e in o do s ..= ' ' .. e[2] end return s"""
# the number of the count as it is drawn, when it began and when it changed last; a long breath of it = a stop
WATCH = """task.spawn(function()
  local first, last, was = 0, 0, ''
  while true do
    task.wait()
    local best = ''
    for _, d in p.PlayerGui:GetDescendants() do
      if d.Name == 'Word' and d:IsA('TextLabel') and d.Text == '1 in' and d.Parent:FindFirstChild('Place1') and d.Parent.AbsoluteSize.X > 4 and d.TextTransparency < 0.9 then
        local s = '' for k = 1, 40 do local l = d.Parent:FindFirstChild('Place' .. k) if l then s ..= l.Text end end
        local up, seen = d.Parent, true while up and up:IsA('GuiObject') do seen = seen and up.Visible up = up.Parent end
        if seen then best = s end
      end
    end
    if best ~= was then
      if best == '1' then first = os.clock() end
      if best ~= '' then last = os.clock() p:SetAttribute('QACount', string.format('%s in %.2f s', best, last - first)) end
      was = best
    end
  end
end) return 1"""
PEN = """local o = {} for _, plot in workspace.Plots:GetChildren() do if plot:GetAttribute('OwnerUserId') == game:GetService('Players'):GetPlayers()[1].UserId then
for k = 1, 10 do local q = plot:FindFirstChild('Pedestal_' .. k) if q and q:GetAttribute('PetSpecies') ~= '' then table.insert(o, q:GetAttribute('PetSpecies')) end end end end
table.sort(o) return 'PEN[' .. table.concat(o, ',') .. ']'"""

# seconds from his pick to the two buttons, in QAToButtons
TIMER = """task.spawn(function()
  local from = nil
  while true do
    task.wait()
    local b = p.PlayerGui:FindFirstChild('PenOffer')
    b = b and b:FindFirstChild('Continue', true)
    if not string.find(tostring(p:GetAttribute('QARevealMarks')), ' choiceSend=', 1, true) then from = nil
    elseif from == nil then from = os.clock() p:SetAttribute('QAToButtons', nil)
    elseif from and b and b.AbsoluteSize.X > 4 then p:SetAttribute('QAToButtons', os.clock() - from) from = false end
  end
end) return 1"""
# how deep he stands in a pet: his head, trunk and limbs against the pets' solid parts, each a box with the corners cut off (0.8 of its size); studs, 0 = clear
CLIP = """local me = workspace:FindFirstChild('FilmHero', true) or workspace:FindFirstChild('RevealDouble', true)
if not me then return 'CLIP nobody' end
local his = {} for _, d in me:GetChildren() do if d:IsA('BasePart') and d.Name ~= 'HumanoidRootPart' and d.Transparency < 1 then table.insert(his, d) end end
local function deep(a, b) -- two turned boxes: the least way out of each other, or 0
  local A, B, sa, sb = a.CFrame, b.CFrame, a.Size * 0.4, b.Size * 0.4
  local ax, bx = { A.RightVector, A.UpVector, A.LookVector }, { B.RightVector, B.UpVector, B.LookVector }
  local t, least = B.Position - A.Position, math.huge
  local all = { ax[1], ax[2], ax[3], bx[1], bx[2], bx[3] }
  for i = 1, 3 do for j = 1, 3 do local c = ax[i]:Cross(bx[j]) if c.Magnitude > 0.05 then table.insert(all, c.Unit) end end end
  for _, n in all do
    local ra = sa.X * math.abs(n:Dot(ax[1])) + sa.Y * math.abs(n:Dot(ax[2])) + sa.Z * math.abs(n:Dot(ax[3]))
    local rb = sb.X * math.abs(n:Dot(bx[1])) + sb.Y * math.abs(n:Dot(bx[2])) + sb.Z * math.abs(n:Dot(bx[3]))
    local gap = ra + rb - math.abs(t:Dot(n))
    if gap <= 0 then return 0 end
    least = math.min(least, gap)
  end
  return least
end
local worst, what, n = 0, '-', 0
for _, body in workspace:GetDescendants() do
  if (body.Name == 'Body' or body.Name == 'Torso') and body:IsA('BasePart') and not body:IsDescendantOf(me) and body:FindFirstAncestorWhichIsA('Model') and body:FindFirstAncestorWhichIsA('Model'):FindFirstChild('Root') and (body.Position - me.Head.Position).Magnitude < 90 then
    local m = body:FindFirstAncestorWhichIsA('Model')
    n += 1
    for _, q in m:GetDescendants() do
      if q:IsA('BasePart') and q.Transparency < 1 and q.LocalTransparencyModifier < 1 and not string.find(q.Name, 'Glow') then
        for _, h in his do local d = deep(h, q) if d > worst then worst, what = d, h.Name .. ' in ' .. m.Name .. '.' .. q.Name end end
      end
    end
  end
end
return string.format('CLIP %.2f %s of %d pets', worst, what, n)"""


# the same picture in numbers: his box in the picture (0 .. 1), his soles over the ground, the free way from him to the pet and its width, degrees between his eyes and it
PLACE = """local me = workspace:FindFirstChild('RevealDouble', true) or workspace:FindFirstChild('FilmHero', true)
local cam = workspace.CurrentCamera
if not me then return 'PLACE nobody' end
local function corners(d, n, f)
  for i = 0, n do for j = 0, n do for k = 0, n do f(d.CFrame * (d.Size * Vector3.new(i / n - 0.5, j / n - 0.5, k / n - 0.5))) end end end
end
local lo, hi, a, b = Vector3.new(1e6, 1e6, 1e6), Vector3.new(-1e6, -1e6, -1e6), Vector2.new(9, 9), Vector2.new(-9, -9)
for _, d in me:GetDescendants() do
  if d:IsA('BasePart') and d.Transparency < 0.9 and d.Name ~= 'HumanoidRootPart' and not d:FindFirstAncestor('ConstellationWings') and math.max(d.Size.X, d.Size.Y, d.Size.Z) < 4 then
    corners(d, 1, function(v)
      if d.Parent == me then lo, hi = lo:Min(v), hi:Max(v) end
      local q = cam:WorldToViewportPoint(v) local u = Vector2.new(q.X / cam.ViewportSize.X, q.Y / cam.ViewportSize.Y)
      a, b = a:Min(u), b:Max(u)
    end)
  end
end
local mid, pet, far = (lo + hi) / 2, nil, 600
for _, m in workspace:GetDescendants() do
  if m:IsA('Model') and m:GetAttribute('SpeciesId') and not m:IsDescendantOf(me) then
    local body = m:FindFirstChild('Body') or m:FindFirstChild('Head')
    local box = body and m:GetBoundingBox()
    if body and body.LocalTransparencyModifier < 0.9 and (box.Position - mid).Magnitude < far then pet, far = m, (box.Position - mid).Magnitude end
  end
end
if not pet then return 'PLACE no pet' end
local gap, p0, p1, c = 99, Vector3.new(1e6, 1e6, 1e6), Vector3.new(-1e6, -1e6, -1e6), Vector3.zero
for _, d in pet:GetDescendants() do
  if d:IsA('BasePart') and d.Transparency < 0.9 and not string.find(d.Name, 'Blob') then
    corners(d, 3, function(v)
      p0, p1 = p0:Min(v), p1:Max(v)
      if v.Y > lo.Y - 1 and v.Y < hi.Y + 1 then
        gap = math.min(gap, Vector2.new(math.max(lo.X - v.X, v.X - hi.X, 0), math.max(lo.Z - v.Z, v.Z - hi.Z, 0)).Magnitude)
      end
    end)
  end
end
local way, face = (p0 + p1) / 2 - me.Head.Position, me.Head.CFrame.LookVector
local flat, hid = Vector3.new(1, 0, 1), 0
for _, d in game:GetService('Players').LocalPlayer.PlayerGui:GetDescendants() do  -- what of him the card and its picture hide
  if d.Name == 'Pet' and d:IsA('GuiObject') and d.Parent:FindFirstChild('Plate') and d.AbsoluteSize.X > 20 and d.Parent.Parent.Visible then
    for _, r in { d, d.Parent.Plate } do
      local at, size = (r.AbsolutePosition + game:GetService('GuiService'):GetGuiInset()) / cam.ViewportSize, r.AbsoluteSize / cam.ViewportSize
      if r == d then at, size = at + size * 0.15, size * 0.7 end
      local w, h = math.min(b.X, at.X + size.X) - math.max(a.X, at.X), math.min(b.Y, at.Y + size.Y) - math.max(a.Y, at.Y)
      if w > 0 and h > 0 then hid = math.max(hid, w * h / ((b.X - a.X) * (b.Y - a.Y))) end
    end
  end
end
return string.format('PLACE %.2f %.2f %.2f %.2f %.2f %.1f %.1f %.0f %.2f', a.X, b.X, a.Y, b.Y, lo.Y - 3000, gap, math.max(p1.X - p0.X, p1.Z - p0.Z), math.deg(math.acos(math.clamp(((way * flat).Unit):Dot((face * flat).Unit), -1, 1))), hid)"""


def say(what, ok, more=""):
    global bad
    bad += not ok
    print("PASS" if ok else "FAIL", what, "|", more, flush=True)


def shot(name):
    global shots
    shots += 1
    os.environ["STUDIO_SHOT"] = str(OUT / f"{CASE}_{WHERE.split('_')[0]}_{shots}_{name}.png")
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def attr(name):
    return client(f"return '<' .. tostring(p:GetAttribute('{name}')) .. '>'").split("<")[-1].split(">")[0]


def marks():
    return " " + attr("QARevealMarks")


def until(fn, seconds):
    t0 = time.time()
    while time.time() - t0 < seconds:
        got = fn()
        if got:
            return got
        time.sleep(0.15)
    return None


def at(path):
    """the middle of a button and what it says, by its name under PlayerGui"""
    m = re.search(r"AT (-?\d+) (-?\d+) (.*)", client(f"local b = p.PlayerGui for n in string.gmatch('{path}', '[^/]+') do b = b and b:FindFirstChild(n, true) end if not b or b.AbsoluteSize.X < 4 then return 'gone' end "
                                                   "local m, l = b.AbsolutePosition + b.AbsoluteSize / 2, b:FindFirstChild('Label') return string.format('AT %d %d %s', m.X, m.Y, l and l.Text or '')"))
    return m and (int(m[1]), int(m[2]), m[3].strip().upper())


def press(path, what, wait=0.0):
    b = until(lambda: at(path), 12)
    say(f"{what} is there", b is not None, b and b[2])
    if b:
        time.sleep(wait)
        C.tap(b[0], b[1])
    return b


def middle():
    w, h = map(int, client("local v = workspace.CurrentCamera.ViewportSize return string.format('%d %d', v.X / 2, v.Y * 0.35)").split()[-2:])
    C.tap(w, h)


def key(*names):
    studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": n} for n in names]})


def pen():
    return [x for x in re.search(r"PEN\[(.*?)\]", server(PEN))[1].split(",") if x]


def count(before):
    """the count runs: is it whole though he clicks?"""
    began = until(lambda: attr("QACount") != before and attr("QACount"), 75)
    if not began:
        say("the number counts", False)
        return
    time.sleep(0.5)
    if CASE in ("land", "full"):
        for _ in range(3):
            middle()
            time.sleep(0.25)
    shot("count")
    last = None
    while last != (last := attr("QACount")):
        time.sleep(1.8)  # longer than any of its stops
    n, secs = last.split(" in ")
    plans = list(map(float, re.search(r"SECS ([\d. ]+)", client(f"local L = require(game:GetService('ReplicatedStorage').Shared.LuckMath) return 'SECS ' .. L.CountSeconds({n.replace(',', '')}, 1) .. ' ' .. L.CountSeconds({n.replace(',', '')}, 2) .. ' ' .. L.CountSeconds({n.replace(',', '')}, 3)"))[1].split()))
    want = min(plans, key=lambda x: abs(x - float(secs.split()[0])))  # (which of the three he gets is a draw: the case rungs looks at each rung)
    say("the number counts through, whatever he clicks", abs(float(secs.split()[0]) - want) < 0.35, f"1 in {last}, planned {want:.2f} s")


def buttons(full=False, name="put in pen"):
    was = pen()
    b = until(lambda: at("PenOffer/PutInPen"), 30)
    if not b:
        return say("PUT IN PEN is there", False)
    time.sleep(0.6)
    shot("buttons")
    clip = client(CLIP)
    print("     he and the pet:", clip.strip()[-90:], flush=True)
    say("the button says", b[2] == "PEN IS FULL" if full else b[2].startswith("PUT"), b[2])
    if CASE == "keys":
        key("Return")
    else:
        C.tap(b[0], b[1])
    time.sleep(0.45)
    shot("pressed")
    now = until(lambda: (lambda q: q if q != was else None)(pen()), 2 if full else 4) or was
    say("nothing leaves the pen" if full else "the pet stands in the pen", now == was if full else len(now) > len(was) and all(now.count(x) >= was.count(x) for x in was), f"{was} -> {now}")
    if full:
        press("PenOffer/Continue", "CONTINUE")
    say("the buttons are gone", until(lambda: not at("PenOffer/PutInPen"), 6) is not None)


def landing():
    if CASE != "first":  # (his very first three are the game's own)
        three = "StormDragon,TempestRhino,TeslaEel" if CASE == "callback" else f"{PET},SkyChick,CloudPuppy"  # only what is rare for the section can be called back
        server(f"game:GetService('ServerStorage'):SetAttribute('TestRoll', '{three}') return 1")
    if CASE == "full":
        client("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('PutInPen', { Uids = { 'p1', 'p2', 'p3', 'p4', 'p5', 'p6' } }) return 1")
        time.sleep(1)
        print("the pen:", pen(), flush=True)
    if CASE == "first":  # his first flight comes by itself
        for _ in range(4):
            pos = client(WAIT)
            if "none" not in pos:
                break
    else:
        client("p:SetAttribute('QARevealMarks', '') return 1")
        server("local S = game:GetService('ServerStorage') S:SetAttribute('TestRun', if S:GetAttribute('TestRun') == '2001:150:4' then '2001:151:4' else '2001:150:4') return 1")  # (the same words twice are no new run)
        pos = client(WAIT)
    if CASE == "first":
        C.aim()
    bar = int(re.search(r"bar (\d+)", pos)[1])
    hit = {int(a): (int(x), int(y) - bar) for a, x, y in re.findall(r"(\d):(-?\d+):(-?\d+)", pos)}
    print("the three:", hit, flush=True)
    shot("pick")
    before = attr("QACount")
    if CASE == "keys":
        key("Left")
        time.sleep(0.4)
        key("Left")
        time.sleep(0.4)
        key("Return")
        time.sleep(0.8)
        say("the keys choose, nothing is sent", " picked1=" in marks() and " choiceSend=" not in marks(), marks()[-90:])
        shot("chosen")
        key("Return")
    else:
        C.tap(*hit[3])
        time.sleep(0.8)
        say("a click chooses, nothing is sent", " picked3=" in marks() and " choiceSend=" not in marks(), marks()[-90:])
        shot("chosen_right")
        if CASE == "two":
            say("no button before the second one", at("RescueUI/SavePet") is None)
        elif CASE == "land":  # the three stay where they are now: the same picture ten seconds later
            was = client(WHO)
            time.sleep(7)
            say("nobody changes places while one is chosen", client(WHO) == was, was.strip()[-60:])
        C.tap(*hit[1])
        time.sleep(1)
        say("the second one" if CASE == "two" else "another click changes the choice", " picked1=" in marks() and " choiceSend=" not in marks(), marks()[-90:])
        shot("chosen_left")
        press("RescueUI/SavePet", "the green button")
    say("the button confirms", until(lambda: " choiceSend=" in marks(), 3) is not None)
    if CASE in ("land", "full", "callback", "two"):
        time.sleep(4)
        middle()  # skips the film
    count(before)
    if CASE in ("all", "two"):
        row = until(lambda: client("local g = p.PlayerGui:FindFirstChild('AllOfThem') local n = 0 for _, c in g and g:GetChildren() or {} do n += c.Visible and 1 or 0 end return 'CARDS ' .. n").strip().endswith("3" if CASE == "all" else "2"), 40)
        say("all of them stand there with their cards", row is not None)
        time.sleep(2)
        shot("row")
    if CASE == "callback":
        press("PenOffer/Continue", "CONTINUE", 0.6)
        until(lambda: " stick=" in marks(), 20)
        server(f"game:GetService('ServerStorage'):SetAttribute('TestReceipt', 'SaveAllThree:t{int(time.time())}') return 1")
        say("they come back in a film", until(lambda: attr("CineState") == "CallBack", 15) is not None, attr("CineState"))
        time.sleep(5)
        middle()
        buttons()
        return say("the film is over", until(lambda: attr("CineState") in ("nil", ""), 15) is not None)
    buttons(full=CASE == "full")
    say("he is home", until(lambda: attr("ActiveState") == "Hub" and " stick=" in marks(), 15) is not None, marks()[-200:])
    print("     films since:", client("return tostring(p:GetAttribute('FilmName')) .. ' / ' .. tostring(p:GetAttribute('FilmLog'))")[-200:], flush=True)


LISTEN = """game:GetService('ReplicatedStorage').Remotes.ProfileSnapshot.OnClientEvent:Connect(function(s)
if type(s) == 'table' and s.SaveAllCredits then p:SetAttribute('T3Credits', s.SaveAllCredits) end end) return 1"""
# by rung and section: where the flight begins, the three pets, seconds the count may take, seconds from the pick to the buttons at most
RUNGS = {"mid1": (150, "CloudPuppy,CloudPuppy,CloudPuppy", 3, 5, 12), "mid8": (7450, "SnowPenguin,FrostYeti,SnowPenguin", 3, 5, 20), "low3": (2001, "ThunderOwl,SparkWolf,StaticHedgehog", 2, 3, 6), "low16": (27000, "DaybreakSunfish,EarthdiverBeaver,LoomSpider", 2, 3, 6), "mid3": (2001, "LightningGriffin,LightningGriffin,LightningGriffin", 3, 5, 16),
         "mid16": (27000, "DawnFalcon,StarhopKangaroo,SunbaskIguana", 3, 5, 20), "rare3": (2001, "StormDragon,TempestRhino,TeslaEel", 4.9, 10, 60)}


def rungs():
    for name in OPTS.get("only", "low16,low3").split(","):
        start, pets, least, most, whole = RUNGS[name]
        until(lambda: attr("ActiveState") == "Hub" and attr("CineState") in ("nil", "") and attr("FilmShot") == "nil", 25)
        server(f"game:GetService('ServerStorage'):SetAttribute('TestRoll', '{pets}') return 1")
        client("p:SetAttribute('QARevealMarks', '') return 1")
        server(f"local S = game:GetService('ServerStorage') S:SetAttribute('TestRun', '') S:SetAttribute('TestRun', '{start}:150:3') return 1")
        pos = client(WAIT)
        bar = int(re.search(r"bar (\d+)", pos)[1])
        hit = {int(a): (int(x), int(y) - bar) for a, x, y in re.findall(r"(\d):(-?\d+):(-?\d+)", pos)}
        before = attr("QACount")
        C.tap(*hit[1])
        time.sleep(0.6)
        press("RescueUI/SavePet", f"{name}: the green button")
        for k in range(8 if name[:3] == "low" else 0):  # the generic film in pictures
            shot(f"{name}_{k}")
        until(lambda: attr("QACount") != before, 60)
        secs = until(lambda: attr("QAToButtons") not in ("nil", "") and attr("QAToButtons"), 70)
        number, counted = attr("QACount").split(" in ")
        say(f"{name}: the count", least - 0.1 <= float(counted.split()[0]) <= most + 0.3, attr("QACount"))
        say(f"{name}: from the pick to the buttons", secs and float(secs) <= whole, f"{float(secs or 0):.2f} s, {whole} at most")
        shot(f"{name}_end")
        press("PenOffer/Continue", "CONTINUE", 0.5)
        until(lambda: " stick=" in marks(), 15)
        offered = until(lambda: attr("CallBack") == "true", 5) is not None
        say(f"{name}: CALL THEM BACK! only for a rare one", offered == (name[:4] == "rare"), "offered" if offered else "not offered")
        if offered:
            shot(f"{name}_back")
    if name[:3] == "low":
        client(LISTEN)
        server(f"game:GetService('ServerStorage'):SetAttribute('TestReceipt', 'SaveAllThree:t{int(time.time())}') return 1")
        say("bought now it is kept for the next landing", until(lambda: attr("T3Credits") == "1", 8) is not None and attr("CineState") in ("nil", ""), attr("T3Credits"))
    print("\n".join(x[-330:] for x in client("local o = {} for _, m in game:GetService('LogService'):GetLogHistory() do if string.find(m.message, '[RevealFilm]', 1, true) then table.insert(o, string.sub(m.message, 1, 150)) end end return table.concat(o, ' ## ')").split(" ## ")), flush=True)


def film():
    """a pet that comes in the hub"""
    before, pets = attr("QACount"), None
    if CASE in ("egg", "egg3", "egg10", "bundle"):
        what = {"egg": "WinterEgg1", "egg3": "WinterEgg3", "egg10": "WinterEgg10", "bundle": "ReleaseBundle"}[CASE]
        server(f"game:GetService('ServerStorage'):SetAttribute('TestReceipt', '{what}:t{int(time.time())}') return 1")
    elif CASE == "owl":  # which one hatches is luck: the film of one he has
        client("p:SetAttribute('QACine', '') p:SetAttribute('QACine', '%s') return 1" % json.dumps({"Kind": "Eggs", "Data": {"Title": "WINTER EGG!", "Pets": [{"SpeciesId": "SnowOwlKnight", "Rarity": "Starborn", "SizeTier": "Normal", "MutMod": "None"}]}}))
    elif CASE == "daily":
        client("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('ClaimDaily', nil) return 1")
    elif CASE in ("gift", "brief"):
        client("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('ClaimPlaytime', {}) return 1")
    elif CASE == "merge":
        client("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('MergePets', { Uids = { 'p1', 'p2', 'p3' } }) return 1")
    elif CASE in ("frozen", "mammoth"):
        server("workspace:SetAttribute('FrostShift', (tonumber(workspace:GetAttribute('FrostShift')) or 0) + 5) return 1")
        time.sleep(2)
        client("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('FrostBuy', { Id = '%s' }) return 1" % CASE.title())
    began = until(lambda: attr("CineState") not in ("nil", ""), 15)
    say("the film begins", began is not None, attr("CineState"))
    if CASE != "brief":
        time.sleep(6)
        middle()  # skips to its end
    if CASE in ("gift", "daily"):
        count(before)
    buttons()
    say("the film is over", until(lambda: attr("CineState") in ("nil", ""), 15) is not None)


NUMBERS = [("Common", "SkyChick", "Normal", "None"), ("Legendary", "LightningGriffin", "Normal", "None"), ("Mythic", "StormDragon", "Huge", "None"), ("Celestial", "NebulaDragon", "Normal", "None"),
           ("Cosmic", "SaucerSquid", "Normal", "None"), ("Primordial", "SunScarab", "Colossal", "Cosmic")]


def numbers():
    for rarity, species, size, mut in [x for x in NUMBERS if x[0] in OPTS.get("only", x[0])]:
        before = attr("QACount")
        q = json.dumps({"Rarity": rarity, "SpeciesId": species, "Size": size, "Mut": mut, "Short": rarity != "Primordial", "Wait": 0.6, "Hold": 0.3})
        client(f"p:SetAttribute('QARevealFilm', '') task.wait(0.2) p:SetAttribute('QARevealFilm', '{q}') return 1")
        until(lambda: attr("RevealFilmState") == "play", 10)
        time.sleep(1.6)
        middle()
        began = until(lambda: attr("QACount") != before and attr("QACount"), 30)
        if not began:
            say(f"{rarity}: the number counts", False)
            continue
        t0 = time.time()
        for _ in range(3):
            middle()
        want, whole = map(float, re.search(r"SECS ([\d.]+) ([\d.e+]+)", client("local R = game:GetService('ReplicatedStorage') local L = require(R.Shared.LuckMath) "
                          f"local n = L.ShownOneIn(1, {{ SpeciesId = '{species}', Rarity = '{rarity}', SizeTier = '{size}', MutMod = '{mut}' }}) return string.format('SECS %.2f %.0f', L.CountSeconds(n, require(R.Config.PetsConfig).Rung('{species}')), n)")).groups())
        time.sleep(max(0.0, want * 0.88 - (time.time() - t0) - 0.7))
        shot(f"{rarity}_stop")
        time.sleep(max(0.0, want - (time.time() - t0)) + 0.1)
        shot(f"{rarity}_landed")
        n, secs = attr("QACount").split(" in ")
        say(f"{rarity}: whole and in its time", abs(float(secs.split()[0]) - want) < 0.35 and float(n.replace(",", "")) == whole, f"1 in {n} in {secs}, planned 1 in {whole:,.0f} in {want:.2f} s")
        until(lambda: attr("RevealFilmState") == "", 15)


def last():
    species, size = (PET.split(":") + ["Normal"])[:2]
    rarity = re.search(rf'Id = "{species}", Name = "[^"]*", Rarity = "(\w+)"', (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8"))[1]
    for k in map(int, OPTS.get("pics", "1,2,6").split(",")):
        q = json.dumps({"Rarity": rarity, "SpeciesId": species, "Size": size, "Short": True, "Last": k, "Wait": 0.6, "Hold": 1.6})
        client(f"p:SetAttribute('QARevealFilm', '') task.wait(0.2) p:SetAttribute('QARevealFilm', '{q}') return 1")
        until(lambda: attr("RevealFilmState") == "play", 10)
        time.sleep(1.6)
        before = attr("QACount")
        if "whole" not in ARGS:
            middle()
        until(lambda: attr("QACount") != before, 25)
        time.sleep(0.8)
        shot(f"{k}_count")
        clip = client(CLIP)
        until(lambda: at("PenOffer/PutInPen") or attr("RevealFilmState") == "done", 20)
        shot(f"{k}_end")
        print(f"     picture {k}: in the count {clip.strip()[-70:]} | at the end {client(CLIP).strip()[-70:]}", flush=True)
        until(lambda: attr("RevealFilmState") == "", 15)


RARITIES = "Common,Uncommon,Rare,Epic,Legendary,Mythic,Sacred,Divine,Celestial,Eternal,Cosmic,Supreme,Secret,Ascended,Primordial"


def place():
    for rarity in OPTS.get("only", RARITIES).split(","):
        for k in OPTS.get("pics", "1,2,6").split(","):
            for size in OPTS.get("sizes", "Normal").split(","):
                client("p:SetAttribute('QARevealFilm', '') p:SetAttribute('QARevealFrom', 'two') task.wait(0.15) p:SetAttribute('QARevealFilm', '%s') return 1" % json.dumps(
                    {"Rarity": rarity, "Size": size, "Short": True, "Last": int(k), "N": 2, "OneIn": 0, "Wait": 0.3, "Hold": 6}))
                until(lambda: attr("RevealFilmState") == "play", 10)
                until(lambda: attr("RevealFilmState") == "done", 14)  # named, grown
                time.sleep(0.3)
                got = client(PLACE)
                m = re.search(r"PLACE (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+)", got)
                if not m:
                    say(f"{rarity} {k} {size}", False, got[-80:])
                    continue
                x0, x1, y0, y1, feet, gap, wide, looks, hid = map(float, m.groups())
                wrong = [w for w, b in (("cut off at the left", x0 < 0.005), ("cut off at the right", x1 > 0.995), ("under the upper bar", y0 < 0.07), ("under the lower bar", y1 > 0.94),
                                        ("in the air", feet > 0.5), ("in the pet", gap < 0.4), ("behind the card", hid > 0.15), ("looks away", looks > 65)) if b]
                say(f"{rarity:10} picture {k} {size:8}", not wrong, f"x {x0:.2f}-{x1:.2f} y {y0:.2f}-{y1:.2f} feet {feet:.2f} way {gap:.1f} of {wide:.1f} looks {looks:.0f} hidden {hid:.2f} {', '.join(wrong)}")
                if wrong or "all" in ARGS:
                    shot(f"{rarity}_{k}_{size}")
    client("p:SetAttribute('QARevealFilm', '') p:SetAttribute('QARevealFrom', nil) return 1")


def airship():
    client("p:SetAttribute('QAOpenScreen', 'Airship') return 1")
    time.sleep(2.5)
    press("Screens/Open", "the button that opens them")
    b = until(lambda: at("Screens/CrateStage/PutInPen"), 25)
    say("PUT IN PEN stands beside DONE", b is not None, b and b[2])
    time.sleep(0.5)
    shot("crates")
    if b:
        was = pen()
        C.tap(b[0], b[1])
        time.sleep(0.6)
        shot("pressed")
        say("the pets stand in the pen", until(lambda: len(pen()) == len(was) + 3, 4) is not None, f"{was} -> {pen()}")
    press("Screens/CrateStage/Go", "DONE")


def main():
    global CASE
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    C.SAVE.update(Landings=5, BestZone=4, SeenZone=4, WingTier=4, EquippedWingTier=4, Snowflakes=90000, LikedGame=True, SaveAllCredits=1 if "all" in CASES else 0, LastDailyClaimUnix=int(time.time()),
                  ClaimedMilestones={str(z): True for z in range(1, 13)}, Settings={"FastCutscenes": "fast" in ARGS, "AutoSkip": "brief" in CASES})
    if "two" in CASES:
        C.SAVE["MultiPetTier"] = 2
    if "rungs" in CASES:
        C.SAVE.update(BestZone=16, SeenZone=16)
        for _, pets, *_ in RUNGS.values():  # none of them he has: a first catch of a low rung gets the short film too
            [C.SAVE["UnlockedIndexIds"].pop(x, None) for x in pets.split(",")]
    if "daily" in CASES:
        C.SAVE.update(DailyStreak=1, LastDailyClaimUnix=int(time.time()) - 25 * 3600)
    if "owl" in CASES:
        C.SAVE["OwnedPets"]["p7"] = C.SAVE["OwnedPets"]["p1"] | {"SpeciesId": "SnowOwlKnight", "Rarity": "Starborn"}
    if "airship" in CASES:
        C.SAVE.update(BestZone=13, SeenZone=13, Airship={"Trip": "Pet", "Crew": [], "Since": 0, "Hold": [{"T": "Pet", "C": 10}] * 3, "Speed": 1, "Cargo": 1, "Cabin": 1, "Treasures": {}, "Boosts": [], "Seen": True})
    try:
        C.seed(CASES != ["first"])
        studio.call("start_stop_play", {"is_start": True})
        subprocess.run([sys.executable, str(ROOT / "tools" / "studio_win.py"), "wake"], capture_output=True)
        until(lambda: "|true|Hub|" in client("return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|'"), 40)
        dev = {d[0]: d for d in ui_sweep.DEVICES}[WHERE]
        ui_sweep.set_device(dev[1], dev[2], dev[3], "Client")
        client(WATCH)
        client(TIMER)
        until(lambda: client("local l = p.PlayerGui:FindFirstChild('LoadingScreen') return (not l or not l:FindFirstChild('Root')) and (p:GetAttribute('CineState') or '') == '' and 'FREE' or 'BUSY'").endswith("FREE"), 30)
        if CASES != ["first"]:
            time.sleep(1)
            client("p:SetAttribute('QAOpenScreen', '') return 1")
            C.aim()
        for CASE in CASES:
            print("----", CASE, flush=True)
            CASE == "first" or until(lambda: client("return p:GetAttribute('ActiveState') == 'Hub' and (p:GetAttribute('CineState') or '') == '' and p:GetAttribute('FilmShot') == nil and 'FREE' or 'BUSY'").endswith("FREE"), 20)
            (landing if CASE in ("land", "full", "keys", "all", "callback", "two", "first") else airship if CASE == "airship" else numbers if CASE == "numbers" else last if CASE == "last" else place if CASE == "place" else rungs if CASE == "rungs" else film)()
        errors = client("local n = {} for _, m in game:GetService('LogService'):GetLogHistory() do if m.messageType == Enum.MessageType.MessageError or string.find(m.message, '[RevealFilm]', 1, true) and m.messageType == Enum.MessageType.MessageWarning then "
                        "table.insert(n, string.sub(m.message, 1, 200)) end end return 'ERRORS ' .. #n .. ' ' .. table.concat(n, ' | ')")
        say("no errors", "ERRORS 0" in errors, errors.strip()[-600:])
    finally:
        studio.call("start_stop_play", {"is_start": False})
        C.seed(False)
        server_roll = "game:GetService('ServerStorage'):SetAttribute('TestRoll', nil) return 1"
        studio.run(server_roll, "Edit")
    print("NEW PET", ",".join(CASES), WHERE, "PASS" if not bad else f"FAIL {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
