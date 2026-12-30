"""Stop sign (PARE), octagon of .75 m on a white post (Street View of August 2023: its white back with a bar is seen from the access road; the front is the national one)."""
import math

from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("sign_pare", PROTOTYPE + "sign_pare")
    c, r = 2.35, .405
    m.tube((0, -.035, -.5), (0, -.035, 2.70), .028, "band_white", 8)
    ring = lambda q, y: [(q * math.cos(math.pi / 8 + k * math.pi / 4), y, c + q * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    m.face(ring(r, .008)[::-1], "band_white")
    m.face(ring(r - .025, .012)[::-1], "ant_red")
    m.face(ring(r, -.004), "band_white")
    a, b = ring(r, .008), ring(r, -.004)
    for i in range(8):
        j = (i + 1) % 8
        m.face([a[i], a[j], b[j], b[i]], "band_white")
    m.box(-.30, .30, -.03, -.005, c - .025, c + .025, "metal_grey", "metal_grey")
    m.text("PARE", .315, (0, .016, c), (0, 1, 0), "band_white", bold=.010)
    m.done()
