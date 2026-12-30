"""Glide path mast for all the OTHER airports. X-Plane draws one from its library beside every runway with an ILS; here it stood in front of the PAPI, 40 m from where the real one is.
A library entry of a package replaces it, but in the whole world: so this one stands in for it everywhere, and hides near Bucaramanga (`xplane.instead`, tools/place.py), where gp_mast.py is.
No airport in particular: lattice in red and white with three antennas, a chequered hut with a sheet roof behind it, a fence. Front (approach) towards -y."""
import math

from aptkit.mesh import PROTOTYPE, Mesh

TOP = 13.0


def build(ap):
    m = Mesh("gp_elsewhere", PROTOTYPE + "gp_elsewhere")
    m.box(-.95, .95, -.95, .95, -.6, .10, "concrete_light", "concrete_light")
    legs, n = [(.36 * math.cos(math.radians(a)), .36 * math.sin(math.radians(a))) for a in (270, 30, 150)], 20
    tone = lambda z: "ant_red" if int(z / (TOP / 7)) % 2 == 0 else "ant_white"
    for x, y in legs:
        for i in range(7):
            m.tube((x, y, TOP * i / 7), (x, y, TOP * (i + 1) / 7), .035, tone(TOP * (i + .5) / 7), 5)
    for i in range(n):
        a, b = .1 + (TOP - .1) * i / n, .1 + (TOP - .1) * (i + 1) / n
        for k in range(3):
            p, q = legs[k], legs[(k + 1) % 3]
            if i % 2:
                p, q = q, p
            m.tube((*p, a), (*q, b), .016, tone((a + b) / 2), 3)
    for z in (4.2, 8.4, 12.6):
        m.box(-1.35, 1.35, -.80, -.54, z - .17, z + .17, "ant_white")
        for x in (-.30, .30):
            m.box(x - .03, x + .03, -.56, .20, z - .05, z + .05, "metal_grey")
    m.prism([(x * 1.15, y * 1.15) for x, y in legs], TOP - .05, TOP + .01, "metal_grey", bottom=True)
    m.tube((0, 0, TOP - .06), (0, 0, TOP + .24), .06, "ant_red", 8)             # no light in it: a light of a hidden object could stay in the air
    # hut, 3 m behind the mast: squares of .8 m
    x, y0, y1, h, e = 1.6, 2.4, 4.8, 2.4, .012
    m.box(-x - .2, x + .2, y0 - .2, y1 + .2, -.6, .08, "concrete_light", "concrete_light")
    m.box(-x, x, y0, y1, .08, h, "ant_white")
    for r in range(3):
        a, b = max(.08, .8 * r), .8 * (r + 1)
        for c in range(4):
            if (r + c) % 2 == 0:
                u = -x + .8 * c
                m.face([(u, y0 - e, a), (u + .8, y0 - e, a), (u + .8, y0 - e, b), (u, y0 - e, b)], "ant_red")
                m.face([(-u, y1 + e, a), (-u - .8, y1 + e, a), (-u - .8, y1 + e, b), (-u, y1 + e, b)], "ant_red")
        for c in range(3):
            if (r + c) % 2:
                v = y0 + .8 * c
                m.face([(-x - e, v + .8, a), (-x - e, v, a), (-x - e, v, b), (-x - e, v + .8, b)], "ant_red")
                m.face([(x + e, v, a), (x + e, v + .8, a), (x + e, v + .8, b), (x + e, v, b)], "ant_red")
    m.box(-.45, .45, y0 - .05, y0, .10, 2.1, "metal_dark")
    m.face([(-x - .25, y0 - .3, h + .30), (x + .25, y0 - .3, h + .30), (x + .25, y1 + .3, h + .02), (-x - .25, y1 + .3, h + .02)], "roof_zinc")
    m.face([(-x - .25, y1 + .3, h), (x + .25, y1 + .3, h), (x + .25, y0 - .3, h + .28), (-x - .25, y0 - .3, h + .28)], "metal_grey")
    m.box(-x, x, y0, y0 + .08, h, h + .28, "ant_white")
    # fence of posts and wire, open to nobody
    ring = [(-5, -4), (-2.5, -4), (0, -4), (2.5, -4), (5, -4), (5, -.7), (5, 3), (5, 7), (2.5, 7), (0, 7), (-2.5, 7), (-5, 7), (-5, 3), (-5, -.7)]
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        m.tube((a, b, -.6), (a, b, 2.0), .045, "metal_dark", 5)
        for z in (.4, .8, 1.2, 1.6, 1.95):
            m.tube((a, b, z), (c, d, z), .008, "metal_dark", 3)
    m.done(35)
