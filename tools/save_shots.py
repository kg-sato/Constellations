"""Coordinator only (starts and stops Play; Studio Play starts from a new save): frames of the first rescue's save.
Waits for the bubbles, double-clicks one (the Day 22 double-click save), then films the save cutscene as fast as
screen_capture allows. Holds qa/.play_lock while Play runs, so parallel workers never start Play at the same time.
    python tools/save_shots.py [tag] [slot] [device label] [offset]     (default: d22_save, 2, pc_16x9, 0)
Writes qa/<tag>/sNN_<seconds>.png, prints one line per frame, then the session's warnings and errors.

2026-12-19 (the after-fall remake against the storyboards qa/canvas/10-motion-storyboards/v2-*), 2026-12-20 the storm
clouds (v3-*, the sheets and timings v6):
    python tools/save_shots.py beats [device label] [film 0|1]          (default: pc_16x9, 1)
    python tools/save_shots.py resheet [device label]                    the sheets again from the last run's clips
One Play session. The new save's first (tutorial) landing is a real flight, played out with a double-click on cloud 1;
its marks time the storm from FlightClient's own stall. Then QAReveal landings (WakeReveal's taps through QARescueTap,
the server's results through QARescueResult): a first landing filmed whole in two clips (video_capture stops at 30 s;
the wild pets, the storm, the clue, the pick, the Epic cloud's clear, a call-back, NEW BEST, the tailwind home), a
Legendary fake-out and a fuse that runs out (the Timeout result clears its top cloud), each filmed with its storm, a
repeat landing skipped where it may be, and one under Reduced Motion with a swipe by hand. UIValidate runs on RescueUI at
the pick, the facts, CALL THEM BACK and the greeting. The sheets are placed by the clips' own cuts (ffmpeg scene
detection) and go to qa/canvas/1-rescue-loop/v6-<name>[-<device>].jpg with their canvas cards (.json); each beat against
its board time (ok within 0.05 s) goes to qa/save_beats/v6-beat-timing-<device>.json. Prints the marks and the session's
warnings and errors; everything also lands in qa/save_beats_<device>.json."""
import json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep, review_play  # noqa: E402
_argv, sys.argv = sys.argv, sys.argv[:1]  # first_run_shots reads its own arguments at import
from first_run_shots import ERRORS  # noqa: E402
sys.argv = _argv

ROOT = pathlib.Path(__file__).resolve().parents[1]
BEATS = len(sys.argv) > 1 and sys.argv[1] in ("beats", "resheet")
TAG = sys.argv[1] if len(sys.argv) > 1 and not BEATS else "d22_save"
SLOT = int(sys.argv[2]) if len(sys.argv) > 2 and not BEATS else 2
LABEL = (sys.argv[2] if BEATS else sys.argv[3]) if len(sys.argv) > (2 if BEATS else 3) else "pc_16x9"
FILM = not (BEATS and len(sys.argv) > 3 and sys.argv[3] == "0")
OFFSET = float(sys.argv[4]) if len(sys.argv) > 4 and not BEATS else 0  # seconds after the double click before the first frame
OUT = ROOT / "qa" / TAG
LOCK = ROOT / "qa" / ".play_lock"
CANVAS = ROOT / "qa" / "canvas" / "1-rescue-loop"
SHOTS = ROOT / "qa" / "save_beats"  # the extra frames (not canvas cards)
FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
LP = "local p = game:GetService('Players').LocalPlayer "

FIND = ("local m = game:GetService('Players').LocalPlayer:GetAttribute('QARevealMarks') "
        "return if type(m) == 'string' and string.find(' ' .. m, ' pick=', 1, true) then 'yes' else 'no'")  # the clouds' pick has begun
# the plugin thread may not send mouse input (VirtualInputManager needs RobloxScript), so the double click goes through
# the QA seam: CutsceneClient QARescueTap "double:n" -> WakeReveal.QATap -> OnTap(n) + OnDouble(n), the same path a click takes
DOUBLE = ("local p = game:GetService('Players').LocalPlayer p:SetAttribute('QARescueTap', '') "
          "p:SetAttribute('QARescueTap', 'double:%d') return 'double-clicked'")


def shot(name: str, out: pathlib.Path = OUT) -> None:
    path = out / f"{name}.png"
    os.environ["STUDIO_SHOT"] = str(path)
    studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})


