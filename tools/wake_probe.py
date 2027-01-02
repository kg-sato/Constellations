"""Coordinator only (starts and stops Play, about 6 min). The landing's odd endings (Pets/WakeReveal, Pets/FallFilm; written anew 2026-12-22
for the film): skipped early and late, stopped in every part of it, a cloud picked and the way home, no offer, no pet, late data,
data that never comes, replaced by a newer landing, Fast Cutscenes, and Reduced Motion. After each one the film's set, the section's plain,
the clouds, the colours and lens of the film, the ring and the closing clouds must be gone, the wind silent, the body drawn and free in
the hub.
    python tools/wake_probe.py [word in a case's name ...]"""
import json, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
WANT, sys.argv = sys.argv[1:], sys.argv[:1]  # the other tools read their own arguments at import
from film_sheet import READY, SAVE, START, seed  # noqa: E402
from save_shots import CLOUDS, LEGEND, SMALL, client, landing_json, result_code  # noqa: E402

RUN, fails = 0, 0


def start(pl, late=0):
    return f"p:SetAttribute('QA_RevealDelay', {late}) " + START % pl


def short(late=0, n=5):
    """a landing with three clouds to pick from: the 1st plays whole, the 2nd short, from the 3rd on the crash alone"""
    global RUN
    RUN += 1
    return start(landing_json(f"wake{RUN}", n, 50, CLOUDS), late)


def old(*pets):
    """a landing without an offer (an old save's)"""
    rolled = [{"Uid": "", "SpeciesId": sp, "Rarity": rar, "SizeTier": "Normal", "Scale": 1, "MutMod": "None", "IsNew": True, "OneIn": 9} for sp, rar in pets]
    return start(json.dumps({"FinalS": 2000, "ZoneId": 3, "RolledPets": rolled, "NewIndexIds": [], "Breakthrough": None, "Rewards": {"Stardust": 10, "WingPower": 5}}))


def until(mark, cap=30):
    return f"do local t = os.clock() while os.clock() - t < {cap} and not string.find(' ' .. tostring(p:GetAttribute('QARevealMarks')), ' {mark}=', 1, true) do task.wait(0.05) end end "


def setting(key, on):
    client("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { %s = %s }) task.wait(1.5) return 1" % (key, on))


SKIP = "p:SetAttribute('QARescueTap', '') p:SetAttribute('QARescueTap', 'skip') "
ABORT = "p:SetAttribute('QAReveal', 'abort') task.wait(1.5) "
STATE = """local left, pets, who, L = {}, 0, '', game:GetService('Lighting')
for _, d in workspace:GetChildren() do if table.find({ 'FallStage', 'FallFilm', 'BlockFx', 'Meteors', 'RescueStormClouds', 'PickStage', 'WakeSet', 'AerialFX' }, d.Name) or string.find(d.Name, 'LandingGround') then table.insert(left, d.Name) end end
for _, d in workspace.CurrentCamera:GetChildren() do if string.sub(d.Name, 1, 4) == 'Wake' then table.insert(left, d.Name) end end
for _, n in { 'FilmGrade', 'FilmWhip', 'FilmFocus', 'FallShock', 'RevealGrade' } do if L:FindFirstChild(n) then table.insert(left, n) end end
for _, n in { 'WakeFlash', 'QteUI', 'CloudCover' } do local g = p.PlayerGui:FindFirstChild(n) if g and g.Enabled then table.insert(left, n) end end
for _, d in game:GetService('SoundService'):GetDescendants() do if d:IsA('Sound') and (d.Name == 'FallWind' or d.Name == 'GlideWind') and d.IsPlaying and d.Volume > 0.01 then table.insert(left, d.Name) end end
for _, d in workspace:GetDescendants() do if d.Name == 'Blob' or d.Name == 'Silhouette' then pets += 1 who ..= ' ' .. string.gsub(d:GetFullName(), ' ', '_') end end
for _, d in p.Character:GetDescendants() do if d:IsA('BasePart') and d.LocalTransparencyModifier > 0.5 then table.insert(left, 'hidden body') break end end
local h, r = p.Character:FindFirstChildOfClass('Humanoid'), p.Character.HumanoidRootPart
return `left=[{table.concat(left, ',')}] pets={pets}{who} stand={h.PlatformStand} state={p:GetAttribute('ActiveState')} up={string.format('%.2f', r.CFrame.UpVector.Y)} y={math.floor(r.Position.Y)} marks={p:GetAttribute('QARevealMarks')}`"""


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
    elif rule:
        bad += [x for x in [rule(marks)] if x]
    fails += bool(bad)
    print("FAIL" if bad else "PASS", name, bad or "", raw, flush=True)


def took(a, b, low, high):
    return lambda m: None if low <= m[b] - m[a] <= high else f"{m[b] - m[a]:.1f} s from {a} to {b}, not {low} to {high}"


