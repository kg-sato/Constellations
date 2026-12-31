"""NovaCaterpillar of plates (docs/VOXEL_LOOK.md, 8h): a reared caterpillar: seven thick rings, magenta at the front, ember at the tail; the light of its star burns in every groove and on its breast; six arms in front, stout
feet behind; two great horns, between them its star.    python tools/art/beasts_plates/NovaCaterpillar.py"""
import numpy as np
from _plates import A, Line, Pet, along, frame, turn, unit
from SpiralNautilus import path, plates

VIEW, HEAD = 42, ((-.12, -2.1, 4.9), 1.6)
POSES = {"crawl": {"Body": (0, 0, 4), "Neck": (4, 0, -6), "Neck2": (4, 0, -6), "Neck3": (4, 0, -5), "Head": (-6, 0, 10), "Coil": (0, 0, 12), "Coil2": (0, 0, 14), "Coil3": (0, 0, 14)},
         "attack": {"Neck": (12, 0, 0), "Neck2": (12, 0, 0), "Neck3": (8, 0, 0), "Head": (-14, 0, 0), "Jaw": (22, 0, 0), "EarL": (10, 0, 0), "EarR": (10, 0, 0), "Coil3": (-14, 0, 0)}}
TONES = dict(magenta=(218, 40, 130), ember=(250, 104, 26), wine=(126, 16, 86), deep=(70, 8, 58), face=(255, 140, 30), brow=(196, 60, 24), horn=(140, 18, 100), rose=(232, 60, 110), pale=(255, 240, 226), claw=(255, 236, 214), mouth=(150, 20, 50))
LIGHT = (255, 226, 96)


