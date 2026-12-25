"""Films the pet reveals (src/client/Pets/RevealFilm.luau) in Play through their Studio-only seam and cuts each into a sheet
with every shot at its first, middle and last tenth (docs/FILM_PLAN.md section 5). Starts and stops Play.
    python tools/reveal_film.py <tag> <case ...> [dev=pc_16x9] [out=<folder>] [film=0] [calm=1] [fast=1] [skip=<seconds>] [hold=1] [half=1] [count=1] [wing=1] [probe=<file.luau>]
case = Rarity[:short][:Size][:SpeciesId][:row-3][:only][:n-3][:exit-dig][:end-hug][:zone-7], e.g. Common Common:short Mythic:Huge Legendary:short:CosmicLion
n, exit, end, zone = which version of the film (RevealWorlds/Takes): its number, the way out, the ending, the section.
row = so many pets came at once, 2 to 10, the others out of ROW below: after the film he rubs his eyes and all of them stand there (Pets/AllOfThem);
only = that scene without the film, as for pets called back. E.g. Rare:short:row-3 Legendary:only:row-2 Common:only:row-10 Rare:only:row-4:calm Rare:only:row-5:skip-2
A case can bring its own :fast, :calm, :count and :skip-9, so that one Play does for all of them.
count=1 also writes <case>_count.jpg: the odds as they climb, and says whether every number seen was whole, with commas, and higher than the last.
film=0 plays without filming (marks, lengths, errors, frame times only). skip = a real click that many seconds in. calm = Reduced Motion. fast = the player's faster films (also halves an error sweep). wing = the tier he wears.
probe = Luau run on every frame of the film (p = the player, played = its second, shot = its shot, notes = lines to print, mem = yours to keep things in).
A film over 23 s is played twice and joined (video_capture stops at 30 s); half=1 films only its first 23 s. What the light, the camera and the sky are before and after each
film is printed as left / LEFT CHANGED.
The sheets are cut after Play by a run of its own (sheets=1, which can be called again at any time), so nobody waits for Studio meanwhile.
Writes <out>/<tag>_<dev>_<case>.mp4 and .jpg and <tag>_<dev>.json (lengths, shots, frame times, errors); default out: qa/reveal_film."""
import io, json, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
import review_play, studio, studio_win, ui_sweep  # noqa: E402
from film_sheet import cuts, join, seed  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
FFMPEG = r"C:\Users\kgsat\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
LP = "local p = game:GetService('Players').LocalPlayer "
TAKE = {"n": "N", "exit": "Exit", "end": "End", "zone": "Zone"}
OWN = {"fast", "calm", "count", "skip"}
# who comes along: a giant and a little one of one kind, mutations, every size beside every other
ROW = [{"Rarity": "Common", "Size": "Colossal"}, {"Rarity": "Common"}, {"Rarity": "Rare", "Mut": "Golden"}, {"Rarity": "Uncommon", "Size": "Huge"}, {"Rarity": "Epic", "Mut": "Diamond"},
       {"Rarity": "Common", "Size": "Big", "Mut": "Ruby"}, {"Rarity": "Rare", "Size": "Titan"}, {"Rarity": "Uncommon"}, {"Rarity": "Epic", "Size": "Large"}]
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
local from, list, live, draws, tris, state, played, notes, mem = os.clock(), {}, 0, 0, 0, '', 0, {}, {}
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
			if dt > 0.06 then -- a frame that took long, and where
				table.insert(notes, string.format('SLOW %%s at %%.2f s: %%d ms', shot, played, dt * 1000))
			end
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
# every number of the odds: the shot, the seconds since it began, the words; first the place they have in the picture
COUNT = """
if mem.shot ~= shot then mem.shot, mem.at = shot, if mem.shot then played else nil end
local n = p.PlayerGui:FindFirstChild('RevealUI') and p.PlayerGui.RevealUI:FindFirstChild('Number', true)
if mem.at and n and n:FindFirstChild('Word') and n.Word.TextTransparency < 0.9 then
	local s = n.Word.Text .. ' '
	for k = 1, 12 do s ..= if n:FindFirstChild('Place' .. k) then n['Place' .. k].Text else '' end
	if not mem.box then
		mem.box = true
		local v, i = workspace.CurrentCamera.ViewportSize, game:GetService('GuiService'):GetGuiInset()
		table.insert(notes, string.format('BOX %.4f %.4f %.4f %.4f', n.AbsolutePosition.X / v.X, (n.AbsolutePosition.Y + i.Y) / v.Y, n.AbsoluteSize.X / v.X, n.AbsoluteSize.Y / v.Y))
	end
	if mem.last ~= s then
		mem.last = s
		table.insert(notes, string.format('%s|%.3f|%s', shot, played - mem.at, s))
	end
end
"""
# the second playing of a long film is lined up with the first by a magenta picture of six frames, before the shot it is joined at
FLASH = """
if not mem.flash then
	local g, f = Instance.new('ScreenGui'), Instance.new('Frame')
	g.Name, g.IgnoreGuiInset, g.DisplayOrder, f.Size, f.BackgroundColor3, f.Parent = 'QAFlash', true, 10000, UDim2.fromScale(1, 1), Color3.new(1, 0, 1), g
	g.Parent = p.PlayerGui
	mem.flash, mem.frames, mem.seen = g, 0, shot
end
mem.frames += 1
if mem.frames == 6 then
	mem.flash:Destroy()
	table.insert(notes, string.format('FLASH|-|%.3f', played))
end
if mem.seen ~= shot then
	mem.seen = shot
	table.insert(notes, string.format('SHOT|%s|%.3f', shot, played))
end
"""