def main():
    global fails, RUN
    seed(SAVE[:-1] + ', "UnlockedIndexIds": {"SkyUnicorn": true, "RainbowPegasus": true}}')  # past the first flight; he has a Rare and a Legendary
    print("play", studio.call("start_stop_play", {"is_start": True})[-20:], flush=True)
    try:
        for _ in range(60):
            if client(READY).endswith("ready"):
                break
            time.sleep(2)
        time.sleep(2)
        check("skip in the crash", short() + until("film") + "task.wait(1.2) " + SKIP + until("pick") + "task.wait(1) " + ABORT, "skipFilm", took("film", "pick", 1.1, 2.2))
        check("no skip in the first second", short(n=2) + until("film") + "task.wait(0.8) " + SKIP + until("pick") + "task.wait(1) " + ABORT, "pick", lambda m: "skipped" if "skipFilm" in m else None)  # a last flap
        check("skip in the fire", short(n=2) + until("film") + "task.wait(2.3) " + SKIP + until("pick") + "task.wait(1) " + ABORT, "skipFilm", took("film", "pick", 2.2, 3.3))
        check("no skip on the first landing", short(n=1) + until("film") + "task.wait(1.6) " + SKIP + "task.wait(2) " + ABORT, "film", lambda m: "skipped" if "skipFilm" in m else None)
        for at, where in ((0.2, "closing clouds"), (0.9, "fall"), (1.6, "crash"), (2.3, "smoke"), (3, "last look")):
            check(f"stopped in the {where}", short(n=2) + f"task.wait({at}) " + ABORT)
        check("stopped in the pick", short() + until("pick") + "task.wait(1) " + ABORT, "pick", took("film", "pick", 2.7, 4.6))  # 2026-12-27: the comet, 3.2 s, a lucky one 4 s
        check("a cloud picked", short() + until("pick") + "task.wait(1) p:SetAttribute('QARescueTap', '') p:SetAttribute('QARescueTap', 'double:2') task.wait(0.4) " + result_code(f"wake{RUN}", [2])
              + until("stick", 60) + "task.wait(6) ", "hub", took("over", "stick", 1, 3))
        # 2026-12-25: a pet he has, no record, nothing rarer lost: its card and home; and one tap in a new pet's film ends it all
        known = start(landing_json(f"wake{RUN + 1}", 5, 50, SMALL).replace('"FinalS": 2000', '"FinalS": 1200'))
        check("a pet he has", known + until("pick") + "task.wait(1) p:SetAttribute('QARescueTap', '') p:SetAttribute('QARescueTap', 'double:3') task.wait(0.4) "
              + result_code(f"wake{RUN + 1}", [3], clouds=SMALL).replace('"IsNew": true', '"IsNew": false') + until("stick", 60) + "task.wait(6) ", "hub", took("tap", "leave", 1.4, 4.5))
        if not WANT or any(w in "one tap in the reveal" for w in WANT):  # a real click: the reveal's film does not listen to QARescueTap
            client(short(n=5) + until("pick") + "task.wait(1) p:SetAttribute('QARescueTap', '') p:SetAttribute('QARescueTap', 'double:2') task.wait(0.4) "
                   + result_code(f"wake{RUN}", [2]) + "task.wait(2) return 1")
            studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": 320, "y": 150}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
            check("one tap in the reveal", until("stick", 60) + "task.wait(6) ", "hub", took("tap", "leave", 2.5, 14))  # with the click's own way to Studio
        # 2027-01-02: a pet of its section's two rarest rarities gets the whole film, one of the two lowest the generic one (PetsConfig.Rung), any other the short cut
        for slot, clouds, rarity, length in ((3, CLOUDS, "Epic", "short"), (2, CLOUDS, "Rare", "short"), (2, LEGEND, "Legendary", "whole")):
            name = f"film length: a new {rarity} gets the {length} one"
            if WANT and not any(w in name for w in WANT):
                continue
            RUN += 1
            check(name, start(landing_json(f"wake{RUN}", 5, 50, clouds)) + until("pick") + f"task.wait(1) p:SetAttribute('QARescueTap', '') p:SetAttribute('QARescueTap', 'double:{slot}') task.wait(0.4) "
                  + result_code(f"wake{RUN}", [slot], clouds=clouds) + until("stick", 70) + "task.wait(14) ", "hub")
            said = re.findall(r"\[RevealFilm\] (\w+) (\w+)[^:]*: .*? = ([\d.]+) s of film", studio.call("get_console_output", {}))
            ok = bool(said) and said[-1][:2] == (rarity, length)
            fails += not ok
            print("PASS" if ok else "FAIL", name, said[-1:], flush=True)
        check("no offer", old(("SkyChick", "Common"), ("CosmicLion", "Legendary")) + until("stick", 50) + "task.wait(6) ", "hub")
        check("no pet", old() + until("stick", 50) + "task.wait(6) ", "hub")
        check("late data", short(5) + until("film") + "task.wait(1) " + ABORT, "film", lambda m: None if 5 <= m["film"] < 6 else f"the film began at {m['film']}")
        check("data never comes", short(99) + "task.wait(9) " + ABORT, "", lambda m: "a film without data" if "film" in m else None)
        check("replaced in the film", short(n=2) + "task.wait(2.5) " + short() + until("pick") + "task.wait(1) " + ABORT, "pick")
        check("replaced in the pick", short() + until("pick") + "task.wait(1) " + short() + until("pick") + "task.wait(1) " + ABORT, "pick")
        setting("FastCutscenes", "true")
        check("fast cutscenes", short() + until("pick") + "task.wait(1) " + ABORT, "pick", took("film", "pick", 1.3, 4.6))
        setting("FastCutscenes", "false")
        setting("ReducedMotion", "true")
        check("reduced motion", short() + until("pick") + "task.wait(1) " + ABORT, "pick", took("film", "pick", 2.4, 4.6))
        setting("ReducedMotion", "false")
        con = studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if re.search(r"error|Stack Begin|attempt to|reveal failed|did not spawn", x, re.I) and "TeamCreate" not in x]
        fails += len(errs)
        print("errors", len(errs), [re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x) for x in errs[-5:]])
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-20:])
        time.sleep(2)
        seed(None)
    print("fails =", fails)


if __name__ == "__main__":
    main()
