"""Coordinator only (starts and stops Play): open and close every menu many times through the Studio-only QAOpenScreen
seam and compare client instance counts and Luau heap before and after. A screen that leaves parts, viewport models,
blur effects or GUI behind grows its count each cycle.
    python tools/leak_probe.py [cycles]   (default 8 per screen, after one warm-up open of each)"""
import sys, time, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio
CYCLES = int(sys.argv[1]) if len(sys.argv) > 1 else 8
SCREENS = ["Shop", "Wings", "Index", "Pets", "Daily", "Settings", "Odds"]
LP = "local p = game:GetService('Players').LocalPlayer "
COUNT = LP + """
local S = game:GetService('Stats')
local r = { gui = #p.PlayerGui:GetDescendants(), cam = #workspace.CurrentCamera:GetDescendants(),
  ws = #workspace:GetDescendants(), light = #game:GetService('Lighting'):GetChildren(), heapKB = math.floor(gcinfo()),
  instMB = math.floor(S:GetMemoryUsageMbForTag(Enum.DeveloperMemoryTag.Instances) * 10) / 10,
  modal = tostring(p:GetAttribute('UIModalOpen')) }
return 'LEAK ' .. game:GetService('HttpService'):JSONEncode(r)"""


def count():
    out = studio.run(COUNT, "Client")
    return json.loads(out.split("LEAK ", 1)[1].strip().splitlines()[0])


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
    out = pathlib.Path(__file__).resolve().parents[1] / "qa" / "state_probes" / "leak.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, indent=1), encoding="utf-8")
