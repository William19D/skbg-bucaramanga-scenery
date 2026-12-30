"""Glide path mast of runway 35 (AIP: 330.20, 07 07 10.30 N 073 10 57.40 W; its white base is seen on the satellite): lattice mast in red and white with three antennas that look at the approach (+y).
Height and number of antennas are supposed: they are the usual ones for 3 degrees."""
import math

from aptkit.mesh import PROTOTYPE, Mesh

TOP = 13.8


def build(ap):
    m = Mesh("gp_mast", PROTOTYPE + "gp_mast")
    m.box(-.95, .95, -.95, .95, -.6, .10, "concrete_light", "concrete_light")
    legs, n = [(.36 * math.cos(math.radians(a)), .36 * math.sin(math.radians(a))) for a in (90, 210, 330)], 23
    tone = lambda z: "ant_red" if int(z / (TOP / 7)) % 2 == 0 else "ant_white"
    for x, y in legs:
        for i in range(7):
            m.tube((x, y, TOP * i / 7), (x, y, TOP * (i + 1) / 7), .030, tone(TOP * (i + .5) / 7), 6)
    for i in range(n):
        a, b = .1 + (TOP - .1) * i / n, .1 + (TOP - .1) * (i + 1) / n
        for k in range(3):
            p, q = legs[k], legs[(k + 1) % 3]
            if i % 2:
                p, q = q, p
            m.tube((*p, a), (*q, b), .013, tone((a + b) / 2), 4)
            m.tube((*p, b), (*q, b), .012, tone(b - .02), 4)
    for z in (4.35, 8.70, 13.05):
        m.box(-1.35, 1.35, .52, .78, z - .17, z + .17, "ant_white")
        for x in (-.30, .30):
            m.box(x - .03, x + .03, -.18, .54, z - .05, z + .05, "metal_grey")
        m.box(-.34, .34, .33, .39, z - .04, z + .04, "metal_grey")
    m.box(-.34, .34, -.21, .39, TOP - .02, TOP + .02, "metal_grey")
    m.tube((0, 0, TOP), (0, 0, TOP + .24), .06, "lamp_red", 10)
    m.done(35)
