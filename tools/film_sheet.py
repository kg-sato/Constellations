"""Films the fall (src/client/Pets/FallFilm.luau) in Play and cuts it into contact sheets with every shot at its first, middle and
last tenth (docs/FILM_PLAN.md section 5). One Play; starts and stops it.
    python tools/film_sheet.py [device label] [whole] [short] [calm] [skip] [wing=N] [open=N] [end=N] [out=<folder>]     (default: pc_16x9 whole short)
whole = a first landing, 38 s (filmed in two halves: video_capture stops at 30 s), short = a later landing, 13 s, calm = the whole one
under Reduced Motion, skip = the short one with a real click that skips it. A case may name its section, its fight and what comes of the
ring in it: short@3, whole@5:2, whole@11:3:miss, short@7:1:press (good and miss are forced and the ring closes unpressed; press = the key
E for real, and the ring's own answer is printed). Without a fight the game picks one, by the section and wing= (3).
open= / end= force the opening and the ending of every case (Pets/FallOpenings, FallEndings; 1 = FallFilm's own); without them they take turns.
The landings come through the Studio seam QAReveal, the path every landing takes on the client, out of the section's own sky and light
(seam QASection) as in a flight; a flight's own landing is tools/pick_probe.py.
Prints each shot's measured length beside the film's own list, the total, frame times and streaming particles, and the session's script
errors; writes <out>/<case>_<device>.mp4 / .jpg and <device>.json (default out: qa/fall_film)."""
import io, json, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import review_play, studio, studio_win, ui_sweep  # noqa: E402
_argv, sys.argv = sys.argv, sys.argv[:1]  # save_shots reads its own arguments at import
from save_shots import FFMPEG, LP, REDUCED, client, cuts, landing_json  # noqa: E402
sys.argv = _argv

ROOT = pathlib.Path(__file__).resolve().parents[1]
CASES = [a for a in sys.argv[1:] if a.partition("@")[0] in ("whole", "short", "calm", "skip")] or ["whole", "short"]
DEV = next((d for d in ui_sweep.DEVICES if d[0] in sys.argv[1:]), ui_sweep.DEVICES[0])
OUT = pathlib.Path(next((a[4:] for a in sys.argv[1:] if a.startswith("out=")), ROOT / "qa" / "fall_film"))
PART = {k: next((int(a.split("=")[1]) for a in sys.argv[1:] if a.startswith(k + "=")), "nil") for k in ("open", "end")}
WING = next((int(a[5:]) for a in sys.argv[1:] if a.startswith("wing=")), 3)
SAVE = f'{{"WingPower": 4200, "WingTier": {WING}, "EquippedWingTier": {WING}, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": true, "IntroDone": true, "FtueStep": 6}}'
ARM, SECOND = 7, 10  # the second half's recording is started as shot 7 begins (it takes some seconds to run), its pictures are from shot 10 on
CLOUDS = [("SkyChick", "Common", 1, 9.5), ("CloudPuppy", "Rare", 3, 64), ("GoldenRobin", "Epic", 4, 280)]

