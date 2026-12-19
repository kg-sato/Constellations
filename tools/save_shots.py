"""Coordinator only (starts and stops Play; Studio Play starts from a new save): frames of the first rescue's save.
Waits for the bubbles, double-clicks one (the Day 22 double-click save), then films the save cutscene as fast as
screen_capture allows. Holds qa/.play_lock while Play runs, so parallel workers never start Play at the same time.
    python tools/save_shots.py [tag] [slot] [device label] [offset]     (default: d22_save, 2, pc_16x9, 0)
Writes qa/<tag>/sNN_<seconds>.png, prints one line per frame, then the session's warnings and errors.

Day 23 (the four landing cutscenes against the owner's storyboards fall-dive, rescue-choice, rescue-save, rescue-runaway):
    python tools/save_shots.py beats [device label] [film 0|1]          (default: pc_16x9, 1)
    python tools/save_shots.py resheet [device label]                    the four sheets again from the last run's clips
    python tools/save_shots.py ots "x,y,z,fov,turn,pose" ...             the choice's camera variants, one shot each
One Play session. The new save's first run is played out (a double-click on its tutorial bubble), then a QAReveal landing
with a non-tutorial offer (Save All offered) is filmed in two clips (video_capture stops at 30 s): the fall to the
double-click (hover 1, hover 2, pick 2, double-click 2), then the server's result as QARescueResult (2 saved, 1 and 3 ran
away) to the runaway's end. The MCP round trip takes 5 to 8 s while Studio films, so each beat's taps run inside one Luau
chunk on the client's clock, and the sheets are placed by the clips' own cuts (ffmpeg scene detection: the fall's first cut
with the whoomp 2.7 s after it, the save's cut to the side). UIValidate runs on RescueUI, RescueTags and WakeFallBar at the
fall bar, the choice and CALL THEM BACK. Then a short offer (the rope's last 3 s, shot), a landing skipped in the fall and
again in mid-leap (WakeReveal's QATap "skip"; the state 0.35 s later is printed), one under Reduced Motion, and one on the
phone_20x9 device (bar and CALL THEM BACK validated and shot into qa/save_beats/). The sheets are
qa/canvas/1-rescue-loop/v4-<name>.jpg with their canvas cards (.json). Prints the beat marks and the session's warnings and
errors; everything also lands in qa/save_beats_<device>.json."""
import json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep, review_play  # noqa: E402
_argv, sys.argv = sys.argv, sys.argv[:1]  # first_run_shots reads its own arguments at import
from first_run_shots import ERRORS  # noqa: E402
sys.argv = _argv

ROOT = pathlib.Path(__file__).resolve().parents[1]
BEATS = len(sys.argv) > 1 and sys.argv[1] in ("beats", "resheet", "ots")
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

FIND = ("for _, d in workspace:GetDescendants() do if d.Name == 'Bubble' and d:IsA('BasePart') then return 'yes' end end return 'no'")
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


# Day 23 ---------------------------------------------------------------------------------------------------------------
def offer(expires):
    return {"Phase": "Offer", "RunId": "qa-beats", "MaxPicks": 1, "SaveAllOffered": True, "Tutorial": False, "Expires": expires,
            "Slots": [{"Slot": 1, "SizeTier": "Normal", "Scale": 1, "TeaserOneIn": 6, "SpeciesId": "SkyChick"},
                      {"Slot": 2, "SizeTier": "Normal", "Scale": 1, "TeaserOneIn": 48, "SpeciesId": "CloudPuppy"},
                      {"Slot": 3, "SizeTier": "Normal", "Scale": 1, "TeaserOneIn": 900, "SpeciesId": "PrismFox"}]}


def landing_json(expires=24):
    pl = {"FinalS": 2000, "ZoneId": 1, "RolledPets": [], "NewIndexIds": [], "Breakthrough": None,
          "Rewards": {"Stardust": 120, "WingPower": 5}, "Offer": offer(expires)}
    return json.dumps(pl).replace("'", "\\'")


def rpet(saved, sp, rar, one_in):
    return {"Saved": saved, "Uid": "qa" if saved else "", "SpeciesId": sp, "Rarity": rar, "SizeTier": "Normal", "Scale": 1,
            "MutMod": "None", "IsNew": True, "AutoDeleted": False, "BagFull": False, "OneIn": one_in, "Chance": 1 / one_in,
            "Guaranteed": False}


RESULT = json.dumps({"Phase": "Result", "RunId": "qa-beats", "Saved": [2], "How": "Pick", "NewIds": ["CloudPuppy"], "Pets": [
    rpet(False, "SkyChick", "Common", 9.5), rpet(True, "CloudPuppy", "Rare", 64), rpet(False, "PrismFox", "Epic", 2500)]}).replace("'", "\\'")
