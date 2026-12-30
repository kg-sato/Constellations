"""_hover: what hangs in the air over or beside its creature instead of being stuck into it (the owner, 30 December: "alot of the pets, including the wolf have these accesories that are attached
wierdly to them. If it dosnt look correct attached just take it off and hover like how you did with the capybara"). _step.py asks here after the creature has put on its things.
One function for each creature, in the units of its recipe (x to its left, -y to the front, z up). A piece = hard faces of a thing that hang together; it is named by a box round its middle.
    a.lift(part, by=, tilt=, size=, motion=, parent=)       a part of its own, of the carved twin or new, goes where it hovers; its lights and its effect places go along
    a.take(name, part, lo, hi)                              pieces that were baked into a part become the part `name`; those of <part>Glow go to <name>Glow
    a.move(part, lo, hi, by=, tilt=, size=)                 pieces are seated better and stay in their part          a.drop(part, lo, hi)   mounts, straps and pins go
The pieces of a creature with their boxes:    python tools/art/turn.py tools/art/beasts_voxel/_step.py <Id> pieces"""
import numpy as np
from mathutils import Vector

import _blocks as K
import _fine as X
import beast_facets as F

A, LOW, HIGH = np.array, (-99, -99, -99), (99, 99, 99)


class Air:
    def __init__(self, b, clay, kept):
        """kept = how many faces of each part were there before the animal itself was put: the carved things"""
        self.b, self.parts, self.new, self.kept, self.grown = b, b.pet.parts, {}, kept, {m["part"] for m in clay.forms}
        self.lo, self.hi = np.full(3, 99.0), np.full(3, -99.0)                      # how far the things reached where they had been

    def was(self, V):
        self.lo, self.hi = np.minimum(self.lo, V.min(0)), np.maximum(self.hi, V.max(0))

    def pieces(self, part):
        """-> [(numbers of the faces, middle, lower corner, upper corner, colour)] of the hard pieces of a part"""
        p = self.parts[part]
        hard = [i for i, u in enumerate(p.uvs) if part not in self.grown or p.kind == "glow" or i < self.kept.get(part, 0) or not isinstance(u, (list, tuple))]
        V, out = A([tuple(q) for q in p.verts]).reshape(-1, 3), []
        _, at = np.unique(V.round(3), axis=0, return_inverse=True) if len(V) else (0, A([], int))
        for g in X.groups_of([[int(at.ravel()[i]) for i in p.faces[j]] for j in hard]):
            ids = [hard[i] for i in g]
            q = V[[i for j in ids for i in p.faces[j]]]
            lo, hi = q.min(0), q.max(0)
            out.append((ids, (lo + hi) / 2, lo, hi, np.mean([np.mean(np.reshape(p.cols[j], (-1, 3)), 0) for j in ids], 0)))
        return out

    def pick(self, part, lo, hi, grown=False):
        """grown = also what is not a hard piece: every face with its middle in the box"""
        if grown:
            p = self.parts[part]
            m = A([np.mean([tuple(p.verts[i]) for i in f], 0) for f in p.faces]).reshape(-1, 3)
            return np.flatnonzero(((m > A(lo)) & (m < A(hi))).all(1)).tolist()
        return [j for ids, mid, *_ in self.pieces(part) if (mid > A(lo)).all() and (mid < A(hi)).all() for j in ids]

    def out(self, part, ids):
        """takes faces out of a part -> [(corners, colours, picture places)]"""
        p, ids = self.parts[part], set(ids)
        got = [([tuple(p.verts[i]) for i in p.faces[j]], p.cols[j], p.uvs[j]) for j in sorted(ids)]
        if got:
            self.was(np.vstack([q for q, *_ in got]))
        for w in ("faces", "cols", "uvs"):
            setattr(p, w, [q for j, q in enumerate(getattr(p, w)) if j not in ids])
        return got

    def into(self, part, faces):
        p = self.parts[part]
        for q, c, u in faces:
            n = len(p.verts)
            p.verts += [Vector(v) for v in q]
            p.faces.append(tuple(range(n, n + len(q))))
            p.cols.append(c)
            p.uvs.append(u)

    def drop(self, part, lo=LOW, hi=HIGH):
        ids = self.pick(part, lo, hi)
        assert ids, "nothing to drop in " + part
        self.out(part, ids)

    def move(self, part, lo=LOW, hi=HIGH, by=(0, 0, 0), tilt=(0, 0, 0), size=1.0, about=None):
        faces = self.out(part, self.pick(part, lo, hi))
        assert faces, "nothing to move in " + part
        V = np.vstack([q for q, *_ in faces])
        o, M = (V.min(0) + V.max(0)) / 2 if about is None else A(about, float), K.turn(tilt) * A(size, float)
        self.into(part, [([tuple(M @ (A(v) - o) + o + by) for v in q], c, u) for q, c, u in faces])
        return o

    def make(self, name, parent="Body", motion="reign"):
        if name not in self.parts:
            self.b.part(name, parent, "part", motion, (0, 0, 0))
        self.new.setdefault(name, dict(parent=parent, motion=motion))

    def take(self, name, part, lo=LOW, hi=HIGH, parent=None, motion="reign", grown=False):
        self.make(name, parent or part, motion)
        for a, z in ((part, name), (part + "Glow", name + "Glow")):
            ids = self.pick(a, lo, hi, grown) if a in self.parts else []
            if ids:
                if z not in self.parts:
                    self.b.part(z, name, "glow", "glow", (0, 0, 0), self.parts[a].glow)
                self.into(z, self.out(a, ids))
                if a != part and not self.parts[a].faces:   # a light that has gone over whole
                    del self.parts[a]
        assert self.parts[name].faces, "nothing to take from " + part

    def lift(self, name, by=(0, 0, 0), tilt=(0, 0, 0), size=1.0, motion=None, parent=None):
        """name and the lights on it are turned about its middle and moved"""
        mine = [n for n, p in self.parts.items() if n == name or p.parent == name and p.kind != "part"]
        V = np.vstack([A([tuple(self.parts[n].verts[i]) for f in self.parts[n].faces for i in f]) for n in mine if self.parts[n].faces])
        self.was(V)
        o, M = (V.min(0) + V.max(0)) / 2, K.turn(tilt) * A(size, float)
        put = lambda q: M @ (A(tuple(q), float) - o) + o + by                                                   # noqa: E731
        for n in mine:
            for q in self.parts[n].verts:
                q[:] = put(q)
        spots = {**self.new.get(name, {}).get("spots", {}), **{e: put(self.b.emit[e]) for e, on in self.b.on.items() if on in mine}}
        for e in spots:
            self.b.emit[e] = Vector(spots[e])
        p = self.parts[name]
        self.new[name] = dict(parent=parent or p.parent, motion=motion or self.new.get(name, {}).get("motion") or p.motion, spots=spots)

    def done(self):
        """-> the parts that hover (they leave the creature, so that its box, its narrow head and its new face leave them alone), and what _finish.py has to know of them"""
        air, new = {}, {}
        for name, d in self.new.items():
            mine = [n for n, p in self.parts.items() if n == name or p.parent == name and p.kind != "part"]
            V = np.vstack([A([tuple(self.parts[n].verts[i]) for f in self.parts[n].faces for i in f]) for n in mine if self.parts[n].faces])
            at = (V.min(0) + V.max(0)) / 2                  # it turns about its own middle
            for n in mine:
                p = air[n] = self.parts.pop(n)
                new[n] = dict(parent=d["parent"], kind="part", motion=d["motion"], pivot=at) if n == name else dict(parent=name, kind=p.kind, motion=p.motion or ("glow" if p.kind == "glow" else "follow"), pivot=at)
        return air, new, {e: q for d in self.new.values() for e, q in d.get("spots", {}).items()}

    # -------------------------------------------------------------------------------------------- the same thing on many creatures
    def spear(self, part, lo, hi, name="Spear", gap=.75, k=.86, metal=None, motion="reign", by=(0, 0, 0)):
        """a broken spear stuck in the skin is pulled out: it hovers where it had been, its blade (which was inside) to the outside. lo, hi = the box that holds the middles of its four old pieces.
        -> its middle, the way it points, its length"""
        from beasts import _gear as G
        mine = [q for q in self.pieces(part) if len(q[0]) in (22, 44, 56) and (q[1] > A(lo)).all() and (q[1] < A(hi)).all()]
        shaft = [q for q in mine if len(q[0]) == 22]
        assert len(shaft) == 1, (part, [len(q[0]) for q in mine])
        p = self.parts[part]
        V = np.unique(A([tuple(p.verts[i]) for j in shaft[0][0] for i in p.faces[j]]).round(4), axis=0)
        way = np.linalg.svd(V - V.mean(0))[2][0]
        off = lambda q: np.linalg.norm(np.cross(q[1] - V.mean(0), way))                                         # noqa: E731
        mine = [q for q in mine if len(q[0]) != 44 or off(q) < .08]                  # the ring at the skin and the grip lie round the shaft
        assert len(mine) == 4, (part, [(len(q[0]), off(q)) for q in mine])
        t = (V - V.mean(0)) @ way
        near = min((q for q in mine if len(q[0]) == 44), key=lambda q: min(abs((q[1] - V.mean(0)) @ way - e) for e in (t.min(), t.max())))        # the iron ring at the skin
        way = way if (near[1] - V.mean(0)) @ way < 0 else -way
        long, wrap = float(np.abs((V - near[1]) @ way).max()) * k, next(q for q in mine if len(q[0]) == 56)[4] / .90
        self.out(part, [j for q in mine for j in q[0]])
        self.make(name, "Body" if part == "Tail" and name not in self.parts else self.parts[name].parent if name in self.parts else part, motion)
        tip, metal = near[1] + way * (gap + long * .92) + by, metal or G.IRON
        self.b.put(name, G.spear(tip, way, long, G.WOOD, tuple(np.clip(wrap, 0, 255)), metal, .02), studs=False)
        side, r = X.unit(np.cross(way, (0, 1.0, 0) if abs(way[1]) < .9 else (1.0, 0, 0))), long * .032
        self.b.solid(name, [F.loft([tip - way * .02, tip + way * long * .07, tip + way * long * .30], [(r * 1.7, r * 1.3), (r * 3.3, r * 1.5), 0], 4, side, 0)], tuple(G.ink(metal, .75)))
        return tip - way * long * .4, way, long

    def pole(self, part, z, faces=20, lo=LOW, hi=HIGH):
        """the pole of a banner (it has so many faces) ends at the height z, under its cloth: its foot had been stuck into the back"""
        p = self.parts[part]
        ids = [q[0] for q in self.pieces(part) if len(q[0]) == faces and (q[1] > A(lo)).all() and (q[1] < A(hi)).all()]
        assert len(ids) == 1, "%d poles in %s" % (len(ids), part)
        ids = ids[0]
        at = sorted({i for j in ids for i in p.faces[j]})
        V = A([tuple(p.verts[i]) for i in at])
        low = V[:, 2] < V[:, 2].mean()
        a, top = V[low].mean(0), V[~low].mean(0)
        go = (top - a) * (z - a[2]) / (top[2] - a[2])
        for i, q in zip(at, low):
            if q:
                p.verts[i] = Vector(A(tuple(p.verts[i])) + go)


