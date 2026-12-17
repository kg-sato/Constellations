"""Day 17 (risk 4 of docs/DAY17_SECTIONS_PETS_DESIGN.md): every per-section table must have one row per section, or the
section wraps or clamps to another section's look without an error. Counts the top-level rows of each table in the
source (no Studio) against ZonesConfig.List and prints SECTION TABLES OK, or the short ones.
    python tools/gates/section_tables.py"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
# file, table name, rows it must have beyond the sections (0)
TABLES = [
    ("src/server/WorldBuilder/Corridor.luau", "THEMES"), ("src/server/WorldBuilder/Corridor.luau", "LANDMARKS"),
    ("src/server/WorldBuilder/Corridor.luau", "MEGAS"), ("src/server/WorldBuilder/Corridor.luau", "SEA"),
    ("src/server/WorldBuilder/Corridor.luau", "WALLS"), ("src/server/WorldBuilder/Corridor.luau", "WALL_TALL"),
    ("src/client/Pets/WakeSets.luau", "DRESS"), ("src/client/Pets/WakeSets.luau", "WALLS"),
    ("src/client/Pets/WakeSets.luau", "AMBIENT"),
    ("src/client/Flight/EventSky.luau", "SECTIONS"), ("src/client/Flight/WingMotion.luau", "STYLE"),
    ("src/shared/Config/PetsConfig.luau", "PetsConfig.SectionIncome"), ("src/shared/Config/WingsConfig.luau", "WingsConfig.List"),
]


def rows(src: str, name: str) -> int:
    """Top-level entries of the table assigned to `name` (comments and strings skipped)."""
    m = re.search(r"(?m)^(?:local )?" + re.escape(name) + r"\b[^=\n]*=\s*\{", src)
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


def functions(src: str, name: str) -> int:
    """Entries of a table of functions, one `function(` a line at one tab in (WakeSets.BED)."""
    a = re.search(r"(?m)^local " + re.escape(name) + r"\b.*\{\s*$", src).end()
    b = re.search(r"(?m)^\}", src[a:]).start()
    return len(re.findall(r"(?m)^\tfunction\(", src[a:a + b]))


def main():
    zones = ROOT.joinpath("src/shared/Config/ZonesConfig.luau").read_text(encoding="utf-8")
    want = len(re.findall(r"(?m)^\t\tId = \d+, Name = ", zones))
    assert rows("t = { { 1, 2 }, 'a,b', -- x, y\n 3 }", "t") == 3 and rows("t = { 1, 2, }", "t") == 2  # self-check
    bad = []
    for f, name in TABLES:
        n = rows(ROOT.joinpath(f).read_text(encoding="utf-8"), name)
        if n != want:
            bad.append(f"{f} {name}: {n} rows, {want} sections")
    n = functions(ROOT.joinpath("src/client/Pets/WakeSets.luau").read_text(encoding="utf-8"), "BED")
    if n != want:
        bad.append(f"src/client/Pets/WakeSets.luau BED: {n} rows, {want} sections")
    print("\n".join(bad) if bad else f"SECTION TABLES OK ({len(TABLES)} tables x {want} sections)")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
