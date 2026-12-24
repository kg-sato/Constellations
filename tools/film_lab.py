"""film_lab (2026-12-23): test films of the wings' cutscenes without starting Play for each one. A Play session stays open from job to
job; the film module on disk and its newest models go into the running game, the film plays, a clip and contact sheets come out.
    python tools/film_lab.py <worker> <case ...> [dev=pc_16x9|phone_20x9|ipad_4x3|...] [mod=SetsX[,SetsY]] [pack=X[,Y]] [fresh]
    python tools/film_lab.py rainbow 2 2_s                    the whole film of tier 2's wings, then its short cut
case: a wing tier (2 .. 12); _s = the short cut, _r = Reduced Motion, _k = a click 3 s in skips it; or any case of tools/cine_clip.py.
A tier brings its own module and models along (FILMS below); mod= and pack= add others. fresh = start Play anew first.
It waits for its turn at Studio by itself: put no studio_lock.py in front. The worker's name has letters and digits only.
Out, in qa/lab/: <worker>_<dev>_<case>.mp4 and its sheets _1.jpg, _2.jpg (three pictures a shot: at 10, 50 and 90 % of it). In the text:
the film's length, every shot's seconds, frame times, triangles and draw calls (PERF: second, mean/worst ms, render CPU, render GPU,
physics, heartbeat, triangles, draw calls, queue), and what the game printed as an error or a warning since the job began.
    python tools/film_lab.py --still <clip> <second ...>      pictures of a clip at those real seconds of its film, full size (no Studio)
    python tools/film_lab.py --stop                           ends the session; studio_lock.py does it before any other job"""
import hashlib, json, pathlib, random, re, shutil, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
ARGS = sys.argv[1:]
if not ARGS or ARGS[0] in ("-h", "--help"):
    raise SystemExit(__doc__)
INSIDE = ARGS[0] == "--in"
if INSIDE:
    ARGS = ARGS[1:]
OPTS = dict(a.split("=", 1) for a in ARGS if "=" in a)
DEV = OPTS.get("dev", "pc_16x9")
sys.argv = ["cine_clip.py", ARGS[0].lstrip("-") or "lab", f"dev={DEV}"]
import cine_clip as C  # noqa: E402  its cases, save, sheets
import film_sets_swap as swap  # noqa: E402
import review_play, studio, studio_win, ui_sweep  # noqa: E402

OUT = ROOT / "qa" / "lab"
SESSION = ROOT / "qa" / ".lab.json"
QUEUE = ROOT / "qa" / ".studio_queue"
PACKS = OUT / "packs.json"  # pack -> [md5 of the uploaded file, its asset id]
CINE = ROOT / "src" / "client" / "Cine"
LP = C.LP
FILMS = {2: "Rainbow", 3: "Thunder", 4: "Jets", 5: "Moon", 6: "Stars", 7: "Forge", 8: "Phoenix", 9: "Arcade", 10: "Ravens", 11: "Olympus", 12: "Glass"}
HOT = LP + """local cine = p.PlayerScripts:WaitForChild('Cine')
local old = cine:FindFirstChild('__NAME__')
if old and old:GetAttribute('Md5') == '__MD5__' then return 'same' end
if old then old.Parent = nil end
local m = Instance.new('ModuleScript')
m.Name, m.Source = '__NAME__', __SRC__
m:SetAttribute('Md5', '__MD5__')
m.Parent = cine
return 'new version in'"""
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


def case_of(name):
    m = re.fullmatch(r"(\d+)(_[srk])?", name)
    if m:
        return {"Kind": "Wings", "Data": {"Tier": int(m[1]), "Short": m[2] == "_s"}}
    return C.CASES.get(name)


def session():
    return json.loads(SESSION.read_text()) if SESSION.exists() else None


def ours(st):
    return bool(st) and C.last(LP + "return tostring(p:GetAttribute('QALab'))") == str(st["id"])


def stop():
    st = session()
    if st and studio.playing() and ours(st):
        print("[lab] session ends", studio.call("start_stop_play", {"is_start": False})[-20:], flush=True)
        time.sleep(2)
        C.seed(False)
        studio.run('game:GetService("StudioDeviceSimulatorService"):SetDeviceAsync("hd_1080") return 1', "Edit")
    SESSION.unlink(missing_ok=True)


def begin():
    st = session()
    if studio.playing():
        if not ours(st):
            raise SystemExit("Studio is in Play and it is not the lab's: someone is playtesting. Try again later.")
        if "fresh" in ARGS or st["films"] >= 24:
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
        print("[lab] play", studio.call("start_stop_play", {"is_start": True})[-20:], flush=True)
        for _ in range(40):
            if "|true|Hub|" in studio.run(LP + "return '|' .. tostring(p:GetAttribute('DataLoaded')) .. '|' .. tostring(p:GetAttribute('ActiveState')) .. '|' .. tostring(p:GetAttribute('CineState'))", "Client"):
                break
            time.sleep(1.5)
        studio.run(LP + f"p:SetAttribute('QALab', {st['id']}) return 1", "Client")
        time.sleep(3)
        studio.run("local p = game:GetService('Players'):GetPlayers()[1] p.Character:PivotTo(CFrame.new(60, 6, -60)) return 1", "Server")
        time.sleep(1.5)
    SESSION.write_text(json.dumps(st))
    return st


