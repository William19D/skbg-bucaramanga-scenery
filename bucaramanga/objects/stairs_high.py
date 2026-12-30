"""Concrete stairs to the hut on the hill, 1.2 m wide, 3.0 m high, video of 24 December 2026 (WlmFC5Kps80) and satellite. They climb towards +y from the origin."""
from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("stairs_high", PROTOTYPE + "stairs_high")
    n, rise, run, w = 14, 3.0, 6.6, .60
    for i in range(n):
        a, b, z = run * i / n, run * (i + 1) / n, rise * (i + 1) / n
        m.box(-w, w, a, b + .02, z - rise / n - .25, z, "concrete_light", "kerb_pale")
    m.box(-w - .05, w + .05, -1.0, .02, -.25, .06, "concrete_light", "kerb_pale")
    for x in (-w - .14, w + .02):
        m.hexa([(x, 0, -.30), (x + .12, 0, -.30), (x + .12, run, rise - .30), (x, run, rise - .30)], [(x, 0, .12), (x + .12, 0, .12), (x + .12, run, rise + .10), (x, run, rise + .10)], "concrete_light")
    m.box(-w - .05, w + .05, run, run + 1.0, rise - .35, rise + .01, "concrete_light", "kerb_pale")
    m.done(35)
