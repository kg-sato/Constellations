"""Day 17 (risk 4 of docs/DAY17_SECTIONS_PETS_DESIGN.md): every per-section table must have one row per section, or the
section wraps, clamps or falls back to another section's look without an error. Counts the rows of each table in the source
(no Studio) against ZonesConfig.List and prints SECTION TABLES OK, or the short ones and who owes the rows.
    python tools/gates/section_tables.py"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
CINE, PETS, UI, HUD = "src/client/Cine/", "src/client/Pets/", "src/client/UI/", "src/client/DynamicHUDController.luau"
CORRIDOR, CONFIG = "src/server/WorldBuilder/Corridor.luau", "src/shared/Config/"
SECTIONS, FILMS, SCREENS, WORLDS, WINGS = "sections", "arrivals and falls", "screens", "reveal worlds", "wings and their films"
# file, table, how many sections have no row on purpose, whose rows they are
TABLES = [
    *[(CORRIDOR, t, 0, SECTIONS) for t in ("THEMES", "LANDMARKS", "MEGAS", "SEA", "WALLS", "WALL_TALL", "STORMS", "ACCENTS")],
    (CONFIG + "EventsConfig.luau", "EventsConfig.ChestZoneMult", 0, "config"),
    (CONFIG + "PetsConfig.luau", "PetsConfig.SectionIncome", 0, "config"),
    (CONFIG + "WorkshopConfig.luau", "COSTS", 0, "config"),
    ("src/client/Flight/EventSky.luau", "SECTIONS", 0, SECTIONS),
    *[(PETS + "WakeSets.luau", t, 0, SECTIONS) for t in ("DRESS", "WALLS", "AMBIENT")],
    (PETS + "FallLooks.luau", "LOOKS", 0, FILMS),
    (CINE + "SectionRoutes.luau", "return", 1, FILMS), (CINE + "HorizonFilm.luau", "LANDS", 1, FILMS),  # nobody arrives in section 1
    (HUD, "BAND", 0, FILMS), (UI + "SectionCard.luau", "LOOK", 0, SCREENS),
    *[(UI + "WindowScene.luau", t, 0, SCREENS) for t in ("AIR", "FLOATS", "HEAPS")],
    (PETS + "RevealWorlds/Takes.luau", "PLACES", 0, WORLDS), (CINE + "Sets.luau", "SKIES", 0, "whoever uploads the skies"),
    # by pair of wings: there are as many as sections
    (CONFIG + "WingsConfig.luau", "WingsConfig.List", 0, WINGS), ("src/client/Flight/WingMotion.luau", "STYLE", 0, WINGS),
    (HUD, "SPAN", 0, WINGS), (PETS + "RevealDouble.luau", "REACH", 0, WINGS + ": tools/wing_reach.py prints it"),
    (CINE + "Scenes.luau", "WING_FILMS", 2, WINGS), (CINE + "Sets.luau", "WING_TIER", 2, WINGS),  # 1 is given, 7 has the forge
]


def rows(src: str, name: str) -> int:
    """Top-level entries of the table assigned to `name`, or of the one a module returns (comments and strings skipped)."""
    m = re.search(r"(?m)^return \{" if name == "return" else r"(?m)^(?:local )?" + re.escape(name) + r"\b[^=\n]*=\s*\{", src)
    if not m:
        raise SystemExit(f"table {name} not found")
    i, depth, n, item = m.end(), 1, 0, False
    while depth:
        c = src[i]
        if src.startswith("--", i):
            i = src.index("\n", i)
            continue
        if c in "\"'":
            i = src.index(c, i + 1)
            item = True
        elif c == "{":
            depth += 1
            item = True
        elif c == "}":
            depth -= 1
        elif c == "," and depth == 1:
            n, item = n + 1, False
        elif depth == 1 and not c.isspace():
            item = True
        i += 1
    return n + (1 if item else 0)


def others(want: int, read) -> list:
    """what is not one table: (what it is, sections it lacks, whose they are)"""
    films = re.findall(r"(?m)^(?:Near|Far)\[(\d+)\] = function", read(CINE + "ArrivalsNear.luau") + read(CINE + "ArrivalsFar.luau"))
    skies = re.findall(r"\{ Name = \"\w+\", Clock = [^\n]*\n?\s*Sky = \{([^}]*)\}", read("src/client/Flight/EventSky.luau"))
    pictures = re.findall(r"\bzone_sky_(\d+)\b", read("src/shared/UI/UIAssetIds.luau"))
    stardust = re.search(r"IndexReward = .*Stardust = (\{.*?\})", read(CONFIG + "EventsConfig.luau"))[1]
    pets = re.findall(r"\bSection = (\d+)", read(CONFIG + "PetsConfig.luau"))
    every = set(range(1, want + 1))
    return [
        ("Cine/ArrivalsNear, ArrivalsFar: a film each", every - {1} - set(map(int, films)), FILMS),
        ("Flight/EventSky SECTIONS: six faces of the sky", every - {i for i, s in enumerate(skies, 1) if s.count('"') == 12}, "whoever uploads the skies: tools/section_sky_upload.py"),
        ("shared/UI/UIAssetIds: the painting zone_sky_NN", every - set(map(int, pictures)), SCREENS),
        ("EventsConfig.IndexReward.Stardust", every - set(range(1, rows("t = " + stardust, "t") + 1)), "config"),
        ("PetsConfig.List: pets", every - set(map(int, pets)), "pets"),
    ]


def main():
    def read(f):
        return ROOT.joinpath(f).read_text(encoding="utf-8")

    want = len(re.findall(r"(?m)^\t\tId = \d+, Name = ", read(CONFIG + "ZonesConfig.luau")))
    assert rows("t = { { 1, 2 }, 'a,b', -- x, y\n 3 }", "t") == 3 and rows("t = { 1, 2, }", "t") == 2  # self-check
    bad = []
    for f, name, without, whose in TABLES:
        n = rows(read(f), name)
        if n != want - without:
            bad.append(f"{f} {name}: {n} rows, {want - without} wanted; owed by: {whose}")
    more = others(want, read)
    bad += [f"{what}: none for section {', '.join(map(str, sorted(lacks)))}; owed by: {whose}" for what, lacks, whose in more if lacks]
    print("\n".join(bad) if bad else f"SECTION TABLES OK ({len(TABLES) + len(more)} tables x {want} sections)")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
