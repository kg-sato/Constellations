"""Films the pet reveals (src/client/Pets/RevealFilm.luau) in Play through their Studio-only seam and cuts each into a sheet
with every shot at its first, middle and last tenth (docs/FILM_PLAN.md section 6). Starts and stops Play.
    python tools/reveal_film.py <tag> <case ...> [dev=pc_16x9] [out=<folder>] [film=0] [calm=1] [skip=<seconds>] [hold=1] [half=1] [probe=<file.luau>]
case = Rarity[:short][:Size][:SpeciesId], e.g. Common Common:short Mythic:Huge Legendary:short:CosmicLion
film=0 plays without filming (marks, lengths, errors, frame times only). skip = a real click that many seconds in. calm = Reduced Motion.
probe = Luau run on every frame of the film (p = the player, played = its second, shot = its shot, notes = lines to print).
A film over 23 s is played twice and joined (video_capture stops at 30 s); half=1 films only its first 23 s. What the light, the camera and the sky are before and after each
film is printed as left / LEFT CHANGED.
Writes <out>/<tag>_<dev>_<case>.mp4 and .jpg and <tag>_<dev>.json (lengths, shots, frame times, errors); default out: qa/reveal_film."""
import io, json, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import review_play, studio, studio_win, ui_sweep  # noqa: E402
from film_sheet import cuts, join, offset, seed  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
LP = "local p = game:GetService('Players').LocalPlayer "
SIZES = {"Normal", "Big", "Large", "Huge", "Massive", "Gigantic", "Gargantuan", "Titan", "Colossal"}
args = [a for a in sys.argv[1:] if "=" not in a]
opts = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
TAG = args[0] if args else "run"
DEV = opts.get("dev", "pc_16x9")
OUT = pathlib.Path(opts.get("out", ROOT / "qa" / "reveal_film"))
FILM = opts.get("film", "1") != "0"

WATCH = """
local p = game:GetService('Players').LocalPlayer
%s
local RS, Stats = game:GetService('RunService'), game:GetService('Stats')
local from, list, live, draws, tris, state, played, notes = os.clock(), {}, 0, 0, 0, '', 0, {}
local folders = { 'RevealFilm', 'AerialFX', 'RescueStormClouds', 'PetVisuals' }
while os.clock() - from < 80 do
	local dt = RS.RenderStepped:Wait()
	local now = p:GetAttribute('RevealFilmState') or ''
	if now == 'play' then
		played += dt
		if played > %s or p:GetAttribute('RevealFilmShot') == '%s' then
			state = 'stopped'
			break
		end
		table.insert(list, dt)
		do
			local shot = p:GetAttribute('RevealFilmShot') or ''
			%s
		end
		if #list %% 20 == 0 then
			local n = 0
			for _, name in folders do
				local f = workspace:FindFirstChild(name)
				for _, e in (if f then f:GetDescendants() else {}) do
					if e:IsA('ParticleEmitter') and e.Enabled then n += e.Rate * (e.Lifetime.Min + e.Lifetime.Max) / 2 end
				end
			end
			live = math.max(live, n)
			pcall(function() draws = math.max(draws, Stats.SceneDrawcallCount) tris = math.max(tris, Stats.SceneTriangleCount) end)
		end
	elseif now == 'done' or (now == '' and state == 'play') then
		state = now
		break
	end
	state = now
end
if state ~= 'stopped' then task.wait(%s) end
table.sort(list)
local sum = 0
for _, d in list do sum += d end
local n = math.max(#list, 1)
local cam = workspace.CurrentCamera
return string.format('WATCH {"state":"%%s","frames":%%d,"mean_ms":%%.1f,"p95_ms":%%.1f,"worst_ms":%%.1f,"streamed":%%d,"draws":%%d,"tris":%%d,"mode":"%%s","notes":%%s}',
	state, #list, sum / n * 1000, (list[math.ceil(n * 0.95)] or 0) * 1000, (list[#list] or 0) * 1000, live, draws, tris, tostring(cam.CameraType), game:GetService('HttpService'):JSONEncode(notes))
"""
PROBE = pathlib.Path(opts["probe"]).read_text(encoding="utf-8") if opts.get("probe") else ""