def show(a):
    for n, p in a.parts.items():
        got = a.pieces(n)
        print("PIECES", n, "parent", p.parent, "motion", p.motion, len(got))
        for ids, _, lo, hi, c in sorted(got, key=lambda q: -len(q[0]))[:40]:
            print("PIECES     %4d" % len(ids), lo.round(2), hi.round(2), c.round(0))


# ------------------------------------------------------------------------------------------------ the creatures

def LunarWolf(a):
    """the crescent stood on its brow on one point, in an iron setting"""
    a.drop("Head", (-.5, -4, 4.8), (.5, -2.8, 5.7))
    a.lift("Crescent", (0, -.05, .45), motion="reign")


def AngelCapybara(a):
    """the shield before its breast touched it only with its upper edge; the straps over the shoulder plates ended in the air"""
    for n in ("Body", "BodyGlow"):
        a.move(n, (-.7, -3, 1.5), (.7, -2.4, 3.3), (0, -.07, 0), (12, 0, 0), about=(0, -2.5, 3.0))
    for n in ("LegFL", "LegFR"):
        a.drop(n, (-3, -2, 3.1), (3, 0, 4))


def AriesRam(a):
    """the fleece had swallowed most of the collar and half of the bell"""
    a.move("Body", (-1, -3, 3.6), (1, -.4, 5.2), size=1.16, by=(0, -.06, .02))
    a.lift("Bell", (0, -.36, -.26))                                  # on the collar, below the chin


