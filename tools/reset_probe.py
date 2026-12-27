"""One Play: the character is reset (health 0, what Roblox's own menu does) in every state of the game, and once it falls off the
island. Within 14 s the player must stand in the hub with the game's own camera, legs that walk, touch controls and buttons; no
film, bar or cloud may be left, and the next launch by a real click must fly. The console must stay clean on both sides.
    python tools/studio_lock.py <name> -- python tools/reset_probe.py [state ...]     (states: the keys of CASES)"""
import json, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, studio_win, frost_e2e as F, workshop_e2e as W, warp_ship_e2e as S  # noqa: E401, E402

OUT = F.OUT = studio.ROOT / "qa" / "reset_probe"
client, attr, wait, check = F.client, F.attr, F.wait, W.check
KILL = "p.Character:FindFirstChildOfClass('Humanoid').Health = 0 return 1"
PAD = "p.Character:PivotTo(CFrame.new(require(RS.Config.WorldConfig).Hub.LaunchPad + Vector3.new(0, 4, 0))) return 1"
TRAIN = ("local s = require(RS.Config.WorldConfig).TrainSpot(p:GetAttribute('AssignedPlotIndex')) p.Character:PivotTo(s * CFrame.new(0, 3.4, -20)) task.wait(1.5) "
         "p.Character:PivotTo(s + Vector3.new(0, 3.4, 0)) task.wait(4) if p:GetAttribute('Training') ~= true then RS.Remotes.HubAction:FireServer('Train', { On = true }) end return 1")
# stepping in starts it; Studio's server sees a moved avatar late and may refuse the first time (tunnel_shots.enter)
STATE = """
local h = p.Character and p.Character:FindFirstChildOfClass('Humanoid')
local root = h and h.RootPart
local cam = workspace.CurrentCamera
local gui = p.PlayerGui
local hud, cover = gui:FindFirstChild('HUD'), {}
for _, g in gui:GetDescendants() do
	if g:IsA('GuiObject') and g.Visible and g.AbsoluteSize.X > 0.95 * cam.ViewportSize.X and g.AbsoluteSize.Y > 0.9 * cam.ViewportSize.Y and g.BackgroundTransparency < 0.5 then
		local sg = g:FindFirstAncestorOfClass('ScreenGui')
		local shown, up = sg ~= nil and sg.Enabled, g.Parent
		while shown and up and up:IsA('GuiObject') do shown = up.Visible up = up.Parent end
		if shown then table.insert(cover, sg.Name .. '.' .. g.Name) end
	end
end
return 'STATE ' .. Http:JSONEncode({ State = p:GetAttribute('ActiveState'), Cam = cam.CameraType.Name, Health = h and h.Health or 0, Walk = h and h.WalkSpeed or 0,
	Lies = h ~= nil and h.PlatformStand, Anchored = root ~= nil and root.Anchored, Y = root and math.floor(root.Position.Y) or -999, Touch = game:GetService('GuiService').TouchControlsEnabled,
	Hud = hud ~= nil and hud.Enabled, Train = p:GetAttribute('Training') == true, Cine = p:GetAttribute('CineState') or '', Film = p:GetAttribute('FilmName') or '', Cover = cover,
	Wings = p.Character ~= nil and p.Character:FindFirstChild('ConstellationWings') ~= nil,
	Far = root and math.floor((cam.CFrame.Position - root.Position).Magnitude) or -1 })"""


def launch():
    client("p:SetAttribute('AutoTest', nil) " + PAD)
    time.sleep(1.6)
    at = F.press(".launch ")
    return wait("p:GetAttribute('ActiveState') == 'Flying'", 8), at


def aim():
    client(PAD)
    time.sleep(1.5)


def flying(after):
    ok, at = launch()
    check(f"launch before the reset ({after} s)", ok, at[-80:])
    time.sleep(after)


def until(cond, seconds):
    flying(1)
    check(f"reached {cond}", wait(cond, seconds), attr("ActiveState"))