STATE = """local L, c, U = game:GetService('Lighting'), workspace.CurrentCamera, {}
for _, g in p.PlayerGui:GetChildren() do if g:IsA('ScreenGui') and g.Enabled and g.Name ~= 'ImpactFX' then table.insert(U, g.Name) end end -- (made by the first hit, it stays)
table.sort(U)
local left = {} for _, n in { 'RevealFilm', 'AerialFX', 'RescueStormClouds' } do local f = workspace:FindFirstChild(n) if f and #f:GetChildren() > 0 then table.insert(left, n) end end
for _, e in L:GetChildren() do if e:IsA('PostEffect') and e.Enabled then table.insert(left, e.Name) end end
return string.format('STATE clock %.1f bright %.2f ambient %s fogs %.3f sky %s | cam %s fov %.0f | still there [%s] | guis [%s]', L.ClockTime, L.Brightness, L.OutdoorAmbient:ToHex(),
	(L:FindFirstChildOfClass('Atmosphere') or { Density = 0 }).Density, string.match(L:FindFirstChildOfClass('Sky').SkyboxBk, '%d+$') or '?', c.CameraType.Name, c.FieldOfView, table.concat(left, ' '), table.concat(U, ' '))"""


VALID = """local bad = {}
for _, n in { 'RevealUI', 'RevealBars' } do for _, b in require(game:GetService('ReplicatedStorage').Shared.UI.UIValidate)(p.PlayerGui[n]) do table.insert(bad, (string.gsub(b, '.*PlayerGui%.', ''))) end end
return 'VALID problems=' .. #bad .. ' ' .. table.concat(bad, ' ; ', 1, math.min(#bad, 12))"""


def state():
    return (re.findall(r"STATE ([^\n\"]*)", studio.run(LP + STATE, "Client")) or ["?"])[-1]


def watch(q=None, cap=80.0, stop="-", hold=0.0):
    """Follows the film (q starts one first) until it is over, `cap` seconds of it have been seen, or shot `stop` begins."""
    first = f"p:SetAttribute('QARevealFilm', '') task.wait(0.3) p:SetAttribute('QARevealFilm', '{json.dumps(q)}')" if q else ""
    raw = studio.run(WATCH % (first, cap, stop, PROBE, hold), "Client")
    m = re.search(r"WATCH (\{.*\})", raw)
    return json.loads(m.group(1)) if m else {"state": "?", "raw": raw[-300:]}


def roll(on):
    """Studio's own recorder; off: the clip"""
    r = studio.call("video_capture", {"is_start": on, "datamodel_type": "Client"})
    v = re.search(r'"video"\s*:\s*"([^"]+)"', r)
    return pathlib.Path(v.group(1).replace("\\\\", "\\")) if v else None


def click():
    """a real left click in the open picture"""
    x, y = map(int, re.findall(r"VIEW (\d+) (\d+)", studio.run("local v = workspace.CurrentCamera.ViewportSize return string.format('VIEW %d %d', v.X, v.Y)", "Client"))[-1])
    return studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": x // 2, "y": int(y * 0.4)}, {"action": "mouseButtonClick", "mouse_button": "left"}]})[-60:]


def log_of(rarity):
    lines = re.findall(r"\[RevealFilm\] " + rarity + r" (?:short|whole)[^\"\n\\]*", studio.call("get_console_output", {}))
    return lines[-1] if lines else ""


def parse(case):
    bits = case.split(":")
    q = {"Rarity": bits[0]}
    for b in bits[1:]:
        if b == "short":
            q["Short"] = True
        elif b in SIZES:
            q["Size"] = b
        elif b:
            q["SpeciesId"] = b
    if opts.get("calm"):
        q["Calm"] = True
    if DEV.startswith("phone"):
        q["Phone"] = True  # the picture's shape alone does not make the game take a phone's budget
    q["Hold"] = float(opts.get("hold", 1)) + 1.5
    return q


def shots_of(line):
    """[(name, second by the film's clock)] from RevealFilm's log line."""
    return [(a, float(b)) for a, b in re.findall(r"(\w+\d+)@[\d.]+ \(([\d.]+) s\)", line)]


