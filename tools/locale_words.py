"""The game's words in other languages. assets/locale/words.csv is the one source: the English text exactly as a label shows it, and one
column a language. {a} {b} ... stand for numbers and names put in by the code, {a:translate} for a part that has a row of its own.
Rich text loses its colour tags before it is looked up. UI/Sculpt draws the result.
    python tools/locale_words.py check                       the file alone: a gap, a lost {a}, a row twice
    python tools/studio_lock.py <name> -- python tools/locale_words.py build            the table LocalizationService.Words in the open place
    python tools/studio_lock.py <name> -- python tools/locale_words.py scan [views]     Play in English: every text seen that the file does not know
    python tools/studio_lock.py <name> -- python tools/locale_words.py shots <es,de,...> <out folder> [views] [phone,pc]   pictures, and texts that come out tiny or cut
The table is part of the place: save the place after `build`. Studio does not let a tool play in another language, so `shots` gives the client of its
Play tables in which a language stands under English; the place is not touched."""
import csv, json, os, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

ROOT = pathlib.Path(__file__).resolve().parents[1]
CSV = ROOT / "assets" / "locale" / "words.csv"
KEYS = {"zh": ("zh-hans", "zh-cn", "zh-cjv")}  # Roblox's own codes where ours is not enough
PLAYERS = {"es": "es-es", "pt": "pt-br", "de": "de-de", "fr": "fr-fr", "it": "it-it", "pl": "pl-pl", "tr": "tr-tr", "id": "id-id", "vi": "vi-vn", "ru": "ru-ru", "ja": "ja-jp",
           "ko": "ko-kr", "th": "th-th", "ar": "ar-001", "zh": "zh-cn"}
DEV = {"pc": "hd_1080", "phone": "samsung_galaxy_s25_ultra"}
VIEWS = "hud,Shop,Wings,SkyTree,Pets,Index,Daily,Gifts,Settings,train,reveal"
LP = "local p = game:GetService('Players').LocalPlayer "
HOLE = re.compile(r"\{[^}]*\}")


def rows():
    with open(CSV, encoding="utf-8-sig", newline="") as f:
        r = list(csv.reader(f))
    return r[0][1:], [(x[0].replace("\\n", "\n"), [v.replace("\\n", "\n") for v in x[1:]]) for x in r[1:] if x and x[0]]


def check():
    langs, table = rows()
    bad, seen = [], set()
    for en, said in table:
        if en in seen:
            bad.append(f"twice: {en!r}")
        seen.add(en)
        if len(said) != len(langs):
            bad.append(f"{len(said)} languages instead of {len(langs)}: {en!r}")
            continue
        for lang, t in zip(langs, said):
            if not t.strip():
                bad.append(f"{lang} missing: {en!r}")
            elif sorted(HOLE.findall(t)) != sorted(HOLE.findall(en)):
                bad.append(f"{lang} has other parts: {en!r} -> {t!r}")
    print(f"{len(table)} texts in {len(langs)} languages;", "PASS" if not bad else f"FAIL {len(bad)}", *bad[:40], sep="\n  ")
    return not bad


def build():
    import studio
    langs, table = rows()
    parts = []
    for en, said in table:
        v = dict(zip(langs, said))
        parts.append({"Key": "", "Source": en, "Context": "", "Example": "", "Values": {k: t for lang, t in v.items() for k in KEYS.get(lang, (lang,))}})
    size = 60  # rows a call: Studio takes only so much code at once
    for i in range(0, len(parts), size):
        out = studio.run(f"""local L = game:GetService('LocalizationService')
local t = L:FindFirstChild('Words') or Instance.new('LocalizationTable')
t.Name, t.SourceLocaleId = 'Words', 'en-us'
local all = {'{}' if i == 0 else 't:GetEntries()'}
for _, e in game:GetService('HttpService'):JSONDecode({studio.lstr(json.dumps(parts[i:i + size], ensure_ascii=False))}) do table.insert(all, e) end
t:SetEntries(all) t.Parent = L
return 'rows ' .. #t:GetEntries()""")
    print("table:", out.strip().splitlines()[-1])
    # every text of the file finds its own row, not another row's "{a} luck"; and every player's language code finds its column
    lang = langs[0]
    word = dict((e, dict(zip(langs, v))[lang]) for e, v in table)
    fill = lambda t, w: HOLE.sub(lambda m: w if "translate" in m[0] else "7", t)
    tries = [(fill(en, "Shop"), fill(said[0], word["Shop"])) for en, said in table]
    r = studio.run(f"""local H, t = game:GetService('HttpService'), game:GetService('LocalizationService').Words:GetTranslator('{PLAYERS[lang]}')
local out = {{}} for i, x in H:JSONDecode({studio.lstr(json.dumps(tries, ensure_ascii=False))}) do local got = t:Translate(game, x[1]) if got ~= x[2] then table.insert(out, x[1] .. ' -> ' .. got .. ' instead of ' .. x[2]) end end
return 'WRONG ' .. #out .. '\\n  ' .. table.concat(out, '\\n  ')""")
    print("every text finds its own row:", "PASS" if "WRONG 0" in r else "FAIL " + r.strip())
    r = studio.run("local t, out = game:GetService('LocalizationService').Words, {} for _, c in " + "{'" + "','".join([*PLAYERS.values(), "zh-cjv", "es-mx"]) + "'}"
                   " do table.insert(out, c .. '=' .. t:GetTranslator(c):Translate(game, 'Shop')) end return table.concat(out, '|')").strip()
    got = dict(x.split("=", 1) for x in r.splitlines()[-1].split("|"))
    wrong = [c for lang, c in PLAYERS.items() if got.get(c) != dict(zip(langs, dict(table)["Shop"]))[lang]]
    print("every player's language finds its words:", "PASS" if not wrong else f"FAIL {wrong} {got}")