# Day 23: the MCP round trip takes 1 to 3 s while Studio films, so each beat's taps run in one Luau chunk on the client's
# own clock: these helpers start every chunk
HELP = ("local V = require(game:GetService('ReplicatedStorage').Shared.UI.UIValidate) "
        "local function validate() local out = {} for _, n in {'RescueUI', 'RescueTags', 'WakeFallBar'} do local g = p.PlayerGui:FindFirstChild(n) "
        "if g then local bad = V(g) table.insert(out, n .. '=' .. #bad .. (if #bad > 0 then ' ' .. table.concat(bad, ' | ') else '')) end end "
        "return table.concat(out, '; ') end "
        "local function has(k) local m = p:GetAttribute('QARevealMarks') return type(m) == 'string' and string.find(' ' .. m, ' ' .. k .. '=', 1, true) ~= nil end "
        "local function waitFor(k, cap) local t0 = os.clock() while not has(k) and os.clock() - t0 < cap do task.wait(0.05) end return has(k) end "
        "local function tap(v) p:SetAttribute('QARescueTap', '') task.wait() p:SetAttribute('QARescueTap', v) end ")
VALIDATE = HELP + "return validate()"
# the end state after a skip: no body part left hidden, no freed pet still hidden, what RescueUI shows, and how high the
# root stands over the lowest reveal pet's feet (the set's parts take no raycasts): about 3 standing, more mid-leap
STATE = ("local hidden, pets, bar, low = 0, 0, '', math.huge for _, d in p.Character:GetDescendants() do if d:IsA('BasePart') and d.LocalTransparencyModifier > 0.5 then hidden += 1 end end "
         "local rv = workspace:FindFirstChild('PetVisuals') and workspace.PetVisuals:FindFirstChild('Reveal') "
         "if rv then for _, m in rv:GetChildren() do if m:IsA('Model') then local cf, size = m:GetBoundingBox() low = math.min(low, cf.Y - size.Y / 2) "
         "for _, d in m:GetDescendants() do if d:IsA('BasePart') and d.LocalTransparencyModifier > 0.5 then pets += 1 break end end end end end "
         "local hrp = p.Character:FindFirstChild('HumanoidRootPart') local g = p.PlayerGui:FindFirstChild('RescueUI') "
         "if g then for _, c in g:GetChildren() do bar ..= c.Name .. ' ' end end "
         "local gap = if hrp and low < math.huge then string.format('%.2f', hrp.Position.Y - low) else 'none' "
         "local hum = p.Character:FindFirstChildOfClass('Humanoid') "
         "local stand = if hum and hrp then string.format('%.2f', hum.HipHeight + hrp.Size.Y / 2) else 'none' "
         "return string.format('hiddenBody=%d hiddenPets=%d rescueUI=[%s] rootOverPetFeet=%s standingRoot=%s', hidden, pets, bar, gap, stand)")
REDUCED = "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { ReducedMotion = %s }) task.wait(1.5) return 1"
# planned beats (seconds from each cutscene's first mark), from docs/storyboards/3-landing.json as built in WakeReveal
PLAN = {
    "fall-dive": ("fallBar", {"fallBar": 0, "fallGasp": 0.3, "fallDive": 0.75, "fallCircle": 1.5, "fallBrace": 2.3, "fallWhoomp": 2.7, "fallBlack": 2.95}),
    "rescue-choice": ("choice", {"choice": 0, "choiceBar": 0.35}),
    "rescue-save": ("saveEyes", {"saveEyes": 0, "saveCrouch": 0.15, "saveLeap": 0.35, "saveReach": 0.8, "savePop": 0.95, "saveCatch": 1.2, "saveSet": 1.55, "saved": 1.75}),
    "rescue-runaway": ("runPop", {"runPop": 0, "runOdds": 0.35, "runLook": 1.05, "runOff": 1.85, "callBack": 3.25, "runEnd": 3.45}),
}


def client(code):
    return (studio.run(LP + code, "Client").strip().splitlines() or ["?"])[-1]


def marks():
    out = {}
    for kv in client("return tostring(p:GetAttribute('QARevealMarks'))").split():
        k, _, v = kv.partition("=")
        try:
            out.setdefault(k, float(v))
        except ValueError:
            pass
    return out


def start_code(expires=24):
    return (f"p:SetAttribute('QA_RevealDelay', 0) p:SetAttribute('QARevealMarks', '') p:SetAttribute('QAReveal', '') task.wait(0.1) "
            f"p:SetAttribute('QAReveal', '{landing_json(expires)}') ")