def BalloonPiglet(a):
    """the plates on the haunches cut through the flukes of the anchor, those on the shoulders stood off the skin"""
    for n, s in (("LegFL", 1), ("LegFR", -1)):
        a.move(n, by=(-.13 * s, 0, 0))
    for n, s in (("LegHL", 1), ("LegHR", -1)):
        a.move(n, by=(-.06 * s, .40, 0))
    a.move("Anchor", by=(.05, -.10, 0))


def BygoneDodo(a):
    """the hourglass hung inside its lower beak; the stone shells stood off its hips"""
    a.drop("Glass", (-1, -4, 5.25), (1, -2, 6))              # the links it hung from
    a.lift("Glass", (0, .10, -.80), motion="float")
    for s in (1, -1):
        for n in ("Body", "BodyGlow"):
            a.move(n, (-3 if s < 0 else 1, 1, 4.6), (-1 if s < 0 else 3, 2.4, 5.9), by=(-.03 * s, -.20, -.02))


def ClockworkCuckoo(a):
    """the roof stood in its back on two posts"""
    a.drop("Gable", (-1.2, .3, 5), (1.2, .9, 7.9))
    a.lift("Gable", (0, 0, .22), motion="float")


def CoilSnail(a):
    """the banner stood in its tail on the foot of its pole"""
    a.take("Banner", "Body", (-.6, 2.35, 1), (.6, 2.95, 6.5))
    a.drop("Banner", (-1, 2, 1), (1, 3, 1.5))
    a.pole("Banner", 2.80)
    a.lift("Banner", (0, .40, -.30))


