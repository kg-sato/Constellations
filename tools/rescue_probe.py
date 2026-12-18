"""Coordinator only (starts and stops Play). The Day 20 rescue choice (Fly & Save Pets) without a flight: plays a wake-up
with a masked offer through the QAReveal seam, peeks and picks a cage (QARescueTap), injects the server's result
(QARescueResult) and captures each beat into qa/d20/rescue_<beat>.png, then prints the marks and the client's errors.
    python tools/rescue_probe.py [maxPicks] [tutorial 0|1]
    python tools/rescue_probe.py fly [tier:wingPower]   two real AutoTest flights with the server's offers: landing 1
        picks cage 1 (8 s), landing 2 buys Save All 3 through the receipt seam; captures qa/d20/fly<n>_<beat>.png and
        checks the pet count goes up by 1, then by 3
    env RESCUE_DEVICE=<label from tools/ui_sweep.py DEVICES> (e.g. phone_20x9): run on that emulated device; the
        direct captures are then named rescue_<label>_<beat>.png"""
import json, os, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio, ui_sweep  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "d20"
OUT.mkdir(parents=True, exist_ok=True)
LP = "local p = game:GetService('Players').LocalPlayer "
FLY = len(sys.argv) > 1 and sys.argv[1] == "fly"
WING = sys.argv[2] if FLY and len(sys.argv) > 2 else "2:2000"
PICKS = int(sys.argv[1]) if len(sys.argv) > 1 and not FLY else 1
TUTORIAL = len(sys.argv) > 2 and sys.argv[2] == "1"
DEVICE = os.environ.get("RESCUE_DEVICE", "")

OFFER = {"Phase": "Offer", "RunId": "qa-rescue", "MaxPicks": PICKS, "SaveAllOffered": not TUTORIAL, "Tutorial": TUTORIAL,
         "Expires": 30, "Slots": [
             {"Slot": 1, "SizeTier": "Normal", "Scale": 1, "TeaserOneIn": 6},
             {"Slot": 2, "SizeTier": "Huge", "Scale": 1.45, "TeaserOneIn": 420},
             {"Slot": 3, "SizeTier": "Normal", "Scale": 1, "TeaserOneIn": 31}]}
PAYLOAD = {"FinalS": 2000, "ZoneId": 1, "RolledPets": [], "NewIndexIds": [], "Breakthrough": None,
           "Rewards": {"Stardust": 120, "WingPower": 5}, "Offer": OFFER}


def pet(saved, sp, rar, size, scale, one_in):
    return {"Saved": saved, "Uid": "qa" if saved else "", "SpeciesId": sp, "Rarity": rar, "SizeTier": size, "Scale": scale,
            "MutMod": "None", "IsNew": True, "AutoDeleted": False, "BagFull": False, "OneIn": one_in, "Chance": 1 / one_in,
            "Guaranteed": False}


RESULT = {"Phase": "Result", "RunId": "qa-rescue", "Saved": [2], "How": "Pick", "NewIds": ["BalloonPiglet"], "Pets": [
    pet(False, "SkyChick", "Common", "Normal", 1, 9.5),
    pet(True, "BalloonPiglet", "Legendary", "Huge", 1.45, 1210),
    pet(False, "CloudPuppy", "Rare", "Normal", 1, 64)]}


def client(code):
    return (studio.run(LP + code, "Client").strip().splitlines() or ["?"])[-1]


def marks():
    return client("return tostring(p:GetAttribute('QARevealMarks'))")


def wait_mark(name, cap=40):
    t0 = time.time()
    while time.time() - t0 < cap:
        if f"{name}=" in marks():
            return True
        time.sleep(0.5)
    return False


def shot(name):
    name = f"{DEVICE}_{name}" if DEVICE else name
    os.environ["STUDIO_SHOT"] = str(OUT / f"rescue_{name}.png")
    studio.call("screen_capture", {"capture_id": f"rescue_{name}", "datamodel_type": "Client"})
    print("shot", name)


def errors():
    code = ("local out = {} for _, m in game:GetService('LogService'):GetLogHistory() do "
            "if m.messageType == Enum.MessageType.MessageError or m.messageType == Enum.MessageType.MessageWarning then "
            "table.insert(out, m.message) end end return table.concat(out, '\\n')")
    return "client:\n" + studio.run(code, "Client")[-1500:] + "\nserver:\n" + studio.run(code, "Server")[-1500:]


