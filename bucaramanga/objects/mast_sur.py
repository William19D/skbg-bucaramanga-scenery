"""Light mast of the southern edge of the main apron, 14.5 m, in five red and white bands (photo from the tower, December 2025: height solved with the camera of that photo; satellite).
Its head cannot be made out on any picture: a short cross bar with three floodlights towards the apron (+y) is supposed."""
import math

from aptkit.mesh import PROTOTYPE, Mesh

TOP, N = 14.5, 5


def build(ap):
    m = Mesh("mast_sur", PROTOTYPE + "mast_sur")
    m.box(-.45, .45, -.45, .45, -.9, .10, "concrete")
    m.tube((0, 0, .08), (0, 0, .13), .34, "metal_grey", 16)
    r, h = (lambda z: .19 - .10 * z / TOP), TOP / N
    for i in range(N):
        m.tube((0, 0, h * i + (.12 if i == 0 else 0)), (0, 0, h * (i + 1)), r(h * i), "mast_red" if i % 2 == 0 else "band_white", 14, r(h * (i + 1)))
    m.tube((-1.05, 0, TOP - .10), (1.05, 0, TOP - .10), .045, "metal_grey", 8)
    c, k = math.cos(math.radians(32)), math.sin(math.radians(32))
    for x in (-.85, 0, .85):
        w, q, z, o = .25, .21, TOP + .20, .18
        put = lambda b, d, u: (x + b * w, o + d * .09 * c + u * q * k, z - d * .09 * k + u * q * c)
        f = [put(b, 1, u) for b, u in ((1, -1), (-1, -1), (-1, 1), (1, 1))]
        b_ = [put(b, -1, u) for b, u in ((1, -1), (-1, -1), (-1, 1), (1, 1))]
        m.face(f[::-1], "pole_grey")
        m.face([put(b * .86, 1.12, u * .84) for b, u in ((1, -1), (-1, -1), (-1, 1), (1, 1))][::-1], "lamp_flood")
        m.face(b_, "pole_grey")
        for j in range(4):
            i = (j + 1) % 4
            m.face([f[j], f[i], b_[i], b_[j]][::-1], "pole_grey")
        m.tube((x, 0, TOP - .08), (x, .12, z - .02), .02, "metal_dark", 6)
    m.tube((0, 0, TOP - .02), (0, 0, TOP + .16), .05, "lamp_red", 10, .04)
    m.box(-.15, .15, .17, .33, 1.0, 1.55, "light_grey")
    m.done(35)
