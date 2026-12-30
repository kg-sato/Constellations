"""SpiralNautilus, version B: the titan that carries a galaxy. The shell is one closed tube that winds into its own middle, cream with burning stripes; the line of light lies on its
flanks. Head, hood and every arm are closed pieces. Finely cut are its things: the golden rim, blades, coral, the spear, horns, claws and the small worlds round it.
    python tools/art/turn.py tools/art/beasts_form/B/SpiralNautilus.py out=<scratch folder> [grey]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402

import _blocks as K  # noqa: E402
import _soft as S  # noqa: E402
from _blocks import A, F, X, Frame, empty  # noqa: E402

PID, PUPIL, FIERCE, EYE, MIDDLE, RISE = "SpiralNautilus", "wide", .75, 1.15, 4.8, .05
FACE, AIM = 5.6, (0, -.5, .1)
CLOSE = [("Tentacle6", 5.0, 6, 40), ("Body", 8.4, 6, 90), ("Head", 5.6, -6, 24, (0, 0, -.8)), ("Body", 8.0, 14, 160), ("Tentacle2", 4.6, 6, 0)]
POSE = {"Head": (8, 0, 10), "Tentacle1": (0, 0, 10), "Tentacle3": (10, 0, 0), "Tentacle6": (0, 0, 10), "Tentacle7": (0, 0, -10), "Jaw": (12, 0, 0)}
SHADE = .75
CREAM = ((255, 250, 238), (248, 230, 204), (212, 176, 154))
FLAME = ((255, 160, 84), (238, 104, 50), (164, 56, 48))
RUST = ((214, 92, 62), (176, 62, 50), (124, 40, 42))
FLESH = K.fur((112, 210, 212), (30, 120, 140), (16, 66, 92), (8, 36, 58))
HOOD = K.fur((255, 186, 104), (240, 108, 52), (166, 56, 48), (104, 32, 40))
AMBER = ((255, 206, 140), (255, 168, 90), (206, 112, 60))
NIGHT = ((16, 52, 74), (12, 40, 60), (8, 26, 42))
PIT = ((14, 30, 48), (10, 22, 38), (6, 14, 26))
mix = K.BM.load(os.path.join(K.ART, "beasts_mix", "SpiralNautilus.py"), "mix_nautilus")       # the spiral and the lines of the arms
whorl = mix.whorl
MOUTH = whorl(mix.END)[0]
LOOK, EYES = X.unit((.60, -.80, .06)), A((1.12, -2.06, 3.26))
LINES = []                  # the arms as they were built, for their cups (_bare_sea.py)


def prepare(b, clay):
    parts = b.pet.parts
    for a, q in ((168, (1.3, .5, -.6)), (135, (-1.3, .6, -.3)), (182, (-1.4, 0, .1))):      # barnacles too small to be seen
        c = whorl(a)[0] + q
        X.drop(b, "Body", lambda mid, col: np.linalg.norm(mid - c) < .75 and abs(mid[0]) > .5 and max(col) - min(col) < 60)      # noqa: B023
    crack = whorl(62)[0] + (whorl(62)[1], 0, 0)
    X.drop(b, "BodyGlow", lambda mid, col: np.linalg.norm(mid - crack) < .8)
    b.things, b.fire = S.keep(b, "Head"), S.keep(b, "HeadGlow2")
    for n, p in parts.items():
        if n in ("Body", "Head") or n.startswith("Tentacle"):
            empty(p, n != "Head")
        elif not n.startswith("Lid"):
            p.uvs = [False] * len(p.uvs)
    K.eye_place(b, EYES, LOOK, .34, .23, FLESH(-.4)[1])


def shell(clay):
    rings, tones = [], []
    for i, d in enumerate(mix.DEGS):
        p, w, _, o = whorl(d)
        rings.append(X.square(p, A((1.0, 0, 0)), o, w * 1.10, w * 1.05, w * .40))
        # its sides: flank, slope, back, slope, flank, and three that lie on the turn below
        tones.append({0: [RUST, FLAME, FLAME, FLAME, RUST, *[RUST] * 3], 1: [CREAM, FLAME, FLAME, FLAME, CREAM, *[CREAM] * 3], 3: [CREAM, CREAM, FLAME, CREAM, CREAM, *[CREAM] * 3]}.get(i % 4, CREAM))
    clay.form("Body", rings, tones[:-1])


def head(b, clay):
    f = Frame(clay, "Head", (0, 0, 0))
    # ---- the head comes out of the shell in one piece, the funnel it shoots with below
    S.hood(clay, "Head", [MOUTH + (0, .55, -.25), MOUTH + (0, -.40, .10), (0, -1.15, 3.12), (0, -1.95, 3.02), (0, -2.44, 2.90)], [(1.10, 1.12), (1.18, 1.18), (1.34, 1.18), (1.20, 1.02), (.76, .70)],
           [FLESH(-.3), FLESH(-.15), FLESH(), FLESH(.10)])
    clay.tube("Head", [(0, -1.05, 2.16), (0, -1.75, 1.74), (0, -2.22, 1.62)], [(.50, .50), (.44, .44), (.54, .54)], (0, 0, 1), [FLESH(-.2), FLESH(.1)], cut=.5)
    K.eye_blocks(K.eye_frame(clay, "Head", EYES, LOOK, FLESH()), FLESH(), HOOD(.3), FLESH(-.5), PIT, fall=-14, slant=-5, s=1.02)
    # ---- the hood over brow and nape: one plate of armour
    f.form([(.20, 3.92, 4.84, 1.08, .62, .22), (-.50, 3.62, 4.74, 1.74, .92, .36), (-1.30, 3.62, 4.62, 1.58, .84, .33), (-2.04, 3.72, 4.42, 1.12, .58, .25), (-2.64, 3.80, 4.14, .44, .26, .12)], [HOOD(-.1), HOOD(), HOOD(.1), HOOD(.25)])


def sculpt(b, clay):
    from beasts import _s10_abyss as W
    shell(clay)
    head(b, clay)
    for name, path, r0, r1, m, down in mix.ARMS:            # ten short arms round the beak, two long ones that strike
        if name in ("Tentacle1", "Tentacle5"):              # the uppermost pair lay before the eyes
            path = [A(p, float) - (0, 0, .42) for p in path]
        if name in ("Tentacle6", "Tentacle7"):              # the claws of the long arms stood before the beak
            path = [A(p, float) - (0, 0, {"6": 1.35, "7": 1.95}[name[-1]] * w) for p, w in zip(path, (0, 0, .25, .70, .95, 1))]
        _, c, w = W.tentacle(path, r0 * (1.12 if m == 8 else 1), r1, m, 6, (1, 0, 0), .8)
        LINES.append((name, A(c), A(w) * 1.02, A(down, float), m))
        S.arm(clay, name, c, A(w) * 1.02, lambda k: down, lambda k: S.blend(FLESH, HOOD, float(np.clip((k - m * .45) / (m * .55), 0, 1)) * .75), AMBER, None, cups=(), flat=.92)      # noqa: B023


def gear(b, clay):
    b.put("Head", b.things, studs=False)
    b.put("HeadGlow2", b.fire, studs=False)
    K.spark(b, EYES, LOOK, .046)
    b.put("HeadGlow", K.stone((0, -2.62, 4.20), (0, -.80, .60), .17, (255, 214, 90), ((186, 112, 38), (255, 194, 66), (255, 232, 146))), studs=False)


if __name__ == "__main__":
    S.main(sys.modules[__name__])