def CometTadpole(a):
    """a harpoon stuck in its brow, the chain hung from it before the eye"""
    mid, way, long = a.spear("Head", (-1.9, -1.8, 4.5), (-.7, -.95, 6.4), "Harpoon")
    a.take("Harpoon", "Head", (-2, -1.6, 4.1), (-1, -1, 5.5))                          # its chain goes along
    a.move("Harpoon", (-2, -1.6, 4.1), (-1.1, -1, 5.5), by=way * .75 + (0, 0, .10))


def CrownQuetzal(a):
    """the crown with its plumes cut into the ruff"""
    a.lift("Crown", (0, -.55, .35), motion="reign")


def DawnFalcon(a):
    """the disc of the sun stood on the hood between two stiff feathers: they go with it"""
    a.take("Sun", "Head", (-3, -3, 9.68), (3, 3, 20), motion="reign", grown=True)
    a.lift("Sun", (0, 0, .55), motion="reign")


def DaybreakSunfish(a):
    """a spear stuck in its flank"""
    from beasts import _gear as G
    a.spear("Body", (-3, 1.4, 6.4), (-1, 2.4, 8.2), metal=G.GOLD, by=(-.25, 0, -1.0))          # clear of the clouds that sail round it


def DeepjawCroc(a):
    """the ship's wheel cut through the tail and its spikes"""
    a.lift("Helm", (0, 0, 2.55), size=.85, motion="reign")


def DewdropCapybara(a):
    """the diadem stood off its forehead like a visor"""
    a.take("Crown", "Head")
    a.lift("Crown", (0, .85, .92), (-16, 0, 0), .72)


def DipperPelican(a):
    """the bag for its star charts hung before the belly without touching it, the feathers had swallowed its belt"""
    a.move("Bag", (-1, -1, 2), (1, 1, 4.6), size=1.09)
    a.move("Bag", (-1, -2.6, 2), (1, -1.7, 3.6), (0, .92, -.42), (40, 0, 0))


def DuneCamel(a):
    """the banner stood in the back of its second hump"""
    a.drop("Banner", (-1, 2, 4.4), (1, 3.2, 4.7))
    a.pole("Banner", 5.35)
    a.lift("Banner", (0, .42, .30), motion="reign")


def DustArmadillo(a):
    """a spear stuck in its shell"""
    a.spear("Body", (-2.2, .4, 4.6), (-.7, 1.5, 6.4))


def EmberWyrm(a):
    """the neck had swallowed the sides of its two rings: bars seemed to hang before it"""
    a.move("Neck", (-.1, -.5, 5), (.1, -.2, 6), size=1.16)
    a.move("Neck", (-.4, -1.6, 4.6), (.4, -1.2, 5.3), by=(0, -.17, -.05))


def FrozenHydra(a):
    """a spear stuck in its back; the necks had swallowed their silver collars, so that the chains hung from nothing"""
    a.spear("Body", (.4, 0, 3.9), (1.8, .8, 6))
    a.move("Neck", size=1.10)
    for n, y, k in (("NeckL", -2.3, 1.45), ("NeckR", -3.2, 1.13)):
        a.move(n, (-4, y, 3), (4, -1, 6), size=k)
        a.move(n, (-4, -5, 2), (4, y, 6), by=(0, -.13 if k < 1.2 else -.34, 0))