def main():
    if studio.playing():
        sys.exit("Studio is already in Play (the owner may be testing): not starting")
    try:
        LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: retry later")
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("s*.png"):
        f.unlink()
    try:
        print("play", studio.call("start_stop_play", {"is_start": True})[-30:])
        dev = [d for d in ui_sweep.DEVICES if d[0] == LABEL]
        if dev and LABEL != "pc_16x9":
            ui_sweep.set_device(dev[0][1], dev[0][2], dev[0][3], "Client")
        t0 = time.time()
        while time.time() - t0 < 90 and studio.run(FIND, "Client").strip().splitlines()[-1:] != ["yes"]:
            time.sleep(0.5)
        time.sleep(4.5)  # the eyes open and the teasers pop in
        shot("s00_choice")
        print(studio.run(DOUBLE % SLOT, "Client").strip().splitlines()[-1:])
        t1 = time.time()
        time.sleep(OFFSET)
        i = 1
        while time.time() - t1 < 7:
            shot(f"s{i:02d}_{time.time() - t1:04.1f}")
            print(f"s{i:02d} {time.time() - t1:4.1f}s", flush=True)
            i += 1
        print("--- warnings and errors (server) ---")
        print(studio.run(ERRORS, "Server"))
        print("--- warnings and errors (client) ---")
        print(studio.run(ERRORS, "Client"))
    finally:
        studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
        print("stop", studio.call("start_stop_play", {"is_start": False})[-30:])
        LOCK.rmdir()


# 2026-12-19, the after-fall remake (storyboards qa/canvas/10-motion-storyboards/v2-*, v3-* since 2026-12-20) ----------
# the clouds of a QA landing: (species, rarity, tier, 1 in N)
CLOUDS = [("SkyChick", "Common", 1, 9.5), ("CloudPuppy", "Rare", 3, 64), ("GoldenRobin", "Epic", 4, 280)]
LEGEND = [("SkyChick", "Common", 1, 9.5), ("BalloonPiglet", "Legendary", 5, 1000), ("CloudPuppy", "Rare", 3, 64)]
SMALL = [("SkyChick", "Common", 1, 9.5), ("CloverLadybug", "Common", 1, 8), ("WindBunny", "Uncommon", 2, 18)]


def landing_json(run, landing, expires, clouds):
    slots = [{"Slot": i + 1, "SizeTier": "Normal", "Scale": 1, "Tier": t, "SpeciesId": sp} for i, (sp, _, t, _) in enumerate(clouds)]
    pl = {"FinalS": 2000, "ZoneId": 1, "RolledPets": [], "NewIndexIds": [], "Breakthrough": None,
          "Rewards": {"Stardust": 120, "WingPower": 5, "PrevBest": 1500},
          "Offer": {"Phase": "Offer", "RunId": run, "MaxPicks": 1, "SaveAllOffered": True, "Tutorial": False,
                    "Expires": expires, "Landing": landing, "Slots": slots}}
    return json.dumps(pl).replace("'", "\\'")


def rpet(saved, sp, rar, one_in):
    return {"Saved": saved, "Uid": "qa" if saved else "", "SpeciesId": sp, "Rarity": rar, "SizeTier": "Normal", "Scale": 1,
            "MutMod": "None", "IsNew": True, "AutoDeleted": False, "BagFull": False, "OneIn": one_in, "Chance": 1 / one_in,
            "Guaranteed": False}


def result_code(run, saved, how="Pick", clouds=CLOUDS):
    msg = json.dumps({"Phase": "Result", "RunId": run, "Saved": saved, "How": how, "NewIds": [],
                      "Pets": [rpet(i + 1 in saved, sp, rar, n) for i, (sp, rar, _, n) in enumerate(clouds)]}).replace("'", "\\'")
    return f"p:SetAttribute('QARescueResult', '') task.wait() p:SetAttribute('QARescueResult', '{msg}') "


def start_code(run, landing=1, expires=40, clouds=CLOUDS, fake=False):
    return (f"p:SetAttribute('QA_FakeOut', {'true' if fake else 'false'}) p:SetAttribute('QA_RevealDelay', 0) "
            "p:SetAttribute('QARevealMarks', '') p:SetAttribute('QAReveal', '') task.wait(0.1) "
            f"p:SetAttribute('QAReveal', '{landing_json(run, landing, expires, clouds)}') ")


