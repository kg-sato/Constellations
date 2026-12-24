"""Coordinator only (starts and stops Play). Holds qa/.play_lock through each part (waits up to 10 min for it) and refuses
while Studio is in Play. The Wing Workshop's end-to-end Play paths and its sounds (plan
docs/superpowers/plans/2026-12-19-wing-workshop.md, Task 8).
  solo  one Play from an old save (ProfileManager's Studio seam TestOldSave: 100K Wing Power, tier 3, Tailwind 6, no
        Workshop fields): the migration, a launch first thing after joining, training, the Workshop
        opened from the Upgrade prompt over its pad (the live card of the own wings, Wing Size's upgrade film, still at
        the pad on close), the other stats bought through the screen on the spot (their films and sounds), the cap, a wing
        tier raising it, an effect switched off and on, a glide-out flight the server pays, then tier 12 with all 36
        levels (the five effects and their sounds, the Workshop in front of the pen at its Maxed look, a double tap on a
        switch sending one request, "Equip Tier 12" with tier 4 worn) and a second flight (Halo Wake, a 3 s glide)
  duo   two clients (StudioTestService): the first buys all 36 levels; the second sees the five effects on the first's
        wings, one switched off and on, sees the first float on the wind over their Workshop while training, and hears
        the first's effects in 3D on take-off
    python tools/workshop_e2e.py [solo] [duo]          (both by default)
Every check prints PASS / FAIL with its evidence; everything goes to qa/workshop_e2e_<parts>.json (player names scrubbed)."""
import json, os, pathlib, re, subprocess, sys, tempfile, threading, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402
from first_run_shots import ERRORS  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
LOCK = ROOT / "qa" / ".play_lock"
LP = "local p = game:GetService('Players').LocalPlayer local RS = game:GetService('ReplicatedStorage') local Http = game:GetService('HttpService') local RunService = game:GetService('RunService') "
# an old save: Wing Power and Tailwind (the Training ladder) levels from before the Workshop, none of its fields
OLD = {"WingPower": 100000, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 400000, "TotalFlights": 12,
       "TutorialDone": True, "IntroDone": True, "FtueStep": 6, "Levels": {"Training": 6}}
COSTS = [130, 1100, 6300, 45000]  # WorkshopConfig.Cost levels 1-4
rep = {"checks": []}

# every Sfx_ sound that starts (or restarts) while watched: the pooled 2D voices under SoundService and the 3D ones on
# their own points under Terrain (AudioController opts.At); a sound already playing when the watch starts does not count
SFX = """
local SFX = { out = {} }
do
	local SS = game:GetService('SoundService')
	local last, t0 = {}, os.clock()
	local function look(s, at, rec)
		if not (s:IsA('Sound') and string.sub(s.Name, 1, 4) == 'Sfx_') then return end
		local was, now = last[s], if s.IsPlaying then s.TimePosition else -1
		if rec and now >= 0 and (was == nil or was < 0 or now + 0.05 < was) then
			table.insert(SFX.out, string.format('%.2f %s %s v%.3f x%.2f', os.clock() - t0, string.sub(s.Name, 5), at, s.Volume, s.PlaybackSpeed))
		end
		last[s] = now
	end
	function SFX.scan(rec)
		for _, s in SS:GetChildren() do look(s, '2D', rec) end
		for _, spot in workspace.Terrain:GetChildren() do
			for _, s in spot:GetChildren() do look(s, '3D', rec) end
		end
	end
	function SFX.playing(key) local s = SS:FindFirstChild('Sfx_' .. key) return s ~= nil and s.IsPlaying end
	SFX.scan(false)
end
local function watch(secs, stop)
	local t = os.clock()
	while os.clock() - t < secs do
		RunService.Heartbeat:Wait()
		SFX.scan(true)
		if stop and stop() then break end
	end
end
-- each Workshop effect's instances on a player's wings, as this client draws them
local function fxCount(pl)
	local w = pl.Character and pl.Character:FindFirstChild('ConstellationWings')
	local n = {}
	for _, d in (if w then w:GetDescendants() else {}) do
		if d.Name == 'WsTrail' or d.Name == 'WsBurst' or d.Name == 'WsAuraGlow' or d.Name == 'WsAuraWide' or d.Name == 'WsHaloRing' or d.Name == 'WsPlumage' then
			n[d.Name] = (n[d.Name] or 0) + 1
		end
	end
	return n
end
local function attrs()
	return { ws = p:GetAttribute('Workshop'), off = p:GetAttribute('WorkshopFxOff'), wp = p:GetAttribute('WingPower'), tier = p:GetAttribute('EquippedWingTier'),
		dust = p:GetAttribute('Stardust'), luck = p:GetAttribute('EffectiveLuck') }
end
"""

# HubAction(s) with the server's HubActionResult replies, the attributes before and after, the sounds meanwhile
ACT = LP + SFX + """
local res = {}
local c = RS.Remotes.HubActionResult.OnClientEvent:Connect(function(a, ok, info) if a == '__ACTION__' then table.insert(res, { ok = ok, info = info }) end end)
local before = attrs()
for _, payload in __PAYLOADS__ do RS.Remotes.HubAction:FireServer('__ACTION__', payload) watch(0.3) end
watch(__AFTER__)
c:Disconnect()
return 'ACT ' .. Http:JSONEncode({ before = before, after = attrs(), res = res, fx = fxCount(p), sfx = SFX.out })
"""

# a launch from the pad as soon as the profile is in (AutoTest Perfect): seconds to the server's LaunchConfirmed
FIRST = LP + """
local conf
local c1 = RS.Remotes.LaunchConfirmed.OnClientEvent:Connect(function() conf = os.clock() end)
local r = { intro = p:GetAttribute('IntroPending'), state0 = p:GetAttribute('ActiveState') }
local t0 = os.clock()
p.Character:PivotTo(CFrame.new(require(RS.Config.WorldConfig).Hub.LaunchPad + Vector3.new(0, 4, 0)))
task.wait(1.5)
p:SetAttribute('AutoTest', nil)
task.wait(0.1)
p:SetAttribute('AutoTest', '1:Perfect')
while not conf and os.clock() - t0 < 25 and string.sub(tostring(p:GetAttribute('AutoTestState')), 1, 6) ~= 'Failed' do task.wait(0.1) end
-- the client's run starts at the take-off film's crack: sent home before that, it would fly the corridor on its own
while p:GetAttribute('AutoTestState') == 'Launching' and os.clock() - t0 < 25 do task.wait(0.1) end
c1:Disconnect()
r.confirmed, r.auto, r.state = conf and conf - t0, p:GetAttribute('AutoTestState'), p:GetAttribute('ActiveState')
p:SetAttribute('AutoTest', nil) -- a set AutoTest would keep WorkshopBeat from playing the films
return 'FIRST ' .. Http:JSONEncode(r)
"""

