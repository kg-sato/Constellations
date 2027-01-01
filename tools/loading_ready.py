"""Is the world really there when the loading screen's clouds open (owner, 2027-01-01: "Make sure that the loading screen actually uses that time to load
things too. First boot had issues becauee after the loading screen the whole map was dark and there was no audio")? Starts Play, holds back what is asked
for on the client as a slow phone would, and says at the moment the clouds open what is there: the sky's six faces, the map round him, the music, the
common sounds, the pictures. Pictures of the way out in qa/loading_ready/. Starts and stops Play itself, a minute and a half at most.
    python tools/studio_lock.py <name> -- python tools/loading_ready.py [save | first] [pc_16x9 | phone_20x9] [sky=<s>] [music=<s>] [busy=<ms>]
sky / music = that many seconds after the start the sky's pictures / the music come, where they ask for something that never loads before. For the
sky the open place asks for it too while Play starts (an engine that has had a sky keeps it until the next one is there); it gets its own back at once. busy = a machine that needs that many ms more for every frame."""
import os, pathlib, re, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
ARGS = sys.argv[1:]
FIRST = "first" in ARGS
WHERE = next((a for a in ARGS if a.startswith(("pc", "phone"))), "pc_16x9")
LATE = {k: float(v) for k, v in (a.split("=") for a in ARGS if "=" in a)}
sys.argv = [sys.argv[0], "qa/loading_ready"]
import studio, ui_sweep  # noqa: E402
import cine_clip as C  # noqa: E402

OUT = ROOT / "qa" / "loading_ready"
TAG = "_".join([WHERE, "first" if FIRST else "save"] + [f"{k}{v:g}" for k, v in LATE.items()])
NEVER = "rbxassetid://99999999999999"
WATCH = """local p = game:GetService('Players').LocalPlayer
if p:GetAttribute('QAReady') then return 'watching' end
p:SetAttribute('QAReady', '')
local L, CP, SS = game:GetService('Lighting'), game:GetService('ContentProvider'), game:GetService('SoundService')
local FACES = { 'SkyboxBk', 'SkyboxDn', 'SkyboxFt', 'SkyboxLf', 'SkyboxRt', 'SkyboxUp' }
local LATE = { sky = %s, music = %s, busy = %s }
local t0, real = os.clock(), {}
local function holdBack(o, k, late)
  if os.clock() - t0 < late then
    local own = o:GetAttribute('Own_' .. k)
    if own then real[o] = real[o] or {} real[o][k] = own o:SetAttribute('Own_' .. k, nil) end
    local never = if k == 'SoundId' then '%s8' else '%s' -- (two: what failed as a sound counts as fetched)
    if o[k] ~= never then real[o] = real[o] or {} real[o][k] = o[k] o[k] = never end
  elseif real[o] and real[o][k] then o[k] = real[o][k] real[o][k] = nil end
end
local function songs() local l = {} for _, s in SS:GetDescendants() do if s:IsA('Sound') and s.SoundGroup and s.SoundGroup.Name == 'Music' then table.insert(l, s) end end
  for _, s in workspace:GetDescendants() do if s:IsA('Sound') and s.SoundGroup and s.SoundGroup.Name == 'Music' then table.insert(l, s) end end return l end
local function now()
  local sky, n = L:FindFirstChildOfClass('Sky'), 0
  for _, f in FACES do if sky and CP:GetAssetFetchStatus(sky[f]) == Enum.AssetFetchStatus.Success then n += 1 end end
  local song = 'silent'
  for _, s in songs() do if s.IsPlaying and s.IsLoaded and s.Volume > 0.01 and s.TimePosition > 0 then song = string.format('%%s %%.2f at %%.1f', s.Name, s.Volume, s.TimePosition) end end
  for _, s in SS:GetDescendants() do if song == 'silent' and s:IsA('Sound') and s.IsPlaying and s.PlaybackLoudness > 3 then song = string.format('%%s %%.2f', s.Name, s.Volume) end end
  local hub = workspace:FindFirstChild('HubIsland')
  return string.format('%%s sky %%d/6, music %%s, sounds %%s, hub parts %%d, asked for %%d, clock %%.1f, film %%s', string.sub(sky.SkyboxBk, -5) .. '#' .. #L:GetChildren(), n, song, tostring(p:GetAttribute('AudioReady')), hub and #hub:GetDescendants() or 0, CP.RequestQueueSize, L.ClockTime, tostring(p:GetAttribute('FilmName')))
end
if LATE.busy > 0 then game:GetService('RunService').Heartbeat:Connect(function() local a = os.clock() while os.clock() - a < LATE.busy / 1000 do end end) end
task.spawn(function()
  local out, last, cam = {}, '', nil
  local function say(what) table.insert(out, string.format('%%.1f s %%s: %%s', os.clock() - t0, what, now())) p:SetAttribute('QAReady', table.concat(out, ' | ')) end
  local seen = {}
  while os.clock() - t0 < 80 do
    local sky = L:FindFirstChildOfClass('Sky')
    if sky and LATE.sky > 0 then for _, f in FACES do holdBack(sky, f, LATE.sky) end end
    if LATE.music > 0 then for _, s in songs() do holdBack(s, 'SoundId', LATE.music) end end
    local g = p.PlayerGui:FindFirstChild('LoadingScreen')
    for what, is in { ['the skies tried on'] = p:GetAttribute('SkiesReady') == true, ['the save'] = p:GetAttribute('DataLoaded') == true, ['the scripts'] = p:GetAttribute('ClientModules') ~= nil, ['LOADED'] = p:GetAttribute('LoadingReady') == true,
      ['the clouds are shut'] = p:GetAttribute('LoadingReady') == true and not (g and g:FindFirstChild('Root')), ['OPEN'] = p:GetAttribute('LoadingReady') == true and g == nil } do
      if is and not seen[what] then seen[what] = true say(what) if what == 'OPEN' then for _, s in { 1, 3, 8 } do task.delay(s, say, 'open + ' .. s) end end end
    end
    task.wait()
  end
end)
return 'watching'""" % (LATE.get("sky", 0), LATE.get("music", 0), LATE.get("busy", 0), NEVER, NEVER)


