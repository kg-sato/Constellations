"""Coordinator only (starts and stops Play). Day 3 Launchpad auto-scene probe: walk onto the pad, check the glide /
lock / camera / HUD, change power, Step Off, check the 1.5 s re-entry cooldown. Captures + report.json in qa/day3_pad/.
On a seasoned save: a new player's intro flight would fly him off the pad.
    python tools/pad_probe.py"""
import sys, time, os, json, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ship, studio
OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "day3_pad"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
SCRUB = lambda s: re.sub(r"Players\.[^.\s\"]+\.", "Players.Player1.", s)
STATE = LP + """local c = p.Character local h = c and c:FindFirstChildOfClass('Humanoid') local r = c and c:FindFirstChild('HumanoidRootPart')
local hud = p.PlayerGui:FindFirstChild('HUD') local lu = p.PlayerGui:FindFirstChild('LaunchUI')
local cam = workspace.CurrentCamera
return string.format('fs=%s power=%s walk=%s jump=%s pos=%s cam=%s fov=%.1f hudOn=%s timing=%s card=%s',
 tostring(p:GetAttribute('ActiveState')), lu and lu:FindFirstChild('PowerCard') and lu.PowerCard.Body.Value.Text or '', tostring(h and h.WalkSpeed), tostring(h and (h.UseJumpPower and h.JumpPower or h.JumpHeight)),
 tostring(r and r.Position), tostring(cam.CFrame.Position), cam.FieldOfView, tostring(hud and hud.Enabled),
 tostring(lu and lu:FindFirstChild('Timing', true) and lu:FindFirstChild('Timing', true).Visible), tostring(lu and lu:FindFirstChild('PowerCard', true) and lu:FindFirstChild('PowerCard', true).Visible))"""
def state(tag):
    s = studio.run(STATE, "Client").splitlines()[-1]
    rep[tag] = s
    print(tag, s)
def click(rel):
    pg = "game.Players." + studio.run("return game:GetService('Players').LocalPlayer.Name", "Client").strip().splitlines()[-1] + ".PlayerGui."
    return studio.call("user_mouse_input", {"datamodel_type": "Client", "actions": [
        {"action": "mouseButtonClick", "mouse_button": "left", "instance_path": pg + rel}]})
def key(k):
    return studio.call("user_keyboard_input", {"datamodel_type": "Client", "actions": [{"action": "keyPress", "key_code": k}]})
def shot(n):
    os.environ["STUDIO_SHOT"] = str(OUT / f"{n}.png")
    studio.call("screen_capture", {"capture_id": n})
rep = {}
studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(ship.SEASONED)}) return 1", "Edit")
print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
            break
        time.sleep(2)
    time.sleep(2)
    state("hub")
    studio.run(LP + "p.Character:PivotTo(CFrame.new(6, 7, -62)) return 1", "Client")
    time.sleep(0.15)
    shot("enter_0.15s")
    time.sleep(0.8)
    state("scene")
    shot("scene_power_default")
    print("click slider", click("LaunchUI.PowerCard.Body.SliderHit")[-120:])
    time.sleep(0.7)
    state("power_mid")
    shot("scene_power_mid")
    print("click max", click("LaunchUI.PowerCard.Body.MaxHolder.Max")[-120:])
    time.sleep(0.7)
    state("power100")
    shot("scene_power_100")
    print("click X", click("LaunchUI.PowerCard.Body.CloseHolder.Close")[-120:])
    time.sleep(0.5)
    state("stepped_off_0.5s")
    shot("stepped_off")
    time.sleep(1.4)
    state("after_cooldown_1.9s")
    print("key X", key("X")[-200:])
    time.sleep(0.3)
    studio.run(LP + "p.Character:PivotTo(CFrame.new(40, 7, -10)) return 1", "Client")
    time.sleep(0.5)
    state("walked_away")
    con = studio.call("get_console_output", {})
    lines = [SCRUB(x) for x in con.splitlines()]
    rep["errors"] = [x for x in lines if re.search(r"error|Error|Stack Begin|attempt to|failed", x) and "TeamCreate" not in x and "No asset content representation" not in x][-20:]
    print("errors", len(rep["errors"]), rep["errors"][:8])
finally:
    (OUT / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
    studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")
