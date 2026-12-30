"""Lattice post of the power line with a pointed top, two cross arms and two transformers, 11 m, on the meadow east of the access road (Street View of August 2023; its foot is seen on the satellite)."""
import math

from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m, H, w = Mesh("portal_electric", PROTOTYPE + "portal_electric"), 9.4, .62
    c = [(-w, -w * .6), (w, -w * .6), (w, w * .6), (-w, w * .6)]
    for x, y in c:
        m.box(x - .2, x + .2, y - .2, y + .2, -.6, .15, "concrete_old", "concrete_old")
        m.tube((x, y, .1), (x, y, H), .045, "rail_galv", 4)
        m.tube((x, y, H), (0, y, H + 1.7), .035, "rail_galv", 4)
    n = 9
    for i in range(n):
        a, b = .15 + (H - .15) * i / n, .15 + (H - .15) * (i + 1) / n
        for k in range(4):
            p, q = c[k], c[(k + 1) % 4]
            p, q = (p, q) if (i + k) % 2 else (q, p)
            m.tube((*p, a), (*q, b), .02, "rail_galv", 3, caps=False)
            m.tube((*p, b), (*q, b), .02, "rail_galv", 3, caps=False)
    m.tube((0, -w * .6, H + 1.7), (0, w * .6, H + 1.7), .03, "rail_galv", 5)
    for z, r in ((H - .15, 1.75), (H - 2.4, 1.45)):
        for y in (-w * .6 - .05, w * .6 + .05):
            m.box(-r, r, y - .04, y + .04, z, z + .09, "rail_galv")
        for x in (-r + .12, -r * .35, r * .35, r - .12):
            m.tube((x, w * .6 + .05, z + .09), (x, w * .6 + .05, z + .42), .055, "dark_grey", 8, .035)
    for x in (-.34, .34):
        m.tube((x, 0, 4.7), (x, 0, 5.75), .30, "light_grey", 14)
        m.tube((x, 0, 5.75), (x, 0, 6.05), .04, "dark_grey", 6)
    m.box(-w, w, -w * .6, w * .6, 4.6, 4.7, "metal_grey")
    m.done(35)
