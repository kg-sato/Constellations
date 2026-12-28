"""What a colour looks like in the game: the light of the hub and of three reveal worlds, fitted to screenshots of coloured balls (28 December 2026).
In Blender: no lamps and no world light. Give every corner the colour seen(...) as Emission (strength 1) with view transform Standard, exposure 0, gamma 1: the
picture then shows the screen of the game, without cast shadows. (A byte colour attribute takes the numbers as they are; a float one wants them linear.) sunlit = 0 for a corner that the sun does not reach (one ray towards SUN[place] tells it).
    normals  n x 3, colours n x 3 in 0..255 as in COLOR_0 (times the mottled picture, about .9), both numpy arrays -> n x 3 in 0..255
Axes as in Roblox: x, y up, z (front of a creature = -z). A creature may stand in any direction: turn the normals about y to see it from its light and its dark side.
Error against the screenshots, middle one: hub 5, Sacred 3, Common 4, Epic 6 of 255."""
import numpy as np

CURVE = [2.2415, 0.3819, 2.7334, 0.6975, 0.2078, 0.3199, 0.1414]   # the film curve (a, b, c, d, e), contrast, saturation: the same everywhere
# light from everywhere, more on what looks up, more on what looks down, sun: red, green, blue each
LIGHT = {
    "hub": np.array([[0.3731, 0.5294, 0.6642], [-0.0259, -0.0907, -0.149], [0.096, 0.1258, 0.2223], [0.7761, 0.9793, 1.2329]]),
    "Sacred": np.array([[0.3857, 0.2994, 0.3727], [0.0009, 0.0039, 0.007], [0.0669, 0.0619, 0.063], [0.4875, 0.4674, 0.4678]]),
    "Common": np.array([[0.2797, 0.208, 0.4117], [0.0032, 0.0018, 0.0034], [0.0444, 0.0423, 0.0398], [0.6043, 0.5862, 0.6465]]),
    "Epic": np.array([[0.1115, 0.1013, 0.4147], [0.0071, 0.0037, 0.0227], [0.0552, 0.0565, 0.0759], [0.5296, 0.5341, 0.6683]]),
}
SUN = {
    "hub": np.array([-0.3635, 0.8775, 0.3129]),
    "Sacred": np.array([-0.2458, 0.9174, 0.3129]),
    "Common": np.array([0.4749, 0.8225, 0.3129]),
    "Epic": np.array([0.2458, 0.9174, 0.3129]),
}


def seen(normals, colours, place="hub", sunlit=1.):
    n, c = np.asarray(normals, float), np.asarray(colours, float) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    around, up, down, sun = LIGHT[place]
    x = c * (around + np.clip(n[:, 1:2], 0, 1) * up + np.clip(-n[:, 1:2], 0, 1) * down + (np.clip(n @ SUN[place], 0, 1) * sunlit)[:, None] * sun)
    a, b, p, q, r, contrast, saturation = CURVE
    x = np.clip(x * (a * x + b) / (x * (p * x + q) + r), 0, 1)
    x = np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
    x = .5 + (x - .5) * (1 + contrast)
    grey = (x @ (.299, .587, .114))[:, None]
    return np.clip(grey + (x - grey) * (1 + saturation), 0, 1) * 255


if __name__ == "__main__":
    faces = {"top": (0, 1, 0), "side to the sun": None, "side away from it": None, "underside": (0, -1, 0)}
    for place in LIGHT:
        h = SUN[place] * (1, 0, 1) / np.hypot(SUN[place][0], SUN[place][2])
        faces["side to the sun"], faces["side away from it"] = h, -h
        print(place)
        for grey in (255, 200, 184, 168, 150):
            print("  paint %3d:" % grey, "  ".join("%s %s" % (k, seen([v], [(grey,) * 3], place)[0].round().astype(int).tolist()) for k, v in faces.items()))
