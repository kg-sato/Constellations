"""A newcomer's join behind Roblox's pre-roll ad (src/shared/PreRoll.luau), played with the workspace attribute QAAd: nothing may start or
sound before the ad is over, and then his first film must still come. Under the lock:
    python tools/studio_lock.py main -- python tools/preroll_probe.py [seconds of ad, 55]"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import studio  # noqa: E402

AD = float(sys.argv[1]) if len(sys.argv) > 1 else 55  # longer than the loader's 30 s and the server's 45 s of patience
WATCH = """
local lp = game.Players.LocalPlayer
if lp:GetAttribute("QALog") then return end
lp:SetAttribute("QALog", "")
local had = {}
local function see(name, v)
	v = tostring(v)
	if had[name] ~= v then had[name] = v lp:SetAttribute("QALog", lp:GetAttribute("QALog") .. string.format("%.1f %s=%s\\n", workspace.DistributedGameTime, name, v)) end
end
task.spawn(function() while true do
	local m = game:GetService("SoundService"):FindFirstChild("Master")
	see("presence", lp.Presence.Name) see("ready", lp:GetAttribute("LoadingReady")) see("intro", lp:GetAttribute("IntroPending")) see("film", lp:GetAttribute("FilmName"))
	see("state", lp:GetAttribute("ActiveState")) see("screen", lp.PlayerGui:FindFirstChild("LoadingScreen") ~= nil)
	see("sound", m and (m.Volume == 0 and "off" or m.Volume == 1 and "on" or "rising"))
	task.wait(0.1)
end end)
"""
if studio.playing():
    sys.exit("Studio is in Play: the owner may be playtesting")
studio.run(f"workspace:SetAttribute('QAAd', {AD})", "Edit")
try:
    print(studio.call("start_stop_play", {"is_start": True})[-20:])
    print("server presence:", studio.run("local p = game.Players:GetPlayers()[1] return p and p.Presence.Name", "Server").strip()[-20:])
    studio.run(WATCH, "Client")
    time.sleep(AD + 14)
    log = studio.run("return game.Players.LocalPlayer:GetAttribute('QALog')", "Client")
    print(log)
    rows = [r.split(" ", 1) for r in log.replace("\\n", "\n").splitlines() if "=" in r and r[:1].isdigit()]
    at = {}
    for t, what in rows:
        at.setdefault(what.strip(), float(t))
    film = next((t for w, t in at.items() if w.startswith("film=") and w != "film=nil"), None)
    checks = {"the way in waits for the ad": at.get("ready=true", 0) >= AD, "no sound before": at.get("sound=on", 0) >= AD and "sound=off" in at,
              "the first film comes after it": film is not None and film >= AD, "the screen goes": at.get("screen=false", 0) > AD}
    for k, ok in checks.items():
        print("PASS" if ok else "FAIL", k)
    print("errors:", studio.run("local n = {} for _, m in game:GetService('LogService'):GetLogHistory() do if m.messageType == Enum.MessageType.MessageError then table.insert(n, m.message) end end return #n .. ' ' .. table.concat(n, ' | '):sub(1, 400)", "Client").strip()[-420:])
finally:
    print(studio.call("start_stop_play", {"is_start": False})[-20:])
    studio.run("workspace:SetAttribute('QAAd', nil)", "Edit")