# the MCP round trip takes 1 to 8 s while Studio films, so each beat's taps run in one Luau chunk on the client's own
# clock: these helpers start every chunk
HELP = ("local V = require(game:GetService('ReplicatedStorage').Shared.UI.UIValidate) "
        "local function validate() local g = p.PlayerGui:FindFirstChild('RescueUI') if not g then return 'RescueUI=none' end "
        "local bad = V(g) return 'RescueUI=' .. #bad .. (if #bad > 0 then ' ' .. table.concat(bad, ' | ') else '') end "
        "local function has(k) local m = p:GetAttribute('QARevealMarks') return type(m) == 'string' and string.find(' ' .. m, ' ' .. k .. '=', 1, true) ~= nil end "
        "local function waitFor(k, cap) local t0 = os.clock() while not has(k) and os.clock() - t0 < cap do task.wait(0.03) end return has(k) end "
        "local function tap(v) p:SetAttribute('QARescueTap', '') task.wait() p:SetAttribute('QARescueTap', v) end ")
VALIDATE = HELP + "return validate()"
# after a call-back: no body part left hidden, no reveal pet still hidden (the whisked ones came back), what RescueUI shows
STATE = ("local function state() local hidden, pets, bar = 0, 0, '' for _, d in p.Character:GetDescendants() do if d:IsA('BasePart') and d.LocalTransparencyModifier > 0.5 then hidden += 1 end end "
         "local rv = workspace:FindFirstChild('PetVisuals') and workspace.PetVisuals:FindFirstChild('Reveal') local n = 0 "
         "if rv then for _, m in rv:GetChildren() do if m:IsA('Model') then n += 1 for _, d in m:GetDescendants() do if d:IsA('BasePart') and d.LocalTransparencyModifier > 0.5 then pets += 1 break end end end end end "
         "local g = p.PlayerGui:FindFirstChild('RescueUI') if g then for _, c in g:GetChildren() do bar ..= c.Name .. ' ' end end "
         "return string.format('revealPets=%d hiddenPets=%d hiddenBody=%d rescueUI=[%s]', n, pets, hidden, bar) end ")
REDUCED = "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { ReducedMotion = %s }) task.wait(1.5) return 1"
# the boards' beats in seconds from each part's first mark (WakeReveal's B and planFor; v3-index.md): the storm's from the
# wild pets (board 0.5 s: the scene's clock is the board's - 0.3, FlightClient's stall), the pick's from the tap
STORM = ("pets", {"pets": 0, "thunder": 0.9, "looms": 1.5, "suck": 2.3, "swallow": 3.1, "chase": 3.8, "puff": 4.5, "blow": 4.95,
                  "fall": 5.35, "grabMiss": 6.25, "crash": 6.9, "impact": 7.2, "thuds": 7.4, "sitUp": 8.2, "listen": 8.9, "clue": 9.5,
                  "flares": 10.5, "hover": 11.5, "pick": 12.3})
PLAN = {
    "pick": ("tap", {"tap": 0, "toCloud": 0.5, "clear": 1.3}),
    "clear-common": ("clear", {"clear": 0, "swipe1": 0.45, "pop": 0.54, "freed": 0.75, "name": 1.35, "odds": 1.85, "slam": 2.2, "size": 2.35,
                               "factsIn": 2.85}),
    "clear-epic": ("clear", {"clear": 0, "swipe1": 0.45, "swipe2": 0.9, "hold": 1.35, "pop": 1.95, "freed": 2.35, "name": 2.85, "odds": 3.35,
                             "slam": 3.7, "size": 3.85, "factsIn": 4.35}),
    "clear-legendary-fakeout": ("clear", {"clear": 0, "swipe1": 0.45, "swipe2": 0.9, "fakeClimb": 1.35, "fakeStall": 2.05, "fakeSettle": 2.55,
                                          "swipe3": 3.0, "pop": 3.14, "freed": 3.45, "name": 4.15, "odds": 4.65, "slam": 5.1, "size": 5.25,
                                          "factsIn": 5.75}),
    "whisk": ("whisk", {"rise": 0.5, "callBack": 1.4, "gone": 2.2, "whiskEnd": 2.8}),
    "greet": ("greet", {"money": 1.05, "distance": 1.68, "best": 2.19}),
    "tailwind": ("tailwind", {"launch": 0.6, "wipe": 1.1, "home": 1.6}),
}