START = "p:SetAttribute('QARevealMarks', '') p:SetAttribute('QAReveal', '') task.wait(0.1) p:SetAttribute('QAReveal', '%s') "
# every shot's start on the client's clock until shot STOP begins or the film is over, frame times, streaming particles
WATCH = """
local RS, Stats = game:GetService('RunService'), game:GetService('Stats')
local from, list, shots, last, live, draws, tris, began = os.clock(), {}, {}, nil, 0, 0, 0, false
while os.clock() - from < (if began then %d else 15) do
	local dt = RS.RenderStepped:Wait()
	local n = p:GetAttribute('FilmShot')
	if n ~= last then
		table.insert(shots, string.format('%%s=%%.3f', tostring(n or 'end'), os.clock()))
		last = n
		if n == %d or (began and not n) then break end
		began = began or n ~= nil
	end
	if began then
		table.insert(list, dt)
		if #list %% 20 == 0 then
			local sum = 0
			for _, f in workspace:GetChildren() do
				if f:IsA('Folder') and f.Name ~= 'World' and f.Name ~= 'Hub' then
					for _, e in f:GetDescendants() do
						if e:IsA('ParticleEmitter') and e.Enabled then sum += e.Rate * (e.Lifetime.Min + e.Lifetime.Max) / 2 end
					end
				end
			end
			live = math.max(live, sum)
			pcall(function() draws = math.max(draws, Stats.SceneDrawcallCount) tris = math.max(tris, Stats.SceneTriangleCount) end)
		end
	end
end
table.sort(list)
local sum = 0 for _, d in list do sum += d end
local n = math.max(#list, 1)
return string.format('WATCH {"at":"%%s","list":"%%s","frames":%%d,"mean_ms":%%.1f,"p95_ms":%%.1f,"worst_ms":%%.1f,"streamed":%%d,"draws":%%d,"tris":%%d}',
	table.concat(shots, ' '), tostring(p:GetAttribute('QAFilmShots')), #list, sum / n * 1000, (list[math.ceil(n * 0.95)] or 0) * 1000, (list[#list] or 0) * 1000, live, draws, tris)
"""
READY = """if p:GetAttribute('DataLoaded') == true and p:GetAttribute('ActiveState') == 'Hub' and p:GetAttribute('IntroPending') ~= true and not p.PlayerGui:FindFirstChild('LoadingScreen') then return 'ready' end
return tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p:GetAttribute('IntroPending')) .. '|' .. tostring(p.PlayerGui:FindFirstChild('LoadingScreen') ~= nil)"""
# what the film must leave as it found it, or as the pick needs it
STATE = """local L, c, r = game:GetService('Lighting'), workspace.CurrentCamera, p.Character.HumanoidRootPart.Position
local left = {} for _, n in { 'FilmGrade', 'FilmWhip', 'FilmFocus', 'FallShock' } do if L:FindFirstChild(n) then table.insert(left, n) end end
for _, n in { 'FallStage', 'FallFilm', 'BlockFx', 'Meteors' } do if workspace:FindFirstChild(n) then table.insert(left, n) end end
local text = {} local g = p.PlayerGui:FindFirstChild('RescueUI')
for _, d in (if g then g:GetDescendants() else {}) do if d:IsA('TextLabel') and d.Text ~= '' and not d:GetAttribute('TextGlow') then table.insert(text, d.Text) end end
local bad = if g then require(game:GetService('ReplicatedStorage').Shared.UI.UIValidate)(g) else {} for _, b in bad do table.insert(text, 'UIValidate ' .. b) end
return string.format('clock %.2f bright %.2f ambient %s sky %s | root %.0f,%.1f,%.0f | cam %s %.0f,%.1f,%.0f fov %.0f | still there [%s] | text [%s] | skipped %s', L.ClockTime, L.Brightness, L.OutdoorAmbient:ToHex(),
	string.match(L:FindFirstChildOfClass('Sky').SkyboxBk, '%d+$') or '?', r.X, r.Y, r.Z, c.CameraType.Name, c.CFrame.X, c.CFrame.Y, c.CFrame.Z, c.FieldOfView, table.concat(left, ' '), table.concat(text, ' | '),
	tostring(string.find(tostring(p:GetAttribute('QARevealMarks')), 'skipFilm') ~= nil))"""
RING = "local t, g = os.clock(), nil repeat task.wait() g = p.PlayerGui:FindFirstChild('QteUI') until g and g.Enabled or os.clock() - t > 45 return 1"
ERRORS = r"error|Stack Begin|attempt to|FallFilm|WakeReveal\]|Film shots"