def probes():
    return (pathlib.Path(opts["probe"]).read_text(encoding="utf-8") if opts.get("probe") else "") + (COUNT if opts.get("count") else "")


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


def watch(q=None, cap=80.0, stop="-", hold=0.0, probe=None):
    """Follows the film (q starts one first) until it is over, `cap` seconds of it have been seen, or shot `stop` begins."""
    first = f"p:SetAttribute('QARevealFilm', '') task.wait(0.3) p:SetAttribute('QARevealFilm', '{json.dumps(q)}')" if q else ""
    raw = studio.run(WATCH % (first, cap, stop, probes() if probe is None else probe, hold), "Client")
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
    lines = re.findall(r"\[RevealFilm\] " + rarity + r" (?:short|whole|only)[^\"\n\\]*", studio.call("get_console_output", {}))
    return lines[-1] if lines else ""


def parse(case):
    bits = case.split(":")
    q = {"Rarity": bits[0]}
    for b in bits[1:]:
        if b == "short":
            q["Short"] = True
        elif b == "only":
            q["Only"] = True
        elif b.startswith("row-"):
            q["All"] = ROW[: int(b[4:]) - 1]
        elif b in SIZES:
            q["Size"] = b
        elif b.partition("-")[0] in TAKE:
            k, _, v = b.partition("-")
            q[TAKE[k]] = int(v) if v.isdigit() else v
        elif b and b.partition("-")[0] not in OWN:
            q["SpeciesId"] = b
    q["Calm"], q["Fast"] = bool(opts.get("calm")), bool(opts.get("fast"))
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


