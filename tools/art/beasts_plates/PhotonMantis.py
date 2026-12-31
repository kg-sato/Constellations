"""PhotonMantis of plates (docs/VOXEL_LOOK.md, 8h): a long slim mantis on four thin high legs: a thin forebody that rises, a small triangular head, arms held up and folded, each with one great blade of steel and light, one
long wing on each side, a hind body that reaches far behind.    python tools/art/beasts_plates/PhotonMantis.py"""
import numpy as np
from AmbrosiaBee import CALM, inset, oval, plane, streak, stride
from _plates import A, Line, Pet, along, frame

VIEW, HEAD = 34, ((0, -1.75, 5.2), 1.3)
POSES = {"step": {"LegFL": (0, 0, -14), "LegHR": (0, 0, 14), "ShinFL": (-10, 0, 0), "Head": (4, 0, 12), "ArmL": (6, 0, 0), "ArmR": (-6, 0, 0)},
         "attack": {"Body": (-8, 0, 0), "Head": (6, 0, 0), "ArmL": (-22, 0, -10), "ArmR": (-22, 0, 10), "ForeL": (-22, 0, 0), "ForeR": (-22, 0, 0), "WingL": (0, 18, 12), "WingR": (0, -18, -12), "Tail": (12, 0, 0), "Jaw": (12, 0, 0)}}
TONES = dict(lime=(134, 214, 26), green=(38, 150, 34), forest=(18, 96, 44), face=(140, 220, 30), brow=(34, 110, 40), deep=(12, 60, 40), pale=(214, 246, 120), chrome=(224, 234, 248), steel=(172, 188, 222), leaf=(20, 124, 84))
LIGHT, MINT = (90, 230, 255), (164, 250, 190)           # its scythes and hind body, and its wings: a scythe has to stand out before a wing