# the editor's own sky, kept and given back
SKY = """local s, L = game:GetService('Lighting'):FindFirstChildOfClass('Sky'), { 'SkyboxBk', 'SkyboxDn', 'SkyboxFt', 'SkyboxLf', 'SkyboxRt', 'SkyboxUp' }
for _, f in L do local own = s:GetAttribute('Own_' .. f) %s end return 'sky'"""
HIDE = SKY % f"if not own then s:SetAttribute('Own_' .. f, s[f]) s[f] = '{NEVER}' end"
BACK = SKY % "if own then s[f] = own s:SetAttribute('Own_' .. f, nil) end"


def said():
    return C.last("return '<<' .. tostring(game:GetService('Players').LocalPlayer:GetAttribute('QAReady')) .. '>>'").split("<<")[-1].split(">>")[0].split(" | ")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if studio.playing():
        sys.exit("Studio is in Play: stop it first")
    for f in OUT.glob(TAG + "_*.png"):
        f.unlink()
    rows = []
    try:
        if not FIRST:
            C.seed(True)
        if LATE.get("sky"):
            studio.run(HIDE, "Edit")
        studio.call("start_stop_play", {"is_start": True})
        for _ in range(40):
            if "watching" in studio.run(WATCH, "Client"):
                break
            time.sleep(0.2)
        studio.run(BACK, "Edit")
        if WHERE != "pc_16x9":
            dev = {d[0]: d for d in ui_sweep.DEVICES}[WHERE]
            ui_sweep.set_device(dev[1], dev[2], dev[3], "Client")
        t0, n = time.time(), 0
        while time.time() - t0 < 75:
            rows = said()
            if "LOADED" in "".join(rows):
                os.environ["STUDIO_SHOT"] = str(OUT / f"{TAG}_{n:02d}.png")
                studio.call("screen_capture", {"capture_id": f"lr{n}", "datamodel_type": "Client"})
                n += 1
            elif n == 0 and time.time() - t0 > 4:
                os.environ["STUDIO_SHOT"] = str(OUT / f"{TAG}_bar{int(time.time() - t0):02d}.png")
                studio.call("screen_capture", {"capture_id": "lrb", "datamodel_type": "Client"})
            if any("open + 8" in r for r in rows):
                break
            time.sleep(0.05)
        print("\n".join(rows))
        print("the parts:", C.last("return tostring(game:GetService('Players').LocalPlayer:GetAttribute('QALoadParts'))"))
        errors = C.last("local n = {} for _, m in game:GetService('LogService'):GetLogHistory() do if m.messageType == Enum.MessageType.MessageError or m.message:find('LoadingScreen') then table.insert(n, string.sub(m.message, 1, 160)) end end return 'ERRORS ' .. #n .. ' ' .. table.concat(n, ' | ')")
        print(errors[-600:])
    finally:
        studio.call("start_stop_play", {"is_start": False})
        studio.run(BACK, "Edit")
        C.seed(False)
    row = next((r for r in rows if " OPEN: " in r), "")
    ok = bool(re.search(r"sky 6/6", row)) and "silent" not in row and row != ""
    print("LOADING", "PASS" if ok else "FAIL", TAG, row)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
