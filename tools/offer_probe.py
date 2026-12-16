"""Coordinator only (starts and stops Play itself). The teleport offer card (UI/OfferCard) and the TeleportTo action:
  python tools/offer_probe.py            offer shows for an affordable wing, TELEPORT lands at the shop with its screen open,
                                         the Train teleport lands in the own training ring and starts training, bad stations
                                         and a fast second call fail; Day 15: the fence sign's prompt (owner only, off while
                                         training), training refused away from the own ring, auto-stop, stepping into the
                                         ring starts it with the camera on its shot, the in-training UPGRADE and the fence
                                         sign's upgrade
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
           "return e(1, 'TrainSignFace') .. ' ' .. e(2, 'TrainSignFace') .. ' ' .. tostring(f.Plot_1.TrainRoot:FindFirstChild('Prompt') ~= nil)")
TRAIN_REPLY = ("local r = game:GetService('ReplicatedStorage').Remotes local got = 'none' local c = r.HubActionResult.OnClientEvent:Connect(function(a, ok) "
               "if a == 'Train' then got = tostring(ok) end end) r.HubAction:FireServer('Train', { On = true }) task.wait(1) c:Disconnect() return got")
BOARD = ("local s = workspace.Plots.Plot_1.TrainSignFace.Sign local pl = s:FindFirstChild('Pill') "
         "return s.Title.ContentText .. ' | ' .. s.Sub.ContentText .. ' | ' .. (pl and pl.Price.Text or '-')")
# plot 1 (centre -66, -58, facing +X): plot-local (u, v) -> world (-66 - v, -58 + u). Day 16: the spot (-10.25, -12) =
# (-54, -68.25), the camera (spot + (8.5, 6.5, 4.5)) = (-58.5, 8.5, -59.75), the sign's foot from inside the pen
# (-17.9, -18) = (-48, -75.9); plot 2's spot = (54, -47.75)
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
    check("in the own training ring (plot 1)", out(LP + POS).endswith("-54,-68"), out(LP + POS)[-20:])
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
    check("training started in the own ring", t.endswith("true"), t[-20:])
    check("own sign prompt off while training, no Train prompt", out(LP + PROMPTS).endswith("false false false"), out(LP + PROMPTS)[-40:])
    # Day 15: auto-stop out on the walk before the gate (21 studs from the spot), then the own sign prompt comes back
    park(-36, -58)
    time.sleep(2.5)
    t = out(LP + "return tostring(p:GetAttribute('Training'))")
    check("training stops away from the ring", t.endswith("false"), t[-20:])
    check("own sign prompt on, plot 2's off", out(LP + PROMPTS).endswith("true false false"), out(LP + PROMPTS)[-40:])
    for label, x, z in (("away from every ring", 60, -60), ("in another plot's ring", 54, -47.75)):
        park(x, z)
        time.sleep(0.5)
        r = out(LP + TRAIN_REPLY)
        check("train refused " + label, r.endswith("false"), r[-60:])
    # the ring path: walk into the own ring (the refusals above left it armed)
    park(-54, -68.25)
    time.sleep(2)
    # the training shot: plot 1's camera (-58.5, 8.5, -59.75); CameraType reads Custom from this probe's VM even while
    # the shot holds, so the camera's place is the check
    t = out(LP + "return tostring(p:GetAttribute('Training')) .. ' ' .. string.format('%.1f', (workspace.CurrentCamera.CFrame.Position - Vector3.new(-58.5, 8.5, -59.75)).Magnitude)")
    check("stepping into the ring starts training, camera on its shot", t.startswith("true") and float(t.split()[-1]) < 1.5, t[-30:])
    attr("QAPress", "nil")
    attr("QAPress", "'TrainingUI.Upgrade.Card.UpgradeButton'")
    time.sleep(1.5)
    b = out(LP + BOARD)
    check("in-training UPGRADE buys level 1 (sign shows the next step)", b.startswith("BREEZE > GUST"), b[-60:])
    out(LP + "game:GetService('ReplicatedStorage').Remotes.HubAction:FireServer('Train', { On = false }) return 1")
    time.sleep(1)
    # the fence sign: press E at its foot, from inside the pen
    park(-48, -75.9)
    time.sleep(0.6)
    out(LP + "local pr = workspace.Plots.Plot_1.TrainSignFace.PromptAt.Prompt pr:InputHoldBegin() task.wait(0.1) pr:InputHoldEnd() return 1")
    time.sleep(1.5)
    b = out(LP + BOARD)
    check("fence sign upgrade buys level 2", b.startswith("GUST > UPDRAFT"), b[-60:])
    t = out("return tostring(workspace.Plots.Plot_1:GetAttribute('TrainLevel'))", "Server")
    check("plot 1's pinwheel level follows (TrainLevel)", t.endswith("2"), t[-20:])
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
