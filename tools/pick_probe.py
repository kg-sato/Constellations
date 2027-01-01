"""Coordinator only (one Play, ~2 min): a new save flies its intro, lands, and a REAL mouse click (user_mouse_input, the way a
player clicks, not the QARescueTap seam) picks a cloud and another one presses SAVE THIS PET. PASS = the pet was picked, the server
saved it and the player is back in the hub. Prints how long the fall film ran, and what the click hit when it picks nothing.
    python tools/pick_probe.py [cloud 1-3] [device label of ui_sweep.DEVICES, e.g. phone_20x9: the click becomes a touch]
                               [landings=5: a save with so many landings behind it, so the short film]
                               [calm: Reduced Motion, perf: Performance Mode, both with landings=] [film=<mp4>: the pick for 11 s before the click]
                               [keys: the arrow key and Return instead of the click, for the middle one]"""
import json, pathlib, re, shutil, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep

LOCK = studio.ROOT / "qa" / ".play_lock"
SLOT = int(next((a for a in sys.argv[1:] if a.isdigit()), 2))
DEVICE = next((d for d in ui_sweep.DEVICES if d[0] in sys.argv[1:]), None)
BEFORE = int(next((a[9:] for a in sys.argv[1:] if a.startswith("landings=")), 0))
FILM = next((a[5:] for a in sys.argv[1:] if a.startswith("film=")), None)
LP = "local p = game:GetService('Players').LocalPlayer "
LISTEN = LP + """local UIS, GS = game:GetService('UserInputService'), game:GetService('GuiService')
local log = {}
UIS.InputBegan:Connect(function(i, processed)
  if i.UserInputType ~= Enum.UserInputType.MouseButton1 and i.UserInputType ~= Enum.UserInputType.Touch then return end
  local names = {}
  for _, g in p.PlayerGui:GetGuiObjectsAtPosition(i.Position.X, i.Position.Y) do if g.Active or g:IsA('GuiButton') then table.insert(names, g:GetFullName()) end end
  table.insert(log, string.format('%d,%d processed=%s over=[%s]', i.Position.X, i.Position.Y, tostring(processed), table.concat(names, ' ')))
  p:SetAttribute('QAPickLog', table.concat(log, ' ;; '))
end)
game:GetService('ReplicatedStorage'):WaitForChild('Remotes'):WaitForChild('PetDropReveal').OnClientEvent:Connect(function(m)
  if type(m) ~= 'table' or m.Phase ~= 'Result' then return end
  local out = {}
  for i, q in m.Pets do table.insert(out, string.format('%d %s %s%s', i, tostring(q.SpeciesId), tostring(q.Rarity), if q.Saved then ' (saved, revealed)' else '')) end
  p:SetAttribute('QAPickPets', table.concat(out, ', '))
end)
return 'listening'"""
WAIT = LP + """local t = os.clock()
while os.clock() - t < 45 do
  local m = p:GetAttribute('QARevealMarks')
  if type(m) == 'string' and string.find(' ' .. m, ' pick=', 1, true) then break end
  task.wait(0.1)
end
if not string.find(' ' .. tostring(p:GetAttribute('QARevealMarks')), ' pick=', 1, true) then return 'POS none' end
task.wait(0.6)
local f, cam = workspace:FindFirstChild('PickStage'), workspace.CurrentCamera
if not f then return 'POS none' end
local was, still, t1 = cam.CFrame, 0, os.clock() -- the lens looks at one pet after the other first: until it has come to rest
while still < 3 and os.clock() - t1 < 14 do
  task.wait(0.15)
  still = if (cam.CFrame.Position - was.Position).Magnitude < 0.35 and cam.CFrame.LookVector:Dot(was.LookVector) > 0.99995 then still + 1 else 0
  was = cam.CFrame
end
local out = {}
for _, h in f:GetDescendants() do
  if h.Name == 'Hit' and h:IsA('BasePart') then
    local s = h:FindFirstAncestorWhichIsA('Model') local v = cam:WorldToViewportPoint(h.Position)
    table.insert(out, string.format('%s:%d:%d', tostring(h:GetAttribute('Slot') or (s and s:GetAttribute('Slot'))), v.X, v.Y))
  end
end
local U = game:GetService('UserInputService')
return 'POS ' .. table.concat(out, ' ') .. ' | behavior ' .. tostring(U.MouseBehavior) .. ' icon ' .. tostring(U.MouseIconEnabled) .. ' vp ' .. tostring(cam.ViewportSize) .. ' bar ' .. game:GetService('GuiService'):GetGuiInset().Y"""
END = LP + """local t = os.clock()
while os.clock() - t < 80 and p:GetAttribute('ActiveState') ~= 'Hub' do task.wait(0.2) end
return 'END state=' .. tostring(p:GetAttribute('ActiveState')) .. ' pets=' .. tostring(p:GetAttribute('PetCount')) .. ' [the three: ' .. tostring(p:GetAttribute('QAPickPets')) .. '] log=' .. tostring(p:GetAttribute('QAPickLog')) .. ' marks=' .. tostring(p:GetAttribute('QARevealMarks'))"""


