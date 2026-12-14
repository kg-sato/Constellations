"""Coordinator only (starts and stops Play): what the corridor meshes' RenderFidelity costs in flight.
  python tools/lod_probe.py Performance|Automatic|Precise|keep [out-folder] [shots: seconds after the launch]
Sets it on every MeshPart of SkyCorridor and HubIsland in Edit (keep = as built), flies one AutoTest run and samples the
client's scene triangles, draw calls and frame rate twice a second. The setting stays in the place afterwards."""
import json, os, pathlib, re, statistics, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODE = sys.argv[1] if len(sys.argv) > 1 else "keep"
OUT = ROOT / (sys.argv[2] if len(sys.argv) > 2 else "qa/d9_lod")
SHOTS = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else []
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
if MODE != "keep":
    print(studio.run(f"local n = 0 for _, r in {{'SkyCorridor', 'HubIsland'}} do local f = workspace:FindFirstChild(r) for _, d in (if f then f:GetDescendants() else {{}}) do "
                     f"if d:IsA('MeshPart') then d.RenderFidelity = Enum.RenderFidelity.{MODE} n += 1 end end end return 'set ' .. n"))
M1 = (ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8")
client = lambda c: studio.run(LP + c, "Client").strip()
SAMPLE = """local S, R = game:GetService('Stats'), game:GetService('RunService')
task.spawn(function()
  local out, t0 = {}, os.clock()
  while os.clock() - t0 < 22 do
    local n, t = 0, os.clock()
    while os.clock() - t < 0.5 do R.RenderStepped:Wait() n += 1 end
    table.insert(out, string.format('%.1f:%d:%d:%d:%s', os.clock() - t0, S.SceneTriangleCount, S.SceneDrawcallCount, n * 2, tostring(p:GetAttribute('AutoTestState'))))
    p:SetAttribute('QALod', table.concat(out, ' '))
  end
end) return 1"""
print("play", studio.call("start_stop_play", {"is_start": True})[-20:])
try:
    for _ in range(30):
        if client("return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
            break
        time.sleep(2)
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestWing', '6:200000') return 1", "Server")
    time.sleep(4)
    print(studio.run(M1, "Server").strip()[-60:])
    client(SAMPLE)
    t0 = time.time()
    for s in SHOTS:
        time.sleep(max(0, t0 + s - time.time()))
        os.environ["STUDIO_SHOT"] = str(OUT / f"{MODE}_{s:04.1f}.png")
        studio.call("screen_capture", {"capture_id": f"{MODE}_{s}"})
    time.sleep(max(0, 24 - (time.time() - t0)))
    rows = [x.split(":") for x in client("return p:GetAttribute('QALod')").split() if x.count(":") == 4]
    fly = [r for r in rows if r[4] in ("Flying", "nil", "Launched", "Launching")] or rows
    tri = [int(r[1]) for r in fly]
    rep = {"mode": MODE, "tris_mean": round(statistics.mean(tri)), "tris_max": max(tri), "draws_max": max(int(r[2]) for r in fly),
           "fps_min": min(int(r[3]) for r in fly), "fps_mean": round(statistics.mean(int(r[3]) for r in fly), 1), "rows": rows}
    (OUT / f"{MODE}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print({k: v for k, v in rep.items() if k != "rows"}, set(r[4] for r in rows))
    con = studio.call("get_console_output", {}).splitlines()
    for i, x in enumerate(con):
        if "Stack Begin" in x:
            print("\n".join(con[max(0, i - 2):i + 4])[:700])
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-20:])
