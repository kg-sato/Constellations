"""Coordinator only (starts and stops Play itself). The teleport offer card (UI/OfferCard) and the TeleportTo action:
  python tools/offer_probe.py            offer shows for an affordable wing, TELEPORT lands at the shop with its screen open,
                                         the Train teleport lands on the own pad and starts training, bad stations and a
                                         fast second call fail; Day 15: the own pad and fence-board prompts (owner only,
                                         off while training), training refused away from the own pad, auto-stop, the
                                         fence upgrade and the in-training UPGRADE
  python tools/offer_probe.py shots      plus captures of both cards and the Wings screen per device -> qa/offer/"""
import os, sys, time, pathlib  # noqa: E401
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E401

OUT = pathlib.Path(__file__).resolve().parents[1] / "qa" / "offer"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
SP = "local p = game:GetService('Players'):GetPlayers()[1] "
POS = "local r = p.Character and p.Character:FindFirstChild('HumanoidRootPart') return r and string.format('%.0f,%.0f', r.Position.X, r.Position.Z) or '?'"
CARD = (LP + "local g = p.PlayerGui.HUD:FindFirstChild('OfferCard') return g and g.Visible and (g.Body.Title.Text .. ' | ' .. g.Body.Top.Text .. ' | ' .. g.Body.Line.Text) or 'hidden'")
PROMPTS = ("local f = workspace.Plots local function e(i, n) local m = f:FindFirstChild('Plot_' .. i) local x = m and m:FindFirstChild(n) "
           "local pr = x and x:FindFirstChild('Prompt', true) return tostring(pr and pr.Enabled) end "
           "return e(1, 'TrainRoot') .. ' ' .. e(1, 'TrainBoard') .. ' ' .. e(2, 'TrainRoot') .. ' ' .. e(2, 'TrainBoard')")
TRAIN_REPLY = ("local r = game:GetService('ReplicatedStorage').Remotes local got = 'none' local c = r.HubActionResult.OnClientEvent:Connect(function(a, ok) "
               "if a == 'Train' then got = tostring(ok) end end) r.HubAction:FireServer('Train', { On = true }) task.wait(1) c:Disconnect() return got")
BOARD = "local s = workspace.Plots.Plot_1.TrainBoard.Sign return s.Title.Text .. ' | ' .. s.Sub.Text"
fails = 0


def check(name, ok, got=""):
    global fails
    fails += not ok
    print(("PASS " if ok else "FAIL ") + name, got)


def out(src, ctx="Client"):
    return studio.run(src, ctx).strip()


def park(x, z):
    out(SP + f"p.Character:PivotTo(CFrame.new({x}, 6, {z})) return 1", "Server")


def attr(name, value):
    out(LP + f"p:SetAttribute('{name}', {value}) return 1")


def press(path):
    attr("QAPress", "nil")
    attr("QAPress", f"'{path}'")