def fly():
    """Landing 1 is the tutorial pick (cage 1); landing 2 buys Save All 3 through the Studio receipt seam during the
    choice, so all three are saved: the pet count must go up by 1, then by 3."""
    m1 = (ROOT / "tools" / "gates" / "m1_start.luau").read_text(encoding="utf-8")
    studio.run(f"game:GetService('ServerStorage'):SetAttribute('TestWing', '{WING}') return 1", "Server")
    time.sleep(3)
    counts = [client("return tostring(p:GetAttribute('PetCount'))").splitlines()[-1]]
    for n in (1, 2):
        client("p:SetAttribute('QARevealMarks', '') return 1")
        print("start", studio.run(m1, "Server")[-60:])
        print("choice mark", wait_mark("choice", 150))
        time.sleep(0.8)
        os.environ["STUDIO_SHOT"] = str(OUT / f"fly{n}_1_choice.png")
        studio.call("screen_capture", {"capture_id": f"fly{n}_choice", "datamodel_type": "Client"})
        if n == 2:  # before the client's own pick (8 s): the product saves all three
            studio.run("local ss = game:GetService('ServerStorage') ss:SetAttribute('TestReceipt', '') "
                       "ss:SetAttribute('TestReceipt', 'SaveAllThree:qa_fly2') return 1", "Server")
        print("odds mark", wait_mark("odds", 20))
        time.sleep(1.5)
        os.environ["STUDIO_SHOT"] = str(OUT / f"fly{n}_2_reveal.png")
        studio.call("screen_capture", {"capture_id": f"fly{n}_reveal", "datamodel_type": "Client"})
        print("summary mark", wait_mark("summary", 40))
        time.sleep(1)
        os.environ["STUDIO_SHOT"] = str(OUT / f"fly{n}_3_summary.png")
        studio.call("screen_capture", {"capture_id": f"fly{n}_summary", "datamodel_type": "Client"})
        t0 = time.time()
        while time.time() - t0 < 40 and not client("return tostring(p:GetAttribute('ActiveState'))").endswith("Hub"):
            time.sleep(2)
        time.sleep(2)
        counts.append(client("return tostring(p:GetAttribute('PetCount'))").splitlines()[-1])
        print("marks", marks()[:400])
        if n == 2:
            print("receipt", studio.run("return tostring(game:GetService('ServerStorage'):GetAttribute('TestReceiptResult'))", "Server")[-60:])
    print("pet counts", counts, "(want +1 then +3)")
    print(errors())


def main():
    if studio.playing():
        sys.exit("Studio is in Play: the owner may be playtesting")
    print(studio.call("start_stop_play", {"is_start": True})[-20:])
    try:
        for _ in range(40):
            if client("return tostring(p:GetAttribute('DataLoaded'))").endswith("true"):
                break
            time.sleep(1.5)
        time.sleep(3)
        if DEVICE:
            dev = [d for d in ui_sweep.DEVICES if d[0] == DEVICE][0]
            print("device", ui_sweep.set_device(dev[1], dev[2], dev[3], "Client")[-60:])
            time.sleep(2)
        if FLY:
            fly()
            return
        pl = json.dumps(PAYLOAD).replace("'", "\\'")
        client(f"p:SetAttribute('QARevealMarks', '') p:SetAttribute('QAReveal', '') task.wait(0.1) p:SetAttribute('QAReveal', '{pl}') return 1")
        print("choice mark", wait_mark("choice"))
        time.sleep(1.6)
        shot("1_choice")
        client("p:SetAttribute('QARescueTap', 'peek:2') return 1")
        time.sleep(0.7)
        shot("2_peek_climb")
        time.sleep(1.4)
        client("p:SetAttribute('QARescueTap', '') task.wait() p:SetAttribute('QARescueTap', '2') return 1")
        time.sleep(0.6)
        shot("3_picked")
        client("p:SetAttribute('QARescueTap', '') task.wait() p:SetAttribute('QARescueTap', 'save') return 1")
        time.sleep(0.4)
        res = json.dumps(RESULT).replace("'", "\\'")
        client(f"p:SetAttribute('QARescueResult', '{res}') return 1")
        time.sleep(0.5)
        shot("4_shatter")
        time.sleep(1.6)
        shot("5_runaways")
        time.sleep(3.5)
        shot("6_reveal")
        print("summary mark", wait_mark("summary", 30))
        time.sleep(1.2)
        shot("7_summary")
        print("marks", marks()[:400])
        print(errors())
    finally:
        print(studio.call("start_stop_play", {"is_start": False})[-20:])


if __name__ == "__main__":
    main()
