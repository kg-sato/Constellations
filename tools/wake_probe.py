"""Coordinator only (starts and stops Play). The wake-up landing's odd endings (Day 10, Pets/WakeReveal): skipped in the
fall and in the wake-up, aborted in every phase, no pet, late data, data that never comes, replaced by a newer reveal,
five pets, and Reduced Motion. After each one the place, the clouds, the eyelids, the veil, the blur and the reveal pets
must be gone, the wind silent, the body drawn and free in the hub, and its joints back with the Animator.
    python tools/wake_probe.py [word in a case's name ...]"""
import json, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

LP = "local p = game:GetService('Players').LocalPlayer "
WANT = sys.argv[1:]


def pet(sp, rar, new=True):
    return {"Uid": "", "SpeciesId": sp, "Rarity": rar, "SizeTier": "Normal", "Scale": 1, "MutMod": "None", "IsNew": new, "OneIn": 9}


def payload(pets, zone=1):
    return json.dumps({"FinalS": 2000, "ZoneId": zone, "RolledPets": pets, "NewIndexIds": [], "Breakthrough": None, "Rewards": {"Stardust": 10, "WingPower": 5}})


def client(code):
    return studio.run(LP + code, "Client").strip().splitlines()[-1]


def start(pl, late=0):
    return f"p:SetAttribute('QA_RevealDelay', {late}) p:SetAttribute('QARevealMarks', '') p:SetAttribute('QAReveal', '') task.wait(0.1) p:SetAttribute('QAReveal', '{pl}') "


SKIP = "p:SetAttribute('QAPress', '') task.wait() p:SetAttribute('QAPress', 'RevealUI.SkipHolder.Skip') "
ABORT = "p:SetAttribute('QAReveal', 'abort') task.wait(1.5) "
WAIT = ("local t = os.clock() while os.clock() - t < 40 do local m = p:GetAttribute('QARevealMarks') "
        "if type(m) == 'string' and string.find(m, 'continue=', 1, true) then break end task.wait(0.1) end task.wait(2) ")
STATE = """local left, pets = {}, 0
for _, d in workspace:GetChildren() do if string.find(d.Name, 'LandingGround') or string.find(d.Name, 'Wake') or d.Name == 'AerialFX' then table.insert(left, d.Name) end end
for _, d in workspace.CurrentCamera:GetChildren() do if string.sub(d.Name, 1, 4) == 'Wake' then table.insert(left, d.Name) end end
for _, d in p.PlayerGui:GetDescendants() do if (d.Name == 'Veil' or d.Name == 'LidTop' or d.Name == 'LidBottom' or d.Name == 'Eye' or d.Name == 'OddsLine') and d:IsA('GuiObject') and d.Visible then table.insert(left, d.Name) end end
for _, d in game:GetService('SoundService'):GetDescendants() do if d:IsA('Sound') and d.Name == 'FallWind' and d.IsPlaying and d.Volume > 0.01 then table.insert(left, 'FallWind') end end
for _, d in workspace:GetDescendants() do if d.Name == 'Blob' or d.Name == 'Silhouette' then pets += 1 end end
for _, d in p.Character:GetDescendants() do if d:IsA('BasePart') and d.LocalTransparencyModifier > 0.5 then table.insert(left, 'hidden body') break end end
if game.Lighting:FindFirstChild('RevealGrade') then table.insert(left, 'RevealGrade') end
local h, r = p.Character:FindFirstChildOfClass('Humanoid'), p.Character.HumanoidRootPart
return `left=[{table.concat(left, ',')}] pets={pets} stand={h.PlatformStand} up={string.format('%.2f', r.CFrame.UpVector.Y)} y={math.floor(r.Position.Y)} marks={p:GetAttribute('QARevealMarks')}`"""
fails = 0


def check(name, code, want="", rule=None):
    """want = a mark that must be there; rule(marks) = None or what is wrong"""
    global fails
    if WANT and not any(w in name for w in WANT):
        return
    raw = client(code + STATE)
    marks = {k: float(v) for k, v in re.findall(r"(\w+)=(-?[\d.]+)", raw.split("marks=", 1)[-1])}
    y = re.search(r" y=(-?\d+)", raw)
    up = re.search(r" up=(-?[\d.]+)", raw)
    bad = []
    if "left=[] pets=0 stand=false" not in raw:
        bad.append("something is left")
    if not y or not -5 < float(y.group(1)) < 40 or float(up.group(1)) < 0.9:
        bad.append("not standing in the hub")
    if want and want not in marks:
        bad.append(f"no {want} mark")
    if rule and marks:
        bad += [x for x in [rule(marks)] if x]
    fails += bool(bad)
    print("FAIL" if bad else "PASS", name, bad or "", raw, flush=True)


print("play", studio.call("start_stop_play", {"is_start": True})[-20:], flush=True)
try:
    for _ in range(30):
        if client("return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
            break
        time.sleep(2)
    time.sleep(2)
    client("p:SetAttribute('QA_RevealStyle', 'Wake') return 1")
    two = payload([pet("SkyChick", "Common"), pet("CosmicLion", "Legendary")])
    one = payload([pet("StormDragon", "Mythic")], 3)
    check("skip in the fall", start(two) + "task.wait(1.4) " + SKIP + WAIT, "summary", lambda m: None if m.get("open", 99) < 3.2 else f"eyes open at {m.get('open')}")
    check("skip in the wake-up", start(two) + "task.wait(5.5) " + SKIP + WAIT, "summary", lambda m: None if m["summary"] < 7 else f"summary at {m['summary']}")
    check("both skips", start(one) + "task.wait(1) " + SKIP + "task.wait(1.6) " + SKIP + WAIT, "summary", lambda m: None if m["summary"] < 4.5 else f"summary at {m['summary']}")
    for at, where in ((1.5, "fall"), (3.6, "black"), (5.2, "eyes"), (7.5, "rise"), (10, "set-piece")):
        check(f"abort in the {where}", start(one) + f"task.wait({at}) " + ABORT)
    check("no pet", start(payload([])) + WAIT, "summary")
    check("five pets", start(payload([pet("SkyChick", "Common"), pet("CloudPuppy", "Rare"), pet("PrismFox", "Uncommon"), pet("ThunderOwl", "Rare"), pet("GalaxyShark", "Epic")], 5)) + WAIT, "pet5")
    check("late data", start(one, 5) + WAIT, "summary", lambda m: None if 5 <= m["open"] < 7.5 else f"eyes open at {m['open']}")
    check("data never comes", start(one, 99) + "task.wait(9) " + ABORT, "black", lambda m: "eyes opened without data" if "open" in m else None)
    check("replaced in the fall", start(one) + "task.wait(1.5) " + start(two) + WAIT, "summary")
    check("replaced in the wake-up", start(one) + "task.wait(6) " + start(two) + WAIT, "summary")
    setting = "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { ReducedMotion = %s }) task.wait(1.5) "
    check("reduced motion", setting % "true" + start(two) + WAIT, "summary")
    client(setting % "false" + "return 1")
    con = studio.call("get_console_output", {})
    errs = [x for x in con.splitlines() if re.search(r"error|Stack Begin|attempt to|reveal failed|did not spawn", x, re.I) and "TeamCreate" not in x]
    fails += len(errs)
    print("errors", len(errs), [re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x) for x in errs[-5:]])
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-20:])
print("fails =", fails)