def watch(code="", stop=99, cap=75, press=False):
    """press = the player's part: E, again and again while the ring is there (one that is too early only wobbles it)"""
    look = WATCH % (cap, stop)
    if press:  # the client watches on by itself while the keys are sent
        client(code + f"p:SetAttribute('QAWatch', nil) task.spawn(function() p:SetAttribute('QAWatch', (function() {look} end)()) end) " + RING)
        studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [x for _ in range(9) for x in ({"action": "keyPress", "key_code": "E"}, {"action": "wait", "wait_time_ms": 170})]})
        raw = client("while not p:GetAttribute('QAWatch') do task.wait(0.1) end return p:GetAttribute('QAWatch') .. ' RING ' .. tostring(p:GetAttribute('QAQteLast'))")
        print("   the ring:", raw.rpartition(" RING ")[2])
    else:
        raw = studio.run(LP + code + look, "Client")
    m = re.search(r"WATCH (\{.*\})", raw)
    if not m:
        print("   no answer", raw[-300:])
        return None
    got = json.loads(m.group(1))
    got["at"] = [(k, float(v)) for k, v in (x.split("=") for x in got["at"].split())]
    got["list"] = [(n, float(a), float(b)) for n, a, b in (x.split(":") for x in got["list"].split())]
    return got


def table(got):
    """The measured lengths beside the film's own list (the crash's slow motion comes on top of that)."""
    at = [x for x in got["at"] if x[0] != "end"]
    end = next((t for k, t in got["at"] if k == "end"), None)
    out = []
    for i, (k, t) in enumerate(at):
        nxt = at[i + 1][1] if i + 1 < len(at) else end
        name, _, length = got["list"][int(k) - 1]
        out.append(f"{name} {'?' if nxt is None else f'{nxt - t:.2f}'}/{length:.2f}")
    total = f"{end - at[0][1]:.2f} s" if end and at else "not finished"
    print("   shots (measured/list):", ", ".join(out))
    print(f"   total {total} | frames {got['frames']} mean {got['mean_ms']} ms p95 {got['p95_ms']} worst {got['worst_ms']} | particles {got['streamed']} draws {got['draws']} tris {got['tris']}", flush=True)
    return total


def film(on):
    r = studio.call("video_capture", {"is_start": on, "datamodel_type": "Client"})
    v = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    return pathlib.Path(v.group(1).replace("\\\\", "\\")) if v else None


def offset(clip, at, first, last):
    """Clip seconds minus game seconds: of the offsets that put a shot's start on a cut of the picture and the stretch's end where
    the recording was stopped (at once, or 1.2 s and a call after the film), the one that puts the most starts on cuts (0.08 s
    either way); None under two."""
    keys = [str(i) for i in range(first, last + 2) if str(i) in at]
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", subprocess.run([FFMPEG, "-i", str(clip)], capture_output=True, text=True, errors="replace").stderr)
    if not keys or not m:
        return None
    long = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])
    end, tail = (at[str(last + 1)], 0) if str(last + 1) in at else (at["end"], 1.35)
    for score in (0.2, 0.1):  # a cut from one dark shot to the next scores low
        cs = cuts(clip, score)
        fits = [o for o in {c - at[k] for c in cs for k in keys} if at[keys[0]] + o > -0.1 and abs(long - end - o - tail) < 0.4]
        n = {o: sum(any(abs(c - o - at[k]) <= 0.08 for c in cs) for k in keys) for o in fits}
        best = max(fits, key=lambda o: (n[o], -o), default=None)
        if best is not None and n[best] > 1:
            return best
    return None