def build():
    p = Pet("NovaCaterpillar", TONES, .11)
    m = p.mid
    p.fade["magenta"] = "ember", (.1, .4, 1.2), (.8, 2.2, 1.0)
    # its middle line from the tip of the tail to the back of the head, and where its rings end
    line = Line([(1.36, 3.62, .60, .38), (1.18, 2.85, .74, .64), (.72, 1.95, .90, .84), (.26, 1.10, 1.06, 1.00), (-.06, .22, 1.22, 1.12), (-.12, -.62, 1.62, 1.16), (-.12, -.98, 2.50, 1.12), (-.12, -1.14, 3.35, 1.04), (-.12, -1.38, 4.15, .94), (-.12, -1.60, 4.70, .80)],
                up=lambda s: (0, s ** 2, 1 - s ** 2 + .05))
    c = line.mark
    part = ("Coil3", "Coil3", "Coil2", "Coil", "Body", "Body", "Neck", "Neck2", "Neck3")
    plates(p, lambda i: part[i], line, c, "magenta", h=.22, rc=.62, edge=None, dull=.80, shine=.12, gap=lambda i: 2 if i else 0, core=lambda i: ("Heart%d" % i, LIGHT) if i < 5 else "deep",
           band=lambda i: dict(on="below", wide=.62, tone="pale", border="wine", ends=1, glow=("Heart%d" % i, LIGHT)) if i > 4 else ())
    for i in (2, 3, 4, 6, 7, 8):                            # a dark ball where one part hangs on the next
        o, R, w, _ = line.at(c[i])
        p.joint(part[i if i > 4 else i - 1], o, w * (.80 if i > 4 else .62), R, "deep", .5)
    # stout feet under the rings that lie on the ground, each with a pale hoof
    for part, i, long in (("Coil3", 1, .58), ("Coil2", 2, .74), ("Coil", 3, .88), ("Body", 4, .98)):
        o, R, w, t = line.at((c[i] + c[i + 1]) / 2)
        for e in (1, -1):
            q = o + R[:, 0] * e * w * .74
            F = np.stack([R[:, 0], unit(R[:, 1] * (1, 1, 0)), A(0, 0, 1)], 1)
            k = .24 + .10 * long
            p.block(part, (*q[:2], 0), F, .10).slab([(-k, k * .9, .16, long), (k, k * .9, .16, long)], .1, "wine")
            p.block(part, (*q[:2], 0), F, .10).slab([(-k * 1.1, k, .02, .24), (k * 1.25, k, .02, .24)], .1, "deep")
    # six arms in front, each one plate and a blunt claw
    for part, y, z in (("Neck", -1.30, 2.25), ("Neck2", -1.50, 3.10), ("Neck3", -1.70, 3.88)):
        for e in (1, -1):
            a, k = A(m + e * .85, y + .15, z), A(m + e * 1.42, y - .66, z - .20)
            p.limb(part, a, k, .27, .23, "wine", 1, (0, 0, 1), ball=False, edge=None, dull=.84, shine=.12)
            p.fang(part, k - unit(k - a) * .04, frame(unit(A(e * .25, 1, .12)), (0, 0, 1)), .80, (.38, .38), tones=("ember", "ember", "claw", "claw"), lean=0, bend=14)
    # the head: broad above, two lobes, a short muzzle, two jaws like tusks at its cheeks
    b = p.block("Head", (m, -2.05, 4.78), None, .10)
    b.box((-.94, .94), (-.55, .77), (-.44, .55), 0, "face").box((-.83, .83), (-.66, .6), (.44, .77), 0, "face").box((-.72, .72), (-.88, 0), (-.44, .33), 0, "face").box((-.50, .50), (-1.10, 0), (-.44, .11), 0, "face*1.06")
    b.box((-.80, .80), (-.60, .7), (.5, .90), 0, "face").box((-.20, .20), (-.70, .8), (.3, 1.0), 0, "magenta").box((-.44, .44), (-.88, .2), (-.66, -.33), 0, cut=True).box((-.44, .44), (-.86, .2), (-.44, -.33), 0, "mouth")
    p.eye(b, (m + .80, -2.62, 4.98), (1, -1.2, .04), 1.02, (239, 204, 47), slant=15, brow=3.0, beam=2)
    j = p.block("Jaw", p.hinge["Jaw"], turn(x=14), .10)
    j.box((-.55, .55), (-.9, .4), (-.35, -.1), 0, "face*.9").box((-.35, .35), (-.7, .3), (-.2, 0), 0, cut=True)
    p.light("JawGlow", LIGHT, j.at((0, -.2, -.20)), j.R, .10).box((-.3, .3), (-.4, .4), (0, .1))
    for e in (1, -1):
        tusk = Line([(m + e * .88, -2.20, 4.42, .24), (m + e * 1.22, -2.72, 4.24, .22), (m + e * 1.12, -3.22, 4.22, .17)], up=(0, 0, 1))
        p.horn("Head", tusk, 3, lambda i: "pale", .42, 0, edge=None)
        t = "LR"[e < 0]
        horn = Line([(m + e * .46, -1.62, 5.30, .42), (m + e * 1.02, -1.55, 5.90, .37), (m + e * 1.48, -1.72, 6.45, .28), (m + e * 1.52, -1.98, 6.88, .20)], up=(0, 1, .25))
        p.horn("Ear" + t, horn, 5, lambda i: ("horn", "horn", "rose", "rose", "pale", "pale")[i], .40, 0, edge=None)
        p.cuboid("Ear%sGlow" % t, horn.at(1)[0] + (0, -.08, .40), horn.at(1)[1], (-.10, -.12, -.10), (.10, .12, .10), "pale", LIGHT)
    # the horn at the end of its tail, and the star that it carries
    o, R = line.at(0)[:2]
    p.horn("Coil3", Line([(*(o + R[:, 1] * .15), .26), (*(o - R[:, 1] * .25 + (0, 0, .40)), .22), (*(o - R[:, 1] * .35 + (0, 0, .85)), .15)], up=R[:, 1]), 3, lambda i: ("rose", "rose", "pale", "pale")[i], .26, 10, edge=None)
    star = A([(np.cos(a) * r, np.sin(a) * r) for a, r in zip(np.arange(16) * np.pi / 8, (.68, .24, .50, .24) * 4)])
    b = p.light("Sun", LIGHT, p.hinge["Sun"], A([(0, 1, 0), (-1, 0, 0), (0, 0, 1)]), .075)
    b.outline((-.11, .11), star).outline((-.23, .23), star * .5)
    p.speck("Shards"), p.speck("HeadGlow"), p.speck("JawFace")
    for n in ("Lantern", "LanternGlow"):
        p.speck(n, (m, -1.8, 4.8))
    return p


if __name__ == "__main__":
    build().save()