# the server's own numbers: a full ProfileSnapshot (RequestSnapshot, at most one per 3 s)
SNAP = LP + """
local got
local c = RS.Remotes.ProfileSnapshot.OnClientEvent:Connect(function(s) if type(s) == 'table' and s.WingPowerLifetime ~= nil then got = s end end)
for _ = 1, 3 do
	RS.Remotes.HubAction:FireServer('RequestSnapshot', nil)
	local t = os.clock() while not got and os.clock() - t < 3.5 do task.wait(0.1) end
	if got then break end
end
c:Disconnect()
if not got then return 'SNAP {}' end
local w = got.Workshop or {}
return 'SNAP ' .. Http:JSONEncode({ WingPower = got.WingPower, WingPowerLifetime = got.WingPowerLifetime, Workshop = { w.WingSize, w.TopSpeed, w.Glide },
	Tailwind = got.Levels and got.Levels.Training, Stardust = got.Stardust, Tier = got.EquippedWingTier, Luck = p:GetAttribute('EffectiveLuck') })
"""

WC = "local WC = require(RS.Config.WorldConfig) local i = tonumber(p:GetAttribute('AssignedPlotIndex')) or 0 "
# onto the own spot in two hops (the server must see the player near it first), then QATrain flies for __SECS__ s (the gates of the
# Wind Tunnel come after about 9 s: a run without a purchase is shorter)
TRAIN = LP + SFX + WC + """
if not WC.Plots[i] or not p.Character then return 'TRAIN {}' end
p.Character:PivotTo(WC.TrainSpot(i) * CFrame.new(0, 3.4, -6)) task.wait(1.5)
p.Character:PivotTo(WC.TrainSpot(i) + Vector3.new(0, 3.4, 0)) task.wait(2.5)
local before, trainingSeen = attrs(), false
p:SetAttribute('QATrain', 'auto')
watch(__SECS__, function() trainingSeen = trainingSeen or p:GetAttribute('Training') == true return false end)
p:SetAttribute('QATrain', nil)
-- LEAVE (what TrainingClient's leave sends), then 6 studs in front of the spot facing it: the beat's spot
RS.Remotes.HubAction:FireServer('Train', { On = false })
task.wait(2.5)
local s = WC.TrainSpot(i)
p.Character:PivotTo(CFrame.lookAt((s * CFrame.new(0, 3, -6)).Position, s.Position + Vector3.new(0, 3, 0)))
task.wait(2)
return 'TRAIN ' .. Http:JSONEncode({ before = before, after = attrs(), training = trainingSeen, left = p:GetAttribute('Training') ~= true, fx = fxCount(p), sfx = SFX.out })
"""

# the other player over their own Workshop as this client draws them, for __SECS__ s: what of body and wings touched its posts, how far
# the chest stayed over their top (studs), and how far from upright the body lay (degrees). sees = the touch test finds the bar at all
FLOAT = LP + """
local WC = require(RS.Config.WorldConfig)
local TR, other = WC.Train, nil
for _, pl in game:GetService('Players'):GetPlayers() do if pl ~= p then other = pl end end
local i = other and tonumber(other:GetAttribute('AssignedPlotIndex')) or 0
if not WC.Plots[i] or not p.Character then return 'FLOAT {}' end
p.Character:PivotTo(WC.TrainSpot(i) * CFrame.new(5, 3.4, -16))
task.wait(1)
local rig = workspace.Plots['Plot_' .. i].TrainRig
local over, lie, n, t0, touch, sees = 99, 180, 0, os.clock(), {}, false
local par = OverlapParams.new()
par.FilterType, par.RespectCanCollide = Enum.RaycastFilterType.Include, false
while os.clock() - t0 < __SECS__ do
	local top = 0
	for _, st in TR.Stages do
		if rig[st.Look][st.Look].Transparency < 1 then
			local cf, size = rig[st.Look]:GetBoundingBox()
			top = cf.Y + size.Y / 2
			for _, d in rig[st.Look]:GetDescendants() do if d:IsA('BasePart') then d.CanQuery = true end end
			par.FilterDescendantsInstances = { rig[st.Look] }
			sees = sees or #workspace:GetPartBoundsInBox(WC.PlotCFrame(i) * CFrame.new(TR.Rig.X, WC.PLOT_TOP_Y + st.Bar, TR.Rig.Z), Vector3.new(1, 1, 1), par) > 0
		end
	end
	local chest = other.Character and other.Character:FindFirstChild('UpperTorso')
	if chest then
		lie, n = math.min(lie, math.deg(math.acos(math.clamp(chest.CFrame.UpVector.Y, -1, 1)))), n + 1
		over = math.min(over, chest.Position.Y - top)
		for _, d in other.Character:GetDescendants() do
			if d:IsA('BasePart') and d.Transparency < 0.9 and not table.find(touch, d.Name) and #workspace:GetPartsInPart(d, par) > 0 then table.insert(touch, d.Name) end
		end
	end
	RunService.Heartbeat:Wait()
end
return 'FLOAT ' .. Http:JSONEncode({ over = math.floor(over * 10) / 10, lie = math.floor(lie), touch = table.concat(touch, ' '), sees = sees, frames = n, training = other:GetAttribute('Training') == true })
"""

# the Workshop screen's live card as the player sees it: the avatar's distance (XZ) to the spot (toVent) and to the
# Upgrade prompt over the pad (toSign), its viewport of the own wings shown, controls, training, the modal, and the
# camera. CameraType reads Custom from this VM even while a shot holds (as offer_probe.py found), so the avatar steps 3
# studs aside for 0.3 s and back: a free camera goes with it (follow about 3), the card's shot stays put (about 0)
LIVE = WC + """
local function liveProbe()
	local char = p.Character
	local root = char and char:FindFirstChild('HumanoidRootPart')
	local hum = char and char:FindFirstChildOfClass('Humanoid')
	local tag = p.PlayerGui:FindFirstChild('LiveTag', true)
	local card = tag and tag:FindFirstAncestor('Live')
	local view = card and card:FindFirstChild('View', true)
	local function flat(a) return root and math.floor(Vector3.new(root.Position.X - a.X, 0, root.Position.Z - a.Z).Magnitude * 100 + 0.5) / 100 end
	local r = { toVent = flat(WC.TrainSpot(i).Position), toSign = flat(WC.PlotCFrame(i) * WC.Train.Upgrade), screen = card ~= nil, view = view and view.Visible,
		walk = hum and hum.WalkSpeed, training = p:GetAttribute('Training') == true, modal = p:GetAttribute('UIModalOpen') == true }
	if char then
		local cam, was = workspace.CurrentCamera, char:GetPivot()
		local a = cam.CFrame.Position
		char:PivotTo(was + Vector3.new(3, 0, 0))
		task.wait(0.3)
		r.follow = math.floor((cam.CFrame.Position - a).Magnitude * 100 + 0.5) / 100
		char:PivotTo(was)
		task.wait(0.2)
	end
	return r
end
"""

