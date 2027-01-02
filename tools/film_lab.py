"""film_lab (2026-12-23): test films of the wings' cutscenes without starting Play for each one. A Play session stays open from job to
job; the film module on disk and its newest models go into the running game, the film plays, a clip and contact sheets come out.
    python tools/film_lab.py <worker> <case ...> [dev=pc_16x9|phone_20x9|ipad_4x3|...] [mod=SetsX[,SetsY]] [pack=X[,Y]] [fresh] [scan=1]
    python tools/film_lab.py rainbow 2 2_s                    the whole film of tier 2's wings, then its short cut
    python tools/film_lab.py near land3 land4_k               the first time in section 3, and in 4 with a skip; _r = Reduced Motion (Cine/HorizonFilm)
    python tools/film_lab.py falls fall fall_s_z7              the fall film (Pets/FallFilm): the first landing's, and an everyday one in section 7
case: a wing tier (2 .. 12); _s = the short cut, _r = Reduced Motion, _k = a click 3 s in skips it; or any case of tools/cine_clip.py (giftpet, bundle ... = the
rewards that bring a pet).
Falls (Pets/FallFilm): fall = the first landing's, fall_s = every other; with _z<section> (else 3), _k. Its first 0.45 s (the drop) are no shot of its own.
Pet reveals (Pets/RevealRamp, RevealWorlds/Takes): rv_<Rarity>_ramp = the way to the cloud up to the world's first second, rv_<Rarity>_end = the last two
pictures, rv_<Rarity>_from-world = the world's own film without the way in (or from-<shot>), rv_<Rarity>[_s] = all of it (its first 28 s); with _w<way> _h<hush> _l<last picture> _z<section> _n<number> _exit-dig _end-hug _Huge _MoonRabbit _r _k _god (the potion's golden cloud),
e.g. rv_Epic_ramp_w2_h3   rv_Rare_end_l4_Huge   rv_Common_s_w3
Take-off (Cine/TakeoffFilm): up0 = the whole one, up1 .. = the short ones by number; up4_t14 = with the wings of tier 14 on his back (any film of a flight takes _t<tier> at its end). Homecoming alone (Cine/HomecomingFilm): home1 to home4; home4_b = with the largest pets.
Training (Cine/ReachFilm): reach2 to reach16 = the look at the section a new level reaches. Sky events (Cine/EventFilm): event_Solar event_Storm
event_Eclipse event_Frost (with 2.5 s of the hub under it and Boreas' farewell), event_Frost_f = he flies and it comes, stays and goes without a film; an event
the place does not know yet comes from disk with Flight/EventSky and EventArrival. The Olympus Potion (Cine/PotionFilm): potion. Winter Eggs (Cine/SetsEgg): egg1 (egg1_<Species> = that one), egg3, egg10.
The entrance of a boss (Cine/SetsBoss, BossStage, BossWays; a sample in the place of SetsEgg): boss_<Id>, docs/BOSS_FILMS.md. Frostfall's own film (Cine/FrostIntro): frostintro. opening = the very first film (Cine/OpeningFilm) with a flight of the server's, tour = the first way home with its look round the hub. visit0 = walking up to the Sky Tree the first time in a session, visit1 its short version. All with _r or _k.
known2 .. known16 = flying into a section he has been in before (no film: only the gate, its sound and the new sky; 4.5 s, or LAB_KNOWN=<s>).
greet = the whole way home after a pet reveal (Pets/WakeReveal has its time line; 3.0 s at most): the leave, the clouds, the homecoming, the stick;
from the reveal's last pictures on. It prints the seconds from the reveal's end to the stick. With _v<n> (the leave: Pets/GreetWays), _h<n> (the
homecoming), _z<section>, _Huge, _Golden, _MoonRabbit (_SunScarab: a boss, with its entrance), _b (a new best distance), _new (the section's card in the hub), _r, _k (a click ends the reveal), _q (a click in
the leave); _all = he saved all three, who stand in a row after the reveal (Pets/AllOfThem), _back = he buys the other two back in the hub.
pick = the pick (Pets/PickStage, from disk): the fall's end, the way to the three pets, a look at two of them, the pick, the reveal's first second. With _z<section>, _r, _k (the
fall skipped), _l (lucky: a new section, the long way in), _first, _two, _all, _god (the Olympus Potion), _wait (nobody picks for 16 s), _test (three pets of all shapes).
cover, with _v1 to _v4 = the block clouds that close and open (UI/CloudCover, straight from disk, beside the running one).
bag and bag3 (three pets), with _v1 to _v4 = a saved pet's way into the Pets button (UI/PetToBag, from disk).
hit, with _v1 to _v3 = into a storm cloud, and how it throws him about (Cine/MomentsFilm; no film, 5.2 s, the hit at about 3.5).
giants1 to giants7 = every pet from Legendary up, 20 a clip, as the giant of RevealWorlds/LookUp (tools/lookup_probe.luau): dark, bent down to the lens, and in the hero picture; giants1_come = as it comes
and as it roars, giants1_bend = only eye to eye; giants_<Id>-<Id> = those only. In the text one line a pet: where it stands in the picture and how near it gets to the lens. With _n<number> (which way it comes).
The small gifts' picture (UI/CineUI Pop, no camera): pop popday popchest, with _k or _r; it has no shots: pictures with --still.
A film with versions that take turns: _v<n> picks one (merge_s_v2, unbox_s_v3): the film reads the LocalPlayer attribute QAFilmWay.
A case with pets plays with others too: its name, then the creatures in the order they stand in the case, e.g. merge_s_v3_ZeusEagle   unbox3_s_v2_LunaMoth-CircuitCobra-MarbleCerberus.
A tier brings its own module and models along (FILMS below); mod= and pack= add others. fresh = start Play anew first. scan=1 = measure it too (tools/film_scan.py); scan=world = with the hub and the sections, for films that play there. wing=13 = with these wings on his back (13 the widest).
It waits for its turn at Studio by itself: put no studio_lock.py in front. The worker's name has letters and digits only.
Out, in qa/lab/: <worker>_<dev>_<case>.mp4 and its sheets _1.jpg, _2.jpg (three pictures a shot: at 10, 50 and 90 % of it). In the text:
the film's length, every shot's seconds, frame times, triangles and draw calls (PERF: second, mean/worst ms, render CPU, render GPU,
physics, heartbeat, triangles, draw calls, queue), and what the game printed as an error or a warning since the job began.
    python tools/film_lab.py --still <clip> <second ...>      pictures of a clip at those real seconds of its film, full size (no Studio)
    python tools/film_lab.py --wait <worker>                  goes on listening to a job. The job itself runs apart from the command that began it:
after nine minutes without an end the command says so and ends, the job keeps its place in the line
    python tools/film_lab.py --stop                           ends the session; studio_lock.py does it before any other job"""
import ctypes, hashlib, json, os, pathlib, random, re, shutil, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
ARGS = sys.argv[1:]
if not ARGS or ARGS[0] in ("-h", "--help"):
    raise SystemExit(__doc__)
INSIDE, JOB = ARGS[0] == "--in", ARGS[0] == "--job"
if INSIDE or JOB:
    ARGS = ARGS[1:]
OPTS = dict(a.split("=", 1) for a in ARGS if "=" in a)
DEV = OPTS.get("dev", "pc_16x9")
sys.argv = ["cine_clip.py", ARGS[0].lstrip("-") or "lab", f"dev={DEV}"]
import cine_clip as C  # noqa: E402  its cases, save, sheets
import film_sets_swap as swap  # noqa: E402
import review_play, studio, studio_win, ui_sweep  # noqa: E402
sys.argv = sys.argv[:1]  # save_shots reads its own arguments at import
from save_shots import landing_json  # noqa: E402
if OPTS.get("scan"):  # where everything stands, for tools/film_scan.py
    import film_scan
    C.PERF = C.LP + f"p:SetAttribute('QAScanWorld', {'true' if OPTS['scan'] == 'world' else 'nil'}) " + film_scan.RECORD + C.PERF.replace(C.LP, "", 1)

OUT = ROOT / "qa" / "lab"
SESSION = ROOT / "qa" / ".lab.json"
QUEUE = ROOT / "qa" / ".studio_queue"
PACKS = OUT / "packs.json"  # pack -> [md5 of the uploaded file, its asset id]
CINE = ROOT / "src" / "client" / "Cine"
LP = C.LP
FILMS = {2: "Rainbow", 3: "Thunder", 4: "Jets", 5: "Moon", 6: "Stars", 7: "Forge", 8: "Phoenix", 9: "Arcade", 10: "Ravens", 11: "Olympus", 12: "Glass",
         13: "Tomb", 14: "Grove", 15: "Lagoon", 16: "Dawn"}
