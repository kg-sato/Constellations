"""Catch the intermittent 2-player soak stall (a client that loaded but never launches) in the act.
Run it while StudioTestService:ExecuteMultiplayerTestAsync(2, "Soak") runs in the Edit Studio. The test clients show up
as their own Studio instances in list_roblox_studios and answer execute_luau / get_console_output. Every few seconds it
reads each client's AutoTest, AutoTestState and ActiveState; when a client sits in the hub with AutoTest set and no
launch for > 25 s it writes that client's pad distance, health, render rate, LaunchUI state, every player attribute and
its console to qa/soak/catch_<time>.txt, then exits. It stops after 50 min or when qa/soak/loop.done exists.
    python tools/soak_catch.py"""
import json, os, subprocess, sys, time

LIVE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "tools", "studio_live.py")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "qa", "soak")
CODE = ("local p = game:GetService('Players').LocalPlayer if not p then return 'server' end "
        "return p.Name .. '|' .. tostring(p:GetAttribute('AutoTest')) .. '|' .. tostring(p:GetAttribute('AutoTestState')) .. '|' .. tostring(p:GetAttribute('ActiveState'))")
DEEP = ("local p = game:GetService('Players').LocalPlayer local W = require(game:GetService('ReplicatedStorage').Config.WorldConfig) "
        "local r = p.Character and p.Character:FindFirstChild('HumanoidRootPart') local h = p.Character and p.Character:FindFirstChildOfClass('Humanoid') "
        "local pad = W.Hub.LaunchPad local d = r and math.sqrt((r.Position.X - pad.X) ^ 2 + (r.Position.Z - pad.Z) ^ 2) or -1 "
        "local a = {} for k, v in p:GetAttributes() do table.insert(a, k .. '=' .. tostring(v)) end table.sort(a) "
        "local n = 0 local c = game:GetService('RunService').RenderStepped:Connect(function() n += 1 end) task.wait(1) c:Disconnect() "
        "local lg = p.PlayerGui:FindFirstChild('LaunchUI') "
        "local ps = {} for _, c in p.PlayerScripts:GetChildren() do table.insert(ps, c.Name) end table.sort(ps) "
        "local sps = game:GetService('StarterPlayer').StarterPlayerScripts "
        "return 'padDist=' .. string.format('%.1f', d) .. ' health=' .. tostring(h and h.Health) .. ' render=' .. n .. ' launchGui=' .. tostring(lg and lg.Enabled) .. ' playerScripts=' .. #p.PlayerScripts:GetDescendants() .. ' starterScripts=' .. #sps:GetDescendants() .. ' [' .. table.concat(ps, ',') .. '] attrs: ' .. table.concat(a, ' ')")


def call(tool, args, t=40):
    try:
        return subprocess.run([sys.executable, LIVE, tool, json.dumps(args)], capture_output=True, text=True, timeout=t).stdout
    except Exception as e:
        return f"call failed {e}"


def clients():  # test server and clients are listed without a place name
    r = call("list_roblox_studios", {})
    try:
        return [s["id"] for s in json.loads(r[r.find("{"):])["studios"] if s.get("name") is None]
    except Exception:
        return []


def main():
    os.makedirs(OUT, exist_ok=True)
    stuck = {}
    t0 = time.time()
    while not os.path.exists(os.path.join(OUT, "loop.done")) and time.time() - t0 < 3000:
        for i in clients():
            out = call("execute_luau", {"studio_id": i, "code": CODE, "datamodel_type": "Client"}, 20).strip().splitlines()
            parts = (out[-1] if out else "").split("|")
            if len(parts) != 4:
                continue
            name, auto, st, active = parts
            key = (i, name)
            if auto not in ("nil", "") and active == "Hub" and st not in ("Launching", "Flying", "Landing"):
                stuck.setdefault(key, time.time())
                if time.time() - stuck[key] > 25:
                    deep = call("execute_luau", {"studio_id": i, "code": DEEP, "datamodel_type": "Client"}, 30)
                    con = call("get_console_output", {"studio_id": i}, 30)
                    fn = os.path.join(OUT, f"catch_{time.strftime('%H%M%S')}.txt")
                    with open(fn, "w", encoding="utf-8") as f:
                        f.write(f"{name} auto={auto} st={st} active={active}\n{deep}\n---- console\n{con}\n")
                    print("CAUGHT", name, st, fn, flush=True)
                    return
            else:
                stuck.pop(key, None)
        time.sleep(3)
    print("no catch", flush=True)


if __name__ == "__main__":
    main()
