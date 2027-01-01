"""Coordinator only (one Play, about a minute; starts and stops it). The airship's boosts in a real flight (AirshipConfig, 2026-12-29; luck since 2027-01-01): one
with all three perks waits, a plain one behind it; a real click launches. Is the start perfect, are all three pets big, is the one he takes home big and
shiny, is the boost in the flight's luck, does the next flight have none of it?
    python tools/studio_lock.py main -- python tools/ship_perks_test.py
Pictures: qa/ship_perks/. Every check prints PASS / FAIL with its evidence."""
import json, sys, time
import studio, warp_ship_e2e as S
from warp_ship_e2e import W, check, client, attr, wait, shot, fly, ship

S.OUT = S.F.OUT = studio.ROOT / "qa" / "ship_perks"
HEAR = """
for _, r in RS.Remotes:GetChildren() do
	if r:IsA('RemoteEvent') then
		r.OnClientEvent:Connect(function(...)
			for _, x in { ... } do
				if type(x) == 'table' then
					if x.Slots then p:SetAttribute('QAOffer', Http:JSONEncode(x.Slots)) end
					if x.Boosts and x.RunLuckX then p:SetAttribute('QALand', Http:JSONEncode({ B = x.Boosts, L = x.RunLuckX })) end
					if x.OwnedPets then p:SetAttribute('QAPets', Http:JSONEncode(x.OwnedPets)) end
				end
			end
		end)
	end
end"""
SIZES = ["Normal", "Big", "Large", "Huge", "Massive", "Gigantic", "Gargantuan", "Titan", "Colossal"]


def flight(tag):
    client("p:SetAttribute('QAOffer', nil) p:SetAttribute('QALand', nil) return 1")
    conf, _ = fly(tag)
    offer, land = json.loads(attr("QAOffer")), json.loads(attr("QALand"))
    client("RS.Remotes.HubAction:FireServer('RequestSnapshot', nil) return 1")
    time.sleep(1.5)
    pets = json.loads(attr("QAPets"))
    return conf, offer, land, [v for k, v in pets.items() if k not in S.SAVE["OwnedPets"]]


def play():
    client(S.LISTEN)
    client(HEAR + "\nreturn 1")
    W.idle()
    for _ in range(5):
        client("RS.Remotes.HubAction:FireServer('RequestSnapshot', nil) return 1")
        if wait("p:GetAttribute('QASnap') ~= nil", 4):
            break
    check("two boosts wait, the first is a perfect start", len(ship()["Boosts"]) == 2 and attr("ShipPerfect") == "true", json.dumps(ship()["Boosts"]))
    time.sleep(1)
    shot("1_pill")
    conf, offer, land, new = flight("2_perks")
    said = [b["Text"] for b in land["B"]]
    check("the start counts as perfect", any(t.startswith("Perfect") for t in said), json.dumps(said))
    check("the card names the perks", {"x3 Luck", "LARGE PETS", "SHINY PETS"} <= set(said), json.dumps(said))
    check("all three pets are Large or bigger", len(offer) == 3 and all(SIZES.index(o["SizeTier"]) >= 2 for o in offer), json.dumps([o["SizeTier"] for o in offer]))
    check("the one he takes home is big and shiny", len(new) >= 1 and all(SIZES.index(n["SizeTier"]) >= 2 and n["MutMod"] != "None" for n in new), json.dumps(new)[:300])
    check("the boost is in the flight's luck: 3 times the perfect start's 1.5 or more", land["L"] >= 4.5, f"x{land['L']}")
    check("one boost is left, without a perfect start", len(ship()["Boosts"]) == 1 and attr("ShipPerfect") == "false", json.dumps(ship()["Boosts"]))
    had = len(new)
    conf2, offer, land, new = flight("3_plain")
    said = [b["Text"] for b in land["B"]]
    check("the next flight has none of it", not {"LARGE PETS", "SHINY PETS"} & set(said) and "x2 Luck" in said, json.dumps(said))
    check("... and no boost is left", len(ship()["Boosts"]) == 0 and len(new) > had, f"{len(new)} new pets")


def main():
    if studio.playing():
        sys.exit("Studio is in Play (the owner may be playtesting): stop it first")
    S.OUT.mkdir(parents=True, exist_ok=True)
    S.SAVE["Airship"] = {"Trip": "Money", "Crew": [], "Since": 0, "Hold": [], "Speed": 1, "Cargo": 1, "Cabin": 1, "Treasures": {}, "Seen": True,
                         "Boosts": [{"M": 3, "Perfect": True, "Size": "Large", "Shiny": True}, {"M": 2}]}
    try:
        studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestOldSave', {studio.lstr(json.dumps(S.SAVE))}) return 1", "Edit")
        studio.call("start_stop_play", {"is_start": True})
        for _ in range(40):
            if "LOADED" in studio.run(W.LP + "return p:GetAttribute('DataLoaded') == true and 'LOADED'", "Client"):
                break
            time.sleep(1)
        S.studio_win.run("wake")
        play()
        err = W.errors()
        check("no errors on either side", not err["Server"] and not err["Client"], json.dumps(err)[:1500])
    finally:
        studio.call("start_stop_play", {"is_start": False})
        W.clear_seed()
    bad = [c["check"] for c in W.rep["checks"] if not c["pass"]]
    print("SHIP PERKS", "FAIL: " + "; ".join(bad) if bad else "PASS")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