def GalaxyShark(a):
    """a harpoon stuck in its back"""
    a.spear("Spear", (-3, -1, 3.9), (0, 2, 7))


def GravitonHippo(a):
    """the great discs stood on its flanks like wheels, half of their rims in the skin"""
    for s, n in ((1, "WhirlL"), (-1, "WhirlR")):
        a.take(n, "Body", (-3 if s < 0 else 1.4, -.6, 1.9), (-1.4 if s < 0 else 3, 1.4, 4), motion="float")
        a.lift(n, (.64 * s, 0, .14), (0, -7 * s, 0), (.5, .84, .84))


def HopliteBoar(a):
    """the shoulder had swallowed half of the shield"""
    a.lift("Shield", (.72, -.12, .10), motion="float")


def KaleidoChameleon(a):
    """the stars of tiles were glued to its flanks: they hover beside them as its other tiles do"""
    for s, n in ((1, "SignL"), (-1, "SignR")):
        a.take(n, "Body", (.8 if s > 0 else -2, -.6, 2.6), (2 if s > 0 else -.8, 1.6, 4.2), motion="float")
        a.lift(n, (.74 * s, -.20, .14))


def LavaTortoise(a):
    """two spears stuck in its shell"""
    a.spear("Body", (-3.4, -2.9, 4), (-1.4, -1, 6), "Spears", motion="float")
    a.spear("Body", (.9, 1.6, 4.1), (2, 3.3, 5.8), "Spears", motion="float")


def LeafsailAnt(a):
    """four captured spears stuck in its hind body"""
    for x in (1, -1):
        a.take("Spears", "Tail", (.8 if x > 0 else -3, 2.9, 5), (3 if x > 0 else -.8, 5.6, 7), motion="float")
        for y0, y1, lean in ((4.05, 5.6, .85), (2.9, 4.05, .62)):
            box = (0 if x > 0 else -3, y0, 4.8), (3 if x > 0 else 0, y1, 7)
            a.pole("Spears", 5.0, 16, *box)
            a.move("Spears", *box, by=1.30 * X.unit((x * .42, lean, 1)))


def LightningGriffin(a):
    """the ball of lightning lay in the cuff of its foreleg"""
    a.lift("Orb", (1.18, -.45, 6.35), motion="spin", parent="Head")


def LoomSpider(a):
    """the crown was larger than the head it stood on"""
    a.take("Crown", "Head", (-2, -4.2, 5.9), (2, -1.8, 8), motion="float")
    a.lift("Crown", (0, -.28, .34), size=.9)                      # the web stands close behind it


def LunaMoth(a):
    """the diadem stood off its forehead"""
    a.take("Crown", "Head")
    a.lift("Crown", (0, -.27, .44), (-34, 0, 0), .68)                       # lies over the head, before the antennae


def MarbleCerberus(a):
    """the pieces of the ruin lay on its back"""
    for n, s in (("Ruins", 1), ("Ruins2", -1)):
        a.lift(n, (.18 * s, 0, .56))


def NebulaDragon(a):
    """the plates on shoulders and haunches stood off the skin"""
    for n, s in (("LegFL", 1), ("LegFR", -1), ("LegHL", 1), ("LegHR", -1)):
        a.move(n, by=(-.13 * s, 0, 0))


def PrismFox(a):
    """a splinter of light and its silver ring were stuck into the forehead, beside each other"""
    a.take("Prism", "Head")
    a.lift("Prism", (0, .10, .72), (-16, 0, 0), 1.1)


def RainbowPegasus(a):
    """the mask stood off its nose"""
    for n in ("Head", "HeadGlow"):
        a.move(n, (-2, -5, 6), (2, -3, 8), (0, -.09, 0), (7, 0, 0), about=(0, -3.6, 6.9))


def RelicPlesio(a):
    """the horns grew through the crown"""
    a.take("Crown", "Head", (-1, -5.8, 11.1), (1.2, -3.8, 12.6))
    a.lift("Crown", (0, -.22, .85), size=.93)