print("play", studio.call("start_stop_play", {"is_start": True})[-40:])
try:
    for _ in range(30):
        if out(LP + "return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
            break
        time.sleep(2)
    park(60, -60)
    time.sleep(1)
    check("no offer while nothing is affordable", "hidden" in out(CARD), out(CARD)[-60:])
    out("game:GetService('ServerStorage'):SetAttribute('TestWing', '2:500:99999999') return 1", "Server")
    time.sleep(2.5)
    c = out(CARD)
    check("offer for the next wing", "YOU CAN NOW BUY" in c, c[-80:])
    press("HUD.OfferCard.Body.Teleport")
    time.sleep(2)
    check("teleported to the shop", "19," in out(LP + POS), out(LP + POS)[-20:])
    s = out(LP + "local d = p.PlayerGui.Screens:FindFirstChild('Dim') return tostring(d and d.Visible)")
    check("Wings screen open", s.endswith("true"), s[-20:])
    attr("QAOpenScreen", "'Wings'")
    attr("QAOpenScreen", "''")
    time.sleep(2.2)
    check("no offer at the shop", "hidden" in out(CARD), out(CARD)[-60:])
    # two requests in one go: the second is inside the cooldown; a made-up station is refused
    r = out(LP + "local r = game:GetService('ReplicatedStorage').Remotes local got = {} local c = r.HubActionResult.OnClientEvent:Connect(function(a, ok, i) "
            "if a == 'TeleportTo' then table.insert(got, tostring(ok) .. ':' .. tostring(type(i) == 'table' and (i.Reason or i.Station) or i)) end end) "
            "r.HubAction:FireServer('TeleportTo', { Station = 'Train' }) r.HubAction:FireServer('TeleportTo', { Station = 'WingShop' }) r.HubAction:FireServer('TeleportTo', { Station = 'Moon' }) "
            "task.wait(1) c:Disconnect() return table.concat(got, ' ')")
    check("cooldown and bad station refused", r.count("true:") == 1 and r.count("false:") == 2, r[-120:])
    check("on the own training pad (plot 1)", out(LP + POS).endswith("-41,-58"), out(LP + POS)[-20:])
    park(60, -60)
    time.sleep(2.2)
    attr("QAOffer", "'Train'")
    time.sleep(1)
    c = out(CARD)
    check("train offer", "TRAIN YOUR WINGS" in c, c[-80:])
    press("HUD.OfferCard.Body.Teleport")
    attr("QAOffer", "nil")
    time.sleep(2)
    t = out(LP + "return tostring(p:GetAttribute('Training'))")
    check("training started at the own pad", t.endswith("true"), t[-20:])
    check("own prompts off while training", out(LP + PROMPTS).endswith("false false false false"), out(LP + PROMPTS)[-40:])
    # Day 15: auto-stop 20 studs from the pad, then the own prompts come back (the neighbour's stay off)
    park(-41, -78)
    time.sleep(2.5)
    t = out(LP + "return tostring(p:GetAttribute('Training'))")
    check("training stops away from the pad", t.endswith("false"), t[-20:])
    check("own prompts on, plot 2's off", out(LP + PROMPTS).endswith("true true false false"), out(LP + PROMPTS)[-40:])
    for label, x, z in (("away from every pad", 60, -60), ("at another plot's pad", 41, -58)):
        park(x, z)
        time.sleep(0.5)
        r = out(LP + TRAIN_REPLY)
        check("train refused " + label, r.endswith("false"), r[-60:])
    # the prompt path: press E on the own pad
    park(-41, -58)
    time.sleep(0.6)
    out(LP + "local pr = workspace.Plots.Plot_1.TrainRoot.Prompt pr:InputHoldBegin() task.wait(0.1) pr:InputHoldEnd() return 1")
    time.sleep(1.5)
    # the training shot: WorldConfig.Train.Cam from plot 1's pad (-41, -58) = (-38.5, 9, -69.5); CameraType reads Custom
    # from this probe's VM even while the shot holds, so the camera's place is the check
    t = out(LP + "return tostring(p:GetAttribute('Training')) .. ' ' .. string.format('%.1f', (workspace.CurrentCamera.CFrame.Position - Vector3.new(-38.5, 9, -69.5)).Magnitude)")
    check("pad prompt starts training, camera on its shot", t.startswith("true") and float(t.split()[-1]) < 1.5, t[-30:])
    attr("QAPress", "nil")
    attr("QAPress", "'TrainingUI.Upgrade.Card.UpgradeButton'")
    time.sleep(1.5)
    b = out(LP + BOARD)
    check("in-training UPGRADE buys level 1", b.startswith("LV 1") or " LV 1" in b, b[-60:])
    out(LP + "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('Train', { On = false }) return 1")
    time.sleep(1)
    # the fence board: press E at its foot
    park(-41, -68)
    time.sleep(0.6)
    out(LP + "local pr = workspace.Plots.Plot_1.TrainBoard.PromptAt.Prompt pr:InputHoldBegin() task.wait(0.1) pr:InputHoldEnd() return 1")
    time.sleep(1.5)
    b = out(LP + BOARD)
    check("fence board upgrade buys level 2", "LV 2" in b, b[-60:])
    park(60, -60)
    attr("QAOpenScreen", "'Wings'")
    time.sleep(1.5)
    press("Screens.Dim.Panel.Body.Cards.Wing3.ActionHolder.Action")
    time.sleep(2.2)
    b = out(LP + POS.replace("return r and", "return tostring(p:GetAttribute('WingTier')) .. ' at ' .. (r and") + ")")
    check("BUY away from the shop teleports and buys", "3 at 19," in b, b[-40:])
    attr("QAOpenScreen", "''")
    if "shots" in sys.argv:
        park(60, -60)
        time.sleep(1)
        for label, dev, w, h in ui_sweep.DEVICES:
            ui_sweep.set_device(dev, w, h, "Client")
            time.sleep(1.5)
            for name, setup in (("wing", "'Wing'"), ("train", "'Train'")):
                attr("QAOffer", "nil")
                attr("QAOffer", setup)
                time.sleep(1.2)
                os.environ["STUDIO_SHOT"] = str(OUT / f"{label}_{name}.png")
                studio.call("screen_capture", {"capture_id": f"offer_{label}_{name}"})
            attr("QAOffer", "nil")
            attr("QAOpenScreen", "'Wings'")
            time.sleep(1.2)
            os.environ["STUDIO_SHOT"] = str(OUT / f"{label}_wings.png")
            studio.call("screen_capture", {"capture_id": f"offer_{label}_wings"})
            attr("QAOpenScreen", "''")
            time.sleep(0.5)
finally:
    out("pcall(function() game:GetService('StudioDeviceSimulatorService'):StopSimulationAsync() end) return 1")
    print("stop", studio.call("start_stop_play", {"is_start": False})[-40:])
print("OFFER PROBE fails =", fails)