GUEST = {"SetsBoss": "SetsEgg"}  # a sample that nothing in the game calls yet plays in the place of a film the game knows; an egg's own case puts that one back
HOT = LP + """local cine = p.PlayerScripts
for _, n in string.split('__BOX__', '/') do
  local box = cine:WaitForChild(n, 3) or Instance.new('Folder') -- (a folder that the place does not have yet)
  box.Name, box.Parent, cine = n, cine, box
end
local old = cine:FindFirstChild('__NAME__')
if old and old:GetAttribute('Md5') == '__MD5__' then return 'same' end
if old then old.Parent = nil end
local m = Instance.new('ModuleScript')
m.Name, m.Source = '__NAME__', __SRC__
m:SetAttribute('Md5', '__MD5__')
m.Parent = cine
return 'new version in'"""
# an event that the place's own Flight/EventSky does not know: a second one from disk beside it, which gets the changes of section too. Not in one run with other events
SKY_START = """local flight = script.Parent:WaitForChild('Flight')
local Motion, old, new = require(flight.SkyMotion), require(flight.LabOldSky), require(flight.EventSky)
local State, me = require(script.Parent.Cine.FlightFilm).State, game:GetService('Players').LocalPlayer
local tint, start, ev = game:GetService('Lighting'):FindFirstChild('EventTint'), Motion.Start, State.WorldEvent
if tint then tint:Destroy() end
Motion.Start, State.WorldEvent = function() end, nil
new.Start(State)
Motion.Start, State.WorldEvent, old.SetSection = start, ev, new.SetSection
me:SetAttribute('QASkyEvent', 'none') -- a first word, or the next event would count as one that was on before he came
me:SetAttribute('LabSky', 'started')"""
SKY = LP + """local flight = p.PlayerScripts:WaitForChild('Flight')
if p:GetAttribute('LabSky') then return 'from disk since before' end
if string.find(flight.EventSky.Source, '__WHICH__ = {', 1, true) then return 'the one of the place' end
flight.EventSky.Name, flight.EventArrival.Name = 'LabOldSky', 'LabOldArrival'
for n, src in { EventArrival = __ARRIVAL__, EventSky = __SKY__ } do
  local m = Instance.new('ModuleScript')
  m.Name, m.Source, m.Parent = n, src, flight
end
local s = Instance.new('LocalScript')
s.Name, s.Source = 'LabSky', __START__
s.Parent = p.PlayerScripts
for _ = 1, 60 do if p:GetAttribute('LabSky') then break end task.wait(0.1) end
return 'from disk, ' .. tostring(p:GetAttribute('LabSky'))"""
LOAD = """local S, id = game:GetService('ServerStorage'), __ID__
local box = S:FindFirstChild('AssetInbox') or Instance.new('Folder')
box.Name, box.Parent = 'AssetInbox', S
local old = box:FindFirstChild('__NAME__')
if old then old:Destroy() end
for _ = 1, 8 do
  local ok, m = pcall(function() return game:GetService('InsertService'):LoadAsset(id) end)
  if ok then m.Name = '__NAME__' m.Parent = box return 'loaded' end
  task.wait(6)
end
return 'NOT loaded'"""


GATES = {int(z): int(s) for z, s in re.findall(r"\bId = (\d+), Name = .*?StartS = (\d+)", (ROOT / "src/shared/Config/ZonesConfig.luau").read_text(encoding="utf-8")) if z != "1"}
SPEEDS = {2: 110, 3: 130, 4: 160, 5: 190, 6: 220, 7: 260, 8: 300, 9: 350, 10: 400, 11: 470, 12: 560, 13: 520, 14: 550, 15: 580, 16: 610}  # about what a player has who gets there first


def land_of(name):
    if re.fullmatch(r"hit(_v\d)?(_r)?", name):
        return 6
    m = re.fullmatch(r"(?:land|known)(\d+)(_[kr])?", name)
    return int(m[1]) if m and int(m[1]) in GATES else None


def fall_of(name):
    m = re.fullmatch(r"fall((?:_(?:[sk]|z\d+))*)", name)
    if not m:
        return None
    f = {"z": 3}
    for x in m[1].split("_")[1:]:
        f[x[0]] = int(x[1:]) if x[1:] else True
    return f


RARITIES = "Common Uncommon Rare Epic Legendary Mythic Sacred Divine Celestial Eternal Cosmic Supreme Secret Ascended Primordial".split()
SIZES = "Normal Big Large Huge Massive Gigantic Gargantuan Titan Colossal".split()
SCALES = dict(zip(SIZES, (1, 1.35, 1.75, 2.25, 2.9, 3.6, 4.5, 5.6, 7)))  # PetsConfig.Sizes


def reveal_of(name):
    """(the QARevealFilm request, which part of the film is wanted, whether a click skips it)"""
    bits = name.split("_")
    if len(bits) < 2 or bits[0] != "rv" or bits[1] not in RARITIES:
        return None
    q, part, skip = {"Rarity": bits[1], "Calm": False, "Fast": False, "Hold": 2.5}, "whole", False
    for b in bits[2:]:
        m = re.fullmatch(r"([whlzn])(\d+)", b)
        if b in ("ramp", "end"):
            part = b
        elif b == "k":
            skip = True
        elif b == "god":
            q["God"] = True
        elif b in ("s", "r"):
            q["Short" if b == "s" else "Calm"] = True
        elif m:
            q[{"w": "Way", "h": "Hush", "l": "Last", "z": "Zone", "n": "N"}[m[1]]] = int(m[2])
        elif b in SIZES:
            q["Size"] = b
        elif "-" in b:
            q[b.split("-")[0].capitalize()] = b.split("-")[1]
        else:
            q["SpeciesId"] = b
    if DEV.startswith("phone"):
        q["Phone"] = True
    return q, part, skip


MUTS = ("Golden", "Emerald", "Ruby", "Diamond", "Rainbow", "Cosmic", "Solar", "Storm", "Eclipse")


def greet_of(name):
    """(section, size, species, the letters after it)"""
    if not re.match(r"greet(_|$)", name):
        return None
    parts = re.sub(r"_v\d", "", name).split("_")[1:]
    z = next((int(x[1:]) for x in parts if re.fullmatch(r"z\d+", x)), 3)
    return z, next((x for x in parts if x in SIZES), "Normal"), next((x for x in parts if len(x) > 4 and x not in SIZES and x not in MUTS), "CloudPuppy"), parts


def flight_of(name):
    """(kind, which, the letters after it)"""
    name = re.sub(r"_v\d|_t\d+$", "", name)
    m = re.fullmatch(r"(up|home|visit)(\d)((?:_[rkb])*)|(reach)(\d+)((?:_[rk])*)|(event)_(Solar|Storm|Eclipse|Frost)((?:_[rkf])*)|(potion|frostintro|opening|tour)()((?:_[rk])*)", name)
    return [x for x in m.groups() if x is not None] if m else None