def last(code):
    return (studio.run(code, "Client").strip().splitlines() or [""])[-1]


def seed(save):
    """ProfileManager's Studio seam TestOldSave"""
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(save) if save else 'nil'}) return 1", "Edit")


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    try:
        LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: try again later")
    ok = False
    try:
        if BEFORE:
            seed(json.dumps({"Landings": BEFORE, "ClaimedMilestones": {str(z): True for z in range(1, 13)}, "Settings": {"ReducedMotion": "calm" in sys.argv, "LowEffects": "perf" in sys.argv}}))  # a section's first landing plays the long film
        studio.call("start_stop_play", {"is_start": True})
        wide = None
        if DEVICE:
            res = ui_sweep.set_device(*DEVICE[1:4], "Client").strip()[-80:]
            print(res)
            wide = int(re.search(r"(\d+), \d+\s*$", res).group(1))
        last(LISTEN)
        for _ in range(4):  # the intro flight, then the fall film (18 s)
            pos = last(WAIT)
            if pos != "POS none":
                break
        print(pos, flush=True)
        m = re.search(rf"\b{SLOT}:(-?\d+):(-?\d+)", pos)
        if m:
            x, y = int(m.group(1)), int(m.group(2))
            y -= int(re.search(r"bar (\d+)", pos).group(1))  # clicks count from under the top bar, the camera's view from the top
            side = (wide - int(re.search(r"vp (\d+)", pos).group(1))) // 2 if wide else 0  # ... and from the screen's edge, the camera's view from the notch inset
            x += side
            if FILM:
                studio.call("video_capture", {"is_start": True, "datamodel_type": "Client"})
                time.sleep(11)
                v = re.search(r'"video"\s*:\s*"([^"]+)"', studio.call("video_capture", {"is_start": False, "datamodel_type": "Client"}))
                if v:
                    shutil.copyfile(v.group(1).replace("\\\\", "\\"), FILM)
            print(studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [
                {"action": "keyPress", "key_code": "Right"}, {"action": "wait", "wait_time_ms": 400}, {"action": "keyPress", "key_code": "Return"}]})[-160:] if "keys" in sys.argv else studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                {"action": "moveTo", "x": x, "y": y}, {"action": "wait", "wait_time_ms": 200},
                {"action": "mouseButtonClick", "mouse_button": "left"}]})[-160:], flush=True)
            time.sleep(0.8)
            b = re.search(r"AT (-?\d+) (-?\d+)", last(LP + "local b = p.PlayerGui.RescueUI:FindFirstChild('SavePet', true) local m = b and b.AbsolutePosition + b.AbsoluteSize / 2 return b and string.format('AT %d %d', m.X, m.Y) or 'no button'"))
            if "keys" in sys.argv:
                studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": "Return"}]})
            elif b:
                studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [{"action": "moveTo", "x": int(b[1]) + side, "y": int(b[2])}, {"action": "wait", "wait_time_ms": 200}, {"action": "mouseButtonClick", "mouse_button": "left"}]})
            print("the green button:", b and b[0], flush=True)
            end = last(END)
            print(end)
            film = re.search(r"film=([\d.]+) pick=([\d.]+)", end)
            print("the fall film:", f"{float(film[2]) - float(film[1]):.2f} s" if film else "no marks", flush=True)
            ok = f"picked{SLOT}" in end and "state=Hub" in end and "state=Hub pets=0" not in end
        con = studio.call("get_console_output", {})
        L = [re.sub(r"\S+ \(\d+\) ", "P ", x)[:300] for x in con.splitlines() if "TeamCreate" not in x and "DataStore" not in x]
        print("\n".join(x for i, x in enumerate(L) if re.search(r"rror|attempt|Stack|WakeReveal|rejected", " ".join(L[max(i - 1, 0):i + 2]))))  # a trace with its message and its first line
    finally:
        if DEVICE:
            studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
        studio.call("start_stop_play", {"is_start": False})
        if BEFORE:
            time.sleep(2)
            seed(None)
        LOCK.rmdir()
    print("PASS" if ok else "FAIL", f"a real click picks cloud {SLOT}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
