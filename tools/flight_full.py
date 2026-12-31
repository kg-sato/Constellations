"""Coordinator only (starts and stops Play). One full AutoTest flight with a Studio test wing, then the reveal, the
return to the hub and the console. Day 3: checks the 0-4,050 corridor, the mid-air stall and the rescue cutscene.
    python tools/flight_full.py [tier:wingPower] [autotest] [out-folder] [shots: comma list of seconds after Flying]
    e.g. python tools/flight_full.py 6:200000 1:Perfect qa/flight_full 2,8,14
Optional env TEST_ROLL (Studio seam, FlightServer): "SpeciesId[:SizeTier[:MutMod]],..." replaces the reveal list (display only)."""
import sys, time, os, json, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio

ROOT = pathlib.Path(__file__).resolve().parents[1]
a = sys.argv[1:]
WING = a[0] if len(a) > 0 else "6:200000"
AUTO = a[1] if len(a) > 1 else "1:Perfect"
OUT = ROOT / (a[2] if len(a) > 2 else "qa/flight_full")
SHOTS = [float(x) for x in a[3].split(",")] if len(a) > 3 and a[3] else []
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
M1 = (ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8").replace('local AUTOTEST = "1:Perfect"', f'local AUTOTEST = "{AUTO}"')
SAVE = '{"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": true, "IntroDone": true, "FtueStep": 6}'
SCRUB = lambda s: re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", s)


def seed(value):
    """ProfileManager's Studio seam TestOldSave: a new player's own first flight would start instead of the AutoTest's"""
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(value) if value else 'nil'}) return 1", "Edit")


def client(code):
    return studio.run(LP + code, "Client").strip()


rep = {"wing": WING, "autotest": AUTO}
seed(SAVE)
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if client("return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
            break
        time.sleep(2)
    tier = WING.split(":")[0]
    roll = os.environ.get("TEST_ROLL", "")
    studio.run(f"local ss = game:GetService('ServerStorage') ss:SetAttribute('TestWing', '{WING}') ss:SetAttribute('TestRoll', '{roll}') return 1", "Server")
    for _ in range(20):
        if client("return tostring(p:GetAttribute('WingTier'))").endswith(tier):
            break
        time.sleep(1)
    time.sleep(2)
    client("p:SetAttribute('PerfReset', true) return 1")
    print("start", studio.run(M1, "Server")[-60:])
    t0 = time.time()
    for i, sec in enumerate(SHOTS):
        # the wait runs inside the client so the capture lands close to the asked time (every Studio call costs ~3 s)
        client("local t = os.clock() while p:GetAttribute('ActiveState') ~= 'Flying' and os.clock() - t < 30 do task.wait(0.05) end "
               f"if not p:GetAttribute('QAFlyT0') then p:SetAttribute('QAFlyT0', os.clock()) end "
               f"local w = {sec} - (os.clock() - p:GetAttribute('QAFlyT0')) - 2.6 if w > 0 then task.wait(w) end return 1")
        n = f"t{sec:05.1f}s"
        os.environ["STUDIO_SHOT"] = str(OUT / f"{n}.png")
        studio.call("screen_capture", {"capture_id": n})
        print("shot", n, client("return tostring(p:GetAttribute('ActiveState')) .. ' ' .. tostring(p:GetAttribute('FlightState')) .. "
                                " ' perf avg ' .. tostring(p:GetAttribute('PerfClientAvgMs')) .. ' p95 ' .. tostring(p:GetAttribute('PerfClientP95Ms')) .. "
                                "' max ' .. tostring(p:GetAttribute('PerfClientMaxMs')) .. ' ' .. tostring(p:GetAttribute('PerfClientTop'))"), flush=True)
    st = client("local t = os.clock() while not tostring(p:GetAttribute('AutoTestState')):match('^Done') and "
                "not tostring(p:GetAttribute('AutoTestState')):match('^Failed') and os.clock() - t < 110 do task.wait(0.25) end "
                "return tostring(p:GetAttribute('AutoTestState'))")
    rep["autotest_state"] = st.splitlines()[-1]
    rep["seconds"] = round(time.time() - t0, 1)
    rep["reveal"] = client("return tostring(p:GetAttribute('QARevealMarks')) .. ' film ' .. tostring(p:GetAttribute('QAFilm'))").splitlines()[-1]
    rep["server"] = studio.run("local p = game:GetService('Players'):GetPlayers()[1] local r = {} for _, k in {'ActiveState','RunsCompleted','BestZone','LastRunFinalS','LastRunZone','LastRunPickups','LastRunStardust','LastRunWingPower','LastLaunchReject','LaunchRequests','Stardust','WingPower'} do r[k] = p:GetAttribute(k) end return game:GetService('HttpService'):JSONEncode(r)", "Server").splitlines()[-1]
    perf = "local r = {} for _, k in {'AvgMs','P95Ms','MaxMs','Top'} do r[k] = __T:GetAttribute('__P' .. k) end return game:GetService('HttpService'):JSONEncode(r)"
    rep["perf"] = {"client": client(perf.replace("__T", "p").replace("__P", "PerfClient")).splitlines()[-1],  # shared/PerfStats publishes 1 Hz
                   "server": studio.run(perf.replace("__T", "workspace").replace("__P", "PerfServer"), "Server").splitlines()[-1]}
    con = studio.call("get_console_output", {})
    lines = [SCRUB(x) for x in con.splitlines()]
    rep["errors"] = [x for x in lines if re.search(r"error|Error|stack|Stack Begin|attempt to", x) and "TeamCreate" not in x][-30:]
    rep["warnings"] = [x for x in lines if "warn" in x.lower() or "[W]" in x][-20:]
    print(json.dumps({k: rep[k] for k in ("autotest_state", "seconds", "reveal", "server", "perf")}, indent=1))
    print("errors", len(rep["errors"]), rep["errors"][:8])
finally:
    try:
        studio.run("local ss = game:GetService('ServerStorage') ss:SetAttribute('TestRoll', '') return 1", "Server")
    except Exception:
        pass
    (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
    seed(None)