def case_of(name):
    name = re.sub(r"_v\d", "", name)
    if name == "cover":
        return {"Cover": 1}
    if name in ("bag", "bag3"):
        return {"Bag": 3 if name == "bag3" else 1}
    if flight_of(name):
        return {"Flight": flight_of(name)}
    if greet_of(name):
        return {"Greet": greet_of(name)}
    if pick_of(name):
        return {"Pick": pick_of(name)[0]}
    if giants_of(name):
        return {"Giants": name}
    if reveal_of(name):
        return {"Reveal": name}
    if land_of(name):
        return {"Land": land_of(name)}
    if fall_of(name):
        return {"Fall": fall_of(name)}
    m = re.fullmatch(r"(\d+)(_[srk])?", name)
    if m:
        return {"Kind": "Wings", "Data": {"Tier": int(m[1]), "Short": m[2] == "_s"}}
    m = re.fullmatch(r"(.+?)_([A-Z][A-Za-z]+(?:-[A-Z][A-Za-z]+)*)(?:_[rk])?", name)
    if m and C.CASES.get(m[1]):  # other creatures in its pets' places
        rarity = dict(re.findall(r'Id = "(\w+)", Name = "[^"]*", Rarity = "(\w+)"', (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8")))
        case, left = json.loads(json.dumps(C.CASES[m[1]])), m[2].split("-")
        if not set(left) <= set(rarity):
            return None

        def swap_in(o):
            if isinstance(o, dict) and "SpeciesId" in o and left:
                o["SpeciesId"] = left.pop(0)
                if "Rarity" in o:
                    o["Rarity"] = rarity[o["SpeciesId"]]
            for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
                swap_in(v)
        swap_in(case)
        return case
    return C.CASES.get(name)


def session():
    return json.loads(SESSION.read_text()) if SESSION.exists() else None


def ours(st):
    return bool(st) and C.last(LP + "return tostring(p:GetAttribute('QALab'))") == str(st["id"])


def orphan():
    """a game the lab began and was killed before it could sign it: it carries the second it was begun in. One the owner starts later has another clock, so an old mark never fits it"""
    return studio.run("local t = game:GetService('ServerStorage'):GetAttribute('QALabAt') return t and math.abs(os.time() - workspace.DistributedGameTime - t) < 25 and 'the lab began it' or 'not the lab'", "Server").strip().endswith("the lab began it")


def stop():
    st = session()
    on = studio.playing()
    mine = on and (ours(st) or orphan())
    if mine:
        print("[lab] session ends", studio.call("start_stop_play", {"is_start": False})[-20:], flush=True)
        time.sleep(2)
        C.seed(False)
        studio.run('game:GetService("StudioDeviceSimulatorService"):SetDeviceAsync("hd_1080") return 1', "Edit")
    if mine or not on:
        SESSION.unlink(missing_ok=True)


def begin():
    st = session()
    if studio.playing():
        known = ours(st)
        if not known and not orphan():
            raise SystemExit("Studio is in Play and it is not the lab's: someone is playtesting. Try again later.")
        if not known or "fresh" in ARGS or st["films"] >= 24:
            stop()
            st = None
    else:
        st = None
    label, dev, w, h = [d for d in ui_sweep.DEVICES if d[0] == DEV][0]
    if st and st["dev"] != DEV:
        print("[lab] device", ui_sweep.set_device(dev, w, h, "Client").strip()[-14:], flush=True)
        st["dev"] = DEV
        time.sleep(1.5)
    if not st:
        SESSION.unlink(missing_ok=True)
        ui_sweep.set_device(dev, w, h, "Edit")
        C.seed(True)
        st = {"id": random.randrange(1 << 30), "dev": DEV, "films": 0, "packs": {}}
        SESSION.write_text(json.dumps(st))
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('QALabAt', {int(time.time()) + 2}) return 1", "Edit")
        print("[lab] play", studio.call("start_stop_play", {"is_start": True})[-20:], flush=True)
        for _ in range(40):
            if "|true|Hub|" in studio.run(LP + "return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p:GetAttribute('CineState'))", "Client"):
                break
            time.sleep(1.5)
        for _ in range(40):  # the loading screen stays until the world is ready (1 January 2027), and would lie over the film
            if "GONE" in studio.run(LP + "return if p.PlayerGui:FindFirstChild('LoadingScreen') then 'THERE' else 'GONE'", "Client"):
                break
            time.sleep(1.5)
        studio.run(LP + f"p:SetAttribute('QALab', {st['id']}) return 1", "Client")
        time.sleep(3)
        studio.run("local p = game:GetService('Players'):GetPlayers()[1] p.Character:PivotTo(CFrame.new(60, 6, -60)) return 1", "Server")
        time.sleep(1.5)
    SESSION.write_text(json.dumps(st))
    return st


def lawn():
    """an arrival or a take-off filmed before leaves him at the launch pad with its bar open, where no film of the hub and no reveal begins"""
    studio.run("local c = game:GetService('Players'):GetPlayers()[1].Character local r = c and c:FindFirstChild('HumanoidRootPart') if r and (r.Position * Vector3.new(1, 0, 1) "
               "- Vector3.new(60, 0, -60)).Magnitude > 12 then c:PivotTo(CFrame.new(60, 6, -60)) task.wait(1.2) end return 1", "Server")


def play_land(name, st):
    """the first time in a section: a run that sets off in the middle of the sky a second before the section's gate (FlightServer's TestRun seam)"""
    z, hit = land_of(name), name.startswith("hit")
    known = hit or name.startswith("known")  # known = he has been there: no film
    speed = 120 if hit else SPEEDS[z]
    at = 3909 - 400 if hit else GATES[z] - int(1.3 * speed)  # 3909: a storm cloud that hangs in the middle of the way (SpawnPlan.StormClouds)
    been = z if hit else max(GATES) if known else z - 1
    studio.run(f"local p = game:GetService('Players'):GetPlayers()[1] p:SetAttribute('BestZone', {been}) p:SetAttribute('SeenZone', {been}) "
               "local R = game:GetService('ReplicatedStorage') local C, W = require(R.Shared.CorridorMath), "
               f"{at} for _, q in {{ {{ -100, 0, 0 }}, {{ 200, 0, 0 }}, {{ 400, -400, 0 }}, {{ 400, 400, 0 }} }} do pcall(function() p:RequestStreamAroundAsync(C.worldPos(W + q[1], q[2], q[3]), 6) end) end return 1", "Server")
    studio.run(LP + "workspace:SetAttribute('QAHorizons', %s) p:SetAttribute('QACalm', %s) p:SetAttribute('QAHit', %s) if p:GetAttribute('QAHit') then p:SetAttribute('EquippedWingTier', 1) end p:SetAttribute('FilmLog', nil) p:SetAttribute('FilmName', nil) return 1" % ("nil" if known else "true", "true" if name.endswith("_r") else "nil", "true" if hit else "nil"), "Client")
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    studio.run(C.PERF, "Client")
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestRun', '{at}:{speed}:{random.randrange(60, 120)}') return 1", "Server")
    t0, t1, skip = time.time(), None, name.endswith("_k")
    while time.time() - t0 < (5.2 if hit else float(os.environ.get("LAB_KNOWN", 4.5)) if known else 25):
        on = "<Horizon" in studio.run(LP + "return '<' .. tostring(p:GetAttribute('FilmName')) .. '>'", "Client")
        if on and not t1:
            t1 = time.time()
        elif t1 and not on:
            break
        if t1 and skip and time.time() - t1 > 0.3:
            skip = False
            click(name)
        time.sleep(0.2)
    time.sleep(0.6)
    raw = C.last(LP + "local f, o = workspace:FindFirstChild('ClientFlightFilm'), {} for _, c in if f then f:GetChildren() else {} do if not c:FindFirstChildWhichIsA('ParticleEmitter', true) then table.insert(o, c.Name) end end "
                 "return string.format('%s | camera %s | things left: %s', tostring(p:GetAttribute('FilmLog')), workspace.CurrentCamera.CameraType.Name, table.concat(o, ' '))")
    perf = C.last(LP + "p:SetAttribute('QAPerf', 'end') task.wait(0.3) return 'PERF ' .. tostring(p:GetAttribute('QAPerf'))")
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestRun', '') local p = game:GetService('Players'):GetPlayers()[1] for _ = 1, 40 do if p:GetAttribute('ActiveState') == 'Hub' then break end task.wait(0.2) end return 1", "Server")
    print("CASE", name, "began" if t1 else "DID NOT BEGIN", raw, "\n ", perf[:1200], flush=True)
    st["films"] += 1
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        print("NO VIDEO", r[-300:])
        return None
    clip = OUT / f"{ARGS[0]}_{DEV}_{name}.mp4"
    shutil.copyfile(m[1].replace("\\\\", "\\"), clip)
    lengths = re.findall(r"\b\d+ (\d+\.\d\d)\b", raw.split("| shots", 1)[-1].split(" | camera")[0])
    return [str(clip), "[" + " ".join(lengths) + "]", str(clip.with_suffix(".jpg"))]


SHOTS = """p:SetAttribute('QAShots', '') task.spawn(function() -- __MARK__: the attribute that tells the running shot
  local last, out, t0 = nil, {}, os.clock()
  while os.clock() - t0 < 70 do
    game:GetService('RunService').RenderStepped:Wait()
    local n = p:GetAttribute('__MARK__')
    if n ~= last then
      last = n
      table.insert(out, string.format('%s=%.3f', string.gsub(tostring(n or 'end'), ' ', ''), os.clock()))
      p:SetAttribute('QAShots', table.concat(out, ' '))
      if not n then break end
    end
  end
end) """
CLOUDS = [("SkyChick", "Common", 1, 9.5), ("CloudPuppy", "Rare", 3, 64), ("GoldenRobin", "Epic", 4, 280)]


def clouds_of(z):
    """the three of a landing in section z: its first pet, one from the middle and its rarest, so that the cages wear what they do there"""
    if z == 1:
        return CLOUDS
    text = (studio.ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8")
    tier = {r: int(t) for r, t in re.findall(r"^\t(\w+) = \{ Tier = (\d+),", text, re.M)}
    own = sorted((tier[r], i, r) for i, r, s in re.findall(r'\{ Id = "(\w+)", Name = "[^"]+", Rarity = "(\w+)", Section = (\d+)', text) if int(s) == z)
    return [(i, r, t, 0) for t, i, r in (own[0], own[len(own) // 2], own[-1])]


def click(name):
    x, y = studio.run(LP + "local v = workspace.CurrentCamera.ViewportSize return string.format('%d %d', v.X / 2, v.Y * 0.4)", "Client").split()[-2:]
    studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": int(x), "y": int(y)}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
    print("  clicked to skip", name, flush=True)


def play_fall(name, st):
    f = fall_of(name)
    lawn()
    studio.run(LP + f"workspace:SetAttribute('QASection', nil) workspace:SetAttribute('QASection', {f['z']}) task.wait(2.5) return 1", "Client")
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    studio.run(C.PERF, "Client")
    offer = landing_json(f"lab{random.randrange(10 ** 6)}", 5 if f.get("s") else 1, 50, clouds_of(f["z"])).replace('"ZoneId": 1', f'"ZoneId": {f["z"]}')
    studio.run(LP + SHOTS.replace("__MARK__", "FilmShot") + f"p:SetAttribute('QARevealMarks', '') p:SetAttribute('QAReveal', '') task.wait(0.1) p:SetAttribute('QAReveal', '{offer}') return 1", "Client")
    t0, last, skip, names, raw = time.time(), None, f.get("k"), [], ""
    while time.time() - t0 < 45:
        raw = C.last(LP + "return tostring(p:GetAttribute('QAShots')) .. '|' .. tostring(p:GetAttribute('QAFilmShots'))")
        marks = [x.split("=")[0] for x in raw.split("|")[0].split() if "=" in x]
        names = [x.split(":")[0] for x in raw.split("|")[-1].split() if x.count(":") == 2]
        if marks and skip and time.time() - t0 > 2:
            skip = False
            click(name)
        if marks and marks[-1] == "end":
            break
        time.sleep(0.25)
    time.sleep(1.2)
    raw = C.last(LP + "return tostring(p:GetAttribute('QAShots'))")
    perf = C.last(LP + "p:SetAttribute('QAPerf', 'end') task.wait(0.3) return 'PERF ' .. tostring(p:GetAttribute('QAPerf'))")
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    studio.run(LP + "p:SetAttribute('QAReveal', 'abort') task.wait(2) return 1", "Client")
    left = C.last(LP + "local o = {} for _, c in workspace:GetChildren() do if c.Name:find('Fall') or c.Name:find('Storm') or c.Name:find('Wake') then table.insert(o, c.Name) end end return 'left in the world: ' .. table.concat(o, ' ')")
    at = [(a, float(b)) for a, b in (x.split("=") for x in raw.split() if "=" in x)]
    shots = [(["drop", *names][int(a)] if a.isdigit() and int(a) <= len(names) else a, round(c - b, 2)) for (a, b), (_, c) in zip(at, at[1:])]
    print("CASE", name, f"{sum(x for _, x in shots):.2f} s:", ", ".join(f"{a} {b:.2f}" for a, b in shots) or "DID NOT BEGIN", "|", left, "\n ", perf[:1500], flush=True)
    st["films"] += 1
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        print("NO VIDEO", r[-300:])
        return None
    clip = OUT / f"{ARGS[0]}_{DEV}_{name}.mp4"
    shutil.copyfile(m[1].replace("\\\\", "\\"), clip)
    return [str(clip), "[" + " ".join(f"{b:.2f}" for _, b in shots) + "]", str(clip.with_suffix(".jpg"))]


def play_greet(name, st):
    """a landing from its pick on; the fall before it and the reveal's middle are jumped over"""
    z, size, species, more = greet_of(name)
    lawn()
    run = f"greet{random.randrange(10 ** 6)}"
    rarity = re.search(rf'Id = "{species}", Name = "[^"]*", Rarity = "(\w+)"', (ROOT / "src/shared/Config/PetsConfig.luau").read_text(encoding="utf-8"))
    tier = {"Ascended": 14, "Primordial": 15}  # a boss (Cine/BossFilm) comes in its true rarity: its entrance follows here
    clouds = [CLOUDS[0], (species, rarity[1], tier[rarity[1]], 64) if rarity and rarity[1] in tier else (species, "Rare", 3, 64), CLOUDS[2]]
    offer = landing_json(run, 5, 60, clouds).replace('"ZoneId": 1', f'"ZoneId": {z}').replace('"PrevBest": 1500', '"PrevBest": %d' % (1500 if "b" in more else 9000))
    if "new" in more:
        offer = offer.replace('"Breakthrough": null', '"Breakthrough": {"ZoneId": %d, "Pedestals": 1}' % z)
    home = next((x[1:] for x in more if re.fullmatch(r"h\d", x)), "nil")
    every = "all" in more
    pets = [{"Saved": every or i == 1, "Uid": "qa" if every or i == 1 else "", "SpeciesId": sp, "Rarity": rar, "SizeTier": size if i == 1 else "Normal", "Scale": SCALES.get(size, 1) if i == 1 else 1, "MutMod": next((x for x in more if x in MUTS), "None") if i == 1 else "None",
             "IsNew": True, "OneIn": n} for i, (sp, rar, _, n) in enumerate(clouds)]
    result = json.dumps({"Phase": "Result", "RunId": run, "Saved": [1, 2, 3] if every else [2], "How": "SaveAll" if every else "Pick", "NewIds": [], "Pets": pets})
    called = json.dumps({"Phase": "Result", "RunId": run, "Saved": [1, 3], "How": "CallBack", "CalledBack": True, "NewIds": [], "Pets": pets}) if "back" in more else None
    until = lambda mark, cap: f"do local t = os.clock() while os.clock() - t < {cap} and not string.find(' ' .. tostring(p:GetAttribute('QARevealMarks')), ' {mark}=', 1, true) do task.wait(0.05) end end "
    tap = lambda what: f"p:SetAttribute('QARescueTap', '') p:SetAttribute('QARescueTap', '{what}') "
    studio.run(LP + f"p:SetAttribute('QARevealFrom', 'hero') p:SetAttribute('QAHome', {home}) p:SetAttribute('QACalm', {'true' if 'r' in more else 'nil'}) "
               f"workspace:SetAttribute('QASection', nil) workspace:SetAttribute('QASection', {z}) p:SetAttribute('QARevealMarks', '') p:SetAttribute('QAReveal', '') task.wait(0.1) p:SetAttribute('QAReveal', '{offer}') "
               + until("film", 12) + "task.wait(1.2) " + tap("skip") + until("pick", 12) + "task.wait(0.8) return 1", "Client")
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    studio.run(C.PERF, "Client")
    studio.run(LP + tap("double:2") + f"task.wait(0.3) p:SetAttribute('QARescueResult', '') task.wait() p:SetAttribute('QARescueResult', '{result}') return 1", "Client")
    t0, raw, skip = time.time(), "", "k" in more or "q" in more
    if "q" in more:
        studio.run(LP + until("leave", 27) + "return 1", "Client")
    elif skip:  # in the reveal's last pictures
        time.sleep(2)
    if skip:
        click(name)
    while time.time() - t0 < 28 and " stick=" not in raw:
        time.sleep(0.25)
        raw = C.last(LP + "return tostring(p:GetAttribute('QARevealMarks'))")
    if called:
        time.sleep(1)
        studio.run(LP + f"p:SetAttribute('QARescueResult', '') task.wait() p:SetAttribute('QARescueResult', '{called}') return 1", "Client")
    time.sleep(6 if called or "new" in more else 2.5)  # his pets come down, his money flies in, the card
    raw = C.last(LP + "return tostring(p:GetAttribute('QARevealMarks'))")
    perf = C.last(LP + "p:SetAttribute('QAPerf', 'end') task.wait(0.3) return 'PERF ' .. tostring(p:GetAttribute('QAPerf'))")
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    left = C.last(LP + "p:SetAttribute('QAReveal', 'abort') task.wait(1.5) p:SetAttribute('QAHome', nil) p:SetAttribute('QACalm', nil) p:SetAttribute('QARevealFrom', nil) local o = {} "
                  "for _, c in workspace:GetChildren() do if c.Name:find('Fall') or c.Name:find('Storm') or c.Name:find('Wake') or c.Name == 'RevealFilm' then table.insert(o, c.Name) end end return 'left in the world: ' .. table.concat(o, ' ')")
    at = {k: float(v) for k, v in re.findall(r"(\w+)=(-?[\d.]+)", raw)}
    shots = [(k, round(at[b] - at[a], 2)) for k, a, b in (("card", "over", "leave"), ("leave", "leave", "wipe"), ("clouds", "wipe", "hub"), ("homecoming", "hub", "stick")) if a in at and b in at]
    whole = at.get("stick", 99) - at.get("over", 0)
    print("CASE", name, f"{whole:.2f} s from the reveal to the stick ({'ok' if whole <= 3 else 'TOO LONG'}):", ", ".join(f"{a} {b:.2f}" for a, b in shots) or "DID NOT BEGIN", "| marks", raw[-420:], "|", left, "\n ", perf[:1500], flush=True)
    st["films"] += 1
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        print("NO VIDEO", r[-300:])
        return None
    clip = OUT / f"{ARGS[0]}_{DEV}_{name}.mp4"
    shutil.copyfile(m[1].replace("\\\\", "\\"), clip)
    return [str(clip), "[" + " ".join(f"{b:.2f}" for _, b in shots) + "]", str(clip.with_suffix(".jpg"))]


def pick_of(name):
    """(section, the letters after it)"""
    return (lambda parts: (next((int(x[1:]) for x in parts if re.fullmatch(r"z\d+", x)), 1), parts))(name.split("_")[1:]) if re.match(r"pick(_|$)", name) else None


def play_pick(name, st):
    """an everyday landing from its fire on: the fall's end, the lens leaves him, the three on their thrones, a look at two of them, the pick, the reveal's first second"""
    z, more = pick_of(name)
    lawn()
    run = f"pick{random.randrange(10 ** 6)}"
    clouds = [("SkyChick", "Common", 1, 9.5), ("StormDragon", "Legendary", 5, 900), ("CloudPuppy", "Rare", 3, 64)] if "test" in more else clouds_of(z)
    offer = landing_json(run, 2 if "l" in more else 1 if "first" in more else 5, 60, clouds).replace('"ZoneId": 1', f'"ZoneId": {z}').replace('"MaxPicks": 1', '"MaxPicks": %d' % (3 if "all" in more else 2 if "two" in more else 1))
    if "god" in more:
        offer = offer.replace('{"Slot": 2,', '{"Slot": 2, "God": true,')
    if "l" in more:
        offer = offer.replace('"Breakthrough": null', '"Breakthrough": {"ZoneId": %d, "Pedestals": 1}' % z)
    got = [1, 2, 3] if "all" in more else [2, 3] if "two" in more else [2]
    pets = [{"Saved": i + 1 in got, "Uid": "qa" if i + 1 in got else "", "SpeciesId": sp, "Rarity": rar, "SizeTier": "Normal", "Scale": 1, "MutMod": "None", "IsNew": True, "OneIn": n} for i, (sp, rar, _, n) in enumerate(clouds)]
    result = json.dumps({"Phase": "Result", "RunId": run, "Saved": got, "How": "Pick", "NewIds": [], "Pets": pets})
    until = lambda mark, cap: f"do local t = os.clock() while os.clock() - t < {cap} and not string.find(' ' .. tostring(p:GetAttribute('QARevealMarks')), ' {mark}=', 1, true) do task.wait(0.03) end end "
    tap = lambda what: f"p:SetAttribute('QARescueTap', '') p:SetAttribute('QARescueTap', '{what}') "
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    studio.run(C.PERF, "Client")
    hover = "task.wait(2.6) " + tap("hover:1") + "task.wait(1.3) " + tap("hover:3") + "task.wait(1.3) " + tap("hover:0") + "task.wait(0.9) "
    if "wait" in more:  # the fuse: nobody picks
        hover = "task.wait(16) "
    studio.run(LP + f"p:SetAttribute('QACalm', {'true' if 'r' in more else 'nil'}) "
               f"workspace:SetAttribute('QASection', nil) workspace:SetAttribute('QASection', {z}) p:SetAttribute('QARevealMarks', '') p:SetAttribute('QAReveal', '') p:SetAttribute('QAPickAt', os.clock()) p:SetAttribute('QAReveal', '{offer}') "
               + ((until("film", 12) + "task.wait(1.4) " + tap("skip")) if "k" in more else "") + until("pick", 20) + "return 1", "Client")
    studio.run(LP + hover + tap("double:2" if "two" not in more else "2") + ("task.wait(0.8) " + tap("3") + "task.wait(0.8) " + tap("save") if "two" in more else "") + f"task.wait(0.4) p:SetAttribute('QARescueResult', '') task.wait() p:SetAttribute('QARescueResult', '{result}') task.wait(3) return 1", "Client")
    raw = C.last(LP + "return tostring(p:GetAttribute('QARevealMarks'))")
    perf = C.last(LP + "p:SetAttribute('QAPerf', 'end') task.wait(0.3) return 'PERF ' .. tostring(p:GetAttribute('QAPerf'))")
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    left = C.last(LP + "p:SetAttribute('QAReveal', 'abort') task.wait(1.5) p:SetAttribute('QACalm', nil) local o = {} "
                  "for _, c in workspace:GetChildren() do if c.Name:find('Fall') or c.Name:find('Storm') or c.Name:find('Wake') or c.Name:find('Pick') then table.insert(o, c.Name) end end "
                  "for _, c in game:GetService('Lighting'):GetChildren() do if c.Name:find('Pick') then table.insert(o, c.Name) end end return 'left in the world: ' .. table.concat(o, ' ')")
    print("CASE", name, "| marks", raw[-420:], "|", left, "\n ", perf[:3000], flush=True)
    st["films"] += 1
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        print("NO VIDEO", r[-300:])
        return None
    clip = OUT / f"{ARGS[0]}_{DEV}_{name}.mp4"
    shutil.copyfile(m[1].replace("\\\\", "\\"), clip)
    clip.with_suffix(".marks.json").write_text(json.dumps(dict(re.findall(r"(\w+)=(-?[\d.]+)", raw))))
    return None


def play_cover(name, st):
    src = (CINE.parent / "UI" / "CloudCover.luau").read_text(encoding="utf-8").replace('"CloudCover", 54', '"CloudCoverLab", 90').replace("CloudKeep", "CloudKeepLab").replace("else 54", "else 90")
    way = re.search(r"_v(\d)", name)
    lawn()
    studio.run(LP + f"p:SetAttribute('QACover', {way[1] if way else 'nil'}) "
               f"local cs = p.PlayerScripts:FindFirstChild('CloudCover', true) local m = Instance.new('ModuleScript') m.Name = 'CloudCoverLab' m.Source = {studio.lstr(src)} m.Parent = cs.Parent "
               "local C = require(m) C.Close(0.3) task.wait(0.4) C.Open(0.3) task.wait(1.6) return 1", "Client")  # its pictures are there
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    studio.run(C.PERF, "Client")
    out = C.last(LP + "local m = p.PlayerScripts:FindFirstChild('CloudCoverLab', true) local C = require(m) task.wait(0.4) local g = p.PlayerGui.CloudCoverLab C.Close(0.55) local at = os.clock() task.wait(0.6) "
                 "C.Open(0.8) task.wait(1.6) local on = g.Enabled m:Destroy() g:Destroy() local k = p.PlayerGui:FindFirstChild('CloudKeepLab') if k then k:Destroy() end p:SetAttribute('QACover', nil) return 'still on: ' .. tostring(on)")
    perf = C.last(LP + "p:SetAttribute('QAPerf', 'end') task.wait(0.3) return 'PERF ' .. tostring(p:GetAttribute('QAPerf'))")
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    print("CASE", name, "began", out, "\n ", perf[:900], flush=True)
    st["films"] += 1
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if m:
        shutil.copyfile(m[1].replace("\\\\", "\\"), OUT / f"{ARGS[0]}_{DEV}_{name}.mp4")
    return None


def play_bag(name, st):
    """a new pet goes into the Pets button (UI/PetToBag): real pets, handed out by the server's own test hook, so the module has to be in the place (studio.py sync)"""
    way, pets = re.search(r"_v(\d)", name), ["CloudPuppy:Normal", "GoldenRobin:Huge", "MoonRabbit:Normal"][:case_of(name)["Bag"]]
    lawn()
    studio.run(LP + "for _ = 1, 40 do if p:GetAttribute('UIModalOpen') ~= true then break end task.wait(0.25) end return 1", "Client")
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    studio.run(LP + f"p:SetAttribute('QABag', {way[1] if way else 'nil'}) return 1", "Client")
    studio.run("local S = game:GetService('ServerStorage') " + " ".join(f"S:SetAttribute('TestPet', '{x}') task.wait(0.06)" for x in pets) + " S:SetAttribute('TestPet', nil) return 1", "Server")
    out = C.last(LP + "local g, seen = p.PlayerGui.PetToBag, {} for _ = 1, 38 do task.wait(0.1) for _, c in g:GetChildren() do seen[c.Name] = (seen[c.Name] or 0) + 1 if c.Name == 'Pet' and c:FindFirstChild('Glyph_Picture') then seen.NoPicture = 1 end end end "
                 "local o = {} for k, n in seen do table.insert(o, k .. ' ' .. n) end p:SetAttribute('QABag', nil) return 'seen: ' .. table.concat(o, ', ') .. ' | left on the screen: ' .. #g:GetChildren()")
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    print("CASE", name, "began", out, flush=True)
    st["films"] += 1
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if m:
        shutil.copyfile(m[1].replace("\\\\", "\\"), OUT / f"{ARGS[0]}_{DEV}_{name}.mp4")
    return None


def fly_event(name, which):
    """a sky event for one who flies: it comes, stays and goes; no film"""
    lp = lambda code: studio.run(LP + code, "Client")
    studio.run((ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8"), "Server")
    flies = "return '|' .. tostring(p:GetAttribute('ActiveState') ~= 'Hub' and p:GetAttribute('FilmName') == nil and p:GetAttribute('FilmShot') == nil) .. '|' .. tostring(p:GetAttribute('ActiveState'))"
    t0, seen = time.time(), False
    while time.time() - t0 < 25:
        seen = seen or "TakeoffFilm" in lp("return tostring(p:GetAttribute('FilmName'))")
        if (seen or time.time() - t0 > 12) and "|true|" in lp(flies):
            break
        time.sleep(0.2)
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    studio.run(C.PERF, "Client")
    lp(f"p:SetAttribute('QASkyEvent', '{which}') return 1")
    t0 = time.time()
    while time.time() - t0 < 12 and "|true|" in lp(flies):
        time.sleep(0.3)
    flew = time.time() - t0
    lp("p:SetAttribute('QASkyEvent', 'none') return 1")
    time.sleep(5)
    print("CASE", name, f"flew on for {flew:.1f} s", C.last(LP + flies), "\n ", C.last(LP + "p:SetAttribute('QAPerf', 'end') task.wait(0.3) return 'PERF ' .. tostring(p:GetAttribute('QAPerf'))")[:1200], flush=True)
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    studio.run(f"local p = game:GetService('Players'):GetPlayers()[1] p:SetAttribute('AutoTest', nil) game:GetService('ServerStorage'):SetAttribute('TestRun', 'home{random.randrange(10 ** 6)}') "
               "for _ = 1, 40 do if p:GetAttribute('ActiveState') == 'Hub' then break end task.wait(0.2) end return 1", "Server")
    time.sleep(1.5)
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        print("NO VIDEO", r[-300:])
        return None
    clip = OUT / f"{ARGS[0]}_{DEV}_{name}.mp4"
    shutil.copyfile(m[1].replace("\\\\", "\\"), clip)
    return [str(clip), "", str(clip.with_suffix(".jpg"))]


def play_flight(name, st):
    """a film of the stage Cine/FlightFilm: it tells its name (FilmName) and its shots (FilmLog) itself"""
    if m := re.search(r"_t(\d+)$", name):
        import flight_feel_lib as fl
        fl.POWER.setdefault(int(m[1]), 900000)
        fl.wing(int(m[1]))
    kind, which, more = flight_of(name)
    if kind == "event" and "_f" in more:
        return fly_event(name, which)
    where = {"home": "", "up": "", "opening": "", "tour": "", "reach": f"local p = game:GetService('Players'):GetPlayers()[1] for z = {which} - 1, {which} do for _, m in workspace.SkyCorridor.FloatingDecor['Zone_' .. z]:GetChildren() do if m:IsA('Model') then m:AddPersistentPlayer(p) end end end task.wait(4)", "visit": "local p = game:GetService('Players'):GetPlayers()[1] local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig) p.Character:PivotTo(W.StationCFrame('SkyTree') * CFrame.new(6, 3.4, -6) * CFrame.Angles(0, math.pi, 0)) task.wait(1.2)",
             "potion": "local p = game:GetService('Players'):GetPlayers()[1] local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig) p.Character:PivotTo(W.StationCFrame('FrostStall') * CFrame.new(0, 4, -9) * CFrame.Angles(0, math.pi, 0)) task.wait(1.2)",
             "event": "local p = game:GetService('Players'):GetPlayers()[1] local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig) p.Character:PivotTo(W.ReturnPoint * CFrame.new(0, 3, 0)) task.wait(1)"}["event" if kind == "frostintro" else kind]
    if where:
        studio.run(where + " return 1", "Server")
    studio.run(LP + f"p:SetAttribute('QACalm', {'true' if '_r' in more else 'nil'}) p:SetAttribute('FilmLog', nil) p:SetAttribute('FilmName', nil) "
               + (f"p:SetAttribute('{'QATakeoff' if kind == 'up' else 'QAHome'}', {which}) " if kind in ("up", "home") else "") + f"p:SetAttribute('QAHomeScale', {'7' if '_b' in more else 'nil'}) return 1", "Client")
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    studio.run(C.PERF, "Client")
    pet = {"Saved": True, "Uid": "qa", "SpeciesId": "CloudPuppy", "Rarity": "Rare", "SizeTier": "Normal", "Scale": 1, "MutMod": "None", "IsNew": True, "OneIn": 64}
    if "_b" in more:  # the largest pets there are
        pet |= {"SpeciesId": "NebulaDragon", "Rarity": "Mythic", "SizeTier": "Gargantuan", "Scale": 7}
    if kind == "up":
        studio.run((ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8"), "Server")
    elif kind == "event":
        studio.run(LP + f"p:SetAttribute('QASkyEvent', '{which}') return 1", "Client")
    elif kind == "visit":  # walking up to the Sky Tree, by the hut's own prompt: 0 the first of a session, 1 the short one
        studio.run(LP + f"p:SetAttribute('QACineFresh', true) p:SetAttribute('QATreeVisit', {which if which != '0' else 'nil'}) for _, d in workspace.HubIsland:GetDescendants() do "
                   "if d:IsA('ProximityPrompt') and d:GetAttribute('Station') == 'SkyTree' then d:InputHoldBegin() task.wait(0.1) d:InputHoldEnd() end end return 1", "Client")
    else:
        value = {"Film": "ReachFilm", "Args": {"Zone": int(which)}} if kind == "reach" else {"Film": "PotionFilm" if kind == "potion" else "FrostIntro", "Args": {}} if kind in ("potion", "frostintro") else {"Film": "OpeningFilm", "Args": {"Ask": True}} if kind == "opening" else {"Film": "HomecomingFilm", "Args": {"Pets": [pet], "Cash": 480, "Tour": True}} if kind == "tour" else {"Film": "HomecomingFilm", "Args": {"Pets": [pet], "Cash": 480}}
        studio.run(LP + f"p:SetAttribute('QAFlightFilm', nil) p:SetAttribute('QAFlightFilm', '{json.dumps(value)}') return 1", "Client")
    t0, t1, skip, asks = time.time(), None, "_k" in more, kind == "opening"
    while time.time() - t0 < (45 if kind == "opening" else 27):
        if asks and "<true>" in studio.run(LP + "return '<' .. tostring(p:GetAttribute('QAAsk')) .. '>'", "Client"):
            asks = False  # the film asks for its flight: the server starts one
            studio.run((ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8"), "Server")
        on = "<nil>" not in studio.run(LP + "return '<' .. tostring(p:GetAttribute('FilmName')) .. '>'", "Client")
        if on and not t1:
            t1 = time.time()
        elif t1 and not on or not t1 and time.time() - t0 > 14:
            break
        if t1 and skip and time.time() - t1 > 1.4:
            skip = False
            click(name)
        time.sleep(0.2)
    if which == "Frost":  # 'none' and not '': with that the server's own events would come in
        time.sleep(2.5)
        studio.run(LP + "p:SetAttribute('QASkyEvent', 'none') return 1", "Client")
        time.sleep(5)
    time.sleep(1)
    raw = C.last(LP + "local f, o = workspace:FindFirstChild('ClientFlightFilm'), {} for _, c in if f then f:GetChildren() else {} do if not c:FindFirstChildWhichIsA('ParticleEmitter', true) then table.insert(o, c.Name) end end "
                 "local h = p.Character and p.Character:FindFirstChildOfClass('Humanoid') return string.format('%s | camera %s | things left: %s%s', tostring(p:GetAttribute('FilmLog')), workspace.CurrentCamera.CameraType.Name, table.concat(o, ' '), if h and (h.PlatformStand or h.Sit) then ' | HE IS LIMP' else '')")
    if kind == "up":  # he flies on
        raw = raw.replace(" | HE IS LIMP", "")
    perf = C.last(LP + "p:SetAttribute('QAPerf', 'end') task.wait(0.3) return 'PERF ' .. tostring(p:GetAttribute('QAPerf'))")
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    if kind == "visit":  # its window is open now
        studio.run(LP + "p:SetAttribute('QATreeVisit', nil) p:SetAttribute('QAOpenScreen', 'SkyTree') p:SetAttribute('QAOpenScreen', '') return 1", "Client")
    studio.run(LP + "p:SetAttribute('QACalm', nil) p:SetAttribute('QATakeoff', nil) p:SetAttribute('QAHome', nil) p:SetAttribute('QASkyEvent', '" + ("none" if which == "Frost" else "") + "') return 1", "Client")
    if kind in ("up", "opening"):
        studio.run(f"local p = game:GetService('Players'):GetPlayers()[1] p:SetAttribute('AutoTest', nil) game:GetService('ServerStorage'):SetAttribute('TestRun', 'home{random.randrange(10 ** 6)}') "
                   "for _ = 1, 40 do if p:GetAttribute('ActiveState') == 'Hub' then break end task.wait(0.2) end return 1", "Server")
        time.sleep(1.5)
    elif kind == "event":
        time.sleep(3)
    print("CASE", name, "began" if t1 else "DID NOT BEGIN", raw, "\n ", perf[:1200], flush=True)
    st["films"] += 1
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        print("NO VIDEO", r[-300:])
        return None
    clip = OUT / f"{ARGS[0]}_{DEV}_{name}.mp4"
    shutil.copyfile(m[1].replace("\\\\", "\\"), clip)
    lengths = re.findall(r"\b\d+ (\d+\.\d\d)\b", raw.split("| shots", 1)[-1].split(" | camera")[0])
    return [str(clip), "[" + " ".join(lengths) + "]", str(clip.with_suffix(".jpg"))]


def giants_of(name):
    m = re.fullmatch(r"giants(\d*)(_come|_bend)?(_n\d+)?(_r)?((?:_[A-Z][\w-]+)?)", name)
    if not m:
        return None
    n = int(m[1] or 1)
    q = {"From": 20 * n - 19, "To": 20 * n, "Beats": {"_come": ["come", "roar"], "_bend": ["bend"]}.get(m[2], ["shade", "bend", "hero"]), "N": int((m[3] or "_n0")[2:]), "Mix": True, "Calm": bool(m[4]), "Phone": DEV.startswith("phone")}
    if m[5]:
        q.update(Only=m[5][1:].split("-"), Beats=["shade", "come", "bend", "roar", "hero"], Hold=0.5)
    return q


def play_giants(name, st):
    q = giants_of(name)
    review_play.front()
    src = (ROOT / "tools" / "lookup_probe.luau").read_text(encoding="utf-8")
    studio.run(LP + f"local old = p.PlayerScripts:FindFirstChild('LookProbe') if old then old:Destroy() end p:SetAttribute('LookProbe', {json.dumps(json.dumps(q))}) return 1", "Client")
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    studio.run(LP + f"local s = Instance.new('LocalScript') s.Name, s.Source, s.Parent = 'LookProbe', {studio.lstr(src)}, p.PlayerScripts return 1", "Client")
    t0 = time.time()
    while time.time() - t0 < 60 and "done" not in studio.run(LP + "return tostring(p:GetAttribute('LookProbe'))", "Client"):
        time.sleep(0.5)
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    st["films"] += 1
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        print("NO VIDEO", r[-300:])
        return None
    clip = OUT / f"{ARGS[0]}_{DEV}_{name}.mp4"
    shutil.copyfile(m[1].replace("\\\\", "\\"), clip)
    print("CASE", name, f"{time.time() - t0:.0f} s", flush=True)
    return [str(clip), None, ""]


def play_reveal(name, st):
    q, part, skip = reveal_of(name)
    lawn()
    studio.run(LP + f"p:SetAttribute('QARevealFrom', {chr(39) + q.pop('From', 'hero') + chr(39) if part == 'end' or 'From' in q else 'nil'}) return 1", "Client")
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    t0, marks, state = time.time(), [], ""
    studio.run(C.PERF, "Client")
    go = LP + SHOTS.replace("__MARK__", "RevealFilmShot") + f"p:SetAttribute('QARevealFilm', '') task.wait(0.3) p:SetAttribute('QARevealFilm', '{json.dumps(q)}') return 1"
    studio.run(go, "Client")
    again = 1
    while time.time() - t0 < 32:
        raw = C.last(LP + "return tostring(p:GetAttribute('RevealFilmState')) .. '|' .. tostring(p:GetAttribute('QAShots'))")
        state, marks = raw.split("|")[0], [x.split("=")[0] for x in raw.split("|")[-1].split() if "=" in x]
        if not marks and time.time() - t0 > 7 * (2 - again):
            if not again:
                break
            print("  did not begin: once more", name, state, studio.run(LP + "local r = p.Character and p.Character:FindFirstChild('HumanoidRootPart') return tostring(p:GetAttribute('ActiveState')) .. ' ' .. tostring(r and r.Position)", "Client")[-80:], flush=True)
            again = 0
            studio.run(go, "Client")
        if marks and skip and time.time() - t0 > 6 + 7 * (1 - again):
            skip = False
            click(name)
        if state == "done" or marks and (marks[-1] == "end" or part == "ramp" and marks[-1].startswith("world")):
            break
        time.sleep(0.25)
    time.sleep(1)
    raw = C.last(LP + "return tostring(p:GetAttribute('QAShots')) .. ' now=' .. string.format('%.3f', os.clock())")
    perf = C.last(LP + "p:SetAttribute('QAPerf', 'end') task.wait(0.3) return 'PERF ' .. tostring(p:GetAttribute('QAPerf'))")
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    studio.run(LP + "p:SetAttribute('QARevealFilm', '') p:SetAttribute('QARevealFrom', nil) task.wait(1.5) return 1", "Client")
    left = C.last(LP + "local o = {} for _, n in { 'RevealFilm', 'AerialFX', 'RescueStormClouds', 'PickStage' } do local f = workspace:FindFirstChild(n) if f and #f:GetChildren() > 0 then table.insert(o, n) end end return 'left in the world: ' .. table.concat(o, ' ')")
    at = [(a, float(b)) for a, b in (x.split("=") for x in raw.split() if "=" in x)]
    shots = [(a, round(c - b, 2)) for (a, b), (_, c) in zip(at, at[1:]) if a not in ("end", "now")]
    print("CASE", name, f"{sum(x for _, x in shots):.2f} s:", ", ".join(f"{a} {b:.2f}" for a, b in shots) or "DID NOT BEGIN", "|", left, "\n ", perf[:1500], flush=True)
    st["films"] += 1
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        print("NO VIDEO", r[-300:])
        return None
    clip = OUT / f"{ARGS[0]}_{DEV}_{name}.mp4"
    shutil.copyfile(m[1].replace("\\\\", "\\"), clip)
    return [str(clip), "[" + " ".join(f"{b:.2f}" for _, b in shots) + "]", str(clip.with_suffix(".jpg"))]


def play(name, st):
    way = re.search(r"_v(\d)", name)  # which of a film's versions (they take turns in the game): the film reads QAFilmWay
    studio.run(LP + f"p:SetAttribute('QAFilmWay', {way[1] if way else 'nil'}) return 1", "Client")
    if case_of(name) == {"Cover": 1}:
        return play_cover(name, st)
    if re.match(r"bag3?(_|$)", name):
        return play_bag(name, st)
    if flight_of(name):
        return play_flight(name, st)
    if greet_of(name):
        return play_greet(name, st)
    if pick_of(name):
        return play_pick(name, st)
    if giants_of(name):
        return play_giants(name, st)
    if reveal_of(name):
        return play_reveal(name, st)
    if land_of(name):
        return play_land(name, st)
    if fall_of(name):
        return play_fall(name, st)
    q = json.dumps(case_of(name))
    lawn()
    wing = re.match(r"\d+", name)
    if wing:  # as at a purchase: the film finds him with the pair before it on his back
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{max(1, int(wing[0]) - 1)}:900000') task.wait(1.6) return 1", "Server")
    studio.run(LP + "p:SetAttribute('QACineFresh', true) return 1", "Client")
    if name.endswith("_r"):
        studio.run(LP + "p:SetAttribute('QAReduced', true) return 1", "Client")
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    t0 = time.time()
    studio.run(C.PERF, "Client")
    studio.run(LP + f"p:SetAttribute('QACineMarks', '') p:SetAttribute('QAFilm', '') p:SetAttribute('QACine', '') task.wait(0.1) p:SetAttribute('QACine', {q!r}) return 1", "Client")
    if wing:  # ... and the server hands the new one over when it has begun (HubServer.BuyWing)
        studio.run(f"task.wait(1) game:GetService('ServerStorage'):SetAttribute('TestWing', '{wing[0]}:900000') return 1", "Server")
    began, t1, skip = False, t0, name.endswith("_k")
    while time.time() - t0 < 120:
        s = studio.run(LP + "return '<' .. tostring(p:GetAttribute('CineState')) .. '>'", "Client")
        on = "<>" not in s and "<nil>" not in s
        if on and not began:
            began, t1 = True, time.time()
        elif began and not on or not began and time.time() - t0 > 12:
            break
        if began and skip and time.time() - t1 > 3:
            skip = False
            click(name)
        time.sleep(0.3)
    raw = C.last(LP + "task.wait(0.3) p:SetAttribute('QAReduced', nil) local r = p.Character and p.Character:FindFirstChild('HumanoidRootPart') local h = p.Character:FindFirstChildOfClass('Humanoid') "
                 "return string.format('film=[%s] marks=%s cam=%s walk=%s at=%s left in the world: %s', tostring(p:GetAttribute('QAFilm')), tostring(p:GetAttribute('QACineMarks')), workspace.CurrentCamera.CameraType.Name, "
                 "tostring(h and h.WalkSpeed), tostring(r and r.Position), (function() local o = {} for _, c in workspace:GetChildren() do if c.Name:sub(1, 3) == 'Set' or c.Name == 'FilmFX' then table.insert(o, c.Name) end end return table.concat(o, ' ') end)())")
    perf = C.last(LP + "p:SetAttribute('QAPerf', 'end') task.wait(0.3) return 'PERF ' .. tostring(p:GetAttribute('QAPerf'))")
    r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
    print("CASE", name, "began" if began else "DID NOT BEGIN", raw, "\n ", perf[:1500], flush=True)
    st["films"] += 1
    m = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    if not m:
        print("NO VIDEO", r[-300:])
        return None
    clip = OUT / f"{ARGS[0]}_{DEV}_{name}.mp4"
    shutil.copyfile(m[1].replace("\\\\", "\\"), clip)
    line = re.search(r"film=\[(.*?\].*?)\] marks", raw)
    return [str(clip), line and line[1], str(clip.with_suffix(".jpg"))]


def inside():
    studio_win.run("show")
    want = [a for a in ARGS[1:] if case_of(a)]
    st = begin()
    made, go_on = [], False
    try:
        studio.run(LP + "print('[LAB] job " + ARGS[0] + "') return 1", "Client")
        for mod in mods():
            src = file_of(mod).read_text(encoding="utf-8")
            known = src + ((CINE / "BossStage.luau").read_text(encoding="utf-8") if mod in bosses() else "")  # a boss holds on to the stage it was made with
            print("[lab]", mod, C.last(HOT.replace("__BOX__", file_of(mod).parent.relative_to(CINE.parent).as_posix()).replace("__NAME__", GUEST.get(mod, mod)).replace("__MD5__", hashlib.md5(known.encode()).hexdigest()).replace("__SRC__", studio.lstr(src))), flush=True)
        have = json.loads(PACKS.read_text()) if PACKS.exists() else {}
        for pack in packs():
            aid = have[pack][1]
            if st["packs"].get(pack) != aid:
                out = C.last(LOAD.replace("__ID__", str(aid)).replace("__NAME__", f"FilmSet_{pack}"), "Server")
                out += " " + swap.stage(pack, aid, "Server")[-400:]
                print("[lab] models", pack, aid, out, flush=True)
                if "OK " in out:
                    st["packs"][pack] = aid
                    time.sleep(1.5)  # on their way to the client
                    if pack == "Boreas":  # 420 studs away the automatic fidelity would melt him; in the place it is done by tools/art/boreas.py install
                        for side in ("Server", "Client"):
                            studio.run("for _, m in game:GetService('ReplicatedStorage').Assets.FilmSets.Boreas:GetDescendants() do if m:IsA('MeshPart') then m.RenderFidelity = Enum.RenderFidelity.Precise end end return 1", side)
        for which in sorted({f[1] for f in map(flight_of, want) if f and f[0] == "event"}):
            arrival, sky = ((CINE.parent / "Flight" / f"{m}.luau").read_text(encoding="utf-8") for m in ("EventArrival", "EventSky"))
            print("[lab] sky", which, C.last(SKY.replace("__WHICH__", which).replace("__START__", studio.lstr(SKY_START)).replace("__ARRIVAL__", studio.lstr(arrival)).replace("__SKY__", studio.lstr(sky))), flush=True)
        if OPTS.get("wing"):
            import flight_feel_lib as fl
            fl.POWER.setdefault(int(OPTS["wing"]), 900000)
            fl.wing(int(OPTS["wing"]))
        for name in want:
            made.append(play(name, st))
            if OPTS.get("scan"):
                film_scan.fetch(f"{ARGS[0]}_{DEV}_{name}")
        rows = [x for x in studio.call("get_console_output", {}).splitlines() if x.strip()]
        rows = rows[max((i for i, x in enumerate(rows) if "[LAB] job" in x), default=0) + 1:]
        bad = [x[:300] for x in rows if re.search(r"error|Stack Begin|attempt to|unknown sound|\[FallFilm\]|\[WakeReveal\]|\[HorizonFilm\]|\[RevealFilm\] \w+ [\w ]+:(?! knocks)|RareWorldKit|\[Cinematics\]|\[Sets\]|\[BossFilm\]|\[PetToBag\]|\[Cine\]|warn", x, re.I) and not re.search(r"TeamCreate|QACine|asset content representation|vfx_\w+ failed", x)]
        bad += [rows[i - 1][:300] for i, x in enumerate(rows) if "Stack Begin" in x and i]  # what a trace is about stands before it
        print("errors and warnings", len(bad), *bad[-14:], sep="\n  ", flush=True)
        print(*[x[:900] for x in rows if " knocks " in x or "[LookProbe]" in x], sep="\n", flush=True)  # the lengths of the pet reveals, as the game counts them
        SESSION.write_text(json.dumps(st))
        waiting = [f.name for f in sorted(QUEUE.glob("*")) if time.time() - f.stat().st_mtime < 30] if QUEUE.exists() else []
        go_on = bool(waiting) and waiting[0].split("_")[1].startswith("lab-")
    finally:
        if not go_on:
            stop()
        (OUT / f"{ARGS[0]}_todo.json").write_text(json.dumps([m for m in made if m]))


def tiers():
    return sorted({int(m[1]) for a in ARGS[1:] if (m := re.fullmatch(r"(\d+)(_[srk])?", a))})


def file_of(mod):
    return next((d / f"{mod}.luau" for d in (CINE, CINE / "BossWays", CINE.parent / "Pets", CINE.parent / "Pets" / "RevealWorlds", CINE.parent / "UI") if (d / f"{mod}.luau").exists()), CINE / f"{mod}.luau")


def bosses():
    return list(dict.fromkeys(m[1] for a in ARGS[1:] if (m := re.match(r"boss_([A-Za-z]+)", a))))


def mods():
    own = ["WingStage"] * bool(tiers()) + [f"Sets{FILMS[t]}" for t in tiers() if t != 7] + ["HorizonFilm"] * any(map(land_of, ARGS[1:])) + ["FallStage", "FallAir", "FallFilm"] * any(map(fall_of, ARGS[1:]))
    own += ["RevealWayKit", "RevealWayRodeo", "RevealWayFire", "RevealWayRope", "RevealWays", "RevealRamp", "LastPictures", "Takes"] * any(map(reveal_of, ARGS[1:])) + ["PopWays"] * any(a.startswith("pop") for a in ARGS[1:]) + ["PickStage"] * any(map(pick_of, ARGS[1:]))
    own += ["LookUp", *(r for r in RARITIES if RARITIES.index(r) > 3 and any(re.match(rf"rv_{r}(_|$)", a) for a in ARGS[1:]))] * (any(giants_of(a) or reveal_of(a) for a in ARGS[1:]))
    own += [m for start, two in {"merge": "FusionWays SetsFusion", "colossal": "FusionWays SetsFusion", "unbox": "GiftWays SetsGift", "grand": "GiftWays SetsGift", "gift": "GiftWays SetsGift", "daily": "GiftWays SetsGift", "index": "SetsHall", "egg": "SetsEgg", "boss": " ".join(["BossStage", *bosses(), "SetsBoss"]), "callback": "SetsCallBack", "bundle": "SetsBundle"}.items()
            if any(a.startswith(start) for a in ARGS[1:]) for m in two.split()]
    kinds = {f[0] for f in map(flight_of, ARGS[1:]) if f}
    own += [m for kind, two in {"up": "TakeoffWays TakeoffFilm", "home": "HomeWays HomecomingFilm", "visit": "TreeFilm", "reach": "HorizonFilm ReachFilm", "event": "EventWays EventStorm EventEclipse EventFrost EventFilm", "potion": "PotionFilm", "frostintro": "EventWays EventFilm FrostIntro"}.items() if kind in kinds for m in two.split()] + [m for m in OPTS.get("mod", "").split(",") if m]
    return [m for m in dict.fromkeys(own) if file_of(m).exists()]


def packs():
    own = [FILMS[t] for t in tiers() if t != 7] + ["Boreas"] * any(a.startswith("event_Frost") for a in ARGS[1:]) + ["Boss" + b for b in bosses()] + [m for m in OPTS.get("pack", "").split(",") if m]
    return [p for p in dict.fromkeys(own) if (swap.DIR / f"Set{p}.glb").exists()]


def outside():
    if not re.fullmatch(r"[a-z0-9]+", ARGS[0]):
        raise SystemExit("the worker's name: small letters and digits only")
    if {"Sets", "Film", "Scenes"} & set(OPTS.get("mod", "").split(",")):
        raise SystemExit("the game holds on to the Sets, Film and Scenes it began with: sync those (tools/studio.py sync) and start fresh")
    strange = [a for a in ARGS[1:] if "=" not in a and a != "fresh" and not case_of(a)]
    if strange or not any(case_of(a) for a in ARGS[1:]):
        raise SystemExit(f"no such case: {strange}")
    OUT.mkdir(parents=True, exist_ok=True)
    for t in tiers():
        if t != 7 and f"Sets{FILMS[t]}" not in mods():
            print(f"src/client/Cine/Sets{FILMS[t]}.luau is not there: tier {t} plays the Sky Forge")
    for mod in mods():
        out = subprocess.run([sys.executable, "tools/luau_blocks.py", str(file_of(mod))], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if "0 problems" not in out:
            raise SystemExit(out)
    if any(host in mods() for guest, host in GUEST.items() if guest in mods()):
        raise SystemExit("a boss and an egg in one job: the boss's film sits in the egg's place. Two jobs, please")
    for boss in bosses():  # its creature, its sign or its set's script is newer than the pack: the pack is built again
        if not (CINE / "BossWays" / f"{boss}.luau").exists():
            raise SystemExit(f"src/client/Cine/BossWays/{boss}.luau is not there")
        made, src = swap.DIR / f"SetBoss{boss}.glb", [ROOT / "assets" / "models" / "BeastsBoss" / f"{boss}.glb", *(ROOT / "tools" / "art").glob(f"boss*/*{boss}.py"), *(ROOT / "tools" / "art").glob(f"beasts_boss/sign_{boss}.py")]
        if not made.exists() or any(f.stat().st_mtime > made.stat().st_mtime for f in src):
            print("[lab] something newer than the pack, it is built again:", subprocess.run([sys.executable, "tools/art/turn.py", "tools/art/film_sets_boss.py", boss], cwd=ROOT, capture_output=True, text=True).stdout.split("PACK")[-1].strip()[:80], flush=True)
    for pack in packs():
        have = json.loads(PACKS.read_text()) if PACKS.exists() else {}
        md5 = hashlib.md5((swap.DIR / f"Set{pack}.glb").read_bytes()).hexdigest()
        if have.get(pack, [""])[0] != md5:
            aid = swap.upload(pack)
            if not aid:
                raise SystemExit(f"the models of {pack} did not upload")
            have = json.loads(PACKS.read_text()) if PACKS.exists() else {}
            have[pack] = [md5, aid]
            PACKS.write_text(json.dumps(have, indent=1))
            print("[lab] uploaded", pack, aid, flush=True)
    code = subprocess.run([sys.executable, "tools/studio_lock.py", f"lab-{ARGS[0]}", "--", sys.executable, "tools/film_lab.py", "--in", *ARGS], cwd=ROOT).returncode
    for clip, line, sheet in json.loads((OUT / f"{ARGS[0]}_todo.json").read_text()) if code == 0 else []:
        if line:
            mark(pathlib.Path(clip), line, pathlib.Path(sheet))
        else:
            print("the film printed no line of its own: look at", clip)
    raise SystemExit(code)


def film_begin(clip):
    """the second of the clip in which the film begins; a film too dark for C.film_start is found by its cuts"""
    return (None if ALIGN.search(clip.name) else C.film_start(clip)) or cuts(clip)


def mark(clip, line, sheet=None):
    """the sheets, and beside the clip where in it the film lies (for tools/film_alike.py)"""
    t0, m = film_begin(clip), re.search(r"\[([\d. ]+)\]", line)
    if t0 is not None and m:
        clip.with_suffix(".json").write_text(json.dumps({"start": round(float(t0), 3), "shots": [float(x) for x in m[1].split()]}))
    if sheet:
        C.shot_sheet(clip, line, sheet, t0)


ALIGN = re.compile(r"_(land|fall|rv|up|home|reach|event|potion|frostintro|visit|greet|boss)[\w-]*\.mp4$")  # films without the clouds that C.film_start looks for


def cuts(clip):
    """the second a film begins: where the lengths of its shots fit the jumps in the picture best"""
    if "_land" in clip.name:
        return 1.5  # one take without a cut; the run sets off 1.3 s before the gate, the recording a moment before that
    import numpy as np
    todo = OUT / f"{clip.name.split('_')[0]}_todo.json"
    line = next((v[1] for v in json.loads(todo.read_text()) if pathlib.Path(v[0]).name == clip.name), "") if todo.exists() else ""
    lengths = [float(x) for x in re.findall(r"[\d.]+", line or "")]
    raw = subprocess.run([C.FFMPEG, "-loglevel", "error", "-i", str(clip), "-vf", "fps=30,scale=64:36,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8)
    f = f[: len(f) // 2304 * 2304].reshape(-1, 36, 64)[:, 5:31].astype(float)
    d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    at = np.cumsum(lengths)[:-1]
    if not len(at):  # a film of one shot: the hardest cut before which there is room for it
        return (4 + int(d[3:max(len(d) - int(sum(lengths) * 30), 4)].argmax())) / 30 if lengths and len(d) > 3 else None
    fit = lambda k: sum(max(d[max(int(k + a * 30) - 1, 0):int(k + a * 30) + 2], default=0) for a in at)
    return max(range(3, max(len(d) - int(sum(lengths) * 30), 37) + 15), key=fit) / 30


def still(clip, seconds):
    clip = pathlib.Path(clip)
    t0 = film_begin(clip) or 0
    for s in seconds:
        out = clip.with_name(f"{clip.stem}_at{s}.jpg")
        subprocess.run([C.FFMPEG, "-y", "-loglevel", "error", "-ss", f"{t0 + float(s):.3f}", "-i", str(clip), "-map", "0:v:0", "-frames:v", "1", "-q:v", "3", str(out)], check=False)
        print(out)


def alive(worker):
    f = OUT / f"{worker}.pid"
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(f.read_text())) if f.exists() else 0
    code = ctypes.c_ulong()
    on = bool(handle) and ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code)) and code.value == 259
    made, rest = ctypes.c_ulonglong(), ctypes.c_ulonglong()
    if on and ctypes.windll.kernel32.GetProcessTimes(handle, ctypes.byref(made), ctypes.byref(rest), ctypes.byref(rest), ctypes.byref(rest)):
        on = made.value / 1e7 - 11644473600 < f.stat().st_mtime + 5  # Windows gives numbers out again: a process younger than the file is somebody else's
    if handle:
        ctypes.windll.kernel32.CloseHandle(handle)
    return bool(on)


def follow(worker):
    """prints what the job writes until it is over, or nine minutes are gone: a command that runs longer than ten is killed"""
    log, t0, seen = OUT / f"{worker}.log", time.time(), 0
    while True:
        here = alive(worker)
        text = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
        print(text[seen:], end="", flush=True)
        seen = len(text)
        over = re.search(r"\[lab\] job over (-?\d+)\s*$", text)
        if over or not here:
            raise SystemExit(int(over[1]) if over else "[lab] the job has gone without an end")
        if time.time() - t0 > 530:
            raise SystemExit(f"[lab] not done yet, it keeps its place in the line. Go on with: python tools/film_lab.py --wait {worker}")
        time.sleep(1)


def job():
    code = 1
    try:
        outside()
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else 0 if e.code is None else 1
        if isinstance(e.code, str):
            print(e.code)
    finally:
        print(f"[lab] job over {code}", flush=True)


def begin_job(worker):
    OUT.mkdir(parents=True, exist_ok=True)
    if alive(worker):
        raise SystemExit(f"a job of {worker} is still on its way: python tools/film_lab.py --wait {worker}")
    with open(OUT / f"{worker}.log", "w", encoding="utf-8") as log:
        p = subprocess.Popen([sys.executable, "-u", __file__, "--job", *ARGS], cwd=ROOT, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT,
                             env={**os.environ, "PYTHONIOENCODING": "utf-8"}, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW)
    (OUT / f"{worker}.pid").write_text(str(p.pid))
    follow(worker)


if ARGS[0] == "--stop":
    stop()
elif ARGS[0] == "--wait":
    follow(ARGS[1])
elif JOB:
    job()
elif ARGS[0] == "--still":
    still(ARGS[1], ARGS[2:])
elif INSIDE:
    inside()
else:
    begin_job(ARGS[0])