# review I1: the Upgrade prompt over the Workshop's pad, not the QA seam. 3.9 studs from it (its reach is 5; about 10.4 from
# the spot, inside the station's 13.3), the prompt pressed as E presses it (ProximityPrompt:InputHoldBegin / End), then the
# window once it settles
SIGN = LP + LIVE + """
if not WC.Plots[i] or not p.Character then return 'SIGN ' .. Http:JSONEncode({ err = 'no plot' }) end
local foot = WC.PlotCFrame(i) * (WC.Train.Upgrade + Vector3.new(0, WC.PLOT_TOP_Y, 0))
local at = WC.PlotCFrame(i) * (WC.Train.Upgrade + Vector3.new(-3.4, WC.PLOT_TOP_Y + 2, -2))
p.Character:PivotTo(CFrame.lookAt(at, Vector3.new(foot.X, at.Y, foot.Z)))
task.wait(1.5)
local m = workspace.Plots:FindFirstChild('Plot_' .. i)
local pa = m and m:FindFirstChild('TrainPrompt')
local pr = pa and pa:FindFirstChild('Prompt')
if not pr then return 'SIGN ' .. Http:JSONEncode({ err = 'no prompt' }) end
local r = { enabled = pr.Enabled, reach = pr.MaxActivationDistance, before = liveProbe() }
local fired = false
local c = game:GetService('ProximityPromptService').PromptTriggered:Connect(function(x) if x == pr then fired = true end end)
pr:InputHoldBegin() task.wait(0.1) pr:InputHoldEnd()
local t = os.clock()
while p:GetAttribute('UIModalOpen') ~= true and os.clock() - t < 5 do task.wait(0.1) end
c:Disconnect()
task.wait(1.5)
r.fired, r.open = fired, liveProbe()
return 'SIGN ' .. Http:JSONEncode(r)
"""

# liveProbe once the window is (back) up (up to __WAIT__ s for it), or at once with __WAIT__ = 0
PROBE = LP + LIVE + """
local t = os.clock()
while p:GetAttribute('UIModalOpen') ~= true and os.clock() - t < __WAIT__ do task.wait(0.1) end
if __WAIT__ > 0 then task.wait(1) end
return 'PROBE ' .. Http:JSONEncode(liveProbe())
"""

# review M5: three presses of an effect switch in one frame (QAPress) before the server can answer; the server's replies
BURST = LP + """
local b = p.PlayerGui:FindFirstChild('Fx__ID__', true)
if not b then return 'BURST ' .. Http:JSONEncode({ err = 'no switch' }) end
local path = b:GetFullName():match('PlayerGui%.(.+)$')
local replies, presses = 0, 0
local c1 = RS.Remotes.HubActionResult.OnClientEvent:Connect(function(a) if a == 'WorkshopFx' then replies += 1 end end)
local c2 = p:GetAttributeChangedSignal('QAPress'):Connect(function() if p:GetAttribute('QAPress') == path then presses += 1 end end)
p:SetAttribute('QAPress', '') task.wait(0.1)
local off0 = p:GetAttribute('WorkshopFxOff')
p:SetAttribute('QAPress', path) p:SetAttribute('QAPress', '') p:SetAttribute('QAPress', path)
task.wait(2)
c1:Disconnect() c2:Disconnect()
p:SetAttribute('QAPress', '')
return 'BURST ' .. Http:JSONEncode({ presses = presses, replies = replies, off0 = off0, off1 = p:GetAttribute('WorkshopFxOff') })
"""

# review M6: the effect strip's pill and a card's button with the window open
STRIP = LP + """
local card = p.PlayerGui:FindFirstChild('CardWingSize', true)
local dim = card and card:FindFirstAncestor('Dim')
local more = dim and dim:FindFirstChild('More', true)
local btn = card and card:FindFirstChild('Upgrade', true)
local label = btn and btn:FindFirstChild('Label') -- where Kit.setButton writes
return 'STRIP ' .. Http:JSONEncode({ more = more and more.Visible and more.Label.Text, button = label and label.Text })
"""

# owner 2026-12-21 (board qa/canvas/9-training/v4-workshop-simple): the Workshop in front of the own pen grows with the
# upgrades (WorldConfig.Train.Stages); the looks of the own TrainRig that show
STAND = LP + WC + """
local plot = workspace.Plots:FindFirstChild('Plot_' .. i)
local rig = plot and plot:FindFirstChild('TrainRig')
local shown = {}
for _, m in (if rig then rig:GetChildren() else {}) do
	if m:IsA('Model') and m.Name ~= 'TrainPad' then
		for _, d in m:GetDescendants() do
			if d:IsA('BasePart') and d.Transparency < 1 then table.insert(shown, m.Name) break end
		end
	end
end
return 'STAND ' .. Http:JSONEncode({ shown = shown })
"""

# a Workshop card's UPGRADE pressed through HUDController's QAPress seam (the window open, QACineFresh on); the film's
# FilmName span and its own line (FilmLog), its sounds and the attributes
BEAT = LP + SFX + """
local before = attrs()
local c = p.PlayerGui:FindFirstChild('Card__STAT__', true)
local b = c and c:FindFirstChild('Upgrade', true)
if not b then return 'BEAT ' .. Http:JSONEncode({ err = 'no button' }) end
local path = b:GetFullName():match('PlayerGui%.(.+)$')
p:SetAttribute('QAPress', '') task.wait(0.05) p:SetAttribute('QAPress', path)
local began, ended, t0 = nil, nil, os.clock()
watch(14, function()
	local s = p:GetAttribute('FilmName')
	if s and not began then began = os.clock() - t0 elseif began and not ended and s == nil then ended = os.clock() - t0 end
	return ended ~= nil and os.clock() - t0 - ended > 0.8
end)
return 'BEAT ' .. Http:JSONEncode({ before = before, after = attrs(), began = began, ended = ended, film = p:GetAttribute('FilmLog'), sfx = SFX.out })
"""

# a flight from the pad (AutoTest Perfect) followed to the server's landing: the glide-out (GlideShimmer emitters on the
# wings), the distance the client glided to, what the server paid, its refusals and ShadowScore, the sounds throughout
FLY = LP + SFX + """
local CM = require(RS.Shared.CorridorMath)
local pad = require(RS.Config.WorldConfig).Hub.LaunchPad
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
local function shimmer()
	local n, wings = 0, char:FindFirstChild('ConstellationWings')
	for _, d in (if wings then wings:GetDescendants() else {}) do if d.Name == 'GlideShimmer' then n += 1 end end
	return n
end
local r = {}
local t0 = os.clock()
if not __GLIDE__ then -- a flight that reaches the corridor's end before its stamina runs out: no glide-out
	watch(90, function() return (p:GetAttribute('RunsCompleted') or 0) > runs0 end)
	watch(1)
	c1:Disconnect()
	r.conf = conf and { maxSpeed = conf[3], baseMaxS = conf[4], hardMaxS = conf[5], stamina = conf[6], glide = conf[8] }
	r.finalS, r.shadow, r.reject = p:GetAttribute('LastRunFinalS'), (p:GetAttribute('ShadowScore') or 0) - shadow0, p:GetAttribute('LastLaunchReject')
	r.pickups, r.runs, r.sfx = p:GetAttribute('AutoTestPickups'), (p:GetAttribute('RunsCompleted') or 0) - runs0, SFX.out
	return 'FLY ' .. Http:JSONEncode(r)
end
watch(80, function() return shimmer() > 0 end)
r.glideAt = os.clock() - t0
r.conf = conf and { maxSpeed = conf[3], baseMaxS = conf[4], hardMaxS = conf[5], stamina = conf[6], glide = conf[8] }
if shimmer() == 0 or not conf then
	c1:Disconnect()
	r.err, r.auto, r.sfx = 'no glide', p:GetAttribute('AutoTestState'), SFX.out
	return 'FLY ' .. Http:JSONEncode(r)
end
r.s0 = (CM.toCorridor(hrp.Position))
local windOn, windSeen = SFX.playing('GlideWind'), false
local tg = os.clock()
watch(10, function() windSeen = windSeen or SFX.playing('GlideWind') return shimmer() == 0 end)
r.glideSeconds = os.clock() - tg
r.claim = (CM.toCorridor(hrp.Position))
r.windAtStart, r.windDuringGlide = windOn, windSeen
c1:Disconnect()
watch(20, function() return (p:GetAttribute('RunsCompleted') or 0) > runs0 end)
watch(4) -- RemoteValidator writes ShadowScore 0.5 s after a reject; the landing's or the fall's film has begun by now
watch(20, function() return not SFX.playing('GlideWind') end) -- the fall's film (Pets/FallFilm) has a wind of its own: it has to end with its shot
r.windAfterLanding = SFX.playing('GlideWind')
r.finalS, r.shadow, r.reject = p:GetAttribute('LastRunFinalS'), (p:GetAttribute('ShadowScore') or 0) - shadow0, p:GetAttribute('LastLaunchReject')
r.pickups = p:GetAttribute('AutoTestPickups')
r.sfx = SFX.out
return 'FLY ' .. Http:JSONEncode(r)
"""


