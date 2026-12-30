"""Pale grey cabinet on a plinth, .5 x .4 x 1.1 m, video of 24 December 2026 (WlmFC5Kps80)."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("cabinet_grey", PROTOTYPE + "cabinet_grey")
    m.box(-.32, .32, -.27, .27, -.4, .10, "concrete_light", "concrete_light")
    m.box(-.25, .25, -.20, .20, .10, 1.15, "box_grey")
    m.box(-.28, .28, -.23, .23, 1.15, 1.19, "box_grey")
    m.done(35)
