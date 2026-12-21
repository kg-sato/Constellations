"""Coordinator only (one Play, ~70 s): a new save flies its intro, lands, and a REAL mouse click (user_mouse_input, the way a
player clicks, not the QARescueTap seam) picks a cloud. PASS = the click picked the pet, the server saved it and the player
is back in the hub. Prints what the click hit when it does not.
    python tools/pick_probe.py [cloud 1-3] [device label of ui_sweep.DEVICES, e.g. phone_20x9: the click becomes a touch]"""
import json, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep

LOCK = studio.ROOT / "qa" / ".play_lock"
SLOT = int(sys.argv[1]) if len(sys.argv) > 1 else 2
DEVICE = next((d for d in ui_sweep.DEVICES if d[0] == (sys.argv[2] if len(sys.argv) > 2 else "")), None)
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
return 'listening'"""
WAIT = LP + """local t = os.clock()
while os.clock() - t < 45 do
  local m = p:GetAttribute('QARevealMarks')
  if type(m) == 'string' and string.find(' ' .. m, ' pick=', 1, true) then break end
  task.wait(0.1)
end
task.wait(0.6)
local f, cam = workspace:FindFirstChild('RescueStormClouds'), workspace.CurrentCamera
if not f then return 'POS none' end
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
while os.clock() - t < 25 and p:GetAttribute('ActiveState') ~= 'Hub' do task.wait(0.2) end
return 'END state=' .. tostring(p:GetAttribute('ActiveState')) .. ' pets=' .. tostring(p:GetAttribute('PetCount')) .. ' log=' .. tostring(p:GetAttribute('QAPickLog')) .. ' marks=' .. tostring(p:GetAttribute('QARevealMarks'))"""


def last(code):
    return (studio.run(code, "Client").strip().splitlines() or [""])[-1]


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    try:
        LOCK.mkdir()
    except FileExistsError:
        sys.exit("qa/.play_lock is held by another worker: try again later")
    ok = False
    try:
        studio.call("start_stop_play", {"is_start": True})
        wide = None
        if DEVICE:
            res = ui_sweep.set_device(*DEVICE[1:4], "Client").strip()[-80:]
            print(res)
            wide = int(re.search(r"(\d+), \d+\s*$", res).group(1))
        last(LISTEN)
        pos = last(WAIT)
        print(pos, flush=True)
        m = re.search(rf"\b{SLOT}:(-?\d+):(-?\d+)", pos)
        if m:
            x, y = int(m.group(1)), int(m.group(2))
            y -= int(re.search(r"bar (\d+)", pos).group(1))  # clicks count from under the top bar, the camera's view from the top
            if wide:  # ... and from the screen's edge, the camera's view from the notch inset
                x += (wide - int(re.search(r"vp (\d+)", pos).group(1))) // 2
            print(studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
                {"action": "moveTo", "x": x, "y": y}, {"action": "wait", "wait_time_ms": 200},
                {"action": "mouseButtonClick", "mouse_button": "left"}]})[-160:], flush=True)
            end = last(END)
            print(end)
            ok = f"picked{SLOT}" in end and "state=Hub" in end and "state=Hub pets=0" not in end
        con = studio.call("get_console_output", {})
        print("\n".join(re.sub(r"\S+ \(\d+\) ", "P ", x)[:300] for x in con.splitlines() if re.search(r"rror|attempt|Stack|WakeReveal|rejected", x) and "TeamCreate" not in x and "DataStore" not in x))
    finally:
        if DEVICE:
            studio.run("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1", "Client")
        studio.call("start_stop_play", {"is_start": False})
        LOCK.rmdir()
    print("PASS" if ok else "FAIL", f"a real click picks cloud {SLOT}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
