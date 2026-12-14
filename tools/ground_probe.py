"""Coordinator only (starts and stops Play). The ground reveal's odd endings (Day 9, Pets/GroundReveal): skipped at the
start, aborted in the plunge, replaced by a newer reveal, and Reduced Motion. After each one the isle must be gone, the
hidden corridor decor back, the reveal pets cleared and the character free in the hub.
    python tools/ground_probe.py"""
import json, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

LP = "local p = game:GetService('Players').LocalPlayer "


def pet(sp, rar, new=True):
    return {"Uid": "", "SpeciesId": sp, "Rarity": rar, "SizeTier": "Normal", "Scale": 1, "MutMod": "None", "IsNew": new, "OneIn": 9}


def payload(pets):
    return json.dumps({"FinalS": 2000, "ZoneId": 1, "RolledPets": pets, "NewIndexIds": [], "Breakthrough": None, "Rewards": {"Stardust": 10, "WingPower": 5}})


def client(code):
    return studio.run(LP + code, "Client").strip().splitlines()[-1]


START = "p:SetAttribute('QARevealMarks', '') p:SetAttribute('QAReveal', '') task.wait(0.1) p:SetAttribute('QAReveal', '%s') "
WAIT = ("local t = os.clock() while os.clock() - t < 30 do local m = p:GetAttribute('QARevealMarks') "
        "if type(m) == 'string' and string.find(m, 'continue=', 1, true) then break end task.wait(0.1) end task.wait(1.5) ")
STATE = """local isle, hidden, pets = 0, 0, 0
for _, d in workspace:GetChildren() do if string.sub(d.Name, 1, 13) == 'LandingGround' or d.Name == 'AerialFX' then isle += 1 end end
local c = workspace:FindFirstChild('SkyCorridor')
for _, d in (if c then c:GetDescendants() else {}) do if d:IsA('BasePart') and d.LocalTransparencyModifier > 0.5 then hidden += 1 end end
for _, d in workspace:GetDescendants() do if d.Name == 'Blob' or d.Name == 'Silhouette' then pets += 1 end end
local h = p.Character:FindFirstChildOfClass('Humanoid')
return `isle={isle} hidden={hidden} pets={pets} stand={h.PlatformStand} y={math.floor(p.Character.HumanoidRootPart.Position.Y)} marks={p:GetAttribute('QARevealMarks')}`"""
fails = 0


def check(name, raw, want=""):
    global fails
    good = "isle=0 hidden=0 pets=0 stand=false" in raw and want in raw and -5 < float(re.search(r" y=(-?\d+)", raw).group(1)) < 40
    fails += not good
    print("PASS" if good else "FAIL", name, raw, flush=True)


print("play", studio.call("start_stop_play", {"is_start": True})[-20:], flush=True)
try:
    for _ in range(30):
        if client("return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
            break
        time.sleep(2)
    time.sleep(2)
    client("p:SetAttribute('QA_RevealStyle', 'Ground') return 1")  # Day 10 plays the wake-up by default
    known = payload([pet("SkyChick", "Common", False), pet("CosmicLion", "Legendary", False)])
    skip = client("local g = p.PlayerGui:FindFirstChild('RevealUI', true) local out = {} for _, d in g:GetDescendants() do if d:IsA('GuiButton') then table.insert(out, d:GetFullName()) end end return table.concat(out, ' ')")
    path = next((x.split("PlayerGui.", 1)[1] for x in skip.split() if "kip" in x), "")
    for at in (0.3, 2.6):
        check(f"skip at {at} s", client(START % known + f"task.wait({at}) p:SetAttribute('QAPress', '') p:SetAttribute('QAPress', '{path}') " + WAIT + STATE), "summary=")
    one = payload([pet("StormDragon", "Mythic")])
    check("abort in the plunge", client(START % one + "task.wait(1.2) p:SetAttribute('QAReveal', 'abort') task.wait(1.5) " + STATE))
    check("abort in the hero beat", client(START % one + "task.wait(9) p:SetAttribute('QAReveal', 'abort') task.wait(1.5) " + STATE))
    check("no pet", client(START % payload([]) + WAIT + STATE), "impact=")
    sky = client("local s = game.Lighting:FindFirstChildOfClass('Sky') local a = s.SkyboxOrientation task.wait(5) return tostring((s.SkyboxOrientation - a).Magnitude)")
    fails += float(sky) < 0.5
    print("PASS" if float(sky) >= 0.5 else "FAIL", "sky drift over 5 s, degrees", sky, flush=True)
    check("replaced by a newer reveal", client(START % one + "task.wait(5) " + START % payload([pet("CloudPuppy", "Rare")]) + WAIT + STATE), "summary=")
    con = studio.call("get_console_output", {})
    errs = [x for x in con.splitlines() if re.search(r"error|Stack Begin|attempt to|reveal failed", x, re.I) and "TeamCreate" not in x]
    fails += len(errs)
    print("errors", len(errs), [re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x) for x in errs[-5:]])
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-20:])
print("fails =", fails)
