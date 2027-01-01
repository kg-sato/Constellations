"""Every asset ID the game's code names must be in an upload log, and every six-face sky must be six faces of one picture in Roblox's
order (2026-12-21: one mistyped digit had left a film's sky with a wrong side). No Studio needed; exit code 1 when something is wrong.
    python tools/asset_ids.py"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NOT_ASSETS = {"2147483646", "2147483647", "198526084"}  # the largest random seeds, the owner's group
FACES = ["Bk", "Dn", "Ft", "Lf", "Rt", "Up"]


def main():
    logged, names, bad = set(), {}, 0
    for f in [*ROOT.glob("assets/**/*.json"), *ROOT.glob("assets/**/*.md"), *ROOT.glob("docs/*.md")]:
        logged.update(re.findall(r"(?<!\d)\d{9,15}(?!\d)", f.read_text(encoding="utf-8", errors="replace")))
    for f in ROOT.glob("assets/**/uploads.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        rows = [(v.get("id"), k) for k, v in d.items() if isinstance(v, dict)] if isinstance(d, dict) else [(r.get("assetId"), str(r.get("file", "")).split(" (")[0]) for r in d]
        names.update({str(i): pathlib.PurePosixPath(n).name for i, n in rows if i})
    ids = skies = 0
    for f in sorted(ROOT.glob("src/**/*.luau")):
        code, where = f.read_text(encoding="utf-8", errors="replace"), f.relative_to(ROOT).as_posix()
        found = set(re.findall(r"(?<![\w.])\d{9,15}(?![\w.])", re.sub(r"StartUnix = \d+|BadgeId = \d+|\{ Key = \"\w+\", Id = \d+", "", code))) - NOT_ASSETS  # a date, the badges (tools/badges.py list), and what the shop sells (tools/shop_site.py list checks those)
        ids += len(found)
        for i in sorted(found - logged):
            bad += 1
            print("not in any upload log:", where, i)
        for six in re.findall(r'\{((?:\s*"\d{9,15}",?){6})\s*\}', code):
            skies += 1
            faces = [names.get(i, "?") for i in re.findall(r"\d+", six)]
            if len({re.sub(r"_(Bk|Dn|Ft|Lf|Rt|Up)\.\w+$", "", n) for n in faces}) != 1 or [n.rsplit(".", 1)[0][-2:] for n in faces] != FACES:
                bad += 1
                print("not one sky in order:", where, faces)
    print(f"asset ids: {ids} in code, {skies} skies, {bad} problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
