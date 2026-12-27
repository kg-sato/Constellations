"""Do the pets fit the game at their size (owner, 2026-12-27: "Increase base size of all the pets to be 2x as large")? Pictures of a full pen
from its gate and from the player's own camera, then for a few pets, short to very long and Normal to Colossal, the player standing in the
hub, on the launch pad and in the air with that pet beside him; and how much of the screen's middle, where he steers, the pet covers.
    python tools/studio_lock.py <name> -- python tools/big_pets_probe.py <folder under qa/overlap> [phone_20x9] [pc_16x9] [fly | fly=<Id>] [largest]
fly = one flight for each pet as well, or for that one. largest = instead of these the ten creatures with the most ground, all Colossal. Refuses while Studio is in Play."""
import json, os, pathlib, sys, time
sys.argv[1:1] = [] if len(sys.argv) > 1 else ["big"]
import overlap_shots as o  # noqa: E402

PEN = [("SkyChick", "Common", "Normal"), ("MagmaHound", "Sacred", "Normal"), ("CosmicLion", "Sacred", "Normal"), ("NebulaDragon", "Celestial", "Normal"), ("SkyChick", "Common", "Huge"),
       ("CloudPuppy", "Rare", "Normal"), ("GoldenRobin", "Epic", "Normal"), ("CrystalWhale", "Legendary", "Normal"), ("PrismFox", "Rare", "Normal"), ("MagmaHound", "Sacred", "Colossal")]
BESIDE = [("SkyChick", 1), ("MagmaHound", 1), ("CosmicLion", 1), ("NebulaDragon", 1), ("NebulaDragon", 7)]
if "largest" in sys.argv:
    every = [json.loads(f.read_text(encoding="utf-8")) for f in (pathlib.Path(__file__).resolve().parents[1] / "assets/models/Beasts").glob("*.json")]
    every = sorted((d for d in every if "parts" in d and not d["id"].startswith("WinterEgg")), key=lambda d: -d["width"] * d["length"] * (d["game_height"] / d["height"]) ** 2)[:10]
    PEN, BESIDE = [(d["id"], d["rarity"], "Colossal") for d in every], [(d["id"], 7) for d in every]
# share of a box in the screen's middle (half its width, 0.15 to 0.75 of its height) under the pet's own box, and where the player stands on it
COVER = o.LP + """local c = workspace.CurrentCamera local v = c.ViewportSize
local f = workspace.PetVisuals:FindFirstChild('Followers') local m = f and f:FindFirstChildOfClass('Model')
if not m then return 'no pet' end
local cf, s = m:GetBoundingBox() local x0, y0, x1, y1 = 1e9, 1e9, -1e9, -1e9
for i = 0, 7 do local q = c:WorldToViewportPoint(cf * Vector3.new((i % 2 - .5) * s.X, (i // 2 % 2 - .5) * s.Y, (i // 4 - .5) * s.Z)) if q.Z > 0 then x0 = math.min(x0, q.X) x1 = math.max(x1, q.X) y0 = math.min(y0, q.Y) y1 = math.max(y1, q.Y) end end
local w = math.max(0, math.min(x1, v.X * .75) - math.max(x0, v.X * .25)) local h = math.max(0, math.min(y1, v.Y * .75) - math.max(y0, v.Y * .15))
local r = p.Character.HumanoidRootPart local a = c:WorldToViewportPoint(r.Position)
return string.format('size %.1f x %.1f x %.1f | on screen %.2f..%.2f, %.2f..%.2f | covers %.0f%% of the middle | player at %.2f, %.2f', s.X, s.Y, s.Z, x0 / v.X, x1 / v.X, y0 / v.Y, y1 / v.Y, 100 * w * h / (v.X * .5 * v.Y * .6), a.X / v.X, a.Y / v.Y)"""


def shot(key):
    os.environ["STUDIO_SHOT"] = str(o.OUT / f"{key}.png")
    o.studio.call("screen_capture", {"capture_id": key, "datamodel_type": "Client"})


