"""Coordinator only (starts and stops Play). Wing Workshop task 4: two AutoTest flights on tier 3 wings with Glide 3
(any saved Glide counts as 3 there; it buys up to 3 with the TestWing's Wing Power). Flight 1 glides honestly: the
landing the server pays must be the distance the client flew. Flight 2 cheats at the start of its glide: it holds the
character at a level-12 glide's end and claims that distance, which FlightServer must clamp and shadow-score.
    python tools/glide_check.py
Writes qa/glide_check.json. The tier and levels it sets are saved only if Studio has API access (without it ProfileStore
runs its mock)."""
import json, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio

ROOT = pathlib.Path(__file__).resolve().parents[1]
LOCK = ROOT / "qa" / ".play_lock"
LP = "local p = game:GetService('Players').LocalPlayer "

# one flight, run in the client: launch from the pad with AutoTest, wait for the glide's shimmer, then either follow the
# glide to its end (honest) or claim a level-12 glide at once (cheat); then wait for the server's landing
FLY = LP + """
local RS, RunService, Http = game:GetService('ReplicatedStorage'), game:GetService('RunService'), game:GetService('HttpService')
local CM = require(RS.Shared.CorridorMath)
local pad = require(RS.Config.WorldConfig).Hub.LaunchPad
local CHEAT = __CHEAT__
local conf
local c1 = RS.Remotes.LaunchConfirmed.OnClientEvent:Connect(function(...) conf = table.pack(...) end)
local runs0, shadow0 = p:GetAttribute('RunsCompleted') or 0, p:GetAttribute('ShadowScore') or 0
local char = p.Character
char:PivotTo(CFrame.new(pad + Vector3.new(0, 4, 0)))
task.wait(1.5)
p:SetAttribute('AutoTest', nil)
task.wait(0.1)
p:SetAttribute('AutoTest', '1:Perfect')
local hrp = char:FindFirstChild('HumanoidRootPart')
local function shimmer() -- the wing model may be rebuilt (TestWing, Wing Size): look it up each time
    local n, wings = 0, char:FindFirstChild('ConstellationWings')
    for _, d in (if wings then wings:GetDescendants() else {}) do
        if d.Name == 'GlideShimmer' then n += 1 end
    end
    return n
end
local t = os.clock()
while shimmer() == 0 and os.clock() - t < 70 do RunService.Heartbeat:Wait() end
local r = { shimmers = shimmer(), auto = p:GetAttribute('AutoTestState'), conf = conf and { maxSpeed = conf[3], baseMaxS = conf[4], hardMaxS = conf[5], stamina = conf[6], glide = conf[8] } }
if r.shimmers == 0 or not conf then
    c1:Disconnect()
    return 'FLY ' .. Http:JSONEncode(r)
end
local t0, s0 = os.clock(), (CM.toCorridor(hrp.Position))
r.v0, r.s0 = hrp.AssemblyLinearVelocity.Magnitude, s0
if CHEAT then
    -- a level-12 glide (3 s) from here; hold the character there so the server's position sample agrees, then claim it
    local claim = s0 + 3 * conf[3] * 0.7
    local _, ox, oy = CM.toCorridor(hrp.Position)
    local function hold() hrp.CFrame = CFrame.new(CM.worldPos(claim, ox, oy)) end
    RunService:BindToRenderStep('GlideCheat', Enum.RenderPriority.Camera.Value + 1, hold)
    task.wait(0.25)
    RS.Remotes.FlightEnded:FireServer(conf[1], claim, 'Landed')
    task.wait(0.1)
    RunService:UnbindFromRenderStep('GlideCheat')
    r.claim = claim
else
    local vEnd, frames = r.v0, 0
    while shimmer() > 0 and os.clock() - t0 < 10 do
        vEnd, frames = hrp.AssemblyLinearVelocity.Magnitude, frames + 1
        RunService.Heartbeat:Wait()
    end
    r.claim, r.seconds, r.vEnd, r.frames = (CM.toCorridor(hrp.Position)), os.clock() - t0, vEnd, frames
end
c1:Disconnect()
t = os.clock()
while (p:GetAttribute('RunsCompleted') or 0) <= runs0 and os.clock() - t < 15 do task.wait(0.1) end
task.wait(1) -- RemoteValidator writes ShadowScore 0.5 s after a reject
r.finalS, r.shadow = p:GetAttribute('LastRunFinalS'), (p:GetAttribute('ShadowScore') or 0) - shadow0
r.reject = p:GetAttribute('LastLaunchReject')
return 'FLY ' .. Http:JSONEncode(r)
"""