WATCH = LP + """
local H, seen = game:GetService('HttpService'), {}
local function look(l)
  if (l:IsA('TextLabel') or l:IsA('TextButton')) and l.Text ~= '' and not l:FindFirstAncestor('LocTest') then
    local t = l.ContentText
    if string.find(t, '%a%a') and not seen[t] then seen[t] = l:GetFullName() end
  end
end
p:SetAttribute('LocWatch', true)
task.spawn(function()
  while p:GetAttribute('LocWatch') do
    for _, root in { p.PlayerGui, workspace } do for _, l in root:GetDescendants() do look(l) end task.wait() end
    task.wait(0.15)
  end
end)
task.spawn(function()
  while p:GetAttribute('LocWatch') do
    local out = {} for t, n in seen do table.insert(out, { t, n }) end
    local s = H:JSONEncode(out)
    for i = 0, math.floor(#s / 90000) do local v = p:FindFirstChild('LocSeen' .. i) or Instance.new('StringValue') v.Name = 'LocSeen' .. i v.Value = string.sub(s, i * 90000 + 1, (i + 1) * 90000) v.Parent = p end
    p:SetAttribute('LocParts', math.floor(#s / 90000) + 1)
    task.wait(1)
  end
end)
return 1"""
# the words on the screen that are smaller than a child reads on a phone, or that their box cuts
TIGHT = LP + """local out, cam = {}, workspace.CurrentCamera.ViewportSize
local function shown(l) local q = l while q and not q:IsA('LayerCollector') do if q:IsA('GuiObject') and not q.Visible then return false end q = q.Parent end return q ~= nil and q.Enabled end
for _, l in p.PlayerGui:GetDescendants() do
  if l:IsA('TextLabel') and l.Text ~= '' and l.TextTransparency < 0.9 and not l:GetAttribute('Words') and l.LocalizedText ~= l.Text and l.AbsoluteSize.X > 0 and shown(l) then
    local a = l.AbsolutePosition
    if a.X < cam.X and a.Y < cam.Y and a.X + l.AbsoluteSize.X > 0 and a.Y + l.AbsoluteSize.Y > 0 then
      local _, lines = string.gsub(l.LocalizedText, '\\n', '')
      if not l.TextFits then table.insert(out, 'CUT ' .. l.LocalizedText .. ' <' .. l.Text .. '> ' .. l.Name)
      elseif l.TextBounds.Y / (lines + 1) < 9 * 1.2 then table.insert(out, 'small ' .. math.floor(l.TextBounds.Y) .. 'px ' .. l.LocalizedText .. ' <' .. l.Text .. '> ' .. l.Name) end
    end
  end
end
return 'TIGHT ' .. #out .. '\\n  ' .. table.concat(out, '\\n  ')"""


