"""Open shelter with a slatted roof beside the public road of the western side, 3 x 6 m (satellite 2026; its height is supposed). Long side towards +y."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("pergola", PROTOTYPE + "pergola")
    for x in (-1.4, 1.4):
        for y in (-2.9, 0, 2.9):
            m.box(x - .07, x + .07, y - .07, y + .07, -.5, 2.3, "wood_pole")
        m.box(x - .06, x + .06, -3.15, 3.15, 2.3, 2.46, "wood_pole")
    for i in range(11):
        y = -3.0 + .6 * i
        m.box(-1.75, 1.75, y - .10, y + .10, 2.44, 2.56, "kerb_pale", "kerb_pale")
    m.box(-1.0, 1.0, -1.6, -1.2, .42, .48, "wood_pole")
    m.box(-1.0, 1.0, 1.2, 1.6, .42, .48, "wood_pole")
    for y in (-1.4, 1.4):
        for x in (-.8, .8):
            m.box(x - .05, x + .05, y - .15, y + .15, -.3, .42, "wood_pole")
    m.done(35)
