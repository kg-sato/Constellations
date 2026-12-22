"""Coordinator only (starts and stops Play): open and close every menu many times through the Studio-only QAOpenScreen
seam and compare client instance counts and Luau heap before and after. A screen that leaves parts, viewport models,
blur effects or GUI behind grows its count each cycle.
    python tools/leak_probe.py [cycles]   (default 8 per screen, after one warm-up open of each)
    python tools/leak_probe.py flights [n]   (n AutoTest flights instead, default 6, counts after each return to the hub;
    some growth is expected there: each landing adds a pet and an Index entry)"""
import sys, time, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio
FLIGHTS = len(sys.argv) > 1 and sys.argv[1] == "flights"
CYCLES = int(sys.argv[-1]) if len(sys.argv) > 1 and sys.argv[-1].isdigit() else (6 if FLIGHTS else 8)
M1 = (pathlib.Path(__file__).resolve().parent / "gates" / "m1_start.luau").read_text(encoding="utf-8")
SCOUNT = """local p = game:GetService('Players'):GetPlayers()[1]
return 'LEAK ' .. game:GetService('HttpService'):JSONEncode({ sws = #workspace:GetDescendants(),
  runs = p:GetAttribute('RunsCompleted') or 0, state = tostring(p:GetAttribute('ActiveState')), pets = p:GetAttribute('PetCount') or 0 })"""
SCREENS = ["Shop", "Wings", "Index", "Pets", "Daily", "Settings", "Gifts", "SkyTree", "Workshop"]
LP = "local p = game:GetService('Players').LocalPlayer "
COUNT = LP + """
local S = game:GetService('Stats')
local r = { gui = #p.PlayerGui:GetDescendants(), cam = #workspace.CurrentCamera:GetDescendants(),
  ws = #workspace:GetDescendants(), light = #game:GetService('Lighting'):GetChildren(), heapKB = math.floor(gcinfo()),
  instMB = math.floor(S:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.Instances) * 10) / 10,
  modal = tostring(p:GetAttribute('UIModalOpen')) }
return 'LEAK ' .. game:GetService('HttpService'):JSONEncode(r)"""


def count(dm="Client"):
    out = studio.run(COUNT if dm == "Client" else SCOUNT, dm)
    return json.loads(out.split("LEAK ", 1)[1].strip().splitlines()[0])


def flight():
    runs = count("Server")["runs"]
    print(" start", studio.run(M1, "Server").strip().splitlines()[-1][:40], flush=True)
    t0 = time.time()
    while time.time() - t0 < 90:
        s = count("Server")
        if s["runs"] > runs and s["state"] == "Hub":
            return round(time.time() - t0)
        time.sleep(1)
    return None


def cycle(name, n):
    return studio.run(LP + f"""
local opened = 0
for i = 1, {n} do
  p:SetAttribute('QAOpenScreen', '{name}') task.wait(0.7)
  if p:GetAttribute('UIModalOpen') == true then opened += 1 end
  p:SetAttribute('QAOpenScreen', '') task.wait(0.4)
end
return 'opened ' .. opened .. '/' .. {n}""", "Client").strip().splitlines()[-1]


print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
rep = {}
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(3)
    if FLIGHTS:
        flight()  # warm-up: first flight loads the corridor, reveal stage and sounds
        time.sleep(4)
        rep["base"] = {**count(), **count("Server")}
        print("base", rep["base"], flush=True)
        for i in range(CYCLES):
            secs = flight()
            time.sleep(4)
            rep[f"flight{i + 1}"] = {"secs": secs, **count(), **count("Server")}
            print(f"flight{i + 1}", rep[f"flight{i + 1}"], flush=True)
        raise SystemExit
    for s in SCREENS:  # warm-up: first opens build caches (pet pictures, fonts)
        cycle(s, 1)
    time.sleep(2)
    base = count()
    print("base", base, flush=True)
    rep["base"] = base
    for s in SCREENS:
        a = count()
        o = cycle(s, CYCLES)
        time.sleep(1.5)
        b = count()
        d = {k: b[k] - a[k] for k in a if isinstance(a[k], (int, float))}
        rep[s] = {"opened": o, "before": a, "after": b, "delta": d}
        print(s, o, "delta", d, "modal", b["modal"], flush=True)
    time.sleep(2)
    end = count()
    rep["end"] = end
    print("end", end, "total", {k: end[k] - base[k] for k in base if isinstance(base[k], (int, float))}, flush=True)
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
    out = pathlib.Path(__file__).resolve().parents[1] / "qa" / "state_probes" / ("leak_flights.json" if FLIGHTS else "leak.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, indent=1), encoding="utf-8")