def training():
    client(TRAIN)
    check("training began", wait("p:GetAttribute('Training') == true", 8), "")
    time.sleep(2.5)


def wings():
    client("p.Character:PivotTo(CFrame.new(require(RS.Config.WorldConfig).Hub.WingShop + Vector3.new(0, 4, 8))) task.wait(1) RS.Remotes.HubAction:FireServer('BuyWing', { Tier = 15 }) return 1")
    check("the wings were bought", wait("p:GetAttribute('WingTier') == 15", 5), attr("WingTier"))
    time.sleep(3)


def island():
    client("p.Character:PivotTo(CFrame.new(0, -40, 260)) return 1")


CASES = {
    "hub": lambda: None,
    "aim": aim,
    "takeoff": lambda: flying(0.2),
    "flying": lambda: flying(6.5),
    "fall": lambda: (until("p:GetAttribute('ActiveState') == 'Landing'", 60), time.sleep(1.2)),
    "pick": lambda: (until("p:GetAttribute('ActiveState') == 'Landing'", 60), time.sleep(7)),
    "training": training,
    "wings": wings,
    "tree": lambda: (F.screen("SkyTree"), time.sleep(1.2)),
    "shop": lambda: (F.screen("Shop"), time.sleep(1.2)),
    "island": island,
}


def state():
    r = client(STATE)
    return json.loads(r.split("STATE ", 1)[1]) if "STATE " in r else {"raw": r[-200:]}


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    OUT.mkdir(parents=True, exist_ok=True)
    save = dict(S.SAVE, Stardust=9e16)
    names = [a for a in sys.argv[1:] if a in CASES] or list(CASES)
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(save))}) return 1", "Edit")
        studio.call("start_stop_play", {"is_start": True})
        wait("p:GetAttribute('DataLoaded') == true and p:GetAttribute('ActiveState') == 'Hub'", 60)
        studio_win.run("wake")
        time.sleep(10)
        any(W.idle() for _ in range(4))
        for name in names:
            CASES[name]()
            before = state()
            F.shot(name + "_before")
            if name != "island":
                client(KILL)
            if name in ("tree", "shop"):  # a window he has open stays open over the reset; he closes it
                time.sleep(6)
                F.screen("")
            t0 = time.time()
            good = {}
            while time.time() - t0 < 14:
                time.sleep(1)
                good = state()
                if (time.time() - t0 > 5 and good.get("State") == "Hub" and good.get("Cam") == "Custom" and good.get("Health", 0) > 0 and good.get("Walk", 0) > 0 and good.get("Y", -999) > -20 and good.get("Wings")
                        and good.get("Hud") and good.get("Touch") and not good.get("Cover")):
                    break
            F.shot(name + "_after")
            ok = (good.get("State") == "Hub" and good.get("Cam") == "Custom" and good.get("Health", 0) > 0 and good.get("Walk", 0) > 8 and not good.get("Lies") and not good.get("Anchored")
                  and good.get("Y", -999) > -20 and good.get("Wings") and good.get("Touch") and good.get("Hud") and not good.get("Train") and not good.get("Cover") and good.get("Far", 999) < 60)
            check(f"{name}: he is back in the hub after {time.time() - t0:.0f} s", ok, f"before {before.get('State')} {before.get('Cam')} {before.get('Cine')} {before.get('Film')}; after {json.dumps(good)}")
            F.screen("")
            any(W.idle() for _ in range(3))
        ok, at = launch()
        check("after all of them the next launch flies", ok, at[-80:])
        err = W.errors()
        check("no errors on either side", not err["Server"] and not err["Client"], json.dumps(err)[:1500])
    finally:
        studio.call("start_stop_play", {"is_start": False})
        time.sleep(2)
        W.clear_seed()
    bad = [c["check"] for c in W.rep["checks"] if not c["pass"]]
    print(f"RESET {'FAIL: ' + '; '.join(bad) if bad else 'PASS'} ({len(W.rep['checks'])} checks)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