def view(v, shot):
    """bring one part of the game on the screen, let `shot(name)` look, and put it away"""
    import studio
    say = lambda code, dm="Client": studio.run((LP if dm == "Client" else "") + code + " return 1", dm)
    spot = "game:GetService('Players'):GetPlayers()[1].Character:PivotTo(CFrame.new({}))"
    if v == "hud":
        shot(v)
    elif v == "launch":
        say("p.Character:PivotTo(CFrame.new(6, 7, -62))")
        time.sleep(2)
        shot(v)
        say(spot.format("0, 6, -26"), "Server")
    elif v == "offers":
        for kind in ("Wing", "Train", "Income", "Luck"):
            say(f"p:SetAttribute('QAOffer', '{kind}')")
            time.sleep(1.8)
            shot(f"offer_{kind}")
        say("p:SetAttribute('QAOffer', nil)")
    elif v == "cards":
        for z in (2, 9, 11):
            say(f"p:SetAttribute('QAMilestone', {z})")
            time.sleep(3.4)
            shot(f"section_{z}")
        say("p:SetAttribute('QAMilestone', 0)")
    elif v == "pet":  # the card of a rescued pet, held
        say("p:SetAttribute('QAPet', 'one')")
        time.sleep(3)
        shot(v)
        say("p:SetAttribute('QAPet', '')")
        time.sleep(0.6)
    elif v == "train":
        from tunnel_shots import STEP_IN
        studio.run(STEP_IN, "Client")
        time.sleep(3)
        say("p:SetAttribute('QATrain', 'auto')")
        time.sleep(3)
        shot(v)
        say("p:SetAttribute('QATrain', nil)")
        say(spot.format("0, 6, -26"), "Server")
        time.sleep(2)
    elif v == "reveal":
        pet = lambda sp, rar: {"Uid": "", "SpeciesId": sp, "Rarity": rar, "SizeTier": "Normal", "Scale": 1, "MutMod": "None", "IsNew": True}
        pl = {"FinalS": 2000, "ZoneId": 4, "RolledPets": [pet("SkyChick", "Common"), pet("ThunderOwl", "Rare"), pet("CosmicLion", "Legendary")], "NewIndexIds": ["SkyChick"], "Breakthrough": None,
              "Rewards": {"Stardust": 1234, "WingPower": 56}}
        say("p:SetAttribute('QAReveal', '') p:SetAttribute('ActiveState', 'Landing')")
        say(f"task.delay(0.3, function() p:SetAttribute('QAReveal', '{json.dumps(pl)}') end)")
        for i in range(5):
            time.sleep(4)
            shot(f"reveal{i}")
        say("p:SetAttribute('QAReveal', 'abort') p:SetAttribute('ActiveState', 'Hub')")
        time.sleep(2)
    elif v == "flight":
        import cine_clip, flight_feel_lib as fl
        studio.run(fl.M1, "Server")
        t0, seen = time.time(), set()
        while time.time() - t0 < 75:
            state = studio.run(LP + "return tostring(p:GetAttribute('ActiveState'))", "Client").split()[-1]
            shot(f"flight{int(time.time() - t0):02d}_{state}")
            if state in ("Landing", "Revealing"):
                cine_clip.go_on()
            if state == "Hub" and "Landing" in seen:
                break
            seen.add(state)
            time.sleep(2)
    elif v == "toasts":
        for d in ("'Error', { Text = 'Not enough cash!' }", "'Reward', { Text = 'Reward collected!' }", "'ClosestUpgrade', { Tier = 6 }", "'RareDrop', { PlayerName = 'Player2', SpeciesId = 'VoidKitsune', Rarity = 'Secret' }"):
            say(f"for _, d in game.ReplicatedStorage:GetDescendants() do if d.Name == 'Notify' and d:IsA('RemoteEvent') then d:FireAllClients({d}) end end", "Server")
            time.sleep(1)
        shot(v)
    else:
        say(f"p:SetAttribute('QAOpenScreen', '{v}')")
        time.sleep(1.8)
        shot(v)
        say("for _, g in p.PlayerGui:GetDescendants() do if g:IsA('ScrollingFrame') and g.Visible then g.CanvasPosition = Vector2.new(0, g.AbsoluteCanvasSize.Y) end end")
        time.sleep(0.8)
        shot(v + "_end")
        say("p:SetAttribute('QAOpenScreen', '')")
        time.sleep(0.4)


