"""Small open roof of grey-blue sheet, 3.7 x 4.0 m, beside the gate of the service road (satellite of December 2026; posts and height supposed)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("roof_small", PROTOTYPE + "roof_small")
    for x in (-1.6, 1.6):
        for y in (-1.75, 1.75):
            m.box(x - .04, x + .04, y - .04, y + .04, -.5, 2.42 + .05 * (y > 0), "metal_grey", "metal_grey")
    for y in (-1.75, 1.75):
        m.box(-1.75, 1.75, y - .03, y + .03, 2.36 + .05 * (y > 0), 2.44 + .05 * (y > 0), "metal_grey", "metal_grey")
    m.hexa([(-1.85, -2.0, 2.44), (1.85, -2.0, 2.44), (1.85, 2.0, 2.50), (-1.85, 2.0, 2.50)], [(-1.85, -2.0, 2.48), (1.85, -2.0, 2.48), (1.85, 2.0, 2.54), (-1.85, 2.0, 2.54)], "sheet_wall")
    m.done()
