"""the project's check of a model (tools/art/beasts_voxel/_check.py), pointed at the pets of plates:    python tools/art/beasts_plates/_check.py <Id ...>"""
import pathlib

FILE = pathlib.Path(__file__).resolve().parents[1] / "beasts_voxel" / "_check.py"
text = FILE.read_text(encoding="utf8")
assert text.count('\'"BeastsVoxel" if MIX\'') == 1, "tools/art/beasts_voxel/_check.py names its folder in another way now"
exec(compile(text.replace('\'"BeastsVoxel" if MIX\'', '\'"BeastsPlates" if MIX\''), str(FILE), "exec"), {"__name__": "__main__", "__file__": str(FILE)})
