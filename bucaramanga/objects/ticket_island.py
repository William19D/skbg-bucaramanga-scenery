"""Kerb island in yellow and black with the ticket machine of the car park (Street View of March 2023): orange box under a grey arched hood, a second orange box with the boom. 5 m along +y;
the cars go in along +y. The boom stands open."""
import math

from aptkit.mesh import PROTOTYPE, Mesh


def build(ap):
    m = Mesh("ticket_island", PROTOTYPE + "ticket_island")
    n, L, w = 12, 5.0, .34
    for i in range(n):
        a, b = L * i / n, L * (i + 1) / n
        m.box(-w, w, a, b, -.3, .17, "kerb_yellow" if i % 2 == 0 else "body_black", "kerb_yellow" if i % 2 == 0 else "body_black")
    m.box(-w + .10, w - .10, .10, L - .10, .17, .185, "concrete_old", "concrete_old")
    y0, y1 = 1.05, 1.85                                                                              # machine with the hood
    m.box(-.24, .24, y0 + .10, y1 - .10, .15, 1.42, "pole_orange", "pole_orange")
    m.box(-.245, .245, y0 + .24, y1 - .24, .98, 1.24, "body_black")
    m.box(-.28, .28, y0 + .06, y1 - .06, .15, .26, "concrete", "concrete")
    k = [(-.32 * math.cos(t), 1.18 + .52 * math.sin(t)) for t in [math.pi * j / 10 for j in range(11)]]
    k = [(-.32, .15)] + k + [(.32, .15)]
    for (xa, za), (xb, zb) in zip(k, k[1:]):
        m.double([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], "sheet_back")
    m.box(-.17, .17, 3.62, 3.94, .15, 1.10, "pole_orange", "pole_orange")                             # box of the boom
    m.box(-.10, .10, 3.605, 3.635, .84, 1.00, "body_black")
    m.tube((-.185, 3.78, 1.0), (-.185, 3.62, 3.95), .035, "band_white", 6)
    for z0 in (1.55, 2.35, 3.15):
        f = lambda z: 3.78 - .16 * (z - 1.0) / 2.95
        m.tube((-.185, f(z0), z0), (-.185, f(z0 + .4), z0 + .4), .037, "ant_red", 6)
    m.done(35)