def play(name, st):
    q = json.dumps(case_of(name))
    studio.run(LP + "p:SetAttribute('QACineFresh', true) return 1", "Client")
    if name.endswith("_r"):
        studio.run(LP + "p:SetAttribute('QAReduced', true) return 1", "Client")
    review_play.front()
    studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
    t0 = time.time()
    studio.run(C.PERF, "Client")
    studio.run(LP + f"p:SetAttribute('QACineMarks', '') p:SetAttribute('QAFilm', '') p:SetAttribute('QACine', '') task.wait(0.1) p:SetAttribute('QACine', {q!r}) return 1", "Client")
    began, t1 = False, t0
    while time.time() - t0 < 75:
        s = studio.run(LP + "return '<' .. tostring(p:GetAttribute('CineState')) .. '>'", "Client")
        on = "<>" not in s and "<nil>" not in s
        if on and not began:
            began, t1 = True, time.time()
        elif began and not on or not began and time.time() - t0 > 12:
            break
        if began and name.endswith("_k") and time.time() - t1 > 3:
            name_, name = name, name[:-2]
            x, y = studio.run(LP + "local v = workspace.CurrentCamera.ViewportSize return string.format('%d %d', v.X / 2, v.Y * 0.4)", "Client").split()[-2:]
            studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": int(x), "y": int(y)}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
            print("  clicked to skip", name_, flush=True)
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
            src = (CINE / f"{mod}.luau").read_text(encoding="utf-8")
            print("[lab]", mod, C.last(HOT.replace("__NAME__", mod).replace("__MD5__", hashlib.md5(src.encode()).hexdigest()).replace("__SRC__", studio.lstr(src))), flush=True)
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
        for name in want:
            made.append(play(name, st))
        rows = [x for x in studio.call("get_console_output", {}).splitlines() if x.strip()]
        rows = rows[max((i for i, x in enumerate(rows) if "[LAB] job" in x), default=0) + 1:]
        bad = [x[:300] for x in rows if re.search(r"error|Stack Begin|attempt to|unknown sound|\[Cinematics\]|\[Sets\]|\[Cine\]|warn", x, re.I) and not re.search(r"TeamCreate|QACine|asset content representation|vfx_\w+ failed", x)]
        print("errors and warnings", len(bad), *bad[-14:], sep="\n  ", flush=True)
        SESSION.write_text(json.dumps(st))
        waiting = [f.name for f in sorted(QUEUE.glob("*")) if time.time() - f.stat().st_mtime < 30] if QUEUE.exists() else []
        go_on = bool(waiting) and waiting[0].split("_")[1].startswith("lab-")
    finally:
        if not go_on:
            stop()
        (OUT / f"{ARGS[0]}_todo.json").write_text(json.dumps([m for m in made if m]))


def tiers():
    return sorted({int(m[1]) for a in ARGS[1:] if (m := re.fullmatch(r"(\d+)(_[srk])?", a))})


def mods():
    own = [f"Sets{FILMS[t]}" for t in tiers() if t != 7] + [m for m in OPTS.get("mod", "").split(",") if m]
    return [m for m in dict.fromkeys(own) if (CINE / f"{m}.luau").exists()]


def packs():
    own = [FILMS[t] for t in tiers() if t != 7] + [m for m in OPTS.get("pack", "").split(",") if m]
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
        out = subprocess.run([sys.executable, "tools/luau_blocks.py", f"src/client/Cine/{mod}.luau"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if "0 problems" not in out:
            raise SystemExit(out)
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
            C.shot_sheet(pathlib.Path(clip), line, pathlib.Path(sheet))
        else:
            print("the film printed no line of its own: look at", clip)
    raise SystemExit(code)


def still(clip, seconds):
    clip = pathlib.Path(clip)
    t0 = C.film_start(clip) or 0
    for s in seconds:
        out = clip.with_name(f"{clip.stem}_at{s}.jpg")
        subprocess.run([C.FFMPEG, "-y", "-loglevel", "error", "-ss", f"{t0 + float(s):.3f}", "-i", str(clip), "-frames:v", "1", "-q:v", "3", str(out)], check=False)
        print(out)


if ARGS[0] == "--stop":
    stop()
elif ARGS[0] == "--still":
    still(ARGS[1], ARGS[2:])
elif INSIDE:
    inside()
else:
    outside()
