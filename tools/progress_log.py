"""Records every step of a player's way through the game with its time, and shows it on one page (owner, 2026-12-25: "record every single
piece of progression and a timestamp ... so that we can see all parts of progression and walls players might hit").
Coordinator only.
    python tools/progress_log.py sim [minutes=180] [players=12] [--visit 40]   Edit, about a minute: many players through the game's own
        config and rules (tools/gates/econ_sim.luau), three kinds of them; --visit = minutes a day, so the days after the first count too
    python tools/progress_log.py live <minutes> [name]    during Play: writes down what the player of this Studio session does, whoever
        plays (the owner's own test too), and stops when Play stops
    python tools/progress_log.py bot <minutes> [name]     starts Play with a new save and lets the bot play (tools/playtest_bot.py) while live records
    python tools/progress_log.py full [most minutes=240] [name=full]     the bot plays the whole game, from a new save to the last section and
        the last wings, on film: 60 frames a second, a clip of every important moment in qa/progress/<name>/ (tools/clip_recorder.py)
    bot and full with dev=phone_20x9 (or any shape of tools/ui_sweep.py): he plays on that screen; with calm: Reduced Motion is on
    python tools/progress_log.py page                     builds the page again from the saved recordings
Writes qa/progress/<name>.json and qa/progress/progress.html (one page with every recording; open it in the browser)."""
import html, json, pathlib, re, statistics as st, sys, time  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
import playtest_sim as P  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "progress"
WALL = 240  # seconds without a new section, wings, upgrade or finished index
STEP = {"section", "wings", "tree", "training", "goal"}
KINDS = {"casual": "Casual child", "average": "Average player", "trainer": "Trains a lot"}


def sim(minutes, players, visit):
    src = (ROOT / "tools" / "gates" / "econ_sim.luau").read_text(encoding="utf-8")
    data = {}
    for skill, name in KINDS.items():
        runs = []
        for k in range(players):  # one a call: a diary is long, and the MCP cuts its reply at about 100,000 characters
            opt = dict(P.TIMES, minutes=minutes, players=1, freebies=True, seed=1000 + k, curveStep=5, diary=True, skills={skill: P.SKILLS[skill]})
            if visit:
                opt["sessions"] = visit
            out = studio.run(src.replace("= OPTIONS --", "= " + P.lua(opt) + " --", 1).replace("\tOVERRIDE\n", "\n", 1).replace("\tLATE\n", "\n", 1))
            m = re.search(r"SIM (\{.*\})", out, re.S)
            if not m:
                sys.exit("no result: " + out[-900:])
            runs += json.loads(m.group(1))[skill]
        print(name, len(runs), "players", flush=True)
        data[skill] = runs
    return data


def pull(n):
    code = ("local b = game:GetService('ReplicatedStorage'):FindFirstChild('ProgressBook') if not b then return 'NONE' end local o, i = {}, %d "
            "while #o < 300 do i += 1 local v = b:FindFirstChild(tostring(i)) if not v then break end table.insert(o, v.Value) end "
            "return 'BOOK [' .. table.concat(o, ',') .. '] SPENT ' .. b.Spent.Value") % n
    m = re.search(r"BOOK (\[.*\]) SPENT (\{.*\})?", studio.run(code, "Client"), re.S)
    return (json.loads(m.group(1)), json.loads(m.group(2) or "{}")) if m else ([], None)


def live(minutes, stop=lambda diary: False, keep=None):
    print(studio.run((ROOT / "tools" / "gates" / "progress_watch.luau").read_text(encoding="utf-8"), "Client").strip()[-20:], flush=True)
    diary, spent, t0 = [], {}, time.time()
    while time.time() - t0 < minutes * 60 + 5:
        time.sleep(10)
        try:
            new, by = pull(len(diary))
        except Exception:  # Play has been stopped
            break
        if by is None:
            break
        diary, spent = diary + new, by or spent
        if keep:  # Studio can go away in the middle: a film of 2 h 14 min lost its diary that way (2026-12-25)
            keep.write_text(json.dumps({"diary": diary, "spent": spent}), encoding="utf-8")
        if stop(diary):
            break
    return [{"diary": diary, "spent": spent, "minutes": (diary[-1]["t"] if diary else 0) / 60}]


def rare():
    """the names of the pets whose first time is worth a clip: the two rarest rungs of each section (PetsConfig.RareTier)"""
    import econ_local
    out = econ_local.run("""
local P, HS, o = require(game:GetService("ReplicatedStorage").Config.PetsConfig), game:GetService("HttpService"), {}
for _, d in P.List do if P.Rarities[d.Rarity].Tier >= P.RareTier(d.Section) then table.insert(o, d.Name) end end
return "SIM" .. HS:JSONEncode(o)""")
    return set(json.loads(out.split("SIM", 1)[1]))