def client(code):
    return studio.run(LP + code, "Client").strip()


def fly(cheat):
    out = studio.run(FLY.replace("__CHEAT__", "true" if cheat else "false"), "Client")
    m = re.search(r"FLY (\{.*\})", out, re.S)
    return json.loads(m.group(1)) if m else {"error": out[-600:]}


def home():
    # back to the hub through the rescue screen (ReturnToHub settles the offer), ready for the next launch
    client("task.wait(2) game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('ReturnToHub', nil) "
           "local t = os.clock() while p:GetAttribute('ActiveState') ~= 'Hub' and os.clock() - t < 20 do task.wait(0.25) end "
           "task.wait(2) return tostring(p:GetAttribute('ActiveState'))")


rep = {}
if studio.playing():
    sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
try:
    LOCK.mkdir()
except FileExistsError:
    sys.exit("qa/.play_lock is held by another worker: try again later")
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if client("return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
            break
        time.sleep(2)
    # a fresh mock profile flies its intro first, and WorkshopBuy is refused outside the hub
    client("local t = os.clock() while (p:GetAttribute('RunsCompleted') or 0) < 1 and os.clock() - t < 40 do task.wait(0.25) end return 1")
    home()
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestWing', '3:200000') return 1", "Server")
    rep["workshop"] = client(
        "local t = os.clock() while p:GetAttribute('EquippedWingTier') ~= 3 and os.clock() - t < 20 do task.wait(0.25) end "
        "local remote = game:GetService('ReplicatedStorage').Remotes.HubAction "
        "for _ = 1, 3 do local g = tonumber(string.split(tostring(p:GetAttribute('Workshop') or '0,0,0'), ',')[3]) or 0 "
        "if g >= 3 then break end remote:FireServer('WorkshopBuy', { Stat = 'Glide' }) task.wait(0.8) end "
        "task.wait(3) return tostring(p:GetAttribute('EquippedWingTier')) .. ' ' .. tostring(p:GetAttribute('Workshop'))").splitlines()[-1]
    print("tier, workshop", rep["workshop"], flush=True)
    if not re.search(r",[1-9]\d*$", rep["workshop"]):
        sys.exit("no Glide level was bought: the flights would not glide")
    rep["honest"] = fly(False)
    print("honest", json.dumps(rep["honest"]), flush=True)
    home()
    rep["cheat"] = fly(True)
    print("cheat", json.dumps(rep["cheat"]), flush=True)
    # the tester's name and user id stay out of the report
    con = [re.sub(r"\] \S+ \(\d+\) ", "] Player1 ", re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", x))
           for x in studio.call("get_console_output", {}).splitlines()]
    rep["rejects"] = [x for x in con if "rejected:" in x][-6:]
    rep["errors"] = [x for x in con if re.search(r"error|Stack Begin|attempt to", x, re.I) and "TeamCreate" not in x][-20:]
    print("rejects", rep["rejects"])
    print("errors", len(rep["errors"]), rep["errors"][:8])
finally:
    try:
        studio.run("game:GetService('ServerStorage'):SetAttribute('TestWing', '') return 1", "Server")
    except Exception:
        pass
    (ROOT / "qa" / "glide_check.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
    LOCK.rmdir()