def frames(clip, got, first, last):
    """Shots first..last as pictures of their first, middle and last tenth, placed by the clip's own cuts; and (clip, start, end)
    of that stretch in the clip."""
    at = {k: t for k, t in got["at"]}
    off = offset(clip, at, first, last)
    if off is None:
        print("   the clip's cuts do not match the shots:", clip)
        return [], None
    font, out = ImageFont.load_default(20), []
    for i in range(first, last + 1):
        a, b = at.get(str(i)), at.get(str(i + 1), at.get("end"))
        if a is None or b is None:
            continue
        for u in (0.06, 0.5, 0.94):
            r = subprocess.run([FFMPEG, "-loglevel", "error", "-ss", f"{a + (b - a) * u + off:.3f}", "-i", str(clip), "-frames:v", "1", "-vf", "scale=640:-2",
                                "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
            if r.stdout:
                im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
                start = got["list"][i - 1][1]
                ImageDraw.Draw(im).text((8, 4), f"{i} {got['list'][i - 1][0]} {start + got['list'][i - 1][2] * u:.1f}s", fill=(255, 240, 60), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
                out.append(im)
    return out, (clip, max(0, at[str(first)] + off - (0.4 if first == 1 else 0)), at.get(str(last + 1), at.get("end", 0) + 1.2) + off)


def join(parts, out):
    """The film as one video."""
    parts = [x for x in parts if x]
    if not parts:
        return
    sound = all("Audio:" in subprocess.run([FFMPEG, "-i", str(c)], capture_output=True, text=True, errors="replace").stderr for c, _, _ in parts)
    f = "".join(f"[{i}:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS,scale=1280:-2[v{i}];" + (f"[{i}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS[a{i}];" if sound else "") for i, (_, a, b) in enumerate(parts))
    f += "".join(f"[v{i}]" + (f"[a{i}]" if sound else "") for i in range(len(parts))) + f"concat=n={len(parts)}:v=1:a={int(sound)}[v]" + ("[a]" if sound else "")
    r = subprocess.run([FFMPEG, "-y", "-loglevel", "error", *[x for c, _, _ in parts for x in ("-i", str(c))], "-filter_complex", f, "-map", "[v]", *(["-map", "[a]"] if sound else []),
                        "-c:v", "libx264", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], capture_output=True, text=True, errors="replace")
    print("   film", out, "with sound" if sound else "silent", r.stderr[-200:], flush=True)


def sheet(cells, out):
    if not cells:
        return
    w, h = cells[0].size
    cols = 6
    big = Image.new("RGB", (cols * w, h * -(-len(cells) // cols)))
    for i, im in enumerate(cells):
        big.paste(im.resize((w, h)), (i % cols * w, i // cols * h))
    big.save(out, quality=88)
    print("   sheet", out, big.size, flush=True)


def seed(save):
    """ProfileManager's Studio seam TestOldSave: a save past the first flight"""
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(save) if save else 'nil'}) return 1", "Edit")


def landing(n, zone, fight="", ring=""):
    force = f"p:SetAttribute('QAFallOpening', {PART['open']}) p:SetAttribute('QAFallEnding', {PART['end']}) p:SetAttribute('QAFallFight', {fight or 'nil'}) p:SetAttribute('QAFallQte', {repr(ring.capitalize()) if ring in ('good', 'miss') else 'nil'}) p:SetAttribute('QAQteLast', nil) "
    return force + START % landing_json(f"film{n}{int(time.time()) % 1000}", n, 50, CLOUDS).replace('"ZoneId": 1', f'"ZoneId": {zone}')


def section(zone):
    """the section's own sky and light, as a flight leaves them"""
    client(f"workspace:SetAttribute('QASection', nil) workspace:SetAttribute('QASection', {zone}) task.wait(2.5) return 1")


def abort():
    client("p:SetAttribute('QAReveal', 'abort') task.wait(2) return 1")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    studio_win.run("big")
    print("device", ui_sweep.set_device(DEV[1], DEV[2], DEV[3], "Edit").strip()[-14:])
    seed(SAVE)
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
    report = {"device": DEV[0]}

    def keep(case, label, clip, part="-0"):
        if clip:
            to = OUT / f"{case}{part}_{label}.mp4"
            shutil.copyfile(clip, to)
            return to
        print("   no video")
        return None
    try:
        for _ in range(90):
            st = client(READY)
            if st.endswith("ready"):
                break
            time.sleep(2)
        print("hub", st, flush=True)
        time.sleep(2)
        for name in CASES:
            case, _, how = name.partition("@")
            zone, fight, ring = (how.split(":") + ["", ""])[:3]
            label = DEV[0] + (f"_zone{zone}" if zone else "") + (f"_fight{fight}" if fight else "") + (f"_{ring}" if ring else "")
            how = (zone or "1", fight, ring)
            if case == "calm":
                client(REDUCED % "true")
            print(name, flush=True)
            review_play.front()
            section(how[0])
            report[name + " before"] = client(STATE)
            cells, spans = [], []
            if case in ("whole", "calm"):
                film(True)
                a = watch(landing(1, *how), stop=SECOND)
                clip = keep(case, label, film(False), "-1")
                abort()
                if clip and a:
                    more, span = frames(clip, a, 1, SECOND - 1)
                    cells, spans = cells + more, spans + [span]
                if a and not fight:  # the game never plays a fight twice running
                    how = (how[0], {"dive": 1, "fingers": 2, "charge": 3}[a["list"][7][0]], ring)
                section(how[0])  # the way home put the hub's sky back
                watch(landing(1, *how), stop=ARM)  # the second half: the same landing again
                film(True)
                c = watch(press=ring == "press")
                report[name + " pick"] = client("task.wait(1.2) " + STATE)
                clip = keep(case, label, film(False), "-2")
                if a and c and str(SECOND) in dict(c["at"]):
                    shift = dict(c["at"])[str(SECOND)] - dict(a["at"])[str(SECOND)]
                    got = {**c, "at": [(k, t + shift) for k, t in a["at"] if k != str(SECOND)] + [x for x in c["at"] if x[0] == "end" or int(x[0]) >= SECOND]}
                    got["frames"] += a["frames"]
                    got["worst_ms"] = max(a["worst_ms"], c["worst_ms"])
                    report[name] = {**got, "total": table(got)}
                    if clip:
                        more, span = frames(clip, got, SECOND, len(got["list"]))
                        cells, spans = cells + more, spans + [span]
            else:
                film(True)
                if case == "skip":
                    watch(landing(5, *how), stop=1)
                    time.sleep(2)  # a click in the film's first second does not count
                    # in the picture on every device; 640, 300 lay on a phone's lower black bar, where RevealUI's button does not reach
                    studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": 320, "y": 150}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
                    got = watch(cap=20)
                    got = got and {**got, "at": [("1", got["at"][0][1]), got["at"][-1]]}
                else:
                    got = watch(landing(5, *how), press=ring == "press")
                report[name + " pick"] = client("task.wait(1.2) " + STATE)
                clip = keep(case, label, film(False))
                if got:
                    report[name] = {**got, "total": table(got)}
                    if clip:
                        cells, span = frames(clip, got, 1, len(got["list"]))
                        spans = [span]
            print("   the pick:", report.get(name + " pick"))
            abort()
            report[name + " after"] = client(STATE)
            if case == "calm":
                client(REDUCED % "false")
            print("   before:  ", report[name + " before"])
            print("   after:   ", report[name + " after"], flush=True)
            sheet(cells, OUT / f"{case}_{label}.jpg")
            join(spans, OUT / f"{case}_{label}.mp4")
        con = studio.call("get_console_output", {})
        L = [re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x)[:300] for x in con.splitlines() if "TeamCreate" not in x]
        report["errors"] = [x for i, x in enumerate(L) if re.search(ERRORS, x, re.I) or "Stack Begin" in " ".join(L[max(i - 1, 0):i + 2])][-30:]  # a trace with its message and its first line
        print("errors", len(report["errors"]))
        for x in report["errors"][-14:]:
            print("   ", x)
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
        (OUT / f"{DEV[0]}.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
        time.sleep(2)
        seed(None)
        studio.run('local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("hd_1080") task.wait(1) return 1', "Edit")


if __name__ == "__main__":
    main()
