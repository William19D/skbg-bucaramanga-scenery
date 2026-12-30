"""No parking: white disc with a red ring, black P and red bar, .60 m, on a white post (Street View of August 2023, lawn between the car park and the terminal)."""
import math

from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("sign_no_parking", PROTOTYPE + "sign_no_parking")
    c, r, n = 2.30, .30, 24
    m.tube((0, -.035, -.5), (0, -.035, 2.55), .026, "band_white", 8)
    ring = lambda q, y: [(q * math.cos(k * math.tau / n), y, c + q * math.sin(k * math.tau / n)) for k in range(n)]
    m.face(ring(r, .008)[::-1], "ant_red")
    m.face(ring(r - .055, .012)[::-1], "band_white")
    m.face(ring(r, -.004), "band_white")
    m.text("P", .40, (0, .016, c), (0, 1, 0), "ink_black", bold=.010)
    k = (r - .05) * math.sqrt(.5)
    w = .024
    m.face([(-k + w, .021, c - k - w), (-k - w, .021, c - k + w), (k - w, .021, c + k + w), (k + w, .021, c + k - w)], "ink_red")
    m.done()
