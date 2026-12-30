"""Wooden hut on the hill beside the strip, 2.4 x 2.3 x 2.2 m, video of 24 December 2026 (WlmFC5Kps80) and satellite: reddish boards below, windows above, flat sheet roof that hangs over. Front towards -y."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("garita", PROTOTYPE + "garita")
    m.box(-1.5, 1.5, -1.5, 1.5, -.6, .06, "concrete_light", "concrete_light")
    m.box(-1.15, 1.15, -1.1, 1.1, .06, 1.08, "wood_red")
    m.box(-1.10, 1.10, -1.05, 1.05, 1.08, 2.05, "glass_dark")
    for x in (-1.12, -.42, .28, 1.12):
        for y in (-1.07, 1.07):
            m.box(x - .045, x + .045, y - .045, y + .045, 1.08, 2.05, "wood_red")
    for y in (-.36, .36):
        for x in (-1.12, 1.12):
            m.box(x - .045, x + .045, y - .045, y + .045, 1.08, 2.05, "wood_red")
    m.hexa([(-1.5, -1.5, 2.05), (1.5, -1.5, 2.05), (1.5, 1.5, 2.18), (-1.5, 1.5, 2.18)], [(-1.5, -1.5, 2.12), (1.5, -1.5, 2.12), (1.5, 1.5, 2.25), (-1.5, 1.5, 2.25)], "band_white", "roof_zinc")
    m.done(35)
