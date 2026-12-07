"""Coordinator-only sound length gate for Constellation (S6). Needs Studio open on the place (tools/studio.py).
  python tools/check_sound_lengths.py
Runs tools/gates/sound_lengths.luau in the Edit datamodel with the on-disk src/shared/AudioConfig.luau injected as
CONFIG_SRC (no sync needed), prints the report and exits 0 only when long == 0 and failed == 0 (empty ids are allowed)."""
import pathlib
import re
import sys

TOOLS = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import studio  # noqa: E402  coordinator-only Studio helper (wraps Documents/Roblox/tools/studio_live.py)


def main() -> int:
    cfg = (TOOLS.parent / "src" / "shared" / "AudioConfig.luau").read_text(encoding="utf-8")
    gate = (TOOLS / "gates" / "sound_lengths.luau").read_text(encoding="utf-8")
    out = studio.run(f"local CONFIG_SRC = {studio.lstr(cfg)}\n" + gate, "Edit")
    print(out)
    m = re.search(r"SOUNDS ok=(\d+) long=(\d+) failed=(\d+)", out)
    if not m:
        print("check_sound_lengths: no SOUNDS line in the Studio output (is Studio open with StudioMCP running?)")
        return 1
    return 0 if m.group(2) == "0" and m.group(3) == "0" else 1


if __name__ == "__main__":
    sys.exit(main())