def RimeWolf(a):
    """two arrows stuck in its back"""
    from beasts import _gear as G
    a.make("Arrows", "Body", "float")
    for lo, hi, out, at, long in (((0, 0, 3), (3, 2, 5), (.98, .85, .92), (.88, .75, 3.35), 1.5), ((-3, 0, 3), (0, 2.5, 5), (-.89, .55, 1.37), (-.79, 1.45, 3.45), 1.35)):
        a.drop("Body", lo, hi)
        d = X.unit(out)
        tip = A(at) + d * (.80 + long)
        a.b.put("Arrows", G.arrow(tip, d, long, feathers=(214, 44, 52), deep=0), studs=False)
        a.b.solid("Arrows", [F.loft([tip - d * .04, tip + d * .06, tip + d * .34], [(.05, .04), (.11, .05), 0], 4, X.unit(np.cross(d, (0, 0, 1.0))), 0)], tuple(G.ink(G.IRON, .75)))


def RingletSeal(a):
    """a spear stuck in its back"""
    from beasts import _gear as G
    a.spear("Body", (.95, .6, 2.4), (2.5, 1.7, 5), metal=G.GOLD)


def SabreCub(a):
    """a spear stuck in its shoulder"""
    a.spear("Body", (.3, -2, 4.4), (2.2, 0, 7), by=(.62, -.10, .10))


def SeleneSwan(a):
    """the crown lay on her head like a lid"""
    a.lift("Crown", (0, 0, .48), motion="reign")


def SingularitySerpent(a):
    """the horns grew through the crown"""
    a.take("Crown", "Head", (-.9, -2.8, 7.8), (.9, -1, 9.3))
    a.lift("Crown", (0, -.10, .58))


def SkyChick(a):
    """the breast had swallowed the cord of its necklace and half of the claws on it"""
    a.move("Body", (-.2, -1.4, 3.6), (.2, -1, 4.1), size=1.10, about=(0, -1.17, 3.84))
    a.move("Body", (-.6, -2.1, 3.3), (.6, -1.7, 4), by=(0, -.12, -.20))


def SkyUnicorn(a):
    """the banner stood in its back on the foot of its pole"""
    a.drop("Banner", (-1, .9, 3.8), (1, 1.4, 4.2))
    a.pole("Banner", 4.45)
    a.lift("Banner", motion="reign")


def SnowPenguin(a):
    """the banner stood in its back on the foot of its pole"""
    a.drop("Banner", (-1.5, 1, 3), (0, 1.6, 3.4))
    a.pole("Banner", 4.55)
    a.lift("Banner", (0, .30, .10), motion="reign")


def SpiralNautilus(a):
    """a spear stuck in its shell"""
    a.spear("Body", (.95, 2.5, 6.2), (3.3, 4, 8.6))


def SunfurMonkey(a):
    """the diadem stood off its forehead; the disc of the sun cut through the fur of its back"""
    a.take("Crown", "Head")
    a.lift("Crown", (0, .09, .48), (-28, 0, 0), .72)                       # lies over the head, before the mane
    a.lift("Halo", (0, 1.02, 3.2), (10, 0, 0), .60, "float")                     # above the fur and before the staff, which sways with the tail


def SunrisePeacock(a):
    """the crown was larger than the head it stood on"""
    a.take("Crown", "Head", (-.8, -2.8, 7.1), (.8, -1.1, 8.4))
    a.lift("Crown", (0, -.08, .48))


def TaurusBull(a):
    """the ring with the star stood on its forelock on one point; the fleece had swallowed the girdle and the gold seam behind it, only loose bars looked out: both go, with their stones"""
    a.lift("Crown", (0, .08, .62))
    a.drop("Body", (-.3, -.6, 3), (.3, .3, 3.8))
    for n in ("Body", "BodyGlow"):
        for s in (1, -1):
            a.drop(n, (1.1 if s > 0 else -3, -.6, 2.3), (3 if s > 0 else -1.1, -.1, 4.5))


def TeslaEel(a):
    """a spear stuck in its coil"""
    from beasts import _gear as G
    a.spear("Tail", (1.7, 1.5, 1.5), (3.4, 2.8, 4.7), metal=G.GOLD, by=(.10, .05, .14))


def UmbraRaven(a):
    """the ring of the eclipse cut through its crest and its ruff"""
    a.lift("Halo", (0, 1.55, .75))


def ZenithGiraffe(a):
    """the antlers grew through the lamps that hang from them"""
    for n in ("LanternL", "LanternR"):
        a.lift(n, (0, -.10, -1.0))


ALL = {n: f for n, f in list(globals().items()) if n[0].isupper() and n != "Air" and getattr(f, "__module__", "") == __name__}
