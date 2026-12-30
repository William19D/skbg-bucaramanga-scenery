"""White cabinet with a tilted plate at the foot of the wind sock of runway 35, video of 24 December 2026 (WlmFC5Kps80)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("sock_cabinet", PROTOTYPE + "sock_cabinet")
    m.box(-.30, .30, -.25, .25, -.3, .08, "concrete_light", "concrete_light")
    m.box(-.24, .24, -.18, .18, .08, .98, "tin_white")
    m.box(-.16, .16, -.10, .10, .96, 1.14, "tin_white")
    m.hexa([(-.40, -.36, .98), (.40, -.36, .98), (.40, .30, 1.28), (-.40, .30, 1.28)], [(-.40, -.38, 1.01), (.40, -.38, 1.01), (.40, .28, 1.31), (-.40, .28, 1.31)], "tin_white")
    m.done(35)