def lined_up(clip, notes, shots):
    """The second half's clip seconds minus the film's, and the film's second its magenta picture went away; None without one."""
    n = [x.split("|") for x in notes if x.startswith(("FLASH", "SHOT"))]
    gone, first = next((float(x[2]) for x in n if x[0] == "FLASH"), None), next((x for x in n if x[0] == "SHOT"), None)
    if gone is None or first is None:
        return None
    raw = subprocess.run([FFMPEG, "-loglevel", "error", "-i", str(clip), "-t", "8", "-vf", "fps=60,scale=8:8", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    r, g, b = np.frombuffer(raw, np.uint8).reshape(-1, 64, 3).mean(axis=1).T
    pink = np.flatnonzero((r > 180) & (b > 180) & (g < 90))
    if not len(pink):
        return None
    at = dict(shots)[first[1].replace(" ", "")] - (float(first[2]) - gone)
    return (pink[-1] + 1) / 60 - at, at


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


def count_sheet(parts, shots, notes, out):
    """the odds cut out of the picture at every number (of more than 36: the first and last twelve and some between)"""
    box = next((list(map(float, n.split()[1:])) for n in notes if n.startswith("BOX")), None)
    began = dict(shots)
    seen = [(began[a] + float(b), words) for a, b, words in (n.replace(" ", "", 1).split("|") for n in notes if "|1 in " in n and n[-1].isdigit()) if a in began]
    if not box or not seen:
        return "no numbers seen"
    whole = all(re.fullmatch(r"1 in \d{1,3}(,\d{3})*", w) for _, w in seen)
    value = [int(re.sub(r"\D", "", w[5:]) or 0) for _, w in seen]
    n = len(seen)
    pick = range(n) if n <= 36 else sorted({*range(12), *range(n - 12, n), *(round(12 + i * (n - 25) / 11) for i in range(12))})
    cells, font = [], ImageFont.load_default(16)
    for i in pick:
        t, words = seen[i]
        t += 0.02 if i < n - 1 else 0.35  # (the last one stands: after its slam)
        clip, zero = next(((c, z) for c, z, a, b in parts if a <= t < b), parts[-1][:2])
        r = subprocess.run([FFMPEG, "-loglevel", "error", "-ss", f"{max(0, zero + t):.3f}", "-i", str(clip), "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        if not r.stdout:
            continue
        im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
        x, y, w, h = box[0] * im.width, box[1] * im.height, box[2] * im.width, box[3] * im.height
        im = im.crop((int(x - 0.05 * w), int(y - 0.35 * h), int(x + 1.05 * w), int(y + 1.25 * h)))
        im = im.resize((400, round(im.height * 400 / im.width)))
        ImageDraw.Draw(im).text((6, 2), f"{t - seen[0][0]:.2f} s", fill=(255, 240, 60), font=font, stroke_width=2, stroke_fill=(0, 0, 0))
        cells.append(im)
    if cells:
        h = max(c.height for c in cells)
        big = Image.new("RGB", (6 * 400, h * -(-len(cells) // 6)))
        for i, im in enumerate(cells):
            big.paste(im, (i % 6 * 400, i // 6 * h))
        big.save(out, quality=90)
    return (f"{n} numbers in {seen[-1][0] - seen[0][0]:.2f} s, {seen[0][1]} .. {seen[-1][1]}, whole with commas: {whole}, each higher than the last: "
            f"{all(b > a for a, b in zip(value, value[1:]))}, longest wait {max([b[0] - a[0] for a, b in zip(seen, seen[1:])], default=0):.2f} s")


def play(q, hold, **kw):
    """The film, with skip= a real click that many seconds in"""
    skip = float(opts["skip"]) if opts.get("skip") else None
    got = watch(q, hold=hold, **({**kw, "cap": skip} if skip else kw))
    if skip:
        print("    click", click())
        got = {**watch(hold=hold), "skipped": skip}
    return got


def film(q, name, hold):
    """One case, filmed: the film's own numbers and its raw clips (cut_up makes the rest out of them)"""
    raw = OUT / "raw"
    raw.mkdir(exist_ok=True)
    roll(True)
    got = play(q, hold, cap=23)
    first = roll(False)
    late = got["state"] == "stopped"
    if late:
        rest = watch()
        got = {**got, **{k: max(got[k], rest[k]) for k in ("p95_ms", "worst_ms", "streamed", "draws", "tris") if k in rest}, "frames": got["frames"] + rest.get("frames", 0)}
    got["log"], got["hold"], got["counted"], got["fast"], got["clips"] = log_of(q["Rarity"]), hold, bool(opts.get("count")), q["Fast"], 0
    if first:
        shutil.copyfile(first, raw / f"{name}-a.mp4")
        got["clips"] = 1
    if first and late and not opts.get("half"):
        time.sleep(1.5)
        watch(q, stop="world 1")
        roll(True)
        got["notes"] = watch(hold=hold, probe=probes() + FLASH).get("notes", [])  # (this one saw every later shot begin)
        second = roll(False)
        if second:
            shutil.copyfile(second, raw / f"{name}-b.mp4")
            got["clips"] = 2
    return got


def cut_up(name, got):
    """The sheet, the odds and the whole film out of a case's raw clips. Needs no Studio."""
    shots, clock = shots_of(got["log"]), re.search(r"([\d.]+) s by the clock", got["log"])
    if not got.get("clips") or not shots or not clock:
        return {"sheet": "no clip or no log"}
    rate = 2 if got.get("fast") or "-fast" in name else 1  # (the log gives the seconds at the usual speed)
    shots = [(n, s / rate) for n, s in shots]
    total, hold, a, b, out = float(clock.group(1)) / rate, got["hold"], OUT / "raw" / f"{name}-a.mp4", OUT / "raw" / f"{name}-b.mp4", {}
    zero, off, length = frame_zero(a)
    parts = [(a, zero, 0, total + hold)]
    if got["clips"] == 2:
        o, after = lined_up(b, got["notes"], shots) or (None, 0)
        cut = next((s for _, s in shots if o is not None and s > after + 0.05), None)
        if cut is None or cut > length - zero:
            out["halves"] = f"the second half does not line up {o} {cut} {length} {zero}"
        else:
            near = lambda clip, at: min([c for c in cuts(clip) if abs(c - at) < 0.12], key=lambda c: abs(c - at), default=at)
            ca, cb = near(str(a), zero + cut), near(str(b), o + cut)  # joined on the cut in the pictures: a frame of the next shot before it reads as a blink
            parts = [(a, zero, 0, ca - zero), (b, cb - ca + zero, ca - zero, total + hold)]
    out["sheet"] = f"start {zero:.2f} s (light {off:.0f}), " + sheet(parts, shots, total, OUT / f"{name}.jpg")
    if got.get("counted"):
        out["count"] = count_sheet(parts, shots, got.get("notes", []), OUT / f"{name}_count.jpg")
    join([(c, max(0, z + x), z + y) for c, z, x, y in parts], OUT / f"{name}.mp4")
    return out


def name_of(case):
    return f"{TAG}_{DEV}_{case.replace(':', '-')}"


def sheets():
    """sheets=1: cut_up for the cases named, or for every case of this tag's last run"""
    p = OUT / f"{TAG}_{DEV}.json"
    report = json.loads(p.read_text(encoding="utf-8"))
    for case, got in report["cases"].items():
        if "clips" in got and case in (args[1:] or [case]):
            got.update(cut_up(name_of(case), got))
            print(case, {k: got[k] for k in ("sheet", "halves", "count") if k in got}, flush=True)
    p.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("SHEETS DONE", TAG, flush=True)


def main():
    global opts
    given = opts
    OUT.mkdir(parents=True, exist_ok=True)
    label, dev, w, h = [d for d in ui_sweep.DEVICES if d[0] == DEV][0]
    if FILM:
        studio_win.run("big")
    print("device", ui_sweep.set_device(dev, w, h, "Edit").strip()[-14:])
    seed(json.dumps({"Landings": 5, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6}
                    | ({k: int(opts["wing"]) for k in ("WingTier", "EquippedWingTier")} if "wing" in opts else {})))  # a save past the first flight, or the game's own opening film takes the camera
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
            opts = {**given, **{b.partition("-")[0]: b.partition("-")[2] or "1" for b in case.split(":")[1:] if b.partition("-")[0] in OWN}}
            q = parse(case)
            before, hold = state(), float(opts.get("hold", 1))
            if FILM:
                review_play.front()
                got = film(q, name_of(case), hold)
            else:
                got = play(q, hold)
                got["log"] = log_of(q["Rarity"])
            print(case, {k: v for k, v in got.items() if k not in ("log", "notes" if opts.get("count") else "")}, flush=True)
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
    if FILM:
        subprocess.Popen([sys.executable, __file__, TAG, f"dev={DEV}", f"out={OUT}", "sheets=1"], creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS)


if __name__ == "__main__":
    if opts.get("sheets") and args:
        sheets()
    elif len(args) < 2:
        sys.exit(__doc__)
    else:
        main()