def check(name, ok, evidence):
    rep["checks"].append({"check": name, "pass": bool(ok), "evidence": evidence})
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {evidence}", flush=True)


def scrub(s):
    return re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", s)


def grab(tag, out):
    m = re.search(tag + r" (\{.*\}|\[.*\])", out, re.S)
    try:
        return json.loads(m.group(1)) if m else {"raw": scrub(out[-500:])}
    except Exception:
        return {"raw": scrub(out[-500:])}


def lua(v):
    """a Python value as a Luau literal (payload tables)"""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return "'" + v + "'"
    if isinstance(v, list):
        return "{ " + ", ".join(lua(x) for x in v) + " }"
    return "{ " + ", ".join(f"{k} = {lua(x)}" for k, x in v.items()) + " }"


def run(code, dm="Client", sid=None, timeout=200):
    if sid is None:
        return studio.run(code, dm)
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8") as t:
        t.write(code)
    try:
        r = subprocess.run([sys.executable, str(studio.LIVE), "execute_luau", "--file", t.name, "code",
                            json.dumps({"datamodel_type": dm, "studio_id": sid})], capture_output=True, text=True,
                           encoding="utf-8", timeout=timeout)
        return (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        return "timed out"
    finally:
        os.unlink(t.name)


def clear_seed():
    """TestOldSave off in the Edit datamodel (after Play: the place must never be saved with it), read back"""
    code = ("local S = game:GetService('ServerStorage') S:SetAttribute('TestOldSave', nil) "
            "return 'SEED ' .. tostring(S:GetAttribute('TestOldSave'))")
    for _ in range(3):
        try:
            r = subprocess.run([sys.executable, str(studio.LIVE), "execute_luau", json.dumps({"code": code, "datamodel_type": "Edit"})],
                               capture_output=True, text=True, encoding="utf-8", timeout=60)
            if "SEED nil" in (r.stdout or ""):
                print("seed cleared", flush=True)
                return True
        except subprocess.TimeoutExpired:
            pass
        time.sleep(5)
    print("WARNING: TestOldSave may still be set in Edit: clear it before any save", flush=True)
    return False


def act(action, payloads, after=1.0, sid=None):
    code = ACT.replace("__ACTION__", action).replace("__PAYLOADS__", lua(payloads)).replace("__AFTER__", str(after))
    return grab("ACT", run(code, "Client", sid))


def sfx_keys(r):
    return sorted({x.split()[1] + " " + x.split()[2] for x in r.get("sfx", [])})


def has(r, key, where="2D"):
    return any(x.split()[1] == key and x.split()[2] == where for x in r.get("sfx", []))


def val(d, k, default):
    """d[k], or default only when it is missing (0 is a value)"""
    x = d.get(k)
    return default if x is None else x


def levels(a):
    return [int(x) for x in str(a.get("ws") or "0,0,0").split(",")]


def home(sid=None):
    """back to the hub through the after-fall scene (ReturnToHub settles it), ready for the next launch"""
    out = run(LP + "task.wait(2) RS.Remotes.HubAction:FireServer('ReturnToHub', nil) local t = os.clock() "
              "while p:GetAttribute('ActiveState') ~= 'Hub' and os.clock() - t < 25 do task.wait(0.25) end task.wait(2) "
              "return tostring(p:GetAttribute('ActiveState'))", "Client", sid).strip()[-12:]
    # Studio's run-code tool ends a call by putting CameraType back to what it was when the call began: here the flight's
    run("task.delay(0.5, function() workspace.CurrentCamera.CameraType = Enum.CameraType.Custom end) return 1", "Client", sid)
    time.sleep(1.2)  # the next call may only begin once it is set
    return out


def idle(sid=None):
    """waits for the end of any scene: a reveal or a wing's first flight goes on after ActiveState is Hub again, and with the
    camera away from the avatar WingMotion puts no effects on the wing. True once 3 s pass with no scene and the camera near"""
    return "FREE" in run(LP + "local t, free = os.clock(), 0 while os.clock() - t < 45 do local h = p.Character and p.Character:FindFirstChild('HumanoidRootPart') "
                         "local near = h and (h.Position - workspace.CurrentCamera.CFrame.Position).Magnitude < 60 "
                         "free = if near and (p:GetAttribute('CineState') or '') == '' then free + 0.25 else 0 "
                         "if free >= 3 then return 'FREE' end task.wait(0.25) end return 'BUSY'", "Client", sid)


# how far the server's view of the avatar trails the client: the server watches for the 4-stud step the client then takes
# (and takes back 4 s later); the delay in server-clock seconds, or None when the server never saw the step
LAG_S = """
local p = game:GetService('Players'):GetPlayers()[1]
local rr = p.Character and p.Character:FindFirstChild('HumanoidRootPart')
local SS = game:GetService('ServerStorage')
SS:SetAttribute('QALagSeen', -1)
if not rr then return 'LAGS none' end
local x0 = rr.Position.X
task.spawn(function()
	local t0 = os.clock()
	while os.clock() - t0 < 12 do
		if math.abs(rr.Position.X - x0) > 2 then SS:SetAttribute('QALagSeen', workspace:GetServerTimeNow()) return end
		game:GetService('RunService').Heartbeat:Wait()
	end
end)
return 'LAGS armed'
"""
LAG_C = LP + """
local c = p.Character
local t = workspace:GetServerTimeNow()
c:PivotTo(c:GetPivot() + Vector3.new(4, 0, 0))
task.wait(4)
c:PivotTo(c:GetPivot() - Vector3.new(4, 0, 0))
return 'LAGC ' .. Http:JSONEncode({ t = t })
"""


def lag():
    run(LAG_S, "Server")
    t = grab("LAGC", run(LAG_C)).get("t")
    seen = run("return 'SEEN ' .. tostring(game:GetService('ServerStorage'):GetAttribute('QALagSeen'))", "Server").split("SEEN ")[-1].split()
    try:
        s = float(seen[0])
        return round(s - t, 2) if s > 0 and t else None
    except (ValueError, IndexError):
        return None


def settle(limit=0.5, budget=240):
    """before a flight: the avatar onto the pad (where FLY puts it; a step there starts nothing), then wait until the
    server sees its moves within `limit` s. Late in a long solo session, right after the tier-12 effect switches, Studio's
    server trailed the client by 4-12 s, draining over about 3 min: the launch was refused TooFar, and even a 0.9 s trail
    cost a tier-12 flight 2 OffPath flags (fix-wave report, 2026-12-20). Returns the probes' delays."""
    run(LP + "p.Character:PivotTo(CFrame.new(require(RS.Config.WorldConfig).Hub.LaunchPad + Vector3.new(0, 4, 0))) return 1")
    time.sleep(1)
    out, t0 = [], time.time()
    while True:
        d = lag()
        out.append(d)
        if (d is not None and d <= limit) or time.time() - t0 > budget:
            return out
        time.sleep(8)


def errors():
    out = {}
    for dm in ("Server", "Client"):
        lines = [scrub(x) for x in studio.run(ERRORS, dm).splitlines() if x.strip()]
        out[dm] = [x for x in lines if re.search(r"error|Stack Begin|attempt to", x, re.I) and "TeamCreate" not in x
                   and "StudioAccessToApisNotAllowed" not in x][-25:]
    return out


def fly_checks(tag, f, glide_level):
    want = glide_level * 0.25
    g = (f.get("conf") or {}).get("glide")
    check(f"{tag}: the server's budget carries the glide (LaunchConfirmed 8th arg = Glide {glide_level} x 0.25 s)",
          g is not None and abs(g - want) < 1e-6, f"glide {g} s, baseMaxS {(f.get('conf') or {}).get('baseMaxS')}")
    ok = f.get("finalS") is not None and f.get("claim") is not None and abs(f["finalS"] - f["claim"]) <= max(2.0, 0.005 * f["claim"])
    check(f"{tag}: glide-out landing accepted (paid = flown, no reject, ShadowScore +0)",
          ok and not f.get("reject") and f.get("shadow") == 0 and f["claim"] > f.get("s0", 1e9),
          f"stamina ran out at s={f.get('s0')}, glided {f.get('glideSeconds', 0):.2f} s to {f.get('claim')}, server paid "
          f"{f.get('finalS')}, reject {f.get('reject')}, shadow +{f.get('shadow')}")
    check(f"{tag}: glide sounds (GlideShimmer + GlideWind loop during the glide, over with the fall's film)",
          has(f, "GlideShimmer") and has(f, "GlideWind") and f.get("windDuringGlide") and not f.get("windAfterLanding"),
          f"wind at start {f.get('windAtStart')}, during {f.get('windDuringGlide')}, any after the landing {f.get('windAfterLanding')}; "
          + "; ".join(x for x in f.get("sfx", []) if "Glide" in x))


def solo():
    if studio.playing():
        raise SystemExit("Studio is already in Play: stop it first (someone may be playtesting)")
    try:
        run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(OLD))}) return 1", "Edit")
        print("play", studio.call("start_stop_play", {"is_start": True})[-30:], flush=True)
        for _ in range(60):  # until the client answers, a call comes back without its tag
            if "LOADED" in run(LP + "local t0 = os.clock() while p:GetAttribute('DataLoaded') ~= true and os.clock() - t0 < 60 do task.wait(0.1) end return 'LOADED'"):
                break
            time.sleep(1)
        loaded = time.time()

        # --- the old save through the real load path
        s0 = grab("SNAP", run(SNAP))
        rep["migration"] = s0
        check("old save: Wing Power lifetime set once from the balance, no Workshop levels, Tailwind kept",
              s0.get("WingPowerLifetime") == OLD["WingPower"] and s0.get("WingPower") == OLD["WingPower"]
              and s0.get("Workshop") == [0, 0, 0] and s0.get("Tailwind") == 6 and s0.get("Tier") == 3, json.dumps(s0))

        # --- a launch first thing after joining. Test artifact, not a game bug: glide_check's "the first launch lost the
        # pad" was Studio's mock store giving every Play a never-flown profile, whose first launch is its intro flight.
        fl = grab("FIRST", run(FIRST))
        rep["first_launch"] = dict(fl, sinceLoaded=round(time.time() - loaded, 1))
        check("launch first thing after joining (a returning player): LaunchConfirmed from the pad",
              fl.get("confirmed") is not None and fl.get("intro") is False and fl.get("state") == "Flying",
              f"{rep['first_launch']}")
        print("home", home(), flush=True)  # ends that flight

        # --- training
        tr = grab("TRAIN", run(TRAIN.replace("__SECS__", "7")))
        s1 = grab("SNAP", run(SNAP))
        rep["train"] = {"run": tr, "snap": s1}
        earned = (s1.get("WingPower") or 0) - (s0.get("WingPower") or 0)
        check("train: feathers earn Wing Power, and the lifetime grows by the same amount",
              tr.get("training") and tr.get("left") and earned > 0 and (s1.get("WingPowerLifetime") or 0) - (s0.get("WingPowerLifetime") or 0) == earned,
              f"Training seen {tr.get('training')}, Wing Power {s0.get('WingPower')} -> {s1.get('WingPower')} (+{earned}), lifetime "
              f"{s0.get('WingPowerLifetime')} -> {s1.get('WingPowerLifetime')}")

        # --- each stat through the screen: its first level plays the upgrade film with its sounds. Wing Size from the
        # pad's Upgrade prompt (review I1), the other two on the spot through the QA seam
        beat_sfx = {"WingSize": ["HitBoom", "WingGrow", "WingUnfurl"], "TopSpeed": ["HitBoom", "SpeedRush"], "Glide": ["TimeStop", "GlideShimmer"]}
        rep["beats"] = {}

        def buy_beat(i, stat, where):
            b = grab("BEAT", run(BEAT.replace("__STAT__", stat)))
            rep["beats"][stat] = b
            lv_before, lv_after = levels(b.get("before", {})), levels(b.get("after", {}))
            paid = (b.get("before", {}).get("wp") or 0) - (b.get("after", {}).get("wp") or 0)
            check(f"buy {stat} 1 (the screen's UPGRADE, {where}): level up, Cost(1) = 130 paid, luck unchanged",
                  lv_after[i] == lv_before[i] + 1 and paid == COSTS[0] and b["before"].get("luck") == b["after"].get("luck"),
                  f"Workshop {b.get('before', {}).get('ws')} -> {b.get('after', {}).get('ws')}, Wing Power -{paid}, luck "
                  f"{b.get('before', {}).get('luck')} -> {b.get('after', {}).get('luck')}")
            check(f"upgrade film {stat} ({where}): played whole at the station to its end, with its sounds ({', '.join(beat_sfx[stat])})",
                  f"Workshop{stat} | End" in str(b.get("film")) and 7 < (b.get("ended") or 0) - (b.get("began") or 0) < 14 and all(has(b, k) for k in beat_sfx[stat]),
                  f"{b.get('began')} -> {b.get('ended')} s, {b.get('film')}; " + "; ".join(b.get("sfx", [])))

        run(LP + "p:SetAttribute('QACineFresh', true) return 1")
        sg = grab("SIGN", run(SIGN))
        rep["sign"] = sg
        b0, o = sg.get("before") or {}, sg.get("open") or {}
        check("the pad's Upgrade prompt (not the QA seam) opens the Workshop: its live card shows the own wings, the avatar "
              "stays at the pad",
              sg.get("enabled") and sg.get("fired") and val(b0, "toVent", 0) > 3.2 and val(b0, "toSign", 99) <= sg.get("reach", 0)
              and o.get("screen") and o.get("view") is True and val(o, "toSign", 99) <= sg.get("reach", 0), json.dumps(sg))
        buy_beat(0, "WingSize", "from the pad")
        back = grab("PROBE", run(PROBE.replace("__WAIT__", "4")))
        rep["sign_back"] = back
        check("after the film the window comes back with the own wings, the avatar back at the pad", back.get("screen")
              and back.get("view") is True and val(back, "toSign", 99) <= sg.get("reach", 0), json.dumps(back))
        run(LP + "p:SetAttribute('QAOpenScreen', '') return 1")
        time.sleep(1.5)
        shut = grab("PROBE", run(PROBE.replace("__WAIT__", "0")))
        rep["sign_closed"] = shut
        check("closing leaves the avatar at the pad: controls and camera free, not training",
              not shut.get("modal") and abs(val(shut, "toSign", 99) - val(b0, "toSign", 0)) < 1.5 and val(shut, "walk", 0) > 0
              and val(shut, "follow", 0) > 2 and not shut.get("training"), json.dumps(shut))
        time.sleep(1.5)

        run(LP + WC + "local s = WC.TrainSpot(i) p.Character:PivotTo(CFrame.lookAt((s * CFrame.new(0, 3, -6)).Position, "
            "s.Position + Vector3.new(0, 3, 0))) task.wait(2) p:SetAttribute('QAOpenScreen', 'Workshop') return 1")
        time.sleep(2.5)
        for i, stat in ((1, "TopSpeed"), (2, "Glide")):
            buy_beat(i, stat, "at the spot")
            time.sleep(1.5)
        run(LP + "p:SetAttribute('QAOpenScreen', '') return 1")
        s2 = grab("SNAP", run(SNAP))
        check("spending never lowers the lifetime", s2.get("WingPowerLifetime") == s1.get("WingPowerLifetime"),
              f"lifetime {s1.get('WingPowerLifetime')} -> {s2.get('WingPowerLifetime')} after 3 buys")

        # --- the rest to the tier 3 cap through the remote, then one past it
        r = act("WorkshopBuy", [{"Stat": s} for s in ("WingSize", "TopSpeed", "Glide") for _ in range(2)], 1.0)
        rep["to_cap"] = r
        check("buy each stat to the tier 3 cap (3,3,3), each level paid", r.get("after", {}).get("ws") == "3,3,3"
              and all(x.get("ok") for x in r.get("res", [])) and (r["before"]["wp"] - r["after"]["wp"]) == 3 * (COSTS[1] + COSTS[2]),
              f"{r.get('before', {}).get('ws')} -> {r.get('after', {}).get('ws')}, Wing Power {r.get('before', {}).get('wp')} -> {r.get('after', {}).get('wp')}, replies ok {[x.get('ok') for x in r.get('res', [])]}")
        r = act("WorkshopBuy", [{"Stat": "WingSize"}], 1.0)
        rep["cap"] = r
        res = (r.get("res") or [{}])[0]
        check("hit the cap: Wing Size 4 on tier 3 refused, balance unchanged",
              res.get("ok") is False and (res.get("info") or {}).get("why") == "cap" and r["before"]["wp"] == r["after"]["wp"]
              and r["after"]["ws"] == "3,3,3", f"reply {json.dumps(res)}, Wing Power {r['before']['wp']} -> {r['after']['wp']}")

        # --- a wing tier raises the cap
        rep["teleport"] = act("TeleportTo", [{"Station": "WingShop"}], 1.5)
        w = act("BuyWing", [{"Tier": 4}], 3.0)
        cine = run(LP + "local t = os.clock() while (p:GetAttribute('CineState') or '') ~= '' and os.clock() - t < 20 do task.wait(0.25) end return 'ok'")
        r = act("WorkshopBuy", [{"Stat": "WingSize"}], 1.5)
        rep["tier4"] = {"buy": w, "after": r, "cine": cine[-10:]}
        check("buy wing tier 4, then Wing Size 4 (cap 3 -> 4) is sold",
              (w.get("res") or [{}])[0].get("ok") and w["after"]["tier"] == 4 and (r.get("res") or [{}])[0].get("ok")
              and r["after"]["ws"] == "4,3,3" and r["before"]["wp"] - r["after"]["wp"] == COSTS[3],
              f"BuyWing {json.dumps((w.get('res') or [{}])[0])}, tier {w.get('before', {}).get('tier')} -> {w.get('after', {}).get('tier')}, "
              f"Stardust {w.get('before', {}).get('dust')} -> {w.get('after', {}).get('dust')}; then {r.get('before', {}).get('ws')} -> {r.get('after', {}).get('ws')}")

        # --- an effect switched off and on (total 10: Feather Trail and Flap Burst are unlocked)
        off = act("WorkshopFx", [{"Id": "FeatherTrail", "On": False}], 1.5)
        on = act("WorkshopFx", [{"Id": "FeatherTrail", "On": True}], 1.5)
        rep["toggle"] = {"off": off, "on": on}
        check("switch Feather Trail off and on: saved (WorkshopFxOff) and the own wing drops / regains its trail",
              off.get("after", {}).get("off") == "FeatherTrail" and not off.get("fx", {}).get("WsTrail")
              and on.get("after", {}).get("off") == "" and (on.get("fx", {}).get("WsTrail") or 0) > 0 and (on.get("fx", {}).get("WsBurst") or 0) > 0,
              f"off: attr '{off.get('after', {}).get('off')}' wing {json.dumps(off.get('fx'))}; on: attr '{on.get('after', {}).get('off')}' wing {json.dumps(on.get('fx'))}")

        # --- Flap Burst's sound on training feathers, then a flight with Glide 3 (0.75 s)
        tr2 = grab("TRAIN", run(TRAIN.replace("__SECS__", "6")))
        rep["train_fx"] = tr2
        check("Flap Burst sound on the own training feathers (2D, quiet)", has(tr2, "FxFlapBurst"),
              "; ".join(x for x in tr2.get("sfx", []) if "Fx" in x)[:400] or "none")
        lagged = settle()
        f = grab("FLY", run(FLY.replace("__GLIDE__", "true")))
        f["lag"] = lagged
        rep["fly_t4"] = f
        print("home", home(), flush=True)
        fly_checks("flight tier 4, Glide 3", f, 3)
        check("take-off sounds: Flap Burst puff and Feather Trail swish (2D)", has(f, "FxFlapBurst") and has(f, "FxFeatherTrail"),
              "; ".join(x for x in f.get("sfx", []) if " Fx" in x)[:400] or "none")

        # --- tier 12, all 36 levels: Wing Aura (18) and Mythic Plumage (36) sound as they come on
        run("game:GetService('ServerStorage'):SetAttribute('TestWing', '12:400000000') return 1", "Server")
        time.sleep(3)
        if not idle():
            print("a scene still played after 45 s: the effect checks below may miss", flush=True)
        lv = levels(grab("ACT", run(ACT.replace("__ACTION__", "None").replace("__PAYLOADS__", "{}").replace("__AFTER__", "0"))).get("after", {}))
        buys = [{"Stat": s} for s, n in zip(("WingSize", "TopSpeed", "Glide"), lv) for _ in range(12 - n)]
        r = act("WorkshopBuy", buys, 2.0)
        rep["to_36"] = r
        check("tier 12: all 36 levels bought (12,12,12)", r.get("after", {}).get("ws") == "12,12,12" and all(x.get("ok") for x in r.get("res", [])),
              f"{r.get('before', {}).get('ws')} -> {r.get('after', {}).get('ws')} in {len(buys)} buys, wing {json.dumps(r.get('fx'))}")
        check("Wing Aura and Mythic Plumage sound as they come on (2D)", has(r, "FxWingAura") and has(r, "FxMythicPlumage"),
              "; ".join(x for x in r.get("sfx", []) if " Fx" in x)[:400] or "none")
        off = act("WorkshopFx", [{"Id": "WingAura", "On": False}, {"Id": "MythicPlumage", "On": False}], 1.2)
        on = act("WorkshopFx", [{"Id": "WingAura", "On": True}, {"Id": "MythicPlumage", "On": True}], 1.5)
        rep["toggle_t12"] = {"off": off, "on": on}
        check("switching Wing Aura and Mythic Plumage back on plays their sounds; off plays none",
              not has(off, "FxWingAura") and has(on, "FxWingAura") and has(on, "FxMythicPlumage"),
              f"off: {sfx_keys(off)}; on: " + "; ".join(x for x in on.get("sfx", []) if " Fx" in x))

        # --- the Workshop in front of the own pen grows with the upgrades: 36 levels at tier 12 show its Maxed look only
        sd = grab("STAND", run(STAND))
        rep["stand"] = sd
        check("the own Workshop shows its Maxed look (36 levels)", sd.get("shown") == ["WorkshopMaxed"], json.dumps(sd))
        # --- review M5: three presses of a switch in one frame send one request
        run(LP + "p:SetAttribute('QAOpenScreen', 'Workshop') return 1")
        time.sleep(2.5)
        bu = grab("BURST", run(BURST.replace("__ID__", "WingAura")))
        rep["burst"] = bu
        check("an effect switch pressed 3 times before the answer sends one request (one reply, switched once)",
              (bu.get("presses") or 0) >= 2 and bu.get("replies") == 1 and bu.get("off0") == "" and bu.get("off1") == "WingAura", json.dumps(bu))
        run(LP + "p:SetAttribute('QAOpenScreen', '') return 1")
        act("WorkshopFx", [{"Id": "WingAura", "On": True}], 1.0)
        # --- review M6: tier 4 worn with all 36 levels: the strip and the cards point at equipping tier 12
        e4 = act("EquipWing", [{"Tier": 4}], 1.5)
        run(LP + "p:SetAttribute('QAOpenScreen', 'Workshop') return 1")
        time.sleep(2.5)
        sp = grab("STRIP", run(STRIP))
        run(LP + "p:SetAttribute('QAOpenScreen', '') return 1")
        e12 = act("EquipWing", [{"Tier": 12}], 1.5)
        rep["equip_low"] = {"strip": sp, "tier4": e4.get("after", {}).get("tier"), "tier12": e12.get("after", {}).get("tier")}
        check("tier 4 worn with 36 levels: the strip and the cards read Equip Tier 12 (tier 12 worn again after)",
              sp.get("more") == "Equip Tier 12" and sp.get("button") == "Equip Tier 12" and e4.get("after", {}).get("tier") == 4
              and e12.get("after", {}).get("tier") == 12, json.dumps(rep["equip_low"]))

        # --- a tier 12 flight (it reaches the corridor's end before its stamina runs out, so no glide): Halo Wake at the
        # Star Rings, and the server's budget carries Glide 12 (3 s)
        lagged = settle()
        f = grab("FLY", run(FLY.replace("__GLIDE__", "false")))
        f["lag"] = lagged
        rep["fly_t12"] = f
        print("home", home(), flush=True)
        check("flight tier 12: the budget carries Glide 12 (3 s), the landing is paid with no reject",
              (f.get("conf") or {}).get("glide") == 3 and f.get("runs") == 1 and f.get("finalS") and not f.get("reject") and f.get("shadow") == 0,
              f"conf {json.dumps(f.get('conf'))}, paid {f.get('finalS')}, reject {f.get('reject')}, shadow +{f.get('shadow')}, "
              f"server lag probes before it {f.get('lag')} s")
        check("Halo Wake shimmer tail at the Star Rings (2D)", has(f, "FxHaloWake"),
              f"pickups {f.get('pickups')}; " + "; ".join(x for x in f.get("sfx", []) if "HaloWake" in x or "RingChime" in x)[:400])
        rep["errors"] = errors()
        check("solo session: no script errors", not rep["errors"]["Server"] and not rep["errors"]["Client"], json.dumps(rep["errors"])[:600])
    finally:
        try:
            run("game:GetService('ServerStorage'):SetAttribute('TestWing', '') return 1", "Server")
        except Exception:
            pass
        print("stop", studio.call("start_stop_play", {"is_start": False})[-30:], flush=True)