def play(views, shot, devs=("phone",), before=None):
    import studio, ui_sweep
    if studio.playing():
        raise SystemExit("somebody plays in Studio")
    save = {"WingPower": 4200, "WingTier": 3, "EquippedWingTier": 3, "Stardust": 88000, "TotalFlights": 12, "TutorialDone": True, "IntroDone": True, "FtueStep": 6, "BestZone": 6}
    save.update(json.loads(os.environ.get("SEED", "{}")))
    S = "game:GetService('ServerStorage')"
    try:
        studio.run(f"{S}:SetAttribute('TestOldSave', {studio.lstr(json.dumps(save))}) return 1", "Edit")
        studio.call("start_stop_play", {"is_start": True})
        if before:
            before()
        for _ in range(25):
            if studio.run(LP + "return tostring(p:GetAttribute('DataLoaded'))", "Client").strip().endswith("true"):
                break
            time.sleep(1)
        studio.run(f"{S}:SetAttribute('TestPet', 'SkyUnicorn:Giant') return 1", "Server")
        time.sleep(4)
        for dev in devs:
            ui_sweep.set_device(DEV[dev], 0, 0, "Client")
            time.sleep(1)
            for v in views:
                try:
                    view(v, lambda name: shot(f"{dev}_{name}"))
                except Exception as e:  # one view that breaks does not cost the others their turn
                    print(v, "FAILED", repr(e)[:200], flush=True)
        log = studio.call("get_console_output", {}).splitlines()
        bad = [" ".join(log[max(0, i - 1):i + 3]) for i, x in enumerate(log) if re.search(r"Stack Begin|infinite yield", x, re.I)]  # an error's text stands before its stack
        print("console errors:", len(bad), *bad[:5], sep="\n  ")
    finally:
        studio.run('pcall(function() game:GetService("StudioDeviceSimulatorService"):StopSimulationAsync() end) return 1', "Client")
        studio.call("start_stop_play", {"is_start": False})
        studio.run(f"{S}:SetAttribute('TestOldSave', nil) return 1", "Edit")


def scan(views):
    import studio
    found = {}

    def collect():
        n = int(re.findall(r"\d+", studio.run(LP + "return p:GetAttribute('LocParts') or 0", "Client"))[-1])
        s = "".join(studio.run(LP + f"return '<<' .. p.LocSeen{i}.Value .. '>>'", "Client").split("<<", 1)[1].rsplit(">>", 1)[0] for i in range(n))
        found.update(dict(json.loads(s)))

    def shot(_):
        time.sleep(1.1)
        try:
            collect()
        except (ValueError, IndexError):  # written while it was read: the next look has it
            pass
    play(views, shot, before=lambda: studio.run(WATCH, "Client"))
    print(len(found), "texts seen")
    known = [re.compile("^" + "(.+?)".join(re.escape(x) for x in HOLE.split(en)) + "$", re.S) for en, _ in (rows()[1] if CSV.exists() else [])]
    new = {}
    for t, where in found.items():
        if not any(k.match(t) for k in known):
            new.setdefault(re.sub(r"\d[\d,.]*", "#", t), (t, ".".join(where.split(".")[-4:])))
    for t, where in sorted(new.values()):
        print(json.dumps(t, ensure_ascii=False), "\t", where)


def shots(want, out, views, devs):
    import studio
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    langs, table = rows()
    put = "local L = game:GetService('LocalizationService') for _, t in L:GetChildren() do t.Parent = p end p['Words_{0}'].Parent = L L:SetAttribute('QALocale', '{0}') return 1"

    def tables():
        for lang in want:
            e = [{"Key": "", "Source": en, "Context": "", "Example": "", "Values": {"en-us": dict(zip(langs, said))[lang]}} for en, said in table]
            studio.run(LP + f"local t = Instance.new('LocalizationTable') t.Name, t.SourceLocaleId = 'Words_{lang}', 'en-us' "
                       f"t:SetEntries(game:GetService('HttpService'):JSONDecode({studio.lstr(json.dumps(e, ensure_ascii=False))})) t.Parent = p return 1", "Client")
        studio.run(LP + put.format(want[0]), "Client")

    def shot(name):
        for lang in want:
            if len(want) > 1:
                studio.run(LP + put.format(lang), "Client")
                time.sleep(2.3)  # Sculpt looks every 2 s whether a label says something else now
            os.environ["STUDIO_SHOT"] = str(out / f"{name}_{lang}.png")
            studio.call("screen_capture", {"capture_id": name, "datamodel_type": "Client"})
            print(name, lang, studio.run(TIGHT, "Client").strip(), flush=True)
    play(views, shot, devs, before=tables)


if __name__ == "__main__":
    a = sys.argv[1:] or ["check"]
    if a[0] == "check":
        sys.exit(not check())
    elif a[0] == "build":
        check() or sys.exit(1)
        build()
    elif a[0] == "scan":
        scan((a[1] if len(a) > 1 else VIEWS).split(","))
    elif a[0] == "shots":
        shots(a[1].split(","), a[2], (a[3] if len(a) > 3 else VIEWS).split(","), (a[4] if len(a) > 4 else "phone").split(","))
