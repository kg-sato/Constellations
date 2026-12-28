"""the project's check of a model (tools/hybrid_check.py mix), pointed at the folder of version B:    python tools/art/beasts_form/B/_check.py <Id ...>"""
import pathlib
import sys

FILE = pathlib.Path(__file__).resolve().parents[3] / "hybrid_check.py"
text = FILE.read_text(encoding="utf8")
assert text.count('"BeastsMix" if MIX') == 1, "tools/hybrid_check.py names its folder in another way now"
sys.argv = [str(FILE), "mix", *sys.argv[1:]]
exec(compile(text.replace('"BeastsMix" if MIX', '"BeastsForm/B" if MIX'), str(FILE), "exec"), {"__name__": "__main__", "__file__": str(FILE)})
