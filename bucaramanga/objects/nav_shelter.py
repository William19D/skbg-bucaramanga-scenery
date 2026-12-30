"""Shelter of the glide path and the DME, video of 24 December 2026 (WlmFC5Kps80): 4.65 x 3 x 2.5 m, front in three upright stripes, red, white and red, flat roof with a white edge, grey cabinet with pipes in the middle, a door and a small unit on its north side,
white cabinet at its south corner. Front towards -y; +x is north."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("nav_shelter", PROTOTYPE + "nav_shelter")
    m.box(-3.0, 3.0, -2.1, 2.0, -.6, .12, "concrete_light", "concrete_light")
    x, y, h = 2.32, 1.5, 2.42
    for a, b, c in ((-x, -x + 1.55, "ant_red"), (-x + 1.55, x - 1.55, "tin_white"), (x - 1.55, x, "ant_red")):
        m.box(a, b, -y, y, .12, h, c)
    m.box(-x - .14, x + .14, -y - .16, y + .14, h, h + .14, "tin_white")
    m.box(-.42, .42, -y - .24, -y, .30, 1.42, "box_grey")
    m.box(-.36, .36, -y - .255, -y - .235, .38, 1.34, "light_grey")
    for a in (-.25, 0, .25):
        m.tube((a, -y - .12, .05), (a, -y - .12, .32), .025, "pole_grey", 6)
    m.tube((.18, -y - .012, 1.90), (.18, -y - .001, 1.90), .19, "box_grey", 18)
    m.box(x, x + .035, -.55, .40, .14, 2.12, "light_grey")
    m.box(x + .03, x + .07, .24, .30, 1.05, 1.16, "metal_dark")
    m.box(x, x + .42, .70, 1.32, 1.05, 1.62, "light_grey")
    m.box(x + .415, x + .43, .78, 1.24, 1.12, 1.55, "grille")
    m.box(-x - .62, -x - .14, -y - .10, -y + .38, .12, 1.75, "tin_white")
    m.tube((1.9, 1.1, h), (1.9, 1.1, h + 2.1), .035, "pole_grey", 8)
    m.tube((1.9, 1.1, h + 2.1), (1.9, 1.1, h + 3.3), .06, "ant_white", 10)
    m.done(35)