def client(code):
    return (studio.run(LP + code, "Client").strip().splitlines() or ["?"])[-1]


PROBE = (ROOT / "tools" / "gates" / "ui_probe.luau").read_text(encoding="utf-8")


def probe(where):
    """tools/gates/ui_probe.luau on the client now, keeping only its hits on RescueUI (the scene's own screen)."""
    out = studio.run(PROBE, "Client")
    hit = re.search(r"UIPROBE (\{.*\})", out, re.S)
    if not hit:
        return {"where": where, "raw": out[-300:]}
    data = json.loads(hit.group(1))
    mine = {k: [e for e in v if "RescueUI" in json.dumps(e)] for k, v in data.items() if isinstance(v, list)}
    got = {"where": where, "viewport": data.get("viewport"), "rescueUI": {k: v for k, v in mine.items() if v},
           "validate": data.get("validate") if "RescueUI" in json.dumps(data.get("validate")) else 0}
    print("probe", json.dumps(got), flush=True)
    return got


def marks():
    out = {}
    for kv in client("return tostring(p:GetAttribute('QARevealMarks'))").split():
        k, _, v = kv.partition("=")
        try:
            out.setdefault(k, float(v))
        except ValueError:
            pass
    return out


def timing(m, first, plan):
    """Each beat against its board time, from the part's first mark; ok = within 0.05 s."""
    if first not in m:
        return "not reached"
    rows = {}
    for k, v in plan.items():
        got = round(m[k] - m[first], 2) if k in m else None
        rows[k] = {"board": v, "measured": got, "ok": got is not None and abs(got - v) <= 0.05}
    return rows


