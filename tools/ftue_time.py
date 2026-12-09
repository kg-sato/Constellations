"""Coordinator only (starts and stops Play; a Studio Play session starts from a new save). Time a fresh profile from
spawn to the first launch and the first pet. The Studio-only QAFtueAuto seam (TutorialClient) walks the avatar straight
to the Launch Pad at walk speed and launches 1.2 s after the scene is up, so the numbers are a best case for a player who
knows where to go. Prints the QATimeline marks (seconds after the character spawned) and writes qa/ftue_time/<tag>.json.
    python tools/ftue_time.py [tag=run] [runs=3]"""
import json, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
TAG = sys.argv[1] if len(sys.argv) > 1 else "run"
RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 3
OUT = ROOT / "qa" / "ftue_time"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "


def marks(raw):
    return {k: float(v) for k, v in re.findall(r"(\w+)=(-?[\d.]+)", raw)}


rows = []
studio.run("workspace:SetAttribute('QAFtueAuto', true) return 1", "Edit")
try:
    for i in range(RUNS):
        print("play", studio.call("start_stop_play", {"is_start": True})[-40:], flush=True)
        try:
            # one client call waits for the whole first run (every Studio call costs 3-5 s)
            raw = studio.run(LP + "local t = os.clock() while os.clock() - t < 75 do local m = p:GetAttribute('QATimeline') "
                             "if type(m) == 'string' and string.find(m, 'hub=', 1, true) then break end task.wait(0.25) end "
                             "return tostring(p:GetAttribute('QATimeline')) .. ' | step=' .. tostring(p:GetAttribute('FtueStep')) .. "
                             "' pets=' .. tostring(p:GetAttribute('PetCount')) .. ' auto=' .. tostring(p:GetAttribute('AutoTestState')) .. "
                             "' reveal=[' .. tostring(p:GetAttribute('QARevealMarks')) .. ']'", "Client").strip().splitlines()[-1]
            con = studio.call("get_console_output", {})
            errs = [x for x in con.splitlines() if re.search(r"error|Stack Begin|attempt to", x, re.I) and "TeamCreate" not in x]
            row = marks(raw.split("|")[0])
            row["_raw"] = re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", raw)
            row["_errors"] = len(errs)
            rows.append(row)
            print(f"run {i + 1}: {raw}  errors {len(errs)} {errs[:3]}", flush=True)
        finally:
            print("stop", studio.call("start_stop_play", {"is_start": False})[-40:], flush=True)
            time.sleep(3)
finally:
    studio.run("workspace:SetAttribute('QAFtueAuto', nil) return 1", "Edit")
keys = [k for k in ("data", "aim", "launch", "fly", "stall", "reveal", "petOwned", "petShown", "summary", "hub") if any(k in r for r in rows)]
avg = {k: round(sum(r[k] for r in rows if k in r) / max(1, sum(1 for r in rows if k in r)), 2) for k in keys}
(OUT / f"{TAG}.json").write_text(json.dumps({"runs": rows, "average": avg}, indent=1), encoding="utf-8")
print("average", json.dumps(avg))
