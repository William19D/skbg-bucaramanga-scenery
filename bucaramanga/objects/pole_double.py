"""Two concrete poles side by side with three cross arms, 12.5 m, without a lamp: beside the gate of the air traffic building (Street View of August 2023)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("pole_double", PROTOTYPE + "pole_double")
    for x in (-.24, .24):
        m.tube((x, 0, -.8), (x, 0, 12.5), .185, "concrete_old", 12, .10)
        for z in (1.9, 3.1, 4.3):                                                                     # orange bands of the owner
            m.tube((x, 0, z), (x, 0, z + .09), .183, "pole_orange", 12, .182)
    for z, w in ((12.15, 1.25), (11.2, 1.1), (9.6, .9)):
        for y0 in (-.185, .085):
            m.box(-w, w, y0, y0 + .10, z, z + .10, "metal_grey")
        for x in (-w + .1, 0, w - .1):
            m.tube((x, .135, z + .08), (x, .135, z + .34), .05, "dark_grey", 8, .03)
    m.box(-.16, .16, .07, .31, 8.6, 9.0, "dark_grey")
    m.done(35)
