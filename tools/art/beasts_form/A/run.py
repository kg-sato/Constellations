"""One creature of version A (bodies shaped from many blocks), with the tools of the MIX step (tools/art/beast_mix.py):
    python tools/art/turn.py tools/art/beasts_form/A/run.py <Id> [grey | colour] [noviews]
Its own file is beasts_form/A/<Id>.py -> assets/models/BeastsForm/A/<Id>.glb, .json and qa/beasts/form/A_<Id>.jpg: four sides, the face from the front and from three quarters, and
the body in one grey without eyes and gear. grey = only that grey test, colour = only the finished one, with one small picture in qa/beasts/form/tmp."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(os.path.dirname(HERE))
ROOT = os.path.dirname(os.path.dirname(ART))
sys.path[:0] = [ART, HERE]
args = sys.argv[sys.argv.index("--") + 1:]
TMP = os.path.join(ROOT, "qa", "beasts", "form", "tmp")
MODELS = os.path.join(ROOT, "assets", "models", "BeastsForm", "A")


def build(pid, grey):
    text = open(os.path.join(ART, "beast_mix.py"), encoding="utf-8").read()
    for a, c in (('os.path.join(F.ROOT, "assets", "models", "BeastsMix")', "OUT_"), ('os.path.join(HERE, "beasts_mix", pid + ".py")', "OWN_")):
        assert text.count(a) == 1, a
        text = text.replace(a, c)
    if grey:                                                # without wings and gear the box of the carved twin does not fit
        text = text.replace("    boxed(b, low, top)\n", "")
    out = TMP if grey else MODELS
    os.environ["FORM_GREY"] = "1" if grey else ""
    sys.argv = ["x", "--", pid, "noviews"]
    exec(compile(text, os.path.join(ART, "beast_mix.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(ART, "beast_mix.py"), "OUT_": out, "OWN_": os.path.join(HERE, pid + ".py")})


def light():
    """The corners of a block often lie inside its neighbour, and petlight lights a face by its corners: every block that is partly covered would be dark. Here the light of a corner
    is the best of three places on its way to the middle of the face."""
    import types
    import numpy as np
    import petlight as L
    text, was = open(L.__file__, encoding="utf-8").read(), "np.minimum(long * .3, size * .006)"
    assert text.count(was) == 1
    ways = []
    for q in (.10, .35, .60):
        m = types.ModuleType("petlight")
        m.__file__ = L.__file__
        exec(compile(text.replace(was, f"np.minimum(long * {q}, size * .09)"), L.__file__, "exec"), m.__dict__)
        ways.append(m.forms)
    L.forms = lambda *a: [np.max(k, 0) for k in zip(*[f(*a) for f in ways])]


def pictures(pid, grey):
    """the sides, and close to the face"""
    import bpy
    import numpy as np
    import beast_facets as F
    F.OUT = TMP if grey else MODELS
    F.stage()
    _, obs, d = F.load(pid, None)
    bpy.context.view_layer.update()
    head = np.vstack([[tuple(o.matrix_world @ v.co) for v in o.data.vertices] for o in obs if o.name.split(".")[0] in ("Head", "Jaw")])
    lo, hi = head.min(0), head.max(0)
    wide = [F.fit(obs, e, y, 1000, 900) for y, e in ((0, 6), (38, 12), (90, 6), (180, 12))]
    near = []
    for yaw, e in ((0, 4), (38, 10)):
        F.camera((lo + hi) / 2 + (0, 0, -.1), np.linalg.norm(hi - lo) * .86, e, yaw, 1000, 900, 70)
        near.append(F.shoot())
    return wide, near


def main():
    import numpy as np
    pid = args[0]
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(MODELS, exist_ok=True)
    light()
    sheet = os.path.join(ROOT, "qa", "beasts", "form")
    import beast_facets as F
    if "grey" not in args:                                  # first: the tools are patched only once in a clean Blender, a second build is a little off
        build(pid, False)
        if "noviews" in args:
            return
        a, c = pictures(pid, False)
        if "colour" in args:                                # a quick look at the coloured one alone
            F.save(np.vstack([np.hstack([a[2], a[3], c[1]]), np.hstack([a[0], a[1], c[0]])]), os.path.join(TMP, f"{pid}_colour.jpg"))
            return
    build(pid, True)
    w, n = pictures(pid, True)
    if "grey" in args:
        F.save(np.vstack([np.hstack([w[2], w[3], n[1]]), np.hstack([w[0], w[1], n[0]])]), os.path.join(sheet, f"A_{pid}_grey.jpg"))
        return
    F.save(np.vstack([np.hstack([w[0], w[1], n[1]]), np.hstack([a[3], c[0], c[1]]), np.hstack([a[0], a[1], a[2]])]), os.path.join(sheet, f"A_{pid}.jpg"))


main()
