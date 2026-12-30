"""Localizer antenna of runway 35, fourteen elements across the extended centreline (AIP: IBGA 110.70, 07 08 11.80 N 073 11 18.80 W; on the satellite, a dark pad 35 m wide with two rows of
marks 3.3 m apart). The number of elements is counted on the marks; their height and colour are the usual ones of this antenna."""
from aptkit.mesh import PROTOTYPE, Mesh

N, STEP = 14, 2.35


def build(ap):
    m = Mesh("loc_array", PROTOTYPE + "loc_array")
    for i in range(N):
        x = (i - (N - 1) / 2) * STEP
        for y in (-1.45, 1.45):
            m.box(x - .16, x + .16, y - .16, y + .16, -.4, .06, "concrete")
            m.tube((x, y, .04), (x, y, 1.95), .028, "ant_red", 8)
        m.box(x - .035, x + .035, -1.75, 1.75, 1.93, 2.02, "ant_white")
        for k in range(7):                                                               # dipoles, longer at the back
            y, w = -1.60 + .53 * k, .66 - .055 * k
            m.box(x - w, x + w, y - .018, y + .018, 1.955, 1.99, "ant_red" if k % 2 else "ant_white")
    w = (N - 1) / 2 * STEP + .6
    m.box(-w, w, -1.95, -1.80, .0, .12, "metal_grey")
    m.box(w + .3, w + 1.1, -.5, .5, -.3, 1.35, "tin_white")
    m.done(35)
