"""film_layers (2026-12-28): the figures of the films in the layered look of the pets (docs/VOXEL_LOOK.md). They are drawn in the clay of the creatures' kit (film_smooth_birds, _men and
_sea.py); start() lets the automatic step of the pets (beasts_voxel/_step.py) cut every thick form of that clay into fine right-angled layers. Hair, feathers, horns, eyes and things stay
as they are, and so do size, origin, names of the parts and hinges: the films need no change. film_figures.smooth() calls it."""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = 54                  # so many layers on the longest side of a figure
_on = []


def start():
    if _on:
        return
    _on.append(True)
    sys.path[:0] = [os.path.join(HERE, "beasts_form", "B"), os.path.join(HERE, "beasts_voxel")]
    import _blocks as K
    import _step as T
    import numpy as np
    from _blocks import F
    eyes, plain = K.eye_blocks, K.Clay.put
    T.listen()
    K.eye_blocks = lambda e, *a, **k: T.softly(T.EYES_OF(e.clay), "eye", eyes, e, *a, **k)      # the eyes of a film are balls of their own that move, in the kit's window

    class Parts(dict):
        def __missing__(self, name):
            self[name] = types.SimpleNamespace(verts=[], faces=[], cols=[], uvs=[], kind="glow" if name.startswith("Glow") or name.endswith("Glow") else "part")
            return self[name]

    def put(self, taker, grey=None):
        self.melt()
        if not self.forms:
            return plain(self, taker, grey)
        size = np.ptp(np.vstack([np.vstack(m["rings"]) for m in self.forms]), axis=0).max()
        T.STEP[0], T.EYES[:], parts = size / STEPS, [], Parts()
        cut = T.put(self, types.SimpleNamespace(pet=types.SimpleNamespace(parts=parts)), grey)
        for name, p in parts.items():
            if p.faces:
                taker.put(name, F.Skin([np.array([tuple(p.verts[i]) for i in f], float) for f in p.faces], [np.mean(c, 0) for c in p.cols]), studs=False)
        return cut
    K.Clay.put = put