def frame_zero(clip):
    """The second of the clip the film starts at: its first 4 s cut from the bright hub to the dark storm the film opens on."""
    raw = subprocess.run([FFMPEG, "-loglevel", "error", "-i", str(clip), "-vf", "fps=30,scale=32:18", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True).stdout
    light = np.frombuffer(raw, np.uint8).reshape(-1, 18, 32, 3).mean(axis=(1, 2, 3))
    dark = np.flatnonzero(light[:120] < 60)
    return (int(dark[0]) if len(dark) else 0) / 30, float(light[int(dark[0])] if len(dark) else -1), len(light) / 30


def sheet(parts, shots, total, out):
    """parts = [(clip, clip second of the film's second 0, from, to)]: each shot's first, middle and last tenth"""
    ends = [s for _, s in shots[1:]] + [total]
    want = [(name, a + (b - a) * u) for (name, a), b in zip(shots, ends) for u in (0.1, 0.5, 0.92)]
    w, cells, font = 460, [], ImageFont.load_default(18)
    for name, t in want:
        clip, zero = next(((c, z) for c, z, a, b in parts if a <= t < b), parts[-1][:2])
        r = subprocess.run([FFMPEG, "-loglevel", "error", "-ss", f"{max(0, zero + t):.3f}", "-i", str(clip), "-frames:v", "1", "-vf", f"scale={w}:-2",
                            "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        if not r.stdout:
            continue
        im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
        ImageDraw.Draw(im).text((8, 4), f"{name} {t:.2f}s", fill=(255, 240, 60), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
        cells.append(im)
    if not cells:
        return "no frames"
    cols = 6
    h = cells[0].height
    big = Image.new("RGB", (cols * w, h * -(-len(cells) // cols)))
    for i, im in enumerate(cells):
        big.paste(im, (i % cols * w, i // cols * h))
    big.save(out, quality=88)
    return f"{len(cells)} of {len(want)} frames"


def play(q, hold, **kw):
    """The film, with skip= a real click that many seconds in"""
    skip = float(opts["skip"]) if opts.get("skip") else None
    got = watch(q, hold=hold, **({**kw, "cap": skip} if skip else kw))
    if skip:
        print("    click", click())
        got = {**watch(hold=hold), "skipped": skip}
    return got


def film(case, q, name, hold):
    """One case, filmed: the film's own numbers, its clip and its sheet"""
    roll(True)
    got = play(q, hold, cap=23)
    first = roll(False)
    late = got["state"] == "stopped"
    if late:
        rest = watch()
        got = {**got, **{k: max(got[k], rest[k]) for k in ("p95_ms", "worst_ms", "streamed", "draws", "tris") if k in rest}, "frames": got["frames"] + rest.get("frames", 0)}
    got["log"] = log_of(q["Rarity"])
    shots, clock = shots_of(got["log"]), re.search(r"([\d.]+) s by the clock", got["log"])
    if not first or not shots or not clock:
        return {**got, "sheet": "no clip or no log"}
    total = float(clock.group(1))
    raw = OUT / "raw"
    raw.mkdir(exist_ok=True)
    a = pathlib.Path(shutil.copyfile(first, raw / f"{name}-a.mp4"))
    zero, off, length = frame_zero(a)
    parts = [(a, zero, 0, total + hold)]
    if late and not opts.get("half"):
        time.sleep(1.5)
        watch(q, stop="world 1")
        roll(True)
        watch(hold=hold)
        second = roll(False)
        b = pathlib.Path(shutil.copyfile(second, raw / f"{name}-b.mp4")) if second else None
        at = {**{str(i): s for i, (_, s) in enumerate(shots, 1)}, "end": total}
        third = next((i for i, (n, _) in enumerate(shots, 1) if n == "world3"), 1)  # the clip rolls from somewhere in the world's first two shots
        o = offset(str(b), at, third, len(shots)) if b else None
        cut = next((s for _, s in shots if o is not None and s + o > 0.3), None)
        if cut is None or cut > length - zero:
            print("    the second half does not line up", o, cut, length, zero)
        else:
            near = lambda clip, at: min([c for c in cuts(clip) if abs(c - at) < 0.12], key=lambda c: abs(c - at), default=at)
            ca, cb = near(str(a), zero + cut), near(str(b), o + cut)  # joined on the cut in the pictures: a frame of the next shot before it reads as a blink
            parts = [(a, zero, 0, ca - zero), (b, cb - ca + zero, ca - zero, total + hold)]
    got["sheet"] = f"start {zero:.2f} s (light {off:.0f}), " + sheet(parts, shots, total, OUT / f"{name}.jpg")
    join([(c, max(0, z + x), z + y) for c, z, x, y in parts], OUT / f"{name}.mp4")
    return got


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    label, dev, w, h = [d for d in ui_sweep.DEVICES if d[0] == DEV][0]
    if FILM:
        studio_win.run("big")
    print("device", ui_sweep.set_device(dev, w, h, "Edit").strip()[-14:])
    seed(json.dumps({"Landings": 5, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6}))  # a save past the first flight, or the game's own opening film takes the camera
    print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
    report = {"tag": TAG, "dev": DEV, "cases": {}}
    try:
        for _ in range(60):
            st = studio.run(LP + "return tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p:GetAttribute('IntroPending')) "
                            ".. '|' .. tostring(p:GetAttribute('CineState'))", "Client").strip().splitlines()[-1:]
            if st and st[0].endswith(("Hub|nil|nil", "Hub|false|nil", "Hub|nil|", "Hub|false|")) and "true|" in st[0] and "GONE" in studio.run(LP + "return if p.PlayerGui:FindFirstChild('LoadingScreen') then 'THERE' else 'GONE'", "Client"):
                break
            time.sleep(2)
        time.sleep(2)
        studio.run("local p = game:GetService('Players'):GetPlayers()[1] p.Character:PivotTo(CFrame.new(60, 6, -60)) return 1", "Server")
        time.sleep(1.5)
        # the cover's clouds are in memory from about the twelfth second of a session on; no player gets to a reveal before that
        studio.run(LP + "for _ = 1, 40 do local k = p.PlayerGui:FindFirstChild('PopKeep') if k and #k:GetChildren() >= 4 then break end task.wait(0.5) end return 1", "Client")
        for case in args[1:]:
            q = parse(case)
            name = f"{TAG}_{DEV}_{case.replace(':', '-')}"
            before, hold = state(), float(opts.get("hold", 1))
            if FILM:
                review_play.front()
                got = film(case, q, name, hold)
            else:
                got = play(q, hold)
                got["log"] = log_of(q["Rarity"])
            print(case, {k: v for k, v in got.items() if k != "log"}, flush=True)
            print("   ", got["log"][:900], flush=True)
            time.sleep(2.5)
            after = state()
            got["after"] = after
            print("    left as found" if after == before else f"    LEFT CHANGED\n      before {before}\n      after  {after}", flush=True)
            report["cases"][case] = got
            time.sleep(1.2)
        print("UI", re.findall(r"VALID [^\n\"]*", studio.run(LP + VALID, "Client"))[-1:], flush=True)
        con = studio.call("get_console_output", {})
        lines = con.splitlines()
        # a stack names the script, the line before it says what went wrong
        errs = [" | ".join(s.strip() for s in lines[max(i - 1, 0):i + 3]) if "Stack Begin" in x else x for i, x in enumerate(lines)
                if re.search(r"error|Stack Begin|attempt to|RevealFilm\].*:|RareWorldKit|Film shots", x, re.I) and "TeamCreate" not in x and "s by the clock" not in x]
        report["errors"] = [re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x)[:400] for x in errs[-30:]]
        print("errors", len(errs), flush=True)
        for x in report["errors"][-14:]:
            print("   ", x[:300])
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
        (OUT / f"{TAG}_{DEV}.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
        time.sleep(2)
        seed(None)
        studio.run('local s = game:GetService("StudioDeviceSimulatorService") s:SetDeviceAsync("hd_1080") task.wait(1) return 1', "Edit")


if __name__ == "__main__":
    if len(args) < 2:
        sys.exit(__doc__)
    main()