def result_code():
    return f"p:SetAttribute('QARescueResult', '') task.wait() p:SetAttribute('QARescueResult', '{RESULT}') "


def cuts(clip):
    """Seconds into the clip where the picture cuts (ffmpeg scene score over 0.2)."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", str(clip), "-vf", "select='gt(scene,0.2)',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [float(x) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]


def synced(clip, partner=None):
    """Where the scene starts in the clip: its first cut, or with partner = (seconds, slack) the first cut that has a second
    cut that much later (the fall's whoomp 2.7 s after its first cut). The MCP round trip runs 5 to 8 s while Studio
    films, so the clock cannot place it."""
    cs = cuts(clip)
    for c in cs:
        if partner is None or any(abs(d - c - partner[0]) <= partner[1] for d in cs):
            return c
    return None


def sheets(m, clips):
    """The four contact sheets from the two clips and the landing's marks; returns where each clip's scene starts."""
    sync = {}
    if len(clips) > 0 and clips[0] and "fallBar" in m:
        z1 = synced(clips[0], (m["fallWhoomp"] - m["fallBar"], 0.15) if "fallWhoomp" in m else None)
        sync["clip1"] = z1
        if z1 is not None:
            o1 = z1 - m["fallBar"]
            if "fallBlack" in m:
                sheet(clips[0], "fall-dive", o1 + m["fallBar"] - 0.25, o1 + m["fallBlack"] + 0.6, "v4 fall-dive (Day 23): bar, gasp, dive, orbit, brace, whoomp, black")
            if "choice" in m and "choiceSend" in m:
                sheet(clips[0], "rescue-choice", o1 + m["choice"] - 0.2, o1 + m["choiceSend"] + 0.8, "v4 rescue-choice (Day 23): rise and step back, hover 1 and 2, point at 2, double-click: nod and crouch")
    if len(clips) > 1 and clips[1] and "saveEyes" in m:
        z2 = synced(clips[1])  # the save starts with a cut to the side
        sync["clip2"] = z2
        if z2 is not None:
            o2 = z2 - m["saveEyes"]
            sheet(clips[1], "rescue-save", o2 + m["saveEyes"] - 0.1, o2 + m["saveEyes"] + 2.4, "v4 rescue-save (Day 23): crouch, leap, dent and pop, hug, set down, SAVED!")
            if "runPop" in m:
                sheet(clips[1], "rescue-runaway", o2 + m["runPop"] - 0.1, o2 + m["runPop"] + 3.9, "v4 rescue-runaway (Day 23): grey pop, odds, reach, look back, run, CALL THEM BACK by the hand")
    print("sync", sync, flush=True)
    return sync


def resheet():
    """python tools/save_shots.py resheet [device label]: the sheets again from the last beats run's clips and marks."""
    r = json.loads((ROOT / "qa" / f"save_beats_{LABEL}.json").read_text(encoding="utf-8"))
    f = r["runs"]["filmed"]
    sheets(f["marks"], [pathlib.Path(c) for c in f["clips"]])


def abort():
    client("p:SetAttribute('QAReveal', 'abort') task.wait(1.5) return 1")


def beats_table(m):
    rows = {}
    for name, (first, plan) in PLAN.items():
        if first not in m:
            rows[name] = "not reached"
            continue
        rows[name] = {k: {"plan": v, "measured": round(m[k] - m[first], 2) if k in m else None} for k, v in plan.items()}
    return rows


def sheet(clip, name, a, b, title):
    """Frames from a to b seconds of the clip, 24 of them, as a 6 x 4 contact sheet and its canvas card."""
    a = max(0.0, a)
    step = max(0.05, (b - a) / 24)
    out = CANVAS / f"v4-{name}.jpg"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", f"{a:.2f}", "-t", f"{b - a + step:.2f}", "-i", str(clip), "-vf",
                    f"fps={1 / step:.4f},scale=400:-2,tile=6x4", "-frames:v", "1", "-q:v", "4", str(out)], check=False)
    rel = out.relative_to(ROOT).as_posix()
    (CANVAS / f"v4-{name}.json").write_text(json.dumps({"kind": "capture", "path": rel, "title": title}, indent=1), encoding="utf-8")
    print("sheet", rel, f"{a:.2f}-{b:.2f}s step {step:.3f}", flush=True)