def bot(minutes, seed=1, film=None, dev=None, calm=False):
    """film = a folder: he plays the whole game and is filmed into it; dev = a screen shape of tools/ui_sweep.py"""
    import playtest_bot as B
    import studio_win
    if studio.playing():
        sys.exit("someone is playing")
    rec = None
    if film:
        import clip_recorder as C
        rec = C.Recorder(film.with_suffix(".mkv"))
        print("view", studio.run(C.DEVICE, "Edit").strip()[-12:], flush=True)
    if dev:
        import ui_sweep
        d = next(x for x in ui_sweep.DEVICES if x[0] == dev)
        print("device", dev, ui_sweep.set_device(d[1], d[2], d[3], "Edit"), flush=True)
    print("play", studio.call("start_stop_play", {"is_start": True})[-20:], flush=True)
    try:
        for _ in range(40):
            if studio.run("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(1)
        if calm:
            studio.run("game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('SetSettings', { ReducedMotion = true }) return 1", "Client")
        sk = P.SKILLS["average"]
        if film:
            began = rec.start()
        # a child's hands steer, filmed or not: the rings are his luck, and the test's own pilot would have them all
        hand = re.search(r'CHILD = """(.*?)"""', (ROOT / "tools" / "flight_wind.py").read_text(encoding="utf-8"), re.S).group(1).replace("FORGE", "false").replace("HALF", "false")
        studio.run(f"local s = Instance.new('LocalScript') s.Name = 'WatchChild' s.Source = {studio.lstr(hand)} s.Parent = game:GetService('Players').LocalPlayer.PlayerScripts return 1", "Client")
        code = (B.ROOT / "tools" / "gates" / "playtest_bot.luau").read_text(encoding="utf-8")
        print(studio.run(code.replace("= OPTIONS --", "= " + P.lua(dict(minutes=minutes, seed=seed, perfect=sk["perfect"], miss=sk["miss"], train=60, full=bool(film))) + " --", 1), "Client").strip()[-20:], flush=True)
        shown = [0]

        def done(diary):
            studio_win.run("wake")  # Studio draws 15 frames a second when another window has been used
            for e in diary[shown[0]:]:
                if e["k"] in ("section", "wings"):
                    print(P.mmss(e["t"]), e["k"], e["x"], "flights", e["f"], flush=True)
            shown[0] = len(diary)
            return "end" in studio.run("local b = game:GetService('ReplicatedStorage').BotLog return tostring(b:FindFirstChild('Done') and 'end')", "Client")
        late = time.time() - began if film else 0
        runs = live(minutes, done, OUT / "running.json")
        faults = studio.run("local o = {} for _, v in game:GetService('ReplicatedStorage').BotLog:GetChildren() do if v:IsA('StringValue') and v.Value:find('\"k\":\"fault\"') then table.insert(o, v.Value) end end return table.concat(o, '\\n')", "Client")
        runs[0]["console"] = [B.SCRUB(x)[:240] for x in studio.call("get_console_output", {}).splitlines() if re.search(r"error|Stack Begin|attempt to|infinite yield", x, re.I) and "TeamCreate" not in x][-20:]
        runs[0]["faults"] = [json.loads(x) for x in re.findall(r"\{.*\}", faults)]
    finally:
        print("stop", studio.call("start_stop_play", {"is_start": False})[-20:], flush=True)
        if rec:
            rec.stop()
        if film or dev:
            studio.run('game:GetService("StudioDeviceSimulatorService"):SetDeviceAsync("hd_1080") return 1', "Edit")
    if film:
        runs[0]["clips"] = C.cut(rec.raw, late, C.moments(runs[0]["diary"], rare()), film)
        print(len(runs[0]["clips"]), "clips,", round(sum(f.stat().st_size for f in film.glob("*.mp4")) / 1e6), "MB; the whole film stays in", rec.raw, flush=True)
    return runs


# what the page shows ----------------------------------------------------------------------------------------------------------------
def gaps(diary, end):
    ev = [(0, "the start", 1)] + [(e["t"], f"{e['x']} {e['d'].get('n', '')}".strip() if e.get("d") else e["x"], e["z"]) for e in diary if e["k"] in STEP] + [(end, "the end of the recording", 0)]
    return [dict(t=a[0], len=b[0] - a[0], a=a[1], b=b[1], z=a[2]) for a, b in zip(ev, ev[1:]) if b[0] - a[0] >= WALL]


def compact(run, minutes):
    end = run.get("minutes", minutes) * 60
    return dict(end=end, spent=run["spent"], walls=gaps(run["diary"], end), clips=run.get("clips", []),
                log=[[e["t"], e["k"], e["x"], e.get("d") or {}, e["z"], e["f"], e.get("day", 1)] for e in run["diary"] if e["k"] != "do"])


def summary(runs):
    """over all players of a kind: when each section and each pair of wings came, flights and time in each section, the walls most of them met"""
    first = {}
    for r in runs:
        for t, k, x, d, z, f, day in r["log"]:
            if k in ("section", "wings"):
                first.setdefault((k, d["n"], x), []).append((t, f, day))
    rows = [dict(k=k, n=n, x=x, t=st.median(a[0] for a in v), lo=min(a[0] for a in v), hi=max(a[0] for a in v), f=st.median(a[1] for a in v), day=st.median(a[2] for a in v), share=len(v) / len(runs))
            for (k, n, x), v in first.items()]
    zones = {}
    for r in runs:
        at = {d["n"]: (t, f) for t, k, x, d, z, f, day in r["log"] if k == "section"}
        at[1] = (0, 0)
        last = max(at)
        for n in at:
            if n + 1 in at:
                zones.setdefault(n, []).append((at[n + 1][0] - at[n][0], at[n + 1][1] - at[n][1]))
        r["last"] = last
    parts = {}
    for r in runs:
        for z, by in r["spent"].items():
            for what, s in by.items():
                parts.setdefault(z, {}).setdefault(what, []).append(s)
    met = {}
    for r in runs:
        for z in {w["z"] for w in r["walls"]}:
            big = max((w for w in r["walls"] if w["z"] == z), key=lambda w: w["len"])
            met.setdefault(z, []).append(big)
    return dict(first=sorted(rows, key=lambda r: r["t"]), players=len(runs),
                zones={z: dict(t=st.median(a for a, _ in v), f=st.median(b for _, b in v), n=len(v)) for z, v in zones.items()},
                parts={z: {w: sum(s) / len(runs) for w, s in by.items()} for z, by in parts.items()},
                walls=[dict(z=z, share=len(v) / len(runs), len=st.median(w["len"] for w in v), t=st.median(w["t"] for w in v), a=v[0]["a"], b=v[0]["b"]) for z, v in sorted(met.items()) if z])


def page():
    sets = []
    for f in sorted(OUT.glob("*.json"), key=lambda f: ("bot" in f.stem or "live" in f.stem, f.stem)):
        rec = json.loads(f.read_text(encoding="utf-8"))
        for kind, runs in rec.get("runs", {}).items():  # running.json, the recording under way, has none
            runs = [compact(r, rec["minutes"]) for r in runs]
            s = summary(runs)
            # the one shown step by step: the player in the middle, by how far he came and when
            mid = sorted(runs, key=lambda r: (-r["last"], max([e[0] for e in r["log"] if e[1] == "section"] or [0])))[len(runs) // 2]
            sets.append(dict(name=KINDS.get(kind, kind), of=rec["title"], sum=s, run=mid))
    zones = re.findall(r'Id = \d+, Name = "([^"]+)"', (ROOT / "src" / "shared" / "Config" / "ZonesConfig.luau").read_text(encoding="utf-8"))
    src = (ROOT / "tools" / "progress_page.html").read_text(encoding="utf-8")
    (OUT / "progress.html").write_text(src.replace("/*DATA*/null", json.dumps(dict(sets=sets, wall=WALL, zones=zones), separators=(",", ":")).replace("</", "<\\/")), encoding="utf-8")
    print("qa/progress/progress.html", len(sets), "recordings")
    return sets


def save(name, title, minutes, runs):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(dict(title=title, minutes=minutes, runs=runs)), encoding="utf-8")


if __name__ == "__main__":
    dev = next((x[4:] for x in sys.argv if x.startswith("dev=")), None)
    calm = "calm" in sys.argv
    a = [x for x in sys.argv[1:] if not x.startswith("dev=") and x != "calm"]
    visit = float(a[a.index("--visit") + 1]) if "--visit" in a else None
    if visit:
        del a[a.index("--visit"):a.index("--visit") + 2]
    if a[:1] == ["sim"]:
        minutes, players = float(a[1]) if len(a) > 1 else 180, int(a[2]) if len(a) > 2 else 12
        save("sim_days" if visit else "sim", f"{visit:g} minutes a day" if visit else "one long sitting", minutes, sim(minutes, players, visit))
    elif a[:1] in (["live"], ["bot"]):
        minutes, name = float(a[1]), a[2] if len(a) > 2 else a[0]
        save(name, "played live in Studio", minutes, {("The bot" if a[0] == "bot" else name): bot(minutes, dev=dev, calm=calm) if a[0] == "bot" else live(minutes)})
    elif a[:1] == ["full"]:
        minutes, name = float(a[1]) if len(a) > 1 else 240, a[2] if len(a) > 2 else "full"
        save(name, "the whole game on film", minutes, {"The bot, start to end": bot(minutes, film=OUT / name, dev=dev, calm=calm)})
    elif a[:1] != ["page"]:
        sys.exit(__doc__)
    page()