def build():
    p = Pet("PhotonMantis", TONES, .1)
    p.fade["lime"] = "green", (0, 0, 3.9), (0, 0, 2.5)
    spots = {}
    # the hind body, long and slim, its end lifted far behind the legs, light in its grooves
    tail = Line([(0, 4.72, 3.84, .19), (0, 4.10, 3.16, .34), (0, 3.20, 2.56, .46), (0, 2.10, 2.24, .52), (0, 1.00, 2.24, .46), (0, .20, 2.42, .36)], up=(0, .25, 1))
    p.rings("Tail", tail, (0, .25, .46, .66, .84, 1), lambda i: "forest" if i == 0 else "green", gap=lambda i: int(i > 0), core=lambda i: ("TailGlow", LIGHT) if i in (2, 3) else "deep", h=.13, rc=.55, **CALM)
    # the middle that carries legs and wings, and the long thin forebody that rises from it, widest where the arms sit
    p.ring("Body", (A(0, .52, 2.38), oval((0, -.97, .24), (0, .2, 1)), .38, .36), (A(0, -.42, 2.60), oval((0, -.97, .24), (0, .2, 1)), .36, .34), "green", h=.12, gap=0, **CALM)
    c = lambda u, w, t: (A(0, .02 - 1.38 * u, 2.62 + 2.22 * u), oval((0, -.53, .85), (0, 1, 0)), w, t)            # noqa: E731
    p.ring("Body", c(0, .29, .29), c(.62, .24, .24), "lime", h=.095, gap=0, **CALM)
    p.ring("Body", c(.60, .27, .27), c(1, .22, .22), "lime", h=.095, **{**CALM, "edge": "pale"}, by=[(.45, .43, .34)])
    p.speck("BodyGlow"), p.speck("Halo", (0, -.3, 2.8)), p.speck("HaloGlow", (0, -.3, 2.8))
    # the head: small, a triangle, wide at the eyes and narrow at the mouth
    b = p.block("Head", (0, -1.62, 5.24), None, .09)
    for y0, y1, x, low, high in ((-.27, .36, .63, -.09, .45), (-.36, .36, .45, -.36, 0), (-.45, .27, .27, -.63, .36), (-.45, .18, .18, -.90, -.54)):
        b.box((-x, x), (y0, y1), (low, high), 0, "face")
    p.eye(b, (.60, -1.90, 5.34), (.85, -1, .05), .66, (47, 210, 239), beam=2)
    p.block("Jaw", (0, -1.92, 4.42), None, .09).box((-.09, .09), (-.09, .18), (-.18, .09), 0, "brow")
    p.speck("HeadGlow")
    for s, t in ((1, "L"), (-1, "R")):
        p.fang("Jaw", (s * .13, -1.98, 4.42), frame((-s * .30, .12, .95), (-s, 0, 0)), .40, (.14, .16), tones=("chrome",), lean=0, bend=20)
        e = p.hinge["Ear" + t] - (0, 0, .06)
        p.horn("Ear" + t, Line([(*(e + (s * .04, .10, -.10)), .10), (*(e + (s * .30, .06, .58)), .10), (*(e + (s * .74, .60, .98)), .10), (*(e + (s * 1.10, 1.40, 1.02)), .08)], up=(0, 1, .2)), 5, lambda i: "lime" if i < 5 else "steel", .30, 8, edge=None)
        p.speck("Ear%sGlow" % t), p.speck("Arm%sGlow" % t)
        # the arm: a thick upper arm, a forearm held up, and from its end one great clean blade that is folded down again, steel at its back, light at its edge
        a, k = p.hinge["Arm" + t], p.hinge["Fore" + t]
        R = plane((s * .97, -.25, 0) if s > 0 else (s * .80, -.60, 0), (0, 0, 1))
        w = k + R @ A(0, .28, .90)
        p.joint("Arm" + t, a, .30, along(a, k), "green*.8")
        p.limb("Arm" + t, a, k, .29, .40, "lime", 1, ball=False, gap=1, edge="pale", dull=.62, shine=.20, h=.10)
        p.joint("Fore" + t, k, .36, along(a, k), "green")
        p.limb("Fore" + t, k + (w - k) * .12, w, .28, .28, "lime", 1, ball=False, gap=1, edge="pale", dull=.62, shine=.20, h=.10)
        back = A([(.02, .74), (-.06, 1.16), (.22, 1.56), (.72, 1.90), (1.20, 1.90), (1.62, 1.56), (1.86, .98), (1.92, .30), (1.80, -.40), (1.68, -.84), (1.60, -.36), (1.60, .30), (1.46, .84), (1.18, 1.18), (.90, 1.24), (.70, 1.06), (.62, .80)]) * (.92, 1)
        edge = A([(.60, 1.04), (.86, 1.34), (1.22, 1.28), (1.54, .90), (1.70, .30), (1.68, -.40), (1.42, -1.26), (1.36, -.46), (1.20, .14), (.98, .50), (.70, .68)]) * (.92, 1)
        p.block("Fore" + t, k, R, .11).outline((-.22, .22), back, "chrome")
        p.light("Fore%sGlow" % t, LIGHT, k, R, .08).outline((-.08, .08), edge)
        spots["Tip" + t] = k + R @ A(0, 1.31, -1.2)
        # one long wing on each side, half folded over the back
        long, o, d = 4.30, p.hinge["Wing" + t] + (s * .05, .05, 0), (s * .62, 1, .56)
        line = A([(0, .12), (.15, .30), (.40, .52), (.66, .56), (.86, .42), (.97, .16), (1, -.10), (.92, -.36), (.70, -.52), (.40, -.42), (.15, -.22), (0, -.12)]) * (long, 1)
        b = p.fin("Wing" + t, o, plane(d, (-s * .5, 0, .85)), line, inset(line, .14), rim="chrome", tone="leaf", h=.12)
        streak(p, b, "Wing%sGlow" % t, MINT, A([(.20, .04), (.40, .25), (.64, .30), (.82, .20), (.90, -.02), (.84, -.20), (.66, -.27), (.42, -.17)]) * (long, 1), "leaf*.42")
        spots["Wing" + t] = o + plane(d, (0, 0, 1))[:, 1] * 3.0
    for q, foot, toe in (("FL", (2.30, -2.00), (.6, -1, 0)), ("FR", (-2.30, -1.66), (-.6, -1, 0)), ("HL", (2.34, 1.70), (1, -.5, 0)), ("HR", (-2.34, 2.06), (-1, -.5, 0))):
        stride(p, "Leg" + q, "Shin" + q, p.hinge["Leg" + q], p.hinge["Shin" + q], (*foot, 0), (.21, .11, .15), ("green", "forest", "green"), "pale", "chrome", toe, 2.1)
    return p, spots


if __name__ == "__main__":
    p, spots = build()
    p.save(spots)