def main():
    devs = [a for a in sys.argv[2:] if a in o.DEVICES] or ["phone_20x9", "pc_16x9"]
    o.OUT.mkdir(parents=True, exist_ok=True)
    if o.studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    o.LOCK.mkdir()
    save = {"WingPower": 42000, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 5, "TotalFlights": 12, "IntroDone": True, "TutorialDone": True, "FtueStep": 6, "BestZone": 6,
            "Levels": {"Space": 9}, "ClaimedMilestones": {str(z): True for z in range(1, 13)},
            "OwnedPets": {f"u{i}": {"SpeciesId": s, "Rarity": r, "SizeTier": z, "SizeMult": 1, "MutMod": "None", "Level": 1, "AcquiredUnix": 1, "Locked": False} for i, (s, r, z) in enumerate(PEN)},
            "PlotSlots": [{"PetUid": f"u{i}", "PendingStardust": 0, "LastTickUnix": 0} for i in range(len(PEN))]}
    srv = lambda code: o.run(code, "Server")
    try:
        o.studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {o.studio.lstr(json.dumps(save))}) return 1", "Edit")
        print("play", o.studio.call("start_stop_play", {"is_start": True})[-20:], flush=True)
        for _ in range(60):
            if o.run(o.LP + "return tostring(p:GetAttribute('DataLoaded') and p:GetAttribute('ActiveState') == 'Hub')").endswith("true"):
                break
            time.sleep(1)
        time.sleep(6)
        for n, dev in enumerate(devs):
            o.device(dev)
            time.sleep(2)
            for i, (at, to) in enumerate((("0, 9, -46", "0, 4, 0"), ("-30, 20, -30", "0, 2, 0"))):
                o.run(o.LP + f"""local W = require(game.ReplicatedStorage.Config.WorldConfig) local f = W.PlotCFrame(p:GetAttribute('AssignedPlotIndex')) local c = workspace.CurrentCamera
task.spawn(function() local t = os.clock() while os.clock() - t < 5 do c.CameraType = Enum.CameraType.Scriptable c.CFrame = CFrame.lookAt(f * Vector3.new({at}), f * Vector3.new({to})) task.wait() end c.CameraType = Enum.CameraType.Custom end) task.wait(1.5) return 1""")
                shot(f"{dev}_pen{i}")
                time.sleep(4)
            for sp, scale in BESIDE:
                o.run(o.LP + "local c = workspace.CurrentCamera c.CameraType = Enum.CameraType.Custom return 1")
                srv(f"local p = game:GetService('Players'):GetPlayers()[1] p.Character:PivotTo(CFrame.new(0, 5, -22)) p:SetAttribute('EquippedPetSpecies', '{sp}') p:SetAttribute('EquippedPetScale', {scale}) return 1")
                time.sleep(2.5)
                shot(f"{dev}_hub_{sp}{scale}")
                print(dev, "hub", sp, scale, o.run(COVER), flush=True)
                o.run(o.LP + "p.Character.Humanoid:MoveTo(p.Character.HumanoidRootPart.Position + Vector3.new(26, 0, 26)) return 1")
                time.sleep(1.3)
                shot(f"{dev}_walk_{sp}{scale}")
                if not {"fly", "fly=" + sp} & set(sys.argv) or n:
                    continue
                srv((o.ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8"))
                t0, k = time.time(), {}
                while time.time() - t0 < 110:
                    st = o.run(o.LP + "return tostring(p:GetAttribute('ActiveState'))")
                    k[st] = k.get(st, 0) + 1
                    if st == "Aiming" and k[st] == 2 or st == "Flying" and k[st] in (2, 5, 9):
                        shot(f"{dev}_{st}{k[st]}_{sp}{scale}")
                        print(dev, st, k[st], sp, scale, o.run(COVER), flush=True)
                    if st == "Hub" and k.get("Flying"):
                        break
                    time.sleep(0.8)
                srv("game:GetService('Players'):GetPlayers()[1]:SetAttribute('AutoTest', nil) return 1")
                time.sleep(4)
        con = o.studio.call("get_console_output", {})
        errs = [x for x in con.splitlines() if o.re.search(r"Stack Begin|attempt to|infinite yield", x, o.re.I)]
        print("errors", len(errs), *errs[:8], sep="\n  ", flush=True)
    finally:
        o.studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        print("stop", o.studio.call("start_stop_play", {"is_start": False})[-20:], flush=True)
        o.studio.run("game:GetService('ServerStorage'):SetAttribute('TestOldSave', nil) return 1", "Edit")
        o.LOCK.rmdir()


if __name__ == "__main__":
    main()