def play_and_first_run(report):
    """Play, the device, the save loaded, and the new save's first run played out back to the hub."""
    print("play", studio.call("start_stop_play", {"is_start": True})[-30:], flush=True)
    dev = [d for d in ui_sweep.DEVICES if d[0] == LABEL]
    if dev and LABEL != "pc_16x9":
        print("device", ui_sweep.set_device(dev[0][1], dev[0][2], dev[0][3], "Client")[-30:])
    for _ in range(40):
        if client("return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
            break
        time.sleep(1.5)
    # the new save's first run: its tutorial bubbles, a double-click, then back to the hub
    t0 = time.time()
    while time.time() - t0 < 120 and studio.run(FIND, "Client").strip().splitlines()[-1:] != ["yes"]:
        time.sleep(0.5)
    time.sleep(1.5)
    report["runs"]["first"] = {"marks": marks()}
    print("first run choice", report["runs"]["first"]["marks"].get("choice"), flush=True)
    client(HELP + "tap('double:1') return 1")
    for _ in range(120):
        st = client("return tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p:GetAttribute('IntroPending'))")
        if st.startswith("Hub|") and "|true" not in st:
            break
        time.sleep(1.5)


def ots(variants):
    """Day 23: the choice's over-the-shoulder camera and wing pose, one shot per variant into qa/save_beats/ots_<i>.png.
    A variant is QA_OTS "x,y,z,fov,turn,pose" (WakeReveal.shotOTS); pose = a WingMotion mode, or hide (wings out of the
    picture, the ride pose under them)."""
    if studio.playing():
        sys.exit("Studio is already in Play (the owner may be testing): not starting")
    try:
        LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: retry later")
    SHOTS.mkdir(parents=True, exist_ok=True)
    try:
        play_and_first_run({"runs": {}})
        time.sleep(2)
        # the worst case for the wing nearest the camera: the body turned to the far bubble, pointing at it
        print("choice", client(HELP + start_code(90) + "waitFor('choiceBar', 40) task.wait(1) tap('hover:1') task.wait(0.6) tap('1') return 1"), flush=True)
        for i, v in enumerate(variants):
            hide = 1 if v.endswith(",hide") else 0
            client(f"p:SetAttribute('QA_OTS', '{v.replace(',hide', ',ride')}') task.wait(1.2) "
                   "local w = p.Character and p.Character:FindFirstChild('ConstellationWings') "
                   f"if w then for _, d in w:GetDescendants() do if d:IsA('BasePart') then d.LocalTransparencyModifier = {hide} end end end "
                   "task.wait(0.1) return 1")
            shot(f"ots_{i}", SHOTS)
            print("ots", i, v, flush=True)
        abort()
    finally:
        try:
            client("p:SetAttribute('QA_OTS', nil) return 1")
            print("stop", studio.call("start_stop_play", {"is_start": False})[-30:])
        finally:
            LOCK.rmdir()


def beats():
    report = {"device": LABEL, "runs": {}}
    if studio.playing():
        sys.exit("Studio is already in Play (the owner may be testing): not starting")
    try:
        LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: retry later")
    CANVAS.mkdir(parents=True, exist_ok=True)
    SHOTS.mkdir(parents=True, exist_ok=True)
    try:
        play_and_first_run(report)
        time.sleep(2)

        # 1. the filmed landing, in two clips (video_capture stops at 30 s): the fall to the double-click, then the result
        # to the runaway's end
        def film(on):
            if not FILM:
                return None
            if on:
                review_play.front()
                studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
                return time.time()
            r = studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"})
            hit = re.search(r'"video"\s*:\s*"([^"]+)"', r)
            if not hit:
                print("NO VIDEO", r[-300:])
                return None
            clip = ROOT / "qa" / f"save_beats_{LABEL}_{len(clips) + 1}.mp4"
            shutil.copyfile(hit.group(1).replace("\\\\", "\\"), clip)
            return clip
        clips = []
        tv1 = film(True)
        tq = time.time()
        out = client(HELP + start_code() + "task.wait(0.3) local vbar = validate() "
                     "if not waitFor('choice', 40) then return 'no choice' end "
                     "task.wait(1.0) tap('hover:1') task.wait(1.0) tap('hover:2') task.wait(0.5) local vchoice = validate() "
                     "task.wait(0.5) tap('hover:0') task.wait(0.3) tap('2') task.wait(1.0) tap('double:2') task.wait(0.9) "
                     "return 'fallbar: ' .. vbar .. ' || choice: ' .. vchoice")
        report["validate_fall_and_choice"] = out
        print("validate (fall bar, choice)", out, flush=True)
        clips.append(film(False))
        tv2 = film(True)
        tr = time.time()
        out = client(HELP + result_code() + "if not waitFor('callBack', 15) then return 'no callBack' end task.wait(0.4) "
                     "local v = validate() waitFor('runEnd', 5) task.wait(1.0) return v")
        report["validate_callback"] = out
        print("validate (call back)", out, flush=True)
        clips.append(film(False))
        m = marks()
        report["runs"]["filmed"] = {"marks": m, "beats": beats_table(m), "clips": [str(c) for c in clips if c]}
        print("beats", json.dumps(report["runs"]["filmed"]["beats"]), flush=True)
        print("marks", json.dumps(m), flush=True)
        if FILM:
            report["sync"] = sheets(m, clips)
        abort()
        time.sleep(1.5)

        # 2. a short offer: the rope's last seconds (the shot 2 s before it burns out), the player turned to bubble 1 and
        # pointing at it (the worst case for the right wing in the over-the-shoulder shot)
        client(HELP + start_code(7) + "waitFor('choiceBar', 30) task.wait(3.4) tap('hover:1') task.wait(0.3) tap('1') task.wait(0.9) return 1")
        shot("rope_last3", SHOTS)
        report["validate_last3"] = client(VALIDATE)
        print("validate (last 3 s)", report["validate_last3"], flush=True)
        time.sleep(3)
        abort()
        time.sleep(1.5)

        # 3. skipped in the fall (1.2 s in), then in mid-leap: QATap "skip" (WakeReveal's Studio seam, on the client clock;
        # a key press arrives 5 to 8 s late through the MCP). The state 0.35 s after the second skip is the check.
        out = client(HELP + start_code() + "task.wait(1.2) tap('skip') if not waitFor('choice', 40) then return 'no choice' end "
                     "task.wait(0.6) tap('double:3') task.wait(0.5) " + result_code() +
                     "if not waitFor('saveLeap', 8) then return 'no leap' end task.wait(0.2) tap('skip') task.wait(0.35) " + STATE)
        m = marks()
        report["runs"]["skipped"] = {"marks": m, "after_skip": out}
        print("skipped: marks", json.dumps({k: m.get(k) for k in ("fallBar", "fallBrace", "fallWhoomp", "fallBlack", "black", "open", "choice",
                                                                 "saveEyes", "saveLeap", "saveReach", "savePop", "saveCatch", "runPop", "holdEnd")}), flush=True)
        print("skipped: state 0.35 s after the mid-leap skip:", out, flush=True)
        abort()
        time.sleep(1.5)

        # 4. Reduced Motion: the short versions without gestures
        client(REDUCED % "true")
        out = client(HELP + start_code() + "waitFor('choice', 40) task.wait(0.8) tap('2') task.wait(0.3) tap('save') task.wait(0.3) "
                     + result_code() + "waitFor('runEnd', 15) task.wait(0.3) return 1")
        m = marks()
        report["runs"]["calm"] = {"marks": m}
        print("calm", json.dumps({k: m.get(k) for k in ("fallBar", "fallGasp", "fallDive", "fallBlack", "choice", "choiceBar", "choiceSend",
                                                      "saveEyes", "savePop", "saved", "runPop", "runOdds", "runOff", "callBack", "runEnd")}), flush=True)
        client(REDUCED % "false")
        abort()
        time.sleep(1.5)

        # 5. the phone (Samsung S25 Ultra, 20:9): the bar and CALL THEM BACK, validated and captured
        ph = [d for d in ui_sweep.DEVICES if d[0] == "phone_20x9"][0]
        print("device", ui_sweep.set_device(ph[1], ph[2], ph[3], "Client")[-30:], flush=True)
        time.sleep(2)
        report["validate_phone_bar"] = client(HELP + start_code() + "waitFor('choiceBar', 40) task.wait(0.8) tap('2') task.wait(0.4) return validate()")
        shot("phone_choice", SHOTS)
        report["validate_phone_callback"] = client(HELP + "tap('double:2') task.wait(0.6) " + result_code() +
                                                   "waitFor('callBack', 15) task.wait(0.6) return validate()")
        shot("phone_callback", SHOTS)
        print("validate (phone bar)", report["validate_phone_bar"], flush=True)
        print("validate (phone call back)", report["validate_phone_callback"], flush=True)
        abort()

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
            (ROOT / "qa" / f"save_beats_{LABEL}.json").write_text(json.dumps(report, indent=1), encoding="utf-8")


if __name__ == "__main__":
    if not BEATS:
        main()
    elif sys.argv[1] == "resheet":
        resheet()
    elif sys.argv[1] == "ots":
        ots(sys.argv[2:])
    else:
        beats()
