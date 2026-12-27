"""WinterEggSmall: the Winter Egg without its nest, for the rows of three and ten. Same parts, hinges, spots and front as WinterEgg, a third of its triangles.
MOVE and EFFECT: as WinterEgg."""
from beasts import WinterEgg


def build():
    return WinterEgg.build("WinterEggSmall", nest=False)
