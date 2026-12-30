"""Weather instrument beside the middle of the runway, video of 24 December 2026 (WlmFC5Kps80): pale cabinet, pole with three pairs of short arms, small box and T beside it; its white pad is seen on the satellite."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("scatter_unit", PROTOTYPE + "scatter_unit")
    m.box(-2.2, 2.0, -1.7, 1.7, -.4, .05, "concrete_light", "concrete_light")
    m.box(-.22, .22, -.20, .20, .05, 1.42, "tin_white")
    m.tube((0, 0, 1.4), (0, 0, 2.78), .028, "ant_white", 7)
    for z in (1.62, 2.18, 2.72):
        m.tube((-.44, 0, z - .06), (.44, 0, z - .06), .020, "ant_white", 6)
        for x in (-.46, .46):
            m.tube((x, 0, z - .08), (x * 1.06, 0, z + .08), .042, "ant_white", 8)
    m.tube((1.35, .3, 0), (1.35, .3, 1.35), .022, "pole_grey", 6)
    m.box(1.20, 1.50, .20, .40, .30, .72, "box_grey")
    m.tube((1.75, -.8, 0), (1.75, -.8, .95), .024, "ant_white", 6)
    m.tube((1.40, -.8, .55), (2.10, -.8, .55), .024, "ant_white", 6)
    m.done(35)