def cuts(clip, score=0.2):
    """Seconds into the clip where the picture cuts (ffmpeg scene score over 0.2, or a lower one for dark shots)."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(clip), "-vf", f"select='gt(scene,{score})',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]


def offset(clip, m, anchors):
    """Clip seconds minus mark seconds: of the offsets that put one of the `anchors` marks (the scene's hard cuts) on a
    cut, the one that puts the most of them on a cut (0.08 s either way), the earliest of equals; None under two. The
    MCP round trip runs 1 to 8 s while Studio films, so the clock cannot place it, and one pair of marks is not enough
    (after the clear the cuts come about 3.1 s apart, so whisk and greet also fit pop and whisk)."""
    keys = [a for a in anchors if a in m]
    if not clip or not keys:
        return None
    cs = cuts(clip)
    best, score = None, 1
    for c in cs:
        for a in keys:
            o = c - m[a]
            n = sum(1 for k in keys if any(abs(d - o - m[k]) <= 0.08 for d in cs))
            if n > score or (n == score and best is not None and o < best and n > 1):
                best, score = o, n
    return best


def sheet(clip, name, a, b, title):
    """Frames from a to b seconds of the clip, 24 of them, as a 6 x 4 contact sheet and its canvas card."""
    a = max(0.0, a)
    step = max(0.05, (b - a) / 24)
    out = CANVAS / f"v6-{name}{'' if LABEL == 'pc_16x9' else '-' + LABEL}.jpg"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", f"{a:.2f}", "-t", f"{b - a + step:.2f}", "-i", str(clip), "-vf",
                    f"fps={1 / step:.4f},scale=400:-2,tile=6x4", "-frames:v", "1", "-q:v", "4", str(out)], check=False)
    rel = out.relative_to(ROOT).as_posix()
    out.with_suffix(".json").write_text(json.dumps({"kind": "capture", "path": rel, "title": f"{title} ({LABEL})"}, indent=1), encoding="utf-8")
    print("sheet", rel, f"{a:.2f}-{b:.2f}s step {step:.3f}", flush=True)


def sheets(runs, clips):
    """The contact sheets from the clips and their runs' marks; returns each clip's offset."""
    sync = {}

    def cut(key, run, anchors, parts):
        m = runs.get(run, {}).get("marks", {})
        o = offset(clips.get(key), m, anchors)
        sync[key] = o
        if o is None:
            return
        for name, a, b, title in parts:
            if a in m and b[0] in m:
                sheet(clips[key], name, o + m[a] - 0.25, o + m[b[0]] + b[1], title)
    # the hard cuts the clips are placed by (WakeReveal's look(shot, 0) and its flashes; the cut to the looms shot stays
    # in the same sky, under ffmpeg's scene score)
    STORM_CUTS = ["swallow", "chase", "puff", "blow", "fall", "grabMiss", "crash", "sitUp", "clue"]
    AFTER_CUTS = ["pop", "whisk", "greet", "tailwind"]
    cut("full1", "full", STORM_CUTS, [
        ("01-flying", "glide", ("looms", 0.1), "v6 flying: out of stamina, three wild sky pets fly in, thunder, Aeolus rises"),
        ("02-storm-steals-pets", "looms", ("puff", 0.1), "v6 the storm steals the pets: Aeolus breathes in, the clouds swallow them, the chase"),
        ("03-knocked-down", "puff", ("crash", 0.1), "v6 knocked down: Aeolus blows, the clouds fall too, the grab at the gold cloud misses"),
        ("04-clouds-land", "crash", ("clue", 0.1), "v6 crash: into the pile, the clouds thud down one by one, sit up dazed, listen"),
        ("05-the-clue", "clue", ("pick", 0.3), "v6 the clue: kneel by the clouds, each flares its rarity colour, the gold one hovers"),
        ("06-pick", "pick", ("pick", 3.4), "v6 pick: up on their feet, the caption, hover 1 and 3")])
    cut("full2", "full", AFTER_CUTS, [
        ("07b-clear-epic", "tap", ("factsIn", 0.4), "v6 clear (Epic): the tap, two hops, swipe, backhand, the held push, pop, name, odds, size"),
        ("08-wind-takes-the-rest", "whisk", ("greet", 0.1), "v6 the wind takes the other two: up and away, CALL THEM BACK, the catch"),
        ("09-greet-summary", "greet", ("tailwind", 0.1), "v6 greet: the hug, money, distance, NEW BEST"),
        ("10-tailwind-home", "tailwind", ("hub", 0.7), "v6 tailwind home: crouch, launch, the wipe, the hub")])
    cut("fake", "fake", STORM_CUTS, [
        ("07c-clear-legendary-fakeout", "tap", ("factsIn", 0.4), "v6 clear (Legendary, fake-out): two swipes, the cloud swells and climbs, the shield, it settles, the last swipe, pillar")])
    cut("timeout", "timeout", STORM_CUTS, [
        ("07a-clear-common", "toCloud", ("factsIn", 0.4), "v6 clear (Common to Uncommon) after the fuse ran out: to the cloud, one swipe, freed")])
    cut("repeat", "repeat", ["start", "skipStorm", "skipClear", "whisk", "greet"], [
        ("11-repeat-landing", "glide", ("hub", 0.7), "v6 repeat landing: skip to the pick, skip the clear, the wind takes the rest, skip home")])
    print("sync", sync, flush=True)
    return sync


def resheet():
    """python tools/save_shots.py resheet [device label]: the sheets again from the last beats run's clips and marks."""
    r = json.loads((ROOT / "qa" / f"save_beats_{LABEL}.json").read_text(encoding="utf-8"))
    sheets(r["runs"], {k: pathlib.Path(v) for k, v in r.get("clips", {}).items() if v})


def abort():
    client("p:SetAttribute('QAReveal', 'abort') task.wait(1.5) return 1")


def play_and_first_run(report):
    """Play, the device, the save loaded, and the new save's first (tutorial) landing played out back to the hub: a real
    flight, so its marks time the storm from FlightClient's own stall."""
    print("play", studio.call("start_stop_play", {"is_start": True})[-30:], flush=True)
    dev = [d for d in ui_sweep.DEVICES if d[0] == LABEL]
    if dev and LABEL != "pc_16x9":
        print("device", ui_sweep.set_device(dev[0][1], dev[0][2], dev[0][3], "Client")[-30:])
    for _ in range(40):
        if client("return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
            break
        time.sleep(1.5)
    t0 = time.time()
    while time.time() - t0 < 150 and studio.run(FIND, "Client").strip().splitlines()[-1:] != ["yes"]:
        time.sleep(0.5)
    time.sleep(1.0)
    # the words on screen and how many caption ribbons hold them (UITheme's TextGlow copies repeat the words unseen)
    report["runs"]["first"] = {"pick text": client("local g = p.PlayerGui:FindFirstChild('RescueUI') local s, n = {}, 0 if g then for _, d in g:GetDescendants() do "
                                                   "if d:IsA('TextLabel') and d.Text ~= '' and not d:GetAttribute('TextGlow') then table.insert(s, d.Text) end "
                                                   "if d.Name == 'Caption' then n += 1 end end end return table.concat(s, ' | ') .. ' (captions ' .. n .. ')'")}
    client(HELP + "tap('double:1') return 1")
    for _ in range(120):
        st = client("return tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p:GetAttribute('IntroPending'))")
        if st.startswith("Hub|") and "|true" not in st:
            break
        time.sleep(1.5)
    m = marks()
    report["runs"]["first"].update({"marks": m, "timing": {"storm": timing(m, *STORM)}})
    print("first run (tutorial):", json.dumps(report["runs"]["first"]), flush=True)


def beats():
    report = {"device": LABEL, "runs": {}, "clips": {}}
    if studio.playing():
        sys.exit("Studio is already in Play (the owner may be testing): not starting")
    try:
        LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: retry later")
    CANVAS.mkdir(parents=True, exist_ok=True)
    SHOTS.mkdir(parents=True, exist_ok=True)
    clips = {}

    def film(key=None):
        """film() starts a clip, film(key) stops it and keeps it as qa/save_beats_<device>_<key>.mp4."""
        if not FILM:
            return
        if key is None:
            review_play.front()
            studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
            return
        r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
        hit = re.search(r'"video"\s*:\s*"([^"]+)"', r)
        if not hit:
            print("NO VIDEO", r[-300:])
            return
        clip = ROOT / "qa" / f"save_beats_{LABEL}_{key}.mp4"
        shutil.copyfile(hit.group(1).replace("\\\\", "\\"), clip)
        clips[key] = clip
        report["clips"][key] = str(clip)

    def keep(name, out, plans):
        m = marks()
        report["runs"][name] = {"out": out, "marks": m, "timing": {k: timing(m, *v) for k, v in plans.items()}}
        print(name, out, "\n  marks", json.dumps(m), flush=True)

    try:
        play_and_first_run(report)
        time.sleep(2)

        # 1. the whole of a first landing (Landing 1) in two clips (video_capture stops at 30 s): the storm to the pick
        # with two hovers, then the double-click on the Epic cloud, its clear, the wind taking the other two with CALL
        # THEM BACK and a call-back (QARescueResult How "CallBack"), the greeting with NEW BEST and the tailwind home
        film()
        v1 = client(HELP + start_code("qa-full") + "if not waitFor('pick', 40) then return 'no pick' end "
                    "task.wait(0.8) tap('hover:1') task.wait(0.9) tap('hover:3') task.wait(0.5) local v = validate() "
                    "task.wait(0.3) tap('hover:0') return v")
        film("full1")
        report["probes"] = [probe("pick")]  # the fuse is 40 s: the pick is still up
        film()
        v2 = client(HELP + STATE + "tap('double:3') task.wait(0.3) " + result_code("qa-full", [3]) +
                    "if not waitFor('factsIn', 15) then return 'no facts' end local vf = validate() "
                    "if not waitFor('callBack', 10) then return 'no callBack; facts: ' .. vf end task.wait(0.35) local vc = validate() "
                    + result_code("qa-full", [1, 2], "CallBack") + "waitFor('caught', 4) task.wait(1.2) local st = state() "
                    "waitFor('best', 8) task.wait(0.3) local vg = validate() waitFor('hub', 15) task.wait(0.8) "
                    "return 'pick: " + v1.replace("'", "") + " || facts: ' .. vf .. ' || callBack: ' .. vc .. ' || after the catch: ' .. st .. ' || greet: ' .. vg")
        film("full2")
        keep("full", v2, {"storm": STORM, "pick": PLAN["pick"], "clear-epic": PLAN["clear-epic"], "whisk": PLAN["whisk"],
                          "greet": PLAN["greet"], "tailwind": PLAN["tailwind"]})
        time.sleep(1.5)

        # 2. a Legendary cloud with the fake-out (QA_FakeOut) on a second landing, filmed with its storm in one chunk: the
        # storm's cuts place the clip, and it stays under video_capture's 30 s
        film()
        out = client(HELP + start_code("qa-fake", 2, 40, LEGEND, True) + "if not waitFor('pick', 40) then return 'no pick' end "
                     "task.wait(0.6) tap('double:2') task.wait(0.3) " + result_code("qa-fake", [2], clouds=LEGEND) +
                     "if not waitFor('factsIn', 15) then return 'no facts' end task.wait(0.5) return validate()")
        film("fake")
        keep("fake", out, {"storm": STORM, "pick": PLAN["pick"], "clear-legendary-fakeout": PLAN["clear-legendary-fakeout"]})
        abort()
        time.sleep(1.5)

        # 3. the fuse runs out with no pick: the server's Timeout result (its top cloud, an Uncommon) clears by itself,
        # filmed with its storm in one chunk
        film()
        out = client(HELP + start_code("qa-timeout", 2, 40, SMALL) + "if not waitFor('pick', 40) then return 'no pick' end "
                     "task.wait(1.2) " + result_code("qa-timeout", [3], "Timeout", SMALL) +
                     "if not waitFor('factsIn', 12) then return 'no facts' end task.wait(0.5) "
                     "return if has('choiceSend') then 'SENT A PICK' else 'no pick sent, cleared: ' .. tostring(has('clear'))")
        film("timeout")
        keep("timeout", out, {"storm": STORM, "clear-common": PLAN["clear-common"]})
        abort()
        time.sleep(1.5)

        # 4. a repeat landing (Landing 4), filmed: skipped in the storm, the pick, the clear skipped, the wind taking the
        # other two (a tap there does nothing), the greeting skipped home
        film()
        out = client(HELP + start_code("qa-repeat", 4) + "task.wait(1.2) tap('skip') if not waitFor('pick', 10) then return 'no pick' end "
                     "task.wait(1.0) tap('double:1') task.wait(0.2) " + result_code("qa-repeat", [1]) +
                     "if not waitFor('clear', 5) then return 'no clear' end task.wait(0.6) tap('skip') "
                     "if not waitFor('whisk', 8) then return 'no whisk' end task.wait(0.6) tap('skip') "
                     "if not waitFor('greet', 8) then return 'no greet' end task.wait(0.6) tap('skip') "
                     "if not waitFor('hub', 8) then return 'no hub' end task.wait(0.8) return 'ok'")
        film("repeat")
        keep("repeat", out, {"pick": PLAN["pick"], "whisk": PLAN["whisk"]})
        time.sleep(1.5)

        # 5. Reduced Motion: a whole first landing, unfilmed, its end frame and greeting held 8 s (QA_RevealHold) for
        # ui_probe on the facts and on the greeting with CALL THEM BACK docked; one tap picks the Rare cloud, its first
        # swipe is by hand and the second comes by itself 1.5 s later
        client(REDUCED % "true")
        out = client(HELP + "p:SetAttribute('QA_RevealHold', 8) " + start_code("qa-calm") +
                     "if not waitFor('pick', 40) then return 'no pick' end task.wait(0.8) tap('2') "
                     "if not waitFor('clear', 5) then return 'no clear' end task.wait(0.5) tap('swipe') task.wait(0.3) " + result_code("qa-calm", [2]) +
                     "if not waitFor('factsIn', 20) then return 'no facts' end task.wait(0.6) return 'facts'")
        report["probes"].append(probe("facts (calm)"))
        out += " / " + client(HELP + "if not waitFor('distance', 30) then return 'no greet' end task.wait(0.8) return 'greet'")
        report["probes"].append(probe("greet (calm)"))
        out += " / " + client(HELP + "if not waitFor('hub', 40) then return 'no hub' end p:SetAttribute('QA_RevealHold', 0) return 'ok'")
        keep("calm", out, {"storm": STORM})
        client(REDUCED % "false")

        report["errors_server"] = studio.run(ERRORS, "Server")
        report["errors_client"] = studio.run(ERRORS, "Client")
        print("--- warnings and errors (server) ---\n" + report["errors_server"])
        print("--- warnings and errors (client) ---\n" + report["errors_client"])
    finally:
        try:
            studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
            print("stop", studio.call("start_stop_play", {"is_start": False})[-30:])
        finally:
            LOCK.rmdir()
            if FILM:
                try:
                    report["sync"] = sheets(report["runs"], clips)
                except Exception as e:  # the sheets come again from resheet
                    print("sheets failed:", e)
            (ROOT / "qa" / f"save_beats_{LABEL}.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
            (SHOTS / f"v6-beat-timing-{LABEL}.json").write_text(json.dumps(
                {k: r.get("timing") for k, r in report["runs"].items()}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if not BEATS:
        main()
    elif sys.argv[1] == "resheet":
        resheet()
    else:
        beats()
