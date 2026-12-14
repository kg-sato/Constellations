"""Coordinator only (starts and stops Play). Script cost while standing in the hub: PerfStats publishes the client's
and the server's per-frame script time once a second (shared/PerfStats); this samples it for N seconds.
    python tools/hub_cost.py [seconds=20]
Prints the mean of the one-second averages, the highest p95 and the highest max, in ms a frame."""
import pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

LP = "local p = game:GetService('Players').LocalPlayer "
N = int(sys.argv[1]) if len(sys.argv) > 1 else 20
READ = ("local r = {} for _, k in {'AvgMs', 'P95Ms', 'MaxMs'} do r[#r + 1] = tostring(__T:GetAttribute('__P' .. k)) end "
        "return table.concat(r, ' ') .. ' | ' .. tostring(__T:GetAttribute('__PTop'))")


def nums(line):
    try:
        return [float(x) for x in line.split("|")[0].split()]
    except ValueError:
        return None


print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    # a fresh profile spawns in the Launchpad scene: step off to the plaza, then let loading work settle
    print(studio.run(LP + "if p.Character then p.Character:PivotTo(CFrame.new(0, 7, -26)) end return 'plaza'", "Client").strip().splitlines()[-1])
    time.sleep(8)
    rows = {"client": [], "server": []}
    top = ""
    for _ in range(N):
        time.sleep(1)
        c = studio.run(LP + READ.replace("__T", "p").replace("__P", "PerfClient"), "Client").strip().splitlines()[-1]
        s = studio.run(READ.replace("__T", "workspace").replace("__P", "PerfServer"), "Server").strip().splitlines()[-1]
        top = c.split("|")[-1].strip()
        for k, line in (("client", c), ("server", s)):
            v = nums(line)
            if v and len(v) == 3:
                rows[k].append(v)
    for k, r in rows.items():
        if r:
            print(f"{k}: samples {len(r)} avg {sum(x[0] for x in r) / len(r):.3f} p95 {max(x[1] for x in r):.3f} max {max(x[2] for x in r):.3f} ms a frame")
        else:
            print(k, "no samples")
    print("client top:", top)
finally:
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
