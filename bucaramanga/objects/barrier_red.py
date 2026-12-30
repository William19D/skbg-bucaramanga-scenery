"""Water barrier, red or orange, 1.9 m (videos of December 2026: rows of them in the grass beside exit A)."""
from aptkit.mesh import PROTOTYPE, Mesh


def one(m, y, mat):
    a, b = y + .02, y + 1.88
    m.hexa([(-.26, a, 0), (.26, a, 0), (.26, b, 0), (-.26, b, 0)], [(-.20, a, .32), (.20, a, .32), (.20, b, .32), (-.20, b, .32)], mat)
    m.hexa([(-.20, a, .32), (.20, a, .32), (.20, b, .32), (-.20, b, .32)], [(-.09, a, .58), (.09, a, .58), (.09, b, .58), (-.09, b, .58)], mat)
    m.box(-.09, .09, a, b, .58, 1.0, mat, mat)
    for q in (.42, 1.22):
        m.box(-.27, .27, y + q, y + q + .28, .0, .09, "void", "void")


def build(ap):
    m = Mesh("barrier_red", PROTOTYPE + "barrier_red")
    one(m, 0, "water_red")
    one(m, 1.95, "water_orange")
    m.done()