def test_studios():
    r = subprocess.run([sys.executable, str(studio.LIVE), "list_roblox_studios", "{}"], capture_output=True, text=True,
                       encoding="utf-8", timeout=60).stdout or ""
    try:
        return [s["id"] for s in json.loads(r[r.find("{"):])["studios"] if s.get("name") is None]
    except Exception:
        return []


def duo():
    if studio.playing():
        raise SystemExit("Studio is already in Play: stop it first (someone may be playtesting)")
    result = {}
    th = threading.Thread(target=lambda: result.update(out=studio.run(
        'return game:GetService("StudioTestService"):ExecuteMultiplayerTestAsync(2, "Workshop")', "Edit")), daemon=True)
    server, clients = None, {}
    try:
        # both test players load the old save too (a fresh profile would fly the first-session intro)
        run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(OLD))}) return 1", "Edit")
        th.start()
        t0 = time.time()
        while time.time() - t0 < 150 and (server is None or len(clients) < 2):
            for sid in test_studios():
                if sid == server or sid in clients.values():
                    continue
                # a test client answers datamodel "Client", the test server only "Server"
                code = ("local p = game:GetService('Players').LocalPlayer if not p then return 'ROLE server' end "
                        "return 'ROLE ' .. tostring(p:GetAttribute('DataLoaded')) .. ' ' .. p.Name")
                role = run(code, "Client", sid, 40)
                if "ROLE" not in role:
                    role = run(code, "Server", sid, 40)
                m = re.search(r"ROLE (\S+)(?: (\S+))?", role)
                if m and m.group(1) == "server":
                    server = sid
                elif m and m.group(1) == "true":
                    clients[m.group(2)] = sid
            time.sleep(3)
        if server is None or len(clients) < 2:
            check("duo: two clients loaded", False, f"server {server}, clients {len(clients)}")
            return
        first = re.search(r"FIRST (\S+)", run("return 'FIRST ' .. game:GetService('Players'):GetPlayers()[1].Name", "Server", server))
        a = clients[first.group(1)]  # TestWing gives the first player
        b = [sid for n, sid in clients.items() if sid != a][0]
        run("game:GetService('ServerStorage'):SetAttribute('TestWing', '12:400000000') return 1", "Server", server)
        time.sleep(4)
        r = act("WorkshopBuy", [{"Stat": s} for s in ("WingSize", "TopSpeed", "Glide") for _ in range(12)], 2.0, a)
        rep["duo_buy"] = {k: r.get(k) for k in ("before", "after", "fx")}
        check("duo: the first player buys all 36 levels on tier 12", r.get("after", {}).get("ws") == "12,12,12",
              f"{r.get('before', {}).get('ws')} -> {r.get('after', {}).get('ws')}, own wing {json.dumps(r.get('fx'))}")
        # the second player stands beside the pad, 12 studs off the first's launch line
        seen = LP + SFX + """
local other
for _, pl in game:GetService('Players'):GetPlayers() do if pl ~= p then other = pl end end
p.Character:PivotTo(CFrame.new(require(RS.Config.WorldConfig).Hub.LaunchPad + Vector3.new(12, 4, 6)))
watch(__SECS__)
return 'SEEN ' .. Http:JSONEncode({ other = fxCount(other), own = fxCount(p), otherWs = other:GetAttribute('Workshop'), otherOff = other:GetAttribute('WorkshopFxOff'), sfx = SFX.out })
"""
        s = grab("SEEN", run(seen.replace("__SECS__", "2"), "Client", b))
        rep["duo_seen"] = s
        o = s.get("other", {})
        check("duo: the second client draws the first's five effects (and none on its own wings)",
              all(o.get(k) for k in ("WsTrail", "WsBurst", "WsAuraWide", "WsHaloRing", "WsPlumage")) and not s.get("own"),
              f"first's wing on the second client {json.dumps(o)}, own {json.dumps(s.get('own'))}")
        # an effect switched off and on by the first; the second watches (and hears Wing Aura come back, 3D)
        act("WorkshopFx", [{"Id": "WingAura", "On": False}], 0.2, a)
        s_off = grab("SEEN", run(seen.replace("__SECS__", "1.5"), "Client", b))
        th2 = threading.Thread(target=lambda: result.update(on=act("WorkshopFx", [{"Id": "WingAura", "On": True}], 0.2, a)))
        th2.start()
        s_on = grab("SEEN", run(seen.replace("__SECS__", "6"), "Client", b))
        th2.join(60)
        rep["duo_toggle"] = {"off": s_off, "on": s_on}
        check("duo: the first switches Wing Aura off and on; the second client's view follows",
              s_off.get("otherOff") == "WingAura" and not s_off.get("other", {}).get("WsAuraWide") and s_on.get("other", {}).get("WsAuraWide"),
              f"off: attr '{s_off.get('otherOff')}' aura {s_off.get('other', {}).get('WsAuraWide')}; on: aura {s_on.get('other', {}).get('WsAuraWide')}; "
              f"sounds on the second: {[x for x in s_on.get('sfx', []) if ' Fx' in x]}")
        # the first trains at their own Workshop; the second stands in the plaza before it. Joint poses do not replicate, so
        # the second client has to lay the first flat on the wind itself (TrainingClient rig.hang)
        th4 = threading.Thread(target=lambda: result.update(train=run(TRAIN.replace("__SECS__", "12"), "Client", a)))
        th4.start()
        time.sleep(6)
        h = grab("FLOAT", run(FLOAT.replace("__SECS__", "5"), "Client", b))
        th4.join(60)
        time.sleep(1.5)
        h_off = grab("FLOAT", run(FLOAT.replace("__SECS__", "1"), "Client", b))
        rep["duo_float"] = {"on": h, "off": h_off}
        check("duo: on the second client the first lies on the wind over their Workshop while training, clear of its posts, and stands on the ground after",
              h.get("training") and h.get("frames", 0) > 0 and h.get("sees") and h.get("touch") == "" and h.get("over", -1) > 0 and h.get("lie", 0) > 45
              and not h_off.get("training") and h_off.get("over", 99) < 0 and h_off.get("lie", 99) < 30,
              f"training: chest {h.get('over')} studs over the posts, touches '{h.get('touch')}', {h.get('lie')} degrees from upright over {h.get('frames')} frames; after: {h_off.get('over')} and {h_off.get('lie')}")
        # the first takes off: the second hears Flap Burst and Feather Trail on the first's wings (3D)
        th3 = threading.Thread(target=lambda: result.update(fly=run(LP + "local pad = require(RS.Config.WorldConfig).Hub.LaunchPad "
                               "p.Character:PivotTo(CFrame.new(pad + Vector3.new(0, 4, 0))) task.wait(1.5) p:SetAttribute('AutoTest', nil) "
                               "task.wait(0.1) p:SetAttribute('AutoTest', '1:Perfect') return 'flying'", "Client", a)))
        th3.start()
        s_fly = grab("SEEN", run(seen.replace("__SECS__", "14"), "Client", b))
        th3.join(60)
        rep["duo_takeoff"] = s_fly
        check("duo: the first's take-off sounds on the second client in 3D (Flap Burst, Feather Trail)",
              has(s_fly, "FxFlapBurst", "3D") and has(s_fly, "FxFeatherTrail", "3D"),
              "; ".join(x for x in s_fly.get("sfx", []) if "3D" in x)[:500] or "none")
        rep["duo_errors"] = {}
        for name, sid in (("server", server), ("first", a), ("second", b)):
            lines = [scrub(x) for x in run(ERRORS, "Server" if sid == server else "Client", sid).splitlines() if x.strip()]
            rep["duo_errors"][name] = [x for x in lines if re.search(r"error|Stack Begin|attempt to", x, re.I)
                                       and "StudioAccessToApisNotAllowed" not in x][-15:]
        check("duo session: no script errors", not any(rep["duo_errors"].values()), json.dumps(rep["duo_errors"])[:600])
    finally:
        end, out = "game:GetService('StudioTestService'):EndTest('workshop_e2e done') return 'ended'", ""
        for sid in ([server] if server else test_studios()):  # never leave the test windows open
            out = run(end, "Server", sid, 40)
            if "ended" in out:
                break
        print("end test", out.strip()[-60:], flush=True)
        if th.ident:
            th.join(90)
        print("multiplayer test returned", str(result.get("out", "still running"))[-80:], flush=True)


def main():
    parts = sys.argv[1:] or ["solo", "duo"]
    try:
        for part, fn in (("solo", solo), ("duo", duo)):
            if part not in parts:
                continue
            for _ in range(30):  # the lock the other Play tools hold (daily_shots.py)
                try:
                    LOCK.mkdir()
                    break
                except FileExistsError:
                    print("lock held, waiting", flush=True)
                    time.sleep(20)
            else:
                sys.exit("qa/.play_lock stayed held")
            try:
                fn()
            finally:
                if clear_seed():  # a seed left in Edit would load into the next Play: keep the lock until it is gone
                    LOCK.rmdir()
                else:
                    print("qa/.play_lock kept: clear ServerStorage TestOldSave in Edit, then remove the lock", flush=True)
    finally:
        (ROOT / "qa" / f"workshop_e2e_{'_'.join(parts)}.json").write_text(scrub(json.dumps(rep, indent=1)), encoding="utf-8")
        bad = [c["check"] for c in rep["checks"] if not c["pass"]]
        print(f"{len(rep['checks']) - len(bad)}/{len(rep['checks'])} PASS" + (f"; FAIL: {bad}" if bad else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
